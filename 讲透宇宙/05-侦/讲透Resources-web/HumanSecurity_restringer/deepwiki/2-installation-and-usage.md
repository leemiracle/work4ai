<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 2 Installation and Usage · fetched 2026-11-16 -->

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

