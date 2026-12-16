# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides an introduction to the obfuscator-io-deobfuscator system, explaining its purpose as a JavaScript deobfuscation tool and providing a high-level understanding of its capabilities and architecture.

The obfuscator-io-deobfuscator is a specialized tool designed to reverse JavaScript obfuscation applied by Obfuscator.io and its various forks. It transforms heavily obfuscated JavaScript code back into readable, maintainable form through a series of automated transformations that target specific obfuscation patterns.

For detailed installation and usage instructions, see [Getting Started](#1.1). For technical implementation details, see [Architecture Overview](#1.2) and [Core Systems](#2).

## Purpose and Capabilities

The deobfuscator serves as a static analysis tool that reconstructs obfuscated JavaScript without executing any untrusted code. It identifies and reverses common obfuscation techniques through pattern matching and AST transformations.

### Core Features

The system provides comprehensive deobfuscation capabilities across multiple domains:

| Feature Category | Capabilities |
|------------------|-------------|
| String Recovery | Decodes string arrays, removes proxy functions, handles Base64/RC4 encoding |
| Code Simplification | Removes dead code, simplifies arithmetic expressions, optimizes string concatenation |
| Control Flow | Reverses control flow flattening, restores natural program structure |
| Object Handling | Unpacks object transformations, removes proxy objects, simplifies property access |
| Variable Analysis | Performs constant propagation, removes unused variables, eliminates reassignments |
| Security | Removes anti-tamper protection without triggering defensive mechanisms |

The tool automatically detects the obfuscation configuration used, eliminating the need for manual parameter tuning in most cases.

Sources: [README.md:17-28](), [package.json:4]()

## System Interfaces

The deobfuscator provides three primary interfaces for different use cases, all sharing the same core engine.

### Interface Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_JS["dist/cli.js"]
        INDEX_JS["dist/index.js"] 
        WEB_ENTRY["webpackEntry.ts"]
    end
    
    subgraph "Core Engine"
        DEOBFUSCATOR["Deobfuscator class"]
        CONFIG["Config system"]
    end
    
    subgraph "User Interfaces"
        CLI_TOOL["CLI Tool"]
        PROG_API["Programmatic API"]
        WEB_INTERFACE["Web Interface"]
    end
    
    CLI_TOOL --> CLI_JS
    PROG_API --> INDEX_JS
    WEB_INTERFACE --> WEB_ENTRY
    
    CLI_JS --> DEOBFUSCATOR
    INDEX_JS --> DEOBFUSCATOR
    WEB_ENTRY --> DEOBFUSCATOR
    
    CONFIG --> DEOBFUSCATOR
```

### Interface Details

**Command Line Interface**: Accessed via `obfuscator-io-deobfuscator` command after global installation through npm. The CLI accepts input files and optional output destinations.

**Programmatic API**: Available as an npm package with the main entry point at `dist/index.js`, enabling integration into larger JavaScript applications and build processes.

**Web Interface**: Hosted online at obf-io.deobfuscate.io, providing browser-based deobfuscation without requiring local installation.

Sources: [package.json:5-7](), [README.md:8-15]()

## Transformation Pipeline

The deobfuscation process follows an iterative transformation pipeline that applies multiple specialized transformations in sequence until no further improvements are possible.

### Pipeline Flow

```mermaid
flowchart TD
    INPUT["Obfuscated JavaScript"] --> PARSE["@babel/parser"]
    PARSE --> AUTO_CONFIG["Auto Config Detection"]
    
    AUTO_CONFIG --> ITERATION_START["Start Iteration Pass"]
    
    ITERATION_START --> UNUSED_VAR["UnusedVariableRemover"]
    UNUSED_VAR --> CONST_PROP["ConstantPropagator"]
    CONST_PROP --> REASSIGN_REM["ReassignmentRemover"]
    REASSIGN_REM --> DEAD_BRANCH["DeadBranchRemover"]
    DEAD_BRANCH --> OBJ_PACK["ObjectPacker"]
    OBJ_PACK --> PROXY_FUNC["ProxyFunctionInliner"]
    PROXY_FUNC --> EXPR_SIMP["ExpressionSimplifier"]
    EXPR_SIMP --> SEQ_SPLIT["SequenceSplitter"]
    SEQ_SPLIT --> CTRL_FLOW["ControlFlowRecoverer"]
    CTRL_FLOW --> PROP_SIMP["PropertySimplifier"]
    PROP_SIMP --> ANTI_TAMP["AntiTamperRemover"]
    ANTI_TAMP --> OBJ_SIMP["ObjectSimplifier"]
    OBJ_SIMP --> STR_REV["StringRevealer"]
    
    STR_REV --> CHANGES_CHECK{"Changes Made?"}
    CHANGES_CHECK -->|"Yes & < 50 iterations"| ITERATION_START
    CHANGES_CHECK -->|"No or Max Iterations"| GENERATE["@babel/generator"]
    
    GENERATE --> OUTPUT["Deobfuscated JavaScript"]
```

### Transformation Categories

The pipeline incorporates several categories of transformations:

**Variable Transformations**: Handle variable analysis, constant propagation, and cleanup of unused declarations and reassignments.

**String Transformations**: The most complex subsystem, responsible for decoding string arrays, identifying wrapper functions, and applying appropriate decoders (RC4, Base64, or basic string decoding).

**Expression Transformations**: Simplify mathematical expressions, string concatenations, and other computed values to their literal equivalents.

**Control Flow Transformations**: Restore natural program flow by reversing control flow flattening and sequence obfuscation.

**Object Transformations**: Handle object packing, proxy object removal, and property access simplification.

**Security Transformations**: Remove anti-tamper mechanisms that prevent analysis or modification of the code.

Sources: System architecture diagrams, transformation pipeline analysis

## Safety and Analysis Approach

The deobfuscator operates as a pure static analysis tool, ensuring safety by never executing obfuscated code. This approach eliminates risks associated with malicious payloads while maintaining effectiveness across different obfuscation patterns.

### Static Analysis Foundation

All transformations operate on Abstract Syntax Trees (AST) generated by `@babel/parser`. The system uses `@babel/traverse` for AST navigation and `@babel/types` for safe AST manipulation, ensuring syntactic correctness throughout the transformation process.

The iterative approach allows transformations to create opportunities for subsequent passes. For example, string revelation may expose new constant values that enable further constant propagation in the next iteration.

### Binding and Scope Analysis

Variable transformations rely on comprehensive binding analysis to ensure correctness. The system tracks variable scope, references, and assignments to avoid unsafe optimizations that could alter program semantics.

Sources: [package.json:14-18](), [README.md:27]()

## Build and Distribution

The system is implemented in TypeScript and uses Webpack for bundling multiple distribution targets. The build process generates optimized bundles for different deployment scenarios while maintaining type safety.

### Distribution Targets

- `dist/index.js`: Main library entry point for programmatic use
- `dist/cli.js`: Command-line interface executable  
- `dist/index.d.ts`: TypeScript type definitions
- Web bundle: Browser-compatible version for online interface

The package is distributed via npm and provides both CommonJS and TypeScript support for integration into diverse JavaScript environments.

Sources: [package.json:5-7](), [package.json:22-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)

</details>



This page covers the basic installation and usage of the obfuscator-io-deobfuscator tool through its command-line interface and programmatic API. It provides the essential steps to start deobfuscating JavaScript files obfuscated by obfuscator.io and its forks.

For detailed information about the transformation system architecture, see [Architecture Overview](#1.2). For advanced configuration options, see [Configuration System](#2.3).

## Installation

The deobfuscator is distributed as an npm package and can be installed globally for CLI usage or locally for programmatic integration.

### Global Installation (CLI)

```bash
npm install -g obfuscator-io-deobfuscator
```

This makes the `obfuscator-io-deobfuscator` command available system-wide.

### Local Installation (Programmatic)

```bash
npm install obfuscator-io-deobfuscator
```

This installs the package locally for use in your Node.js projects.

Sources: [README.md:13]()

## Entry Points Overview

The deobfuscator provides three main interfaces for different use cases:

```mermaid
graph TD
    subgraph "User_Interfaces"
        CLI["CLI Tool<br/>obfuscator-io-deobfuscator"]
        API["Programmatic API<br/>deobfuscate()"]
        WEB["Online Interface<br/>obf-io.deobfuscate.io"]
    end
    
    subgraph "Core_Components"
        CLI_SRC["src/cli.ts<br/>commander program"]
        API_SRC["src/index.ts<br/>deobfuscate function"]
        DEOB["Deobfuscator class<br/>ast, config → output"]
    end
    
    subgraph "Build_Outputs"
        CLI_DIST["dist/cli.js<br/>bundled executable"]
        API_DIST["dist/index.js<br/>library entry"]
    end
    
    CLI --> CLI_SRC
    API --> API_SRC
    WEB --> API_SRC
    
    CLI_SRC --> DEOB
    API_SRC --> DEOB
    
    CLI_SRC --> CLI_DIST
    API_SRC --> API_DIST
```

Sources: [src/cli.ts:1-31](), [src/index.ts:1-19](), [README.md:7-16]()

## Command Line Usage

The CLI provides a straightforward interface for deobfuscating individual files.

### Basic Syntax

```bash
obfuscator-io-deobfuscator <input_file> -o [output_file]
```

### Available Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output file path | `deobfuscated.js` |
| `--silent` | `-s` | Suppress stdout output | `false` |
| `--help` | `-h` | Show help information | - |
| `--version` | `-V` | Show version number | - |

### Examples

```bash
# Basic usage - outputs to deobfuscated.js
obfuscator-io-deobfuscator obfuscated-script.js

# Specify output file
obfuscator-io-deobfuscator input.js -o clean-output.js

# Silent mode (no console output)
obfuscator-io-deobfuscator input.js -o output.js --silent
```

### CLI Processing Flow

```mermaid
flowchart TD
    INPUT["Input file path"] --> READ["fs.readFileSync()"]
    READ --> PARSE["@babel/parser.parse()"]
    PARSE --> CONFIG["defaultConfig"]
    CONFIG --> DEOB_INST["new Deobfuscator(ast, config)"]
    DEOB_INST --> EXECUTE["deobfuscator.execute()"]
    EXECUTE --> WRITE["fs.writeFileSync()"]
    WRITE --> OUTPUT["Output file"]
    
    subgraph "CLI_Implementation"
        COMMANDER["program.argument()<br/>program.option()"]
        ACTION["program.action()"]
    end
    
    COMMANDER --> ACTION
    ACTION --> INPUT
```

Sources: [src/cli.ts:14-28]()

## Programmatic Usage

The programmatic API allows integration into Node.js applications and build tools.

### Basic API

The main export is the `deobfuscate` function:

```javascript
import { deobfuscate } from 'obfuscator-io-deobfuscator';

const obfuscatedCode = `/* your obfuscated JavaScript */`;
const cleanCode = deobfuscate(obfuscatedCode);
console.log(cleanCode);
```

### Function Signature

```typescript
function deobfuscate(source: string, config: Config = defaultConfig): string
```

- `source`: The obfuscated JavaScript code as a string
- `config`: Optional configuration object (uses `defaultConfig` if not provided)
- Returns: Deobfuscated JavaScript code as a string

### API Processing Flow

```mermaid
flowchart TD
    SOURCE["source: string"] --> PARSE_API["@babel/parser.parse(source)"]
    CONFIG_IN["config: Config"] --> MERGE["config || defaultConfig"]
    PARSE_API --> AST["JavaScript AST"]
    AST --> DEOB_API["new Deobfuscator(ast, config)"]
    MERGE --> DEOB_API
    DEOB_API --> EXEC_API["deobfuscator.execute()"]
    EXEC_API --> RESULT["deobfuscated string"]
    
    subgraph "API_Implementation"
        EXPORT["export { deobfuscate }"]
        FUNC_DEF["deobfuscate function"]
    end
    
    EXPORT --> FUNC_DEF
    FUNC_DEF --> SOURCE
```

Sources: [src/index.ts:5-18]()

## Configuration Options

Both CLI and programmatic interfaces use the same underlying configuration system through the `defaultConfig` object.

### Default Behavior

The deobfuscator uses automatic configuration detection by default, which analyzes the input code to determine the most appropriate transformation settings. This works for most obfuscator.io outputs without manual configuration.

### Key Features Enabled by Default

- String array recovery and decoding
- Proxy function removal  
- Object packing/unpacking
- Expression simplification
- Dead code removal
- Control flow recovery
- Anti-tamper protection removal

Sources: [src/cli.ts:21](), [src/index.ts:11](), [README.md:17-29]()

## Advanced Usage Examples

### Error Handling

```javascript
import { deobfuscate } from 'obfuscator-io-deobfuscator';

try {
    const result = deobfuscate(obfuscatedCode);
    console.log('Deobfuscation successful');
} catch (error) {
    console.error('Deobfuscation failed:', error.message);
}
```

### Integration with Build Tools

```javascript
// Example webpack loader integration
const { deobfuscate } = require('obfuscator-io-deobfuscator');

module.exports = function(source) {
    if (this.query.deobfuscate) {
        return deobfuscate(source);
    }
    return source;
};
```

## Online Alternative

For users who prefer not to install the tool locally, an online version is available at [obf-io.deobfuscate.io](https://obf-io.deobfuscate.io). This web interface uses the same deobfuscation engine but runs entirely in the browser.

Sources: [README.md:9]()

## Next Steps

After successfully running basic deobfuscation:

- Learn about the [Architecture Overview](#1.2) to understand how transformations work
- Explore [Configuration System](#2.3) for custom transformation settings  
- Review [Transformation Modules](#3) to understand specific deobfuscation techniques
- Check [Development and Build](#4) if you want to contribute or modify the tool

Sources: [README.md:1-29](), [src/cli.ts:1-31](), [src/index.ts:1-19]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/deobfuscator.ts](src/deobfuscator/deobfuscator.ts)
- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/deobfuscator/transformations/config.ts](src/deobfuscator/transformations/config.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



This document explains the high-level architecture of the obfuscator-io-deobfuscator system, focusing on how the core components work together to transform obfuscated JavaScript code. It covers the system's modular design, transformation pipeline, and iterative processing model.

For specific implementation details of individual transformations, see [Transformation Modules](#3). For information about using the system, see [Getting Started](#1.1).

## System Architecture

The deobfuscator follows a layered architecture with three main tiers: user interfaces, the core deobfuscation engine, and the AST processing foundation.

### Core System Components

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Tool<br/>dist/cli.js"]
        WEB["Web Interface<br/>webpackEntry.ts"]
        API["Programmatic API<br/>dist/index.js"]
    end
    
    subgraph "Core Engine"
        DEOB["Deobfuscator<br/>deobfuscator.ts"]
        CONFIG["Config<br/>config.ts"]
    end
    
    subgraph "Transformation Pipeline"
        UNUSED["UnusedVariableRemover"]
        CONST["ConstantPropagator"]
        REASSIGN["ReassignmentRemover"]
        DEAD["DeadBranchRemover"]
        OBJPACK["ObjectPacker"]
        PROXY["ProxyFunctionInliner"]
        EXPR["ExpressionSimplifier"]
        SEQ["SequenceSplitter"]
        CTRL["ControlFlowRecoverer"]
        PROP["PropertySimplifier"]
        ANTI["AntiTamperRemover"]
        OBJSIMP["ObjectSimplifier"]
        STR["StringRevealer"]
    end
    
    subgraph "AST Foundation"
        PARSE["@babel/parser"]
        TRAVERSE["@babel/traverse"]
        GENERATE["@babel/generator"]
        TYPES["@babel/types"]
    end
    
    CLI --> DEOB
    WEB --> DEOB
    API --> DEOB
    
    CONFIG --> DEOB
    
    DEOB --> UNUSED
    DEOB --> CONST
    DEOB --> REASSIGN
    DEOB --> DEAD
    DEOB --> OBJPACK
    DEOB --> PROXY
    DEOB --> EXPR
    DEOB --> SEQ
    DEOB --> CTRL
    DEOB --> PROP
    DEOB --> ANTI
    DEOB --> OBJSIMP
    DEOB --> STR
    
    UNUSED --> PARSE
    CONST --> TRAVERSE
    REASSIGN --> GENERATE
    DEAD --> TYPES
```

The system is built around the `Deobfuscator` class which orchestrates a series of transformation modules. Each entry point creates a `Deobfuscator` instance and calls its `execute()` method to process the code.

**Sources:** [src/deobfuscator/deobfuscator.ts:20-48](), [src/webpackEntry.ts:11-18](), [src/deobfuscator/transformations/config.ts:18-20]()

## Transformation Pipeline

The core of the system is an ordered sequence of transformations that execute iteratively until no further changes are made or the maximum iteration limit is reached.

### Pipeline Execution Flow

```mermaid
flowchart TD
    INPUT["Obfuscated JavaScript"] --> PARSE["parse()<br/>@babel/parser"]
    PARSE --> CREATE["new Deobfuscator()"]
    CREATE --> FILTER["Filter enabled transformations"]
    
    FILTER --> ITER_START["Start iteration (i < MAX_ITERATIONS)"]
    ITER_START --> UNUSED["UnusedVariableRemover.execute()"]
    UNUSED --> CONST["ConstantPropagator.execute()"] 
    CONST --> REASSIGN["ReassignmentRemover.execute()"]
    REASSIGN --> DEAD["DeadBranchRemover.execute()"]
    DEAD --> OBJPACK["ObjectPacker.execute()"]
    OBJPACK --> PROXY["ProxyFunctionInliner.execute()"]
    PROXY --> EXPR["ExpressionSimplifier.execute()"]
    EXPR --> SEQ["SequenceSplitter.execute()"]
    SEQ --> CTRL["ControlFlowRecoverer.execute()"]
    CTRL --> PROP["PropertySimplifier.execute()"]
    PROP --> ANTI["AntiTamperRemover.execute()"]
    ANTI --> OBJSIMP["ObjectSimplifier.execute()"]
    OBJSIMP --> STR["StringRevealer.execute()"]
    
    STR --> CHECK{"isModified?"}
    CHECK -->|"Yes & i < 50"| CLEAR["clearCache()"]
    CLEAR --> ITER_START
    CHECK -->|"No or i >= 50"| GENERATE["generate()<br/>@babel/generator"]
    
    GENERATE --> OUTPUT["Deobfuscated JavaScript"]
```

The transformation sequence is defined in the `transformationTypes` array and filtered based on the configuration. Each transformation returns a boolean indicating whether it modified the AST.

**Sources:** [src/deobfuscator/deobfuscator.ts:23-37](), [src/deobfuscator/deobfuscator.ts:54-108]()

## Configuration System

The system uses a type-safe configuration approach where each transformation has an associated configuration key and properties.

| Configuration Key | Transformation Class | Default Enabled |
|-------------------|---------------------|-----------------|
| `unusedVariableRemoval` | `UnusedVariableRemover` | ✓ |
| `constantPropagation` | `ConstantPropagator` | ✓ |
| `reassignmentRemoval` | `ReassignmentRemover` | ✓ |
| `deadBranchRemoval` | `DeadBranchRemover` | ✓ |
| `objectPacking` | `ObjectPacker` | ✓ |
| `proxyFunctionInlining` | `ProxyFunctionInliner` | ✓ |
| `expressionSimplification` | `ExpressionSimplifier` | ✓ |
| `sequenceSplitting` | `SequenceSplitter` | ✓ |
| `controlFlowRecovery` | `ControlFlowRecoverer` | ✓ |
| `propertySimplification` | `PropertySimplifier` | ✓ |
| `antiTamperRemoval` | `AntiTamperRemover` | ✓ |
| `objectSimplification` | `ObjectSimplifier` | ✓ |
| `stringRevealing` | `StringRevealer` | ✓ |

The `Config` type maps each `TransformationKey` to a `TransformationConfig` object, allowing fine-grained control over transformation behavior.

**Sources:** [src/deobfuscator/transformations/config.ts:3-16](), [src/deobfuscator/transformations/config.ts:22-64]()

## AST Processing Foundation

The system is built on the Babel AST processing ecosystem, which provides the foundation for all code analysis and transformation.

### AST Processing Flow

```mermaid
graph LR
    subgraph "Input Processing"
        JS["JavaScript Source"] --> PARSER["@babel/parser.parse()"]
        PARSER --> AST["t.File AST"]
    end
    
    subgraph "Transformation Processing"
        AST --> TRAVERSE["@babel/traverse()"]
        TRAVERSE --> VISITORS["Visitor Methods"]
        VISITORS --> TYPES["@babel/types operations"]
        TYPES --> MODIFY["AST Modifications"]
    end
    
    subgraph "Output Processing"
        MODIFY --> GENERATOR["@babel/generator()"]
        GENERATOR --> OUTPUT["JavaScript Source"]
    end
```

Each transformation operates on the shared AST using Babel's visitor pattern. The `traverse.cache.clear()` method is called when transformations require scope tree rebuilding.

**Sources:** [src/webpackEntry.ts:12](), [src/deobfuscator/deobfuscator.ts:108](), [src/deobfuscator/deobfuscator.ts:115-117]()

## Iterative Processing Model

The deobfuscator uses an iterative approach because transformations create opportunities for other transformations. For example, constant propagation may reveal dead branches, and string revealing may expose more constants to propagate.

### Iteration Control

- **Maximum Iterations:** 50 iterations (`MAX_ITERATIONS`)
- **Termination Condition:** No transformations report modifications
- **Scope Management:** Cache clearing after transformations that modify scope structure

The iteration counter and modification tracking ensure the system terminates while allowing multiple transformation passes to achieve maximum deobfuscation.

**Sources:** [src/deobfuscator/deobfuscator.ts:38](), [src/deobfuscator/deobfuscator.ts:58-106](), [src/deobfuscator/deobfuscator.ts:97-99]()

## Component Interaction

The architecture promotes loose coupling between transformations while maintaining execution order. Each transformation:

1. Receives the shared AST and its specific configuration
2. Performs its analysis and modifications independently
3. Reports whether it made changes
4. May trigger scope tree rebuilding via the `rebuildScopeTree` property

This design allows transformations to be developed, tested, and maintained independently while working together as part of the pipeline.

**Sources:** [src/deobfuscator/deobfuscator.ts:64-100]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/deobfuscator.ts](src/deobfuscator/deobfuscator.ts)
- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



This document covers the fundamental systems that form the foundation of the deobfuscator engine. These core systems include the main orchestration engine, entry points for accessing the deobfuscator, configuration management, and essential helper utilities.

For detailed information about individual transformation modules, see [Transformation Modules](#3). For build system and development details, see [Development and Build](#4).

## System Architecture Overview

The core systems work together to provide a unified deobfuscation engine that can be accessed through multiple interfaces while maintaining consistent behavior.

### Core System Components

```mermaid
graph TB
    subgraph "Entry Layer"
        WEB_ENTRY[webpackEntry.deobfuscate]
        CLI_ENTRY[CLI Interface]
        API_ENTRY[Programmatic API]
    end
    
    subgraph "Core Engine"
        DEOB_CLASS[Deobfuscator]
        CONFIG_SYS[Config System]
        AST_PROC[AST Processing]
    end
    
    subgraph "Transformation Pipeline"
        TRANSFORM_TYPES[TransformationType[]]
        ITERATION_LOOP[Iterative Execution]
        SCOPE_CACHE[Scope Cache Management]
    end
    
    subgraph "Utilities"
        HELPERS[Helper Functions]
        BABEL_INTEGRATION[Babel Integration]
        CODE_GEN[Code Generation]
    end
    
    WEB_ENTRY --> DEOB_CLASS
    CLI_ENTRY --> DEOB_CLASS
    API_ENTRY --> DEOB_CLASS
    
    DEOB_CLASS --> CONFIG_SYS
    DEOB_CLASS --> AST_PROC
    DEOB_CLASS --> TRANSFORM_TYPES
    
    TRANSFORM_TYPES --> ITERATION_LOOP
    ITERATION_LOOP --> SCOPE_CACHE
    
    DEOB_CLASS --> HELPERS
    AST_PROC --> BABEL_INTEGRATION
    ITERATION_LOOP --> CODE_GEN
```

**Sources:** [src/deobfuscator/deobfuscator.ts:1-118](), [src/webpackEntry.ts:1-18]()

### Runtime Flow

The core systems orchestrate deobfuscation through a well-defined execution flow that ensures consistent results regardless of the entry point used.

#### Deobfuscation Execution Flow

```mermaid
flowchart TD
    START[Source Code Input] --> PARSE["parse(source)"]
    PARSE --> CREATE_DEOB["new Deobfuscator(ast, config)"]
    CREATE_DEOB --> FILTER_TRANSFORMS["Filter enabled transformations"]
    
    FILTER_TRANSFORMS --> ITERATION_START[Start Iteration Loop]
    ITERATION_START --> CHECK_MAX_ITER{"i < MAX_ITERATIONS (50)?"}
    CHECK_MAX_ITER -->|No| GENERATE_OUTPUT
    CHECK_MAX_ITER -->|Yes| EXECUTE_PASS[Execute Transformation Pass]
    
    EXECUTE_PASS --> TRACK_MODIFICATIONS[Track Modifications]
    TRACK_MODIFICATIONS --> CLEAR_CACHE_CHECK{"rebuildScopeTree?"}
    CLEAR_CACHE_CHECK -->|Yes| CLEAR_CACHE["traverse.cache.clear()"]
    CLEAR_CACHE_CHECK -->|No| CHECK_MODIFIED
    CLEAR_CACHE --> CHECK_MODIFIED
    
    CHECK_MODIFIED{"Any modifications?"} -->|Yes| INCREMENT_ITER[i++]
    CHECK_MODIFIED -->|No| GENERATE_OUTPUT["generate(ast)"]
    INCREMENT_ITER --> ITERATION_START
    
    GENERATE_OUTPUT --> RETURN_CODE[Return Deobfuscated Code]
```

**Sources:** [src/deobfuscator/deobfuscator.ts:54-108](), [src/webpackEntry.ts:11-17]()

## Deobfuscator Class

The `Deobfuscator` class serves as the main orchestration engine, managing the iterative transformation process and coordinating between different transformation modules.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `ast` | `t.File` | The Abstract Syntax Tree being processed |
| `config` | `Config` | Configuration controlling transformation behavior |
| `transformationTypes` | `TransformationType[]` | Ordered list of transformation classes |
| `MAX_ITERATIONS` | `number` | Safety limit for iteration cycles (50) |

### Transformation Pipeline

The deobfuscator executes transformations in a specific order designed to maximize effectiveness:

```mermaid
graph TD
    START[Iteration Start] --> UNUSED[UnusedVariableRemover]
    UNUSED --> CONST_PROP[ConstantPropgator]
    CONST_PROP --> REASSIGN[ReassignmentRemover]
    REASSIGN --> DEAD_BRANCH[DeadBranchRemover]
    DEAD_BRANCH --> OBJ_PACK[ObjectPacker]
    OBJ_PACK --> PROXY_FUNC[ProxyFunctionInliner]
    PROXY_FUNC --> EXPR_SIMP[ExpressionSimplifier]
    EXPR_SIMP --> SEQ_SPLIT[SequenceSplitter]
    SEQ_SPLIT --> CTRL_FLOW[ControlFlowRecoverer]
    CTRL_FLOW --> PROP_SIMP[PropertySimplifier]
    PROP_SIMP --> ANTI_TAMPER[AntiTamperRemover]
    ANTI_TAMPER --> OBJ_SIMP[ObjectSimplifier]
    OBJ_SIMP --> STRING_REV[StringRevealer]
    STRING_REV --> END[Iteration End]
```

**Sources:** [src/deobfuscator/deobfuscator.ts:23-37]()

## Entry Points

The system provides multiple entry points while maintaining a consistent core interface. The main entry point for web integration demonstrates the typical usage pattern.

### Web Entry Point

The `webpackEntry.ts` file provides the primary programmatic interface:

```typescript
// Function signature from webpackEntry.ts
export function deobfuscate(source: string, config: Config): string
```

This entry point handles:
- Source code parsing using `@babel/parser`
- Deobfuscator instantiation with provided configuration
- Execution and result return

**Sources:** [src/webpackEntry.ts:5-18]()

## Helper Utilities

Core utilities support the main deobfuscation process by providing essential AST manipulation and code generation capabilities.

### Essential Helper Functions

| Function | Purpose | File |
|----------|---------|------|
| `copyExpression` | Creates deep copies of AST expressions | `helpers/misc.ts` |
| `setProperty` | Sets object properties dynamically | `helpers/misc.ts` |
| `getProperty` | Retrieves object properties dynamically | `helpers/misc.ts` |

### AST Integration

The system integrates tightly with the Babel ecosystem for AST processing:

```mermaid
graph LR
    SOURCE[Source Code] --> PARSER["@babel/parser"]
    PARSER --> AST[Abstract Syntax Tree]
    AST --> TRAVERSE["@babel/traverse"]
    TRAVERSE --> TYPES["@babel/types"]
    TYPES --> GENERATOR["@babel/generator"]
    GENERATOR --> OUTPUT[Deobfuscated Code]
    
    subgraph "Core System Integration"
        DEOB_CLASS[Deobfuscator] --> CACHE_MGMT[Cache Management]
        CACHE_MGMT --> TRAVERSE
    end
```

**Sources:** [src/deobfuscator/deobfuscator.ts:1-3](), [src/deobfuscator/helpers/misc.ts:1-32](), [src/webpackEntry.ts:1-2]()

## Cache Management

The system manages Babel's traversal cache to ensure accurate scope analysis after transformations that modify the AST structure.

### Cache Clearing Strategy

Transformations with the `rebuildScopeTree` property trigger cache clearing via `traverse.cache.clear()` to maintain accurate binding and scope information for subsequent transformations.

**Sources:** [src/deobfuscator/deobfuscator.ts:97-117]()

## Error Handling

The core system implements defensive error handling to ensure robust operation:

- Individual transformation errors are caught and logged without terminating the entire process
- Iteration limits prevent infinite loops
- Silent mode option controls logging verbosity

**Sources:** [src/deobfuscator/deobfuscator.ts:77-83](), [src/deobfuscator/deobfuscator.ts:61-63]()

---

# Page: Deobfuscation Engine

# Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/deobfuscator.ts](src/deobfuscator/deobfuscator.ts)
- [src/deobfuscator/transformations/config.ts](src/deobfuscator/transformations/config.ts)

</details>



The Deobfuscation Engine is the central orchestrator that coordinates the entire JavaScript deobfuscation process. It manages the iterative execution of transformation modules, handles configuration, and provides logging and error recovery mechanisms. This engine implements a multi-pass approach where transformations are applied repeatedly until no further improvements can be made or a maximum iteration limit is reached.

For information about the individual transformation modules that the engine orchestrates, see [Transformation Modules](#3). For details about configuration options and transformation properties, see [Configuration System](#2.3).

## Core Architecture

The `Deobfuscator` class serves as the main entry point and coordinator for all deobfuscation operations. It maintains the AST state, configuration settings, and orchestrates the execution of transformation modules in a predefined sequence.

### Deobfuscator Class Structure

```mermaid
classDiagram
    class Deobfuscator {
        -ast: t.File
        -config: Config
        -transformationTypes: TransformationType[]
        -MAX_ITERATIONS: number
        +constructor(ast, config)
        +execute(): string
        -clearCache(): void
    }
    
    class Config {
        +silent: boolean
        +objectSimplification: TransformationConfig
        +stringRevealing: TransformationConfig
        +constantPropagation: TransformationConfig
        +[...other transformations]: TransformationConfig
    }
    
    class TransformationType {
        +properties: TransformationProperties
        +constructor(ast, config)
        +execute(logger): boolean
    }
    
    Deobfuscator --> Config : "uses"
    Deobfuscator --> TransformationType : "orchestrates"
```

**Sources:** [src/deobfuscator/deobfuscator.ts:20-48](), [src/deobfuscator/transformations/config.ts:18-20]()

### Transformation Pipeline Order

The engine executes transformations in a carefully designed sequence to maximize effectiveness. Each transformation can create opportunities for subsequent transformations to find additional optimizations.

| Order | Transformation Class | Key | Purpose |
|-------|---------------------|-----|---------|
| 1 | `UnusedVariableRemover` | unusedVariableRemoval | Remove dead variables to clean up scope |
| 2 | `ConstantPropgator` | constantPropagation | Inline constant values |
| 3 | `ReassignmentRemover` | reassignmentRemoval | Eliminate unnecessary reassignments |
| 4 | `DeadBranchRemover` | deadBranchRemoval | Remove unreachable code branches |
| 5 | `ObjectPacker` | objectPacking | Unpack object property collections |
| 6 | `ProxyFunctionInliner` | proxyFunctionInlining | Inline simple proxy functions |
| 7 | `ExpressionSimplifier` | expressionSimplification | Simplify complex expressions |
| 8 | `SequenceSplitter` | sequenceSplitting | Break apart sequence expressions |
| 9 | `ControlFlowRecoverer` | controlFlowRecovery | Restore natural control flow |
| 10 | `PropertySimplifier` | propertySimplification | Simplify property access patterns |
| 11 | `AntiTamperRemover` | antiTamperRemoval | Remove debugging protection |
| 12 | `ObjectSimplifier` | objectSimplification | Simplify object structures |
| 13 | `StringRevealer` | stringRevealing | Decode obfuscated strings |

**Sources:** [src/deobfuscator/deobfuscator.ts:23-37]()

## Iterative Execution Model

The deobfuscation engine uses an iterative approach where transformations are applied in multiple passes until convergence is reached or the maximum iteration limit is hit.

### Execution Flow

```mermaid
flowchart TD
    START["execute()"] --> FILTER["Filter enabled transformations"]
    FILTER --> INIT_LOOP["Initialize iteration counter (i = 0)"]
    INIT_LOOP --> CHECK_LIMIT{"i < MAX_ITERATIONS (50)?"}
    
    CHECK_LIMIT -->|No| GENERATE["generate(ast)"]
    CHECK_LIMIT -->|Yes| INIT_PASS["isModified = false<br/>Log pass start"]
    
    INIT_PASS --> TRANSFORM_LOOP["For each transformation type"]
    TRANSFORM_LOOP --> CREATE_INSTANCE["new transformation(ast, config)"]
    CREATE_INSTANCE --> LOG_START["Log transformation start"]
    CREATE_INSTANCE --> EXECUTE_TRANSFORM["transformation.execute(logger)"]
    
    EXECUTE_TRANSFORM --> CATCH_ERROR{"Error occurred?"}
    CATCH_ERROR -->|Yes| LOG_ERROR["console.error(err)"]
    CATCH_ERROR -->|No| CHECK_MODIFIED{"modified = true?"}
    
    LOG_ERROR --> CHECK_MODIFIED
    CHECK_MODIFIED -->|Yes| SET_MODIFIED["isModified = true"]
    CHECK_MODIFIED -->|No| LOG_RESULT["Log execution result"]
    SET_MODIFIED --> LOG_RESULT
    
    LOG_RESULT --> CHECK_REBUILD{"rebuildScopeTree?"}
    CHECK_REBUILD -->|Yes| CLEAR_CACHE["clearCache()"]
    CHECK_REBUILD -->|No| NEXT_TRANSFORM["Next transformation"]
    CLEAR_CACHE --> NEXT_TRANSFORM
    
    NEXT_TRANSFORM --> MORE_TRANSFORMS{"More transformations?"}
    MORE_TRANSFORMS -->|Yes| TRANSFORM_LOOP
    MORE_TRANSFORMS -->|No| INCREMENT["i++"]
    
    INCREMENT --> CHECK_NO_CHANGES{"!isModified?"}
    CHECK_NO_CHANGES -->|Yes| GENERATE
    CHECK_NO_CHANGES -->|No| CHECK_LIMIT
    
    GENERATE --> RETURN["return code"]
```

**Sources:** [src/deobfuscator/deobfuscator.ts:54-109]()

## Transformation Orchestration

The engine manages transformation execution through a standardized interface where each transformation reports whether it made modifications to the AST.

### Transformation Lifecycle

Each transformation follows this lifecycle during execution:

1. **Instantiation**: Create transformation instance with AST and configuration
2. **Execution**: Call `execute()` method with logger function
3. **Result Processing**: Check if AST was modified
4. **Cache Management**: Clear traversal cache if scope tree rebuilding is needed
5. **Logging**: Record execution results and timing

```mermaid
sequenceDiagram
    participant Engine as "Deobfuscator"
    participant Trans as "Transformation"
    participant Logger as "Logger"
    participant Cache as "traverse.cache"
    
    Engine->>Trans: new Transformation(ast, config)
    Engine->>Logger: Log start
    Engine->>Trans: execute(logger)
    Trans->>Trans: Process AST
    Trans-->>Engine: return modified: boolean
    
    alt Error occurred
        Trans-->>Engine: throw error
        Engine->>Logger: console.error(err)
    end
    
    Engine->>Logger: Log result
    
    alt rebuildScopeTree = true
        Engine->>Cache: clear()
    end
```

**Sources:** [src/deobfuscator/deobfuscator.ts:64-100]()

## Configuration Integration

The engine integrates with the configuration system to control which transformations are enabled and their individual settings.

### Configuration Filtering

```typescript
// Filter transformations based on configuration
let types = this.transformationTypes.filter(t => this.config[t.properties.key].isEnabled);
```

The engine accesses transformation-specific configuration through the transformation's `properties.key` field, which maps to configuration keys defined in the `Config` type.

**Sources:** [src/deobfuscator/deobfuscator.ts:55](), [src/deobfuscator/transformations/config.ts:3-16]()

## Error Handling and Logging

The engine provides comprehensive logging and graceful error handling to maintain robustness during deobfuscation.

### Logging System

| Log Level | Trigger | Format |
|-----------|---------|--------|
| Pass Start | Each iteration | `[timestamp]: Starting pass N` |
| Transformation Start | Each transformation | `[timestamp]: Executing TransformationName` |
| Transformation Result | Each transformation | `[timestamp]: Executed TransformationName, modified boolean` |
| Error | Exception during transformation | `console.error(err)` |

Logging can be disabled by setting `config.silent = true`.

### Error Recovery

When a transformation throws an exception:
1. Error is caught and logged via `console.error()`
2. The `modified` flag remains `false` for that transformation
3. Execution continues with the next transformation
4. The iteration continues normally

**Sources:** [src/deobfuscator/deobfuscator.ts:61-95]()

## Performance Considerations

The engine includes several performance optimizations and safeguards:

### Iteration Limits

- **Maximum Iterations**: 50 passes maximum to prevent infinite loops
- **Early Termination**: Execution stops when no transformations modify the AST
- **Progress Tracking**: Each pass tracks whether any modifications occurred

### Cache Management

The engine clears Babel's traversal cache when transformations require scope tree rebuilding:

```typescript
private clearCache(): void {
    (traverse as any).cache.clear();
}
```

This ensures accurate scope analysis for transformations that fundamentally alter the AST structure.

### Code Generation

Final code generation uses minimal JavaScript escaping for optimal output:

```typescript
return generate(this.ast, { jsescOption: { minimal: true } }).code;
```

**Sources:** [src/deobfuscator/deobfuscator.ts:38](), [src/deobfuscator/deobfuscator.ts:97-99](), [src/deobfuscator/deobfuscator.ts:108](), [src/deobfuscator/deobfuscator.ts:115-117]()

---

# Page: Entry Points

# Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/index.ts](src/index.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



This document covers the three primary entry points that provide user access to the deobfuscation system: the command-line interface (CLI), web interface, and programmatic API. Each entry point provides a different method of interaction while utilizing the same core deobfuscation engine.

For information about the core deobfuscation engine that these entry points utilize, see [Deobfuscation Engine](#2.1). For details about configuration options available through these interfaces, see [Configuration System](#2.3).

## Entry Point Architecture

The system provides three distinct entry points, each tailored for different usage scenarios:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Interface<br/>src/cli.ts"]
        WEB["Web Interface<br/>src/webpackEntry.ts"] 
        API["Programmatic API<br/>src/index.ts"]
    end
    
    subgraph "Input Processing"
        FS["fs.readFileSync()"]
        PARAM["Function Parameters"]
        BABEL_PARSE["@babel/parser.parse()"]
    end
    
    subgraph "Core Processing"
        DEOB_CLASS["Deobfuscator"]
        EXECUTE["deobfuscator.execute()"]
    end
    
    subgraph "Output Handling"
        FS_WRITE["fs.writeFileSync()"]
        RETURN["Return String"]
        CONSOLE["console.log()"]
    end
    
    CLI --> FS
    WEB --> PARAM
    API --> PARAM
    
    FS --> BABEL_PARSE
    PARAM --> BABEL_PARSE
    
    BABEL_PARSE --> DEOB_CLASS
    DEOB_CLASS --> EXECUTE
    
    EXECUTE --> FS_WRITE
    EXECUTE --> RETURN
    EXECUTE --> CONSOLE
    
    CLI --> FS_WRITE
    CLI --> CONSOLE
    WEB --> RETURN
    API --> RETURN
```

**Sources:** [src/cli.ts:1-31](), [src/webpackEntry.ts:1-19](), [src/index.ts:1-19]()

## Command Line Interface

The CLI provides a command-line tool for batch processing of obfuscated JavaScript files. The implementation uses the `commander` library for argument parsing and file system operations.

### CLI Implementation Details

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Entry Script | `src/cli.ts` | Main CLI script with shebang |
| Argument Parser | `commander.program` | Handles command-line arguments |
| File Input | `fs.readFileSync(input)` | Reads source file |
| File Output | `fs.writeFileSync(options.output, output)` | Writes deobfuscated result |

The CLI accepts the following interface:

```
<input_path> -o [output_path] [-s|--silent]
```

### CLI Execution Flow

```mermaid
flowchart TD
    START["CLI Invocation"] --> PARSE_ARGS["commander.program.parse()"]
    PARSE_ARGS --> READ_FILE["fs.readFileSync(input)"]
    READ_FILE --> PARSE_AST["parse(source, {sourceType: 'unambiguous'})"]
    PARSE_AST --> CREATE_DEOB["new Deobfuscator(ast, config)"]
    CREATE_DEOB --> EXECUTE["deobfuscator.execute()"]
    EXECUTE --> WRITE_FILE["fs.writeFileSync(options.output, output)"]
    WRITE_FILE --> LOG_SUCCESS["console.log() (if not silent)"]
    LOG_SUCCESS --> END["Process Exit"]
```

**Sources:** [src/cli.ts:17-28]()

The CLI configuration merges `defaultConfig` with runtime options, specifically the `silent` flag for suppressing console output [src/cli.ts:21]().

## Web Interface

The web interface entry point provides a function specifically designed for browser environments and webpack bundling. This entry point is optimized for integration with web-based tools.

### Web Interface Implementation

The `webpackEntry.ts` exports a single `deobfuscate` function with the following signature:

```typescript
function deobfuscate(source: string, config: Config): string
```

Key characteristics:
- **No file system operations**: Works entirely with string inputs and outputs
- **Explicit configuration**: Requires a `Config` object parameter
- **Synchronous execution**: Returns the deobfuscated string directly

```mermaid
graph LR
    INPUT["Source String"] --> PARSE["parse(source, {sourceType: 'unambiguous'})"]
    CONFIG["Config Object"] --> DEOB["new Deobfuscator(ast, config)"]
    PARSE --> DEOB
    DEOB --> EXEC["deobfuscator.execute()"]
    EXEC --> OUTPUT["Deobfuscated String"]
```

**Sources:** [src/webpackEntry.ts:11-17]()

## Programmatic API

The programmatic API provides the most flexible entry point for integration into other JavaScript applications and libraries. It serves as the main export from the package.

### API Implementation Details

The `index.ts` file exports a `deobfuscate` function with optional configuration:

```typescript
function deobfuscate(source: string, config: Config = defaultConfig): string
```

Key features:
- **Default configuration**: Falls back to `defaultConfig` when no config provided
- **Simple parsing**: Uses `parse(source)` without additional options
- **Library-friendly**: Designed for npm package consumption

### API Configuration Handling

```mermaid
graph TD
    CALL["deobfuscate(source, config?)"] --> CHECK{"config provided?"}
    CHECK -->|Yes| USE_CONFIG["Use provided config"]
    CHECK -->|No| USE_DEFAULT["Use defaultConfig"]
    USE_CONFIG --> PARSE["parse(source)"]
    USE_DEFAULT --> PARSE
    PARSE --> CREATE["new Deobfuscator(ast, config)"]
    CREATE --> EXECUTE["deobfuscator.execute()"]
    EXECUTE --> RETURN["return output"]
```

**Sources:** [src/index.ts:11-17]()

## Common Execution Pattern

All three entry points follow the same core execution pattern, differing only in input/output handling and configuration management:

| Step | CLI | Web Interface | API |
|------|-----|---------------|-----|
| **Input** | File system read | Function parameter | Function parameter |
| **Parsing** | `{sourceType: 'unambiguous'}` | `{sourceType: 'unambiguous'}` | Default options |
| **Configuration** | `defaultConfig + {silent: boolean}` | Required parameter | Optional parameter with default |
| **Processing** | `new Deobfuscator(ast, config).execute()` | `new Deobfuscator(ast, config).execute()` | `new Deobfuscator(ast, config).execute()` |
| **Output** | File system write + console log | Return string | Return string |

### Shared Dependencies

All entry points depend on the same core modules:

- `@babel/parser` for AST parsing
- `Deobfuscator` class for processing
- `Config` types and `defaultConfig` for configuration

**Sources:** [src/cli.ts:2-6](), [src/webpackEntry.ts:1-3](), [src/index.ts:1-3]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/deobfuscator.ts](src/deobfuscator/deobfuscator.ts)
- [src/deobfuscator/transformations/config.ts](src/deobfuscator/transformations/config.ts)

</details>



The Configuration System controls which transformation modules are enabled and how they behave during the deobfuscation process. It provides a centralized way to configure all transformations and control the overall behavior of the deobfuscation pipeline.

For information about how transformations are executed, see [Deobfuscation Engine](#2.1). For details about individual transformation modules, see [Transformation Modules](#3).

## Configuration Structure

The configuration system is built around two main types: `Config` and `TransformationConfig`. The `Config` type maps each transformation to its specific configuration and includes global settings.

```mermaid
graph TB
    Config["Config Type"] --> Silent["silent: boolean"]
    Config --> TransformationKeys["TransformationKey mappings"]
    
    TransformationKeys --> OS["objectSimplification"]
    TransformationKeys --> OP["objectPacking"] 
    TransformationKeys --> PFI["proxyFunctionInlining"]
    TransformationKeys --> SR["stringRevealing"]
    TransformationKeys --> ES["expressionSimplification"]
    TransformationKeys --> CP["constantPropagation"]
    TransformationKeys --> RR["reassignmentRemoval"]
    TransformationKeys --> SS["sequenceSplitting"]
    TransformationKeys --> CFR["controlFlowRecovery"]
    TransformationKeys --> DBR["deadBranchRemoval"]
    TransformationKeys --> ATR["antiTamperRemoval"]
    TransformationKeys --> UVR["unusedVariableRemoval"]
    TransformationKeys --> PS["propertySimplification"]
    
    OS --> TransformationConfig1["TransformationConfig"]
    OP --> TransformationConfig2["TransformationConfig"]
    PFI --> TransformationConfig3["TransformationConfig"]
    
    TransformationConfig1 --> IsEnabled1["isEnabled: boolean"]
    TransformationConfig1 --> UnsafeReplace["unsafeReplace?: boolean"]
```

Sources: [src/deobfuscator/transformations/config.ts:1-21]()

## Transformation Keys

The `TransformationKey` type defines all available transformation modules that can be configured. Each key corresponds to a specific transformation class and its behavior.

| Transformation Key | Corresponding Class | Purpose |
|-------------------|-------------------|---------|
| `objectSimplification` | `ObjectSimplifier` | Simplifies object structures |
| `objectPacking` | `ObjectPacker` | Unpacks compressed objects |
| `proxyFunctionInlining` | `ProxyFunctionInliner` | Inlines proxy function calls |
| `stringRevealing` | `StringRevealer` | Reveals obfuscated strings |
| `expressionSimplification` | `ExpressionSimplifier` | Simplifies complex expressions |
| `constantPropagation` | `ConstantPropgator` | Propagates constant values |
| `reassignmentRemoval` | `ReassignmentRemover` | Removes unnecessary reassignments |
| `sequenceSplitting` | `SequenceSplitter` | Splits sequence expressions |
| `controlFlowRecovery` | `ControlFlowRecoverer` | Recovers control flow |
| `deadBranchRemoval` | `DeadBranchRemover` | Removes dead code branches |
| `antiTamperRemoval` | `AntiTamperRemover` | Removes anti-tamper checks |
| `unusedVariableRemoval` | `UnusedVariableRemover` | Removes unused variables |
| `propertySimplification` | `PropertySimplifier` | Simplifies property access |

Sources: [src/deobfuscator/transformations/config.ts:3-16]()

## Default Configuration

The `defaultConfig` provides sensible defaults for all transformations. All transformations are enabled by default, with logging enabled.

```mermaid
graph LR
    DefaultConfig["defaultConfig"] --> GlobalSettings["Global Settings"]
    DefaultConfig --> TransformationSettings["Transformation Settings"]
    
    GlobalSettings --> SilentFalse["silent: false"]
    
    TransformationSettings --> AllEnabled["All transformations"]
    AllEnabled --> IsEnabledTrue["isEnabled: true"]
    
    TransformationSettings --> ObjectSimplification["objectSimplification"]
    ObjectSimplification --> UnsafeReplaceTrue["unsafeReplace: true"]
```

The `objectSimplification` transformation includes an additional `unsafeReplace` property that allows more aggressive simplification when enabled.

Sources: [src/deobfuscator/transformations/config.ts:22-64]()

## Configuration Usage in Deobfuscator

The `Deobfuscator` class uses the configuration system to control transformation execution. The configuration determines which transformations run and provides transformation-specific settings.

### Configuration Integration Flow

```mermaid
flowchart TD
    Constructor["Deobfuscator constructor"] --> ConfigParam["config: Config = defaultConfig"]
    ConfigParam --> StoredConfig["this.config: Config"]
    
    Execute["execute() method"] --> FilterTransformations["Filter enabled transformations"]
    FilterTransformations --> ConfigCheck["this.config[t.properties.key].isEnabled"]
    
    ConfigCheck --> EnabledTypes["enabled transformation types"]
    EnabledTypes --> CreateInstance["new type(ast, transformationConfig)"]
    
    CreateInstance --> GetTransformationConfig["this.config[type.properties.key]"]
    GetTransformationConfig --> PassToTransformation["Pass config to transformation"]
    
    StoredConfig --> SilentCheck["Check this.config.silent"]
    SilentCheck --> ConditionalLogging["Conditional console.log"]
```

Sources: [src/deobfuscator/deobfuscator.ts:45-48](), [src/deobfuscator/deobfuscator.ts:55](), [src/deobfuscator/deobfuscator.ts:65-66]()

### Transformation Filtering

The deobfuscator filters transformation types based on their enabled status:

```typescript
let types = this.transformationTypes.filter(t => this.config[t.properties.key].isEnabled);
```

This line at [src/deobfuscator/deobfuscator.ts:55]() determines which transformations will execute during the deobfuscation process.

### Configuration Access Pattern

For each enabled transformation, the deobfuscator:

1. Retrieves the transformation-specific configuration: `this.config[type.properties.key]`
2. Creates a new transformation instance with the AST and configuration
3. Passes the configuration to the transformation constructor

Sources: [src/deobfuscator/deobfuscator.ts:65-66]()

## Global Configuration Properties

### Silent Mode

The `silent` property controls logging output throughout the deobfuscation process. When `silent` is `false` (default), the deobfuscator logs:

- Pass iteration numbers
- Individual transformation execution status
- Transformation completion status with modification results

The silent mode check appears at multiple points:
- [src/deobfuscator/deobfuscator.ts:61-63](): Pass start logging
- [src/deobfuscator/deobfuscator.ts:68-74](): Transformation start logging  
- [src/deobfuscator/deobfuscator.ts:89-95](): Transformation completion logging

Sources: [src/deobfuscator/deobfuscator.ts:61-95]()

## Configuration Extension

The configuration system is designed to be extensible. New transformations can be added by:

1. Adding a new key to `TransformationKey` type
2. Adding the corresponding configuration to the `Config` type
3. Adding default values to `defaultConfig`
4. Implementing the transformation with appropriate `properties.key` matching the configuration key

Sources: [src/deobfuscator/transformations/config.ts:1-64]()

---

# Page: Transformation Modules

# Transformation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/variable.ts](src/deobfuscator/helpers/variable.ts)
- [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts](src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts)
- [src/deobfuscator/transformations/strings/stringRevealer.ts](src/deobfuscator/transformations/strings/stringRevealer.ts)
- [src/deobfuscator/transformations/variables/constantPropagator.ts](src/deobfuscator/transformations/variables/constantPropagator.ts)

</details>



This document covers the modular transformation system that implements individual deobfuscation techniques. Each transformation module is responsible for detecting and reversing specific obfuscation patterns applied by obfuscator.io.

For information about how transformations are orchestrated and configured, see [Configuration System](#2.3). For implementation details of specific transformation categories, see [String Transformations](#3.1), [Variable Transformations](#3.2), [Expression Transformations](#3.3), [Object Transformations](#3.4), [Control Flow Transformations](#3.5), and [Security Transformations](#3.6).

## Base Transformation Architecture

All transformation modules inherit from the abstract `Transformation` class and follow a consistent interface pattern. Each transformation defines static properties and implements the core execution logic.

```mermaid
classDiagram
    class Transformation {
        <<abstract>>
        +ast: t.File
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean*
        +hasChanged(): boolean
        +setChanged(): void
    }
    
    class TransformationProperties {
        +key: string
        +rebuildScopeTree: boolean
    }
    
    class StringRevealer {
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean
        -isDirectStringArrayDeclarator(node): boolean
        -isStringArrayFunction(node): boolean
        -isBasicStringArrayWrapper(node, arrayName): boolean
    }
    
    class ConstantPropgator {
        +static properties: TransformationProperties  
        +execute(log: LogFunction): boolean
    }
    
    class ProxyFunctionInliner {
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean
    }
    
    Transformation <|-- StringRevealer
    Transformation <|-- ConstantPropgator
    Transformation <|-- ProxyFunctionInliner
    Transformation --> TransformationProperties
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:21-25](), [src/deobfuscator/transformations/variables/constantPropagator.ts:7-11](), [src/deobfuscator/transformations/transformation.ts]()

## Transformation Pipeline Flow

The deobfuscation engine runs transformations in a specific order within iterative passes. Each transformation can create opportunities for subsequent transformations to make additional improvements.

```mermaid
flowchart TD
    START["Iteration Start"] --> UNUSED["UnusedVariableRemover"]
    UNUSED --> CONST["ConstantPropgator"]
    CONST --> REASSIGN["ReassignmentRemover"] 
    REASSIGN --> DEAD["DeadBranchRemover"]
    DEAD --> OBJ_PACK["ObjectPacker"]
    OBJ_PACK --> PROXY_FUNC["ProxyFunctionInliner"]
    PROXY_FUNC --> EXPR_SIMP["ExpressionSimplifier"]
    EXPR_SIMP --> SEQ_SPLIT["SequenceSplitter"]
    SEQ_SPLIT --> CTRL_FLOW["ControlFlowRecoverer"]
    CTRL_FLOW --> PROP_SIMP["PropertySimplifier"]
    PROP_SIMP --> ANTI_TAMP["AntiTamperRemover"]
    ANTI_TAMP --> OBJ_SIMP["ObjectSimplifier"]
    OBJ_SIMP --> STR_REV["StringRevealer"]
    
    STR_REV --> CHECK{"hasChanged() && iterations < 50"}
    CHECK -->|"true"| START
    CHECK -->|"false"| END["Pipeline Complete"]
    
    subgraph "Variable Analysis"
        CONST
        REASSIGN
        UNUSED
    end
    
    subgraph "String Processing"
        STR_REV
        PROXY_FUNC
    end
    
    subgraph "Structure Cleanup"
        EXPR_SIMP
        SEQ_SPLIT
        CTRL_FLOW
        OBJ_SIMP
    end
```

Sources: [src/deobfuscator/deobfuscator.ts]()

## Module Structure and Properties

Each transformation module defines static properties that control its behavior and integration with the deobfuscation engine.

| Property | Type | Purpose | Example Values |
|----------|------|---------|----------------|
| `key` | `string` | Unique identifier for configuration | `'stringRevealing'`, `'constantPropagation'` |
| `rebuildScopeTree` | `boolean` | Whether to rebuild scope after execution | `true` for most transformations |

```mermaid
graph LR
    subgraph "String Module"
        STR_PROPS["TransformationProperties<br/>key: 'stringRevealing'<br/>rebuildScopeTree: true"]
        STR_CLASS["StringRevealer"]
        STR_PROPS --> STR_CLASS
    end
    
    subgraph "Variable Module"  
        VAR_PROPS["TransformationProperties<br/>key: 'constantPropagation'<br/>rebuildScopeTree: true"]
        VAR_CLASS["ConstantPropgator"]
        VAR_PROPS --> VAR_CLASS
    end
    
    subgraph "Proxy Module"
        PROXY_HELPER["ProxyFunction<br/>ProxyFunctionVariable<br/>isProxyFunctionExpression()"]
        PROXY_CLASS["ProxyFunctionInliner"]
        PROXY_HELPER --> PROXY_CLASS
    end
    
    subgraph "Helper System"
        VAR_HELPER["ConstantVariable<br/>findConstantVariable()<br/>ConstantDeclarationVariable<br/>ConstantAssignmentVariable"]
        DECODE_HELPER["BasicStringDecoder<br/>Rc4StringDecoder<br/>Base64StringDecoder"]
    end
    
    STR_CLASS --> DECODE_HELPER
    VAR_CLASS --> VAR_HELPER
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:22-25](), [src/deobfuscator/transformations/variables/constantPropagator.ts:8-11](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:125-135]()

## Variable Analysis Foundation

The transformation system relies heavily on variable analysis to safely identify constants and track usage patterns. The `ConstantVariable` hierarchy provides the foundation for multiple transformations.

```mermaid
classDiagram
    class ConstantVariable~T~ {
        <<abstract>>
        +name: string
        +binding: Binding
        +expression: T
        +remove(): void*
    }
    
    class ConstantDeclarationVariable~T~ {
        -declaratorPath: NodePath~t.Node~
        +remove(): void
    }
    
    class ConstantAssignmentVariable~T~ {
        -declaratorPath: NodePath~t.Node~
        -assignmentPath: NodePath~t.AssignmentExpression~
        +remove(): void
    }
    
    class findConstantVariable {
        <<function>>
        +findConstantVariable~T~(path, isType, canBeFunction): ConstantVariable~T~ | undefined
    }
    
    ConstantVariable <|-- ConstantDeclarationVariable
    ConstantVariable <|-- ConstantAssignmentVariable
    findConstantVariable --> ConstantVariable
```

The `findConstantVariable` function analyzes AST paths to detect three patterns:
- Variable declarators with immediate initialization: `var x = 5;`
- Function declarations (when `canBeFunction` is true): `function f() { ... }`  
- Assignment expressions to uninitialized variables: `x = 5;` where `x` was declared without a value

Sources: [src/deobfuscator/helpers/variable.ts:4-25](), [src/deobfuscator/helpers/variable.ts:100-143](), [src/deobfuscator/transformations/variables/constantPropagator.ts:23-24]()

## Proxy Function System

The proxy function transformation handles function wrappers that simply forward calls to other functions or return simple expressions. The system uses type guards and expression validation to ensure safe inlining.

```mermaid
graph TD
    DETECT["isProxyFunctionExpression()"] --> VALIDATE["isProxyValue()"]
    VALIDATE --> CREATE["ProxyFunction / ProxyFunctionVariable"]
    CREATE --> REPLACE["getReplacement()"]
    REPLACE --> INLINE["replaceParameters()"]
    
    subgraph "Pattern Detection"
        DETECT
        ARROW["Arrow Function:<br/>params => expression"]
        BLOCK["Block Function:<br/>function(params) { return expression; }"]
        ARROW --> DETECT
        BLOCK --> DETECT
    end
    
    subgraph "Safety Validation"
        VALIDATE
        NO_SEQ["No SequenceExpression"]
        NO_ASSIGN["No AssignmentExpression"] 
        NO_FUNC["No nested Functions"]
        NO_SEQ --> VALIDATE
        NO_ASSIGN --> VALIDATE
        NO_FUNC --> VALIDATE
    end
    
    subgraph "Replacement Process"
        REPLACE
        COPY["copyExpression()"]
        PARAM_MAP["Parameter → Argument mapping"]
        COPY --> REPLACE
        PARAM_MAP --> INLINE
    end
```

Sources: [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:20-34](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:41-56](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:76-84]()

## Change Tracking and Iteration Control

Transformations use a change tracking system to determine when the iterative deobfuscation process should continue. Each transformation calls `setChanged()` when it modifies the AST, and the engine checks `hasChanged()` to decide whether to run another iteration.

The transformation execution pattern follows this structure:

1. **AST Traversal**: Use `traverse(this.ast, { ... })` to visit nodes
2. **Pattern Detection**: Apply type guards and structural checks
3. **Safe Modification**: Verify scope and binding constraints  
4. **Change Notification**: Call `this.setChanged()` when modifications occur
5. **Result Reporting**: Return `this.hasChanged()` to indicate success

This pattern ensures transformations can build upon each other's work across multiple iterations while maintaining code correctness.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:34-305](), [src/deobfuscator/transformations/variables/constantPropagator.ts:20-48](), [src/deobfuscator/transformations/transformation.ts]()

---

# Page: String Transformations

# String Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input/source.js](input/source.js)
- [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts](src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts)
- [src/deobfuscator/transformations/strings/stringRevealer.ts](src/deobfuscator/transformations/strings/stringRevealer.ts)

</details>



String transformations constitute the most complex transformation subsystem in the deobfuscator, responsible for revealing obfuscated strings that have been concealed through various encoding schemes, string arrays, and wrapper functions. This system handles the detection and reversal of string obfuscation patterns commonly used by obfuscator.io.

For information about other transformation types, see [Variable Transformations](#3.2), [Expression Transformations](#3.3), and [Object Transformations](#3.4).

## System Overview

The string transformation system operates through the primary `StringRevealer` class, which orchestrates the detection of obfuscated string patterns and applies appropriate decoders to reveal the original string values. The system supports multiple obfuscation techniques including direct string arrays, function-based string arrays, wrapper functions with various encoding schemes, and string array rotation.

**Primary Components**
```mermaid
graph TB
    StringRevealer["StringRevealer<br/>(Main Transformation)"]
    
    subgraph "Detection Methods"
        isDirectStringArrayDeclarator["isDirectStringArrayDeclarator()"]
        isStringArrayFunction["isStringArrayFunction()"]
        isBasicStringArrayWrapper["isBasicStringArrayWrapper()"]
        isComplexStringArrayWrapper["isComplexStringArrayWrapper()"]
        isComplexDirectStringArrayWrapper["isComplexDirectStringArrayWrapper()"]
        isRotateStringArrayCall["isRotateStringArrayCall()"]
    end
    
    subgraph "Decoders"
        BasicStringDecoder["BasicStringDecoder"]
        Rc4StringDecoder["Rc4StringDecoder"] 
        Base64StringDecoder["Base64StringDecoder"]
    end
    
    subgraph "Pattern Matching"
        BASE_64_WRAPPER_REGEX["BASE_64_WRAPPER_REGEX"]
        RC4_WRAPPER_REGEX["RC4_WRAPPER_REGEX"]
    end
    
    StringRevealer --> isDirectStringArrayDeclarator
    StringRevealer --> isStringArrayFunction
    StringRevealer --> isBasicStringArrayWrapper
    StringRevealer --> isComplexStringArrayWrapper
    StringRevealer --> isComplexDirectStringArrayWrapper
    StringRevealer --> isRotateStringArrayCall
    
    isBasicStringArrayWrapper --> BasicStringDecoder
    isComplexStringArrayWrapper --> BASE_64_WRAPPER_REGEX
    isComplexStringArrayWrapper --> RC4_WRAPPER_REGEX
    isComplexDirectStringArrayWrapper --> BASE_64_WRAPPER_REGEX
    isComplexDirectStringArrayWrapper --> RC4_WRAPPER_REGEX
    
    BASE_64_WRAPPER_REGEX --> Base64StringDecoder
    BASE_64_WRAPPER_REGEX --> Rc4StringDecoder
    RC4_WRAPPER_REGEX --> Rc4StringDecoder
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:1-631]()

## String Array Detection

The system identifies two primary patterns for string array declarations: direct string arrays and function-based string arrays.

### Direct String Arrays

Direct string arrays are variable declarations that contain an array of string literals. The `isDirectStringArrayDeclarator` method identifies these patterns.

**Detection Pattern:**
```mermaid
graph LR
    VariableDeclarator["t.VariableDeclarator"] --> Identifier["t.Identifier (id)"]
    VariableDeclarator --> ArrayExpression["t.ArrayExpression (init)"]
    ArrayExpression --> StringLiterals["All elements are t.StringLiteral"]
```

### Function-Based String Arrays

Function-based string arrays are more complex patterns where the string array is created within a function, either as an explicit array or by splitting a string.

**Detection Pattern:**
```mermaid
graph TB
    FunctionDeclaration["t.FunctionDeclaration"] --> BlockStatement["t.BlockStatement (body)"]
    BlockStatement --> ArrayDeclaration["String Array Declaration<br/>(explicit or split)"]
    BlockStatement --> FunctionExpression["Function Expression<br/>(returns array element)"]
    BlockStatement --> ReturnStatement["Return Statement<br/>(calls function)"]
    
    ArrayDeclaration --> ExplicitArray["t.ArrayExpression with<br/>t.StringLiteral elements"]
    ArrayDeclaration --> SplitString["t.CallExpression<br/>string.split(separator)"]
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:313-367]()

## Wrapper Function Detection

Wrapper functions are intermediate functions that decode string array elements using various algorithms. The system detects three types of wrapper functions.

### Basic String Array Wrapper

Basic wrappers perform simple offset-based indexing into the string array without additional encoding.

**Structure Pattern:**
```mermaid
graph TB
    BasicWrapper["Basic String Wrapper Function"] --> CallStringArray["Call String Array Function"]
    BasicWrapper --> OffsetFunction["Inner Function with Offset Logic"]
    BasicWrapper --> ReturnCall["Return Function Call"]
    
    OffsetFunction --> OffsetCalculation["Binary Expression<br/>(param +/- numeric offset)"]
    OffsetFunction --> ArrayAccess["Array Member Access"]
    OffsetFunction --> ReturnElement["Return Array Element"]
```

### Complex String Array Wrapper

Complex wrappers include additional decoding logic for Base64 or RC4 encryption. These are detected using regex patterns and structural analysis.

**Detection Flow:**
```mermaid
graph TB
    ComplexWrapper["Complex Wrapper Detection"] --> StructureCheck["Structure Validation<br/>(3 body statements, if statements)"]
    StructureCheck --> RegexTest["Regex Pattern Matching"]
    
    RegexTest --> Base64Test["BASE_64_WRAPPER_REGEX<br/>indexOf pattern"]
    RegexTest --> RC4Test["RC4_WRAPPER_REGEX<br/>XOR cipher pattern"]
    
    Base64Test --> Base64AndRC4["Both patterns?"]
    Base64AndRC4 -->|Yes| Rc4StringDecoder
    Base64AndRC4 -->|No| Base64StringDecoder
    
    RC4Test --> Rc4StringDecoder
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:375-487](), [src/deobfuscator/transformations/strings/stringRevealer.ts:15-19]()

## String Decoders

Three decoder classes handle different encoding schemes used in string obfuscation.

| Decoder Class | Purpose | Detection Method |
|---------------|---------|------------------|
| `BasicStringDecoder` | Simple offset-based access | Basic wrapper structure |
| `Base64StringDecoder` | Base64 encoded strings | `BASE_64_WRAPPER_REGEX` pattern |
| `Rc4StringDecoder` | RC4 encrypted strings | `RC4_WRAPPER_REGEX` pattern |

### Decoder Selection Logic

```mermaid
graph TB
    WrapperDetected["Wrapper Function Detected"] --> WrapperType{"Wrapper Type?"}
    
    WrapperType -->|Basic| BasicDecoder["BasicStringDecoder<br/>(offset only)"]
    WrapperType -->|Complex| GenerateSource["generate(functionNode).code"]
    
    GenerateSource --> TestBase64["Test BASE_64_WRAPPER_REGEX"]
    TestBase64 -->|Match| TestRC4["Test RC4_WRAPPER_REGEX"]
    TestBase64 -->|No Match| UnknownWrapper["Log: Unknown wrapper type"]
    
    TestRC4 -->|Match| RC4Decoder["Rc4StringDecoder<br/>(Base64 + RC4)"]
    TestRC4 -->|No Match| Base64Decoder["Base64StringDecoder<br/>(Base64 only)"]
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:84-132](), [src/deobfuscator/helpers/strings/decoders/basicStringDecoder.ts](), [src/deobfuscator/helpers/strings/decoders/rc4StringDecoder.ts](), [src/deobfuscator/helpers/strings/decoders/base64StringDecoder.ts]()

## String Array Rotation

String array rotation is an anti-analysis technique where the string array elements are shuffled after initialization. The system detects rotation calls and applies the rotation algorithm to maintain correct string-to-index mappings.

### Rotation Call Detection

The `isRotateStringArrayCall` method identifies function expressions that rotate string arrays using various loop structures.

**Supported Rotation Patterns:**
```mermaid
graph TB
    RotationCall["Rotation Function Call"] --> FunctionExpression["t.FunctionExpression"]
    FunctionExpression --> LoopType{"Loop Structure?"}
    
    LoopType -->|ForStatement| ForLoop["For loop with<br/>t.BooleanLiteral(true) test"]
    LoopType -->|WhileStatement| WhileLoop["While loop with<br/>t.BooleanLiteral(true) test"]
    LoopType -->|WhileWithTry| WhileTry["While loop containing<br/>t.TryStatement"]
    
    ForLoop --> RotationLogic["Rotation Logic Execution"]
    WhileLoop --> RotationLogic
    WhileTry --> RotationLogic
```

### Rotation Execution

When a rotation call is detected, the `rotateStringArray` function from the rotation helper is invoked to apply the transformation to the string array and update decoder mappings.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:539-587](), [src/deobfuscator/transformations/strings/stringRevealer.ts:218-236](), [src/deobfuscator/helpers/strings/rotation/rotation.ts]()

## Proxy Functions

Proxy functions are simple wrapper functions that return expressions or other functions. The `ProxyFunction` and `ProxyFunctionVariable` classes handle the detection and inlining of these patterns.

### Proxy Function Structure

```mermaid
graph TB
    ProxyFunction["Proxy Function"] --> FunctionCheck["t.isFunction(node)"]
    FunctionCheck --> ParamCheck["All params are t.Identifier"]
    ParamCheck --> BodyType{"Body Type?"}
    
    BodyType -->|BlockStatement| BlockBody["Single return statement<br/>with valid expression"]
    BodyType -->|Expression| ExpressionBody["Arrow function with<br/>expression body"]
    
    BlockBody --> ProxyValue["isProxyValue() validation"]
    ExpressionBody --> ProxyValue
    
    ProxyValue --> ValidProxy["Valid Proxy Function"]
```

### Proxy Value Validation

The `isProxyValue` function ensures that proxy function return values don't contain complex constructs that would make inlining unsafe.

**Forbidden Constructs:**
- `t.Function`
- `t.BlockStatement`
- `t.SequenceExpression`
- `t.AssignmentExpression`

Sources: [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:1-160]()

## Execution Flow

The `StringRevealer.execute` method orchestrates the entire string transformation process through a single AST traversal.

**Main Execution Steps:**
```mermaid
graph TB
    Execute["execute()"] --> Traverse["traverse(this.ast)"]
    Traverse --> DetectArray["Detect String Array<br/>(Direct or Function)"]
    
    DetectArray --> ExtractArray["Extract String Array Elements"]
    ExtractArray --> AnalyzeReferences["Analyze Binding References"]
    
    AnalyzeReferences --> DetectWrappers["Detect Wrapper Functions"]
    AnalyzeReferences --> DetectRotation["Detect Rotation Calls"]
    
    DetectWrappers --> CreateDecoders["Create String Decoders"]
    DetectRotation --> ApplyRotation["Apply String Array Rotation"]
    
    CreateDecoders --> ReplaceStrings["Replace String Calls with Literals"]
    ApplyRotation --> ReplaceStrings
    
    ReplaceStrings --> CleanupCheck{"All Replacements Successful?"}
    CleanupCheck -->|Yes| RemoveArtifacts["Remove String Arrays<br/>and Wrapper Functions"]
    CleanupCheck -->|No| PreserveCode["Preserve Original Code"]
    
    RemoveArtifacts --> SetChanged["setChanged()"]
```

The transformation also handles escaped string literals by clearing the `extra` property to normalize string representation.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:31-306]()

---

# Page: Variable Transformations

# Variable Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/variable.ts](src/deobfuscator/helpers/variable.ts)
- [src/deobfuscator/transformations/expressions/expressionSimplifier.ts](src/deobfuscator/transformations/expressions/expressionSimplifier.ts)
- [src/deobfuscator/transformations/variables/constantPropagator.ts](src/deobfuscator/transformations/variables/constantPropagator.ts)
- [src/deobfuscator/transformations/variables/reassignmentRemover.ts](src/deobfuscator/transformations/variables/reassignmentRemover.ts)
- [src/deobfuscator/transformations/variables/unusedVariableRemover.ts](src/deobfuscator/transformations/variables/unusedVariableRemover.ts)

</details>



Variable transformations analyze and optimize variable usage patterns in obfuscated JavaScript code. These transformations identify variables that hold constant values, remove unnecessary variable assignments, and eliminate unused declarations to simplify the code structure and reduce obfuscation.

For information about transforming variable-like string references, see [String Transformations](#3.1). For expression-level optimizations that may affect variables, see [Expression Transformations](#3.3).

## Overview

The variable transformation system consists of three main transformation classes that work together to clean up variable usage patterns commonly introduced by obfuscators:

| Transformation | Purpose | Key Technique |
|---|---|---|
| `ConstantPropagator` | Replaces variable references with their literal values | Constant folding |
| `ReassignmentRemover` | Eliminates unnecessary variable reassignments | Alias analysis |
| `UnusedVariableRemover` | Removes variables that are never referenced | Dead code elimination |

These transformations rely on a shared variable analysis system that can detect different patterns of constant variable declarations and assignments.

```mermaid
graph TB
    subgraph "Variable Analysis Foundation"
        findConstantVariable["findConstantVariable()"]
        ConstantVariable["ConstantVariable<T>"]
        ConstantDeclarationVariable["ConstantDeclarationVariable<T>"]
        ConstantAssignmentVariable["ConstantAssignmentVariable<T>"]
    end
    
    subgraph "Transformations"
        ConstantPropagator["ConstantPropagator"]
        ReassignmentRemover["ReassignmentRemover"] 
        UnusedVariableRemover["UnusedVariableRemover"]
    end
    
    findConstantVariable --> ConstantVariable
    ConstantVariable --> ConstantDeclarationVariable
    ConstantVariable --> ConstantAssignmentVariable
    
    ConstantDeclarationVariable --> ConstantPropagator
    ConstantDeclarationVariable --> ReassignmentRemover
    ConstantAssignmentVariable --> ConstantPropagator
    ConstantAssignmentVariable --> ReassignmentRemover
    
    UnusedVariableRemover --> findConstantVariable
```

**Variable Transformation Architecture**

Sources: [src/deobfuscator/transformations/variables/constantPropagator.ts:1-68](), [src/deobfuscator/transformations/variables/reassignmentRemover.ts:1-96](), [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:1-88](), [src/deobfuscator/helpers/variable.ts:1-193]()

## Variable Analysis System

The foundation of variable transformations is the variable analysis system in [src/deobfuscator/helpers/variable.ts:1-193](). This system provides the infrastructure for detecting and categorizing different types of constant variables.

### Constant Variable Types

The system models constant variables using an inheritance hierarchy:

```mermaid
classDiagram
    class ConstantVariable~T~ {
        <<abstract>>
        +string name
        +Binding binding
        +T expression
        +remove() void*
    }
    
    class ConstantDeclarationVariable~T~ {
        -NodePath declaratorPath
        +remove() void
    }
    
    class ConstantAssignmentVariable~T~ {
        -NodePath declaratorPath
        -NodePath assignmentPath
        +remove() void
    }
    
    ConstantVariable~T~ <|-- ConstantDeclarationVariable~T~
    ConstantVariable~T~ <|-- ConstantAssignmentVariable~T~
```

**Constant Variable Class Hierarchy**

- **`ConstantDeclarationVariable`**: Variables declared and initialized in one statement (e.g., `var x = 5;`)
- **`ConstantAssignmentVariable`**: Variables declared without initialization, then assigned once (e.g., `var x; x = 5;`)

Sources: [src/deobfuscator/helpers/variable.ts:4-91]()

### Variable Detection Logic

The `findConstantVariable` function [src/deobfuscator/helpers/variable.ts:100-143]() implements the core detection logic:

```mermaid
flowchart TD
    Input["AST Path + Type Check Function"] --> CheckDeclarator{"Is VariableDeclarator?"}
    CheckDeclarator -->|Yes| CheckInit{"Has initializer of correct type?"}
    CheckInit -->|Yes| CheckBinding1{"Is binding constant?"}
    CheckBinding1 -->|Yes| ReturnDeclaration["Return ConstantDeclarationVariable"]
    
    CheckDeclarator -->|No| CheckFunction{"Is FunctionDeclaration?"}
    CheckFunction -->|Yes| CheckFuncBinding{"Is binding constant?"}
    CheckFuncBinding -->|Yes| ReturnFunction["Return ConstantDeclarationVariable"]
    
    CheckFunction -->|No| CheckAssignment{"Is AssignmentExpression?"}
    CheckAssignment -->|Yes| CheckAssignmentBinding{"Is assigned binding constant?"}
    CheckAssignmentBinding -->|Yes| ReturnAssignment["Return ConstantAssignmentVariable"]
    
    CheckInit -->|No| ReturnUndefined["Return undefined"]
    CheckBinding1 -->|No| ReturnUndefined
    CheckFuncBinding -->|No| ReturnUndefined
    CheckAssignmentBinding -->|No| ReturnUndefined
    CheckAssignment -->|No| ReturnUndefined
```

**Variable Detection Flow**

Sources: [src/deobfuscator/helpers/variable.ts:100-193]()

## Constant Propagation

The `ConstantPropagator` class [src/deobfuscator/transformations/variables/constantPropagator.ts:7-52]() replaces variable references with their literal values when the variable holds a constant.

### Operation Process

1. **Detection**: Uses `findConstantVariable` with `isLiteral` type guard to find variables holding literals
2. **Safety Check**: For `ConstantAssignmentVariable` instances, ensures parameters assigned within branches are not propagated unsafely
3. **Propagation**: Replaces all references to the variable with copies of the literal value
4. **Cleanup**: Removes the variable declaration

### Supported Literal Types

The transformation only propagates safe literal types, excluding regular expressions due to potential side effects:

```typescript
type Literal = Exclude<t.Literal, t.RegExpLiteral>;
```

Sources: [src/deobfuscator/transformations/variables/constantPropagator.ts:17-51](), [src/deobfuscator/transformations/variables/constantPropagator.ts:54-67]()

## Reassignment Removal

The `ReassignmentRemover` class [src/deobfuscator/transformations/variables/reassignmentRemover.ts:6-95]() eliminates variables that are assigned to other variables, replacing the assigned variable with direct references to the original.

### Advanced Safety Checks

The transformation includes sophisticated safety analysis:

```mermaid
graph TD
    FindVariable["Find constant variable with identifier"] --> CheckSameName{"Same name as expression?"}
    CheckSameName -->|Yes| Skip["Skip transformation"]
    CheckSameName -->|No| CheckTargetBinding{"Check target variable binding"}
    
    CheckTargetBinding --> IsConstant{"Is target constant?"}
    IsConstant -->|Yes| Proceed["Proceed with transformation"]
    IsConstant -->|No| CheckViolations{"Single constant violation?"}
    
    CheckViolations -->|Yes| CheckViolationType{"Is uninitialized declarator OR excluded violation?"}
    CheckViolationType -->|Yes| Proceed
    CheckViolationType -->|No| Skip
    CheckViolations -->|No| Skip
    
    Proceed --> ReplaceReferences["Replace all references"]
    ReplaceReferences --> RemoveDeclarations["Remove original declarations"]
```

**Reassignment Removal Safety Analysis**

### Special Case Handling

The transformation includes special handling for function self-assignment patterns [src/deobfuscator/transformations/variables/reassignmentRemover.ts:84-94]():

- Detects when a function assigns to itself (common in string decoder functions)
- Treats such patterns as constant for transformation purposes

Sources: [src/deobfuscator/transformations/variables/reassignmentRemover.ts:16-76](), [src/deobfuscator/transformations/variables/reassignmentRemover.ts:78-95]()

## Unused Variable Removal

The `UnusedVariableRemover` class [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:5-87]() removes variables that are declared but never referenced.

### Removal Strategy

The transformation traverses all scopes and identifies variables that meet removal criteria:

| Criteria | Purpose |
|---|---|
| `!binding.referenced` | Variable is never used |
| `constantViolations.length == 0` | Variable is never reassigned |
| `binding.path.key != 'handler'` | Not an exception handler parameter |
| `!binding.path.isFunctionExpression()` | Not a named function expression |

### Global Variable Protection

Special protection for global variables [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:28-33]():

```javascript
if (t.isProgram(binding.scope.block) && 
    (binding.kind == 'var' || binding.kind == 'hoisted')) {
    return; // Don't remove globally exposed variables
}
```

### Pattern-Aware Removal

The transformation handles complex declaration patterns [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:45-54]():

- Skips array patterns with multiple elements: `[a, b, c]`
- Skips object patterns with multiple properties: `{x, y, z}`
- Prevents breaking destructuring assignments that declare other used variables

Sources: [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:15-86]()

## Integration with Transformation Pipeline

Variable transformations execute early in the transformation pipeline and are configured to rebuild the scope tree after execution [src/deobfuscator/transformations/variables/constantPropagator.ts:8-11](), [src/deobfuscator/transformations/variables/reassignmentRemover.ts:7-10](), [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:6-9]():

```mermaid
graph LR
    subgraph "Early Pipeline Stage"
        UnusedVariableRemover --> ConstantPropagator
        ConstantPropagator --> ReassignmentRemover
    end
    
    subgraph "Later Stages"
        ReassignmentRemover --> DeadBranchRemover["DeadBranchRemover"]
        DeadBranchRemover --> ObjectPacker["ObjectPacker"]
    end
    
    subgraph "Scope Management"
        RebuildScope["rebuildScopeTree: true"]
    end
    
    UnusedVariableRemover -.-> RebuildScope
    ConstantPropagator -.-> RebuildScope
    ReassignmentRemover -.-> RebuildScope
```

**Variable Transformations in Pipeline Context**

The scope tree rebuilding ensures that subsequent transformations have accurate binding and reference information after variables have been modified or removed.

Sources: [src/deobfuscator/transformations/variables/constantPropagator.ts:8-11](), [src/deobfuscator/transformations/variables/reassignmentRemover.ts:7-10](), [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:6-9]()

---

# Page: Expression Transformations

# Expression Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts](src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts)
- [src/deobfuscator/transformations/expressions/expressionSimplifier.ts](src/deobfuscator/transformations/expressions/expressionSimplifier.ts)
- [src/deobfuscator/transformations/variables/unusedVariableRemover.ts](src/deobfuscator/transformations/variables/unusedVariableRemover.ts)

</details>



Expression transformations focus on simplifying and optimizing JavaScript expressions at the AST level to make obfuscated code more readable and remove unnecessary complexity. The primary component is the `ExpressionSimplifier` class, which evaluates constant expressions and converts them to their simplified literal forms.

For variable-specific transformations like constant propagation and unused variable removal, see [Variable Transformations](#3.2). For control flow optimizations that work with expressions in conditional contexts, see [Control Flow Transformations](#3.5).

## Overview

Expression transformations operate on individual JavaScript expressions to:
- Evaluate constant arithmetic and logical operations
- Simplify unary and binary expressions with literal operands
- Convert complex expressions to their resolved values when safe to do so
- Clean up expression artifacts left by other transformations

```mermaid
graph TB
    subgraph "Expression Types"
        UNARY["UnaryExpression<br/>(-x, +x, !x, ~x, typeof x, void x)"]
        BINARY["BinaryExpression<br/>(+, -, *, /, %, ==, !=, <, >, etc.)"]
        LITERAL["Literal Values<br/>(numbers, strings, booleans)"]
    end
    
    subgraph "ExpressionSimplifier"
        DETECT["Detect Resolvable Expressions"]
        EVALUATE["Evaluate Operations"]
        REPLACE["Replace with Simplified Form"]
    end
    
    subgraph "Integration Points"
        UNUSED["UnusedVariableRemover"]
        SEQUENCE["SequenceSplitter"]
        CONST_PROP["ConstantPropagator"]
    end
    
    UNARY --> DETECT
    BINARY --> DETECT
    LITERAL --> DETECT
    
    DETECT --> EVALUATE
    EVALUATE --> REPLACE
    
    REPLACE --> UNUSED
    REPLACE --> SEQUENCE  
    REPLACE --> CONST_PROP
```

Sources: [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:1-315]()

## ExpressionSimplifier Implementation

The `ExpressionSimplifier` class is the core component that handles compile-time evaluation of JavaScript expressions. It processes expressions by identifying those that can be safely resolved without side effects.

### Supported Operations

The simplifier handles specific sets of unary and binary operators:

| Category | Operators | Purpose |
|----------|-----------|---------|
| Unary | `-`, `+`, `!`, `~`, `typeof`, `void` | Arithmetic negation, type coercion, logical/bitwise NOT, type checking |
| Binary Comparison | `==`, `!=`, `===`, `!==`, `<`, `<=`, `>`, `>=` | Equality and relational comparisons |
| Binary Arithmetic | `+`, `-`, `*`, `/`, `%`, `**` | Mathematical operations |
| Binary Bitwise | `<<`, `>>`, `>>>`, `|`, `^`, `&` | Bit manipulation operations |

```mermaid
graph TD
    subgraph "Expression Processing Flow"
        INPUT["Input Expression"]
        CHECK_TYPE["Check Expression Type"]
        UNARY_PATH["Unary Expression Path"]
        BINARY_PATH["Binary Expression Path"]
        
        subgraph "Unary Processing"
            CHECK_UNARY_OP["Check Operator in RESOLVABLE_UNARY_OPERATORS"]
            CHECK_NEG_NUM["Skip Negative Numbers"]
            SIMPLIFY_ARG["Simplify Argument"]
            EVAL_UNARY["Apply Unary Operation"]
        end
        
        subgraph "Binary Processing"
            CHECK_BINARY_OP["Check Operator in RESOLVABLE_BINARY_OPERATORS"]
            SIMPLIFY_LEFT["Simplify Left Operand"]
            SIMPLIFY_RIGHT["Simplify Right Operand"]
            EVAL_BINARY["Apply Binary Operation"]
        end
        
        CONVERT["Convert Result to AST Node"]
        OUTPUT["Simplified Expression"]
    end
    
    INPUT --> CHECK_TYPE
    CHECK_TYPE -->|"Unary"| UNARY_PATH
    CHECK_TYPE -->|"Binary"| BINARY_PATH
    
    UNARY_PATH --> CHECK_UNARY_OP
    CHECK_UNARY_OP --> CHECK_NEG_NUM
    CHECK_NEG_NUM --> SIMPLIFY_ARG
    SIMPLIFY_ARG --> EVAL_UNARY
    
    BINARY_PATH --> CHECK_BINARY_OP
    CHECK_BINARY_OP --> SIMPLIFY_LEFT
    SIMPLIFY_LEFT --> SIMPLIFY_RIGHT
    SIMPLIFY_RIGHT --> EVAL_BINARY
    
    EVAL_UNARY --> CONVERT
    EVAL_BINARY --> CONVERT
    CONVERT --> OUTPUT
```

Sources: [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:10-39](), [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:45-61]()

### Resolvable Expression Types

The system defines specific expression types that can be safely evaluated:

```mermaid
graph TB
    subgraph "ResolvableExpression Types"
        LITERALS["Literal Types<br/>(NumericLiteral, StringLiteral, BooleanLiteral,<br/>BigIntLiteral, NullLiteral, DecimalLiteral)"]
        NEG_NUM["Negative Numbers<br/>(UnaryExpression with - operator)"]
        UNDEFINED_ID["Undefined Identifier<br/>(Identifier with name 'undefined')"]
        EMPTY_ARRAY["Empty Arrays<br/>(ArrayExpression with no elements)"]
        EMPTY_OBJ["Empty Objects<br/>(ObjectExpression with no properties)"]
    end
    
    subgraph "Value Extraction"
        GET_VALUE["getResolvableExpressionValue()"]
    end
    
    subgraph "Result Conversion"
        CONVERT_VAL["convertValueToExpression()"]
        STRING_LIT["t.stringLiteral()"]
        NUM_LIT["t.numericLiteral()"]
        BOOL_LIT["t.booleanLiteral()"]
        BIGINT_LIT["t.bigIntLiteral()"]
        UNDEF_ID["t.identifier('undefined')"]
    end
    
    LITERALS --> GET_VALUE
    NEG_NUM --> GET_VALUE
    UNDEFINED_ID --> GET_VALUE
    EMPTY_ARRAY --> GET_VALUE
    EMPTY_OBJ --> GET_VALUE
    
    GET_VALUE --> CONVERT_VAL
    CONVERT_VAL --> STRING_LIT
    CONVERT_VAL --> NUM_LIT
    CONVERT_VAL --> BOOL_LIT
    CONVERT_VAL --> BIGINT_LIT
    CONVERT_VAL --> UNDEF_ID
```

Sources: [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:274-282](), [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:220-242](), [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:249-265]()

## Expression Cleanup Integration

Expression transformations work closely with other transformation modules to ensure comprehensive cleanup of obfuscated code patterns.

### UnusedVariableRemover Integration

The `UnusedVariableRemover` complements expression simplification by removing variables that become unused after constant folding and expression simplification:

```mermaid
graph LR
    subgraph "Before Expression Simplification"
        BEFORE_CODE["var a = 5;<br/>var b = 10;<br/>var result = a + b;<br/>console.log(result);"]
    end
    
    subgraph "After ExpressionSimplifier"
        AFTER_EXPR["var a = 5;<br/>var b = 10;<br/>var result = 15;<br/>console.log(result);"]
    end
    
    subgraph "After UnusedVariableRemover"
        AFTER_UNUSED["var result = 15;<br/>console.log(result);"]
    end
    
    BEFORE_CODE --> AFTER_EXPR
    AFTER_EXPR --> AFTER_UNUSED
```

The unused variable remover identifies variables with no references and removes their declarations, handling special cases like:
- Global scope variables that shouldn't be removed
- Function parameters in destructuring patterns
- Named function expressions

Sources: [src/deobfuscator/transformations/variables/unusedVariableRemover.ts:15-86]()

### SequenceSplitter Coordination

The `SequenceSplitter` works with expression transformations by converting complex expression statements into simpler control flow structures:

```mermaid
graph TD
    subgraph "SequenceSplitter Operations"
        COND_EXPR["ConditionalExpression → IfStatement"]
        LOGICAL_EXPR["LogicalExpression → IfStatement"]
        SEQ_EXPR["SequenceExpression → Multiple Statements"]
        VAR_DECL["Multi-Variable Declarations → Single Declarations"]
    end
    
    subgraph "Expression Contexts"
        STMT_CONTEXT["Statement Context<br/>(Can be split)"]
        EXPR_CONTEXT["Expression Context<br/>(Cannot be split)"]
    end
    
    subgraph "Block Statement Enforcement"
        LOOP_BODY["Loop Bodies → Block Statements"]
        IF_BODY["If/Else Bodies → Block Statements"]
    end
    
    COND_EXPR --> STMT_CONTEXT
    LOGICAL_EXPR --> STMT_CONTEXT
    SEQ_EXPR --> STMT_CONTEXT
    
    STMT_CONTEXT --> LOOP_BODY
    STMT_CONTEXT --> IF_BODY
    
    EXPR_CONTEXT --> SKIP["Skip Transformation"]
```

Sources: [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:14-160]()

## Implementation Details

### Type Safety and Error Handling

The expression simplifier uses TypeScript's type system extensively to ensure safe transformations:

- `ResolvableExpression` type union constrains which expressions can be evaluated
- `ResolvableUnaryOperator` and `ResolvableBinaryOperator` type unions limit supported operations
- Runtime checks verify expression types before evaluation attempts

### Negative Number Handling

Special handling prevents incorrect simplification of negative numeric literals:

```typescript
// Avoids simplifying expressions like -(5) when they represent negative numbers
if (isNegativeNumericLiteral(expression)) {
    return undefined; // skip simplification
}
```

### Binary Operation Edge Cases

The simplifier includes special logic for double negation elimination:

```typescript
// Converts (- -a) to +a when a is numeric
if (expression.operator == '-' && isNegativeNumericLiteral(right)) {
    expression.right = right.argument;
    expression.operator = '+';
    return expression;
}
```

Sources: [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:87-89](), [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:130-137](), [src/deobfuscator/transformations/expressions/expressionSimplifier.ts:285-315]()

---

# Page: Object Transformations

# Object Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/transformations/objects/objectPacker.ts](src/deobfuscator/transformations/objects/objectPacker.ts)
- [src/deobfuscator/transformations/objects/proxyObject.ts](src/deobfuscator/transformations/objects/proxyObject.ts)
- [src/deobfuscator/transformations/properties/propertySimplifier.ts](src/deobfuscator/transformations/properties/propertySimplifier.ts)

</details>



Object transformations focus on deobfuscating and simplifying JavaScript object structures. These transformations handle common obfuscation patterns involving object literals, property access, and object-based proxy patterns used to hide functionality.

This page covers transformations that specifically work with object structures and property access patterns. For string array objects and string-related transformations, see [String Transformations](#3.1). For variable analysis that supports object transformations, see [Variable Transformations](#3.2).

## Overview

The object transformation system consists of three primary components that work together to deobfuscate object-related patterns:

```mermaid
graph TD
    OBJ_INPUT["Obfuscated Objects"] --> PACKER["ObjectPacker"]
    OBJ_INPUT --> PROXY["ProxyObject"]
    OBJ_INPUT --> PROP_SIMP["PropertySimplifier"]
    
    PACKER --> PACKED["Consolidated Object Literals"]
    PROXY --> INLINED["Inlined Proxy Values"]
    PROP_SIMP --> SIMPLIFIED["Simplified Property Access"]
    
    PACKED --> FINAL["Deobfuscated Objects"]
    INLINED --> FINAL
    SIMPLIFIED --> FINAL
```

**Object Packing and Consolidation**
- `ObjectPacker` identifies empty objects that are populated through subsequent property assignments
- Consolidates these assignments back into the original object literal for better readability

**Proxy Object Resolution**  
- `ProxyObject` handles objects used as proxies to hide literal values and function calls
- Replaces proxy object member access with the actual underlying values

**Property Access Simplification**
- `PropertySimplifier` converts computed property access to dot notation when possible
- Improves code readability by removing unnecessary bracket notation

Sources: [src/deobfuscator/transformations/objects/objectPacker.ts:1-187](), [src/deobfuscator/transformations/objects/proxyObject.ts:1-154](), [src/deobfuscator/transformations/properties/propertySimplifier.ts:1-52]()

## ObjectPacker

The `ObjectPacker` transformation identifies empty object declarations that are immediately followed by property assignment statements, then consolidates these assignments back into the original object literal.

### Pattern Recognition

The transformation looks for this common obfuscation pattern:

```javascript
// Obfuscated pattern
var obj = {};
obj.prop1 = "value1";
obj.prop2 = "value2";
obj.prop3 = obj.prop1;  // Self-reference - unsafe to pack

// Deobfuscated result
var obj = {
    prop1: "value1",
    prop2: "value2"
};
obj.prop3 = obj.prop1;  // Kept separate due to self-reference
```

### Implementation Details

```mermaid
flowchart TD
    FIND_EMPTY["findConstantVariable<br/>isEmptyObjectExpression"] --> CHECK_STMT["Check Statement Context"]
    CHECK_STMT --> SCAN_NEXT["Scan Following Statements"]
    SCAN_NEXT --> CHECK_ASSIGN["Check Property Assignment"]
    CHECK_ASSIGN --> SELF_REF["Check Self-Reference"]
    SELF_REF --> SAFE["Safe to Pack?"]
    SAFE -->|Yes| ADD_PROP["Add to Object Properties"]
    SAFE -->|No| STOP["Stop Packing"]
    ADD_PROP --> REMOVE_STMT["Remove Assignment Statement"]
    REMOVE_STMT --> SCAN_NEXT
    STOP --> DONE["Complete"]
```

The `ObjectPacker` class uses several key methods:

| Method | Purpose |
|--------|---------|
| `isPropertyAssignment()` | Identifies assignment expressions targeting object properties |
| `hasSelfReference()` | Detects when a property value references the object itself |
| `execute()` | Main transformation logic that processes the AST |

### Safety Mechanisms

The transformation includes safety checks to prevent incorrect transformations:

- **Self-reference detection**: Values that reference the object being packed are not inlined to avoid changing execution semantics [src/deobfuscator/transformations/objects/objectPacker.ts:124-156]()
- **Side effect prevention**: Non-literal expressions are not duplicated to avoid unintended side effects [src/deobfuscator/transformations/objects/objectPacker.ts:56-58]()
- **Scope analysis**: Uses Babel's scope analysis to correctly identify references [src/deobfuscator/transformations/objects/objectPacker.ts:146-149]()

Sources: [src/deobfuscator/transformations/objects/objectPacker.ts:6-187]()

## ProxyObject

The `ProxyObject` class handles objects that serve as proxies, containing literal values and functions that can be inlined at their usage sites.

### Proxy Pattern Detection

ProxyObject identifies objects with static properties that can be safely replaced:

```mermaid
graph LR
    PROXY_OBJ["Proxy Object<br/>{key: value, fn: function}"] --> LITERAL_PROPS["Literal Properties<br/>Map<string|number, Expression>"]
    PROXY_OBJ --> FUNC_PROPS["Function Properties<br/>Map<string|number, ProxyFunction>"]
    
    LITERAL_PROPS --> REPLACE_LITERAL["Replace obj.key with value"]
    FUNC_PROPS --> REPLACE_CALL["Replace obj.fn() with function body"]
```

### Property Classification

The system categorizes object properties into two types:

| Property Type | Handling | Example |
|---------------|----------|---------|
| Literal Properties | Direct replacement | `obj.num` → `42` |
| Proxy Function Properties | Function call replacement | `obj.add(a,b)` → `a + b` |

### Usage Replacement Logic

The `replaceUsage()` method handles different member access patterns:

- **Literal property access**: `obj.property` is replaced with the literal value
- **Function call access**: `obj.method(args)` is replaced with the function's computed result
- **Assignment prevention**: Assignments to proxy object properties are not replaced to maintain correctness

Sources: [src/deobfuscator/transformations/objects/proxyObject.ts:18-153]()

## PropertySimplifier

The `PropertySimplifier` transformation converts computed property access notation to dot notation when the property name is a valid JavaScript identifier.

### Transformation Patterns

```mermaid
graph TD
    COMPUTED["Computed Access<br/>obj['property']"] --> VALID["Valid Identifier?"]
    VALID -->|Yes| DOT["Dot Notation<br/>obj.property"]
    VALID -->|No| KEEP["Keep Computed<br/>obj['123abc']"]
    
    OBJ_PROP["Object Property<br/>{['key']: value}"] --> VALID2["Valid Identifier?"]
    VALID2 -->|Yes| SIMPLE_PROP["Simple Property<br/>{key: value}"]
    VALID2 -->|No| KEEP2["Keep Computed<br/>{['123']: value}"]
```

### AST Node Processing

The transformation handles two main AST node types:

| Node Type | Before | After |
|-----------|--------|-------|
| `MemberExpression` | `obj["name"]` | `obj.name` |
| `ObjectProperty` | `{"name": value}` | `{name: value}` |
| `ObjectMethod` | `{"method"(): {}}` | `{method(): {}}` |

### Implementation Logic

The core logic checks three conditions for simplification:
1. Property access is computed (`obj[key]` vs `obj.key`)
2. Key is a string or numeric literal
3. String value is a valid JavaScript identifier (using `t.isValidIdentifier()`)

Sources: [src/deobfuscator/transformations/properties/propertySimplifier.ts:1-52]()

## Integration with Transformation Pipeline

Object transformations are executed as part of the main deobfuscation pipeline, with specific ordering to maximize effectiveness:

```mermaid
graph TD
    START["Pipeline Start"] --> UNUSED["UnusedVariableRemover"]
    UNUSED --> CONST["ConstantPropagator"]
    CONST --> REASSIGN["ReassignmentRemover"]
    REASSIGN --> DEAD["DeadBranchRemover"]
    DEAD --> OBJ_PACK["ObjectPacker"]
    OBJ_PACK --> PROXY_FUNC["ProxyFunctionInliner"]
    PROXY_FUNC --> EXPR["ExpressionSimplifier"]
    EXPR --> SEQ["SequenceSplitter"]
    SEQ --> CTRL["ControlFlowRecoverer"]
    CTRL --> PROP_SIMP["PropertySimplifier"]
    PROP_SIMP --> CONTINUE["Continue Pipeline..."]
```

The ordering ensures that:
- Variable analysis runs before object transformations to provide accurate binding information
- Object packing occurs before proxy function inlining to create opportunities for further optimization
- Property simplification runs after control flow recovery to clean up generated code

Sources: [src/deobfuscator/transformations/objects/objectPacker.ts:7-9](), [src/deobfuscator/transformations/objects/proxyObject.ts:1-7](), [src/deobfuscator/transformations/properties/propertySimplifier.ts:5-8]()

---

# Page: Control Flow Transformations

# Control Flow Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts](src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts)
- [src/deobfuscator/transformations/expressions/expressionSimplifier.ts](src/deobfuscator/transformations/expressions/expressionSimplifier.ts)
- [src/deobfuscator/transformations/variables/unusedVariableRemover.ts](src/deobfuscator/transformations/variables/unusedVariableRemover.ts)

</details>



## Purpose and Scope

Control Flow Transformations restore and simplify obfuscated control flow structures in JavaScript code. These transformations convert complex or obfuscated control flow patterns back to their original, readable forms by splitting sequence expressions, recovering conditional logic, and removing dead branches.

This page covers the control flow transformation components that restructure code execution paths. For variable-related cleanup that supports control flow analysis, see [Variable Transformations](#3.2). For expression simplification that works with control flow patterns, see [Expression Transformations](#3.3).

## Overview of Control Flow Transformations

The control flow transformation system consists of several specialized transformations that work together to restore natural code structure:

```mermaid
graph TB
    subgraph "Control Flow Pipeline"
        SEQ["SequenceSplitter"]
        CTRL["ControlFlowRecoverer"]
        DEAD["DeadBranchRemover"]
    end
    
    subgraph "Input Patterns"
        TERNARY["Ternary Expressions as Statements"]
        LOGICAL["Logical Expressions as Statements"] 
        SEQUENCE["Sequence Expressions"]
        SINGLE["Single Statement Bodies"]
        MULTI_VAR["Multi-Variable Declarations"]
    end
    
    subgraph "Output Structures"
        IF_ELSE["If-Else Statements"]
        BLOCKS["Block Statements"]
        SEPARATE["Separate Statements"]
        SINGLE_VAR["Single Variable Declarations"]
    end
    
    TERNARY --> SEQ
    LOGICAL --> SEQ
    SEQUENCE --> SEQ
    SINGLE --> SEQ
    MULTI_VAR --> SEQ
    
    SEQ --> IF_ELSE
    SEQ --> BLOCKS
    SEQ --> SEPARATE
    SEQ --> SINGLE_VAR
    
    SEQ --> CTRL
    CTRL --> DEAD
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:1-171]()

## SequenceSplitter Transformation

The `SequenceSplitter` class is the primary control flow restoration transformation, converting compressed and obfuscated control structures into their readable equivalents.

### Core Transformation Types

| Transformation | Input Pattern | Output Pattern |
|---|---|---|
| Conditional Splitting | `test ? consequent : alternate;` | `if (test) { consequent; } else { alternate; }` |
| Logical Expression Splitting | `condition && action;` | `if (condition) { action; }` |
| Sequence Expression Splitting | `expr1, expr2, expr3;` | `expr1; expr2; expr3;` |
| Block Statement Wrapping | `if (test) statement;` | `if (test) { statement; }` |
| Variable Declaration Splitting | `var a = 1, b = 2;` | `var a = 1; var b = 2;` |

### Conditional Expression Transformation

The transformation converts ternary operators used as statements into proper if-else statements:

```mermaid
graph LR
    subgraph "Detection Logic"
        COND_EXPR["ConditionalExpression"]
        PARENT_CHECK["parentPath.isExpressionStatement()"]
        REPLACEMENT["t.ifStatement()"]
    end
    
    subgraph "AST Transformation"
        TEST["path.node.test"]
        CONSEQUENT["path.node.consequent"] 
        ALTERNATE["path.node.alternate"]
        IF_STMT["IfStatement with BlockStatements"]
    end
    
    COND_EXPR --> PARENT_CHECK
    PARENT_CHECK --> TEST
    PARENT_CHECK --> CONSEQUENT
    PARENT_CHECK --> ALTERNATE
    
    TEST --> IF_STMT
    CONSEQUENT --> IF_STMT
    ALTERNATE --> IF_STMT
    
    IF_STMT --> REPLACEMENT
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:18-38]()

### Logical Expression Transformation

Logical expressions used as statements are converted to conditional statements:

```mermaid
graph TD
    subgraph "Logical Operators"
        AND["&& Operator"]
        OR["|| Operator"]
    end
    
    subgraph "Transformation Logic"
        AND_TEST["Use left as condition"]
        OR_TEST["Use !left as condition"]
        RIGHT_EXPR["Use right as body"]
    end
    
    subgraph "Output"
        IF_AND["if (left) { right; }"]
        IF_OR["if (!left) { right; }"]
    end
    
    AND --> AND_TEST
    OR --> OR_TEST
    
    AND_TEST --> RIGHT_EXPR
    OR_TEST --> RIGHT_EXPR
    
    AND_TEST --> IF_AND
    OR_TEST --> IF_OR
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:40-64]()

### Sequence Expression Splitting

The most complex transformation handles comma-separated expressions by splitting them into individual statements:

```mermaid
graph TB
    subgraph "Sequence Processing"
        SEQ_EXPR["SequenceExpression"]
        FIND_OUTER["Find Outer Statement"]
        CHECK_CONTEXT["Check Parent Context"]
    end
    
    subgraph "Context Exclusions"
        CONDITIONAL["ConditionalExpression"]
        LOGICAL["LogicalExpression"]
        FOR_PARTS["ForStatement test/update"]
        ARROW_BODY["ArrowFunctionExpression body"]
    end
    
    subgraph "Splitting Logic"
        EXTRACT_FIRST["Extract First Expressions"]
        KEEP_LAST["Keep Last Expression"]
        CREATE_STMTS["Create ExpressionStatements"]
    end
    
    SEQ_EXPR --> FIND_OUTER
    FIND_OUTER --> CHECK_CONTEXT
    
    CHECK_CONTEXT --> CONDITIONAL
    CHECK_CONTEXT --> LOGICAL
    CHECK_CONTEXT --> FOR_PARTS
    CHECK_CONTEXT --> ARROW_BODY
    
    CHECK_CONTEXT --> EXTRACT_FIRST
    EXTRACT_FIRST --> KEEP_LAST
    KEEP_LAST --> CREATE_STMTS
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:108-156]()

### Block Statement Normalization

The transformation ensures all control flow statements use proper block statements:

```mermaid
graph LR
    subgraph "Target Statements"
        FOR["ForStatement"]
        WHILE["WhileStatement"] 
        DO_WHILE["DoWhileStatement"]
        IF["IfStatement"]
    end
    
    subgraph "Body Checking"
        BLOCK_CHECK["!t.isBlockStatement(body)"]
        WRAP["t.blockStatement([body])"]
    end
    
    subgraph "Special Cases"
        IF_CONSEQUENT["Consequent Body"]
        IF_ALTERNATE["Alternate Body"]
        ELSE_IF["Else-If Preservation"]
    end
    
    FOR --> BLOCK_CHECK
    WHILE --> BLOCK_CHECK
    DO_WHILE --> BLOCK_CHECK
    IF --> IF_CONSEQUENT
    IF --> IF_ALTERNATE
    
    BLOCK_CHECK --> WRAP
    IF_CONSEQUENT --> WRAP
    IF_ALTERNATE --> ELSE_IF
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:66-86]()

## Control Flow Recovery Process

The control flow transformations work iteratively within the main deobfuscation pipeline:

```mermaid
graph TD
    subgraph "Pipeline Position"
        EXPR_SIMP["ExpressionSimplifier"]
        SEQ_SPLIT["SequenceSplitter"]
        CTRL_FLOW["ControlFlowRecoverer"]
        PROP_SIMP["PropertySimplifier"]
    end
    
    subgraph "Control Flow Components"
        SEQ_SPLIT_DETAIL["Sequence Expression Splitting"]
        COND_CONVERT["Conditional Conversion"]
        BLOCK_NORM["Block Normalization"]
        VAR_SPLIT["Variable Declaration Splitting"]
    end
    
    subgraph "Recovery Components"
        DEAD_BRANCH["Dead Branch Removal"]
        SWITCH_RECOVERY["Switch Statement Recovery"]
        LOOP_RECOVERY["Loop Structure Recovery"]
    end
    
    EXPR_SIMP --> SEQ_SPLIT
    SEQ_SPLIT --> CTRL_FLOW
    CTRL_FLOW --> PROP_SIMP
    
    SEQ_SPLIT --> SEQ_SPLIT_DETAIL
    SEQ_SPLIT --> COND_CONVERT
    SEQ_SPLIT --> BLOCK_NORM
    SEQ_SPLIT --> VAR_SPLIT
    
    CTRL_FLOW --> DEAD_BRANCH
    CTRL_FLOW --> SWITCH_RECOVERY
    CTRL_FLOW --> LOOP_RECOVERY
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:1-8]()

## Integration with Expression Simplification

Control flow transformations work closely with expression simplification to create the most readable output:

### Expression Context Handling

The `SequenceSplitter` carefully handles expressions that must remain intact:

| Context | Handling | Reason |
|---|---|---|
| `ConditionalExpression` branches | Skip splitting | Preserve ternary semantics |
| `LogicalExpression` right operand | Skip splitting | Preserve short-circuit behavior |
| `ForStatement` test/update | Skip splitting | Maintain loop structure |
| `ArrowFunctionExpression` body | Skip splitting | Preserve return value |

### Special Case: Eval Exclusion

The transformation includes special handling for `eval` expressions to prevent security issues:

```mermaid
graph LR
    subgraph "Sequence Analysis"
        LAST_EXPR["Last Expression in Sequence"]
        EVAL_CHECK["isExcluded(node)"]
        IDENTIFIER["t.isIdentifier(node)"]
        EVAL_NAME["node.name == 'eval'"]
    end
    
    subgraph "Split Behavior"
        EXCLUDE["Don't Split Last Expression"]
        NORMAL["Split Normally"]
    end
    
    LAST_EXPR --> EVAL_CHECK
    EVAL_CHECK --> IDENTIFIER
    IDENTIFIER --> EVAL_NAME
    
    EVAL_NAME --> EXCLUDE
    EVAL_CHECK --> NORMAL
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:162-170]()

## Transformation Properties

The control flow transformations define specific properties that control their execution:

```mermaid
graph TB
    subgraph "SequenceSplitter Properties"
        KEY["key: 'sequenceSplitting'"]
        REBUILD["rebuildScopeTree: undefined"]
    end
    
    subgraph "Execution Characteristics"
        SCOPE["No Scope Rebuilding Required"]
        ITERATIVE["Participates in Iterative Process"]
        CHANGES["Reports Changes via setChanged()"]
    end
    
    KEY --> SCOPE
    REBUILD --> SCOPE
    SCOPE --> ITERATIVE
    ITERATIVE --> CHANGES
```

**Sources:** [src/deobfuscator/transformations/controlFlow/sequenceSplitter.ts:6-8]()

---

# Page: Security Transformations

# Security Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts](src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts)

</details>



This section documents the anti-tamper removal system that identifies and removes debugging protection mechanisms commonly inserted by JavaScript obfuscators. These mechanisms are designed to detect debugging attempts, disable console output, or crash the browser when developers try to analyze the code.

For information about other types of transformations, see [Transformation Modules](#3).

## Overview

The security transformation system consists of a single transformation class, `AntiTamperRemover`, which uses pattern matching to identify and remove three main categories of anti-tamper mechanisms:

- **Self-defending functions** - Code that detects when it's being analyzed
- **Debug protection** - Mechanisms that trigger infinite loops or debugger statements
- **Console output disabling** - Code that hijacks or disables console methods

These mechanisms are typically wrapped in a generic function wrapper that serves as a common entry point for all anti-tamper functionality.

**Anti-Tamper Mechanism Types**
```mermaid
graph TD
    AntiTamperRemover["AntiTamperRemover"]
    
    subgraph "Detection Patterns"
        FunctionWrapper["Function Wrapper Pattern"]
        SelfDefending["Self Defending Pattern"] 
        DebugProtection["Debug Protection Pattern"]
        ConsoleOutput["Console Output Pattern"]
    end
    
    subgraph "Removal Actions"
        RemoveWrapper["Remove Wrapper Function"]
        RemoveReferences["Remove All References"]
        RemoveFunction["Remove Protection Function"]
        RemoveStatement["Remove Statement"]
    end
    
    AntiTamperRemover --> FunctionWrapper
    
    FunctionWrapper --> SelfDefending
    FunctionWrapper --> DebugProtection
    FunctionWrapper --> ConsoleOutput
    
    SelfDefending --> RemoveReferences
    DebugProtection --> RemoveFunction
    DebugProtection --> RemoveStatement
    ConsoleOutput --> RemoveReferences
    
    RemoveReferences --> RemoveWrapper
    RemoveFunction --> RemoveWrapper
    RemoveStatement --> RemoveWrapper
```

Sources: [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts:1-326]()

## Function Wrapper Detection

The system first identifies a generic function wrapper pattern that serves as a container for all anti-tamper mechanisms. This wrapper follows a specific structure with nested functions and conditional logic.

**Pattern Structure:**
- Variable declaration with IIFE (Immediately Invoked Function Expression)
- Inner function with boolean flag management
- Conditional expression returning different functions
- Boolean flag assignment and function return

The wrapper pattern is defined using `@codemod/matchers` to create a reusable template that matches against AST nodes.

**Wrapper Detection Flow**
```mermaid
flowchart TD
    Start["AST Traversal Starts"]
    
    subgraph "Pattern Matching"
        VarDecl["Variable Declaration"]
        IIFE["IIFE Structure"]
        InnerFunc["Inner Function Pattern"]
        ConditionalExpr["Conditional Expression"]
        BooleanFlag["Boolean Flag Management"]
    end
    
    subgraph "Validation"
        BindingCheck["Check Binding Exists"]
        RefAnalysis["Analyze References"]
        PatternMatch["Match Reference Patterns"]
    end
    
    Start --> VarDecl
    VarDecl --> IIFE
    IIFE --> InnerFunc
    InnerFunc --> ConditionalExpr
    ConditionalExpr --> BooleanFlag
    
    BooleanFlag --> BindingCheck
    BindingCheck --> RefAnalysis
    RefAnalysis --> PatternMatch
    
    PatternMatch --> SelfDefendingCheck["Self Defending Check"]
    PatternMatch --> DebugProtectionCheck["Debug Protection Check"] 
    PatternMatch --> ConsoleOutputCheck["Console Output Check"]
```

Sources: [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts:40-91]()

## Anti-Tamper Mechanism Types

### Self-Defending Functions

Self-defending functions attempt to detect when they are being analyzed by converting themselves to strings and searching for specific patterns that indicate debugging or analysis tools.

**Characteristics:**
- Variable declaration with call expression using `this` context
- Function expression that returns chained method calls
- `toString()` and `search()` method chaining with regex patterns
- Constructor access for function analysis

The pattern matches variable declarations where a function is called with `this` and a function expression that performs string analysis on itself.

### Debug Protection

Debug protection mechanisms use regex patterns to detect debugging tools and respond by creating infinite loops or triggering debugger statements.

**Key Components:**
- RegExp objects targeting function signatures and debugging patterns
- Function calls to check for debugging indicators
- Conditional logic that triggers protection responses
- Infinite loop or debugger statement execution

The system identifies both the protection call pattern and the actual protection function implementation, removing both components.

### Console Output Disabling

Console output disabling hijacks the browser's console object to prevent debugging output from being displayed.

**Mechanism:**
- Try-catch block to access global object
- Console method enumeration and replacement
- Prototype manipulation to redirect console calls
- Method binding to dummy functions

**Anti-Tamper Detection and Removal Process**
```mermaid
sequenceDiagram
    participant AST as "AST Traversal"
    participant Matcher as "Pattern Matcher"
    participant Binding as "Binding Analysis"
    participant Remover as "Node Remover"
    
    AST->>Matcher: Check Function Wrapper Pattern
    Matcher->>Binding: Get Wrapper Binding
    Binding->>Matcher: Return Reference Paths
    
    loop Each Reference
        Matcher->>Matcher: Match Self Defending Pattern
        Matcher->>Matcher: Match Debug Protection Pattern
        Matcher->>Matcher: Match Console Output Pattern
        
        alt Self Defending Match
            Matcher->>Binding: Get Self Defending Binding
            Binding->>Remover: Remove All References
            Remover->>Remover: Remove Statement
        else Debug Protection Match
            Matcher->>Binding: Get Protection Function Binding
            Binding->>Remover: Remove Function Declaration
            Remover->>Remover: Remove IIFE Statement
        else Console Output Match
            Matcher->>Binding: Get Console Output Binding
            Binding->>Remover: Remove All References
        end
    end
    
    Remover->>Remover: Remove Wrapper Function
```

Sources: [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts:252-322]()

## Implementation Details

### Pattern Matching Strategy

The `AntiTamperRemover` uses the `@codemod/matchers` library to create AST node patterns. Each pattern uses capture groups to extract identifiers that are later used for binding analysis and removal.

| Pattern Type | Capture Groups | Purpose |
|--------------|----------------|---------|
| Function Wrapper | `wrapperName` | Identifies the wrapper variable name |
| Self Defending | `selfDefendingName` | Captures the self-defending variable name |
| Debug Protection | `debugProtectionName` | Captures the protection function name |
| Console Output | `consoleOutputName` | Captures the console disabling variable name |

### Binding Analysis and Removal

The transformation performs scope analysis to ensure safe removal:

1. **Binding Resolution** - Uses Babel's scope system to find variable bindings
2. **Reference Tracking** - Identifies all references to detected patterns
3. **Safe Removal** - Removes nodes only after confirming pattern matches
4. **Scope Updates** - Triggers scope tree rebuilding through transformation properties

### Error Handling

The system includes safeguards against incomplete removals:

- **Failed Replacement Detection** - Tracks when unknown references are encountered
- **Conservative Approach** - Avoids removing wrappers if any reference cannot be classified
- **Logging** - Reports unrecognized reference patterns for debugging

**Transformation Properties**
```mermaid
graph LR
    Properties["TransformationProperties"]
    
    subgraph "Configuration"
        Key["key: 'antiTamperRemoval'"]
        Rebuild["rebuildScopeTree: true"]
    end
    
    Properties --> Key
    Properties --> Rebuild
    
    Key --> Pipeline["Transformation Pipeline"]
    Rebuild --> ScopeAnalysis["Scope Analysis System"]
```

Sources: [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts:6-9](), [src/deobfuscator/transformations/antiTamper/antiTamperRemover.ts:310-319]()

The `rebuildScopeTree` property ensures that scope information is updated after nodes are removed, maintaining consistency for subsequent transformations in the pipeline.

---

# Page: Development and Build

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/test.ts](src/test.ts)
- [webpack.config.js](webpack.config.js)

</details>



This page provides comprehensive documentation for developers working on the obfuscator-io-deobfuscator project itself. It covers the development environment setup, build system architecture, and distribution process that transforms TypeScript source code into multiple deployment targets.

For information about using the built deobfuscator tool, see [Getting Started](#1.1). For details about the build system implementation specifically, see [Build System](#4.1).

## Development Environment

The project is built with TypeScript and uses a multi-target build system that produces both Node.js distributions and browser-compatible bundles. The development setup requires Node.js and npm for dependency management.

### Project Structure

The project follows a standard TypeScript project layout with source code in `src/` and build outputs in `dist/` and `webpack/` directories:

```mermaid
graph TB
    subgraph "Source Code"
        SRC["src/"]
        ENTRY["src/webpackEntry.ts"]
        DEOB["src/deobfuscator/"]
        TRANS["src/transformations/"]
        UTILS["src/utils/"]
        TEST["src/test.ts"]
    end
    
    subgraph "Configuration"
        PACKAGE["package.json"]
        TSCONFIG["tsconfig.json"]
        WEBPACK["webpack.config.js"]
    end
    
    subgraph "Build Outputs"
        DIST["dist/"]
        CLI_JS["dist/cli.js"]
        INDEX_JS["dist/index.js"]
        INDEX_DTS["dist/index.d.ts"]
        WEBPACK_OUT["webpack/deobfuscator.js"]
    end
    
    SRC --> DIST
    ENTRY --> WEBPACK_OUT
    PACKAGE --> DIST
    TSCONFIG --> DIST
    WEBPACK --> WEBPACK_OUT
```

Sources: [package.json:1-33](), [webpack.config.js:1-47](), [src/test.ts:1-12]()

### Dependencies

The project has a carefully curated set of dependencies that enable AST manipulation and multi-platform distribution:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core Runtime** | `@babel/parser`, `@babel/traverse`, `@babel/generator`, `@babel/types` | JavaScript AST processing |
| **CLI Support** | `commander` | Command-line interface framework |
| **Pattern Matching** | `@codemod/matchers` | AST pattern matching utilities |
| **Build Tools** | `typescript`, `webpack`, `ts-loader` | Compilation and bundling |
| **Browser Polyfills** | `path-browserify`, `assert` | Node.js API compatibility for browsers |
| **Optimization** | `terser-webpack-plugin` | Code minification |

Sources: [package.json:14-32]()

## Build System Architecture

The build system produces three distinct distribution targets from a single TypeScript codebase, each optimized for different deployment scenarios:

### Build Target Architecture

```mermaid
graph LR
    subgraph "TypeScript Source"
        TS_SRC["src/**/*.ts"]
        WEBPACK_ENTRY["src/webpackEntry.ts"]
    end
    
    subgraph "Build Tools"
        TSC["TypeScript Compiler"]
        WEBPACK_BUILD["Webpack + ts-loader"]
        TERSER["Terser Minifier"]
    end
    
    subgraph "Distribution Outputs"
        CLI_TARGET["dist/cli.js<br/>Node.js CLI Binary"]
        LIB_TARGET["dist/index.js<br/>Node.js Library"]
        TYPES_TARGET["dist/index.d.ts<br/>TypeScript Definitions"]
        WEB_TARGET["webpack/deobfuscator.js<br/>Browser Bundle"]
    end
    
    TS_SRC --> TSC
    TSC --> CLI_TARGET
    TSC --> LIB_TARGET
    TSC --> TYPES_TARGET
    
    WEBPACK_ENTRY --> WEBPACK_BUILD
    WEBPACK_BUILD --> TERSER
    TERSER --> WEB_TARGET
```

Sources: [package.json:5-7](), [webpack.config.js:6](), [webpack.config.js:24-27]()

### Build Configuration Details

The build system uses two primary configuration approaches:

**TypeScript Compilation** via `tsc` command:
- Compiles all TypeScript source files in `src/`
- Generates JavaScript outputs in `dist/`
- Produces type definition files for library consumers
- Used for both CLI and library distributions

**Webpack Bundling** for browser compatibility:
- Entry point: `src/webpackEntry.ts`
- Resolves Node.js dependencies with browser polyfills
- Minifies output with ASCII-only characters for compatibility
- Exports as global `deobfuscator` library

```mermaid
graph TB
    subgraph "Webpack Configuration"
        ENTRY_POINT["entry: './src/webpackEntry.ts'"]
        RESOLVE["resolve:<br/>extensions: ['.tsx', '.ts', '.js']"]
        FALLBACKS["fallback:<br/>fs: false<br/>assert: require.resolve('assert')<br/>path: require.resolve('path-browserify')"]
        TSLOADER["ts-loader for *.tsx?$ files"]
        OUTPUT["output:<br/>filename: 'deobfuscator.js'<br/>library: 'deobfuscator'"]
        TERSER_CONFIG["TerserPlugin:<br/>ascii_only: true"]
    end
    
    ENTRY_POINT --> RESOLVE
    RESOLVE --> FALLBACKS
    FALLBACKS --> TSLOADER
    TSLOADER --> OUTPUT
    OUTPUT --> TERSER_CONFIG
```

Sources: [webpack.config.js:6](), [webpack.config.js:7-13](), [webpack.config.js:15-23](), [webpack.config.js:24-28](), [webpack.config.js:38-44]()

## Build Scripts and Workflow

The project defines build scripts in `package.json` that orchestrate the compilation process:

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `prepare` | `tsc` | Compiles TypeScript sources to `dist/` directory |
| `test` | `tsc && node dist/test.js` | Builds project and runs test suite |

### Development Workflow

```mermaid
flowchart TD
    START["Start Development"] --> INSTALL["npm install"]
    INSTALL --> DEVELOP["Edit TypeScript Source"]
    DEVELOP --> BUILD["npm run prepare"]
    BUILD --> TEST["npm run test"]
    TEST --> VERIFY{"Verify Output"}
    VERIFY -->|"Issues Found"| DEVELOP
    VERIFY -->|"Success"| WEBPACK["webpack build"]
    WEBPACK --> DISTRIBUTE["Distribution Ready"]
    
    subgraph "Test Process"
        TEST_READ["Read input/source.js"]
        TEST_DEOB["new Deobfuscator(ast).execute()"]
        TEST_WRITE["Write output/output.js"]
        TEST_READ --> TEST_DEOB
        TEST_DEOB --> TEST_WRITE
    end
    
    TEST --> TEST_READ
```

Sources: [package.json:8-11](), [src/test.ts:5-11]()

### Testing Setup

The test system uses a simple file-based approach for validation:

- **Input**: Obfuscated JavaScript code in `input/source.js`
- **Processing**: Parses with `@babel/parser`, processes with `Deobfuscator`
- **Output**: Deobfuscated code written to `output/output.js`

The test implementation demonstrates the core API usage pattern:

```typescript
// From src/test.ts
const source = fs.readFileSync('input/source.js').toString();
const ast = parse(source, { sourceType: 'unambiguous' });
const deobfuscator = new Deobfuscator(ast);
const output = deobfuscator.execute();
```

Sources: [src/test.ts:1-12]()

## Distribution Targets

Each build target serves a specific deployment scenario with optimized configurations:

### Node.js CLI Distribution

- **File**: `dist/cli.js`
- **Purpose**: Standalone command-line tool
- **Usage**: `npm install -g obfuscator-io-deobfuscator`
- **Binary**: Configured in `package.json` `bin` field

### Node.js Library Distribution  

- **File**: `dist/index.js`
- **Purpose**: Programmatic API for Node.js applications
- **Types**: `dist/index.d.ts` provides TypeScript definitions
- **Usage**: `import { Deobfuscator } from 'obfuscator-io-deobfuscator'`

### Browser Bundle Distribution

- **File**: `webpack/deobfuscator.js`
- **Purpose**: Client-side deobfuscation in web applications
- **Global**: Exports `deobfuscator` object to global scope
- **Polyfills**: Includes Node.js API compatibility layer

Sources: [package.json:5-7](), [webpack.config.js:24-28]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [webpack.config.js](webpack.config.js)

</details>



This document covers the build system that transforms TypeScript source code into distributable JavaScript bundles for different environments. The build system creates multiple output targets: Node.js CLI tools, NPM library packages, and browser-compatible bundles.

For information about the source code architecture being built, see [Architecture Overview](#1.2). For details about testing the built artifacts, see [Testing](#4.2).

## Build Architecture Overview

The build system uses a dual-pipeline approach to support both Node.js and browser environments:

```mermaid
flowchart TD
    subgraph Sources["Source Files"]
        TS_SRC["src/**/*.ts<br/>TypeScript Sources"]
        TS_CONFIG["tsconfig.json<br/>TypeScript Config"]
        WP_CONFIG["webpack.config.js<br/>Webpack Config"]
        PKG_JSON["package.json<br/>Package Metadata"]
    end
    
    subgraph NodePipeline["Node.js Pipeline"]
        TSC["tsc<br/>TypeScript Compiler"]
        DIST_JS["dist/*.js<br/>CommonJS Modules"]
        DIST_DTS["dist/*.d.ts<br/>Type Definitions"]
    end
    
    subgraph BrowserPipeline["Browser Pipeline"]
        WEBPACK["webpack<br/>Module Bundler"]
        TS_LOADER["ts-loader<br/>TypeScript Processing"]
        TERSER["TerserPlugin<br/>Code Minification"]
        WP_OUT["webpack/deobfuscator.js<br/>Browser Bundle"]
    end
    
    subgraph Outputs["Distribution Targets"]
        CLI["CLI Tool<br/>dist/cli.js"]
        LIB["NPM Library<br/>dist/index.js + dist/index.d.ts"]
        WEB["Web Interface<br/>webpack/deobfuscator.js"]
    end
    
    TS_SRC --> TSC
    TS_SRC --> TS_LOADER
    TS_CONFIG --> TSC
    WP_CONFIG --> WEBPACK
    PKG_JSON --> WEBPACK
    
    TSC --> DIST_JS
    TSC --> DIST_DTS
    
    TS_LOADER --> WEBPACK
    WEBPACK --> TERSER
    TERSER --> WP_OUT
    
    DIST_JS --> CLI
    DIST_JS --> LIB
    DIST_DTS --> LIB
    WP_OUT --> WEB
```

**Sources:** [package.json:1-33](), [tsconfig.json:1-110](), [webpack.config.js:1-47]()

## TypeScript Compilation Pipeline

The TypeScript compiler (`tsc`) processes source files according to the configuration in `tsconfig.json`:

### Compiler Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | `es2016` | JavaScript language version for Node.js compatibility |
| `module` | `commonjs` | Module system for Node.js environment |
| `outDir` | `./dist` | Output directory for compiled files |
| `declaration` | `true` | Generate `.d.ts` type definition files |
| `strict` | `true` | Enable all strict type-checking options |

### Compilation Process

```mermaid
flowchart LR
    subgraph Input["TypeScript Sources"]
        SRC_FILES["src/*.ts<br/>Source Files"]
        SRC_TYPES["@types/*<br/>Type Definitions"]
    end
    
    subgraph Compiler["tsc Process"]
        TYPE_CHECK["Type Checking<br/>Validation"]
        EMIT_JS["JavaScript Emission<br/>ES2016 + CommonJS"]
        EMIT_DTS["Declaration Emission<br/>.d.ts files"]
    end
    
    subgraph Output["Compiled Output"]
        DIST_FILES["dist/*.js<br/>Executable Modules"]
        TYPE_FILES["dist/*.d.ts<br/>Type Declarations"]
    end
    
    SRC_FILES --> TYPE_CHECK
    SRC_TYPES --> TYPE_CHECK
    TYPE_CHECK --> EMIT_JS
    TYPE_CHECK --> EMIT_DTS
    EMIT_JS --> DIST_FILES
    EMIT_DTS --> TYPE_FILES
```

**Sources:** [tsconfig.json:16](), [tsconfig.json:30](), [tsconfig.json:49](), [tsconfig.json:55](), [tsconfig.json:85]()

## Webpack Bundling Pipeline

Webpack creates a browser-compatible bundle using a separate configuration that handles Node.js compatibility issues:

### Webpack Configuration Analysis

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Entry Point | `./src/webpackEntry.ts` | Single entry for browser bundle |
| Output | `webpack/deobfuscator.js` | Bundled file for web use |
| Library | `deobfuscator` | Global variable name in browser |
| Loader | `ts-loader` | TypeScript processing within webpack |

### Browser Compatibility Features

```mermaid
flowchart TB
    subgraph WebpackProcess["Webpack Bundling"]
        ENTRY["./src/webpackEntry.ts<br/>Bundle Entry Point"]
        TS_LOAD["ts-loader<br/>TypeScript Processing"]
        RESOLVE["Module Resolution<br/>Node.js Polyfills"]
        BUNDLE["Bundle Creation<br/>Single File Output"]
        MINIFY["TerserPlugin<br/>Code Minification"]
    end
    
    subgraph NodePolyfills["Node.js Compatibility"]
        FS_FALSE["fs: false<br/>Disable File System"]
        ASSERT_POLY["assert: require.resolve('assert/')<br/>Assert Polyfill"]
        PATH_POLY["path: require.resolve('path-browserify')<br/>Path Polyfill"]
    end
    
    subgraph ProcessEnv["Process Environment"]
        PROC_DEF["webpack.DefinePlugin<br/>process.env = {}"]
    end
    
    ENTRY --> TS_LOAD
    TS_LOAD --> RESOLVE
    RESOLVE --> NodePolyfills
    RESOLVE --> ProcessEnv
    RESOLVE --> BUNDLE
    BUNDLE --> MINIFY
```

**Sources:** [webpack.config.js:6](), [webpack.config.js:24-27](), [webpack.config.js:9-13](), [webpack.config.js:31-35](), [webpack.config.js:38-44]()

### Minification Settings

The Terser plugin applies specific optimizations for browser deployment:

- **ASCII-only output**: Prevents character encoding issues in different environments
- **Minimize enabled**: Reduces bundle size for web delivery
- **Special character protection**: Ensures compatibility across browser environments

**Sources:** [webpack.config.js:41-42]()

## Output Artifacts

The build system produces three main categories of output files:

### Distribution Files

```mermaid
flowchart LR
    subgraph BuildOutputs["Build Outputs"]
        CLI_JS["dist/cli.js<br/>CLI Entry Point"]
        INDEX_JS["dist/index.js<br/>Library Entry Point"]
        INDEX_DTS["dist/index.d.ts<br/>Type Definitions"]
        DEOB_JS["webpack/deobfuscator.js<br/>Browser Bundle"]
    end
    
    subgraph PackageConfig["package.json Mappings"]
        MAIN["main: dist/index.js"]
        BIN["bin: dist/cli.js"]
        TYPES["types: dist/index.d.ts"]
    end
    
    subgraph UsageTargets["Usage Contexts"]
        CLI_USE["Command Line Interface"]
        LIB_USE["Programmatic API"]
        WEB_USE["Browser/Web Interface"]
    end
    
    INDEX_JS --> MAIN
    CLI_JS --> BIN
    INDEX_DTS --> TYPES
    
    CLI_JS --> CLI_USE
    INDEX_JS --> LIB_USE
    INDEX_DTS --> LIB_USE
    DEOB_JS --> WEB_USE
```

**Sources:** [package.json:5](), [package.json:6](), [package.json:7]()

### File Size and Optimization

| Output File | Processing | Optimization |
|-------------|------------|--------------|
| `dist/*.js` | TypeScript compilation only | Readable CommonJS modules |
| `dist/*.d.ts` | Type extraction | Full type information preserved |
| `webpack/deobfuscator.js` | Webpack + Terser | Minified, ASCII-only, single bundle |

## Build Scripts and Commands

The package defines automated build processes through npm scripts:

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `prepare` | `tsc` | Automatic build on npm install |
| `test` | `tsc && node dist/test.js` | Build and run tests |

### Build Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant NPM as "npm"
    participant TSC as "TypeScript Compiler"
    participant WebPack as "Webpack"
    participant Test as "Test Runner"
    
    Dev->>NPM: npm install
    NPM->>TSC: npm run prepare
    TSC->>TSC: Compile src/ → dist/
    
    Dev->>NPM: npm run test
    NPM->>TSC: tsc (rebuild if needed)
    TSC->>Test: node dist/test.js
    
    Dev->>WebPack: webpack (manual)
    WebPack->>WebPack: Bundle src/webpackEntry.ts → webpack/deobfuscator.js
```

**Sources:** [package.json:8-11]()

### Development Workflow

1. **Source modification**: Edit TypeScript files in `src/`
2. **Automatic compilation**: `npm install` triggers `prepare` script
3. **Testing**: `npm test` rebuilds and runs test suite
4. **Browser bundle**: Manual webpack execution for web deployment

The build system ensures that all distribution targets remain synchronized with source changes while optimizing each output for its specific deployment environment.

**Sources:** [package.json:8-11](), [webpack.config.js:1-47](), [tsconfig.json:1-110]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input/source.js](input/source.js)
- [output/output.js](output/output.js)
- [src/test.ts](src/test.ts)

</details>



This document covers the testing approach used in the obfuscator-io-deobfuscator project. The testing system is designed around manual verification using sample obfuscated JavaScript files to validate the deobfuscation pipeline's effectiveness. For information about the core deobfuscation engine itself, see [Deobfuscation Engine](#2.1). For details about the build system that supports testing, see [Build System](#4.1).

## Testing Infrastructure Overview

The testing system follows a simple file-based approach where obfuscated JavaScript samples are processed through the deobfuscation pipeline and the results are compared against expected outputs. This manual testing methodology allows developers to verify that transformations work correctly on real-world obfuscated code.

### Testing Workflow

The testing process flows through several key components that mirror the main deobfuscation pipeline:

```mermaid
flowchart TD
    INPUT["input/source.js<br/>Obfuscated Test File"] --> PARSE["@babel/parser<br/>Parse to AST"]
    PARSE --> DEOB["Deobfuscator<br/>Execute Pipeline"]
    DEOB --> OUTPUT["output/output.js<br/>Deobfuscated Result"]
    
    TEST_SCRIPT["src/test.ts<br/>Test Runner"] --> INPUT
    TEST_SCRIPT --> PARSE
    TEST_SCRIPT --> DEOB
    TEST_SCRIPT --> OUTPUT
    
    MANUAL["Manual Verification"] --> OUTPUT
    EXPECTED["Expected Output"] --> MANUAL
```

Sources: [src/test.ts:1-12](), [input/source.js:1-114](), [output/output.js:1-4]()

### Test File Structure

The testing system relies on three main file categories that represent different stages of the deobfuscation process:

```mermaid
graph TB
    subgraph "Test Input"
        SOURCE["input/source.js<br/>Heavily Obfuscated"]
    end
    
    subgraph "Test Runner"
        TEST_TS["src/test.ts<br/>fs.readFileSync()<br/>Deobfuscator.execute()<br/>fs.writeFileSync()"]
    end
    
    subgraph "Test Output"
        OUTPUT["output/output.js<br/>Clean Deobfuscated Code"]
    end
    
    SOURCE --> TEST_TS
    TEST_TS --> OUTPUT
    
    subgraph "Verification"
        MANUAL_CHECK["Manual Code Review"]
        EXPECTED_BEHAVIOR["Expected: console.log('Hello World!')"]
    end
    
    OUTPUT --> MANUAL_CHECK
    EXPECTED_BEHAVIOR --> MANUAL_CHECK
```

Sources: [src/test.ts:5-11](), [input/source.js:87-113](), [output/output.js:1-4]()

## Test Runner Implementation

The main test execution is handled by a simple TypeScript script that orchestrates the deobfuscation process:

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| File Reading | Load obfuscated source code | [src/test.ts:5]() |
| AST Parsing | Convert to abstract syntax tree | [src/test.ts:6]() |
| Deobfuscation | Execute transformation pipeline | [src/test.ts:8-9]() |
| Output Writing | Save deobfuscated result | [src/test.ts:11]() |

The test runner creates a `Deobfuscator` instance and calls the `execute()` method to run the full transformation pipeline. This mirrors exactly how the deobfuscator would be used programmatically in production.

Sources: [src/test.ts:1-12]()

## Sample Test Input Analysis

The test input file demonstrates various obfuscation techniques that the deobfuscator must handle:

### String Array Obfuscation

The test file contains a complex string array system with rotation and wrapper functions:

```mermaid
graph TD
    STRING_ARRAY["_0x817a()<br/>String Array Function"] --> STRING_DATA["Array of encoded strings<br/>['1024980zFxQUx', 'Hello', '\\x20Worl', ...]"]
    
    WRAPPER_FUNC["_0x193f()<br/>String Array Wrapper"] --> INDEX_CALC["Index calculation<br/>_0x1d800e - offset"]
    INDEX_CALC --> LOOKUP["_0x20639e[_0x1d800e]<br/>Array lookup"]
    
    ROTATION_IIFE["Self-executing rotation<br/>(function (_0x34e636, _0x53440b)"] --> SHUFFLE["Array.push(Array.shift())<br/>Rotate string positions"]
    
    STRING_ARRAY --> WRAPPER_FUNC
    WRAPPER_FUNC --> ROTATION_IIFE
    
    OBFUSCATED_CALLS["Multiple aliased calls<br/>_0x4cd602, _0x45056, etc."] --> WRAPPER_FUNC
```

Sources: [input/source.js:1-11](), [input/source.js:63-86](), [input/source.js:12-62]()

### Variable and Control Flow Obfuscation

The actual business logic is heavily obfuscated with meaningless variable names and complex expressions:

```mermaid
graph TD
    MAIN_FUNC["hi()<br/>Main function"] --> OBJ_CREATE["_0x15e9fa = {}<br/>Object creation"]
    
    OBJ_CREATE --> PROP_SET["Object property assignment<br/>Complex string concatenation"]
    PROP_SET --> CONSOLE_CALL["console[_0x411fb3(...)]<br/>Obfuscated console.log call"]
    
    subgraph "Aliased Functions"
        ALIAS1["_0x2ab991"]
        ALIAS2["_0x234ffa"] 
        ALIAS3["_0x411fb3"]
        ALIAS4["_0x47ecf1"]
        ALIAS5["_0x109730"]
    end
    
    ALIAS1 --> WRAPPER_FUNC["_0x193f wrapper"]
    ALIAS2 --> WRAPPER_FUNC
    ALIAS3 --> WRAPPER_FUNC
    ALIAS4 --> WRAPPER_FUNC
    ALIAS5 --> WRAPPER_FUNC
    
    WRAPPER_FUNC --> STRING_ARRAY
```

Sources: [input/source.js:87-113]()

## Expected Test Output

The deobfuscation process should transform the complex obfuscated input into clean, readable code:

| Aspect | Obfuscated Input | Deobfuscated Output |
|--------|------------------|-------------------|
| Function names | `_0x193f`, `_0x817a`, multiple aliases | Clear function names |
| String handling | String array with rotation | Direct string literals |
| Variable names | `_0x15e9fa`, `_0x51d980` | Simplified or removed |
| Control flow | Complex IIFE with rotation logic | Straightforward execution |
| Final behavior | Heavily obfuscated console.log | `console.log("Hello World!")` |

The expected output demonstrates successful deobfuscation by reducing the 114-line obfuscated file to a clean 4-line implementation.

Sources: [output/output.js:1-4]()

## Running Tests

To execute the test suite:

1. Ensure the input test file exists at `input/source.js`
2. Run the test script: `ts-node src/test.ts` or compile and run with Node.js
3. Check the generated output at `output/output.js`
4. Manually verify the deobfuscated code matches expected behavior

The testing approach prioritizes practical verification over automated assertions, allowing developers to inspect the quality of deobfuscation results and identify areas for improvement in the transformation pipeline.

Sources: [src/test.ts:1-12]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document explains the key dependencies that enable the obfuscator-io-deobfuscator system to parse, transform, and generate JavaScript code. The dependencies fall into three main categories: AST processing libraries (primarily the Babel ecosystem), build system tools, and CLI utilities.

For information about how these dependencies are used in the build process, see [Build System](#4.1). For details on AST processing implementation, see [AST Processing](#5.1).

## Core AST Processing Dependencies

The deobfuscator relies heavily on the Babel ecosystem for JavaScript AST manipulation. These dependencies provide the foundation for parsing obfuscated code, traversing and transforming the syntax tree, and generating clean output.

```mermaid
graph TB
    subgraph "Babel Ecosystem"
        PARSER["@babel/parser<br/>^7.22.4"]
        TRAVERSE["@babel/traverse<br/>^7.22.4"] 
        GENERATOR["@babel/generator<br/>^7.22.3"]
        TYPES["@babel/types<br/>^7.22.4"]
    end
    
    subgraph "Pattern Matching"
        MATCHERS["@codemod/matchers<br/>^1.7.1"]
    end
    
    subgraph "AST Processing Flow"
        INPUT["Obfuscated JavaScript"]
        AST["Abstract Syntax Tree"]
        TRANSFORMED["Transformed AST"]
        OUTPUT["Deobfuscated JavaScript"]
    end
    
    INPUT --> PARSER
    PARSER --> AST
    AST --> TRAVERSE
    TRAVERSE --> TRANSFORMED
    TRANSFORMED --> GENERATOR
    GENERATOR --> OUTPUT
    
    TYPES --> TRAVERSE
    TYPES --> GENERATOR
    MATCHERS --> TRAVERSE
```

### Babel Parser
The `@babel/parser` dependency converts JavaScript source code into an Abstract Syntax Tree (AST). It supports parsing obfuscated code patterns and modern JavaScript features that obfuscators might use.

### Babel Traverse  
The `@babel/traverse` library provides the core traversal mechanism for walking through AST nodes. All transformation modules use this to locate and modify specific code patterns during deobfuscation.

### Babel Types
The `@babel/types` package provides utilities for creating, validating, and manipulating AST nodes. It ensures type safety when transformations modify the syntax tree.

### Babel Generator
The `@babel/generator` dependency converts the transformed AST back into JavaScript source code, producing the final deobfuscated output.

### CodeMod Matchers
The `@codemod/matchers` library provides pattern matching utilities that simplify finding specific AST structures during transformation passes.

Sources: [package.json:14-21]()

## Build System Dependencies

The build system dependencies enable TypeScript compilation, module bundling, and code optimization for distribution across multiple platforms.

```mermaid
graph LR
    subgraph "TypeScript Toolchain"
        TS["typescript<br/>^5.1.3"]
        TS_LOADER["ts-loader<br/>^9.4.4"]
        NODE_TYPES["@types/node<br/>^20.2.5"]
    end
    
    subgraph "Webpack Build Pipeline"
        WEBPACK["webpack<br/>^5.88.2"]
        WEBPACK_CLI["webpack-cli<br/>^5.1.4"]
        TERSER["terser-webpack-plugin<br/>^5.3.9"]
    end
    
    subgraph "Browser Compatibility"
        PATH_BROWSERIFY["path-browserify<br/>^1.0.1"]
    end
    
    TS --> TS_LOADER
    TS_LOADER --> WEBPACK
    NODE_TYPES --> TS
    WEBPACK_CLI --> WEBPACK
    TERSER --> WEBPACK
    PATH_BROWSERIFY --> WEBPACK
```

### TypeScript Compiler
The `typescript` dependency compiles TypeScript source files to JavaScript, providing type safety during development while enabling the use of modern language features.

### Webpack Bundler
The `webpack` package bundles the compiled JavaScript modules for different target environments, including CLI tools, library distributions, and web interfaces.

### Terser Plugin
The `terser-webpack-plugin` minimizes the output bundles, reducing file sizes for distribution while maintaining functionality.

### Path Browserify
The `path-browserify` dependency provides Node.js path utilities for browser environments, enabling the deobfuscator to run in web contexts.

Sources: [package.json:23-32]()

## CLI and Utility Dependencies

These dependencies provide command-line interface capabilities and Node.js runtime support.

```mermaid
graph TB
    subgraph "CLI Framework"
        COMMANDER["commander<br/>^12.0.0"]
    end
    
    subgraph "Runtime Support"  
        NODE_TYPES["@types/node<br/>^20.2.5"]
    end
    
    subgraph "Testing Framework"
        ASSERT["assert<br/>^2.1.0"]
    end
    
    subgraph "CLI Usage"
        CLI_ARGS["Command Arguments"]
        OPTIONS["Configuration Options"] 
        FILES["Input/Output Files"]
    end
    
    CLI_ARGS --> COMMANDER
    OPTIONS --> COMMANDER
    FILES --> COMMANDER
    NODE_TYPES --> CLI_ARGS
    ASSERT --> NODE_TYPES
```

### Commander.js
The `commander` library handles CLI argument parsing, option validation, and help text generation for the command-line interface defined in the CLI entry point.

### Node.js Types
The `@types/node` package provides TypeScript definitions for Node.js APIs, enabling type-safe usage of file system operations, process management, and other runtime features.

### Assert Library
The `assert` dependency provides testing utilities for validating deobfuscation results and ensuring transformation correctness.

Sources: [package.json:20-21](), [package.json:25]()

## Dependency Version Management

The project uses semantic versioning with caret ranges to balance stability and security updates. The lock file ensures reproducible builds across different environments.

| Dependency Category | Version Strategy | Purpose |
|-------------------|------------------|---------|
| Babel Ecosystem | `^7.22.x` | Consistent AST API compatibility |
| Build Tools | `^5.x` | Major version alignment |
| CLI Tools | `^12.x` | Stable interface contracts |
| TypeScript | `^5.x` | Modern language features |

### Lock File Management
The `package-lock.json` maintains exact dependency versions and transitive dependency trees, ensuring consistent builds across development and production environments.

### Babel Version Alignment
All Babel packages use compatible version ranges (`^7.22.x`) to prevent API mismatches between parser, traversal, and generation components.

Sources: [package.json:14-21](), [package-lock.json:1-33]()

## Dependency Architecture Overview

The dependencies form a layered architecture where each layer provides specific capabilities to the deobfuscation pipeline.

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["CLI Interface"]
        API["Programmatic API"] 
        WEB["Web Interface"]
    end
    
    subgraph "Deobfuscation Layer"
        DEOB["Deobfuscator Engine"]
        TRANSFORMS["Transformation Modules"]
    end
    
    subgraph "AST Processing Layer"
        BABEL_PARSE["@babel/parser"]
        BABEL_TRAVERSE["@babel/traverse"]
        BABEL_GENERATE["@babel/generator"]
        BABEL_TYPES["@babel/types"]
        MATCHERS["@codemod/matchers"]
    end
    
    subgraph "Runtime Layer"
        NODE["Node.js Runtime"]
        FS["File System"]
        PROCESS["Process APIs"]
    end
    
    CLI --> DEOB
    API --> DEOB
    WEB --> DEOB
    
    DEOB --> TRANSFORMS
    TRANSFORMS --> BABEL_TRAVERSE
    TRANSFORMS --> MATCHERS
    
    BABEL_TRAVERSE --> BABEL_TYPES
    BABEL_TRAVERSE --> BABEL_PARSE
    BABEL_TRAVERSE --> BABEL_GENERATE
    
    BABEL_PARSE --> NODE
    BABEL_GENERATE --> FS
    CLI --> PROCESS
```

This architecture ensures clean separation between application interfaces, transformation logic, AST manipulation, and runtime services. Each layer depends only on the layers below it, maintaining modularity and testability.

Sources: [package.json:14-32](), [package-lock.json:6-33]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/declaration.ts](src/deobfuscator/helpers/declaration.ts)
- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



This document covers the lower-level implementation mechanics of the obfuscator-io-deobfuscator system, focusing on technical implementation patterns, AST processing details, and helper utilities that support the transformation pipeline. For high-level architecture concepts, see [Architecture Overview](#1.2). For specific transformation algorithms, see [Transformation Modules](#3).

## AST Processing Implementation

The deobfuscator relies heavily on the Babel ecosystem for JavaScript AST manipulation. The core processing flow involves three main phases: parsing, transformation, and code generation.

### Babel Integration Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        SOURCE["source: string"]
        PARSE_OPTS["parseOptions: {sourceType: 'unambiguous'}"]
    end
    
    subgraph "Babel Parser"
        PARSER["@babel/parser.parse()"]
        AST_OUT["ast: t.File"]
    end
    
    subgraph "AST Transformation"
        DEOB_CLASS["Deobfuscator"]
        TRAVERSE["@babel/traverse"]
        VISITOR["visitor: NodePath"]
    end
    
    subgraph "Code Generation"
        GENERATOR["@babel/generator"]
        OUTPUT["output: string"]
    end
    
    subgraph "Type System"
        TYPES["@babel/types"]
        TYPE_GUARDS["t.isIdentifier(), t.isCallExpression()"]
        BUILDERS["t.identifier(), t.callExpression()"]
    end
    
    SOURCE --> PARSER
    PARSE_OPTS --> PARSER
    PARSER --> AST_OUT
    
    AST_OUT --> DEOB_CLASS
    DEOB_CLASS --> TRAVERSE
    TRAVERSE --> VISITOR
    
    VISITOR --> TYPES
    TYPES --> TYPE_GUARDS
    TYPES --> BUILDERS
    
    DEOB_CLASS --> GENERATOR
    GENERATOR --> OUTPUT
```

Sources: [src/webpackEntry.ts:11-17]()

The entry point demonstrates the core AST processing pattern used throughout the system. The `parse()` function from `@babel/parser` converts JavaScript source code into an AST with `sourceType: 'unambiguous'` to handle both module and script contexts automatically.

### Expression Manipulation Patterns

The system implements several key patterns for safe AST manipulation:

```mermaid
graph LR
    subgraph "Expression Copying"
        ORIG["original: t.Expression"]
        GENERATE_STEP["generate(expression).code"]
        PARSE_STEP["parseExpression(code)"]
        COPY["copy: t.Expression"]
    end
    
    subgraph "Property Access"
        OBJ["obj: any"]
        PROP_KEY["property: string"]
        SET_PROP["setProperty()"]
        GET_PROP["getProperty()"]
    end
    
    subgraph "Type Safety"
        NODE["node: t.Node"]
        TYPE_CHECK["t.isExpression(node)"]
        SAFE_CAST["node as t.Expression"]
    end
    
    ORIG --> GENERATE_STEP
    GENERATE_STEP --> PARSE_STEP
    PARSE_STEP --> COPY
    
    OBJ --> SET_PROP
    PROP_KEY --> SET_PROP
    OBJ --> GET_PROP
    PROP_KEY --> GET_PROP
    
    NODE --> TYPE_CHECK
    TYPE_CHECK --> SAFE_CAST
```

Sources: [src/deobfuscator/helpers/misc.ts:10-12](), [src/deobfuscator/helpers/misc.ts:20-32]()

The `copyExpression` function implements a pattern used throughout the codebase for creating deep copies of AST nodes. This prevents reference sharing issues when the same expression needs to be reused in multiple locations.

## Core Execution Flow Implementation

### Deobfuscator Class Structure

The main `Deobfuscator` class orchestrates the transformation pipeline through a specific execution pattern:

```mermaid
flowchart TD
    subgraph "Initialization"
        CONSTRUCTOR["new Deobfuscator(ast, config)"]
        AST_STORE["this.ast = ast"]
        CONFIG_STORE["this.config = config"]
    end
    
    subgraph "Execution Loop"
        EXECUTE["execute()"]
        ITERATION["iteration < 50"]
        CHANGES_FLAG["hasChanges = false"]
    end
    
    subgraph "Transformation Pipeline"
        UNUSED["UnusedVariableRemover.execute()"]
        CONST_PROP["ConstantPropagator.execute()"]
        REASSIGN["ReassignmentRemover.execute()"]
        DEAD_BRANCH["DeadBranchRemover.execute()"]
        OBJ_PACK["ObjectPacker.execute()"]
        PROXY_FUNC["ProxyFunctionInliner.execute()"]
        EXPR_SIMP["ExpressionSimplifier.execute()"]
        SEQ_SPLIT["SequenceSplitter.execute()"]
        CTRL_FLOW["ControlFlowRecoverer.execute()"]
        PROP_SIMP["PropertySimplifier.execute()"]
        ANTI_TAMP["AntiTamperRemover.execute()"]
        OBJ_SIMP["ObjectSimplifier.execute()"]
        STR_REV["StringRevealer.execute()"]
    end
    
    subgraph "Output Generation"
        GEN_CODE["generate(this.ast)"]
        RETURN_STR["return code"]
    end
    
    CONSTRUCTOR --> AST_STORE
    CONSTRUCTOR --> CONFIG_STORE
    AST_STORE --> EXECUTE
    
    EXECUTE --> ITERATION
    ITERATION --> CHANGES_FLAG
    CHANGES_FLAG --> UNUSED
    
    UNUSED --> CONST_PROP
    CONST_PROP --> REASSIGN
    REASSIGN --> DEAD_BRANCH
    DEAD_BRANCH --> OBJ_PACK
    OBJ_PACK --> PROXY_FUNC
    PROXY_FUNC --> EXPR_SIMP
    EXPR_SIMP --> SEQ_SPLIT
    SEQ_SPLIT --> CTRL_FLOW
    CTRL_FLOW --> PROP_SIMP
    PROP_SIMP --> ANTI_TAMP
    ANTI_TAMP --> OBJ_SIMP
    OBJ_SIMP --> STR_REV
    
    STR_REV --> ITERATION
    ITERATION --> GEN_CODE
    GEN_CODE --> RETURN_STR
```

Sources: [src/webpackEntry.ts:14-15]()

The execution follows a fixed pipeline order where each transformation can create opportunities for subsequent transformations, requiring multiple iterations until no more changes occur.

## Helper Utilities and Patterns

### Declaration and Assignment Handling

The system implements sophisticated type-safe patterns for handling variable declarations and assignments:

```mermaid
graph TB
    subgraph "Type Definitions"
        DECL_STMT["DeclarationOrAssignmentStatement<T, V>"]
        DECL_EXPR["DeclarationOrAssignmentExpression<T, V>"]
        VAR_DECL["t.VariableDeclaration"]
        ASSIGN_EXPR["t.AssignmentExpression"]
    end
    
    subgraph "Type Guards"
        IS_DECL_STMT["isDeclarationOrAssignmentStatement()"]
        IS_DECL_EXPR["isDeclarationOrAssignmentExpression()"]
        IS_ID_FUNC["isId: isTypeFunction<T>"]
        IS_VAL_FUNC["isValue: isTypeFunction<V>"]
    end
    
    subgraph "Validation Logic"
        CHECK_VAR["t.isVariableDeclaration(node)"]
        CHECK_ASSIGN["t.isAssignmentExpression(node)"]
        CHECK_SINGLE["declarations.length == 1"]
        CHECK_INIT["init !== null"]
    end
    
    DECL_STMT --> IS_DECL_STMT
    DECL_EXPR --> IS_DECL_EXPR
    
    IS_DECL_STMT --> IS_ID_FUNC
    IS_DECL_STMT --> IS_VAL_FUNC
    
    IS_ID_FUNC --> CHECK_VAR
    IS_VAL_FUNC --> CHECK_ASSIGN
    CHECK_VAR --> CHECK_SINGLE
    CHECK_ASSIGN --> CHECK_INIT
```

Sources: [src/deobfuscator/helpers/declaration.ts:4-8](), [src/deobfuscator/helpers/declaration.ts:19-35](), [src/deobfuscator/helpers/declaration.ts:45-64]()

These helper types and functions provide type-safe ways to match and extract variable declarations and assignments that follow specific patterns, enabling transformations to work with strongly-typed AST node constraints.

### Generic Type Constraints

The declaration helpers demonstrate advanced TypeScript patterns used throughout the codebase:

| Type Parameter | Constraint | Purpose |
|---|---|---|
| `T` | `extends t.LVal` | Ensures left-hand side is a valid assignment target |
| `V` | `extends t.Expression` | Ensures right-hand side is a valid expression |
| `isTypeFunction<T>` | Type guard function | Provides runtime type checking with compile-time safety |

The `isDeclarationOrAssignmentStatement` function handles both variable declarations (`var x = value`) and assignment expressions (`x = value`) in a unified way, which is essential for transformations that need to work with both patterns.

## AST Node Manipulation Safety

### Expression Cloning Strategy

The system implements a specific strategy for safe AST node manipulation:

```mermaid
graph LR
    subgraph "Problem"
        SHARED_REF["Shared AST References"]
        MUTATION["Node Mutations"]
        CORRUPTION["AST Corruption"]
    end
    
    subgraph "Solution"
        CLONE_FUNC["copyExpression()"]
        SERIALIZE["generate(node).code"]
        REPARSE["parseExpression(code)"]
        NEW_NODE["Fresh AST Node"]
    end
    
    subgraph "Usage Pattern"
        ORIGINAL["original: t.Expression"]
        COPY["copy = copyExpression(original)"]
        SAFE_MODIFY["Modify copy safely"]
    end
    
    SHARED_REF --> MUTATION
    MUTATION --> CORRUPTION
    
    CORRUPTION --> CLONE_FUNC
    CLONE_FUNC --> SERIALIZE
    SERIALIZE --> REPARSE
    REPARSE --> NEW_NODE
    
    ORIGINAL --> COPY
    COPY --> SAFE_MODIFY
```

Sources: [src/deobfuscator/helpers/misc.ts:10-12]()

This approach ensures that when AST nodes need to be reused in multiple locations, each usage gets an independent copy, preventing unintended side effects from modifications.

### Property Access Abstraction

The helper utilities provide abstraction over object property access:

```mermaid
graph TB
    subgraph "Direct Access Issues"
        DIRECT["obj.property"]
        STATIC_KEY["Hardcoded property names"]
        TYPE_UNSAFE["No type safety"]
    end
    
    subgraph "Helper Functions"
        SET_PROP["setProperty(obj, key, value)"]
        GET_PROP["getProperty(obj, key)"]
        DYNAMIC_KEY["Dynamic property names"]
        TYPE_CAST["Type casting abstraction"]
    end
    
    DIRECT --> STATIC_KEY
    STATIC_KEY --> TYPE_UNSAFE
    
    TYPE_UNSAFE --> SET_PROP
    SET_PROP --> GET_PROP
    GET_PROP --> DYNAMIC_KEY
    DYNAMIC_KEY --> TYPE_CAST
```

Sources: [src/deobfuscator/helpers/misc.ts:20-32]()

These functions provide a consistent interface for dynamic property access while maintaining type safety through casting to `Record<string, any>`.

The implementation details reveal a system built with careful attention to AST manipulation safety, type correctness, and extensible patterns that support the complex transformation pipeline requirements.

---

# Page: AST Processing

# AST Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts](src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts)
- [src/deobfuscator/transformations/strings/stringRevealer.ts](src/deobfuscator/transformations/strings/stringRevealer.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



This page documents how the deobfuscator uses Abstract Syntax Tree (AST) processing to parse, analyze, and transform JavaScript code. The system relies heavily on the Babel ecosystem to convert JavaScript source code into manipulable AST nodes, traverse and modify those nodes, and generate clean JavaScript output.

For information about the specific transformations that operate on the AST, see [Transformation Modules](#3). For details about the overall system architecture, see [Architecture Overview](#1.2).

## Babel Ecosystem Integration

The deobfuscator is built on top of the Babel ecosystem, which provides a comprehensive set of tools for JavaScript AST processing. The system uses four core Babel packages that work together to enable code transformation.

```mermaid
graph TB
    SRC["JavaScript Source Code"] --> PARSER["@babel/parser"]
    PARSER --> AST["Abstract Syntax Tree"]
    AST --> TRAVERSE["@babel/traverse"]
    TRAVERSE --> TYPES["@babel/types"]
    TYPES --> MODIFIED["Modified AST"]
    MODIFIED --> GENERATOR["@babel/generator"]
    GENERATOR --> OUTPUT["Generated JavaScript"]
    
    TRAVERSE --> VISITOR["Visitor Pattern"]
    VISITOR --> NODEPATH["NodePath Objects"]
    NODEPATH --> SCOPE["Scope Analysis"]
    SCOPE --> BINDING["Binding Tracking"]
```

**AST Processing Pipeline Flow**

Sources: [src/webpackEntry.ts:1-18](), [src/deobfuscator/transformations/strings/stringRevealer.ts:1-13]()

## AST Parsing

The parsing phase converts JavaScript source code into an AST using `@babel/parser`. The parser is configured to handle ambiguous source types, automatically detecting whether code should be parsed as a script or module.

| Parser Feature | Configuration | Purpose |
|----------------|---------------|---------|
| Source Type | `unambiguous` | Auto-detect script vs module |
| Error Handling | Default | Robust parsing of obfuscated code |
| Plugin Support | Default | Support for modern JavaScript features |

The entry point demonstrates the basic parsing pattern:

```mermaid
flowchart LR
    INPUT["source: string"] --> PARSE["parse(source, options)"]
    PARSE --> AST_NODE["AST: t.File"]
    AST_NODE --> DEOBFUSCATOR["Deobfuscator instance"]
```

**Parsing Entry Point**

Sources: [src/webpackEntry.ts:12]()

## AST Traversal

The traversal phase uses `@babel/traverse` to walk through AST nodes using the visitor pattern. Each transformation defines visitor methods that are called when specific node types are encountered during traversal.

```mermaid
graph TB
    AST["Abstract Syntax Tree"] --> TRAVERSE_CALL["traverse(ast, visitors)"]
    TRAVERSE_CALL --> VISITOR_METHODS["Visitor Methods"]
    
    subgraph VISITOR_METHODS["Visitor Methods"]
        ENTER["enter() - All nodes"]
        EXIT["exit() - All nodes"]
        SPECIFIC["Node-specific visitors"]
    end
    
    VISITOR_METHODS --> NODEPATH["NodePath objects"]
    NODEPATH --> NODE_OPS["Node Operations"]
    
    subgraph NODE_OPS["Node Operations"]
        REPLACE["path.replaceWith()"]
        REMOVE["path.remove()"]
        SKIP["path.skip()"]
        STOP["path.stop()"]
    end
```

**Traversal and Visitor Pattern**

The `StringRevealer` transformation demonstrates complex traversal patterns, using the `enter` visitor to process all nodes and applying specific logic based on node characteristics.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:34-305]()

## AST Node Manipulation

The system uses `@babel/types` for creating, testing, and manipulating AST nodes. This package provides factory functions for creating nodes, type guards for testing node types, and utilities for working with node properties.

```mermaid
graph LR
    subgraph TYPE_GUARDS["Type Guards"]
        IS_FUNCTION["t.isFunction()"]
        IS_IDENTIFIER["t.isIdentifier()"]
        IS_CALL["t.isCallExpression()"]
        IS_LITERAL["t.isStringLiteral()"]
    end
    
    subgraph FACTORY_FUNCTIONS["Factory Functions"]
        MAKE_IDENTIFIER["t.identifier()"]
        MAKE_STRING["t.stringLiteral()"]
        MAKE_CALL["t.callExpression()"]
        MAKE_MEMBER["t.memberExpression()"]
    end
    
    subgraph NODE_UTILITIES["Node Utilities"]
        CLONE["t.cloneNode()"]
        SHALLOW_EQUAL["t.shallowEqual()"]
        IS_VALID["t.isValidIdentifier()"]
    end
    
    TYPE_GUARDS --> DECISION_LOGIC["Decision Logic"]
    FACTORY_FUNCTIONS --> NODE_CREATION["Node Creation"]
    NODE_UTILITIES --> NODE_MANIPULATION["Node Manipulation"]
```

**@babel/types Usage Patterns**

The `ProxyFunction` class demonstrates sophisticated node manipulation, using type guards to validate node structures and factory functions to create replacement expressions.

Sources: [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:20-34](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:76-84]()

## Code Generation

The final phase uses `@babel/generator` to convert the modified AST back into JavaScript source code. The generator handles formatting and produces clean, readable output from the transformed AST.

```mermaid
flowchart TB
    MODIFIED_AST["Modified AST"] --> GENERATOR["generate(ast, options)"]
    GENERATOR --> OUTPUT_OBJECT["{ code: string, map?: SourceMap }"]
    OUTPUT_OBJECT --> JAVASCRIPT_CODE["JavaScript Source Code"]
    
    subgraph GENERATOR_OPTIONS["Generator Options"]
        MINIFIED["minified: boolean"]
        SOURCEMAPS["sourceMaps: boolean"]
        COMMENTS["comments: boolean"]
    end
    
    GENERATOR_OPTIONS --> GENERATOR
```

**Code Generation Process**

The `copyExpression` utility function demonstrates a common pattern of round-trip processing, using the generator to serialize an expression and then re-parsing it to create a clean copy.

Sources: [src/deobfuscator/helpers/misc.ts:10-12]()

## NodePath and Scope Analysis

The traversal system provides `NodePath` objects that wrap AST nodes with additional functionality for manipulation and analysis. These objects provide access to parent nodes, scope information, and binding analysis.

```mermaid
graph TB
    NODEPATH["NodePath"] --> NODE_ACCESS["Node Access"]
    NODEPATH --> PARENT_ACCESS["Parent Access"]
    NODEPATH --> SCOPE_ACCESS["Scope Access"]
    NODEPATH --> BINDING_ACCESS["Binding Access"]
    
    subgraph NODE_ACCESS["Node Access"]
        NODE_PROP["path.node"]
        NODE_TYPE["path.type"]
        IS_TYPE["path.isType()"]
    end
    
    subgraph PARENT_ACCESS["Parent Access"]
        PARENT_PATH["path.parentPath"]
        PARENT_KEY["path.parentKey"]
        GET_FUNC_PARENT["path.getFunctionParent()"]
    end
    
    subgraph SCOPE_ACCESS["Scope Access"]
        SCOPE_PROP["path.scope"]
        SCOPE_BINDING["scope.getBinding()"]
        SCOPE_RENAME["scope.rename()"]
    end
    
    subgraph BINDING_ACCESS["Binding Access"]
        REF_PATHS["binding.referencePaths"]
        BINDING_KIND["binding.kind"]
        BINDING_SCOPE["binding.scope"]
    end
```

**NodePath Functionality**

The `StringRevealer` transformation extensively uses scope and binding analysis to track variable references and ensure safe transformations.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:63-66](), [src/deobfuscator/transformations/strings/stringRevealer.ts:71-200]()

## Integration with Transformations

Each transformation class interacts with the AST processing system through a standardized interface. Transformations receive the AST, perform traversals with custom visitor logic, and report whether changes were made.

```mermaid
graph TB
    TRANSFORMATION["Transformation Class"] --> AST_PROP["this.ast"]
    AST_PROP --> TRAVERSE_CALL["traverse(this.ast, visitors)"]
    TRAVERSE_CALL --> VISITOR_LOGIC["Custom Visitor Logic"]
    
    subgraph VISITOR_LOGIC["Custom Visitor Logic"]
        TYPE_CHECKING["Node Type Checking"]
        PATTERN_MATCHING["Pattern Matching"]
        SCOPE_ANALYSIS["Scope Analysis"]
        NODE_REPLACEMENT["Node Replacement"]
    end
    
    VISITOR_LOGIC --> CHANGE_TRACKING["Change Tracking"]
    CHANGE_TRACKING --> SETCHANGED["this.setChanged()"]
    SETCHANGED --> HASCHANGED["this.hasChanged()"]
```

**Transformation-AST Integration**

The transformation system uses the `traverse` function with custom visitor objects to implement specific deobfuscation techniques. Each transformation maintains state about whether changes were made to enable iterative processing.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:31-306](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:100-122]()

## Visitor Pattern Implementation

The visitor pattern is central to AST processing, allowing transformations to define custom logic for different node types. The system supports both generic visitors that handle all nodes and specific visitors for particular node types.

| Visitor Type | Syntax | Use Case |
|--------------|--------|----------|
| Generic Enter | `enter(path)` | Process all nodes |
| Generic Exit | `exit(path)` | Post-process all nodes |
| Specific Type | `FunctionDeclaration(path)` | Handle specific node types |
| Multiple Types | `"Identifier\|MemberExpression"(path)` | Handle multiple types |

The `ProxyFunction` class demonstrates targeted traversal with specific visitor logic for identifier nodes, while the `StringRevealer` uses generic visitors with complex conditional logic.

Sources: [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:100-117](), [src/deobfuscator/transformations/strings/stringRevealer.ts:34-304]()

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/declaration.ts](src/deobfuscator/helpers/declaration.ts)
- [src/deobfuscator/helpers/expression.ts](src/deobfuscator/helpers/expression.ts)
- [src/deobfuscator/helpers/misc.ts](src/deobfuscator/helpers/misc.ts)
- [src/webpackEntry.ts](src/webpackEntry.ts)

</details>



## Purpose and Scope

This document covers the utility functions, types, and helper modules that support the transformation pipeline in the obfuscator-io-deobfuscator system. These utilities provide low-level operations for AST manipulation, type checking, and code analysis that are shared across multiple transformation modules.

For information about the transformation modules that use these utilities, see [Transformation Modules](#3). For details about AST processing fundamentals, see [AST Processing](#5.1).

## Helper Module Architecture

The helper utilities are organized into specialized modules that provide different categories of functionality to the transformation system.

### Helper Module Organization

```mermaid
graph TB
    subgraph "Helper Modules"
        MISC["misc.ts<br/>General Utilities"]
        DECL["declaration.ts<br/>Declaration/Assignment Helpers"]
        EXPR["expression.ts<br/>Expression Analysis"]
        VAR["variable.ts<br/>Variable Analysis"]
    end
    
    subgraph "Transformation Modules"
        CONST_PROP["ConstantPropagator"]
        STR_REV["StringRevealer"]
        EXPR_SIMP["ExpressionSimplifier"]
        REASSIGN["ReassignmentRemover"]
    end
    
    MISC --> CONST_PROP
    MISC --> STR_REV
    DECL --> CONST_PROP
    DECL --> REASSIGN
    EXPR --> EXPR_SIMP
    VAR --> CONST_PROP
    VAR --> REASSIGN
```

Sources: [src/deobfuscator/helpers/misc.ts:1-33](), [src/deobfuscator/helpers/declaration.ts:1-65](), [src/deobfuscator/helpers/expression.ts:1-13]()

## Expression Analysis Helpers

The expression helper module provides utilities for analyzing and working with JavaScript expressions in the AST.

### Expression Helper Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `isNegativeNumericLiteral` | Detects unary expressions representing negative numbers | Type predicate |

The `isNegativeNumericLiteral` function specifically identifies patterns like `-42` in the AST, which appear as unary expressions with a minus operator and a numeric literal argument.

```mermaid
graph LR
    INPUT["AST Node"] --> CHECK["isNegativeNumericLiteral()"]
    CHECK --> UNARY{"t.isUnaryExpression()"}
    UNARY -->|true| OP{"operator === '-'"}
    UNARY -->|false| FALSE["false"]
    OP -->|true| NUM{"t.isNumericLiteral(argument)"}
    OP -->|false| FALSE
    NUM -->|true| TRUE["UnaryExpression & { operator: '-'; argument: NumericLiteral }"]
    NUM -->|false| FALSE
```

Sources: [src/deobfuscator/helpers/expression.ts:8-12]()

## Declaration and Assignment Helpers

The declaration helper module provides sophisticated type definitions and checking functions for working with variable declarations and assignments in a unified way.

### Core Type Definitions

The module defines generic types that can represent either variable declarations or assignment expressions:

- `DeclarationOrAssignmentStatement<T, V>` - Handles statements that declare or assign variables
- `DeclarationOrAssignmentExpression<T, V>` - Handles expressions that declare or assign variables

### Declaration Pattern Matching

```mermaid
graph TD
    NODE["AST Node"] --> STMT_CHECK["isDeclarationOrAssignmentStatement()"]
    NODE --> EXPR_CHECK["isDeclarationOrAssignmentExpression()"]
    
    STMT_CHECK --> VAR_DECL{"t.isVariableDeclaration()"}
    STMT_CHECK --> EXPR_STMT{"t.isExpressionStatement()"}
    
    VAR_DECL -->|true| SINGLE_DECL{"declarations.length === 1"}
    EXPR_STMT -->|true| ASSIGN_EXPR{"t.isAssignmentExpression()"}
    
    SINGLE_DECL -->|true| ID_CHECK["isId(id)"]
    ASSIGN_EXPR -->|true| LEFT_CHECK["isId(left)"]
    
    ID_CHECK --> INIT_CHECK["isValue(init)"]
    LEFT_CHECK --> RIGHT_CHECK["isValue(right)"]
    
    INIT_CHECK -->|true| MATCH_STMT["DeclarationOrAssignmentStatement"]
    RIGHT_CHECK -->|true| MATCH_STMT
```

Sources: [src/deobfuscator/helpers/declaration.ts:4-8](), [src/deobfuscator/helpers/declaration.ts:19-35](), [src/deobfuscator/helpers/declaration.ts:45-64]()

## General Utility Functions

The misc helper module provides fundamental utilities for AST manipulation and object property access.

### AST Manipulation Utilities

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `copyExpression` | Creates deep copy of expressions | Parse → Generate → Parse cycle |
| `setProperty` | Sets object properties dynamically | Type-safe property assignment |
| `getProperty` | Gets object properties dynamically | Type-safe property access |

### Expression Copying Mechanism

The `copyExpression` function uses a serialize-deserialize approach to create true deep copies of AST expressions:

```mermaid
sequenceDiagram
    participant INPUT as "Original Expression"
    participant GEN as "generate()"
    participant CODE as "Generated Code"
    participant PARSE as "parseExpression()"
    participant OUTPUT as "Copied Expression"
    
    INPUT->>GEN: "expression"
    GEN->>CODE: "code string"
    CODE->>PARSE: "source code"
    PARSE->>OUTPUT: "new AST expression"
```

This approach ensures that the copied expression has no shared references with the original, preventing unintended mutations during transformations.

Sources: [src/deobfuscator/helpers/misc.ts:10-12](), [src/deobfuscator/helpers/misc.ts:20-22](), [src/deobfuscator/helpers/misc.ts:30-32]()

## Integration with Transformation Pipeline

Helper utilities integrate deeply with the transformation pipeline by providing the building blocks for complex AST analysis and manipulation operations.

### Helper Usage Patterns

```mermaid
graph TB
    subgraph "Transformation Flow"
        IDENTIFY["Identify Patterns"]
        ANALYZE["Analyze Structure"]
        TRANSFORM["Transform AST"]
        VALIDATE["Validate Changes"]
    end
    
    subgraph "Helper Functions"
        TYPE_CHECK["Type Predicates<br/>isNegativeNumericLiteral<br/>isDeclarationOrAssignment"]
        COPY["AST Copying<br/>copyExpression"]
        ACCESS["Property Access<br/>getProperty<br/>setProperty"]
    end
    
    IDENTIFY --> TYPE_CHECK
    ANALYZE --> TYPE_CHECK
    TRANSFORM --> COPY
    TRANSFORM --> ACCESS
    VALIDATE --> TYPE_CHECK
```

The helpers enable transformations to:
1. **Pattern Recognition** - Use type predicates to identify specific AST patterns
2. **Safe Mutation** - Copy expressions before modification to avoid side effects  
3. **Dynamic Access** - Access and modify object properties in a type-safe manner
4. **Unified Handling** - Treat declarations and assignments uniformly through helper types

Sources: [src/deobfuscator/helpers/misc.ts:1-33](), [src/deobfuscator/helpers/declaration.ts:1-65](), [src/deobfuscator/helpers/expression.ts:1-13]()