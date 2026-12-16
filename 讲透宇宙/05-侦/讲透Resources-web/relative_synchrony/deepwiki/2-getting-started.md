<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 2 Getting Started · fetched 2026-11-16 -->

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

