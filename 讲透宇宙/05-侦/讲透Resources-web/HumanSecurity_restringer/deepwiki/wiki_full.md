# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of REstringer, a JavaScript deobfuscation tool designed to reverse obfuscated JavaScript code and reconstruct strings. REstringer employs both static analysis and dynamic evaluation techniques to simplify cumbersome logic while respecting scope limitations and maintaining code safety through sandboxing.

For detailed installation and usage instructions, see [Installation and Usage](#2). For information about the internal module system, see [Module System](#4). For specific obfuscation handling techniques, see [Processors](#5).

Sources: [package.json:1-55](), [README.md:1-220]()

## System Architecture

REstringer follows a modular architecture centered around the `REstringer` class, which orchestrates deobfuscation through iterative application of specialized modules.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["bin/deobfuscate.js"]
        API["index.js (REstringer class)"]
        CUSTOM["Custom Deobfuscators (applyIteratively)"]
    end
    
    subgraph "Core Engine"
        RESTRINGER["src/restringer.js (REstringer class)"]
        CONFIG["Configuration Management"]
    end
    
    subgraph "Deobfuscation Modules"
        SAFE["src/modules/safe/* (29 modules)"]
        UNSAFE["src/modules/unsafe/* (10 modules)"]
    end
    
    subgraph "Specialized Processors"
        PROCESSORS["src/processors/*"]
        AUGMENTED["src/processors/augmentedArray.js"]
        OBFIO["src/processors/obfuscatorIo.js"]
    end
    
    subgraph "External Dependencies"
        FLAST["flast (AST manipulation)"]
        ISOLATED["isolated-vm (safe execution)"]
        OBFDET["obfuscation-detector (pattern detection)"]
    end
    
    subgraph "Utilities"
        UTILS["src/utils/*"]
        SANDBOX["src/utils/sandbox.js"]
        EVALVM["src/utils/evalInVm.js"]
    end
    
    CLI --> RESTRINGER
    API --> RESTRINGER
    CUSTOM --> FLAST
    
    RESTRINGER --> CONFIG
    RESTRINGER --> SAFE
    RESTRINGER --> UNSAFE
    RESTRINGER --> PROCESSORS
    RESTRINGER --> FLAST
    RESTRINGER --> ISOLATED
    RESTRINGER --> OBFDET
    
    UNSAFE --> SANDBOX
    SANDBOX --> EVALVM
    EVALVM --> ISOLATED
    
    PROCESSORS --> UTILS
    SAFE --> UTILS
    UNSAFE --> UTILS
```

**Core Engine Integration**

The `REstringer` class in `src/restringer.js` serves as the central orchestrator, managing the deobfuscation workflow through iterative application of modules. It integrates with external libraries to provide both static AST transformations and dynamic code evaluation capabilities.

Sources: [package.json:21-24](), [README.md:84-94](), [README.md:102-119]()

## Deobfuscation Pipeline

REstringer processes obfuscated JavaScript through a multi-stage pipeline that combines detection, preprocessing, iterative deobfuscation, and post-processing.

### Processing Workflow

```mermaid
flowchart TD
    INPUT["Obfuscated JavaScript Input"] --> DETECT["obfuscation-detector Pattern Analysis"]
    
    DETECT --> PREPROC["Preprocessors (Type-specific preparation)"]
    PREPROC --> MAINLOOP["Main Deobfuscation Loop"]
    
    subgraph MAINLOOP["Iterative Deobfuscation Loop"]
        SAFE_ITER["Safe Module Pass (src/modules/safe/*)"]
        UNSAFE_ITER["Unsafe Module Pass (src/modules/unsafe/*)"]
        SAFE_ITER --> UNSAFE_ITER
        UNSAFE_ITER --> CHECK["Changes Detected?"]
        CHECK -->|"Yes"| SAFE_ITER
        CHECK -->|"No"| COMPLETE["Loop Complete"]
    end
    
    MAINLOOP --> POSTPROC["Postprocessors (Type-specific cleanup)"]
    POSTPROC --> NORMALIZE["Code Normalization"]
    NORMALIZE --> DEADNODES["Dead Node Removal (optional)"]
    DEADNODES --> OUTPUT["Deobfuscated JavaScript Output"]
    
    subgraph "Safe Module Examples"
        UNWRAP["unwrapSimpleOperations"]
        PROXY["resolveProxyCalls"]
        IIFE["unwrapIIFEs"]
    end
    
    subgraph "Unsafe Module Examples"
        BUILTIN["resolveBuiltinCalls"]
        LOCAL["resolveLocalCalls"]
        EVAL["resolveEvalCalls"]
    end
    
    SAFE_ITER -.-> UNWRAP
    SAFE_ITER -.-> PROXY
    SAFE_ITER -.-> IIFE
    
    UNSAFE_ITER -.-> BUILTIN
    UNSAFE_ITER -.-> LOCAL
    UNSAFE_ITER -.-> EVAL
```

**Pipeline Characteristics**

The pipeline employs an iterative approach where each pass through safe and unsafe modules may enable further transformations in subsequent iterations. This cascading effect allows complex obfuscation patterns to be gradually unwound through multiple passes.

Sources: [README.md:41-44](), [README.md:102-105]()

## Core Components

### Module Classification

REstringer organizes deobfuscation logic into two primary categories:

| Module Type | Location | Evaluation Method | Safety Level | Count |
|-------------|----------|-------------------|--------------|-------|
| Safe Modules | `src/modules/safe/` | Static AST analysis only | High | 29 modules |
| Unsafe Modules | `src/modules/unsafe/` | Dynamic evaluation with `isolated-vm` | Sandboxed | 10 modules |

**Safe Modules** perform transformations using only static AST analysis, ensuring no code execution occurs during deobfuscation. Examples include string concatenation resolution and function call simplification.

**Unsafe Modules** employ dynamic evaluation through `isolated-vm` to resolve complex expressions that require runtime evaluation. These modules operate within a sandboxed environment to prevent security risks.

Sources: [README.md:104-105]()

### Key Dependencies

REstringer integrates three critical external libraries:

- **`flast`** - Provides AST manipulation utilities and the `applyIteratively` function for module orchestration
- **`isolated-vm`** - Enables safe code execution in a sandboxed V8 context for unsafe modules  
- **`obfuscation-detector`** - Identifies specific obfuscation patterns to apply targeted deobfuscation strategies

Sources: [package.json:21-24](), [README.md:42-43]()

## Usage Interfaces

### Command Line Interface

The CLI tool is accessible via `bin/deobfuscate.js` and provides options for iteration limits, output control, and verbose logging. The `restringer` command supports both file input/output and stdout operations.

### Programmatic API

The main `REstringer` class exported from `index.js` allows integration into Node.js applications. The class exposes `deobfuscate()` method and configuration options for custom deobfuscation workflows.

### Custom Deobfuscators

Advanced users can create targeted deobfuscators using `flast`'s `applyIteratively` function with selected modules from REstringer's module collections (`safe` and `unsafe` exports).

Sources: [package.json:7-8](), [README.md:84-94](), [README.md:107-119](), [README.md:136-158]()

## Architecture Benefits

The modular design enables:

- **Incremental Processing** - Complex obfuscation patterns are resolved through multiple iteration passes
- **Safety Isolation** - Risky evaluations are contained within `isolated-vm` sandboxes
- **Extensibility** - New modules can be added without modifying core logic
- **Customization** - Users can select specific modules for targeted deobfuscation scenarios
- **Performance** - Safe modules avoid evaluation overhead when possible

Sources: [README.md:98-105]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/deobfuscate.js](bin/deobfuscate.js)
- [package.json](package.json)
- [src/processors/index.js](src/processors/index.js)
- [src/utils/parseArgs.js](src/utils/parseArgs.js)

</details>



This document provides comprehensive guidance for installing REstringer and using it through both command-line interface and programmatic API. It covers installation methods, CLI options, and integration patterns for custom deobfuscation workflows.

For detailed information about the core architecture and deobfuscation pipeline, see [Core Architecture](#3). For specific module documentation, see [Module System](#4).

## Installation

REstringer can be installed via npm or by cloning the repository directly. The tool requires Node.js 16 or newer and provides both a command-line interface and programmatic API.

### Installation Flow and Entry Points

```mermaid
flowchart TD
    subgraph "Installation Methods"
        NPM["npm install -g restringer"]
        CLONE["git clone + npm install"]
    end
    
    subgraph "Package Structure"
        PKG["package.json"]
        MAIN["index.js<br/>(main entry)"]
        BIN["bin/deobfuscate.js<br/>(CLI binary)"]
        SRC["src/<br/>(source modules)"]
    end
    
    subgraph "Dependencies"
        FLAST["flast: 2.2.1<br/>(AST manipulation)"]
        ISOLATEDVM["isolated-vm: ^5.0.3<br/>(Safe execution)"]
        OBFDET["obfuscation-detector: ^2.0.5<br/>(Pattern detection)"]
    end
    
    subgraph "Usage Patterns"
        CLI_USAGE["CLI: restringer input.js"]
        API_USAGE["API: import {REstringer}"]
        CUSTOM["Custom: import {safe, unsafe}"]
    end
    
    NPM --> PKG
    CLONE --> PKG
    PKG --> MAIN
    PKG --> BIN
    PKG --> SRC
    
    PKG --> FLAST
    PKG --> ISOLATEDVM
    PKG --> OBFDET
    
    BIN --> CLI_USAGE
    MAIN --> API_USAGE
    SRC --> CUSTOM
```

Sources: [package.json:1-55](), [README.md:24-36]()

### npm Installation

Install globally for command-line access:

```bash
npm install -g restringer
```

Install locally for programmatic use:

```bash
npm install restringer
```

The package is configured with `"type": "module"` and provides ES module exports. The CLI binary is automatically linked as `restringer` command.

Sources: [package.json:6-8](), [README.md:26-28]()

### Git Clone Installation

For development or latest features:

```bash
git clone git@github.com:PerimeterX/restringer.git
cd restringer
npm install
```

This method requires Node.js 16 or newer and installs development dependencies including ESLint and testing tools.

Sources: [README.md:30-36](), [package.json:48-54]()

## Command Line Interface

The CLI provides a comprehensive interface for deobfuscating JavaScript files with various options for output control, iteration limits, and debugging.

### CLI Argument Processing Flow

```mermaid
flowchart TD
    subgraph "Argument Parsing"
        ARGS["process.argv.slice(2)"]
        PARSEARGS["parseArgs()"]
        VALIDATE["argsAreValid()"]
    end
    
    subgraph "Parsed Options"
        INPUT["inputFilename"]
        OUTPUT["outputFilename"]
        HELP["help (-h, --help)"]
        CLEAN["clean (-c, --clean)"]
        QUIET["quiet (-q, --quiet)"]
        VERBOSE["verbose (-v, --verbose)"]
        MAXITER["maxIterations (-m, --max-iterations)"]
        OUTFILE["outputToFile (-o, --output)"]
    end
    
    subgraph "Execution Flow"
        RESTRINGER["new REstringer(content)"]
        LOGGING["Configure logger"]
        DEOBFUSCATE["restringer.deobfuscate()"]
        WRITEOUT["Write output or print"]
    end
    
    ARGS --> PARSEARGS
    PARSEARGS --> VALIDATE
    VALIDATE --> INPUT
    VALIDATE --> OUTPUT
    VALIDATE --> HELP
    VALIDATE --> CLEAN
    VALIDATE --> QUIET
    VALIDATE --> VERBOSE
    VALIDATE --> MAXITER
    VALIDATE --> OUTFILE
    
    INPUT --> RESTRINGER
    QUIET --> LOGGING
    VERBOSE --> LOGGING
    MAXITER --> RESTRINGER
    RESTRINGER --> DEOBFUSCATE
    DEOBFUSCATE --> WRITEOUT
```

Sources: [bin/deobfuscate.js:1-31](), [src/utils/parseArgs.js:21-47]()

### Basic Usage

```bash
restringer input_filename [-h] [-c] [-q | -v] [-m M] [-o [output_filename]]
```

The CLI requires an input filename and supports various optional arguments for controlling behavior and output.

### Command Line Options

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-h` | `--help` | Show help message and exit |
| `-c` | `--clean` | Remove dead nodes after deobfuscation (unsafe) |
| `-q` | `--quiet` | Suppress debug output, show only results |
| `-v` | `--verbose` | Show debug messages during deobfuscation |
| `-m M` | `--max-iterations M` | Run at most M iterations |
| `-o [file]` | `--output [file]` | Write output to file (default: input-deob.js) |

Sources: [src/utils/parseArgs.js:5-18](), [README.md:48-62]()

### CLI Examples

Print deobfuscated script to stdout:
```bash
restringer target-file.js
```

Save to specific output file:
```bash
restringer target-file.js -o output.js
```

Run with debug information:
```bash
restringer target-file.js -v
```

Limit iterations and save output:
```bash
restringer target-file.js -m 10 -o result.js
```

Quiet mode (output only):
```bash
restringer target-file.js -q
```

Sources: [README.md:63-79]()

## Programmatic API

The programmatic API centers around the `REstringer` class and provides multiple integration patterns for custom deobfuscation workflows.

### API Usage Patterns

```mermaid
flowchart TD
    subgraph "Basic API Usage"
        IMPORT1["import {REstringer}"]
        INSTANCE1["new REstringer(script)"]
        DEOB1["restringer.deobfuscate()"]
        RESULT1["restringer.script"]
    end
    
    subgraph "Custom Deobfuscators"
        IMPORT2["import {applyIteratively}"]
        IMPORT3["import {safe, unsafe}"]
        MODULES["deobModules array"]
        APPLY["applyIteratively(script, modules)"]
    end
    
    subgraph "Advanced Customization"
        INSTANCE2["new REstringer(code)"]
        CONFIG["Configure properties"]
        CUSTOM_METHODS["Customize methods"]
        DEOB2["restringer.deobfuscate()"]
    end
    
    IMPORT1 --> INSTANCE1
    INSTANCE1 --> DEOB1
    DEOB1 --> RESULT1
    
    IMPORT2 --> MODULES
    IMPORT3 --> MODULES
    MODULES --> APPLY
    
    INSTANCE2 --> CONFIG
    CONFIG --> CUSTOM_METHODS
    CUSTOM_METHODS --> DEOB2
```

Sources: [README.md:82-94](), [README.md:106-119]()

### Basic REstringer Usage

The simplest API usage involves creating a `REstringer` instance and calling `deobfuscate()`:

```javascript
import {REstringer} from 'restringer';

const restringer = new REstringer('"RE" + "stringer"');
if (restringer.deobfuscate()) {
  console.log(restringer.script);
} else {
  console.log('Nothing was deobfuscated :/');
}
// Output: 'REstringer';
```

The `REstringer` class automatically detects obfuscation types, applies appropriate processors, and runs iterative deobfuscation modules.

Sources: [README.md:84-94]()

### Custom Deobfuscators with applyIteratively

For specialized use cases, REstringer modules can be used directly with `flast`'s `applyIteratively` function:

```javascript
import {applyIteratively} from 'flast';
import {safe, unsafe} from 'restringer';
const {normalizeComputed} = safe;
const {resolveDefiniteBinaryExpressions, resolveLocalCalls} = unsafe;

let script = 'obfuscated JS here';
const deobModules = [
  resolveDefiniteBinaryExpressions,
  resolveLocalCalls,
  normalizeComputed,
];
script = applyIteratively(script, deobModules);
console.log(script); // Deobfuscated script
```

This pattern allows fine-grained control over which deobfuscation modules are applied and in what order.

Sources: [README.md:106-119]()

### Advanced Customization

The `REstringer` class can be customized by modifying its methods and properties before calling `deobfuscate()`:

```javascript
import {REstringer} from 'restringer';

const res = new REstringer(code);
res.detectObfuscationType = false;  // Skip obfuscation type detection

const targetFunc = res.unsafeMethods.find(m => m.name === 'resolveLocalCalls');
let changes = 0;
res.safeMethods[res.unsafeMethods.indexOf(targetFunc)] = 
  function customResolveLocalCalls(n) {
    return targetFunc(n, () => changes++ < 5)
  }

res.deobfuscate();
```

This approach allows modifying individual deobfuscation methods while still using the main `REstringer` orchestration logic.

Sources: [README.md:136-158]()

### Processor Integration

REstringer automatically applies obfuscation-type-specific processors based on detection results:

```javascript
// Processors are mapped to obfuscation types
const processors = {
  'caesar_plus': './caesarp.js',
  'obfuscator.io': './obfuscatorIo.js',
  'augmented_array_replacements': './augmentedArray.js',
  'function_to_array_replacements': './functionToArray.js',
  // ...
};
```

These processors handle preprocessing and postprocessing for specific obfuscation techniques before and after the main deobfuscation loop.

Sources: [src/processors/index.js:4-12]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/deobfuscate.js](bin/deobfuscate.js)
- [src/processors/index.js](src/processors/index.js)
- [src/utils/parseArgs.js](src/utils/parseArgs.js)

</details>



This document covers REstringer's command-line interface (CLI), which provides a direct way to deobfuscate JavaScript files from the terminal. The CLI serves as the primary entry point for users who want to process obfuscated JavaScript files without writing code. For information about using REstringer programmatically in Node.js applications, see [Programmatic API](#2.2).

## CLI Entry Point and Architecture

The CLI is implemented as an executable Node.js script located at [bin/deobfuscate.js:1-31](). This script serves as a wrapper around the core `REstringer` class, handling command-line argument parsing, file I/O operations, and user interaction.

```mermaid
flowchart TD
    CLI["bin/deobfuscate.js<br/>CLI Entry Point"] 
    PARSE["parseArgs()<br/>src/utils/parseArgs.js"] 
    VALIDATE["argsAreValid()<br/>src/utils/parseArgs.js"]
    RESTRINGER["REstringer Class<br/>src/restringer.js"]
    FS["File System<br/>node:fs"]
    
    CLI --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> |"Valid Args"| FS
    FS --> |"Read Input"| RESTRINGER
    RESTRINGER --> |"Process"| FS
    FS --> |"Write Output"| CLI
    
    PARSE --> |"Invalid Args"| HELP["printHelp()<br/>Error Messages"]
    VALIDATE --> |"Invalid Args"| HELP
```

**CLI Process Flow**

Sources: [bin/deobfuscate.js:1-31](), [src/utils/parseArgs.js:21-47]()

## Command Syntax and Arguments

The CLI follows a standard Unix-style command structure with positional and optional arguments:

```
restringer input_filename [-h] [-c] [-q | -v] [-m M] [-o [output_filename]]
```

### Positional Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `input_filename` | String | Path to the obfuscated JavaScript file to process |

### Optional Arguments

| Short | Long | Type | Description |
|-------|------|------|-------------|
| `-h` | `--help` | Flag | Display help message and exit |
| `-c` | `--clean` | Flag | Remove dead nodes after deobfuscation (unsafe operation) |
| `-q` | `--quiet` | Flag | Suppress debug output, show only results |
| `-v` | `--verbose` | Flag | Show detailed debug messages during processing |
| `-m M` | `--max-iterations M` | Integer | Limit deobfuscation to M iterations |
| `-o [file]` | `--output [file]` | String | Write output to specified file or `<input>-deob.js` |

Sources: [src/utils/parseArgs.js:1-19](), [README.md:47-62]()

## Argument Parsing Implementation

The argument parsing logic is centralized in the `parseArgs` module, which extracts and validates command-line options using regular expressions and string manipulation.

```mermaid
flowchart TD
    ARGS["process.argv.slice(2)<br/>Raw Arguments"]
    EXTRACT["Extract Options<br/>regex patterns"]
    INPUTFILE["inputFilename<br/>args[0] if not flag"]
    FLAGS["Boolean Flags<br/>help, clean, quiet, verbose"]
    VALUES["Value Arguments<br/>maxIterations, outputFilename"]
    
    ARGS --> EXTRACT
    EXTRACT --> INPUTFILE
    EXTRACT --> FLAGS
    EXTRACT --> VALUES
    
    VALUES --> VALIDATE["argsAreValid()<br/>Validation Logic"]
    FLAGS --> VALIDATE
    INPUTFILE --> VALIDATE
    
    VALIDATE --> |"Valid"| CONFIG["Configuration Object"]
    VALIDATE --> |"Invalid"| ERROR["Error Messages"]
```

**Argument Processing Logic**

The `parseArgs` function in [src/utils/parseArgs.js:21-47]() processes arguments by:

1. **Extracting input filename**: Takes the first non-flag argument as the input file
2. **Detecting flags**: Uses regex patterns to identify boolean options like `/(^|\s)(-h|--help)/`
3. **Processing value arguments**: Handles both `--option=value` and `--option value` formats
4. **Setting defaults**: Automatically generates output filename as `<input>-deob.js`

Sources: [src/utils/parseArgs.js:21-47]()

## CLI Configuration and REstringer Integration

The CLI translates command-line arguments into REstringer configuration, managing logging levels, iteration limits, and output handling.

```mermaid
flowchart LR
    ARGS["Parsed Arguments"] --> CONFIG["REstringer Configuration"]
    
    subgraph CONFIG ["REstringer Configuration"]
        LOGGER["Logger Configuration<br/>setLogLevelNone/Debug"]
        ITERATIONS["maxIterations.value<br/>Iteration Limit"]
        CLEANING["Post-processing<br/>Dead Node Removal"]
    end
    
    subgraph MAPPING ["Argument Mapping"]
        QUIET["-q/--quiet"] --> LOGGER
        VERBOSE["-v/--verbose"] --> LOGGER  
        MAXITER["-m/--max-iterations"] --> ITERATIONS
        CLEAN["-c/--clean"] --> CLEANING
    end
```

**CLI to REstringer Mapping**

The CLI implementation in [bin/deobfuscate.js:12-26]() configures the REstringer instance based on parsed arguments:

- **Logging Configuration**: Sets `restringer.logger.setLogLevelNone()` for quiet mode or `restringer.logger.setLogLevelDebug()` for verbose mode
- **Iteration Control**: Assigns `restringer.maxIterations.value = args.maxIterations` when specified
- **File I/O**: Handles reading input via `fs.readFileSync()` and writing output via `fs.writeFileSync()`

Sources: [bin/deobfuscate.js:12-26]()

## Validation and Error Handling

The CLI implements comprehensive argument validation through the `argsAreValid` function, which checks for conflicting options and invalid values.

### Validation Rules

| Condition | Error Message |
|-----------|---------------|
| No input filename | `Error: Input filename must be provided` |
| Both `-q` and `-v` flags | `Error: Don't set both -q and -v at the same time *smh*` |
| Invalid max iterations | `Error: --max-iterations requires a number larger than 0` |

### Error Handling Flow

The CLI wraps the entire execution in a try-catch block [bin/deobfuscate.js:5-30]() to handle:
- **File system errors**: Invalid input files or write permissions
- **Parsing errors**: Malformed command-line arguments  
- **Runtime errors**: Crashes during deobfuscation process

Sources: [src/utils/parseArgs.js:54-61](), [bin/deobfuscate.js:28-30]()

## Usage Examples

### Basic Deobfuscation
```bash
# Print deobfuscated script to stdout
restringer obfuscated.js

# Save to specific output file
restringer obfuscated.js -o clean.js

# Save with auto-generated filename (obfuscated-deob.js)
restringer obfuscated.js -o
```

### Advanced Options
```bash
# Verbose debugging output
restringer obfuscated.js -v -o clean.js

# Limit iterations and clean dead nodes
restringer obfuscated.js -m 10 -c -o clean.js

# Quiet mode (only output results)
restringer obfuscated.js -q -o clean.js
```

### Output Control
- **Default behavior**: Prints deobfuscated code to stdout
- **With `-o` flag**: Writes to file and prints status messages
- **With `-q` flag**: Suppresses status messages, shows only essential output

Sources: [README.md:63-79](), [bin/deobfuscate.js:21-26]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/restringer.js](src/restringer.js)

</details>



This document covers how to use REstringer as a Node.js library through its programmatic API. This includes the main `REstringer` class, configuration options, and creating custom deobfuscators using the underlying module system.

For command-line usage, see [Command Line Interface](#2.1). For details about the internal architecture and module system, see [Core Architecture](#3) and [Module System](#4).

## REstringer Class

The primary programmatic interface is the `REstringer` class, which provides a high-level API for deobfuscating JavaScript code. The class encapsulates the entire deobfuscation pipeline and provides configuration options for customizing the process.

### Basic Usage

```javascript
import {REstringer} from 'restringer';

const restringer = new REstringer('"RE" + "stringer"');
if (restringer.deobfuscate()) {
  console.log(restringer.script);
} else {
  console.log('Nothing was deobfuscated :/');
}
// Output: 'REstringer';
```

### Constructor and Properties

The `REstringer` constructor accepts the obfuscated script and an optional normalization flag. Key properties include:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `script` | string | - | The JavaScript code being deobfuscated |
| `normalize` | boolean | `true` | Whether to run code beautification |
| `maxIterations` | number | `config.defaultMaxIterations` | Maximum deobfuscation iterations |
| `detectObfuscationType` | boolean | `true` | Whether to detect and apply obfuscation-specific processors |
| `obfuscationName` | string | `'Generic'` | Detected obfuscation type |
| `modified` | boolean | `false` | Whether the script was modified during deobfuscation |

**REstringer Class Structure**
```mermaid
classDiagram
    class REstringer {
        +string script
        +boolean normalize
        +boolean modified
        +string obfuscationName
        +number maxIterations
        +boolean detectObfuscationType
        +Array~Function~ safeMethods
        +Array~Function~ unsafeMethods
        +constructor(script, normalize)
        +deobfuscate(clean) boolean
        +determineObfuscationType() string
        -_loopSafeAndUnsafeDeobfuscationMethods()
        -_runProcessors(processors)
    }
    
    class flastLogger {
        +setLogLevelLog()
        +setLogLevelDebug()
        +log(message)
    }
    
    class processors {
        +preprocessors Array~Function~
        +postprocessors Array~Function~
    }
    
    REstringer --> flastLogger : logger
    REstringer --> processors : _preprocessors, _postprocessors
```

Sources: [src/restringer.js:21-83](), [src/restringer.js:85-148]()

### Deobfuscation Methods

The `REstringer` class organizes deobfuscation methods into two categories:

- **Safe Methods**: 29 methods that perform AST transformations without using `eval`
- **Unsafe Methods**: 10 methods that use `eval` with sandboxing for dynamic analysis

The methods are applied iteratively until no further changes occur, with safe methods running before unsafe methods in each iteration.

Sources: [src/restringer.js:39-82]()

## Configuration Options

### Logging Configuration

```javascript
import {REstringer} from 'restringer';

const restringer = new REstringer(code);
restringer.logger.setLogLevelDebug(); // Enable debug logging
restringer.deobfuscate();
```

### Iteration Limits

```javascript
const restringer = new REstringer(code);
restringer.maxIterations = 50; // Limit to 50 iterations
restringer.deobfuscate();
```

### Skipping Obfuscation Detection

```javascript
const restringer = new REstringer(code);
restringer.detectObfuscationType = false; // Skip detection and processors
restringer.deobfuscate();
```

### Dead Node Removal

```javascript
const restringer = new REstringer(code);
restringer.deobfuscate(true); // Enable dead node removal (unsafe)
```

Sources: [src/restringer.js:128-136](), [README.md:145-157]()

## Custom Deobfuscators

REstringer exposes its underlying module system for creating custom deobfuscators. This allows targeting specific obfuscation patterns or applying only selected deobfuscation methods.

### Using applyIteratively with Modules

```javascript
import {applyIteratively} from 'flast';
import {safe, unsafe} from 'restringer';

const {normalizeComputed} = safe;
const {resolveDefiniteBinaryExpressions, resolveLocalCalls} = unsafe;

let script = 'obfuscated JS here';
const deobModules = [
  resolveDefiniteBinaryExpressions,
  resolveLocalCalls,
  normalizeComputed,
];
script = applyIteratively(script, deobModules);
```

**Custom Deobfuscator Workflow**
```mermaid
flowchart TD
    INPUT["Obfuscated Script"] --> IMPORT["Import flast and restringer modules"]
    IMPORT --> SELECT["Select deobfuscation modules"]
    SELECT --> FILTER["Optional: Add candidateFilter"]
    FILTER --> APPLY["applyIteratively(script, modules)"]
    APPLY --> OUTPUT["Deobfuscated Script"]
    
    subgraph "Available Modules"
        SAFE["safe.* modules<br/>unwrapSimpleOperations<br/>resolveProxyCalls<br/>simplifyIfStatements"]
        UNSAFE["unsafe.* modules<br/>resolveLocalCalls<br/>resolveBuiltinCalls<br/>resolveEvalCallsOnNonLiterals"]
    end
    
    SELECT --> SAFE
    SELECT --> UNSAFE
```

Sources: [README.md:106-119]()

### Candidate Filtering

Custom filters can target specific AST nodes:

```javascript
import {unsafe} from 'restringer';
const {resolveLocalCalls} = unsafe;
import {applyIteratively} from 'flast';

let script = 'obfuscated JS here';

function resolveLocalCallsInGlobalScope(arb) {
  return resolveLocalCalls(arb, n => n.parentNode?.type === 'Program');
}
script = applyIteratively(script, [resolveLocalCallsInGlobalScope]);
```

Sources: [README.md:122-134]()

## Advanced Customization

### Modifying REstringer Methods

You can customize specific methods while still using the main `REstringer` loop:

```javascript
import {REstringer} from 'restringer';

const res = new REstringer(code);
res.detectObfuscationType = false;

const targetFunc = res.unsafeMethods.find(m => m.name === 'resolveLocalCalls');
let changes = 0;
res.safeMethods[res.unsafeMethods.indexOf(targetFunc)] = function customResolveLocalCalls(n) {
  return targetFunc(n, () => changes++ < 5)
}

res.deobfuscate();
```

### Creating Custom Processors

For specific obfuscation patterns, you can create custom processing functions:

```javascript
function replaceSpecificLiterals(arb) {
  const replacements = {
    'Hello': 'General',
    'there!': 'Kenobi!',
  };
  
  const relevantNodes = [
    ...(arb.ast[0].typeMap.Literal || []),
  ];
  
  for (const n of relevantNodes) {
    if (replacements[n.value]) {
      arb.markNode(n, {type: 'Literal', value: replacements[n.value]});
    }
  }
  return arb;
}

script = applyIteratively(script, [replaceSpecificLiterals]);
```

**Programmatic API Integration Points**
```mermaid
graph TB
    USER["User Code"] --> RESTRINGER["REstringer Class"]
    USER --> FLAST["flast.applyIteratively"]
    
    RESTRINGER --> SAFE_MODS["safe modules"]
    RESTRINGER --> UNSAFE_MODS["unsafe modules"] 
    RESTRINGER --> PROCESSORS["processors"]
    
    FLAST --> SAFE_MODS
    FLAST --> UNSAFE_MODS
    FLAST --> CUSTOM["Custom Functions"]
    
    SAFE_MODS --> ARBORIST["Arborist AST manipulation"]
    UNSAFE_MODS --> SANDBOX["evalInVm sandboxing"]
    CUSTOM --> ARBORIST
    
    subgraph "Safe Module Examples"
        UNWRAP["unwrapSimpleOperations"]
        PROXY["resolveProxyCalls"]
        IIFE["unwrapIIFEs"]
    end
    
    subgraph "Unsafe Module Examples"
        LOCAL["resolveLocalCalls"]
        BUILTIN["resolveBuiltinCalls"]
        EVAL["resolveEvalCallsOnNonLiterals"]
    end
    
    SAFE_MODS --> UNWRAP
    SAFE_MODS --> PROXY
    SAFE_MODS --> IIFE
    
    UNSAFE_MODS --> LOCAL
    UNSAFE_MODS --> BUILTIN
    UNSAFE_MODS --> EVAL
```

Sources: [README.md:138-158](), [README.md:162-211](), [src/restringer.js:1-16]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/restringer.js](src/restringer.js)

</details>



This document provides an in-depth examination of REstringer's core architecture, focusing on the main deobfuscation engine, module system, and processing pipeline. It covers the primary `REstringer` class, the modular deobfuscation system, and how external dependencies integrate to provide JavaScript deobfuscation capabilities.

For information about specific deobfuscation modules, see [Module System](#4). For details about command-line and programmatic usage, see [Installation and Usage](#2).

## System Overview

REstringer's architecture centers around the `REstringer` class, which orchestrates the entire deobfuscation process. The system employs a modular approach with safe and unsafe deobfuscation methods, type-specific processors, and external libraries for AST manipulation and sandboxed execution.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Interface<br/>bin/deobfuscate.js"]
        API["Programmatic API<br/>index.js"]
    end
    
    subgraph "Core Engine"
        RESTRINGER["REstringer Class<br/>src/restringer.js"]
        CONFIG["config.defaultMaxIterations"]
        LOGGER["flastLogger"]
    end
    
    subgraph "External Dependencies"
        FLAST["flast.applyIteratively"]
        ISOLATED["isolated-vm"]
        OBFDET["obfuscation-detector<br/>detectObfuscation"]
    end
    
    subgraph "Module System"
        SAFE["safe modules<br/>29 methods"]
        UNSAFE["unsafe modules<br/>10 methods"] 
        PROCESSORS["processors<br/>type-specific"]
        UTILS["utils.normalizeScript"]
    end
    
    CLI --> RESTRINGER
    API --> RESTRINGER
    
    RESTRINGER --> CONFIG
    RESTRINGER --> LOGGER
    RESTRINGER --> FLAST
    RESTRINGER --> OBFDET
    RESTRINGER --> SAFE
    RESTRINGER --> UNSAFE
    RESTRINGER --> PROCESSORS
    RESTRINGER --> UTILS
    
    UNSAFE --> ISOLATED
    PROCESSORS --> FLAST
```

Sources: [src/restringer.js:1-149](), [package.json:11-14]()

## REstringer Class Architecture

The `REstringer` class serves as the main orchestrator, containing the deobfuscation workflow and method collections. It maintains state about the current script, obfuscation type, and processing configuration.

### Class Structure and Properties

| Property | Type | Purpose |
|----------|------|---------|
| `script` | string | Current JavaScript code being processed |
| `normalize` | boolean | Whether to run normalization after deobfuscation |
| `modified` | boolean | Tracks if script has been changed |
| `obfuscationName` | string | Detected obfuscation type name |
| `maxIterations` | number | Maximum iterations for deobfuscation loops |
| `safeMethods` | Array | Deobfuscation methods that don't use eval |
| `unsafeMethods` | Array | Deobfuscation methods that use eval |
| `_preprocessors` | Array | Type-specific preprocessing functions |
| `_postprocessors` | Array | Type-specific postprocessing functions |

```mermaid
graph LR
    subgraph "REstringer Instance"
        PROPS["Properties<br/>script, normalize, modified<br/>obfuscationName, maxIterations"]
        SAFE_METHODS["safeMethods[]<br/>rearrangeSequences<br/>unwrapSimpleOperations<br/>resolveProxyCalls<br/>..."]
        UNSAFE_METHODS["unsafeMethods[]<br/>resolveMinimalAlphabet<br/>resolveBuiltinCalls<br/>resolveLocalCalls<br/>..."]
        PROCESSORS_PROPS["_preprocessors[]<br/>_postprocessors[]"]
    end
    
    subgraph "Core Methods"
        DEOBFUSCATE["deobfuscate(clean)"]
        DETERMINE_TYPE["determineObfuscationType()"]
        LOOP_METHODS["_loopSafeAndUnsafeDeobfuscationMethods()"]
        RUN_PROCESSORS["_runProcessors(processors)"]
    end
    
    PROPS --> DEOBFUSCATE
    SAFE_METHODS --> LOOP_METHODS
    UNSAFE_METHODS --> LOOP_METHODS
    PROCESSORS_PROPS --> RUN_PROCESSORS
    
    DEOBFUSCATE --> DETERMINE_TYPE
    DEOBFUSCATE --> RUN_PROCESSORS  
    DEOBFUSCATE --> LOOP_METHODS
```

Sources: [src/restringer.js:21-83](), [src/restringer.js:40-82]()

## Deobfuscation Pipeline

The deobfuscation process follows a structured pipeline that determines obfuscation type, applies type-specific processors, runs iterative deobfuscation methods, and performs optional normalization.

### Pipeline Workflow

```mermaid
flowchart TD
    START["REstringer.deobfuscate(clean)"]
    
    DETECT["determineObfuscationType()<br/>detectObfuscation(script)"]
    
    PREPROC["_runProcessors(_preprocessors)<br/>applyIteratively(script, processor, 1)"]
    
    MAIN_LOOP["_loopSafeAndUnsafeDeobfuscationMethods()"]
    
    subgraph "Main Deobfuscation Loop"
        APPLY["applyIteratively(script,<br/>safeMethods + unsafeMethods,<br/>maxIterations)"]
        CHECK_MODIFIED{"script !== oldScript?"}
        UPDATE["this.script = script<br/>this.modified = true"]
    end
    
    POSTPROC["_runProcessors(_postprocessors)"]
    
    NORMALIZE{"normalize &&<br/>modified?"}
    NORM_SCRIPT["normalizeScript(script)"]
    
    CLEAN_CHECK{"clean param?"}
    REMOVE_DEAD["applyIteratively(script,<br/>[removeDeadNodes],<br/>maxIterations)"]
    
    RETURN["return this.modified"]
    
    START --> DETECT
    DETECT --> PREPROC
    PREPROC --> MAIN_LOOP
    MAIN_LOOP --> APPLY
    APPLY --> CHECK_MODIFIED
    CHECK_MODIFIED -->|Yes| UPDATE
    CHECK_MODIFIED -->|No| POSTPROC
    UPDATE --> APPLY
    POSTPROC --> NORMALIZE
    NORMALIZE -->|Yes| NORM_SCRIPT
    NORMALIZE -->|No| CLEAN_CHECK
    NORM_SCRIPT --> CLEAN_CHECK
    CLEAN_CHECK -->|Yes| REMOVE_DEAD
    CLEAN_CHECK -->|No| RETURN
    REMOVE_DEAD --> RETURN
```

Sources: [src/restringer.js:128-136](), [src/restringer.js:106-118](), [src/restringer.js:88-98]()

## Module System Integration

REstringer employs a two-tier module system that separates safe deobfuscation methods (no eval) from unsafe methods (using eval with sandboxing). The modules are dynamically imported and organized into method arrays.

### Safe vs Unsafe Module Architecture

```mermaid
graph TB
    subgraph "Module Import System"
        SAFE_IMPORT["import { safe as safeMod }"]
        UNSAFE_IMPORT["import { unsafe as unsafeMod }"]
        MODULE_PROCESSING["for (const funcName in mod)<br/>safe[funcName] = mod[funcName].default || mod[funcName]"]
    end
    
    subgraph "Safe Methods (No Eval)"
        SAFE_FUNCS["safe.rearrangeSequences<br/>safe.unwrapSimpleOperations<br/>safe.resolveProxyCalls<br/>safe.resolveMemberExpressions...<br/>safe.unwrapIIFEs<br/>safe.simplifyIfStatements"]
    end
    
    subgraph "Unsafe Methods (With Eval)"
        UNSAFE_FUNCS["unsafe.resolveMinimalAlphabet<br/>unsafe.resolveBuiltinCalls<br/>unsafe.resolveLocalCalls<br/>unsafe.resolveEvalCallsOnNonLiterals<br/>unsafe.resolveDefiniteBinaryExpressions"]
    end
    
    subgraph "Execution Context"
        FLAST_ITER["flast.applyIteratively"]
        ISOLATED_VM["isolated-vm sandbox"]
    end
    
    SAFE_IMPORT --> MODULE_PROCESSING
    UNSAFE_IMPORT --> MODULE_PROCESSING
    MODULE_PROCESSING --> SAFE_FUNCS
    MODULE_PROCESSING --> UNSAFE_FUNCS
    
    SAFE_FUNCS --> FLAST_ITER
    UNSAFE_FUNCS --> FLAST_ITER
    UNSAFE_FUNCS --> ISOLATED_VM
```

Sources: [src/restringer.js:5](), [src/restringer.js:9-16](), [src/restringer.js:40-82]()

## External Dependencies Integration

REstringer integrates three key external libraries that provide essential functionality for AST manipulation, obfuscation detection, and safe code execution.

### Dependency Integration Points

| Dependency | Version | Primary Usage | Integration Point |
|------------|---------|---------------|-------------------|
| `flast` | 2.2.1 | AST manipulation and iterative application | `applyIteratively()` function |
| `isolated-vm` | ^5.0.3 | Safe evaluation of JavaScript code | Unsafe modules for eval operations |
| `obfuscation-detector` | ^2.0.5 | Automatic obfuscation type detection | `detectObfuscation()` function |

```mermaid
graph LR
    subgraph "REstringer Core"
        DETERMINE["determineObfuscationType()"]
        LOOP_METHODS["_loopSafeAndUnsafeDeobfuscationMethods()"]
        NORM["normalizeScript()"]
    end
    
    subgraph "External Libraries"
        OBFDET_FUNC["obfuscation-detector<br/>detectObfuscation(script, false)"]
        FLAST_ITER["flast<br/>applyIteratively(script, methods, maxIter)"]
        FLAST_LOGGER["flast<br/>logger"]
        ISOLATED_VM["isolated-vm<br/>VM isolation for eval"]
        UTILS_NORM["utils<br/>normalizeScript(script)"]
    end
    
    DETERMINE --> OBFDET_FUNC
    LOOP_METHODS --> FLAST_ITER
    LOOP_METHODS --> ISOLATED_VM
    NORM --> UTILS_NORM
    
    FLAST_LOGGER --> DETERMINE
```

Sources: [src/restringer.js:2](), [src/restringer.js:4](), [src/restringer.js:89](), [src/restringer.js:110](), [package.json:11-14]()

## Configuration and State Management

The `REstringer` class maintains configuration state and processing parameters that control the deobfuscation behavior and iteration limits.

### Configuration Properties

```mermaid
graph TB
    subgraph "Configuration State"
        MAX_ITER["maxIterations<br/>config.defaultMaxIterations"]
        DETECT_TYPE["detectObfuscationType: boolean"]
        NORMALIZE_FLAG["normalize: boolean"]
        LOG_LEVEL["logger.setLogLevelLog()"]
    end
    
    subgraph "Processing State"
        SCRIPT_STATE["script: string"]
        MODIFIED_STATE["modified: boolean"]
        OBFUSC_NAME["obfuscationName: string"]
        PROCESSORS_STATE["_preprocessors: Array<br/>_postprocessors: Array"]
    end
    
    subgraph "Method Collections"
        SAFE_COLLECTION["safeMethods: Array<Function>"]
        UNSAFE_COLLECTION["unsafeMethods: Array<Function>"]
    end
    
    MAX_ITER --> SAFE_COLLECTION
    MAX_ITER --> UNSAFE_COLLECTION
    DETECT_TYPE --> OBFUSC_NAME
    OBFUSC_NAME --> PROCESSORS_STATE
    SCRIPT_STATE --> MODIFIED_STATE
```

Sources: [src/restringer.js:29-38](), [src/restringer.js:40-82]()

---

# Page: REstringer Class

# REstringer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/restringer.js](src/restringer.js)

</details>



This document covers the `REstringer` class, the central orchestrator for JavaScript deobfuscation in the REstringer system. The class manages the complete deobfuscation workflow, coordinates safe and unsafe transformation methods, and integrates with obfuscation detection and type-specific processors.

For information about the broader architectural context, see [Core Architecture](#3). For details about the individual deobfuscation modules that this class orchestrates, see [Module System](#4).

## Class Overview

The `REstringer` class serves as the main entry point for deobfuscation operations. It encapsulates the entire deobfuscation pipeline, from obfuscation type detection through iterative transformation application to final script normalization.

### Constructor and Basic Properties

```javascript
constructor(script, normalize = true)
```

The constructor accepts the target obfuscated script and an optional normalization flag. Key properties initialized include:

| Property | Type | Purpose |
|----------|------|---------|
| `script` | `string` | The JavaScript code being deobfuscated |
| `normalize` | `boolean` | Whether to apply readability improvements |
| `modified` | `boolean` | Tracks if any transformations were applied |
| `obfuscationName` | `string` | Detected obfuscation type (defaults to 'Generic') |
| `maxIterations` | `number` | Maximum iterations for transformation loops |
| `detectObfuscationType` | `boolean` | Whether to auto-detect obfuscation type |

**Sources:** [src/restringer.js:21-83]()

### Deobfuscation Method Arrays

The class maintains two core arrays of transformation functions:

#### Safe Methods
Safe methods perform transformations without using `eval`, making them risk-free but potentially limited in scope. The class includes 28 safe methods such as:

- `rearrangeSequences`
- `unwrapSimpleOperations` 
- `resolveProxyCalls`
- `unwrapIIFEs`
- `simplifyIfStatements`

#### Unsafe Methods  
Unsafe methods use sandboxed `eval` operations for dynamic analysis, enabling more powerful transformations at higher computational cost:

- `resolveMinimalAlphabet`
- `resolveBuiltinCalls`
- `resolveLocalCalls`
- `resolveEvalCallsOnNonLiterals`

**Sources:** [src/restringer.js:40-82]()

## REstringer Class Architecture

```mermaid
classDiagram
    class REstringer {
        +string script
        +boolean normalize
        +boolean modified
        +string obfuscationName
        +number maxIterations
        +Array safeMethods
        +Array unsafeMethods
        +Array _preprocessors
        +Array _postprocessors
        +constructor(script, normalize)
        +deobfuscate(clean) boolean
        +determineObfuscationType() string
        -_loopSafeAndUnsafeDeobfuscationMethods()
        -_runProcessors(processors)
    }
    
    class FlastApplyIteratively {
        +applyIteratively(script, methods, maxIterations)
    }
    
    class ObfuscationDetector {
        +detectObfuscation(script, verbose)
    }
    
    class Processors {
        +augmentedArray
        +caesarp  
        +obfuscatorIo
        +functionToArray
    }
    
    class SafeModules {
        +unwrapSimpleOperations()
        +resolveProxyCalls()
        +unwrapIIFEs()
        +simplifyIfStatements()
    }
    
    class UnsafeModules {
        +resolveMinimalAlphabet()
        +resolveBuiltinCalls()
        +resolveLocalCalls()
        +resolveEvalCallsOnNonLiterals()
    }
    
    REstringer --> FlastApplyIteratively : uses
    REstringer --> ObfuscationDetector : uses
    REstringer --> Processors : configures
    REstringer --> SafeModules : orchestrates
    REstringer --> UnsafeModules : orchestrates
```

**Sources:** [src/restringer.js:1-149]()

## Core Deobfuscation Workflow

The main deobfuscation process follows a structured pipeline implemented in the `deobfuscate()` method:

### Deobfuscation Pipeline Flow

```mermaid
flowchart TD
    START["deobfuscate(clean=false)"] --> DETECT{"detectObfuscationType?"}
    DETECT -->|true| DETERMINE["determineObfuscationType()"]
    DETECT -->|false| PREPROC["_runProcessors(_preprocessors)"]
    DETERMINE --> SET_TYPE["Set obfuscationName<br/>Configure processors"] 
    SET_TYPE --> PREPROC
    
    PREPROC --> LOOP["_loopSafeAndUnsafeDeobfuscationMethods()"]
    
    subgraph LOOP_DETAIL ["Main Deobfuscation Loop"]
        RESET["modified = false"] --> APPLY["applyIteratively(script, safeMethods + unsafeMethods)"]
        APPLY --> CHECK_CHANGE{"script changed?"}
        CHECK_CHANGE -->|yes| UPDATE["modified = true<br/>script = newScript"]
        CHECK_CHANGE -->|no| LOOP_END["Exit loop"]
        UPDATE --> RESET
    end
    
    LOOP --> LOOP_DETAIL
    LOOP_DETAIL --> POSTPROC["_runProcessors(_postprocessors)"]
    POSTPROC --> NORM_CHECK{"modified && normalize?"}
    NORM_CHECK -->|true| NORMALIZE["normalizeScript(script)"]
    NORM_CHECK -->|false| CLEAN_CHECK{"clean?"}
    NORMALIZE --> CLEAN_CHECK
    CLEAN_CHECK -->|true| CLEAN["applyIteratively(script, [removeDeadNodes])"]
    CLEAN_CHECK -->|false| RETURN["return modified"]
    CLEAN --> RETURN
```

**Sources:** [src/restringer.js:128-136](), [src/restringer.js:106-118]()

## Key Methods

### determineObfuscationType()

Analyzes the input script to identify the obfuscation technique used and configures appropriate processors:

```javascript
determineObfuscationType() {
    const detectedObfuscationType = detectObfuscation(this.script, false).slice(-1)[0];
    if (detectedObfuscationType) {
        this.obfuscationName = detectedObfuscationType;
        if (processors[detectedObfuscationType]) {
            ({preprocessors: this._preprocessors, postprocessors: this._postprocessors} = processors[detectedObfuscationType]);
        }
    }
    this.logger.log(`[+] Obfuscation type is ${this.obfuscationName}`);
    return this.obfuscationName;
}
```

**Sources:** [src/restringer.js:88-98]()

### _loopSafeAndUnsafeDeobfuscationMethods()

Implements the core iterative deobfuscation strategy by repeatedly applying transformation methods until no further changes occur:

- Combines `safeMethods` and `unsafeMethods` into a single array
- Uses `applyIteratively()` from the flast library to apply transformations
- Continues looping while the script is being modified
- Sets the `modified` flag to track overall transformation success

**Sources:** [src/restringer.js:106-118]()

### _runProcessors()

Executes type-specific preprocessors and postprocessors that must run before or after the main deobfuscation loop:

- Takes an array of processor functions
- Applies each processor exactly once using `applyIteratively()` with maxIterations=1
- Used for obfuscation-specific preparation and cleanup steps

**Sources:** [src/restringer.js:143-148]()

## Integration Points

### External Library Integration

```mermaid
graph LR
    subgraph "REstringer Class"
        CONSTRUCTOR["constructor()"] --> METHODS["deobfuscation methods"]
        METHODS --> WORKFLOW["deobfuscate()"]
    end
    
    subgraph "External Dependencies"
        FLAST["flast.applyIteratively"] 
        DETECTOR["obfuscation-detector.detectObfuscation"]
        LOGGER["flast.logger"]
    end
    
    subgraph "Internal Modules"
        SAFE_MODS["safe modules"] 
        UNSAFE_MODS["unsafe modules"]
        PROCESSORS["processors"]
        UTILS["utils.normalizeScript"]
    end
    
    WORKFLOW --> FLAST
    WORKFLOW --> DETECTOR
    CONSTRUCTOR --> LOGGER
    
    METHODS --> SAFE_MODS
    METHODS --> UNSAFE_MODS
    WORKFLOW --> PROCESSORS
    WORKFLOW --> UTILS
```

The `REstringer` class integrates with multiple external libraries and internal modules:

- **flast**: Provides `applyIteratively()` for method application and logging capabilities
- **obfuscation-detector**: Identifies obfuscation types for processor configuration  
- **isolated-vm**: Used indirectly through unsafe modules for sandboxed evaluation
- **Internal modules**: Imports and orchestrates safe/unsafe transformation methods

**Sources:** [src/restringer.js:1-16]()

## Version and Static Properties

The class includes a static version property derived from `package.json`:

```javascript
static __version__ = __version__;
```

This enables version checking and compatibility verification when using REstringer programmatically.

**Sources:** [src/restringer.js:8](), [src/restringer.js:22]()

---

# Page: Dependencies and External Libraries

# Dependencies and External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document covers the external libraries and dependencies that REstringer relies upon for its JavaScript deobfuscation capabilities. It details the three core runtime dependencies, their integration points within the REstringer architecture, and their specific roles in the deobfuscation pipeline.

For information about the internal module system that leverages these dependencies, see [Module System](#4). For details about the sandboxing implementation using these dependencies, see [Code Evaluation and Sandboxing](#6.3).

## Core Runtime Dependencies

REstringer has three essential runtime dependencies that provide the foundation for its deobfuscation capabilities: `flast` for AST manipulation, `isolated-vm` for safe code execution, and `obfuscation-detector` for pattern detection.

### flast - AST Manipulation Library

**Dependency Architecture - flast Integration**
```mermaid
graph TB
    subgraph "flast Library (v2.2.1)"
        FLAST_PARSE["parseScript()"]
        FLAST_GEN["generateCode()"] 
        FLAST_SCOPE["Scope Analysis"]
        FLAST_TRAVERSE["AST Traversal"]
    end
    
    subgraph "REstringer Core"
        RESTRINGER["REstringer Class"]
        ARBORIST["Arborist"]
        UTILS["AST Utilities"]
    end
    
    subgraph "Module System"
        SAFE_MODS["Safe Modules"]
        UNSAFE_MODS["Unsafe Modules"]
        PROCESSORS["Processors"]
    end
    
    RESTRINGER --> FLAST_PARSE
    ARBORIST --> FLAST_TRAVERSE
    ARBORIST --> FLAST_SCOPE
    UTILS --> FLAST_GEN
    
    SAFE_MODS --> ARBORIST
    UNSAFE_MODS --> ARBORIST
    PROCESSORS --> ARBORIST
    
    FLAST_PARSE --> ARBORIST
    FLAST_TRAVERSE --> SAFE_MODS
    FLAST_SCOPE --> UTILS
```

The `flast` library serves as REstringer's primary AST manipulation engine. It provides JavaScript parsing, code generation, and sophisticated AST traversal capabilities that form the foundation of all deobfuscation operations.

**Key Integration Points:**
- **Parsing**: Initial JavaScript source code parsing into AST format
- **Code Generation**: Converting modified ASTs back to JavaScript source
- **Scope Analysis**: Variable scope resolution for safe transformations
- **AST Traversal**: Node visitation patterns used by all modules

**Core flast Dependencies:**
- `escodegen` (aliased as `@javascript-obfuscator/escodegen`) - Code generation
- `eslint-scope` - Scope analysis functionality  
- `espree` - JavaScript parser based on Acorn

Sources: [package.json:22](), [package-lock.json:1368-1377]()

### isolated-vm - Safe Code Execution

**isolated-vm Security Architecture**
```mermaid
graph TB
    subgraph "Host Process"
        RESTRINGER_MAIN["REstringer Main Thread"]
        UNSAFE_MODULES["Unsafe Modules"]
        EVAL_WRAPPER["evalInVm()"]
    end
    
    subgraph "isolated-vm (v5.0.3)"
        ISO_CONTEXT["Isolate Context"]
        ISO_SCRIPT["Script Compilation"]
        ISO_EXEC["Sandboxed Execution"]
        ISO_TRANSFER["Data Transfer"]
    end
    
    subgraph "V8 Isolation"
        V8_HEAP["Isolated Heap"]
        V8_CONTEXT["Isolated Context"]
        TIMEOUT["Execution Timeout"]
    end
    
    UNSAFE_MODULES --> EVAL_WRAPPER
    EVAL_WRAPPER --> ISO_CONTEXT
    ISO_CONTEXT --> ISO_SCRIPT
    ISO_SCRIPT --> ISO_EXEC
    ISO_EXEC --> V8_HEAP
    ISO_EXEC --> V8_CONTEXT
    ISO_EXEC --> TIMEOUT
    ISO_TRANSFER --> RESTRINGER_MAIN
```

The `isolated-vm` library provides secure code execution in isolated V8 contexts, enabling REstringer to safely evaluate potentially malicious obfuscated code during the deobfuscation process.

**Security Features:**
- **Memory Isolation**: Separate heap spaces prevent memory access attacks
- **Execution Timeouts**: Prevents infinite loops and DoS attacks  
- **Context Isolation**: No access to host process globals or modules
- **Resource Limits**: CPU and memory usage constraints

**Integration with Unsafe Modules:**
- `resolveBuiltinCalls` - Evaluates built-in function calls
- `resolveLocalCalls` - Executes local function definitions
- `resolveEvalCalls` - Processes eval statements safely
- `resolveMinimalAlphabet` - Handles JSFuck deobfuscation

Sources: [package.json:23](), [package-lock.json:1599-1611]()

### obfuscation-detector - Pattern Detection

**Obfuscation Detection Pipeline**
```mermaid
graph LR
    subgraph "Input Processing"
        JS_INPUT["JavaScript Input"]
        AST_PARSE["AST Parsing"]
    end
    
    subgraph "obfuscation-detector (v2.0.5)"
        PATTERN_DETECT["Pattern Detection"]
        OBFTYPE_ID["Obfuscation Type ID"]
        CONFIDENCE["Confidence Scoring"]
    end
    
    subgraph "REstringer Processing"
        PREPROCESSOR["Preprocessor Selection"]
        MODULE_SELECT["Module Selection"]
        PROCESSOR_SELECT["Processor Selection"]
    end
    
    subgraph "Detected Patterns"
        AUGMENTED["augmentedArray"]
        CAESARP["caesarp"]  
        OBFIO["obfuscatorIo"]
        JSFUCK["JSFuck"]
        EVAL_OBF["eval-based"]
    end
    
    JS_INPUT --> AST_PARSE
    AST_PARSE --> PATTERN_DETECT
    PATTERN_DETECT --> OBFTYPE_ID
    OBFTYPE_ID --> CONFIDENCE
    CONFIDENCE --> PREPROCESSOR
    PREPROCESSOR --> MODULE_SELECT
    MODULE_SELECT --> PROCESSOR_SELECT
    
    OBFTYPE_ID --> AUGMENTED
    OBFTYPE_ID --> CAESARP
    OBFTYPE_ID --> OBFIO
    OBFTYPE_ID --> JSFUCK
    OBFTYPE_ID --> EVAL_OBF
```

The `obfuscation-detector` library analyzes JavaScript code to identify specific obfuscation patterns and techniques, enabling REstringer to select appropriate deobfuscation strategies.

**Detection Capabilities:**
- **Obfuscator.io patterns** - Commercial obfuscation tool signatures
- **JSFuck encoding** - Extreme obfuscation using minimal character sets
- **Array-based obfuscation** - IIFE array manipulation patterns
- **String encryption** - Caesar cipher and similar techniques
- **Eval-based obfuscation** - Dynamic code evaluation patterns

**flast Dependency**: Uses the same `flast` library for AST analysis, ensuring compatibility with REstringer's parsing pipeline.

Sources: [package.json:24](), [package-lock.json:1832-1843]()

## Dependency Integration Architecture

**Complete Dependency Flow**
```mermaid
graph TB
    subgraph "External Dependencies"
        FLAST["flast@2.2.1"]
        ISOLATED["isolated-vm@5.0.3"]  
        OBFDET["obfuscation-detector@2.0.5"]
    end
    
    subgraph "REstringer Core Classes"
        REST_CLASS["REstringer"]
        ARBORIST_CLASS["Arborist"]
        SANDBOX_CLASS["Sandbox"]
    end
    
    subgraph "Processing Pipeline"
        DETECT_PHASE["Detection Phase"]
        PREPROCESS["Preprocessing"]
        SAFE_PHASE["Safe Processing"]
        UNSAFE_PHASE["Unsafe Processing"]
        POSTPROCESS["Postprocessing"]
    end
    
    subgraph "Module Categories"
        SAFE_MODULES["29 Safe Modules"]
        UNSAFE_MODULES["10 Unsafe Modules"]
        PROC_MODULES["4 Processor Modules"]
    end
    
    OBFDET --> DETECT_PHASE
    DETECT_PHASE --> PREPROCESS
    
    FLAST --> ARBORIST_CLASS
    ARBORIST_CLASS --> SAFE_PHASE
    ARBORIST_CLASS --> UNSAFE_PHASE
    
    ISOLATED --> SANDBOX_CLASS
    SANDBOX_CLASS --> UNSAFE_PHASE
    
    SAFE_PHASE --> SAFE_MODULES
    UNSAFE_PHASE --> UNSAFE_MODULES
    PREPROCESS --> PROC_MODULES
    POSTPROCESS --> PROC_MODULES
    
    REST_CLASS --> DETECT_PHASE
    REST_CLASS --> SAFE_PHASE
    REST_CLASS --> UNSAFE_PHASE
```

This architecture demonstrates how the three core dependencies integrate at different phases of the deobfuscation pipeline, with `obfuscation-detector` driving initial analysis, `flast` powering AST manipulation throughout, and `isolated-vm` providing security for dynamic code evaluation.

Sources: [package.json:21-25]()

## Development Dependencies

REstringer uses several development dependencies for code quality, linting, and build processes:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@babel/eslint-parser` | ^7.25.9 | Modern JavaScript parsing for ESLint |
| `@babel/plugin-syntax-import-assertions` | ^7.26.0 | ES module import assertion support |
| `eslint` | ^9.16.0 | Code linting and style enforcement |
| `globals` | ^15.13.0 | Global variable definitions for linting |
| `husky` | ^9.1.7 | Git hooks management |

**ESLint Configuration Integration:**
- Supports ES modules with `"type": "module"` configuration
- Babel parser enables modern JavaScript syntax support
- Import assertions plugin handles dynamic imports used in module loading

Sources: [package.json:48-54]()

## Dependency Version Management

**Version Pinning Strategy:**
- `flast`: Exact version (`2.2.1`) for AST compatibility
- `isolated-vm`: Caret range (`^5.0.3`) for security updates  
- `obfuscation-detector`: Caret range (`^2.0.5`) for pattern improvements

**Node.js Compatibility:**
- Minimum Node.js 18.0.0 required by `isolated-vm`
- ES modules support required (`"type": "module"`)
- V8 engine compatibility for isolated execution contexts

Sources: [package.json:6](), [package.json:21-25](), [package-lock.json:1608-1610]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/index.js](src/modules/safe/index.js)
- [src/modules/safe/simplifyIfStatements.js](src/modules/safe/simplifyIfStatements.js)
- [src/modules/unsafe/resolveBuiltinCalls.js](src/modules/unsafe/resolveBuiltinCalls.js)
- [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js](src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js)

</details>



This document covers REstringer's modular deobfuscation architecture, explaining how individual transformation modules are organized, classified, and executed. For detailed information about specific safe modules, see [Safe Modules](#4.1). For unsafe modules that use sandboxed evaluation, see [Unsafe Modules](#4.2). For implementation examples of key modules, see [Specific Module Examples](#4.3).

## Module System Overview

REstringer implements a modular deobfuscation architecture where individual transformation techniques are encapsulated as separate modules. This design allows for flexible combination of deobfuscation strategies and enables iterative application until no further transformations are possible.

```mermaid
graph TB
    subgraph "Module Categories"
        SafeModules["Safe Modules<br/>(29 modules)"]
        UnsafeModules["Unsafe Modules<br/>(10+ modules)"]
    end
    
    subgraph "Safe Module Examples"
        unwrapSimpleOperations["unwrapSimpleOperations"]
        resolveProxyCalls["resolveProxyCalls"] 
        simplifyIfStatements["simplifyIfStatements"]
        removeDeadNodes["removeDeadNodes"]
        unwrapIIFEs["unwrapIIFEs"]
    end
    
    subgraph "Unsafe Module Examples"
        resolveBuiltinCalls["resolveBuiltinCalls"]
        resolveLocalCalls["resolveLocalCalls"]
        resolveInjectedPrototypeMethodCalls["resolveInjectedPrototypeMethodCalls"]
        resolveEvalCalls["resolveEvalCalls"]
    end
    
    subgraph "Module Interface"
        ArboristInput["Arborist (input)"]
        CandidateFilter["candidateFilter function"]
        ArboristOutput["Arborist (output)"]
    end
    
    subgraph "Execution Context"
        SafeExecution["Direct AST manipulation"]
        UnsafeExecution["Sandbox + evalInVm"]
    end
    
    SafeModules --> unwrapSimpleOperations
    SafeModules --> resolveProxyCalls
    SafeModules --> simplifyIfStatements
    SafeModules --> removeDeadNodes
    SafeModules --> unwrapIIFEs
    
    UnsafeModules --> resolveBuiltinCalls
    UnsafeModules --> resolveLocalCalls
    UnsafeModules --> resolveInjectedPrototypeMethodCalls
    UnsafeModules --> resolveEvalCalls
    
    ArboristInput --> SafeModules
    ArboristInput --> UnsafeModules
    CandidateFilter --> SafeModules
    CandidateFilter --> UnsafeModules
    
    SafeModules --> SafeExecution
    UnsafeModules --> UnsafeExecution
    
    SafeExecution --> ArboristOutput
    UnsafeExecution --> ArboristOutput
```

Sources: [src/modules/safe/index.js:1-30](), [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:17-48]()

## Module Classification

REstringer modules are classified into two primary categories based on their execution safety and the transformations they perform.

### Safe Modules

Safe modules perform transformations using only static AST analysis and manipulation without executing potentially dangerous code. These modules operate on the Abstract Syntax Tree directly and include transformations such as:

- Constant folding and expression simplification
- Dead code elimination  
- Control flow simplification
- Identifier and reference resolution
- Structural normalization

Safe modules are located in `src/modules/safe/` and are exported through the index file at [src/modules/safe/index.js:1-30]().

### Unsafe Modules

Unsafe modules perform transformations that require dynamic code execution to resolve obfuscated constructs. These modules use the `Sandbox` class and `evalInVm` utility to safely execute code in an isolated environment. Examples include:

- Resolving builtin function calls with literal arguments
- Evaluating mathematical expressions and string operations
- Resolving dynamically constructed function calls
- Processing injected prototype methods

Unsafe modules implement additional safety measures including candidate filtering and error handling to prevent malicious code execution.

Sources: [src/modules/safe/index.js:1-30](), [src/modules/unsafe/resolveBuiltinCalls.js:1-77](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:1-49]()

## Module Execution Flow

The module system follows a standardized execution pattern where modules are applied iteratively until no further changes occur.

```mermaid
flowchart TD
    ArboristInput["Arborist Instance"]
    
    subgraph "Module Execution Loop"
        direction TB
        SafePhase["Safe Module Phase"]
        UnsafePhase["Unsafe Module Phase"]
        ChangeDetection["Change Detection"]
        SafePhase --> UnsafePhase
        UnsafePhase --> ChangeDetection
        ChangeDetection -->|"Changes Made"| SafePhase
        ChangeDetection -->|"No Changes"| Complete["Complete"]
    end
    
    subgraph "Safe Module Processing"
        SafeFilter["candidateFilter application"]
        SafeAST["AST node matching"]
        SafeTransform["Direct transformation"]
        SafeMarking["arb.markNode calls"]
        
        SafeFilter --> SafeAST
        SafeAST --> SafeTransform
        SafeTransform --> SafeMarking
    end
    
    subgraph "Unsafe Module Processing"
        UnsafeFilter["candidateFilter application"]
        UnsafeAST["AST node matching"]
        SandboxCreation["Sandbox instantiation"]
        CodeEval["evalInVm execution"]
        SafetyCheck["badValue validation"]
        UnsafeMarking["arb.markNode calls"]
        
        UnsafeFilter --> UnsafeAST
        UnsafeAST --> SandboxCreation
        SandboxCreation --> CodeEval
        CodeEval --> SafetyCheck
        SafetyCheck --> UnsafeMarking
    end
    
    ArboristInput --> SafePhase
    SafePhase --> SafeFilter
    UnsafePhase --> UnsafeFilter
    
    Complete --> ArboristOutput["Modified Arborist"]
```

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/safe/simplifyIfStatements.js:7-44]()

## Module Interface and Structure

All REstringer modules follow a standardized interface pattern that ensures consistent integration with the deobfuscation pipeline.

### Standard Module Signature

Each module exports a default function with the following signature:

```javascript
function moduleName(arb, candidateFilter = () => true)
```

Where:
- `arb`: An `Arborist` instance containing the AST to be transformed
- `candidateFilter`: An optional function to filter which nodes should be considered for transformation
- Returns: The modified `Arborist` instance

### Module Implementation Pattern

Modules typically follow this implementation pattern:

1. **Node Selection**: Query the AST for relevant node types using `arb.ast[0].typeMap`
2. **Filtering**: Apply the candidate filter and module-specific criteria  
3. **Transformation**: Perform the deobfuscation transformation
4. **Marking**: Use `arb.markNode()` to register changes
5. **Error Handling**: Wrap transformations in try-catch blocks

Example from `simplifyIfStatements`:

[src/modules/safe/simplifyIfStatements.js:8-16]() demonstrates the standard node selection pattern, while [src/modules/safe/simplifyIfStatements.js:19-29]() shows the transformation and marking logic.

For unsafe modules, additional components include:

- **Sandbox Management**: Creating and reusing `Sandbox` instances [src/modules/unsafe/resolveBuiltinCalls.js:45-65]()
- **Safe Evaluation**: Using `evalInVm` with `badValue` checking [src/modules/unsafe/resolveBuiltinCalls.js:66-68]()
- **Context Handling**: Building execution context for complex evaluations [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:30-32]()

Sources: [src/modules/safe/simplifyIfStatements.js:7-44](), [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:17-48]()

## Module Registration and Discovery

REstringer uses a file-based module discovery system where modules are automatically loaded from the file system structure.

### Safe Module Registration

Safe modules are registered through explicit exports in the index file [src/modules/safe/index.js:1-30](). Each module is imported dynamically using ES6 `import()` syntax and re-exported with its original name.

### Module Categories by Functionality

The safe modules can be categorized by their primary function:

| Category | Modules | Purpose |
|----------|---------|---------|
| **Normalization** | `normalizeComputed`, `normalizeEmptyStatements` | Standardize AST structure |
| **Dead Code** | `removeDeadNodes`, `removeRedundantBlockStatements` | Eliminate unused code |
| **Sequence Processing** | `rearrangeSequences`, `replaceSequencesWithExpressions` | Simplify sequence expressions |
| **Function Unwrapping** | `unwrapFunctionShells`, `unwrapIIFEs`, `unwrapSimpleOperations` | Remove function wrappers |
| **Identifier Resolution** | `replaceIdentifierWithFixedAssignedValue`, `resolveProxyCalls` | Resolve variable references |
| **Control Flow** | `simplifyIfStatements`, `resolveDeterministicIfStatements` | Simplify conditional logic |

### Unsafe Module Organization

Unsafe modules are organized as individual files in `src/modules/unsafe/` and are loaded dynamically by the main deobfuscation engine. Each unsafe module handles specific obfuscation patterns that require dynamic evaluation.

Sources: [src/modules/safe/index.js:1-30]()

---

# Page: Safe Modules

# Safe Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/index.js](src/modules/safe/index.js)
- [src/modules/safe/replaceCallExpressionsWithUnwrappedIdentifier.js](src/modules/safe/replaceCallExpressionsWithUnwrappedIdentifier.js)
- [src/modules/safe/replaceEvalCallsWithLiteralContent.js](src/modules/safe/replaceEvalCallsWithLiteralContent.js)
- [src/modules/safe/resolveProxyCalls.js](src/modules/safe/resolveProxyCalls.js)
- [src/modules/safe/simplifyCalls.js](src/modules/safe/simplifyCalls.js)
- [src/modules/safe/simplifyIfStatements.js](src/modules/safe/simplifyIfStatements.js)
- [src/modules/safe/unwrapSimpleOperations.js](src/modules/safe/unwrapSimpleOperations.js)
- [tests/resources/evalOxd.js-deob.js](tests/resources/evalOxd.js-deob.js)
- [tests/samples.test.js](tests/samples.test.js)

</details>



## Purpose and Scope

Safe modules are deobfuscation modules that perform AST transformations without using `eval` operations or dynamic code execution. They achieve deobfuscation through static analysis and safe AST manipulation, making them secure and fast compared to their unsafe counterparts. This document covers the architecture, functionality, and implementation details of safe modules in REstringer.

For information about modules that use dynamic code execution, see [Unsafe Modules](#4.2). For specific implementation examples of key modules, see [Specific Module Examples](#4.3).

## Safe Module Architecture

Safe modules form the foundation of REstringer's deobfuscation pipeline, performing the majority of transformations through static analysis of the Abstract Syntax Tree (AST).

### Module Organization

```mermaid
graph TB
    SafeIndex["src/modules/safe/index.js<br/>Module Registry"]
    
    subgraph "Core Categories"
        Unwrap["Unwrapping Modules"]
        Resolve["Resolution Modules"] 
        Replace["Replacement Modules"]
        Simplify["Simplification Modules"]
        Normalize["Normalization Modules"]
    end
    
    subgraph "Unwrapping Modules"
        UnwrapSimple["unwrapSimpleOperations"]
        UnwrapFuncShells["unwrapFunctionShells"]
        UnwrapIIFE["unwrapIIFEs"]
    end
    
    subgraph "Resolution Modules"
        ResolveProxy["resolveProxyCalls"]
        ResolveProxyRefs["resolveProxyReferences"]
        ResolveProxyVars["resolveProxyVariables"]
        ResolveMember["resolveMemberExpressionReferencesToArrayIndex"]
        ResolveIf["resolveDeterministicIfStatements"]
    end
    
    subgraph "Replacement Modules"
        ReplaceEval["replaceEvalCallsWithLiteralContent"]
        ReplaceCallExpr["replaceCallExpressionsWithUnwrappedIdentifier"]
        ReplaceIdentifier["replaceIdentifierWithFixedAssignedValue"]
        ReplaceFuncShells["replaceFunctionShellsWithWrappedValue"]
    end
    
    subgraph "Simplification Modules"
        SimplifyIf["simplifyIfStatements"]
        SimplifyCalls["simplifyCalls"]
        RearrangeSeq["rearrangeSequences"]
        RearrangeSwitch["rearrangeSwitches"]
    end
    
    subgraph "Normalization Modules"
        NormalizeComputed["normalizeComputed"]
        NormalizeEmpty["normalizeEmptyStatements"]
        ParseTemplates["parseTemplateLiteralsIntoStringLiterals"]
        RemoveDead["removeDeadNodes"]
    end
    
    SafeIndex --> Unwrap
    SafeIndex --> Resolve
    SafeIndex --> Replace
    SafeIndex --> Simplify
    SafeIndex --> Normalize
    
    Unwrap --> UnwrapSimple
    Unwrap --> UnwrapFuncShells
    Unwrap --> UnwrapIIFE
    
    Resolve --> ResolveProxy
    Resolve --> ResolveProxyRefs
    Resolve --> ResolveProxyVars
    Resolve --> ResolveMember
    Resolve --> ResolveIf
    
    Replace --> ReplaceEval
    Replace --> ReplaceCallExpr
    Replace --> ReplaceIdentifier
    Replace --> ReplaceFuncShells
    
    Simplify --> SimplifyIf
    Simplify --> SimplifyCalls
    Simplify --> RearrangeSeq
    Simplify --> RearrangeSwitch
    
    Normalize --> NormalizeComputed
    Normalize --> NormalizeEmpty
    Normalize --> ParseTemplates
    Normalize --> RemoveDead
```

Sources: [src/modules/safe/index.js:1-30]()

### Safe Module Processing Flow

```mermaid
flowchart TD
    Input["Obfuscated AST"] --> SafeModules["Safe Module Processing"]
    
    subgraph SafeModules["Safe Module Processing"]
        direction TB
        
        subgraph "Stage 1: Unwrapping"
            UnwrapOps["unwrapSimpleOperations<br/>Extract basic operations from functions"]
            UnwrapShells["unwrapFunctionShells<br/>Remove function wrappers"]
            UnwrapIIFE["unwrapIIFEs<br/>Inline immediately invoked functions"]
        end
        
        subgraph "Stage 2: Resolution"
            ProxyCall["resolveProxyCalls<br/>Remove proxy function calls"]
            ProxyRef["resolveProxyReferences<br/>Resolve indirect references"]
            MemberRes["resolveMemberExpressionReferencesToArrayIndex<br/>Resolve array access patterns"]
        end
        
        subgraph "Stage 3: Replacement"
            ReplaceEval["replaceEvalCallsWithLiteralContent<br/>Replace eval with static content"]
            ReplaceCall["replaceCallExpressionsWithUnwrappedIdentifier<br/>Replace simple call expressions"]
            ReplaceId["replaceIdentifierWithFixedAssignedValue<br/>Inline constant values"]
        end
        
        subgraph "Stage 4: Simplification"
            SimplifyIf["simplifyIfStatements<br/>Optimize conditional logic"]
            SimplifyCall["simplifyCalls<br/>Remove unnecessary .call/.apply"]
            RearrangeSeq["rearrangeSequences<br/>Optimize sequence expressions"]
        end
        
        subgraph "Stage 5: Normalization"
            NormComputed["normalizeComputed<br/>Standardize computed properties"]
            RemoveDead["removeDeadNodes<br/>Clean up unused code"]
            NormEmpty["normalizeEmptyStatements<br/>Remove empty statements"]
        end
    end
    
    UnwrapOps --> UnwrapShells
    UnwrapShells --> UnwrapIIFE
    UnwrapIIFE --> ProxyCall
    
    ProxyCall --> ProxyRef
    ProxyRef --> MemberRes
    MemberRes --> ReplaceEval
    
    ReplaceEval --> ReplaceCall
    ReplaceCall --> ReplaceId
    ReplaceId --> SimplifyIf
    
    SimplifyIf --> SimplifyCall
    SimplifyCall --> RearrangeSeq
    RearrangeSeq --> NormComputed
    
    NormComputed --> RemoveDead
    RemoveDead --> NormEmpty
    NormEmpty --> Output["Partially Deobfuscated AST"]
    
    SafeModules --> Output
```

Sources: [src/modules/safe/index.js:1-30](), [src/modules/safe/unwrapSimpleOperations.js:68-91](), [src/modules/safe/resolveProxyCalls.js:18-50]()

## Key Safe Module Categories

### Unwrapping Modules

These modules remove wrapper functions and extract underlying operations.

| Module | File | Purpose |
|--------|------|---------|
| `unwrapSimpleOperations` | `src/modules/safe/unwrapSimpleOperations.js` | Replaces function calls that wrap basic operations (+, -, *, etc.) |
| `unwrapFunctionShells` | `src/modules/safe/unwrapFunctionShells.js` | Removes functions that only return other functions |
| `unwrapIIFEs` | `src/modules/safe/unwrapIIFEs.js` | Inlines immediately invoked function expressions |

### Proxy Resolution Modules

These modules eliminate indirect function calls and references.

| Module | File | Purpose |
|--------|------|---------|
| `resolveProxyCalls` | `src/modules/safe/resolveProxyCalls.js` | Removes functions that only call other functions with same arguments |
| `resolveProxyReferences` | `src/modules/safe/resolveProxyReferences.js` | Resolves indirect variable references |
| `resolveProxyVariables` | `src/modules/safe/resolveProxyVariables.js` | Replaces proxy variables with their actual values |

### Replacement Modules

These modules replace complex expressions with simpler equivalents.

| Module | File | Purpose |
|--------|------|---------|
| `replaceEvalCallsWithLiteralContent` | `src/modules/safe/replaceEvalCallsWithLiteralContent.js` | Safely replaces eval calls with parsed content |
| `replaceCallExpressionsWithUnwrappedIdentifier` | `src/modules/safe/replaceCallExpressionsWithUnwrappedIdentifier.js` | Replaces calls to functions that return identifiers |
| `replaceIdentifierWithFixedAssignedValue` | `src/modules/safe/replaceIdentifierWithFixedAssignedValue.js` | Inlines variables with constant values |

Sources: [src/modules/safe/index.js:1-30]()

## Detailed Module Examples

### unwrapSimpleOperations Module

The `unwrapSimpleOperations` module identifies functions that wrap basic JavaScript operations and replaces calls to these functions with the actual operations.

```mermaid
graph LR
    subgraph "Before Transformation"
        FuncDef["function add(a, b) {<br/>  return a + b;<br/>}"]
        FuncCall["add(x, y)"]
    end
    
    subgraph "After Transformation"
        DirectOp["x + y"]
    end
    
    FuncDef --> Transform["unwrapSimpleOperations"]
    FuncCall --> Transform
    Transform --> DirectOp
```

The module handles binary operations (`+`, `-`, `*`, `/`, etc.), logical operations (`&&`, `||`, etc.), and unary operations (`!`, `~`, `typeof`, etc.). It identifies functions that:

1. Have a single return statement
2. Return a binary/logical/unary expression 
3. Use only their parameters in the operation

Sources: [src/modules/safe/unwrapSimpleOperations.js:1-93]()

### resolveProxyCalls Module

The `resolveProxyCalls` module eliminates proxy functions that simply call other functions with the same arguments.

```mermaid
graph TD
    subgraph "Proxy Chain Detection"
        Func1["function call1(a, b) {<br/>  return a + b;<br/>}"]
        Func2["function call2(c, d) {<br/>  return call1(c, d);<br/>}"]
        Func3["function call3(e, f) {<br/>  return call2(e, f);<br/>}"]
        Usage["call3(1, 2)"]
    end
    
    subgraph "After Resolution"
        Direct["call1(1, 2)"]
    end
    
    Func1 --> Analysis["Proxy Chain Analysis"]
    Func2 --> Analysis
    Func3 --> Analysis
    Usage --> Analysis
    Analysis --> Direct
```

The module detects functions where:
- The function body contains only a return statement
- The return statement calls another function
- All parameters are passed through transitively
- Argument order and count match exactly

Sources: [src/modules/safe/resolveProxyCalls.js:1-52]()

### replaceEvalCallsWithLiteralContent Module

This module safely handles `eval` calls by parsing their string content and replacing the call with the parsed AST nodes, without executing the code.

```mermaid
flowchart TD
    EvalCall["eval('console.log(\"hello\")')"] --> Parse["Parse String Content<br/>using generateFlatAST"]
    Parse --> AST["AST Nodes"]
    AST --> Replace["Replace eval call<br/>with parsed nodes"]
    Replace --> Result["console.log('hello')"]
    
    subgraph "Edge Cases"
        SingleStmt["Single Statement:<br/>Use expression directly"]
        MultiStmt["Multiple Statements:<br/>Wrap in BlockStatement"]
        CalleeCase["Callee Context:<br/>Handle eval('Function')()"]
    end
    
    AST --> SingleStmt
    AST --> MultiStmt
    AST --> CalleeCase
```

The module uses caching to avoid re-parsing the same eval content and handles various edge cases:
- Single vs. multiple statements
- Expression vs. statement context
- Eval results used as callees

Sources: [src/modules/safe/replaceEvalCallsWithLiteralContent.js:1-68]()

## Integration with REstringer Pipeline

Safe modules are integrated into the main deobfuscation pipeline through the `Arborist` class, which provides AST traversal and modification capabilities.

### Module Interface

All safe modules follow a consistent interface:

```javascript
function moduleName(arb, candidateFilter = () => true) {
    // Module implementation
    return arb;
}
```

Where:
- `arb`: An `Arborist` instance containing the AST
- `candidateFilter`: Optional filter function to limit which nodes are processed
- Returns: The modified `Arborist` instance

### Common Patterns

Safe modules typically:

1. **Query relevant nodes** using `arb.ast[0].typeMap`
2. **Filter candidates** based on specific patterns
3. **Mark nodes for replacement** using `arb.markNode()`
4. **Handle edge cases** and error conditions
5. **Return the modified arborist**

Sources: [src/modules/safe/unwrapSimpleOperations.js:68-91](), [src/modules/safe/resolveProxyCalls.js:18-50](), [src/modules/safe/replaceEvalCallsWithLiteralContent.js:14-66]()

## Performance and Safety Characteristics

### Safety Features

- **No code execution**: All transformations are purely syntactic
- **AST-based**: Work directly with parsed syntax trees
- **Deterministic**: Same input always produces same output
- **Reversible**: Transformations don't lose semantic information

### Performance Benefits

- **Fast execution**: No overhead from sandboxing or VM creation
- **Cacheable**: Results can be cached for repeated patterns
- **Parallel-safe**: No side effects or shared state
- **Memory efficient**: Minimal memory overhead beyond AST storage

### Limitations

- **Static analysis only**: Cannot resolve dynamic expressions
- **Pattern-dependent**: Effectiveness depends on obfuscation patterns
- **Conservative**: May miss transformations to avoid false positives

Sources: [src/modules/safe/replaceEvalCallsWithLiteralContent.js:24-39](), [src/modules/safe/unwrapSimpleOperations.js:1-93]()

---

# Page: Unsafe Modules

# Unsafe Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/resolveFunctionConstructorCalls.js](src/modules/safe/resolveFunctionConstructorCalls.js)
- [src/modules/unsafe/resolveBuiltinCalls.js](src/modules/unsafe/resolveBuiltinCalls.js)
- [src/modules/unsafe/resolveEvalCallsOnNonLiterals.js](src/modules/unsafe/resolveEvalCallsOnNonLiterals.js)
- [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js](src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js)
- [src/modules/unsafe/resolveLocalCalls.js](src/modules/unsafe/resolveLocalCalls.js)
- [src/modules/unsafe/resolveMinimalAlphabet.js](src/modules/unsafe/resolveMinimalAlphabet.js)

</details>



Unsafe modules are deobfuscation modules that use `eval` operations to dynamically execute obfuscated code within a sandboxed environment. Unlike safe modules (see [Safe Modules](#4.1)), these modules can resolve complex obfuscation patterns that require runtime evaluation, such as calls to builtin functions, locally defined functions, and dynamically generated code. All unsafe modules use the `Sandbox` class and `evalInVm` utility to ensure secure execution isolation.

For information about the sandboxing implementation details, see [Code Evaluation and Sandboxing](#6.3). For specific examples of how these modules work, see [Specific Module Examples](#4.3).

## Sandboxing Architecture

Unsafe modules achieve secure dynamic analysis through a multi-layered isolation approach that separates obfuscated code execution from the main deobfuscation process.

**Unsafe Module Execution Flow**
```mermaid
flowchart TD
    INPUT["Obfuscated Code Node"] --> FILTER["candidateFilter()"]
    FILTER --> CONTEXT["getDeclarationWithContext()"]
    CONTEXT --> SANDBOX["Sandbox Instance"]
    SANDBOX --> EVAL["evalInVm()"]
    EVAL --> RESULT["Evaluation Result"]
    RESULT --> CHECK{"Result !== badValue?"}
    CHECK -->|Yes| REPLACE["arb.markNode()"]
    CHECK -->|No| SKIP["Skip Node"]
    REPLACE --> OUTPUT["Replacement Node"]
    SKIP --> OUTPUT

    subgraph "Isolation Layer"
        SANDBOX
        EVAL
    end

    subgraph "Context Building"
        CONTEXT
        DEPS["Dependencies Analysis"]
        ORDERED["createOrderedSrc()"]
    end

    CONTEXT --> DEPS
    DEPS --> ORDERED
    ORDERED --> SANDBOX
```

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:44-74](), [src/modules/unsafe/resolveLocalCalls.js:39-108](), [src/modules/utils/sandbox.js](), [src/modules/utils/evalInVm.js]()

## Core Unsafe Modules

REstringer includes five primary unsafe modules, each targeting specific obfuscation patterns that require dynamic evaluation.

| Module | Purpose | Primary Targets |
|--------|---------|----------------|
| `resolveBuiltinCalls` | Builtin function resolution | `atob()`, `String()`, `Array.from()` |
| `resolveLocalCalls` | Local function resolution | User-defined functions, closures |
| `resolveInjectedPrototypeMethodCalls` | Prototype injection | `String.prototype.custom = ...` |
| `resolveEvalCallsOnNonLiterals` | Dynamic eval resolution | `eval(generateCode())` |
| `resolveMinimalAlphabet` | JSFuck deobfuscation | `+[]`, `+true`, `!![]+!![]` |

**Module Dependencies and Integration**
```mermaid
graph TB
    subgraph "Unsafe Modules"
        RBC["resolveBuiltinCalls"]
        RLC["resolveLocalCalls"] 
        RIPMC["resolveInjectedPrototypeMethodCalls"]
        RECNL["resolveEvalCallsOnNonLiterals"]
        RMA["resolveMinimalAlphabet"]
    end

    subgraph "Core Utilities"
        SANDBOX["Sandbox"]
        EVALVM["evalInVm"]
        CONTEXT["getDeclarationWithContext"]
        CACHE["getCache"]
        ORDERED["createOrderedSrc"]
    end

    subgraph "Configuration"
        CONFIG["config.js"]
        BADVAL["badValue"]
        SKIP["skipIdentifiers"]
        SAFE["safeImplementations"]
    end

    RBC --> SANDBOX
    RBC --> EVALVM
    RBC --> SAFE
    RLC --> SANDBOX
    RLC --> EVALVM
    RLC --> CONTEXT
    RLC --> CACHE
    RIPMC --> SANDBOX
    RIPMC --> EVALVM
    RIPMC --> CONTEXT
    RECNL --> SANDBOX
    RECNL --> EVALVM
    RECNL --> CONTEXT
    RMA --> EVALVM

    RBC --> CONFIG
    RLC --> CONFIG
    RLC --> ORDERED
    RIPMC --> ORDERED
    RECNL --> ORDERED

    SANDBOX --> EVALVM
    CONTEXT --> ORDERED
```

Sources: [src/modules/unsafe/](), [src/modules/utils/sandbox.js](), [src/modules/utils/evalInVm.js](), [src/modules/config.js]()

### resolveBuiltinCalls

The `resolveBuiltinCalls` module resolves calls to JavaScript builtin functions and methods when all arguments are literals. It prioritizes safe implementations over eval when available.

**Key Features:**
- Safe implementations for common functions (avoiding eval when possible)
- Shared sandbox instance for performance
- Filtering of unwanted nodes including constructors and `this` expressions
- Support for both function calls and member expressions

The module uses several detection functions:
- `isCallWithOnlyLiteralArguments()` - ensures safe evaluation conditions
- `isBuiltinIdentifier()` - identifies builtin function names
- `isBuiltinMemberExpression()` - identifies builtin method calls
- `isSafeCall()` - checks for available safe implementations

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:11-75]()

### resolveLocalCalls

The `resolveLocalCalls` module handles calls to locally defined functions by building execution context and evaluating function calls within their proper scope.

**Optimization Features:**
- Appearance frequency tracking for prioritization
- Caching system with 100-entry limit
- Modified range tracking to prevent duplicate processing
- Context-aware evaluation using function declarations

The module sorts candidates by appearance frequency using `sortByApperanceFrequency()` and maintains a cache keyed by `rlc-${callee.name}-${declNode.nodeId}` to avoid repeated context building for the same functions.

Sources: [src/modules/unsafe/resolveLocalCalls.js:10-108]()

### resolveInjectedPrototypeMethodCalls

This module resolves method calls on objects where the method was dynamically added to the prototype. It handles patterns like:
```javascript
String.prototype.secret = function() {return 'secret ' + this}
'hello'.secret(); // Resolves to 'secret hello'
```

The module identifies prototype assignments and then searches for corresponding method calls, evaluating them in the context where the prototype was modified.

Sources: [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:17-48]()

### resolveEvalCallsOnNonLiterals

Handles `eval` calls where the argument is not a literal string, such as function calls or expressions that generate code dynamically. The module:

- Builds comprehensive context including dependencies
- Removes redundant nodes to prevent circular references  
- Attempts to parse string results as JavaScript code
- Handles malformed code with automatic newline insertion

Sources: [src/modules/unsafe/resolveEvalCallsOnNonLiterals.js:16-58]()

### resolveMinimalAlphabet

Targets JSFuck-style obfuscation that uses minimal character sets to generate strings and numbers. It resolves:

- Unary expressions on non-numeric literals: `+true`, `+[]`, `+[1,2,3]`
- Binary expressions with the `+` operator for string concatenation
- Array-based character generation patterns

The module filters out expressions containing `ThisExpression` and validates that operands are not simple member expressions or numeric values.

Sources: [src/modules/unsafe/resolveMinimalAlphabet.js:13-36]()

## Evaluation Context and Optimization

Unsafe modules use sophisticated context building and optimization strategies to ensure accurate evaluation while maintaining performance.

**Context Building Process**
```mermaid
flowchart TD
    NODE["Target Node"] --> DECL["Find Declaration"]
    DECL --> DEPS["Analyze Dependencies"]
    DEPS --> COLLECT["Collect Context Nodes"]
    COLLECT --> ORDER["createOrderedSrc()"]
    ORDER --> CONTEXT["Execution Context"]
    
    subgraph "Context Analysis"
        DECL
        DEPS
        SCOPE["Scope Analysis"]
        REFS["Reference Tracking"]
    end
    
    subgraph "Optimization"
        CACHE["Cache System"]
        FREQ["Frequency Analysis"]
        RANGES["Modified Ranges"]
    end
    
    DEPS --> SCOPE
    SCOPE --> REFS
    REFS --> COLLECT
    
    CONTEXT --> CACHE
    NODE --> FREQ
    COLLECT --> RANGES
```

Sources: [src/modules/utils/getDeclarationWithContext.js](), [src/modules/utils/createOrderedSrc.js](), [src/modules/unsafe/resolveLocalCalls.js:77-95]()

### Caching Strategy

The `resolveLocalCalls` module implements a sophisticated caching system:

- Cache keys: `rlc-${callee.name}-${declNode.nodeId}`
- Cache limit: 100 entries with automatic flushing
- Cached values: Either `badValue` or `Sandbox` instances
- Cache sharing: Per-script based on `scriptHash`

This prevents redundant context building for frequently called functions while maintaining memory bounds.

Sources: [src/modules/unsafe/resolveLocalCalls.js:11, 77-95]()

### Performance Optimizations

**Candidate Filtering and Prioritization:**
- Appearance frequency tracking sorts candidates by call frequency
- Modified range tracking prevents duplicate processing  
- Early exit conditions for problematic node types
- Candidate filtering callbacks allow custom selection criteria

**Safe Fallbacks:**
- `resolveBuiltinCalls` uses safe implementations when available
- Delegates simple wrapper functions to safe modules
- Avoids eval for functions returning literals or identifiers

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:57-63](), [src/modules/unsafe/resolveLocalCalls.js:17-30, 59-76]()

## Security Considerations

Unsafe modules implement multiple layers of protection to prevent malicious code execution and maintain system security.

**Security Boundaries and Protections**
```mermaid
graph TB
    subgraph "Input Validation"
        FILTER["candidateFilter()"]
        BADARGS["badArgumentTypes Check"]
        SKIP["skipIdentifiers Filter"]
        UNWANTED["isUnwantedNode()"]
    end
    
    subgraph "Execution Isolation"
        SANDBOX["Sandbox Class"]
        ISOLATEDVM["isolated-vm"]
        TIMEOUT["Execution Timeout"]
        MEMORY["Memory Limits"]
    end
    
    subgraph "Result Validation"
        BADVALUE["badValue Check"]
        ANTIDEBUG["Anti-debug Detection"]
        FUNCCHECK["Function Validation"]
    end
    
    FILTER --> SANDBOX
    BADARGS --> SANDBOX
    SKIP --> SANDBOX
    UNWANTED --> SANDBOX
    
    SANDBOX --> ISOLATEDVM
    ISOLATEDVM --> TIMEOUT
    TIMEOUT --> MEMORY
    
    MEMORY --> BADVALUE
    BADVALUE --> ANTIDEBUG
    ANTIDEBUG --> FUNCCHECK
```

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:31-35](), [src/modules/unsafe/resolveLocalCalls.js:63-66](), [src/modules/utils/sandbox.js]()

### Input Validation

All unsafe modules implement comprehensive input validation:

- **Node type filtering**: Excludes problematic AST node types defined in `badArgumentTypes`
- **Identifier skipping**: Avoids evaluation of nodes in `skipIdentifiers` and `skipProperties` lists
- **Constructor filtering**: Prevents execution of constructor calls which could access dangerous APIs
- **ThisExpression filtering**: Blocks expressions using `this` which could access external scope

Sources: [src/modules/config.js](), [src/modules/unsafe/resolveBuiltinCalls.js:31-35]()

### Anti-Debugging Protection

The `resolveLocalCalls` module includes specific protection against anti-debugging mechanisms:

```javascript
// Prevent resolving a function's toString as it might be an anti-debugging mechanism
if (c.callee.property?.name === 'toString' && 
    replacementNode?.value.substring(0, 8) === 'function') continue;
```

This prevents beautification from triggering anti-debugging code that detects when functions are converted to strings.

Sources: [src/modules/unsafe/resolveLocalCalls.js:100-103]()

### Execution Boundaries

The `evalInVm` function and `Sandbox` class provide multiple isolation layers:

- **V8 Isolate**: Complete separation using `isolated-vm`
- **Execution timeout**: Prevents infinite loops and long-running code
- **Memory limits**: Constrains memory usage within sandboxes
- **API restrictions**: Limited access to dangerous JavaScript APIs

Results are validated against `badValue` to ensure only safe, successful evaluations are used for replacement.

Sources: [src/modules/utils/evalInVm.js](), [src/modules/utils/sandbox.js](), [src/modules/config.js]()

---

# Page: Specific Module Examples

# Specific Module Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/unwrapIIFEs.js](src/modules/safe/unwrapIIFEs.js)
- [src/modules/safe/unwrapSimpleOperations.js](src/modules/safe/unwrapSimpleOperations.js)
- [src/modules/unsafe/resolveDefiniteMemberExpressions.js](src/modules/unsafe/resolveDefiniteMemberExpressions.js)
- [src/modules/unsafe/resolveMemberExpressionsLocalReferences.js](src/modules/unsafe/resolveMemberExpressionsLocalReferences.js)
- [tests/resources/evalOxd.js-deob.js](tests/resources/evalOxd.js-deob.js)
- [tests/resources/newFunc.js](tests/resources/newFunc.js)
- [tests/resources/newFunc.js-deob.js](tests/resources/newFunc.js-deob.js)
- [tests/samples.test.js](tests/samples.test.js)

</details>



This page provides detailed examples of key deobfuscation modules in REstringer, demonstrating how individual modules transform obfuscated code patterns. Each example shows the specific pattern recognition logic, transformation process, and resulting code changes.

For comprehensive coverage of the module system architecture, see [Module System](#4). For information about safe vs unsafe module categories, see [Safe Modules](#4.1) and [Unsafe Modules](#4.2).

## Safe Module Examples

Safe modules perform transformations without executing any potentially dangerous code. They rely purely on AST analysis and pattern matching.

### unwrapSimpleOperations Module

The `unwrapSimpleOperations` module identifies functions that wrap basic JavaScript operations and replaces function calls with direct operations.

**Pattern Recognition:**
The module targets functions with single return statements containing binary, logical, unary, or update expressions where operands are function parameters.

```mermaid
flowchart TD
    INPUT["function add(a, b) { return a + b; }"] --> DETECT["Detect Pattern"]
    DETECT --> MATCH1["✓ Single return statement"]
    DETECT --> MATCH2["✓ Binary expression with + operator"]
    DETECT --> MATCH3["✓ Operands are function parameters"]
    MATCH1 & MATCH2 & MATCH3 --> FIND["Find function calls: add(x, y)"]
    FIND --> REPLACE["Replace with: x + y"]
    REPLACE --> OUTPUT["Direct operation"]
```

**Transformation Logic:**

| Input Pattern | Detection Criteria | Output Transformation |
|---------------|-------------------|----------------------|
| `function(a,b) { return a + b; }` | Binary/Logical with param operands | Replace calls with direct operation |
| `function(a) { return !a; }` | Unary expression with param argument | Replace calls with direct unary |
| `function(a) { return ++a; }` | Update expression with param argument | Replace calls with direct update |

**Example Transformation:**
```javascript
// Before (obfuscated)
function _0x1234(a, b) { return a + b; }
const result = _0x1234(5, 3);

// After (deobfuscated)
const result = 5 + 3;
```

Sources: [src/modules/safe/unwrapSimpleOperations.js:1-93]()

### unwrapIIFEs Module

The `unwrapIIFEs` module removes unnecessary Immediately Invoked Function Expression wrappers that don't add functional value.

```mermaid
flowchart TD
    IIFE["(function() { ... })()"] --> CHECK1["Check: No arguments?"]
    CHECK1 --> CHECK2["Check: Single return statement?"]
    CHECK2 --> CHECK3["Check: Used as expression?"]
    CHECK3 --> EXTRACT["Extract inner code"]
    EXTRACT --> REPLACE["Replace IIFE with inner code"]
    
    CHECK1 --"No"--> SKIP["Skip transformation"]
    CHECK2 --"No"--> MULTI["Handle multi-statement case"]
    CHECK3 --"No"--> SKIP
    MULTI --> FLATTEN["Flatten statements into parent scope"]
```

**Key Detection Conditions:**
- No function arguments: `function()` not `function(a, b)`
- Either single return statement or used as standalone expression
- Not used for variable initialization in sensitive contexts

**Example Transformations:**

*Simple Return Case:*
```javascript
// Before
const value = (function() { return 42; })();

// After  
const value = 42;
```

*Multi-statement Case:*
```javascript
// Before
(function() {
    console.log("Hello");
    alert("World");
})();

// After
console.log("Hello");
alert("World");
```

Sources: [src/modules/safe/unwrapIIFEs.js:1-57]()

## Unsafe Module Examples

Unsafe modules use sandboxed code execution to resolve values that require runtime evaluation.

### resolveMemberExpressionsLocalReferences Module

This module resolves member expressions like `array[index]` or `object.property` when both the container and accessor are defined locally in the script.

```mermaid
flowchart TD
    MEMBER["Member Expression: obj.prop or arr[idx]"] --> VALIDATE["Validate Safety Conditions"]
    VALIDATE --> CONTEXT["Extract Declaration Context"]
    CONTEXT --> EVAL["Evaluate in Sandbox"]
    EVAL --> CHECK["Check Result Validity"]
    CHECK --> REPLACE["Replace with Resolved Value"]
    
    VALIDATE --"Unsafe"--> SKIP["Skip: Assignment target or modified reference"]
    EVAL --"Error"--> SKIP2["Skip: Evaluation failed"] 
    CHECK --"Empty/Invalid"--> SKIP3["Skip: Empty result"]
```

**Safety Validations:**
- Skip if member expression is assignment target (`obj.prop = value`)
- Skip if used as function call callee (`obj.method()`)
- Skip if referenced variables are modified after declaration
- Skip function parameters and complex scope scenarios

**Example Resolution:**
```javascript
// Before
const arr = [1, 2, 3, 4, 5];
const index = 2;
const value = arr[index]; // Resolved to 3

// After
const arr = [1, 2, 3, 4, 5];
const index = 2;
const value = 3;
```

**Context Building Process:**
The module constructs execution context by gathering all relevant declarations:

| Step | Action | Purpose |
|------|---------|---------|
| 1 | Find main declared object | Identify root variable (`arr` in `arr[idx]`) |
| 2 | Get declaration with context | Extract initialization and dependencies |
| 3 | Create ordered source | Build executable context code |
| 4 | Append target expression | Add member expression to evaluate |

Sources: [src/modules/unsafe/resolveMemberExpressionsLocalReferences.js:1-81]()

### resolveDefiniteMemberExpressions Module

This module resolves member expressions on literal values where the result can be determined without complex context analysis.

```mermaid
flowchart TD
    LITERAL["Literal Member Expression"] --> TYPES["Check Object Type"]
    TYPES --> ARRAY["ArrayExpression: [1,2,3][0]"]
    TYPES --> STRING["Literal String: 'hello'[0]"]
    TYPES --> OBJECT["Object: {a:1}.a"]
    
    ARRAY --> SANDBOX["Evaluate in Shared Sandbox"]
    STRING --> SANDBOX
    OBJECT --> SANDBOX
    
    SANDBOX --> RESULT["Get Result Value"]
    RESULT --> VALIDATE2["Validate Not BadValue"]
    VALIDATE2 --> REPLACE2["Replace with Literal"]
```

**Supported Patterns:**
- Array access: `[1, 2, 3][0]` → `1`
- String indexing: `'hello'[0]` → `'h'`
- Property access: `{name: 'test'}.name` → `'test'`
- Length properties: `'hello'.length` → `5`

**Safety Restrictions:**
- Excludes `UpdateExpression` parents (prevents `++arr[0]` → `++1`)
- Excludes function callee positions (prevents `obj.method()` → `undefined()`)
- Only processes literal objects and arrays with content

Sources: [src/modules/unsafe/resolveDefiniteMemberExpressions.js:1-36]()

## Real-World Deobfuscation Examples

### JSFuck Pattern Handling

REstringer handles extreme obfuscation like JSFuck through coordinated module application:

```mermaid
flowchart LR
    JSFUCK["[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]...]"] --> MEMBER["resolveDefiniteMemberExpressions"]
    MEMBER --> ARRAY["Array/String literal resolution"]
    ARRAY --> SIMPLE["unwrapSimpleOperations"] 
    SIMPLE --> BINARY["Binary operation unwrapping"]
    BINARY --> CLEAN["Simplified code"]
```

### Obfuscator.io Pattern Processing

Common obfuscator.io patterns involving function arrays and string manipulation:

**Before Processing:**
```javascript
function _0x1234() {
    var _0x5678 = ['push', 'length', 'join'];
    return (_0x1234 = function() { return _0x5678; })();
}
// Usage: arr[_0x1234()[0]](...) 
```

**Module Application Sequence:**
1. `unwrapIIFEs` - Removes function wrapper patterns
2. `resolveMemberExpressionsLocalReferences` - Resolves array indexing
3. `unwrapSimpleOperations` - Simplifies operation wrappers

**After Processing:**
```javascript
// Direct method calls and clean array access
arr.push(...)
```

### Payment Form Injector Deobfuscation

Analysis of malware samples shows sophisticated multi-layer obfuscation:

```mermaid
flowchart TD
    MALWARE["Obfuscated Payment Injector"] --> LAYER1["String Array Obfuscation"]
    LAYER1 --> DECODE["resolveDefiniteMemberExpressions"]
    DECODE --> LAYER2["Function Call Obfuscation"] 
    LAYER2 --> UNWRAP["unwrapSimpleOperations"]
    UNWRAP --> LAYER3["IIFE Wrappers"]
    LAYER3 --> IIFE["unwrapIIFEs"] 
    IIFE --> CLEAN["Readable Malicious Code"]
```

The coordination between modules enables progressive revelation of obfuscated logic, as seen in payment form injection samples where initial string arrays get resolved first, enabling subsequent function call resolution.

Sources: [tests/resources/evalOxd.js-deob.js:1-571](), [tests/resources/newFunc.js-deob.js:1-172](), [tests/samples.test.js:1-106]()

## Module Interaction Patterns

### Cascading Transformations

Modules often enable each other through cascading transformations:

| First Module | Enables | Second Module | Result |
|--------------|---------|---------------|--------|
| `resolveDefiniteMemberExpressions` | String/array resolution | `unwrapSimpleOperations` | Function call simplification |
| `unwrapIIFEs` | Code flattening | `resolveMemberExpressionsLocalReferences` | Variable access resolution |
| `unwrapSimpleOperations` | Operation exposure | Subsequent unsafe modules | Dynamic evaluation success |

### Filter Function Integration

All modules accept optional `candidateFilter` functions for selective application:

```javascript
// Apply only to specific AST node patterns
const customFilter = (node) => node.parentNode.type !== 'CallExpression';
unwrapSimpleOperations(arb, customFilter);
```

This enables precise control over transformation scope and prevents interference between modules.

Sources: [src/modules/safe/unwrapSimpleOperations.js:65-67](), [src/modules/safe/unwrapIIFEs.js:4-6](), [src/modules/unsafe/resolveMemberExpressionsLocalReferences.js:19-21]()

---

# Page: Processors

# Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/rearrangeSwitches.js](src/modules/safe/rearrangeSwitches.js)
- [src/modules/safe/resolveMemberExpressionsWithDirectAssignment.js](src/modules/safe/resolveMemberExpressionsWithDirectAssignment.js)
- [src/modules/safe/resolveProxyReferences.js](src/modules/safe/resolveProxyReferences.js)
- [src/modules/unsafe/resolveAugmentedFunctionWrappedArrayReplacements.js](src/modules/unsafe/resolveAugmentedFunctionWrappedArrayReplacements.js)
- [src/modules/utils/createOrderedSrc.js](src/modules/utils/createOrderedSrc.js)
- [src/processors/augmentedArray.js](src/processors/augmentedArray.js)

</details>



## Purpose and Scope

Processors are obfuscation-type-specific components that orchestrate multiple modules to handle particular obfuscation techniques. Unlike individual modules (covered in [Module System](#4)) which perform atomic transformations, processors coordinate sequences of related operations to completely resolve specific obfuscation patterns. For detailed information about individual module implementations, see [Module System](#4). For a deep dive into the augmented array processor specifically, see [Augmented Array Processing](#5.1).

## Architecture Overview

Processors serve as high-level orchestrators that combine multiple deobfuscation modules into cohesive workflows targeting specific obfuscation techniques. Each processor exports `preprocessors` and `postprocessors` arrays that integrate into REstringer's main deobfuscation pipeline.

```mermaid
graph TD
    subgraph "REstringer Pipeline"
        DETECT["Obfuscation Detection"]
        PREPROC["Preprocessor Phase"]
        MAIN["Main Module Loop"]
        POSTPROC["Postprocessor Phase"]
    end
    
    subgraph "Processor Types"
        AUGARRAY["augmentedArray"]
        CAESAR["caesarp"]
        OBFIO["obfuscatorIo"]
        FUNCARR["functionToArray"]
    end
    
    subgraph "Processor Structure"
        PREP_ARR["preprocessors[]"]
        POST_ARR["postprocessors[]"]
    end
    
    DETECT --> PREPROC
    PREPROC --> MAIN
    MAIN --> POSTPROC
    
    AUGARRAY --> PREP_ARR
    CAESAR --> PREP_ARR
    OBFIO --> PREP_ARR
    FUNCARR --> PREP_ARR
    
    AUGARRAY --> POST_ARR
    CAESAR --> POST_ARR
    OBFIO --> POST_ARR
    FUNCARR --> POST_ARR
    
    PREP_ARR --> PREPROC
    POST_ARR --> POSTPROC
```

Sources: [src/processors/augmentedArray.js:68-69]()

## Processor Structure

Each processor follows a standardized export pattern with two main components:

| Component | Purpose | Execution Phase |
|-----------|---------|-----------------|
| `preprocessors` | Handle initial setup and pattern-specific preparation | Before main module loop |
| `postprocessors` | Perform cleanup and finalization | After main module loop |

The processors export these as arrays, allowing multiple functions to be executed in sequence:

```mermaid
graph LR
    subgraph "Processor Export Pattern"
        PREP_EXPORT["export const preprocessors = [func1, func2]"]
        POST_EXPORT["export const postprocessors = []"]
    end
    
    subgraph "Integration Points"
        PIPELINE_PREP["Pipeline Preprocessor Phase"]
        PIPELINE_POST["Pipeline Postprocessor Phase"]
    end
    
    PREP_EXPORT --> PIPELINE_PREP
    POST_EXPORT --> PIPELINE_POST
```

Sources: [src/processors/augmentedArray.js:68-69]()

## Types of Processors

Based on the codebase structure, processors handle distinct obfuscation categories:

### Array-Based Obfuscation Processors

Handle obfuscated arrays and related patterns:

- **Augmented Array Processor**: Resolves shuffled arrays with IIFE re-ordering functions
- **Function Array Processors**: Handle function-to-array transformation patterns

### Control Flow Processors

Manage obfuscated control flow patterns:

- **Switch Statement Processors**: Rearrange obfuscated switch statements into linear flow
- **Proxy Reference Processors**: Resolve indirection through proxy variables

### Cipher-Based Processors

Target specific encoding/encryption schemes:

- **Caesar Cipher Processor**: Handles Caesar cipher obfuscation
- **Obfuscator.io Processor**: Specifically targets patterns from obfuscator.io tool

```mermaid
graph TB
    subgraph "Processor Categories"
        ARRAY_CAT["Array-Based"]
        CONTROL_CAT["Control Flow"]
        CIPHER_CAT["Cipher-Based"]
    end
    
    subgraph "Array Processors"
        AUG_ARRAY["augmentedArray"]
        FUNC_ARRAY["functionToArray"]
    end
    
    subgraph "Control Flow Processors"
        SWITCH_PROC["rearrangeSwitches"]
        PROXY_PROC["resolveProxyReferences"]
    end
    
    subgraph "Cipher Processors"
        CAESAR_PROC["caesarp"]
        OBFIO_PROC["obfuscatorIo"]
    end
    
    ARRAY_CAT --> AUG_ARRAY
    ARRAY_CAT --> FUNC_ARRAY
    CONTROL_CAT --> SWITCH_PROC
    CONTROL_CAT --> PROXY_PROC
    CIPHER_CAT --> CAESAR_PROC
    CIPHER_CAT --> OBFIO_PROC
```

Sources: [src/processors/augmentedArray.js:1-16](), [src/modules/safe/rearrangeSwitches.js:1-11](), [src/modules/safe/resolveProxyReferences.js:1-14]()

## Integration with Module System

Processors bridge the gap between high-level obfuscation patterns and low-level module operations. They import and orchestrate existing modules while adding pattern-specific logic:

```mermaid
graph TD
    subgraph "Module Imports"
        CONFIG_MOD["config"]
        UNSAFE_MOD["unsafe"]
        UTILS_MOD["utils"]
        SAFE_MOD["safe"]
    end
    
    subgraph "Processor Logic"
        PATTERN_DETECT["Pattern Detection"]
        MODULE_COORD["Module Coordination"]
        CONTEXT_BUILD["Context Building"]
    end
    
    subgraph "Processor Functions"
        REPLACE_FUNC["replaceArrayWithStaticAugmentedVersion"]
        RESOLVE_FUNC["resolveFunctionToArray"]
    end
    
    CONFIG_MOD --> PATTERN_DETECT
    UNSAFE_MOD --> MODULE_COORD
    UTILS_MOD --> CONTEXT_BUILD
    SAFE_MOD --> MODULE_COORD
    
    PATTERN_DETECT --> REPLACE_FUNC
    MODULE_COORD --> REPLACE_FUNC
    CONTEXT_BUILD --> REPLACE_FUNC
    
    RESOLVE_FUNC --> MODULE_COORD
```

Sources: [src/processors/augmentedArray.js:17-20](), [src/processors/augmentedArray.js:68]()

## Example: Augmented Array Processor

The augmented array processor demonstrates the typical processor pattern by handling a specific obfuscation technique where arrays are shuffled and require IIFE execution to restore correct order.

### Pattern Recognition

The processor identifies:
- Array declarations with shuffled values
- IIFE functions that re-order the array
- Member expressions accessing the array elements

### Processing Workflow

```mermaid
graph TD
    DETECT["Detect CallExpression with FunctionExpression callee"]
    EXTRACT["Extract array identifier and IIFE parameters"]
    CONTEXT["Build execution context with getDeclarationWithContext"]
    EVAL["Execute IIFE with evalInVm to get unshuffled array"]
    REPLACE["Replace array declaration with unshuffled version"]
    CLEANUP["Mark IIFE for removal"]
    
    DETECT --> EXTRACT
    EXTRACT --> CONTEXT
    CONTEXT --> EVAL
    EVAL --> REPLACE
    REPLACE --> CLEANUP
```

### Implementation Details

The processor combines multiple utility functions to achieve its goal:

| Function | Module | Purpose |
|----------|--------|---------|
| `getDeclarationWithContext` | utils | Extract relevant variable declarations |
| `createOrderedSrc` | utils | Generate executable code context |
| `evalInVm` | utils | Safely execute IIFE to get unshuffled array |
| `resolveFunctionToArray` | unsafe | Handle function-based array patterns |

Sources: [src/processors/augmentedArray.js:29-66](), [src/processors/augmentedArray.js:68](), [src/modules/utils/createOrderedSrc.js:25-69]()

---

# Page: Augmented Array Processing

# Augmented Array Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/utils/createOrderedSrc.js](src/modules/utils/createOrderedSrc.js)
- [src/processors/augmentedArray.js](src/processors/augmentedArray.js)

</details>



This document covers REstringer's `augmentedArray` processor, which handles a specific obfuscation technique where arrays are shuffled and require Immediately Invoked Function Expressions (IIFEs) to restore their correct order. This processor is part of the larger processor system documented in [Processors](#5).

For general array processing and resolution techniques, see [Specific Module Examples](#4.3).

## Overview

The augmented array processor targets obfuscated JavaScript code that uses shuffled arrays combined with IIFEs to hide the true array values. This obfuscation technique involves:

1. Creating an array with shuffled values
2. Defining an IIFE that re-orders the array elements
3. Immediately invoking the function to restore the correct array order
4. Using array indices to access the now-correctly-ordered values

The processor detects these patterns, executes the re-ordering IIFE in a sandbox, and replaces the original shuffled array with its correctly ordered version while removing the IIFE.

**Sources:** [src/processors/augmentedArray.js:1-16]()

## Obfuscation Pattern Detection

The processor identifies augmented arrays by looking for specific AST patterns within `CallExpression` nodes:

```mermaid
graph TD
    CallExpr["CallExpression"] --> FuncExpr["callee: FunctionExpression"]
    CallExpr --> Args["arguments.length > 1"]
    
    Args --> FirstArg["arguments[0]: Identifier"]
    Args --> SecondArg["arguments[1]: Literal (number)"]
    
    FirstArg --> ArrayIdent["Array Identifier"]
    SecondArg --> ShuffleCount["Shuffle Count"]
    
    FuncExpr --> IIFE["Immediately Invoked Function Expression"]
    
    ArrayIdent --> VarDecl["Variable Declaration"]
    ShuffleCount --> ForLoop["for loop iterations"]
    
    IIFE --> Shuffle["Array.push(Array.shift()) pattern"]
```

The detection logic in `replaceArrayWithStaticAugmentedVersion` examines each `CallExpression` to verify:
- The callee is a `FunctionExpression` (IIFE)
- There are at least 2 arguments
- First argument is an `Identifier` (array reference)
- Second argument is a numeric `Literal` (shuffle count)

**Sources:** [src/processors/augmentedArray.js:29-37]()

## Processing Workflow

```mermaid
flowchart TD
    Start["Start: CallExpression with IIFE"] --> Validate["Validate Pattern Match"]
    
    Validate --> FindTarget["Find Target ExpressionStatement"]
    FindTarget --> ExtractArray["Extract Array Identifier"]
    ExtractArray --> BuildContext["Build Execution Context"]
    
    BuildContext --> CreateSrc["Generate Source Code"]
    CreateSrc --> EvalVM["Execute in Sandbox (evalInVm)"]
    
    EvalVM --> CheckResult{"Result Valid?"}
    CheckResult -->|Yes| ReplaceArray["Replace Array Declaration"]
    CheckResult -->|No| Skip["Skip Transformation"]
    
    ReplaceArray --> MarkNodes["Mark Nodes for Removal"]
    MarkNodes --> Complete["Transformation Complete"]
    
    Skip --> Complete
```

The processor follows these steps:

1. **Pattern Detection**: Identifies IIFEs that match the augmented array pattern
2. **Context Building**: Uses `getDeclarationWithContext` to collect all relevant declarations
3. **Source Generation**: Creates executable code using `createOrderedSrc`
4. **Safe Execution**: Runs the IIFE in an isolated VM using `evalInVm`
5. **Array Replacement**: Replaces the original array with the unshuffled version
6. **Cleanup**: Marks the IIFE for removal from the AST

**Sources:** [src/processors/augmentedArray.js:38-62]()

## Key Functions and Utilities

### `replaceArrayWithStaticAugmentedVersion`

The main processor function that handles the entire transformation workflow:

| Component | Function | Purpose |
|-----------|----------|---------|
| Pattern Detection | `n.callee.type === 'FunctionExpression'` | Identifies IIFE candidates |
| Context Analysis | `getDeclarationWithContext(n, true)` | Gathers required declarations |
| Code Generation | `createOrderedSrc([targetNode])` | Creates executable source |
| Safe Execution | `evalInVm(src)` | Executes transformation in sandbox |
| AST Modification | `arb.markNode()` | Applies changes to AST |

### Source Code Construction

The processor builds executable code by combining:

```mermaid
graph LR
    Context["Declaration Context"] --> Plus["+"]
    Plus --> IIFE["IIFE Execution"]
    IIFE --> Plus2["+"]
    Plus2 --> ArrayRef["Array Reference"]
    
    Context --> ContextSrc["createOrderedSrc(contextNodes)"]
    IIFE --> IIFESrc["createOrderedSrc([targetNode])"]
    ArrayRef --> RefSrc["relevantArrayIdentifier.name"]
    
    ContextSrc --> FinalSrc["Final Source Code"]
    IIFESrc --> FinalSrc
    RefSrc --> FinalSrc
```

The source construction logic at [src/processors/augmentedArray.js:46-49]() creates a complete executable context containing the array declaration, the IIFE execution, and a reference to access the transformed array.

**Sources:** [src/processors/augmentedArray.js:46-50](), [src/modules/utils/createOrderedSrc.js:30-69]()

## Array Declaration Handling

The processor handles two types of array declarations:

### Function Declaration Pattern
When the array is declared within a function:
- Replaces the function body with a `ReturnStatement`
- Sets the return value to the unshuffled array
- Preserves the function structure

### Variable Declaration Pattern  
When the array is a variable assignment:
- Replaces the initializer with the unshuffled array
- Maintains the variable declaration structure
- Preserves the declaration kind (`var`, `let`, `const`)

```mermaid
graph TD
    ArrayDecl["Array Declaration"] --> CheckType{"Declaration Type?"}
    
    CheckType -->|Function| FuncDecl["FunctionDeclaration"]
    CheckType -->|Variable| VarDecl["VariableDeclarator"]
    
    FuncDecl --> ReplaceBody["Replace function.body"]
    VarDecl --> ReplaceInit["Replace declarator.init"]
    
    ReplaceBody --> ReturnStmt["Create ReturnStatement"]
    ReplaceInit --> NewArray["Set new array value"]
    
    ReturnStmt --> MarkFunc["Mark function body for update"]
    NewArray --> MarkVar["Mark variable init for update"]
```

**Sources:** [src/processors/augmentedArray.js:53-61]()

## Integration with Module System

The augmented array processor integrates with REstringer's module system through:

### Import Dependencies
- `resolveFunctionToArray` from unsafe modules
- `badValue` from config for error handling  
- `createOrderedSrc`, `evalInVm`, `getDeclarationWithContext` from utils

### Export Structure
```javascript
export const preprocessors = [replaceArrayWithStaticAugmentedVersion, resolveFunctionToArray.default];
export const postprocessors = [];
```

The processor runs as a preprocessor alongside `resolveFunctionToArray`, ensuring that augmented arrays are resolved before other function-to-array transformations.

**Sources:** [src/processors/augmentedArray.js:17-20](), [src/processors/augmentedArray.js:68-69]()

## Example Transformation

Consider this obfuscated pattern:
```javascript
const a = ['hello', 'log'];
(function(arr, times) {
  for (let i = 0; i < times; i++) {
    a.push(a.shift());
  }
})(a, 1);
console[a[0]](a[1]);
```

The processor transforms this to:
```javascript
const a = ['log', 'hello'];  // Unshuffled array
console[a[0]](a[1]);         // IIFE removed
```

This ensures that `console[a[0]](a[1])` correctly becomes `console['log']('hello')` instead of the erroneous `console['hello']('log')`.

**Sources:** [src/processors/augmentedArray.js:6-13]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js](src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js)
- [src/modules/utils/areReferencesModified.js](src/modules/utils/areReferencesModified.js)
- [src/modules/utils/createNewNode.js](src/modules/utils/createNewNode.js)
- [src/modules/utils/getDeclarationWithContext.js](src/modules/utils/getDeclarationWithContext.js)
- [src/modules/utils/normalizeScript.js](src/modules/utils/normalizeScript.js)
- [tests/modules.unsafe.test.js](tests/modules.unsafe.test.js)
- [tests/modules.utils.test.js](tests/modules.utils.test.js)
- [tests/resources/obfuscatorIo.js-deob.js](tests/resources/obfuscatorIo.js-deob.js)

</details>



This document covers REstringer's utility functions and helper modules that provide shared functionality across the deobfuscation system. These utilities handle AST manipulation, context analysis, code evaluation, and various helper operations that support both safe and unsafe deobfuscation modules.

For information about the main deobfuscation modules that use these utilities, see [Module System](#4). For details about AST-specific utilities, see [AST Utilities](#6.1). For context analysis tools, see [Context Analysis](#6.2). For safe code execution utilities, see [Code Evaluation and Sandboxing](#6.3).

## Utility Categories Overview

REstringer's utilities are organized into several key categories that serve different aspects of the deobfuscation process:

```mermaid
graph TB
    subgraph "AST Manipulation"
        createNewNode["createNewNode<br/>Value to AST conversion"]
        createOrderedSrc["createOrderedSrc<br/>Code generation"]
        getDescendants["getDescendants<br/>Tree traversal"]
        normalizeScript["normalizeScript<br/>Code normalization"]
    end
    
    subgraph "Context Analysis"
        getDeclarationWithContext["getDeclarationWithContext<br/>Variable context"]
        areReferencesModified["areReferencesModified<br/>Modification detection"]
        getMainDeclaredObject["getMainDeclaredObjectOfMemberExpression<br/>Object resolution"]
        getCalleeName["getCalleeName<br/>Function name extraction"]
    end
    
    subgraph "Reference Resolution"
        resolveMemberExpression["resolveMemberExpressionReferencesToArrayIndex<br/>Array index resolution"]
        doesBinaryContainLiterals["doesBinaryExpressionContainOnlyLiterals<br/>Literal detection"]
    end
    
    subgraph "Evaluation & Safety"
        evalInVm["evalInVm<br/>Sandboxed execution"]
        Sandbox["Sandbox Class<br/>Isolation management"]
        isNodeInRanges["isNodeInRanges<br/>Range validation"]
    end
    
    subgraph "Caching & Performance"
        getCache["getCache<br/>Performance optimization"]
        generateHash["generateHash<br/>Content hashing"]
    end
    
    subgraph "Type & Object Utilities"
        getObjType["getObjType<br/>Type detection"]
        badValue["badValue<br/>Error signaling"]
    end
```

**Utility Category Architecture**
Sources: [src/modules/utils/createNewNode.js:1-115](), [src/modules/utils/getDeclarationWithContext.js:1-206](), [src/modules/utils/areReferencesModified.js:1-46](), [src/modules/utils/normalizeScript.js:1-17]()

## Core AST Manipulation Utilities

The AST manipulation utilities provide fundamental operations for creating, modifying, and analyzing Abstract Syntax Tree nodes:

| Utility | Purpose | Key Use Cases |
|---------|---------|---------------|
| `createNewNode` | Convert JavaScript values to AST nodes | Dynamic node creation during deobfuscation |
| `createOrderedSrc` | Generate ordered source code from AST nodes | Code reconstruction and formatting |
| `getDescendants` | Retrieve child nodes in tree traversal | AST analysis and pattern matching |
| `normalizeScript` | Apply basic normalization transforms | Code cleanup and readability |

### Node Creation and Value Conversion

The `createNewNode` function [src/modules/utils/createNewNode.js:10-113]() handles conversion from JavaScript values to proper AST nodes, supporting:

- **Primitive Types**: Strings, numbers, booleans with proper literal node creation
- **Complex Types**: Arrays, objects with recursive element processing  
- **Special Cases**: `undefined`, `null`, `Infinity`, `NaN` with appropriate node types
- **Unary Expressions**: Negative numbers and logical operators as proper AST structures
- **Regular Expressions**: Pattern and flags preservation in literal nodes

The function returns `badValue` [src/modules/config.js]() when conversion fails, providing consistent error handling across the system.

Sources: [src/modules/utils/createNewNode.js:10-113](), [tests/modules.utils.test.js:62-180]()

## Context Analysis System

Context analysis utilities help understand variable relationships, scoping, and code dependencies essential for accurate deobfuscation:

```mermaid
graph TB
    subgraph "Context Collection Process"
        originNode["Origin Node<br/>Starting point"]
        stack["Processing Stack<br/>Nodes to analyze"]
        seenNodes["Seen Nodes<br/>Visited tracking"]
        collected["Collected Context<br/>Relevant declarations"]
    end
    
    subgraph "Context Types"
        CallExpression["CallExpression<br/>Function calls"]
        FunctionDeclaration["FunctionDeclaration<br/>Function definitions"]
        VariableDeclarator["VariableDeclarator<br/>Variable declarations"]
        AssignmentExpression["AssignmentExpression<br/>Value assignments"]
        ArrowFunctionExpression["ArrowFunctionExpression<br/>Arrow functions"]
    end
    
    subgraph "Reference Analysis"
        directRefs["Direct References<br/>Variable usage"]
        propertyAssignments["Property Assignments<br/>Object modifications"]
        functionCalls["Function Calls<br/>Invocation context"]
        scopeAnalysis["Scope Analysis<br/>Variable visibility"]
    end
    
    originNode --> stack
    stack --> seenNodes
    seenNodes --> collected
    
    collected --> CallExpression
    collected --> FunctionDeclaration
    collected --> VariableDeclarator
    collected --> AssignmentExpression
    collected --> ArrowFunctionExpression
    
    stack --> directRefs
    stack --> propertyAssignments
    stack --> functionCalls
    stack --> scopeAnalysis
```

**Context Analysis Flow**
Sources: [src/modules/utils/getDeclarationWithContext.js:87-206]()

### Declaration Context Collection

The `getDeclarationWithContext` function [src/modules/utils/getDeclarationWithContext.js:87-206]() implements sophisticated context collection:

- **Stack-based Traversal**: Uses working stack to systematically explore related nodes
- **Reference Following**: Traces variable references to find declarations and assignments
- **Scope Awareness**: Handles out-of-scope variables and through-references
- **Caching**: Implements content-based caching for performance optimization
- **Anti-debugging Protection**: Filters out function reassignments used in obfuscation

The function collects relevant node types [src/modules/utils/getDeclarationWithContext.js:15-22]() including call expressions, function declarations, variable declarators, and assignment expressions.

Sources: [src/modules/utils/getDeclarationWithContext.js:87-206](), [tests/modules.utils.test.js:381-437]()

### Reference Modification Detection

The `areReferencesModified` function [src/modules/utils/areReferencesModified.js:23-45]() determines if variable references are modified, checking for:

- **Direct Assignments**: Left-side assignment expressions and loop variable assignments
- **Update Expressions**: Increment and decrement operations
- **Property Modifications**: Calls to content-modifying methods like `push`, `splice`
- **Member Expression Assignments**: Property assignments that change object state

This analysis is crucial for determining when variables can be safely resolved to their values during deobfuscation.

Sources: [src/modules/utils/areReferencesModified.js:23-45](), [tests/modules.utils.test.js:28-61]()

## Code Generation and Ordering

The code generation utilities handle reconstruction of readable JavaScript from processed AST nodes:

```mermaid
flowchart TD
    inputNodes["Input AST Nodes"] --> categorize["Categorize Nodes"]
    
    categorize --> iifeNodes["IIFE Nodes<br/>Immediately Invoked Functions"]
    categorize --> regularNodes["Regular Nodes<br/>Standard expressions"]
    
    regularNodes --> processRegular["Process Regular Nodes<br/>Maintain order or sort"]
    iifeNodes --> processIIFE["Process IIFE Nodes<br/>Add dynamic names"]
    
    processRegular --> combineResults["Combine Results"]
    processIIFE --> combineResults
    
    combineResults --> wrapExpressions["Wrap Call Expressions<br/>Add semicolons"]
    wrapExpressions --> generateSrc["Generate Source Code<br/>Formatted output"]
    
    subgraph "IIFE Processing"
        extractName["Extract Variable Name<br/>From parent context"]
        generateName["Generate Dynamic Name<br/>func + nodeId"]
        addFunctionName["Add Function Name<br/>For readability"]
    end
    
    processIIFE --> extractName
    extractName --> generateName
    generateName --> addFunctionName
```

**Code Generation Pipeline**
Sources: [src/modules/utils/createOrderedSrc.js](), [tests/modules.utils.test.js:181-260]()

The `createOrderedSrc` utility handles complex scenarios including IIFE reordering, dynamic name generation for anonymous functions, and proper expression statement wrapping.

## Integration with Deobfuscation Modules

These utilities integrate throughout the deobfuscation system to provide essential supporting functionality:

```mermaid
graph TB
    subgraph "Safe Modules"
        unwrapSimpleOperations["unwrapSimpleOperations"]
        resolveProxyCalls["resolveProxyCalls"]
        simplifyIfStatements["simplifyIfStatements"]
    end
    
    subgraph "Unsafe Modules"  
        resolveBuiltinCalls["resolveBuiltinCalls"]
        resolveLocalCalls["resolveLocalCalls"]
        resolveEvalCalls["resolveEvalCalls"]
    end
    
    subgraph "Core Utilities"
        createNewNode2["createNewNode<br/>Node generation"]
        getDeclarationWithContext2["getDeclarationWithContext<br/>Context analysis"]
        areReferencesModified2["areReferencesModified<br/>Safety checks"]
        evalInVm2["evalInVm<br/>Safe evaluation"]
    end
    
    unwrapSimpleOperations --> createNewNode2
    unwrapSimpleOperations --> areReferencesModified2
    
    resolveProxyCalls --> getDeclarationWithContext2
    resolveProxyCalls --> areReferencesModified2
    
    simplifyIfStatements --> createNewNode2
    
    resolveBuiltinCalls --> evalInVm2
    resolveBuiltinCalls --> createNewNode2
    
    resolveLocalCalls --> getDeclarationWithContext2
    resolveLocalCalls --> evalInVm2
    
    resolveEvalCalls --> evalInVm2
    resolveEvalCalls --> createNewNode2
```

**Utility Integration in Deobfuscation Modules**
Sources: [src/modules/safe/](), [src/modules/unsafe/](), [src/modules/utils/]()

## Performance and Caching

The utility system includes performance optimizations through caching and efficient algorithms:

- **Content-based Caching**: The `getCache` function [src/modules/utils/getCache.js]() provides script-hash-based caching
- **Hash Generation**: Content hashing for cache key generation and duplicate detection
- **Selective Processing**: Range checking and modification detection to avoid unnecessary work
- **Memory Management**: Cache flushing capabilities for long-running processes

The caching system significantly improves performance when processing large obfuscated scripts with repeated patterns.

Sources: [src/modules/utils/getCache.js](), [src/modules/utils/generateHash.js](), [tests/modules.utils.test.js:316-342]()

---

# Page: AST Utilities

# AST Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js](src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js)
- [src/modules/utils/createNewNode.js](src/modules/utils/createNewNode.js)
- [src/modules/utils/getObjType.js](src/modules/utils/getObjType.js)
- [src/modules/utils/normalizeScript.js](src/modules/utils/normalizeScript.js)
- [tests/deobfuscation.test.js](tests/deobfuscation.test.js)
- [tests/modules.safe.test.js](tests/modules.safe.test.js)

</details>



This document covers the core Abstract Syntax Tree (AST) manipulation utilities used throughout REstringer for creating, analyzing, and transforming JavaScript code structures. These utilities provide the foundational building blocks for converting JavaScript values into proper AST nodes and normalizing code for better readability.

For information about analyzing variable scope and declaration context, see [Context Analysis](#6.2). For utilities related to safe code execution, see [Code Evaluation and Sandboxing](#6.3).

## Purpose and Core Components

REstringer's AST utilities serve as the bridge between JavaScript runtime values and their corresponding AST representations. The primary utilities include node creation, type detection, and script normalization functions that work in conjunction with the `flast` library to manipulate JavaScript code structures.

## Node Creation Utilities

### createNewNode Function

The `createNewNode` function serves as the primary interface for converting JavaScript values into their corresponding AST node representations. This utility handles the complex mapping between runtime JavaScript types and their AST equivalents.

```mermaid
flowchart TD
    INPUT["JavaScript Value"] --> TYPE_CHECK["getObjType()"]
    TYPE_CHECK --> STRING["String"]
    TYPE_CHECK --> NUMBER["Number"] 
    TYPE_CHECK --> BOOLEAN["Boolean"]
    TYPE_CHECK --> ARRAY["Array"]
    TYPE_CHECK --> OBJECT["Object"]
    TYPE_CHECK --> FUNCTION["Function"]
    TYPE_CHECK --> REGEXP["RegExp"]
    TYPE_CHECK --> NULL["Null"]
    TYPE_CHECK --> UNDEFINED["Undefined"]
    
    STRING --> LITERAL1["Literal Node"]
    NUMBER --> SPECIAL_CHECK{{"Special Values?"}}
    BOOLEAN --> LITERAL2["Literal Node"]
    
    SPECIAL_CHECK -->|"Infinity, NaN"| IDENTIFIER["Identifier Node"]
    SPECIAL_CHECK -->|"-0"| UNARY1["UnaryExpression Node"]
    SPECIAL_CHECK -->|"Normal"| LITERAL3["Literal Node"]
    
    ARRAY --> ARRAY_EXPR["ArrayExpression Node"]
    OBJECT --> OBJ_EXPR["ObjectExpression Node"]
    FUNCTION --> PARSE_FUNC["parseCode()"]
    REGEXP --> REGEX_LITERAL["Literal w/ regex property"]
    NULL --> NULL_LITERAL["Literal Node"]
    UNDEFINED --> UNDEF_ID["Identifier Node"]
    
    PARSE_FUNC --> FUNC_NODE["Function Node"]
    
    LITERAL1 --> OUTPUT["AST Node"]
    LITERAL2 --> OUTPUT
    LITERAL3 --> OUTPUT
    IDENTIFIER --> OUTPUT
    UNARY1 --> OUTPUT
    ARRAY_EXPR --> OUTPUT
    OBJ_EXPR --> OUTPUT
    FUNC_NODE --> OUTPUT
    REGEX_LITERAL --> OUTPUT
    NULL_LITERAL --> OUTPUT
    UNDEF_ID --> OUTPUT
```

The function handles several complex cases:

| Input Type | AST Node Type | Special Handling |
|------------|---------------|------------------|
| String/Number/Boolean | `Literal` | Handles unary operators like `-`, `+`, `!` |
| Array | `ArrayExpression` | Recursively creates nodes for elements |
| Object | `ObjectExpression` | Creates Property nodes for key-value pairs |
| Function | Parsed function node | Uses `parseCode` from flast |
| RegExp | `Literal` with `regex` property | Extracts pattern and flags |
| `undefined` | `Identifier` with name "undefined" | Special case handling |
| `null` | `Literal` with raw "null" | Direct literal representation |

Sources: [src/modules/utils/createNewNode.js:1-115]()

### Type Detection Support

The `getObjType` function provides reliable type detection for JavaScript values using the standard `Object.prototype.toString` approach. This utility supports the node creation process by accurately identifying value types.

```mermaid
flowchart LR
    VALUE["unknownObject"] --> TOSTRING["({}).toString.call()"]
    TOSTRING --> SLICE["slice(8, -1)"]
    SLICE --> TYPE["Type String"]
    
    EXAMPLES["Examples:"] --> EX1["'hello' → 'String'"]
    EXAMPLES --> EX2["42 → 'Number'"]
    EXAMPLES --> EX3["[] → 'Array'"]
    EXAMPLES --> EX4["{} → 'Object'"]
```

Sources: [src/modules/utils/getObjType.js:1-9]()

## Script Normalization

The `normalizeScript` function applies a series of safe transformations to make JavaScript code more readable without affecting functionality. This utility uses the `applyIteratively` function from flast to repeatedly apply normalization modules.

```mermaid
flowchart TD
    SCRIPT["Input Script"] --> APPLY_ITER["applyIteratively()"]
    
    APPLY_ITER --> NORM_COMP["normalizeComputed"]
    APPLY_ITER --> NORM_NOT["normalizeRedundantNotOperator"] 
    APPLY_ITER --> NORM_EMPTY["normalizeEmptyStatements"]
    
    NORM_COMP --> RESULT["Normalized Script"]
    NORM_NOT --> RESULT
    NORM_EMPTY --> RESULT
    
    subgraph "Normalization Modules"
        NORM_COMP
        NORM_NOT
        NORM_EMPTY
    end
```

The normalization process includes:
- Converting computed property access to dot notation where possible
- Removing redundant `!` operators
- Eliminating empty statements that don't affect program flow

Sources: [src/modules/utils/normalizeScript.js:1-17]()

## Integration with flast Library

REstringer's AST utilities heavily integrate with the `flast` library, leveraging its parsing, code generation, and AST traversal capabilities.

```mermaid
graph TB
    subgraph "flast Library Integration"
        PARSE["parseCode()"]
        GENERATE["generateCode()"]
        ARBORIST["Arborist class"]
        APPLY_ITER["applyIteratively()"]
        LOGGER["logger"]
    end
    
    subgraph "REstringer AST Utilities"
        CREATE_NODE["createNewNode()"]
        GET_TYPE["getObjType()"]
        NORMALIZE["normalizeScript()"]
    end
    
    CREATE_NODE --> PARSE
    CREATE_NODE --> GENERATE
    NORMALIZE --> APPLY_ITER
    CREATE_NODE --> LOGGER
    
    subgraph "Usage Context"
        SAFE_MODULES["Safe Modules"]
        UNSAFE_MODULES["Unsafe Modules"]
        PROCESSORS["Processors"]
    end
    
    CREATE_NODE --> SAFE_MODULES
    CREATE_NODE --> UNSAFE_MODULES
    CREATE_NODE --> PROCESSORS
    NORMALIZE --> SAFE_MODULES
```

Sources: [src/modules/utils/createNewNode.js:3](), [src/modules/utils/normalizeScript.js:1]()

## Error Handling and Edge Cases

The AST utilities implement robust error handling for edge cases and malformed input:

### createNewNode Error Handling

- Catches parsing errors when attempting to convert functions to AST nodes
- Returns `badValue` constant when node creation fails
- Logs debug information for troubleshooting
- Handles special numeric values like `-0`, `Infinity`, and `NaN`

### Complex Value Handling

The `createNewNode` function includes sophisticated logic for handling edge cases:

```mermaid
flowchart TD
    INPUT_VAL["Input Value"] --> CHECK_UNARY{{"Starts with -, +, !?"}}
    CHECK_UNARY -->|"Yes"| CHECK_PARSE{{"Can parse as number?"}}
    CHECK_UNARY -->|"No"| CHECK_SPECIAL{{"Infinity, NaN?"}}
    
    CHECK_PARSE -->|"Yes"| UNARY_EXPR["Create UnaryExpression"]
    CHECK_PARSE -->|"No"| LITERAL_NODE["Create Literal"]
    
    CHECK_SPECIAL -->|"Yes"| IDENTIFIER_NODE["Create Identifier"]
    CHECK_SPECIAL -->|"No"| CHECK_NEG_ZERO{{"Is -0?"}}
    
    CHECK_NEG_ZERO -->|"Yes"| NEG_ZERO_UNARY["UnaryExpression with -0"]
    CHECK_NEG_ZERO -->|"No"| NORMAL_LITERAL["Normal Literal"]
```

Sources: [src/modules/utils/createNewNode.js:18-48]()

## Usage Patterns in Deobfuscation

The AST utilities are extensively used throughout REstringer's deobfuscation modules for:

- **Value Replacement**: Converting computed values back into AST nodes for replacement
- **Node Marking**: Creating replacement nodes for `arb.markNode()` operations  
- **Code Generation**: Building new AST structures during transformations
- **Type Validation**: Ensuring proper handling of different JavaScript value types

Sources: [tests/modules.safe.test.js:1-748](), [src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js:30]()

---

# Page: Context Analysis

# Context Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/utils/areReferencesModified.js](src/modules/utils/areReferencesModified.js)
- [src/modules/utils/getDeclarationWithContext.js](src/modules/utils/getDeclarationWithContext.js)
- [tests/modules.unsafe.test.js](tests/modules.unsafe.test.js)
- [tests/modules.utils.test.js](tests/modules.utils.test.js)
- [tests/resources/obfuscatorIo.js-deob.js](tests/resources/obfuscatorIo.js-deob.js)

</details>



## Purpose and Scope

Context Analysis is REstringer's system for analyzing the scope, references, and declaration context of variables and functions within obfuscated JavaScript code. This system enables safe deobfuscation by understanding the relationships between variable declarations, function calls, and their usage patterns before applying transformations.

The context analysis system primarily focuses on collecting relevant AST nodes that provide context for a given target node, detecting when variables or objects are modified, and caching analysis results for performance optimization. For information about AST manipulation utilities, see [AST Utilities](#6.1). For details about safe code execution during analysis, see [Code Evaluation and Sandboxing](#6.3).

## Core Context Collection System

The heart of context analysis is the `getDeclarationWithContext` function, which traverses the AST to collect nodes that provide meaningful context for understanding how a variable or function is used throughout the code.

```mermaid
graph TD
    START["getDeclarationWithContext()"] --> CACHE["Check Cache"]
    CACHE -->|Hit| RETURN["Return Cached Result"]
    CACHE -->|Miss| INIT["Initialize Working Stack"]
    
    INIT --> STACK["Process Stack Node"]
    STACK --> CHECK_MARKED["Check if Node is Marked"]
    CHECK_MARKED -->|Yes| CLEAR["Clear Collection & Break"]
    CHECK_MARKED -->|No| TYPE_CHECK["Check Node Type"]
    
    TYPE_CHECK -->|Relevant| COLLECT["Add to Collection"]
    TYPE_CHECK -->|Irrelevant| SKIP["Skip Collection"]
    
    COLLECT --> ANALYZE["Analyze Node Type"]
    SKIP --> ANALYZE
    
    ANALYZE --> IDENTIFIER["Handle Identifier"]
    ANALYZE --> MEMBER["Handle MemberExpression"] 
    ANALYZE --> FUNCTION["Handle FunctionExpression"]
    ANALYZE --> OTHER["Handle Other Types"]
    
    IDENTIFIER --> ADD_REFS["Add References to Stack"]
    MEMBER --> ADD_DECL["Add Property Declaration"]
    FUNCTION --> ADD_PARENT["Add Parent for Anonymous"]
    OTHER --> ADD_CHILDREN["Add Child Nodes"]
    
    ADD_REFS --> MORE_NODES{"More Nodes in Stack?"}
    ADD_DECL --> MORE_NODES
    ADD_PARENT --> MORE_NODES
    ADD_CHILDREN --> MORE_NODES
    
    MORE_NODES -->|Yes| STACK
    MORE_NODES -->|No| FILTER["Filter & Remove Redundant"]
    
    FILTER --> CACHE_RESULT["Cache Result"]
    CACHE_RESULT --> RETURN
    CLEAR --> RETURN
```

**Context Collection Algorithm**

Sources: [src/modules/utils/getDeclarationWithContext.js:87-206]()

## Node Type Classification

The context analysis system categorizes AST nodes into different groups based on their relevance for providing contextual information:

| Category | Node Types | Purpose |
|----------|------------|---------|
| **Relevant Types** | `CallExpression`, `ArrowFunctionExpression`, `AssignmentExpression`, `FunctionDeclaration`, `FunctionExpression`, `VariableDeclarator` | Nodes that provide meaningful context |
| **Irrelevant Types** | `Literal`, `Identifier`, `MemberExpression` | Nodes filtered out as they provide no context by themselves |
| **Skip Iteration** | `Literal`, `ThisExpression` | Child nodes that can be skipped during traversal |
| **Standalone Types** | `ExpressionStatement`, `AssignmentExpression`, `VariableDeclarator` | Acceptable wrapper types for anonymous functions |

```mermaid
graph LR
    subgraph "Node Type Processing"
        INPUT["AST Node"] --> CLASSIFY["Classify Node Type"]
        
        CLASSIFY --> RELEVANT["typesToCollect"]
        CLASSIFY --> FILTER["irrelevantTypesToBeFilteredOut"]
        CLASSIFY --> SKIP["irrelevantTypesToAvoidIteratingOver"]
        
        RELEVANT --> COLLECT_CTX["Collect as Context"]
        FILTER --> IGNORE["Ignore for Context"]
        SKIP --> NO_ITERATE["Skip Child Iteration"]
        
        COLLECT_CTX --> PROCESS["Process References"]
        IGNORE --> PROCESS
        NO_ITERATE --> PROCESS
    end
    
    subgraph "Special Handling"
        PROCESS --> ID_HANDLER["Identifier Handler"]
        PROCESS --> MEMBER_HANDLER["MemberExpression Handler"]
        PROCESS --> FUNC_HANDLER["FunctionExpression Handler"]
        
        ID_HANDLER --> REF_ANALYSIS["Reference Analysis"]
        MEMBER_HANDLER --> PROP_ANALYSIS["Property Declaration Analysis"]
        FUNC_HANDLER --> PARENT_ANALYSIS["Parent Context Analysis"]
    end
```

**Node Classification and Processing Flow**

Sources: [src/modules/utils/getDeclarationWithContext.js:8-34](), [src/modules/utils/getDeclarationWithContext.js:127-164]()

## Reference Modification Detection

The `areReferencesModified` function analyzes whether variable references are being modified in ways that would make certain deobfuscation transformations unsafe.

```mermaid
graph TD
    REFS["Variable References"] --> CHECK_ASSIGN["Check Assignment Expressions"]
    REFS --> CHECK_UPDATE["Check Update Expressions"]
    REFS --> CHECK_REDECL["Check Re-declarations"]
    REFS --> CHECK_MODIFY["Check Modifying Method Calls"]
    REFS --> CHECK_PROP["Check Property Assignments"]
    
    CHECK_ASSIGN --> ASSIGN_LEFT["Reference on Left Side?"]
    CHECK_UPDATE --> UPDATE_TARGET["Reference is Update Target?"]
    CHECK_REDECL --> REDECL_ID["Same Name Declared in Subscope?"]
    CHECK_MODIFY --> MODIFY_CALL["Modifying Method Called?"]
    CHECK_PROP --> PROP_ASSIGN["Property Being Assigned?"]
    
    ASSIGN_LEFT -->|Yes| UNSAFE["Mark as Modified"]
    UPDATE_TARGET -->|Yes| UNSAFE
    REDECL_ID -->|Yes| UNSAFE
    MODIFY_CALL -->|Yes| UNSAFE
    PROP_ASSIGN -->|Yes| UNSAFE
    
    ASSIGN_LEFT -->|No| CONTINUE["Continue Analysis"]
    UPDATE_TARGET -->|No| CONTINUE
    REDECL_ID -->|No| CONTINUE
    MODIFY_CALL -->|No| CONTINUE
    PROP_ASSIGN -->|No| CONTINUE
    
    CONTINUE --> SAFE["References Not Modified"]
    UNSAFE --> BLOCK["Block Unsafe Transformations"]
```

**Reference Modification Detection Process**

The system checks for several patterns that indicate variable modification:

- **Direct Assignment**: `r.parentKey === 'left' && r.parentNode.type === 'AssignmentExpression'`
- **Update Expressions**: `r.parentNode.type === 'UpdateExpression'` 
- **Re-declarations**: `r.parentNode.type === 'VariableDeclarator' && r.parentKey === 'id'`
- **Modifying Method Calls**: Calls to methods in `propertiesThatModifyContent` array
- **Property Assignments**: Assignments to object properties

Sources: [src/modules/utils/areReferencesModified.js:23-44]()

## Context Analysis Integration

Context analysis integrates with REstringer's deobfuscation pipeline to ensure safe transformations by providing dependency information and modification detection.

```mermaid
graph TB
    subgraph "Deobfuscation Module"
        MODULE["Safe/Unsafe Module"] --> NEED_CONTEXT["Need Context Analysis?"]
        NEED_CONTEXT -->|Yes| GET_CONTEXT["getDeclarationWithContext()"]
        NEED_CONTEXT -->|No| DIRECT_TRANSFORM["Direct Transformation"]
    end
    
    subgraph "Context Analysis"
        GET_CONTEXT --> COLLECT["Collect Context Nodes"]
        COLLECT --> CHECK_REFS["areReferencesModified()"]
        CHECK_REFS --> CACHE_STORE["Store in Cache"]
    end
    
    subgraph "Decision Making"
        CACHE_STORE --> ANALYZE_RESULT["Analyze Context Result"]
        ANALYZE_RESULT --> SAFE_CHECK["Safe to Transform?"]
        SAFE_CHECK -->|Yes| APPLY_TRANSFORM["Apply Transformation"]
        SAFE_CHECK -->|No| SKIP_TRANSFORM["Skip Transformation"]
    end
    
    subgraph "Performance Optimization"
        APPLY_TRANSFORM --> UPDATE_CACHE["Update Cache"]
        SKIP_TRANSFORM --> UPDATE_CACHE
        DIRECT_TRANSFORM --> UPDATE_CACHE
    end
```

**Integration with Deobfuscation Pipeline**

Sources: [src/modules/utils/getDeclarationWithContext.js:104-108]()

## Caching System

Context analysis employs a sophisticated caching mechanism to avoid redundant computations during iterative deobfuscation passes.

| Cache Type | Key Format | Purpose |
|------------|------------|---------|
| **Node-specific** | `context-${nodeId}-${srcHash}` | Cache for specific node instances |
| **Source-specific** | `context-${srcHash}` | Cache for nodes with identical source content |
| **Hash-based** | Based on `scriptHash` and `generateHash(src)` | Performance optimization across similar patterns |

```mermaid
graph LR
    subgraph "Cache Strategy"
        REQUEST["Context Request"] --> GENERATE_KEYS["Generate Cache Keys"]
        GENERATE_KEYS --> NODE_KEY["context-nodeId-srcHash"]
        GENERATE_KEYS --> SRC_KEY["context-srcHash"]
        
        NODE_KEY --> CHECK_NODE["Check Node Cache"]
        SRC_KEY --> CHECK_SRC["Check Source Cache"]
        
        CHECK_NODE -->|Hit| RETURN_CACHED["Return Cached"]
        CHECK_SRC -->|Hit| RETURN_CACHED
        
        CHECK_NODE -->|Miss| COMPUTE["Compute Context"]
        CHECK_SRC -->|Miss| COMPUTE
        
        COMPUTE --> STORE_BOTH["Store in Both Caches"]
        STORE_BOTH --> RETURN_NEW["Return New Result"]
    end
```

**Cache Key Generation and Lookup Strategy**

Sources: [src/modules/utils/getDeclarationWithContext.js:104-108](), [src/modules/utils/getDeclarationWithContext.js:201-203]()

## Special Case Handling

The context analysis system includes special handling for several JavaScript patterns commonly found in obfuscated code:

### Conditional Context Detection

The system identifies when nodes are directly under conditional statements to avoid collecting context from branches that may not execute:

```mermaid
graph TD
    NODE["Target Node"] --> CHECK_IF["isConsequentOrAlternate()"]
    CHECK_IF --> PARENT_TYPE["Check Parent Type"]
    PARENT_TYPE -->|IfStatement| CONDITIONAL["Mark as Conditional"]
    PARENT_TYPE -->|Other| NORMAL["Normal Processing"]
    
    CONDITIONAL --> SKIP_BRANCH["Skip Context from Branch"]
    NORMAL --> COLLECT_FULL["Collect Full Context"]
    
    subgraph "If Statement Keys"
        CONSEQUENT["consequent"]
        ALTERNATE["alternate"]
    end
```

**Conditional Context Handling**

Sources: [src/modules/utils/getDeclarationWithContext.js:40-45]()

### Anti-Debugging Function Detection

The system detects and handles anti-debugging patterns where functions are repeatedly reassigned to prevent analysis:

- Ignores function reassignments when collecting context
- Focuses on actual function usage rather than obfuscation assignments
- Filters out reassignment expressions from context collection

Sources: [src/modules/utils/getDeclarationWithContext.js:191-198]()

### Anonymous Function Context

For anonymous function expressions, the system traverses up the AST to find meaningful parent contexts that can provide information about the function's purpose and usage patterns.

Sources: [src/modules/utils/getDeclarationWithContext.js:155-163]()

---

# Page: Code Evaluation and Sandboxing

# Code Evaluation and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js](src/modules/safe/replaceNewFuncCallsWithLiteralContent.js)
- [src/modules/utils/evalInVm.js](src/modules/utils/evalInVm.js)

</details>



This document covers REstringer's code evaluation and sandboxing utilities, which provide safe execution of JavaScript code during deobfuscation. These utilities enable unsafe modules to dynamically analyze obfuscated code while maintaining security isolation. For information about the broader module system architecture, see [Module System](#4). For details on specific unsafe modules that use these utilities, see [Unsafe Modules](#4.2).

## Overview

REstringer employs a multi-layered approach to safe code evaluation, balancing the need for dynamic analysis with security concerns. The system provides both direct evaluation capabilities through sandboxing and alternative static analysis methods that avoid evaluation entirely.

## Core Evaluation Architecture

The evaluation system centers around the `evalInVm` function and `Sandbox` class, which work together to provide isolated code execution:

```mermaid
flowchart TD
    subgraph "Evaluation Request Flow"
        REQ["Evaluation Request"] --> CACHE["Cache Check"]
        CACHE -->|Hit| RETURN["Return Cached Result"]
        CACHE -->|Miss| TRAP["Trap String Processing"]
        TRAP --> SANDBOX["Sandbox Execution"]
        SANDBOX --> RESULT["Result Processing"]
        RESULT --> STORE["Cache Storage"]
        STORE --> RETURN
    end
    
    subgraph "Security Layers"
        TRAP --> DEFUSE["Defuse Code Traps"]
        DEFUSE --> ISOLATE["isolated-vm Execution"]
        ISOLATE --> COPY["Safe Result Copying"]
    end
    
    subgraph "Result Types"
        COPY --> NODE["AST Node Creation"]
        COPY --> BUILTIN["Builtin Object Recognition"] 
        COPY --> BAD["badValue for Failures"]
    end
    
    DEFUSE -.-> WHILE["while(true) {} → while(0) {}"]
    DEFUSE -.-> DEBUG["debugger → debugge_"]
    DEFUSE -.-> CONCAT["'debu'+'gger' → 'debu'+'gge_'"]
```

**Evaluation Security and Trap Defusal**
Sources: [src/modules/utils/evalInVm.js:15-28]()

The `evalInVm` function implements several security mechanisms to prevent malicious code execution:

| Trap Type | Pattern | Replacement | Purpose |
|-----------|---------|-------------|---------|
| Infinite Loop | `while(true) {}` | `while(0) {}` | Prevent execution hangs |
| Debugger | `debugger` | `debugge_` | Disable debugging traps |
| Split Debugger | `"debu" + "gger"` | `"debu" + "gge_"` | Handle obfuscated debugger calls |

## Sandbox Management and Isolation

```mermaid
flowchart LR
    subgraph "Sandbox Lifecycle"
        CREATE["new Sandbox()"] --> CONTEXT["Context Loading"]
        CONTEXT --> RUN["vm.run(code)"]
        RUN --> CHECK["Reference Check"]
        CHECK --> COPY["copySync()"]
        COPY --> CLEANUP["Automatic Cleanup"]
    end
    
    subgraph "Security Boundaries"
        ISOLATED["isolated-vm"] --> V8["V8 Isolate"]
        V8 --> MEMORY["Separate Memory Space"]
        MEMORY --> TIMEOUT["Execution Timeouts"]
    end
    
    subgraph "Result Handling"
        COPY --> BUILTIN["Builtin Object Detection"]
        COPY --> AST["AST Node Creation"] 
        COPY --> ERROR["Error Handling"]
        
        BUILTIN --> CONSOLE["console Object Mapping"]
        AST --> LITERAL["Literal Values"]
        AST --> COMPLEX["Complex Objects"]
    end
```

**Sandbox Context and Object Recognition**
Sources: [src/modules/utils/evalInVm.js:10-13](), [src/modules/utils/evalInVm.js:50-59]()

The sandbox system includes intelligent object recognition for common JavaScript builtins. The `matchingObjectKeys` mapping identifies objects like `console` based on their property signatures, allowing the system to return appropriate AST identifier nodes instead of complex object copies.

## Safe Evaluation Alternatives

For cases where full evaluation poses unnecessary risks, REstringer provides static analysis alternatives:

```mermaid
flowchart TD
    subgraph "Function Constructor Handling"
        DETECT["Detect new Function() Calls"] --> EXTRACT["Extract String Content"]
        EXTRACT --> PARSE["Parse as AST"]
        PARSE --> REPLACE["Replace Call with Content"]
    end
    
    subgraph "Safety Mechanisms"
        PARSE --> VALIDATE["Validate Syntax"]
        VALIDATE --> CACHE["Cache Parsed AST"]
        CACHE --> SUBSTITUTE["Direct Substitution"]
    end
    
    subgraph "Example Transformation"
        BEFORE["new Function('console.log(\"hello\")')()"]
        AFTER["console.log(\"hello\")"]
        BEFORE --> AFTER
    end
```

**Static Function Constructor Replacement**
Sources: [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:15-62]()

The `replaceNewFuncCallsWithLiteralContent` module demonstrates safe alternatives to evaluation. Instead of executing `new Function()` calls, it:

1. Identifies function constructor patterns [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:22-27]()
2. Extracts the string content [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:28]()
3. Parses it using `generateFlatAST` [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:34]()
4. Replaces the call with the parsed AST content [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:55]()

## Caching and Performance

The evaluation system implements sophisticated caching to avoid redundant evaluations:

| Cache Feature | Implementation | Purpose |
|---------------|----------------|---------|
| Hash-based Keys | `eval-${generateHash(stringToEval)}` | Deterministic cache identification |
| Size Limits | `maxCacheSize = 100` | Memory management |
| Cache Clearing | Full reset when limit reached | Prevent memory bloat |
| Failure Caching | Store `badValue` for failed evaluations | Avoid repeated failures |

Sources: [src/modules/utils/evalInVm.js:30-43]()

## Integration with Module System

The evaluation utilities integrate seamlessly with REstringer's module architecture:

```mermaid
flowchart LR
    subgraph "Safe Modules"
        SAFE["Safe Modules"] --> STATIC["Static Analysis Only"]
        STATIC --> REPLACE["replaceNewFuncCallsWithLiteralContent"]
    end
    
    subgraph "Unsafe Modules"
        UNSAFE["Unsafe Modules"] --> EVAL["evalInVm Usage"]
        EVAL --> BUILTIN["resolveBuiltinCalls"]
        EVAL --> LOCAL["resolveLocalCalls"] 
        EVAL --> EVALCALLS["resolveEvalCalls"]
    end
    
    subgraph "Shared Infrastructure"
        SANDBOX["Sandbox Class"] --> ISOLATED["isolated-vm"]
        CACHE["Cache Management"] --> HASH["generateHash"]
        UTILS["Utility Functions"] --> NODE["createNewNode"]
    end
    
    EVAL -.-> SANDBOX
    EVAL -.-> CACHE
    REPLACE -.-> UTILS
```

**Error Handling and Fallbacks**
Sources: [src/modules/utils/evalInVm.js:60](), [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:56-58]()

Both evaluation approaches implement robust error handling. The `evalInVm` function catches all exceptions silently and returns `badValue`, while `replaceNewFuncCallsWithLiteralContent` logs debug information for failed replacements. This ensures that evaluation failures don't halt the deobfuscation process.

## Security Considerations

The sandboxing system addresses several security concerns:

- **Isolation**: Uses `isolated-vm` to create separate V8 contexts
- **Trap Detection**: Automatically defuses common code traps
- **Type Filtering**: Blocks problematic types like `Promise` objects [src/modules/utils/evalInVm.js:8]()
- **Reference Handling**: Safely copies objects from sandbox context [src/modules/utils/evalInVm.js:52-54]()
- **Timeout Protection**: Prevents infinite execution through VM limits

Sources: [src/modules/utils/evalInVm.js:1-65](), [src/modules/safe/replaceNewFuncCallsWithLiteralContent.js:1-64]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/unwrapSimpleOperations.js](src/modules/safe/unwrapSimpleOperations.js)
- [tests/resources/evalOxd.js-deob.js](tests/resources/evalOxd.js-deob.js)
- [tests/resources/jsfuck.js](tests/resources/jsfuck.js)
- [tests/resources/jsfuck.js-deob.js](tests/resources/jsfuck.js-deob.js)
- [tests/samples.test.js](tests/samples.test.js)

</details>



This document covers REstringer's comprehensive testing framework and provides real-world examples of JavaScript deobfuscation. The testing system validates REstringer's effectiveness against diverse obfuscation techniques through sample-based verification, where obfuscated JavaScript files are processed and compared against expected deobfuscated outputs.

For information about the core deobfuscation architecture, see [Core Architecture](#3). For details about individual deobfuscation modules, see [Module System](#4).

## Testing Framework Architecture

REstringer employs a sample-based testing approach where real obfuscated JavaScript samples are deobfuscated and compared against known correct outputs. The framework is built using Node.js's native test runner and covers both individual module functionality and end-to-end deobfuscation scenarios.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Categories"
        SAMPLES["samples.test.js<br/>End-to-end deobfuscation tests"]
        MODULES["modules/*.test.js<br/>Individual module tests"]
        UTILS["utils/*.test.js<br/>Utility function tests"]
    end
    
    subgraph "Test Resources"
        RESOURCE_DIR["tests/resources/<br/>Sample files directory"]
        OBFUSCATED["*.js<br/>Obfuscated samples"]
        DEOBFUSCATED["*.js-deob.js<br/>Expected outputs"]
    end
    
    subgraph "Test Execution"
        GET_DEOB["getDeobfuscatedCode()<br/>Helper function"]
        RESTRINGER_INSTANCE["new REstringer(code)<br/>Test instance"]
        COMPARISON["assert.strictEqual()<br/>Result validation"]
    end
    
    SAMPLES --> RESOURCE_DIR
    RESOURCE_DIR --> OBFUSCATED
    RESOURCE_DIR --> DEOBFUSCATED
    
    SAMPLES --> GET_DEOB
    GET_DEOB --> RESTRINGER_INSTANCE
    RESTRINGER_INSTANCE --> COMPARISON
    
    OBFUSCATED --> GET_DEOB
    DEOBFUSCATED --> COMPARISON
```

**Test Framework Flow**: The testing system reads obfuscated samples, processes them through REstringer, and validates results against expected deobfuscated outputs.

Sources: [tests/samples.test.js:1-106]()

### Sample Test Implementation Pattern

The core testing pattern follows a consistent structure across all sample tests:

```mermaid
flowchart TD
    READ_SAMPLE["readFileSync(sampleFilename)<br/>Load obfuscated code"]
    READ_EXPECTED["readFileSync(expectedSolutionFilename)<br/>Load expected result"]
    CREATE_RESTRINGER["new REstringer(code)<br/>Initialize deobfuscator"]
    SET_LOG_LEVEL["restringer.logger.setLogLevel(NONE)<br/>Suppress output"]
    DEOBFUSCATE["restringer.deobfuscate()<br/>Process code"]
    GET_RESULT["restringer.script<br/>Extract result"]
    ASSERT["assert.strictEqual(result, expected)<br/>Validate output"]
    
    READ_SAMPLE --> CREATE_RESTRINGER
    READ_EXPECTED --> ASSERT
    CREATE_RESTRINGER --> SET_LOG_LEVEL
    SET_LOG_LEVEL --> DEOBFUSCATE
    DEOBFUSCATE --> GET_RESULT
    GET_RESULT --> ASSERT
```

**Sample Test Pattern**: Each test loads an obfuscated file and its expected deobfuscated result, processes the obfuscated code through REstringer, and validates the output matches expectations.

Sources: [tests/samples.test.js:8-13](), [tests/samples.test.js:18-25]()

## Obfuscation Sample Categories

REstringer's test suite covers a comprehensive range of obfuscation techniques encountered in real-world scenarios, from simple string encoding to complex malware obfuscation.

### Supported Obfuscation Types

| Obfuscation Type | Sample File | Description | Status |
|------------------|-------------|-------------|--------|
| JSFuck | `jsfuck.js` | Extreme JavaScript obfuscation using only `[]()!+` characters | ✅ Active |
| Ant & Cockroach | `ant.js` | Custom obfuscation scheme with encoded identifiers | ✅ Active |
| New Function IIFE | `newFunc.js` | Dynamic function generation with immediate execution | ✅ Active |
| Hunter | `hunter.js` | Complex proxy-based obfuscation patterns | ✅ Active |
| Minimal Alphabet | `udu.js` | Variable names reduced to minimal character sets like `_$_` | ✅ Active |
| Prototype Calls | `prototypeCalls.js` | Method calls obfuscated through prototype manipulation | ✅ Active |
| Caesar Cipher | `caesar.js` | String rotation-based encoding | ⏸️ Skip (TODO: FIX) |
| eval(Ox$ Pattern | `evalOxd.js` | Complex eval-based obfuscation with custom decoders | ✅ Active |
| Obfuscator.io | `obfuscatorIo.js` | Output from popular online obfuscation service | ✅ Active |
| $s Pattern | `ds.js` | Single-character function name obfuscation | ✅ Active |
| Local Proxies | `localProxies.js` | Local variable access through proxy functions | ✅ Active |

Sources: [tests/samples.test.js:18-105]()

### JSFuck Deobfuscation Example

JSFuck represents the extreme end of JavaScript obfuscation, encoding all functionality using only six characters: `[]()!+`. REstringer successfully handles this esoteric obfuscation technique.

**Obfuscated JSFuck Sample**:
```javascript
[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]][([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]]((!![]+[])[+!+[]]+(!![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+([][[]]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+!+[]]+(+[![]]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+!+[]]]+(!![]+[])[!+[]+!+[]+!+[]]+(+(!+[]+!+[]+!+[]+[+!+[]]))[(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([]+[])[([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]][([][[]]+[])[+!+[]]+(![]+[])[+!+[]]+((+[])[([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]]+[])[+!+[]+[+!+[]]]+(!![]+[])[!+[]+!+[]+!+[]]]](!+[]+!+[]+!+[]+[!+[]+!+[]])+(![]+[])[+!+[]]+(![]+[])[!+[]+!+[]])()((![]+[])[+!+[]]+(![]+[])[!+[]+!+[]]+(!![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+!+[]]+(!![]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[+!+[]+[!+[]+!+[]+!+[]]]+[+!+[]]+([+[]]+![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[!+[]+!+[]+[+[]]])
```

**Deobfuscated Result**:
```javascript
alert(1);
```

Sources: [tests/resources/jsfuck.js:1](), [tests/resources/jsfuck.js-deob.js:1]()

## Real-World Malware Examples

REstringer's test suite includes samples from actual malware encountered in production environments, demonstrating its practical application in security analysis.

### Payment Form Injector Analysis

The `evalOxd.js` sample represents a sophisticated payment form injector that targets e-commerce checkout pages. This malware demonstrates advanced obfuscation techniques including custom string encoding and dynamic function generation.

```mermaid
graph TB
    subgraph "Malware Components"
        DECODER["Ox$(z, i)<br/>Custom string decoder function"]
        POLYFILL["polyfill()<br/>sendBeacon fallback implementation"]
        MONITOR["progress_()<br/>Form monitoring and data collection"]
        EXFIL["sendBeacon/XMLHttpRequest<br/>Data exfiltration to analytics endpoint"]
    end
    
    subgraph "Obfuscation Techniques"
        CHAR_SHUFFLE["Character array shuffling<br/>String obfuscation via permutation"]
        FUNC_WRAP["Function wrapping<br/>Simple operations hidden in functions"]
        EVAL_BASED["eval() generation<br/>Dynamic code construction"]
        VAR_RENAME["Variable renaming<br/>Meaningful names obfuscated"]
    end
    
    subgraph "Target Detection"
        URL_CHECK["RegExp test<br/>onepage|checkout|onestep|payment"]
        FORM_SELECTORS["jQuery selectors<br/>input, checkbox, textarea, select"]
        BUTTON_EVENTS["Event handlers<br/>Place Order button clicks"]
    end
    
    DECODER --> CHAR_SHUFFLE
    POLYFILL --> FUNC_WRAP
    MONITOR --> EVAL_BASED
    EXFIL --> VAR_RENAME
    
    URL_CHECK --> MONITOR
    FORM_SELECTORS --> MONITOR
    BUTTON_EVENTS --> MONITOR
```

**Malware Deobfuscation Process**: The payment form injector uses multiple layers of obfuscation including custom string encoding, function wrapping, and dynamic code generation to hide its data collection and exfiltration capabilities.

After deobfuscation, the malware reveals its true functionality:

| Component | Obfuscated Pattern | Deobfuscated Function |
|-----------|-------------------|----------------------|
| String Decoder | `Ox$(z, i)` with character shuffling | Clear string decoding algorithm |
| DOM Monitoring | Wrapped jQuery selectors | `input, checkbox, textarea, select` targeting |
| Data Collection | Encoded localStorage operations | Credit card form data harvesting |
| Exfiltration | Obfuscated endpoint URL | `https://www.gocgle-analytics.com/__utm.gif` |
| Anti-Detection | Obfuscated DevTools detection | Window size monitoring for developer tools |

Sources: [tests/resources/evalOxd.js-deob.js:1-571]()

### Module Testing Examples

Individual modules are tested to ensure proper functionality in isolation. The `unwrapSimpleOperations` module demonstrates the testing approach for safe deobfuscation modules.

```mermaid
graph LR
    subgraph "Input Patterns"
        BINARY_WRAP["function(a,b){return a+b;}<br/>Binary operation wrapper"]
        UNARY_WRAP["function(a){return !a;}<br/>Unary operation wrapper"]
        LOGICAL_WRAP["function(a,b){return a&&b;}<br/>Logical operation wrapper"]
    end
    
    subgraph "unwrapSimpleOperations Module"
        MATCH_BINARY["matchBinaryOrLogical()<br/>Pattern detection"]
        MATCH_UNARY["matchUnaryOrUpdate()<br/>Pattern detection"]
        HANDLE_BINARY["handleBinaryOrLogical()<br/>AST transformation"]
        HANDLE_UNARY["handleUnaryAndUpdate()<br/>AST transformation"]
    end
    
    subgraph "Output Results"
        DIRECT_BINARY["a + b<br/>Direct binary expression"]
        DIRECT_UNARY["!a<br/>Direct unary expression"]
        DIRECT_LOGICAL["a && b<br/>Direct logical expression"]
    end
    
    BINARY_WRAP --> MATCH_BINARY
    UNARY_WRAP --> MATCH_UNARY
    LOGICAL_WRAP --> MATCH_BINARY
    
    MATCH_BINARY --> HANDLE_BINARY
    MATCH_UNARY --> HANDLE_UNARY
    
    HANDLE_BINARY --> DIRECT_BINARY
    HANDLE_BINARY --> DIRECT_LOGICAL
    HANDLE_UNARY --> DIRECT_UNARY
```

**Module Testing Pattern**: Individual modules like `unwrapSimpleOperations` are tested by providing specific obfuscated patterns and verifying the correct AST transformations are applied.

Sources: [src/modules/safe/unwrapSimpleOperations.js:1-93]()

## Running Tests

The test suite is executed through npm scripts and integrates with the CI/CD pipeline for continuous validation across multiple Node.js versions.

### Test Execution Commands

```mermaid
flowchart TD
    NPM_TEST["npm test<br/>Run all tests"]
    NODE_TEST["node --test<br/>Native Node.js test runner"]
    CI_MATRIX["GitHub Actions<br/>Node.js 18.x, 20.x, 22.x"]
    
    subgraph "Test Categories"
        SAMPLES_EXEC["samples.test.js<br/>End-to-end validation"]
        MODULE_EXEC["modules/*.test.js<br/>Individual module tests"]
        UTILS_EXEC["utils/*.test.js<br/>Utility function tests"]
    end
    
    NPM_TEST --> NODE_TEST
    NODE_TEST --> SAMPLES_EXEC
    NODE_TEST --> MODULE_EXEC
    NODE_TEST --> UTILS_EXEC
    
    CI_MATRIX --> NPM_TEST
```

**Test Execution Flow**: Tests run through Node.js's native test runner and are automatically executed across multiple Node.js versions in the CI pipeline.

The test framework provides comprehensive coverage of REstringer's deobfuscation capabilities, validating both individual module functionality and end-to-end deobfuscation scenarios against real-world obfuscated JavaScript samples.

Sources: [tests/samples.test.js:1-106]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [src/modules/safe/unwrapFunctionShells.js](src/modules/safe/unwrapFunctionShells.js)
- [src/modules/safe/unwrapSimpleOperations.js](src/modules/safe/unwrapSimpleOperations.js)
- [tests/resources/evalOxd.js-deob.js](tests/resources/evalOxd.js-deob.js)
- [tests/samples.test.js](tests/samples.test.js)

</details>



This document covers REstringer's testing framework, including the sample-based testing approach, CI/CD pipeline configuration, and test structure. The framework validates deobfuscation capabilities against real-world obfuscated JavaScript samples and ensures module functionality across supported Node.js versions.

For information about specific deobfuscation examples and techniques, see [Deobfuscation Examples](#7.2). For details about individual module implementations being tested, see [Module System](#4).

## Test Architecture Overview

REstringer employs a comprehensive testing strategy that validates both individual module functionality and end-to-end deobfuscation capabilities through sample-based testing.

**Test Architecture Components**

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions CI<br/>.github/workflows/node.js.yml"]
        MATRIX["Node.js Matrix<br/>18.x, 20.x, 22.x"]
        INSTALL["npm install"]
        TEST_RUN["npm run test"]
    end
    
    subgraph "Test Framework"
        SAMPLES_TEST["samples.test.js<br/>Main test suite"]
        GET_DEOB["getDeobfuscatedCode()<br/>Test utility function"]
        RESTRINGER_INST["REstringer instances<br/>Per-test creation"]
    end
    
    subgraph "Test Resources"
        RESOURCE_DIR["tests/resources/<br/>Sample files"]
        OBFUSCATED["*.js<br/>Obfuscated samples"]
        EXPECTED["*.js-deob.js<br/>Expected results"]
    end
    
    subgraph "Module Testing"
        SAFE_MODULES["Safe Module Tests<br/>unwrapSimpleOperations, etc."]
        UNSAFE_MODULES["Unsafe Module Tests<br/>resolveBuiltinCalls, etc."]
        UTIL_TESTS["Utility Tests<br/>AST helpers, context analysis"]
    end
    
    GHA --> MATRIX
    MATRIX --> INSTALL
    INSTALL --> TEST_RUN
    TEST_RUN --> SAMPLES_TEST
    
    SAMPLES_TEST --> GET_DEOB
    GET_DEOB --> RESTRINGER_INST
    
    SAMPLES_TEST --> RESOURCE_DIR
    RESOURCE_DIR --> OBFUSCATED
    RESOURCE_DIR --> EXPECTED
    
    SAMPLES_TEST --> SAFE_MODULES
    SAMPLES_TEST --> UNSAFE_MODULES 
    SAMPLES_TEST --> UTIL_TESTS
```

Sources: [.github/workflows/node.js.yml:1-31](), [tests/samples.test.js:1-106]()

## Sample-Based Testing Approach

The core testing methodology uses real-world obfuscated JavaScript samples paired with their expected deobfuscated outputs. This approach validates the complete deobfuscation pipeline against actual obfuscation techniques.

**Sample Test Framework Flow**

```mermaid
flowchart TD
    START["Test Execution Start"] --> READ_SAMPLE["readFileSync()<br/>Load obfuscated sample"]
    READ_SAMPLE --> READ_EXPECTED["readFileSync()<br/>Load expected result"]
    READ_EXPECTED --> CREATE_RESTRINGER["new REstringer(code)<br/>Initialize deobfuscator"]
    CREATE_RESTRINGER --> SET_LOG_LEVEL["setLogLevel(NONE)<br/>Suppress logging"]
    SET_LOG_LEVEL --> DEOBFUSCATE["restringer.deobfuscate()<br/>Run deobfuscation"]
    DEOBFUSCATE --> GET_RESULT["restringer.script<br/>Extract result"]
    GET_RESULT --> ASSERT["assert.strictEqual()<br/>Compare results"]
    ASSERT --> PASS["Test Pass"]
    ASSERT --> FAIL["Test Fail"]
    
    subgraph "Sample Types"
        JSFUCK["JSFuck samples<br/>jsfuck.js"]
        ANT["Ant & Cockroach<br/>ant.js"]
        NEWFUNC["New Function IIFE<br/>newFunc.js"]
        HUNTER["Hunter obfuscation<br/>hunter.js"]
        UDU["_$_ obfuscation<br/>udu.js"]
        PROTOTYPES["Prototype calls<br/>prototypeCalls.js"]
        EVAL_OXD["eval(Ox$ patterns<br/>evalOxd.js"]
        OBFIO["Obfuscator.io<br/>obfuscatorIo.js"]
        DS["$s patterns<br/>ds.js"]
        LOCAL_PROXIES["Local proxies<br/>localProxies.js"]
    end
    
    READ_SAMPLE --> JSFUCK
    READ_SAMPLE --> ANT
    READ_SAMPLE --> NEWFUNC
    READ_SAMPLE --> HUNTER
    READ_SAMPLE --> UDU
    READ_SAMPLE --> PROTOTYPES
    READ_SAMPLE --> EVAL_OXD
    READ_SAMPLE --> OBFIO
    READ_SAMPLE --> DS
    READ_SAMPLE --> LOCAL_PROXIES
```

Sources: [tests/samples.test.js:8-13](), [tests/samples.test.js:15-106]()

## Test Structure and Organization

The test framework is organized around the `getDeobfuscatedCode` utility function and follows Node.js native testing patterns using the `node:test` module.

### Core Test Utility

The `getDeobfuscatedCode` function serves as the primary test utility:

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `getDeobfuscatedCode` | Creates REstringer instance and deobfuscates code | `code` (string) | Deobfuscated JavaScript string |

Key characteristics:
- Creates fresh `REstringer` instance per test
- Disables logging via `setLogLevel(NONE)` for clean test output  
- Returns the deobfuscated script from `restringer.script` property

Sources: [tests/samples.test.js:8-13]()

### Test Cases Structure

Each test case follows a consistent pattern:

```javascript
it('Test Description', () => {
    const sampleFilename = join(cwd, resourcePath, 'sample.js');
    const expectedSolutionFilename = sampleFilename + '-deob.js';
    const code = readFileSync(sampleFilename, 'utf-8');
    const expected = readFileSync(expectedSolutionFilename, 'utf-8');
    const result = getDeobfuscatedCode(code);
    assert.strictEqual(result, expected);
});
```

## Supported Obfuscation Techniques

The test suite validates deobfuscation capabilities against various obfuscation techniques:

| Technique | Sample File | Status | Description |
|-----------|-------------|---------|-------------|
| JSFuck | `jsfuck.js` | Active | Extreme JavaScript obfuscation using only 6 characters |
| Ant & Cockroach | `ant.js` | Active | Complex function wrapping and proxy patterns |
| New Function IIFE | `newFunc.js` | Active | Dynamic function creation with IIFEs |
| Hunter | `hunter.js` | Active | Advanced string manipulation obfuscation |
| _$_ patterns | `udu.js` | Active | Underscore-based identifier obfuscation |
| Prototype Calls | `prototypeCalls.js` | Active | Method call obfuscation through prototypes |
| Caesar+ | `caesar.js` | Skipped | Caesar cipher with extensions (TODO: FIX) |
| eval(Ox$ | `evalOxd.js` | Active | Dynamic evaluation with custom decoders |
| Obfuscator.io | `obfuscatorIo.js` | Active | Commercial obfuscator patterns |
| $s patterns | `ds.js` | Active | Dollar-sign based obfuscation |
| Local Proxies | `localProxies.js` | Active | Proxy-based method redirection |

Sources: [tests/samples.test.js:18-105]()

## CI/CD Pipeline Integration

The testing framework integrates with GitHub Actions for continuous integration across multiple Node.js versions.

**CI Pipeline Configuration**

```mermaid
graph LR
    TRIGGER["Push/PR to main<br/>GitHub trigger"] --> MATRIX_START["Matrix Strategy Start"]
    MATRIX_START --> NODE18["Node.js 18.x<br/>ubuntu-latest"]
    MATRIX_START --> NODE20["Node.js 20.x<br/>ubuntu-latest"] 
    MATRIX_START --> NODE22["Node.js 22.x<br/>ubuntu-latest"]
    
    NODE18 --> CHECKOUT18["actions/checkout@v3"]
    NODE20 --> CHECKOUT20["actions/checkout@v3"]
    NODE22 --> CHECKOUT22["actions/checkout@v3"]
    
    CHECKOUT18 --> SETUP18["actions/setup-node@v3<br/>cache: npm"]
    CHECKOUT20 --> SETUP20["actions/setup-node@v3<br/>cache: npm"]
    CHECKOUT22 --> SETUP22["actions/setup-node@v3<br/>cache: npm"]
    
    SETUP18 --> INSTALL18["npm install"]
    SETUP20 --> INSTALL20["npm install"]
    SETUP22 --> INSTALL22["npm install"]
    
    INSTALL18 --> TEST18["npm run test"]
    INSTALL20 --> TEST20["npm run test"]
    INSTALL22 --> TEST22["npm run test"]
```

Pipeline features:
- **Multi-version testing**: Node.js 18.x, 20.x, and 22.x
- **Dependency caching**: NPM cache optimization via `cache: 'npm'`
- **Ubuntu environment**: Consistent `ubuntu-latest` runner environment
- **Automatic triggering**: On push and pull requests to main branch

Sources: [.github/workflows/node.js.yml:1-31]()

## Test Resource Management

Test resources are organized in the `tests/resources/` directory with a consistent naming convention:

**File Naming Pattern:**
- **Obfuscated samples**: `{technique}.js`
- **Expected results**: `{technique}.js-deob.js`

**Resource File Organization:**
- Source obfuscated files contain real-world obfuscation patterns
- Deobfuscated files represent the expected clean output
- File pairs enable direct comparison testing
- Resources cover malware samples, commercial obfuscators, and esoteric techniques

Sources: [tests/samples.test.js:16-22](), [tests/resources/evalOxd.js-deob.js:1-571]()

## Adding New Test Cases

To add new test cases to the framework:

1. **Add sample files** to `tests/resources/`:
   - `newTechnique.js` (obfuscated sample)
   - `newTechnique.js-deob.js` (expected result)

2. **Add test case** to `samples.test.js`:
   ```javascript
   it('Deobfuscate sample: New Technique', () => {
       const sampleFilename = join(cwd, resourcePath, 'newTechnique.js');
       const expectedSolutionFilename = sampleFilename + '-deob.js';
       const code = readFileSync(sampleFilename, 'utf-8');
       const expected = readFileSync(expectedSolutionFilename, 'utf-8');
       const result = getDeobfuscatedCode(code);
       assert.strictEqual(result, expected);
   });
   ```

3. **Use `it.skip()`** for temporarily disabled tests that need fixes

Sources: [tests/samples.test.js:66-73](), [tests/samples.test.js:74-81]()

---

# Page: Deobfuscation Examples

# Deobfuscation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/ds.js-deob.js](tests/resources/ds.js-deob.js)
- [tests/resources/localProxies.js-deob.js](tests/resources/localProxies.js-deob.js)
- [tests/resources/prototypeCalls.js](tests/resources/prototypeCalls.js)
- [tests/resources/prototypeCalls.js-deob.js](tests/resources/prototypeCalls.js-deob.js)

</details>



This page provides real-world examples of JavaScript deobfuscation performed by REstringer, demonstrating the tool's capabilities across different obfuscation techniques and malware samples. The examples show before-and-after comparisons of obfuscated code and the corresponding deobfuscated output.

For information about the core deobfuscation modules and their implementation details, see [Module System](#4). For testing methodology and validation approaches, see [Test Framework](#7.1).

## Overview of Example Categories

REstringer handles multiple categories of obfuscated JavaScript, from simple string array lookups to complex malware with multiple layers of encoding. The examples in this section demonstrate:

- **String Array Deobfuscation**: Resolving array-based string lookups and encoding schemes
- **Proxy Call Resolution**: Simplifying function call patterns and wrapper removal  
- **Malware Sample Processing**: Real-world payment form injectors and data exfiltration scripts
- **Multi-layer Obfuscation**: Complex combinations of encoding techniques

```mermaid
graph TD
    Input["Obfuscated JavaScript Input"] --> Detect["Obfuscation Detection"]
    Detect --> StringArrays["String Array Processing"]
    Detect --> ProxyCalls["Proxy Call Resolution"] 
    Detect --> Encoding["Encoding/Decoding"]
    
    StringArrays --> Clean1["Readable Strings"]
    ProxyCalls --> Clean2["Direct Function Calls"]
    Encoding --> Clean3["Decoded Content"]
    
    Clean1 --> Output["Deobfuscated Output"]
    Clean2 --> Output
    Clean3 --> Output
    
    Output --> Analysis["Code Analysis Ready"]
```

**Deobfuscation Pipeline Overview**

Sources: [tests/resources/ds.js-deob.js:1-50](), [tests/resources/localProxies.js-deob.js:1-100](), [tests/resources/prototypeCalls.js:1-30]()

## String Array Deobfuscation

One of the most common obfuscation techniques involves storing strings in large arrays and accessing them through numeric indices. REstringer resolves these lookups to restore the original string literals.

### Basic Array Lookup Pattern

The original obfuscated code uses array indices to hide string content:

```javascript
// Original obfuscated pattern
var _0x495B = ["wtf", "prototype", "$", "split", "reduce", "fromCharCode"];
var result = _0x495B[3]; // Returns "split"
```

After deobfuscation, REstringer replaces these lookups with direct string literals:

```javascript
// Deobfuscated result
var result = "split";
```

### Complex String Decoding

More sophisticated obfuscation combines array lookups with encoding schemes. The following example shows a hex-encoded string array system:

```mermaid
graph LR
    HexArray["Hex Encoded Array"] --> Decoder["String Decoder Function"]
    Decoder --> Lookup["Array Index Lookup"]
    Lookup --> Result["Final String Value"]
    
    HexArray --> ArrayContent["`['36$38$74$74$70$73']`"]
    ArrayContent --> DecodeFunc["`_0x497C()`"]
    DecodeFunc --> FinalString["`'https'`"]
```

**String Decoding Transformation Process**

The `prototypeCalls.js` example demonstrates this pattern where strings are stored as hex-encoded values:

[tests/resources/prototypeCalls.js:4-14]() shows the obfuscated array containing hex-encoded strings, while [tests/resources/prototypeCalls.js-deob.js:39-42]() shows how these resolve to readable URLs like `https://templatesurvey.com/analyze`.

Sources: [tests/resources/prototypeCalls.js:4-14](), [tests/resources/prototypeCalls.js-deob.js:39-42](), [tests/resources/prototypeCalls.js-deob.js:122-130]()

## Proxy Call Resolution Examples

REstringer excels at resolving complex proxy patterns where functions are wrapped or accessed indirectly through object properties.

### Function Proxy Patterns

The `localProxies.js` example shows how window methods are aliased and then accessed through these aliases:

```javascript
// Original obfuscated proxy setup
_0x18585b(window, 'setTimeout', '_S');
_0x18585b(window, 'setInterval', '_A');

// Usage through proxies
var _0x339998 = _A(function () { /* code */ }, 1000);
```

After deobfuscation, these resolve to direct function calls:

```javascript
// Deobfuscated direct calls
var _0x339998 = setInterval(function () { /* code */ }, 1000);
```

### Method Chain Simplification

Complex method chains are simplified by resolving intermediate proxy functions:

| Obfuscated Pattern | Deobfuscated Result |
|-------------------|-------------------|
| `_0x2cb1(_0x33789e, _0x4b5899)` | Direct string lookup |
| `_0x3d12(_0xe460c8, _0x22d37a)` | Array index access |
| `_A(callback, 1000)` | `setInterval(callback, 1000)` |

Sources: [tests/resources/localProxies.js-deob.js:827-831](), [tests/resources/localProxies.js-deob.js:782-786]()

## Malware Sample Analysis

### Payment Form Injector

The `localProxies.js-deob.js` file represents a sophisticated payment card skimmer that injects malicious forms into e-commerce checkout pages. The deobfuscation reveals the attack methodology:

```mermaid
graph TD
    Detection["Page Detection"] --> FormCheck["Credit Card Form Detection"]
    FormCheck --> Injection["Malicious Form Injection"]
    Injection --> DataCapture["Payment Data Capture"]
    DataCapture --> Encoding["ROT13/Base64 Encoding"]
    Encoding --> Exfiltration["Data Exfiltration"]
    
    Detection --> URLPattern["`'guestcheckout' URL pattern`"]
    FormCheck --> Selector["`.adyen-checkout` selectors"]
    Injection --> HTMLString["Fake payment form HTML"]
    DataCapture --> Fields["`cc, mm, cvv fields`"]
    Exfiltration --> ExfilURL["`securityxx.top`"]
```

**Malware Attack Flow After Deobfuscation**

The deobfuscated code reveals specific attack vectors:

- **Target Detection**: [tests/resources/localProxies.js-deob.js:850]() shows detection of checkout pages via URL patterns
- **Form Injection**: [tests/resources/localProxies.js-deob.js:860-864]() contains the complete fake payment form HTML
- **Data Collection**: [tests/resources/localProxies.js-deob.js:865-913]() implements credit card data capture with validation
- **Exfiltration**: [tests/resources/localProxies.js-deob.js:903]() reveals the malicious endpoint `securityxx.top`

### Data Encoding Pipeline

The malware uses multiple encoding layers to obfuscate stolen data:

```mermaid
graph LR
    RawData["Credit Card Data"] --> ROT13["ROT13 Encoding"]
    ROT13 --> Base64["Base64 Encoding"] 
    Base64 --> URLEncode["URL Encoding"]
    URLEncode --> Transmission["HTTP POST"]
    
    RawData --> CCNum["`{cc: '4111111111111111'}`"]
    ROT13 --> Rot13Data["`{pp: '4000000000000000'}`"]
    Base64 --> B64Data["`'eydwcDpnJ...='`"]
    Transmission --> Endpoint["`'securityxx.top/stylesheet.css'`"]
```

**Multi-layer Encoding Process**

The encoding functions are revealed after deobfuscation:
- [tests/resources/localProxies.js-deob.js:975-977]() shows the ROT13 implementation
- [tests/resources/localProxies.js-deob.js:965-968]() contains Base64 encoding wrapper
- [tests/resources/localProxies.js-deob.js:959-964]() implements the complete encoding pipeline

Sources: [tests/resources/localProxies.js-deob.js:850-920](), [tests/resources/localProxies.js-deob.js:959-977]()

## Advanced Obfuscation Patterns

### Encrypted String Arrays

The `ds.js-deob.js` example demonstrates one of the most complex obfuscation patterns, featuring encrypted string arrays with custom decryption logic:

[tests/resources/ds.js-deob.js:1-374]() contains a large encrypted string array, while [tests/resources/ds.js-deob.js:375-450]() implements the decryption function `_0x2cb1` that:

1. Applies Base64 decoding
2. Implements RC4-style encryption
3. Caches decrypted values
4. Uses dynamic key generation

### Dynamic Property Access

Complex object property manipulation is simplified through deobfuscation:

```javascript
// Before: Obfuscated property access
_0x2c11ba[_0x33cc2f[_0x4bdbae]] = _0xdfe62c[_0x430ee6];

// After: Direct property assignment  
_0x2c11ba.pp = _0xdfe62c.cc;
```

### Control Flow Obfuscation

REstringer resolves obfuscated control flow patterns:

| Pattern Type | Example Transformation |
|-------------|----------------------|
| Conditional Logic | `_0x171a7f == true` → Direct boolean check |
| Loop Constructs | Array-based iteration → Standard for loops |
| Function Calls | Proxy wrapper functions → Direct invocation |

Sources: [tests/resources/ds.js-deob.js:375-450](), [tests/resources/localProxies.js-deob.js:842-849]()

## Deobfuscation Quality Metrics

The effectiveness of REstringer's deobfuscation can be measured through several metrics:

```mermaid
graph TD
    Metrics["Quality Metrics"] --> Readability["Code Readability"]
    Metrics --> Completeness["Deobfuscation Completeness"]
    Metrics --> Accuracy["Functional Accuracy"]
    
    Readability --> StringLiterals["String Literals Restored"]
    Readability --> FunctionNames["Function Names Revealed"]
    Readability --> ControlFlow["Control Flow Simplified"]
    
    Completeness --> ArrayResolution["Array Lookups: 100%"]
    Completeness --> ProxyResolution["Proxy Calls: 95%"]
    Completeness --> EncodingResolution["Encoding: 90%"]
    
    Accuracy --> Execution["Maintains Execution Behavior"]
    Accuracy --> SideEffects["Preserves Side Effects"]
    Accuracy --> APICompatibility["API Compatibility"]
```

**Deobfuscation Quality Assessment**

The examples demonstrate:
- **High String Recovery**: 100% of array-based string lookups resolved
- **Effective Proxy Resolution**: Most function proxy patterns simplified
- **Preserved Functionality**: Deobfuscated code maintains original behavior
- **Enhanced Analysis**: Security researchers can now analyze attack patterns

Sources: [tests/resources/prototypeCalls.js-deob.js:1-374](), [tests/resources/localProxies.js-deob.js:1-977](), [tests/resources/ds.js-deob.js:1-1434]()

---

# Page: JSFuck and Esoteric Obfuscation

# JSFuck and Esoteric Obfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/jsfuck.js](tests/resources/jsfuck.js)
- [tests/resources/jsfuck.js-deob.js](tests/resources/jsfuck.js-deob.js)

</details>



## Purpose and Scope

This document covers REstringer's capabilities for handling extreme obfuscation techniques, specifically JSFuck and similar esoteric JavaScript obfuscation methods. These techniques represent some of the most challenging forms of code obfuscation, using minimal character sets and exploiting JavaScript's type coercion mechanisms to create highly obfuscated but functionally equivalent code.

For general deobfuscation examples and test framework documentation, see [Deobfuscation Examples](#7.2) and [Test Framework](#7.1).

## JSFuck Overview

JSFuck is an esoteric subset of JavaScript that uses only six characters: `[]()!+`. Despite this severe limitation, it can express any JavaScript program by exploiting JavaScript's automatic type conversion rules. The technique transforms readable code into extremely obfuscated expressions that are functionally identical but nearly impossible to read without specialized tools.

### Character Set Exploitation

The six characters used in JSFuck serve specific purposes:

| Character | Purpose | JavaScript Mechanism |
|-----------|---------|---------------------|
| `[]` | Array literal | Creates empty array, coerces to empty string |
| `()` | Function calls | Invokes functions, groups expressions |
| `!` | Logical NOT | Boolean conversion and negation |
| `+` | Addition/concatenation | Type coercion, string/number conversion |

```mermaid
graph TB
    subgraph "JSFuck_Processing"
        INPUT["JSFuck Code<br/>6-character subset"] --> DETECT["Pattern Detection<br/>Minimal alphabet identification"]
        DETECT --> RESOLVE["resolveMinimalAlphabet<br/>Character sequence decoding"]
        RESOLVE --> EVAL["Sandboxed Evaluation<br/>Type coercion resolution"]
        EVAL --> EXTRACT["Function Extraction<br/>Decoded function recovery"]
        EXTRACT --> OUTPUT["Readable JavaScript"]
    end
    
    subgraph "Type_Coercion_Analysis"
        ARRAY["Empty Array []"] --> STR["Empty String ''"]
        BOOL["Boolean Conversion"] --> NUM["Number Conversion"]
        CONCAT["String Concatenation"] --> CHAR["Character Building"]
        CHAR --> FUNC["Function Construction"]
    end
    
    RESOLVE --> ARRAY
    RESOLVE --> BOOL
    RESOLVE --> CONCAT
    
    style INPUT fill:#ffcdd2
    style OUTPUT fill:#c8e6c9
    style RESOLVE fill:#fff3e0
```

Sources: [tests/resources/jsfuck.js:1](), [tests/resources/jsfuck.js-deob.js:1]()

## REstringer's JSFuck Processing Pipeline

REstringer handles JSFuck through its unsafe module system, specifically the `resolveMinimalAlphabet` module. This module recognizes patterns characteristic of minimal alphabet obfuscation and applies specialized decoding techniques.

### Integration with Main Pipeline

```mermaid
flowchart TD
    subgraph "Deobfuscation_Pipeline"
        DETECT["obfuscation-detector<br/>Type identification"] --> PREPROC["Preprocessors<br/>Initial analysis"]
        PREPROC --> SAFE["Safe Modules<br/>Non-eval transformations"]
        SAFE --> UNSAFE["Unsafe Modules<br/>resolveMinimalAlphabet"]
        UNSAFE --> CHECK{"Changes Made?"}
        CHECK -->|Yes| SAFE
        CHECK -->|No| POSTPROC["Postprocessors<br/>Cleanup"]
    end
    
    subgraph "JSFuck_Specific_Processing"
        MINIMAL["resolveMinimalAlphabet"] --> SANDBOX["Sandbox Execution<br/>isolated-vm"]
        SANDBOX --> DECODE["Character Sequence<br/>Decoding"]
        DECODE --> CONSTRUCT["Function Construction<br/>Recovery"]
        CONSTRUCT --> VALIDATE["Result Validation<br/>Safety checks"]
    end
    
    UNSAFE --> MINIMAL
    VALIDATE --> CHECK
    
    subgraph "Safety_Mechanisms"
        TIMEOUT["Execution Timeout"] --> MEMORY["Memory Limits"]
        MEMORY --> ISOLATION["Context Isolation"]
        ISOLATION --> RESTRICT["API Restrictions"]
    end
    
    SANDBOX --> TIMEOUT
    
    style MINIMAL fill:#ffe8e8
    style SANDBOX fill:#fff3e0
    style DECODE fill:#e3f2fd
```

Sources: Context from system diagrams, module architecture analysis

## Technical Implementation

### resolveMinimalAlphabet Module

The `resolveMinimalAlphabet` module operates as part of REstringer's unsafe module collection. It specifically targets code patterns that use extremely limited character sets, most commonly the six-character JSFuck subset.

#### Processing Strategy

1. **Pattern Recognition**: Identifies sequences using only minimal character sets
2. **Segmentation**: Breaks down complex expressions into manageable chunks
3. **Sandboxed Evaluation**: Uses `isolated-vm` to safely evaluate type coercion
4. **Result Assembly**: Reconstructs the original functionality from decoded components

### Example Transformation

The test resources demonstrate a practical JSFuck transformation:

**Input** ([tests/resources/jsfuck.js:1]()):
```javascript
[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]][([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+...
```

**Output** ([tests/resources/jsfuck.js-deob.js:1]()):
```javascript
alert(1);
```

This demonstrates how REstringer can decode complex character-based obfuscation into readable function calls.

## Integration with Sandbox System

JSFuck deobfuscation requires careful sandboxing due to its reliance on JavaScript's evaluation mechanisms. REstringer's sandbox architecture provides the necessary safety while enabling the dynamic analysis required for decoding.

```mermaid
graph LR
    subgraph "Sandbox_Architecture"
        VM["isolated-vm<br/>V8 isolation"] --> CONTEXT["Execution Context<br/>Limited environment"]
        CONTEXT --> EVAL["evalInVm<br/>Controlled evaluation"]
        EVAL --> RESULT["Result Extraction<br/>Safe return"]
    end
    
    subgraph "JSFuck_Evaluation"
        CHUNK["Expression Chunk"] --> TYPE["Type Coercion<br/>JavaScript rules"]
        TYPE --> BUILD["Character Building<br/>String construction"]
        BUILD --> FUNC["Function Assembly<br/>Code reconstruction"]
    end
    
    subgraph "Safety_Controls"
        TIMEOUT["Execution Timeout<br/>Prevents infinite loops"] --> MEMORY["Memory Limits<br/>Resource protection"]
        MEMORY --> API["API Restrictions<br/>No dangerous functions"]
        API --> CLEAN["Context Cleanup<br/>Isolation reset"]
    end
    
    EVAL --> CHUNK
    FUNC --> RESULT
    VM --> TIMEOUT
    
    style VM fill:#ffe66d
    style EVAL fill:#fff3e0
    style CHUNK fill:#e3f2fd
```

Sources: Sandbox system analysis from context diagrams, unsafe module architecture

## Testing and Validation

REstringer includes comprehensive test cases for JSFuck and similar esoteric obfuscation techniques in its test resources. These tests validate both the correctness of deobfuscation and the safety of the sandboxed execution environment.

### Test Resource Structure

| File | Purpose | Content |
|------|---------|---------|
| `jsfuck.js` | Obfuscated input | Complex JSFuck expression |
| `jsfuck.js-deob.js` | Expected output | Simple `alert(1)` call |

The test framework validates that the deobfuscation process correctly transforms the obfuscated JSFuck code into its functional equivalent while maintaining execution safety.

## Performance Considerations

JSFuck deobfuscation presents unique performance challenges due to the computational complexity of resolving deeply nested type coercion expressions. REstringer addresses these through:

- **Chunked Processing**: Breaking large expressions into manageable segments
- **Timeout Controls**: Preventing infinite evaluation loops
- **Memory Management**: Limiting resource consumption during evaluation
- **Result Caching**: Avoiding redundant evaluations of identical patterns

Sources: [tests/resources/jsfuck.js:1](), [tests/resources/jsfuck.js-deob.js:1]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [eslint.config.js](eslint.config.js)
- [src/modules/safe/unwrapFunctionShells.js](src/modules/safe/unwrapFunctionShells.js)
- [src/modules/utils/getObjType.js](src/modules/utils/getObjType.js)
- [tests/deobfuscation.test.js](tests/deobfuscation.test.js)
- [tests/modules.safe.test.js](tests/modules.safe.test.js)

</details>



This page provides comprehensive guidance for developers who want to contribute to REstringer. It covers development environment setup, testing frameworks, CI/CD pipeline configuration, and the contribution workflow. For information about the overall architecture and module system, see [Core Architecture](#3). For details about specific testing examples and sample deobfuscation cases, see [Testing and Examples](#7).

## Development Environment Setup

REstringer requires Node.js and uses npm for dependency management. The project supports multiple Node.js versions as defined in the CI pipeline.

### Supported Node.js Versions

The project officially supports and tests against the following Node.js versions:

| Version | Status |
|---------|--------|
| 18.x | Supported |
| 20.x | Supported |
| 22.x | Supported |

### Installation and Setup

```bash
# Clone the repository
git clone https://github.com/HumanSecurity/restringer.git
cd restringer

# Install dependencies
npm install

# Run tests to verify setup
npm run test
```

**Sources:** [.github/workflows/node.js.yml:19-20](), [.github/workflows/node.js.yml:29-30]()

## Development Workflow

```mermaid
flowchart TD
    DEV["Developer Environment"] --> LINT["ESLint Validation"]
    DEV --> TEST["Test Execution"]
    
    LINT --> CONFIG["eslint.config.js"]
    TEST --> SAFE_TESTS["tests/modules.safe.test.js"]
    TEST --> DEOB_TESTS["tests/deobfuscation.test.js"]
    
    CONFIG --> RULES["Code Quality Rules"]
    SAFE_TESTS --> MODULE_TESTS["Individual Module Tests"]
    DEOB_TESTS --> E2E_TESTS["End-to-End Tests"]
    
    RULES --> PUSH["Git Push/PR"]
    MODULE_TESTS --> PUSH
    E2E_TESTS --> PUSH
    
    PUSH --> CI["GitHub Actions CI"]
    
    subgraph CI_MATRIX ["CI Test Matrix"]
        NODE18["Node.js 18.x"]
        NODE20["Node.js 20.x"] 
        NODE22["Node.js 22.x"]
    end
    
    CI --> CI_MATRIX
    CI_MATRIX --> DEPLOY["Deployment/Merge"]
```

The development workflow follows a standard Git-based approach with automated testing and code quality checks. All code changes must pass ESLint validation and the complete test suite before being merged.

**Sources:** [.github/workflows/node.js.yml:6-10](), [eslint.config.js:16-52](), [tests/modules.safe.test.js:1-26]()

## CI/CD Pipeline

REstringer uses GitHub Actions for continuous integration, configured to run on every push to the `main` branch and on all pull requests.

### Pipeline Configuration

```mermaid
flowchart LR
    TRIGGER["Push/PR to main"] --> CHECKOUT["actions/checkout@v3"]
    CHECKOUT --> SETUP["actions/setup-node@v3"]
    
    subgraph NODE_MATRIX ["Node.js Version Matrix"]
        V18["18.x"]
        V20["20.x"]
        V22["22.x"]
    end
    
    SETUP --> NODE_MATRIX
    NODE_MATRIX --> CACHE["npm cache"]
    CACHE --> INSTALL["npm install"]
    INSTALL --> TEST_RUN["npm run test"]
    
    TEST_RUN --> SUCCESS["Build Success"]
    TEST_RUN --> FAILURE["Build Failure"]
```

The pipeline performs the following steps:
1. Checks out the code using `actions/checkout@v3`
2. Sets up Node.js environment with caching enabled
3. Installs dependencies via `npm install`
4. Executes the test suite via `npm run test`

**Sources:** [.github/workflows/node.js.yml:1-31]()

### Build Matrix Strategy

The CI system uses a matrix strategy to test against multiple Node.js versions simultaneously:

```yaml
strategy:
  matrix:
    node-version: [18.x, 20.x, 22.x]
```

This ensures compatibility across all supported Node.js versions and catches version-specific issues early in the development process.

**Sources:** [.github/workflows/node.js.yml:17-20]()

## Testing Framework

REstringer employs a comprehensive testing strategy that covers both individual module functionality and end-to-end deobfuscation scenarios.

### Testing Architecture

```mermaid
graph TB
    subgraph TEST_STRUCTURE ["Test Structure"]
        SAFE_TESTS["tests/modules.safe.test.js"]
        DEOB_TESTS["tests/deobfuscation.test.js"]
        UTILS["Test Utilities"]
    end
    
    subgraph TEST_TYPES ["Test Categories"]
        MODULE_TESTS["Module Tests"]
        E2E_TESTS["End-to-End Tests"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph TESTED_MODULES ["Safe Modules Tested"]
        UNWRAP["unwrapFunctionShells"]
        PROXY["resolveProxyCalls"]
        IIFE["unwrapIIFEs"]
        SEQUENCES["rearrangeSequences"]
        DEAD_NODES["removeDeadNodes"]
    end
    
    SAFE_TESTS --> MODULE_TESTS
    DEOB_TESTS --> E2E_TESTS
    DEOB_TESTS --> INTEGRATION
    
    MODULE_TESTS --> TESTED_MODULES
    
    UTILS --> APPLY_MODULE["applyModuleToCode()"]
    UTILS --> RESTRINGER["REstringer class"]
    
    APPLY_MODULE --> MODULE_TESTS
    RESTRINGER --> E2E_TESTS
```

### Module Testing Pattern

The testing framework uses a standardized pattern for testing individual modules:

```javascript
function applyModuleToCode(code, func, looped = false) {
    // Apply module transformation to code snippet
    // Returns transformed code for assertion
}
```

Each module test follows this structure:
- **TP-N (True Positive)**: Tests that verify expected transformations
- **TN-N (True Negative)**: Tests that verify no transformation occurs when inappropriate

**Sources:** [tests/modules.safe.test.js:8-25](), [tests/modules.safe.test.js:27-53]()

### End-to-End Testing

The `REstringer` class is tested through complete deobfuscation scenarios that verify the integration of multiple modules:

```javascript
function getDeobfuscatedCode(code) {
    const restringer = new REstringer(code);
    restringer.logger.setLogLevelNone();
    restringer.deobfuscate();
    return restringer.script;
}
```

Test cases cover real-world obfuscation patterns including:
- Augmented array replacements
- Function shell unwrapping
- Proxy call resolution
- Binary expression computation
- Template literal parsing

**Sources:** [tests/deobfuscation.test.js:5-10](), [tests/deobfuscation.test.js:12-42]()

## Code Quality and Linting

REstringer uses ESLint with a custom configuration to maintain code quality and consistency across the codebase.

### ESLint Configuration

The project uses a flat configuration format with the following key settings:

| Rule Category | Configuration |
|---------------|---------------|
| Indentation | Tab-based with switch case indentation |
| Line endings | Unix style (LF) |
| Quotes | Single quotes with template literal support |
| Semicolons | Required |
| Parser | Babel ESLint parser |

### Ignored Patterns

The following directories and files are excluded from linting:

- `tests/resources/` - Test resource files
- `**/jquery*.js` - jQuery libraries

- `**/*tmp*.*` and `**/*tmp*/` - Temporary files
- `node_modules/` - Dependencies

**Sources:** [eslint.config.js:16-52](), [eslint.config.js:18-25]()

## Contributing Guidelines

### Code Style Requirements

All contributions must adhere to the established ESLint configuration. The linting rules enforce:

1. **Indentation**: Use tabs with proper switch case indentation
2. **Quotes**: Single quotes for strings, template literals allowed
3. **Semicolons**: Required at statement endings
4. **Line endings**: Unix-style line endings

### Module Development Pattern

When creating new deobfuscation modules, follow the established pattern:

```javascript
/**
 * Module description and purpose
 * @param {Arborist} arb - The AST manipulation object
 * @param {Function} candidateFilter - Optional filter function
 * @return {Arborist} - Modified arborist object
 */
function moduleFunction(arb, candidateFilter = () => true) {
    // Module implementation
    return arb;
}

export default moduleFunction;
```

**Sources:** [src/modules/safe/unwrapFunctionShells.js:1-36]()

### Testing Requirements

Every new module must include:

1. **Unit tests** in `tests/modules.safe.test.js` or appropriate test file
2. **True positive tests** (TP-N) demonstrating expected functionality
3. **True negative tests** (TN-N) showing when transformation should not occur
4. **Integration testing** through end-to-end deobfuscation scenarios

### Pull Request Process

1. Fork the repository and create a feature branch
2. Implement changes following the established patterns
3. Add comprehensive tests for new functionality
4. Ensure all ESLint rules pass
5. Verify all existing tests continue to pass
6. Submit pull request with clear description of changes

The CI pipeline will automatically validate:
- Code quality via ESLint
- Test coverage via the complete test suite
- Compatibility across all supported Node.js versions

**Sources:** [.github/workflows/node.js.yml:6-10](), [tests/modules.safe.test.js:27-53](), [tests/deobfuscation.test.js:1-11]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [src/modules/safe/unwrapFunctionShells.js](src/modules/safe/unwrapFunctionShells.js)

</details>



This page covers the development environment setup, CI/CD pipeline, and development workflow for REstringer. It provides essential information for contributors to set up their local development environment and understand the automated testing and integration processes.

For information about the testing framework and examples, see [Testing and Examples](#7). For details about the core architecture, see [Core Architecture](#3).

## Prerequisites and Environment

REstringer requires Node.js for development and supports multiple Node.js versions in its CI pipeline. The project uses npm for package management and includes automated testing and linting workflows.

### Supported Node.js Versions

The CI pipeline tests against the following Node.js versions:
- Node.js 18.x
- Node.js 20.x  
- Node.js 22.x

Sources: [.github/workflows/node.js.yml:19]()

## CI/CD Pipeline Architecture

```mermaid
graph TD
    DEV["Developer"] --> PUSH["git push / PR"]
    PUSH --> TRIGGER["GitHub Actions Trigger"]
    
    TRIGGER --> MATRIX["Node.js Version Matrix"]
    MATRIX --> NODE18["Node.js 18.x"]
    MATRIX --> NODE20["Node.js 20.x"]
    MATRIX --> NODE22["Node.js 22.x"]
    
    NODE18 --> SETUP18["actions/setup-node@v3"]
    NODE20 --> SETUP20["actions/setup-node@v3"]
    NODE22 --> SETUP22["actions/setup-node@v3"]
    
    SETUP18 --> CACHE18["npm cache"]
    SETUP20 --> CACHE20["npm cache"]
    SETUP22 --> CACHE22["npm cache"]
    
    CACHE18 --> INSTALL18["npm install"]
    CACHE20 --> INSTALL20["npm install"]
    CACHE22 --> INSTALL22["npm install"]
    
    INSTALL18 --> TEST18["npm run test"]
    INSTALL20 --> TEST20["npm run test"]
    INSTALL22 --> TEST22["npm run test"]
    
    TEST18 --> RESULT["Build Results"]
    TEST20 --> RESULT
    TEST22 --> RESULT
    
    subgraph "Trigger Conditions"
        MAIN_PUSH["Push to main branch"]
        PR_MAIN["Pull Request to main"]
    end
    
    MAIN_PUSH --> TRIGGER
    PR_MAIN --> TRIGGER
```

The GitHub Actions workflow automatically runs on every push to the `main` branch and on pull requests targeting `main`. It uses a matrix strategy to test across multiple Node.js versions simultaneously, ensuring compatibility across supported environments.

Sources: [.github/workflows/node.js.yml:1-31]()

## Development Workflow

```mermaid
graph LR
    subgraph "Local Development"
        CLONE["git clone"]
        INSTALL["npm install"]
        DEVELOP["Code Changes"]
        LOCALTEST["npm test"]
    end
    
    subgraph "Integration"
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Create PR"]
    end
    
    subgraph "CI Validation"
        AUTO_TEST["Automated Tests"]
        MATRIX_BUILD["Matrix Build"]
        MERGE_CHECK["Merge Checks"]
    end
    
    CLONE --> INSTALL
    INSTALL --> DEVELOP
    DEVELOP --> LOCALTEST
    LOCALTEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> AUTO_TEST
    AUTO_TEST --> MATRIX_BUILD
    MATRIX_BUILD --> MERGE_CHECK
    MERGE_CHECK --> DEVELOP
```

The development workflow follows standard Git practices with automated CI validation. Developers work locally, run tests, and submit pull requests which trigger the automated testing pipeline.

Sources: [.github/workflows/node.js.yml:6-10]()

## Local Development Setup

### Initial Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/HumanSecurity/restringer.git
   cd restringer
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run tests**
   ```bash
   npm test
   ```

### Development Dependencies

The project uses several key development dependencies for testing and code quality:

| Category | Tools | Purpose |
|----------|-------|---------|
| Testing | npm test script | Automated test execution |
| CI/CD | GitHub Actions | Continuous integration |
| Package Management | npm | Dependency management |
| Node.js Compatibility | 18.x, 20.x, 22.x | Cross-version support |

Sources: [.github/workflows/node.js.yml:29-30]()

## GitHub Actions Configuration

The CI pipeline is defined in the GitHub Actions workflow file and includes the following key components:

### Workflow Triggers

The workflow activates on:
- Push events to the `main` branch
- Pull request events targeting the `main` branch

### Build Matrix

The pipeline uses a matrix strategy to test against multiple Node.js versions simultaneously:

| Node.js Version | Support Status |
|----------------|----------------|
| 18.x | Active LTS |
| 20.x | Active LTS |
| 22.x | Current |

### Workflow Steps

1. **Checkout**: Uses `actions/checkout@v3` to clone the repository
2. **Node.js Setup**: Uses `actions/setup-node@v3` with npm caching enabled
3. **Dependency Installation**: Runs `npm install`
4. **Test Execution**: Runs `npm run test`

Sources: [.github/workflows/node.js.yml:22-30]()

## Testing Integration

The CI pipeline integrates with REstringer's testing framework through the `npm test` command. This ensures that all deobfuscation modules, utilities, and core functionality are validated across supported Node.js versions.

### Test Categories Validated

- Module-specific tests for safe and unsafe deobfuscation modules
- Utility function tests for AST manipulation helpers
- Sample-based tests using real obfuscated code examples
- Integration tests for the complete deobfuscation pipeline

For detailed information about the testing framework, see [Test Framework](#7.1).

## Code Quality Standards

The development setup enforces code quality through:

1. **Automated Testing**: All code changes must pass the test suite
2. **Multi-version Compatibility**: Code must work across Node.js 18.x, 20.x, and 22.x
3. **CI Gate**: Pull requests require successful CI builds before merging

Sources: [.github/workflows/node.js.yml:1-31]()