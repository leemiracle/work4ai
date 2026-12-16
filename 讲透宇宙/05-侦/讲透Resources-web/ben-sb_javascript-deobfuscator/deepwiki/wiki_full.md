# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/index.ts](src/index.ts)

</details>



This page provides an introduction to the JavaScript Deobfuscator system, a tool designed to reverse common JavaScript obfuscation techniques. This document covers the purpose, features, and overall architecture of the deobfuscator. For details on installation and usage, see [Installation & Usage](#1.1). For a deeper look at the system architecture, see [System Architecture](#1.2).

## Purpose and Features

The JavaScript Deobfuscator is a general-purpose tool that helps developers understand and work with obfuscated JavaScript code. It automatically removes or simplifies common obfuscation techniques to produce more readable code.

Key features include:

- **Array unpacking**: Identifies arrays containing literals (strings, numbers) and replaces all references to them
- **Proxy function removal**: Eliminates simple proxy functions that only call other functions
- **Expression simplification**: Simplifies arithmetic expressions and string concatenations
- **Variable renaming**: Converts unreadable hexadecimal identifiers to meaningful names
- **Property simplification**: Converts computed property access to static member expressions
- **Dead branch removal**: Eliminates unreachable code paths
- **String decoding**: Decodes obfuscated strings

Sources: [README.md:14-21](), [src/index.ts:38-99]()

## System Architecture

The JavaScript Deobfuscator follows a pipeline architecture, processing code through distinct phases to gradually transform obfuscated code into a more readable form.

```mermaid
graph TD
    User1["User: Developer"]-->|"uses programmatically"|Index["index.js"]
    User2["User: CLI User"]-->|"runs command"|CLI["cli.js"]
    User3["User: Web"]-->|"uses"|WebUI["deobfuscate.io"]
    
    CLI-->|"calls"|Index
    WebUI-->|"uses same core"|Index
    
    Index-->|"orchestrates"|DeobfuscationProcess["deobfuscate() function"]
    
    subgraph "Core Components"
        DeobfuscationProcess-->Parser["shift-parser"]
        Parser-->|"creates"|AST["Abstract Syntax Tree"]
        AST-->ModificationPipeline["Modification Pipeline"]
        ModificationPipeline-->CodeGen["shift-codegen"]
        CodeGen-->Output["Deobfuscated JavaScript"]
        Config["Configuration Interface"]-.->|"controls"|ModificationPipeline
    end
```

**High-Level Architecture Diagram**

Sources: [src/index.ts:44-99](), [package.json:4-22](), [README.md:5-6](), [README.md:217-234]()

## Deobfuscation Pipeline

The core of the system is a pipeline of modifications that are applied sequentially to the code's Abstract Syntax Tree (AST). Each modification targets a specific obfuscation technique.

```mermaid
flowchart TD
    Source["Obfuscated JavaScript"]-->Parse["Parse to AST"]
    Parse-->Pipeline["ModificationPipeline"]
    
    subgraph "Pipeline"
        direction TB
        ProxyRemover["ProxyRemover"]-->
        ExpressionSimplifier1["ExpressionSimplifier (1st pass)"]-->
        ArrayUnpacker["ArrayUnpacker"]-->
        ExpressionSimplifier2["ExpressionSimplifier (2nd pass)"]-->
        DeadBranchRemover["DeadBranchRemover"]-->
        PropertySimplifier["PropertySimplifier"]-->
        StringDecoder["StringDecoder"]-->
        VariableRenamer["VariableRenamer"]
    end
    
    Pipeline-->Cleanup["CleanupHelper.cleanup()"]
    Cleanup-->CodeGen["Generate Code"]
    CodeGen-->Result["Deobfuscated JavaScript"]
    
    Config["Configuration"]-.->|"controls which\nmodifications run"|Pipeline
```

**Deobfuscation Pipeline Diagram**

Sources: [src/index.ts:44-99]()

## Workflow

The deobfuscation process follows these main steps:

1. **Input**: The system accepts obfuscated JavaScript code as a string input
2. **Parsing**: The code is parsed into an Abstract Syntax Tree (AST) using the shift-parser library
3. **Modifications**: A series of modifications are applied to the AST based on the provided configuration
4. **Cleanup**: Empty statements and unnecessary nodes are removed from the AST
5. **Code Generation**: The modified AST is converted back to JavaScript code
6. **Output**: The deobfuscated code is returned as a string

This workflow is orchestrated by the main `deobfuscate()` function in the index.ts file.

Sources: [src/index.ts:44-99]()

## Configuration Options

The deobfuscator can be configured to enable or disable specific features according to your needs. The configuration is structured as follows:

| Category | Option | Description | Default |
|----------|--------|-------------|---------|
| **Arrays** | unpackArrays | Replaces array element references with their literal values | `true` |
| | removeArrays | Removes array declarations after unpacking | `true` |
| **Proxy Functions** | replaceProxyFunctions | Replaces proxy function calls with direct calls | `true` |
| | removeProxyFunctions | Removes proxy function declarations | `true` |
| **Expressions** | simplifyExpressions | Simplifies arithmetic and string expressions | `true` |
| | removeDeadBranches | Removes unreachable code paths | `true` |
| | undoStringOperations | Decodes obfuscated strings | `true` |
| **Miscellaneous** | beautify | Formats the output code | `true` |
| | simplifyProperties | Converts computed properties to static | `true` |
| | renameHexIdentifiers | Renames hexadecimal variable names | `false` |

Sources: [src/index.ts:15-36](), [README.md:191-214]()

## Core Classes

The deobfuscator is built around a set of modification classes that extend the abstract `Modification` class. Each one implements specific deobfuscation logic.

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +execute()* void
    }
    
    class ProxyRemover {
        -boolean removeProxyFunctions
        +execute() void
    }
    
    class ExpressionSimplifier {
        +execute() void
    }
    
    class ArrayUnpacker {
        -boolean removeArrays
        +execute() void
    }
    
    class DeadBranchRemover {
        +execute() void
    }
    
    class PropertySimplifier {
        +execute() void
    }
    
    class StringDecoder {
        +execute() void
    }
    
    class VariableRenamer {
        +execute() void
    }
    
    Modification <|-- ProxyRemover
    Modification <|-- ExpressionSimplifier
    Modification <|-- ArrayUnpacker
    Modification <|-- DeadBranchRemover
    Modification <|-- PropertySimplifier
    Modification <|-- StringDecoder
    Modification <|-- VariableRenamer
```

**Core Class Hierarchy Diagram**

Sources: [src/index.ts:4-13](), [src/index.ts:49-82]()

## Examples

The deobfuscator can handle various obfuscation techniques. Here are some examples of transformations it can perform:

### Array Unpacking
```javascript
// Before
const a = ['\x20', '\x57\x6f\x72\x6c\x64', '\x48\x65\x6c\x6c\x6f'];
console.log(a[2] + a[0] + a[1]);

// After
console.log('Hello' + ' ' + 'World');
```

### Proxy Function Removal
```javascript
// Before
function a(b, c) {
    return someFunction(b, c);
}
const result = a(5, 6);

// After
const result = someFunction(5, 6);
```

### Expression Simplification
```javascript
// Before
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
console.log('He' + 'll' + 'o' + ' Wo' + 'r' + 'ld');

// After
let total = 0;
console.log('Hello World');
```

For more detailed examples of each deobfuscation technique, refer to the respective technique pages in section [3](#3).

Sources: [README.md:25-189]()

## Related Projects

This general-purpose JavaScript deobfuscator is designed to handle common obfuscation techniques. For deobfuscation specific to Obfuscator.io/javascript-obfuscator, a specialized tool is available at https://github.com/ben-sb/deobfuscator-io.

There is also an online version of this deobfuscator available at https://deobfuscate.io.

Sources: [README.md:5-12]()

---

# Page: Installation & Usage

# Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/cli.ts](src/cli.ts)

</details>



This page explains how to install and use the JavaScript deobfuscator. The deobfuscator can be used in three different ways: as a library via npm, through the command-line interface (CLI), or via the web interface. For information about the system architecture and deobfuscation pipeline, see [System Architecture](#1.2).

## Installation Methods

### NPM Installation

The deobfuscator can be installed using npm in two ways:

1. **Local Installation** (for use as a library in your project):
   ```bash
   npm install js-deobfuscator
   ```

2. **Global Installation** (for CLI usage):
   ```bash
   npm install -g js-deobfuscator
   ```

Sources: [package.json:1-33](), [README.md:8-8](), [README.md:219-221]()

## Usage Methods

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Usage Methods"
        Library["Library/API Usage"]
        CLI["Command-Line Interface"]
        Web["Web Interface<br>deobfuscate.io"]
    end
    
    User -->|"npm install js-deobfuscator"| Library
    User -->|"npm install -g js-deobfuscator"| CLI
    User -->|"Visit website"| Web
    
    Library -->|"import {deobfuscate}"| CodeDeobfuscation["Code Deobfuscation"]
    CLI -->|"js-deobfuscator -i input.js -o output.js"| CodeDeobfuscation
    Web -->|"Paste code & click deobfuscate"| CodeDeobfuscation
```

Sources: [README.md:6-8](), [README.md:219-235]()

### Using as a Library (API)

After installing the package locally, you can import and use the `deobfuscate` function in your JavaScript/TypeScript code:

```javascript
import { deobfuscate } from 'js-deobfuscator';

const obfuscatedCode = `
    const ar = ['\x48\x65\x6c\x6c\x6f', '\x20', '\x57\x6f\x72\x6c\x64'];
    console.log(ar[0] + ar[1] + ar[2]);
`;

// Default configuration
const deobfuscatedCode = deobfuscate(obfuscatedCode);

// With custom configuration
const customConfig = {
    arrays: {
        unpackArrays: true,
        removeArrays: true
    },
    verbose: true
};
const deobfuscatedCodeCustom = deobfuscate(obfuscatedCode, customConfig);
```

The `deobfuscate` function accepts two parameters:
1. The obfuscated source code as a string
2. An optional configuration object (see Configuration section below)

Sources: [src/cli.ts:2-2](), [README.md:191-214]()

### Using the CLI

If you've installed the package globally, you can use the `js-deobfuscator` command from your terminal:

```bash
js-deobfuscator -i input/source.js -o output/output.js
```

The CLI provides the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `-i, --input [input_file]` | The input file to deobfuscate | `input/source.js` |
| `-o, --output [output_file]` | The deobfuscated output file | `output/output.js` |
| `-m, --module` | Parse an ESModule | `false` |
| `-h, --help` | Display help for command | - |

```mermaid
flowchart LR
    CLI["CLI Command<br>js-deobfuscator"] -->|"calls"| Parser["Parse CLI Options<br>commander.js"]
    Parser -->|"reads"| InputFile["Input File<br>source.js"]
    Parser -->|"passes to"| Deobfuscator["deobfuscate() function"]
    Deobfuscator -->|"writes to"| OutputFile["Output File<br>output.js"]
```

Sources: [src/cli.ts:1-27](), [README.md:222-232]()

### Using the Web Interface

The deobfuscator is available online at [deobfuscate.io](https://deobfuscate.io), which provides a user-friendly interface where you can:

1. Paste your obfuscated code
2. Configure deobfuscation options 
3. Click the deobfuscate button
4. Copy or download the deobfuscated result

The web interface uses the same core deobfuscation engine as the library and CLI versions.

Sources: [README.md:6-6](), [README.md:234-234]()

## Configuration Options

The deobfuscator accepts a configuration object that allows fine-grained control over the deobfuscation process.

```mermaid
classDiagram
    class Config {
        +boolean verbose
        +boolean isModule
        +Arrays arrays
        +ProxyFunctions proxyFunctions
        +Expressions expressions
        +Miscellaneous miscellaneous
    }
    
    class Arrays {
        +boolean unpackArrays
        +boolean removeArrays
    }
    
    class ProxyFunctions {
        +boolean replaceProxyFunctions
        +boolean removeProxyFunctions
    }
    
    class Expressions {
        +boolean simplifyExpressions
        +boolean removeDeadBranches
    }
    
    class Miscellaneous {
        +boolean beautify
        +boolean simplifyProperties
        +boolean renameHexIdentifiers
    }
    
    Config *-- Arrays
    Config *-- ProxyFunctions
    Config *-- Expressions
    Config *-- Miscellaneous
```

The configuration object structure is as follows:

| Property | Type | Description |
|----------|------|-------------|
| `verbose` | boolean | Enable verbose logging during deobfuscation |
| `isModule` | boolean | Parse input as an ECMAScript module |
| `arrays.unpackArrays` | boolean | Replace array references with their literal values |
| `arrays.removeArrays` | boolean | Remove array declarations after unpacking |
| `proxyFunctions.replaceProxyFunctions` | boolean | Replace calls to proxy functions with their actual implementation |
| `proxyFunctions.removeProxyFunctions` | boolean | Remove proxy function declarations after replacement |
| `expressions.simplifyExpressions` | boolean | Simplify arithmetic and string expressions |
| `expressions.removeDeadBranches` | boolean | Remove unreachable code branches |
| `miscellaneous.beautify` | boolean | Beautify the output code |
| `miscellaneous.simplifyProperties` | boolean | Convert computed properties to static when possible |
| `miscellaneous.renameHexIdentifiers` | boolean | Rename hexadecimal identifiers to more readable names |

Example configuration:

```javascript
const config = {
    verbose: false,
    isModule: false,
    arrays: {
        unpackArrays: true,
        removeArrays: true
    },
    proxyFunctions: {
        replaceProxyFunctions: true,
        removeProxyFunctions: true
    },
    expressions: {
        simplifyExpressions: true,
        removeDeadBranches: true
    },
    miscellaneous: {
        beautify: true,
        simplifyProperties: true,
        renameHexIdentifiers: true
    }
};
```

When using the CLI, the `--module` flag corresponds to setting `isModule: true` in the configuration.

Sources: [README.md:191-214](), [src/cli.ts:22-22]()

## Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant Deobfuscator as "js-deobfuscator"
    participant FileSystem as "File System"
    
    User->>FileSystem: Create obfuscated input file
    User->>Deobfuscator: Run js-deobfuscator command
    Deobfuscator->>FileSystem: Read input file
    FileSystem-->>Deobfuscator: Return obfuscated code
    
    Deobfuscator->>Deobfuscator: Parse code to AST
    Deobfuscator->>Deobfuscator: Apply modifications
    Deobfuscator->>Deobfuscator: Generate deobfuscated code
    
    Deobfuscator->>FileSystem: Write output file
    Deobfuscator-->>User: Confirm successful deobfuscation
    User->>FileSystem: Read deobfuscated code
```

Sources: [src/cli.ts:15-26]()

The JavaScript deobfuscator can be easily integrated into existing projects or used as a standalone tool to improve the readability of obfuscated JavaScript code. For more detailed information about the deobfuscation pipeline and how it works, see [Deobfuscation Pipeline](#3).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [src/index.ts](src/index.ts)

</details>



This document outlines the high-level architecture of the JavaScript deobfuscator system. It describes the major components, their relationships, and the data flow through the system. For information about installation and usage, see [Installation & Usage](#1.1). For details about specific deobfuscation techniques, see [Deobfuscation Pipeline](#3).

## Overview

The JavaScript deobfuscator is designed as a modular pipeline-based system that converts obfuscated JavaScript into human-readable code. It targets common obfuscation techniques like proxy functions, packed arrays, and complex expressions while allowing fine-grained control over the deobfuscation process.

```mermaid
graph TD
    User1["User: Developer"] -->|"uses programmatically"| Index["index.js API"]
    User2["User: CLI User"] -->|"runs command"| CLI["CLI Interface"]
    User3["User: Web"] -->|"uses"| Web["deobfuscate.io"]
    
    CLI -->|"calls"| Index
    Web -->|"uses same core"| Index
    
    Index -->|"orchestrates"| Deobfuscation["Deobfuscation Process"]
    
    subgraph "Core Components"
        Deobfuscation --> Parser["Parser"]
        Parser -->|"creates"| AST["Abstract Syntax Tree"]
        AST --> Modifications["Modification Pipeline"]
        Modifications --> CodeGen["Code Generator"]
        CodeGen --> Output["Deobfuscated JavaScript"]
        Config["Configuration"] -.->|"controls"| Modifications
    end
```
**Diagram 1: High-Level System Architecture**

Sources: [README.md:1-234](), [src/index.ts:1-99]()

## Core Components

The deobfuscator consists of several core components that work together to transform obfuscated JavaScript code:

### Parser and AST

The system uses the Shift parser to convert JavaScript code into an Abstract Syntax Tree (AST), which is a tree representation of the source code's syntax. The AST serves as the primary data structure that modifications operate on.

```mermaid
classDiagram
    class Parser {
        +parseScript(source)
        +parseModule(source)
    }
    
    class AST {
        +Script
        +Module
        +nodes...
    }
    
    class Config {
        +boolean isModule
    }
    
    Parser --> AST: produces
    Config --> Parser: configures
```
**Diagram 2: Parsing System**

The parsing is handled differently based on whether the input is a standard script or an ES module:

```typescript
const ast = (config.isModule ? parseModule(source) : parseScript(source)) as Shift.Script;
```

Sources: [src/index.ts:44-47]()

### Modification Pipeline

The heart of the deobfuscator is the modification pipeline, which applies a series of transformations to the AST. Each modification targets a specific obfuscation technique.

```mermaid
flowchart TD
    Input["Obfuscated AST"] --> M1["ProxyRemover"]
    M1 --> M2["ExpressionSimplifier"]
    M2 --> M3["ArrayUnpacker"]
    M3 --> M4["ExpressionSimplifier (2nd pass)"]
    M4 --> M5["DeadBranchRemover"]
    M5 --> M6["PropertySimplifier"]
    M6 --> M7["StringDecoder"]
    M7 --> M8["VariableRenamer"]
    M8 --> Output["Modified AST"]
    
    Config["Configuration"] -.->|"controls which<br>modifications run"| M1
    Config -.-> M2
    Config -.-> M3
    Config -.-> M4
    Config -.-> M5
    Config -.-> M6
    Config -.-> M7
    Config -.-> M8
```
**Diagram 3: Modification Pipeline**

The modifications are applied in a specific order since some transformations rely on others having been completed first. For example, expression simplification is applied again after array unpacking to simplify any expressions that were revealed.

Sources: [src/index.ts:49-91]()

### Configuration System

The deobfuscator provides a comprehensive configuration system that allows users to control which transformations are applied:

```mermaid
classDiagram
    class Config {
        +boolean verbose
        +boolean isModule
        +Arrays arrays
        +ProxyFunctions proxyFunctions
        +Expressions expressions
        +Miscellaneous miscellaneous
    }
    
    class Arrays {
        +boolean unpackArrays
        +boolean removeArrays
    }
    
    class ProxyFunctions {
        +boolean replaceProxyFunctions
        +boolean removeProxyFunctions
    }
    
    class Expressions {
        +boolean simplifyExpressions
        +boolean removeDeadBranches
        +boolean undoStringOperations
    }
    
    class Miscellaneous {
        +boolean beautify
        +boolean simplifyProperties
        +boolean renameHexIdentifiers
    }
    
    Config o-- Arrays
    Config o-- ProxyFunctions
    Config o-- Expressions
    Config o-- Miscellaneous
```
**Diagram 4: Configuration System**

Each configuration option corresponds to a specific modification in the pipeline. The default configuration enables most features but can be customized by the user:

```
const defaultConfig = {
    verbose: false,
    isModule: false,
    arrays: { unpackArrays: true, removeArrays: true },
    // ... other options
};
```

Sources: [src/index.ts:15-36](), [README.md:191-215]()

### Code Generation

After all modifications have been applied, the system uses the Shift code generator to convert the modified AST back into JavaScript code. The output can be beautified for improved readability:

```mermaid
flowchart LR
    ModifiedAST["Modified AST"] --> CodeGen["CodeGenerator"]
    CodeGen --> Output["Deobfuscated JavaScript"]
    
    Config["Config.miscellaneous.beautify"] -.-> CodeGen
```
**Diagram 5: Code Generation**

Sources: [src/index.ts:93-98]()

## Modification Classes

The deobfuscator uses a common interface for all modifications, allowing for a uniform approach to applying transformations:

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +constructor(name, ast)
        +execute()* void
    }
    
    class ProxyRemover {
        -boolean removeProxyFunctions
        +execute() void
    }
    
    class ExpressionSimplifier {
        +execute() void
    }
    
    class ArrayUnpacker {
        -boolean removeArrays
        +execute() void
    }
    
    class StringDecoder {
        +execute() void
    }
    
    class VariableRenamer {
        +execute() void
    }
    
    class PropertySimplifier {
        +execute() void
    }
    
    class DeadBranchRemover {
        +execute() void
    }
    
    Modification <|-- ProxyRemover
    Modification <|-- ExpressionSimplifier
    Modification <|-- ArrayUnpacker
    Modification <|-- StringDecoder
    Modification <|-- VariableRenamer
    Modification <|-- PropertySimplifier
    Modification <|-- DeadBranchRemover
```
**Diagram 6: Modification Class Hierarchy**

Each modification implements the `execute()` method, which applies its specific transformation logic to the AST.

Sources: [src/index.ts:4-13](), [src/index.ts:84-91]()

## Data Flow

The overall data flow through the system is linear, with the obfuscated code passing through several stages of transformation:

```mermaid
sequenceDiagram
    participant User
    participant API as "deobfuscate() API"
    participant Parser
    participant ModificationPipeline
    participant CodeGen
    
    User->>API: obfuscated JavaScript + config
    API->>Parser: source code
    Parser->>API: AST
    API->>ModificationPipeline: AST + config
    
    loop For each enabled modification
        ModificationPipeline->>ModificationPipeline: apply modification
    end
    
    ModificationPipeline->>API: modified AST
    API->>CodeGen: modified AST + config
    CodeGen->>API: deobfuscated JavaScript
    API->>User: deobfuscated JavaScript
```
**Diagram 7: System Data Flow**

The main entry point, `deobfuscate()`, orchestrates this flow:

1. Parse the input JavaScript to create an AST
2. Create and execute modification instances based on the configuration
3. Clean up the AST by removing empty statements
4. Generate code from the modified AST
5. Return the deobfuscated JavaScript

Sources: [src/index.ts:38-99]()

## Integration Points

The system provides multiple integration points for users:

```mermaid
graph TD
    Library["JavaScript Library<br>import { deobfuscate } from 'js-deobfuscator'"] --> API["deobfuscate() API"]
    CLI["Command Line Interface<br>js-deobfuscator -i input.js -o output.js"] --> API
    Web["Web Interface<br>deobfuscate.io"] --> API
    
    API --> DeobfuscationPipeline["Deobfuscation Pipeline"]
```
**Diagram 8: System Integration Points**

This architecture allows the same core functionality to be used in different contexts, from programmatic usage to interactive web interfaces.

Sources: [README.md:217-234]()

## Architecture Characteristics

The JavaScript deobfuscator demonstrates several key architectural characteristics:

| Characteristic | Implementation |
|----------------|----------------|
| Modularity | Each deobfuscation technique is implemented as a separate `Modification` class |
| Pipeline Processing | Modifications are applied in sequence, with each step potentially enabling further optimizations |
| Configuration Driven | Fine-grained configuration options allow users to customize the deobfuscation process |
| Multiple Interfaces | The system can be used as a library, via CLI, or through a web interface |
| Extensibility | New modification types can be added by extending the `Modification` base class |

Sources: [src/index.ts:49-91](), [README.md:14-22]()

## Summary

The JavaScript deobfuscator features a well-structured, modular architecture centered around an Abstract Syntax Tree transformation pipeline. Its design allows for easy extension with new deobfuscation techniques while providing fine-grained control over which transformations are applied. The system is accessible through multiple interfaces, making it versatile for different usage scenarios.

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/index.ts](src/index.ts)
- [src/modification.ts](src/modification.ts)
- [src/modifications/expressions/stringDecoder.ts](src/modifications/expressions/stringDecoder.ts)

</details>



The Core System serves as the central orchestration layer of the JavaScript deobfuscator, providing the main entry points and foundational logic for transforming obfuscated JavaScript into readable code. This page documents the primary components that drive the deobfuscation process.

For information about specific configuration options, see [Configuration System](#2.1). For details about command-line usage, see [CLI Interface](#2.2). For in-depth documentation on specific deobfuscation techniques, see [Deobfuscation Pipeline](#3).

## Main Entry Point: deobfuscate()

The central entry point of the deobfuscator is the `deobfuscate()` function defined in `src/index.ts`. This function accepts obfuscated JavaScript code and returns the deobfuscated result.

```mermaid
flowchart TD
    Input["Input: Obfuscated JS"] --> Deobfuscate["deobfuscate()"]
    Config["Optional Config"] --> Deobfuscate
    Deobfuscate --> Parse["Parse to AST<br>(parseModule/parseScript)"]
    Parse --> BuildPipeline["Build Modification Pipeline"]
    BuildPipeline --> ExecutePipeline["Execute Pipeline<br>(modification.execute())"]
    ExecutePipeline --> Cleanup["Clean AST<br>(CleanupHelper.cleanup())"]
    Cleanup --> Generate["Generate Code<br>(codeGen)"]
    Generate --> Output["Output: Deobfuscated JS"]
```

### Function Signature

```
export function deobfuscate(source: string, parsedConfig?: Partial<Config>): string
```

The function's implementation follows these key steps:

1. Merge the provided configuration with default values
2. Parse the source code into an AST using Shift-parser
3. Construct a modification pipeline based on enabled configuration options
4. Execute each modification in sequence
5. Clean up the AST by removing empty statements
6. Generate and return the deobfuscated code

Sources: [src/index.ts:44-99]()

## Default Configuration

The Core System defines a comprehensive default configuration that enables most deobfuscation techniques while keeping a few optional ones disabled.

```mermaid
classDiagram
    class "defaultConfig" {
        +verbose: false
        +isModule: false
    }
    
    class "arrays" {
        +unpackArrays: true
        +removeArrays: true
    }
    
    class "proxyFunctions" {
        +replaceProxyFunctions: true
        +removeProxyFunctions: true
    }
    
    class "expressions" {
        +simplifyExpressions: true
        +removeDeadBranches: true
        +undoStringOperations: true
    }
    
    class "miscellaneous" {
        +beautify: true
        +simplifyProperties: true
        +renameHexIdentifiers: false
    }
    
    "defaultConfig" *-- "arrays"
    "defaultConfig" *-- "proxyFunctions" 
    "defaultConfig" *-- "expressions"
    "defaultConfig" *-- "miscellaneous"
```

The default configuration values are:

| Category | Option | Default Value | Purpose |
|----------|--------|---------------|---------|
| Root | `verbose` | `false` | Enable detailed logging |
| Root | `isModule` | `false` | Parse input as ES module |
| Arrays | `unpackArrays` | `true` | Unpack array-based obfuscation |
| Arrays | `removeArrays` | `true` | Remove arrays after unpacking |
| ProxyFunctions | `replaceProxyFunctions` | `true` | Replace proxy function calls |
| ProxyFunctions | `removeProxyFunctions` | `true` | Remove proxy functions after replacement |
| Expressions | `simplifyExpressions` | `true` | Simplify complex expressions |
| Expressions | `removeDeadBranches` | `true` | Remove unreachable code branches |
| Expressions | `undoStringOperations` | `true` | Decode obfuscated strings |
| Miscellaneous | `beautify` | `true` | Format output code |
| Miscellaneous | `simplifyProperties` | `true` | Simplify property access |
| Miscellaneous | `renameHexIdentifiers` | `false` | Rename hexadecimal variable names |

Sources: [src/index.ts:15-36](), [src/config.ts:1-30]()

## The Abstract Modification Class

The foundation of the modification pipeline is the abstract `Modification` class. This class provides a common interface that all concrete modifications implement.

```mermaid
classDiagram
    class "Modification" {
        <<abstract>>
        +string name
        +Shift.Script ast
        +constructor(name, ast)
        +execute()* void
    }
    
    "Modification" <|-- "ProxyRemover"
    "Modification" <|-- "ExpressionSimplifier"
    "Modification" <|-- "ArrayUnpacker"
    "Modification" <|-- "DeadBranchRemover"
    "Modification" <|-- "PropertySimplifier"
    "Modification" <|-- "StringDecoder"
    "Modification" <|-- "VariableRenamer"
```

The `Modification` class:
- Stores a `name` property used for logging and identification
- Holds a reference to the `ast` being modified
- Defines an abstract `execute()` method that all concrete modifications must implement

This design allows all modifications to be handled consistently in the pipeline and enables the Core System to execute them in a uniform way.

Sources: [src/modification.ts:3-21]()

## Modification Pipeline Construction

One of the key responsibilities of the Core System is to build the modification pipeline based on the configuration.

```mermaid
flowchart TD
    Config["Configuration"] --> BuildPipeline["Build Pipeline"]
    
    subgraph "Pipeline Construction"
        direction TB
        CheckProxy["config.proxyFunctions.replaceProxyFunctions?"] --> |"true"| AddProxy["Add ProxyRemover"]
        CheckExpr["config.expressions.simplifyExpressions?"] --> |"true"| AddExpr["Add ExpressionSimplifier"]
        CheckArray["config.arrays.unpackArrays?"] --> |"true"| AddArray["Add ArrayUnpacker"]
        CheckExpr2["config.expressions.simplifyExpressions?"] --> |"true"| AddExpr2["Add ExpressionSimplifier (2nd pass)"]
        CheckBranch["config.expressions.removeDeadBranches?"] --> |"true"| AddBranch["Add DeadBranchRemover"]
        CheckProp["config.miscellaneous.simplifyProperties?"] --> |"true"| AddProp["Add PropertySimplifier"]
        CheckString["config.expressions.undoStringOperations?"] --> |"true"| AddString["Add StringDecoder"]
        CheckRename["config.miscellaneous.renameHexIdentifiers?"] --> |"true"| AddRename["Add VariableRenamer"]
    end
    
    BuildPipeline --> Pipeline["modifications array"]
```

The pipeline construction follows a conditional pattern where each modification is added only if its corresponding configuration option is enabled:

```
if (config.proxyFunctions.replaceProxyFunctions) {
    modifications.push(new ProxyRemover(ast, config.proxyFunctions.removeProxyFunctions));
}
```

A notable aspect of the pipeline is that the `ExpressionSimplifier` is added twice when enabled - once before and once after array unpacking. This strategic order is essential because array unpacking often reveals new expressions that can be further simplified.

Sources: [src/index.ts:49-82]()

## Pipeline Execution

After constructing the modification pipeline, the Core System executes each modification in sequence.

```mermaid
sequenceDiagram
    participant "deobfuscate()" as Core
    participant "modifications[]" as Mods
    participant "ProxyRemover" as M1
    participant "ExpressionSimplifier" as M2
    participant "ArrayUnpacker" as M3
    participant "CleanupHelper" as CH
    participant "codeGen()" as CG
    
    Core->>Mods: Build modifications array
    
    loop For each modification
        Core->>Core: Log if verbose mode
        
        alt ProxyRemover
            Core->>M1: execute()
            M1->>M1: findProxyFunctions()
            M1->>M1: findAliases()
            M1->>M1: replaceProxyFunctionUsages()
            M1->>M1: removeProxyFunctions()
            M1-->>Core: AST modified
        else ExpressionSimplifier
            Core->>M2: execute()
            M2->>M2: simplifyExpressions()
            M2-->>Core: AST modified
        else ArrayUnpacker
            Core->>M3: execute()
            M3->>M3: findArrays()
            M3->>M3: unpackArrays()
            M3->>M3: removeArrays()
            M3-->>Core: AST modified
        else Other modifications
            Core->>Mods: execute()
            Mods-->>Core: AST modified
        end
    end
    
    Core->>CH: cleanup(ast)
    CH-->>Core: Empty statements removed
    
    Core->>CG: codeGen(ast, ...)
    CG-->>Core: Return deobfuscated code
```

The execution process:
1. For each modification in the pipeline:
   - If verbose logging is enabled, log which modification is being executed
   - Call the modification's `execute()` method
2. After all modifications are executed, clean up the AST with `CleanupHelper.cleanup(ast)`
3. Generate the final code using the Shift code generator

Sources: [src/index.ts:84-98]()

## Post-Processing and Code Generation

After the modification pipeline has been executed, the Core System performs two final steps:

1. **AST Cleanup**: The `CleanupHelper.cleanup(ast)` method is called to remove empty statements and other artifacts from the AST.

2. **Code Generation**: The modified AST is converted back to JavaScript code using the Shift code generator. If the `beautify` option is enabled, the `FormattedCodeGen` generator is used to produce formatted code.

```
const output = config.miscellaneous.beautify
    ? codeGen(ast, new FormattedCodeGen())
    : codeGen(ast);
```

Sources: [src/index.ts:93-97]()

## String Decoder Example

To illustrate how the Core System interacts with a specific modification, let's look at the `StringDecoder` which is one of the modifications in the pipeline.

```mermaid
flowchart TD
    Core["Core: deobfuscate()"] --> |"creates"| SD["StringDecoder(ast)"]
    Core --> |"calls"| Exec["StringDecoder.execute()"]
    
    subgraph "StringDecoder Execution Flow"
        Exec --> Find["findStringEncodingFunction()"]
        Find --> Undo["undoStringOperations()"]
        
        Undo --> |"traverses AST"| Check["Check string patterns"]
        
        Check --> Rev["isReversedString()<br>\"dlroW olleH\".split(\"\").reverse().join(\"\")"]
        Check --> Char["isCharCodesString()<br>String.fromCharCode(72,101,108,108,111)"]
        Check --> XOR["isStringEncodingFunctionCall()<br>_0x6f26a(\"65.108.101.101.102\")"]
        
        Rev --> |"replace with"| DecRev["\"Hello World\""]
        Char --> |"replace with"| DecChar["\"Hello\""]
        XOR --> |"replace with"| DecXOR["decoded string"]
    end
    
    Exec --> |"AST modified"| Core
```

The `StringDecoder` integrates with the Core System as follows:

1. Core System creates a `StringDecoder` instance when its configuration option is enabled
2. Core System calls the `execute()` method during pipeline execution
3. `StringDecoder` performs its specific logic:
   - Searches for string encoding functions in the AST
   - Traverses the AST to find patterns of obfuscated strings
   - Replaces obfuscated strings with their decoded equivalents
4. The modifications are applied directly to the AST
5. Control returns to the Core System, which proceeds with the next modification

This pattern applies to all modifications in the pipeline, allowing the Core System to orchestrate the deobfuscation process without needing to understand the specific techniques used by each modification.

Sources: [src/modifications/expressions/stringDecoder.ts:26-208]()

## Summary

The Core System is the central orchestration layer of the JavaScript deobfuscator. Its primary responsibilities are:

1. Providing the main entry point (`deobfuscate()` function)
2. Defining the default configuration
3. Building and executing the modification pipeline
4. Cleaning up the AST after modifications
5. Generating the deobfuscated code

The design follows solid software engineering principles:
- Separation of concerns between the core system and the individual modifications
- A common interface for all modifications through the abstract `Modification` class
- Configurability through a comprehensive configuration system
- Pipeline-based processing for applying multiple transformations in sequence

This architecture makes the deobfuscator both flexible and extensible, allowing it to handle a wide variety of obfuscation techniques while providing a consistent interface for users.

Sources: [src/index.ts:1-100](), [src/modification.ts:1-22]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config.ts](src/config.ts)
- [src/modifications/expressions/stringDecoder.ts](src/modifications/expressions/stringDecoder.ts)

</details>



This page documents the configuration system of the JavaScript Deobfuscator, which allows users to control which deobfuscation techniques are applied during processing. The configuration system provides fine-grained control over each individual deobfuscation feature, enabling users to customize the deobfuscation process for their specific needs.

For information about using the configuration system through the CLI, see [CLI Interface](#2.2).

## Configuration Interface Structure

The JavaScript Deobfuscator uses a hierarchical configuration object that groups related settings into logical categories. The top-level configuration interface is defined in `config.ts`.

```mermaid
classDiagram
    class "Config" {
        +boolean verbose
        +boolean isModule
        +ArraysConfig arrays
        +ProxyFunctionsConfig proxyFunctions
        +ExpressionsConfig expressions
        +MiscellaneousConfig miscellaneous
    }
    
    class "ArraysConfig" {
        +boolean unpackArrays
        +boolean removeArrays
    }
    
    class "ProxyFunctionsConfig" {
        +boolean replaceProxyFunctions
        +boolean removeProxyFunctions
    }
    
    class "ExpressionsConfig" {
        +boolean simplifyExpressions
        +boolean removeDeadBranches
        +boolean undoStringOperations
    }
    
    class "MiscellaneousConfig" {
        +boolean beautify
        +boolean simplifyProperties
        +boolean renameHexIdentifiers
    }
    
    "Config" *-- "ArraysConfig" : contains
    "Config" *-- "ProxyFunctionsConfig" : contains
    "Config" *-- "ExpressionsConfig" : contains
    "Config" *-- "MiscellaneousConfig" : contains
```

Sources: [src/config.ts:1-30]()

### Top-Level Options

| Option | Type | Description |
|--------|------|-------------|
| `verbose` | boolean | When enabled, outputs detailed logs during deobfuscation |
| `isModule` | boolean | When enabled, parses the input as an ECMAScript module |

### Arrays Configuration

The `arrays` property contains settings for controlling array-related deobfuscation features:

| Option | Type | Description |
|--------|------|-------------|
| `unpackArrays` | boolean | When enabled, unpacks array literals and replaces references to them with their actual values |
| `removeArrays` | boolean | When enabled, removes array declarations after unpacking |

### Proxy Functions Configuration

The `proxyFunctions` property contains settings for handling proxy function detection and removal:

| Option | Type | Description |
|--------|------|-------------|
| `replaceProxyFunctions` | boolean | When enabled, replaces calls to proxy functions with direct calls to their target |
| `removeProxyFunctions` | boolean | When enabled, removes proxy function declarations after replacing their calls |

### Expressions Configuration

The `expressions` property contains settings for various expression manipulation features:

| Option | Type | Description |
|--------|------|-------------|
| `simplifyExpressions` | boolean | When enabled, simplifies arithmetic and string expressions |
| `removeDeadBranches` | boolean | When enabled, eliminates unreachable code branches |
| `undoStringOperations` | boolean | When enabled, decodes obfuscated strings (e.g., reversed strings, character code strings) |

### Miscellaneous Configuration

The `miscellaneous` property contains additional deobfuscation features:

| Option | Type | Description |
|--------|------|-------------|
| `beautify` | boolean | When enabled, formats the output code to be more readable |
| `simplifyProperties` | boolean | When enabled, converts computed member expressions to static ones when possible |
| `renameHexIdentifiers` | boolean | When enabled, renames obfuscated hexadecimal variable names to more readable names |

Sources: [src/config.ts:1-30](), [README.md:194-214]()

## How Configuration Controls the Deobfuscation Pipeline

The configuration system directly influences which modification steps are executed in the deobfuscation pipeline. Each option typically corresponds to one or more modification classes in the system.

```mermaid
flowchart TD
    subgraph "Configuration"
        Config["Config Object"]
        ArraysConfig["arrays: ArraysConfig"]
        ProxyConfig["proxyFunctions: ProxyFunctionsConfig"]
        ExpressionsConfig["expressions: ExpressionsConfig"]
        MiscConfig["miscellaneous: MiscellaneousConfig"]
        
        Config --> ArraysConfig
        Config --> ProxyConfig
        Config --> ExpressionsConfig
        Config --> MiscConfig
    end
    
    subgraph "Modification Pipeline"
        Pipeline["ModificationPipeline"]
        ProxyRemover["ProxyRemover"]
        ExpressionSimplifier["ExpressionSimplifier"]
        ArrayUnpacker["ArrayUnpacker"]
        DeadBranchRemover["DeadBranchRemover"]
        PropertySimplifier["PropertySimplifier"]
        StringDecoder["StringDecoder"]
        VariableRenamer["VariableRenamer"]
        
        Pipeline --> ProxyRemover
        Pipeline --> ExpressionSimplifier
        Pipeline --> ArrayUnpacker
        Pipeline --> DeadBranchRemover
        Pipeline --> PropertySimplifier
        Pipeline --> StringDecoder
        Pipeline --> VariableRenamer
    end
    
    ProxyConfig ---> |"controls"| ProxyRemover
    ArraysConfig ---> |"controls"| ArrayUnpacker
    ExpressionsConfig ---> |"controls"| ExpressionSimplifier
    ExpressionsConfig ---> |"controls"| DeadBranchRemover
    ExpressionsConfig ---> |"controls"| StringDecoder
    MiscConfig ---> |"controls"| PropertySimplifier
    MiscConfig ---> |"controls"| VariableRenamer
```

Sources: [src/config.ts:1-30](), [README.md:194-214](), [src/modifications/expressions/stringDecoder.ts:1-240]()

## Configuration to Modification Mapping

The following table shows the relationship between configuration options and the specific modification classes they control:

| Configuration Option | Controls Modification | Description |
|----------------------|----------------------|-------------|
| `arrays.unpackArrays` | `ArrayUnpacker` | Unpacks array contents |
| `arrays.removeArrays` | `ArrayUnpacker` | Removes array declarations |
| `proxyFunctions.replaceProxyFunctions` | `ProxyRemover` | Replaces proxy function calls |
| `proxyFunctions.removeProxyFunctions` | `ProxyRemover` | Removes proxy function declarations |
| `expressions.simplifyExpressions` | `ExpressionSimplifier` | Simplifies arithmetic and string expressions |
| `expressions.removeDeadBranches` | `DeadBranchRemover` | Removes unreachable code |
| `expressions.undoStringOperations` | `StringDecoder` | Decodes obfuscated strings |
| `miscellaneous.simplifyProperties` | `PropertySimplifier` | Converts computed to static member expressions |
| `miscellaneous.renameHexIdentifiers` | `VariableRenamer` | Renames obfuscated variables |

Sources: [src/config.ts:1-30](), [src/modifications/expressions/stringDecoder.ts:1-240]()

## Default Configuration

When no custom configuration is provided, the deobfuscator uses sensible defaults that enable most deobfuscation techniques. This provides good results for common obfuscation patterns without requiring users to understand all the available options.

```mermaid
graph TD
    subgraph "Default Configuration Flow"
        Input["User Input"] --> |"No config provided"| DefaultConfig["Default Configuration"]
        DefaultConfig --> |"applies"| Deobfuscate["Deobfuscation Process"]
        Input --> |"Custom config provided"| CustomConfig["Custom Configuration"]
        CustomConfig --> |"overrides"| DefaultConfig
        Deobfuscate --> Output["Deobfuscated Code"]
    end
```

Sources: [README.md:194-214]()

## Configuration Usage Examples

### Programmatic Usage

When using the deobfuscator as a library, you can provide a configuration object:

```javascript
const deobfuscator = require('js-deobfuscator');

const myConfig = {
  verbose: true,
  isModule: false,
  arrays: {
    unpackArrays: true,
    removeArrays: true
  },
  proxyFunctions: {
    replaceProxyFunctions: true,
    removeProxyFunctions: true
  },
  expressions: {
    simplifyExpressions: true,
    removeDeadBranches: true,
    undoStringOperations: true
  },
  miscellaneous: {
    beautify: true,
    simplifyProperties: true,
    renameHexIdentifiers: true
  }
};

const deobfuscated = deobfuscator.deobfuscate(obfuscatedCode, myConfig);
```

### Customizing for Specific Needs

The configuration options allow you to tailor the deobfuscation for specific scenarios. For example, if you only want to simplify expressions and decode strings without modifying arrays or proxy functions:

```javascript
const config = {
  verbose: false,
  isModule: false,
  arrays: {
    unpackArrays: false,
    removeArrays: false
  },
  proxyFunctions: {
    replaceProxyFunctions: false,
    removeProxyFunctions: false
  },
  expressions: {
    simplifyExpressions: true,
    removeDeadBranches: false,
    undoStringOperations: true
  },
  miscellaneous: {
    beautify: true,
    simplifyProperties: false,
    renameHexIdentifiers: false
  }
};
```

Sources: [README.md:194-214]()

## String Decoder Operation Example

The string decoder modification (`StringDecoder`) is controlled by the `expressions.undoStringOperations` configuration option. When enabled, it can decode various types of obfuscated strings:

1. Reversed strings: `"dlroW olleH".split("").reverse().join("")` → `"Hello World"`
2. Character code strings: `String.fromCharCode(72,101,108,108,111)` → `"Hello"`
3. XOR-encoded strings (specific to JavaScript-Obfuscator)

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Pipeline as "Modification Pipeline"
    participant StringDecoder as "StringDecoder"
    participant AST as "Abstract Syntax Tree"
    
    Config->>Pipeline: expressions.undoStringOperations = true
    Pipeline->>StringDecoder: execute()
    StringDecoder->>StringDecoder: findStringEncodingFunction()
    StringDecoder->>StringDecoder: undoStringOperations()
    StringDecoder->>AST: Identify reversed strings
    StringDecoder->>AST: Identify char code strings
    StringDecoder->>AST: Identify XOR encoded strings
    StringDecoder->>AST: Replace with decoded literals
    StringDecoder-->>Pipeline: Return modified AST
```

Sources: [src/modifications/expressions/stringDecoder.ts:1-240]()

## Related Systems

The configuration system connects to several other components in the JavaScript deobfuscator:

1. It interfaces with the [Deobfuscation Pipeline](#3) to control which modifications are applied
2. It's accessed through both the API interface and the [CLI Interface](#2.2)
3. It controls each specific deobfuscation technique's behavior:
   - [Proxy Function Removal](#3.1)
   - [Expression Simplification](#3.2)
   - [Array Unpacking](#3.3)
   - [Variable Renaming](#3.4)
   - [String Decoding](#3.5)
   - [Property Simplification](#3.6)

Sources: [src/config.ts:1-30](), [README.md:194-214]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli.ts](src/cli.ts)

</details>



This page documents the Command-Line Interface (CLI) for the JavaScript deobfuscator. The CLI provides a simple and efficient way to deobfuscate JavaScript files directly from the command line. For information about the configuration options that control deobfuscation behavior, see [Configuration System](#2.1).

## Installation

The CLI can be installed globally using npm:

```bash
npm install -g js-deobfuscator
```

After installation, the `js-deobfuscator` command becomes available system-wide.

Sources: [README.md:217-219]()

## Basic Usage

The basic command structure is:

```bash
js-deobfuscator [options]
```

By default, the CLI will look for a file at `input/source.js`, deobfuscate it, and write the result to `output/output.js`.

Sources: [README.md:220-232]()

## CLI Command Flow

The following diagram illustrates how the CLI processes commands:

```mermaid
graph TD
    UserInput["User Command Input"] --> CommandParsing["program.parse()"]
    CommandParsing --> OptionExtraction["program.opts()"]
    OptionExtraction --> InputValidation["fs.existsSync()"]
    InputValidation --> ReadSource["fs.readFileSync()"]
    ReadSource --> DeobfuscateCall["deobfuscate()"]
    DeobfuscateCall --> WriteOutput["fs.writeFileSync()"]
    WriteOutput --> SuccessMessage["console.info()"]
```

Sources: [src/cli.ts:6-26]()

## CLI Options

The CLI supports the following command-line options:

| Option | Short | Description | Default Value |
|--------|-------|-------------|---------------|
| `--input` | `-i` | The input file to deobfuscate | `input/source.js` |
| `--output` | `-o` | The deobfuscated output file | `output/output.js` |
| `--module` | `-m` | Parse an ESModule | `false` |
| `--help` | `-h` | Display help information | N/A |

Sources: [src/cli.ts:6-10](), [README.md:222-232]()

### Input Option

The `--input` (or `-i`) option specifies the path to the JavaScript file to be deobfuscated:

```bash
js-deobfuscator --input path/to/obfuscated.js
```

If this file doesn't exist, the CLI will display an error message and exit:

```
The input file path/to/obfuscated.js does not exist
```

Sources: [src/cli.ts:8](), [src/cli.ts:16-19]()

### Output Option

The `--output` (or `-o`) option specifies where the deobfuscated JavaScript should be written:

```bash
js-deobfuscator --output path/to/deobfuscated.js
```

Upon successful deobfuscation, the CLI will output:

```
The output file path/to/deobfuscated.js has been created
```

Sources: [src/cli.ts:9](), [src/cli.ts:26]()

### Module Option

The `--module` (or `-m`) flag indicates that the input file should be parsed as an ES module:

```bash
js-deobfuscator --module --input module.js
```

This sets the `isModule` configuration property to `true` when calling the deobfuscator.

Sources: [src/cli.ts:10](), [src/cli.ts:22]()

## Integration with Core System

The following diagram shows how the CLI interfaces with the core deobfuscation system:

```mermaid
graph LR
    CLIModule["cli.ts"] --> CoreDeobfuscator["index.ts: deobfuscate()"]
    CLIModule --> FileSystem["Node.js fs module"]
    CLIModule --> CommandParser["Commander.js"]
    CoreDeobfuscator --> DeobfuscatedCode["Deobfuscated Code"]
    FileSystem --> InputFile["options.input"]
    FileSystem --> OutputFile["options.output"]
    CLIModule --> ConfigObject["Config Object"]
    ConfigObject --> CoreDeobfuscator
```

The CLI is a thin wrapper around the core deobfuscation functionality. It:

1. Uses Commander.js to parse command-line arguments
2. Reads the input file using Node.js File System
3. Creates a configuration object based on the provided options
4. Calls the `deobfuscate` function from the core library
5. Writes the deobfuscated code to the output file

Sources: [src/cli.ts:1-26]()

## Configuration via CLI

The CLI currently only exposes the `--module` flag for configuration. This sets the `isModule` property in the configuration object passed to the deobfuscator:

```javascript
const config = options.isModule ? { isModule: true } : {};
const output = deobfuscate(source, config);
```

For more advanced configuration options, such as controlling specific deobfuscation techniques, see the [Configuration System](#2.1) page.

Sources: [src/cli.ts:22-23]()

## Usage Examples

### Basic Deobfuscation

```bash
js-deobfuscator -i obfuscated.js -o deobfuscated.js
```

### Deobfuscating an ES Module

```bash
js-deobfuscator -i module.js -o deobfuscated-module.js -m
```

### Using Default File Paths

```bash
js-deobfuscator
```

This will use the default input path (`input/source.js`) and default output path (`output/output.js`).

Sources: [README.md:217-235]()

## Integration with Build Tools

The CLI can be integrated into build systems or scripts:

### NPM Scripts

Add to your `package.json`:

```json
{
  "scripts": {
    "deobfuscate": "js-deobfuscator -i src/obfuscated.js -o src/deobfuscated.js"
  }
}
```

Then run with:

```bash
npm run deobfuscate
```

### Shell Scripts

```bash
#!/bin/bash
# Deobfuscate all JavaScript files in a directory
for file in src/*.js; do
  js-deobfuscator -i "$file" -o "${file%.js}.deobfuscated.js"
done
```

## Implementation Details

The CLI implementation is relatively simple and consists of:

1. A shebang line (`#!/usr/bin/env node`) that allows the script to be executed directly
2. Imports for the core deobfuscator, file system, and command parser
3. Command definition using Commander.js
4. Input file validation
5. Source code reading
6. Deobfuscation via the core library
7. Output file writing
8. Success message display

Sources: [src/cli.ts:1-27]()

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/modification.ts](src/modification.ts)

</details>



The Deobfuscation Pipeline is the core transformation system within the JavaScript deobfuscator. It orchestrates a series of code modifications that progressively transform obfuscated JavaScript into more readable, maintainable code. This document explains how the pipeline is structured, the sequence of modifications applied, and how they work together to deobfuscate JavaScript code.

For information about specific deobfuscation techniques, see the individual technique pages: [Proxy Function Removal](#3.1), [Expression Simplification](#3.2), [Array Unpacking](#3.3), [Variable Renaming](#3.4), [String Decoding](#3.5), and [Property Simplification](#3.6).

## Pipeline Architecture

The deobfuscation pipeline follows a linear sequence of transformations, each targeting specific obfuscation techniques. Each transformation is implemented as a "Modification" that operates on an Abstract Syntax Tree (AST) representation of the JavaScript code.

```mermaid
flowchart TB
    subgraph "Deobfuscation Pipeline"
        direction TB
        Obfuscated["Obfuscated JavaScript"] --> Parser["Parse to AST"]
        Parser --> Modifications["Apply Modifications"]
        Modifications --> Cleanup["Clean up AST"]
        Cleanup --> CodeGen["Generate Code"]
        CodeGen --> Deobfuscated["Deobfuscated JavaScript"]
    end

    subgraph "Modification Sequence"
        direction TB
        M1["1. ProxyRemover"] --> 
        M2["2. ExpressionSimplifier (first pass)"] -->
        M3["3. ArrayUnpacker"] -->
        M4["4. ExpressionSimplifier (second pass)"] -->
        M5["5. DeadBranchRemover"] -->
        M6["6. PropertySimplifier"] -->
        M7["7. StringDecoder"] -->
        M8["8. VariableRenamer"]
    end

    Modifications -.- M1
```

Sources: [src/index.ts:44-99]()

### Modification Base Class

All modifications in the pipeline extend the abstract `Modification` class, which provides a common interface:

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +constructor(name, ast)
        +execute()* void
    }

    class ConcreteModification {
        +execute() void
    }

    Modification <|-- ConcreteModification
```

Sources: [src/modification.ts:1-21]()

Each modification implements the `execute()` method to perform its specific transformation on the AST.

## Pipeline Execution Flow

The deobfuscation pipeline is implemented in the main `deobfuscate()` function. Here's how it works:

1. Parse the input JavaScript code into an AST using Shift parser
2. Create modification instances based on configuration
3. Execute each modification in sequence
4. Clean up the AST (remove empty statements)
5. Generate the deobfuscated code from the AST

```mermaid
sequenceDiagram
    participant Client
    participant Deobfuscator as "deobfuscate()"
    participant Parser as "shift-parser"
    participant Mod as "Modifications"
    participant CleanupHelper
    participant CodeGen as "shift-codegen"

    Client->>Deobfuscator: source code + config
    Deobfuscator->>Parser: parse(source)
    Parser-->>Deobfuscator: AST
    
    Deobfuscator->>Mod: create modifications based on config
    
    loop For each modification
        Deobfuscator->>Mod: execute()
        Mod-->>Deobfuscator: modified AST
    end
    
    Deobfuscator->>CleanupHelper: cleanup(ast)
    CleanupHelper-->>Deobfuscator: cleaned AST
    
    Deobfuscator->>CodeGen: codeGen(ast)
    CodeGen-->>Deobfuscator: deobfuscated code
    
    Deobfuscator-->>Client: deobfuscated code
```

Sources: [src/index.ts:44-99]()

## Modification Sequence

The deobfuscation pipeline applies modifications in a specific order designed to maximize effectiveness. Each modification stage builds upon previous stages, sometimes revealing new opportunities for deobfuscation.

| Order | Modification | Purpose | Configuration Flag |
|-------|-------------|---------|-------------------|
| 1 | ProxyRemover | Replaces and optionally removes proxy functions | `proxyFunctions.replaceProxyFunctions` |
| 2 | ExpressionSimplifier (first pass) | Simplifies complex expressions | `expressions.simplifyExpressions` |
| 3 | ArrayUnpacker | Unpacks and optionally removes arrays | `arrays.unpackArrays` |
| 4 | ExpressionSimplifier (second pass) | Simplifies expressions revealed by array unpacking | `expressions.simplifyExpressions` |
| 5 | DeadBranchRemover | Removes unreachable code branches | `expressions.removeDeadBranches` |
| 6 | PropertySimplifier | Simplifies object property access | `miscellaneous.simplifyProperties` |
| 7 | StringDecoder | Decodes obfuscated strings | `expressions.undoStringOperations` |
| 8 | VariableRenamer | Renames hexadecimal identifiers to meaningful names | `miscellaneous.renameHexIdentifiers` |

Sources: [src/index.ts:49-82]()

### Why Sequence Matters

The order of modifications is crucial for effective deobfuscation:

1. **Proxy functions are removed first** because they can obscure the real functionality of the code.
2. **Expression simplification** happens early to resolve basic obfuscations.
3. **Array unpacking** follows to extract literal values from arrays.
4. **Second pass of expression simplification** processes expressions that were previously hidden in arrays.
5. **Dead branch removal** eliminates code that will never execute.
6. **Property simplification** and **string decoding** further clean up the code.
7. **Variable renaming** happens last when the code structure is fully revealed.

This sequence ensures that each modification builds upon the work of previous modifications, progressively revealing the original intent of the code.

Sources: [src/index.ts:63-66](), [src/index.ts:84-91]()

## Implementation Details

The pipeline is implemented in the `deobfuscate()` function in `index.ts`. The function:

1. Merges user-provided configuration with default values
2. Parses the source code into an AST using Shift parser
3. Creates an array of modification instances based on enabled configuration options
4. Executes each modification in sequence
5. Cleans up the AST using the `CleanupHelper`
6. Generates and returns the deobfuscated code

```mermaid
flowchart TD
    Config["Config Object"] -->|"Controls"| ModificationCreation["Modification Creation"]
    
    subgraph "deobfuscate() function"
        Parse["Parse Source to AST"] --> ModificationCreation
        ModificationCreation --> Execute["Execute Modifications"]
        Execute --> Cleanup["Cleanup AST"]
        Cleanup --> Generate["Generate Code"]
    end
    
    subgraph "AST Transformations"
        M1["ProxyRemover"] --> AST1["AST after proxy removal"]
        AST1 --> M2["ExpressionSimplifier"]
        M2 --> AST2["AST after expression simplification"]
        AST2 --> M3["ArrayUnpacker"]
        M3 --> AST3["AST after array unpacking"]
        AST3 --> M4["ExpressionSimplifier (again)"]
        M4 --> AST4["AST after 2nd simplification"]
        AST4 --> M5["DeadBranchRemover"]
        M5 --> AST5["AST after dead branch removal"]
        AST5 --> M6["PropertySimplifier"]
        M6 --> AST6["AST after property simplification"]
        AST6 --> M7["StringDecoder"]
        M7 --> AST7["AST after string decoding"]
        AST7 --> M8["VariableRenamer"]
        M8 --> AST8["Final AST"]
    end
    
    Execute -.- M1
    AST8 --> Cleanup
```

Sources: [src/index.ts:44-99]()

## Configuration Options

The deobfuscation pipeline is highly configurable. Each modification can be enabled or disabled through the configuration object:

```typescript
const defaultConfig: Config = {
    verbose: false,
    isModule: false,
    arrays: {
        unpackArrays: true,
        removeArrays: true
    },
    proxyFunctions: {
        replaceProxyFunctions: true,
        removeProxyFunctions: true
    },
    expressions: {
        simplifyExpressions: true,
        removeDeadBranches: true,
        undoStringOperations: true
    },
    miscellaneous: {
        beautify: true,
        simplifyProperties: true,
        renameHexIdentifiers: false
    }
};
```

Sources: [src/index.ts:15-36]()

For more information about specific configuration options, see the [Configuration System](#2.1) page.

## Related Components

The deobfuscation pipeline relies on several supporting systems:

1. **AST Manipulation**: The [AST Traversal & Manipulation](#4.1) system for navigating and modifying the code structure
2. **Scope Management**: The [Scope Management](#4.2) system for tracking variable scopes
3. **Graph System**: The [Graph System](#4.3) for detecting cycles in proxy functions

These components provide the foundation upon which the deobfuscation pipeline operates.

## Summary

The Deobfuscation Pipeline is the heart of the JavaScript deobfuscator. It applies a carefully sequenced set of transformations to obfuscated code, progressively revealing the original intent and structure of the code. The pipeline is designed to be both effective at deobfuscating common obfuscation techniques and flexible through its configuration options.

---

# Page: Proxy Function Removal

# Proxy Function Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modifications/proxies/proxyFunction.ts](src/modifications/proxies/proxyFunction.ts)
- [src/modifications/proxies/proxyRemover.ts](src/modifications/proxies/proxyRemover.ts)

</details>



## Purpose and Scope

This document explains how the JavaScript deobfuscator identifies and removes proxy functions, a common obfuscation technique. Proxy functions are functions that simply wrap another function call or return a simple expression, adding unnecessary indirection to make code harder to understand. The proxy function removal system detects these functions, replaces their usages with the actual expressions they return, and optionally removes the function declarations.

For information about other deobfuscation techniques, see [Deobfuscation Pipeline](#3).

Sources: [src/modifications/proxies/proxyRemover.ts:11-371](), [src/modifications/proxies/proxyFunction.ts:9-136]()

## System Overview

The proxy function removal system is implemented as a `Modification` that can be applied to the JavaScript AST. It consists of two main components:

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +execute() void
    }
    
    class ProxyRemover {
        -boolean shouldRemoveProxyFunctions
        -Scope globalScope
        -ProxyFunction[] proxyFunctions
        -Set proxyFunctionNames
        -Set cyclicProxyFunctionIds
        -Graph graph
        +execute() void
        -findProxyFunctions() void
        -findAliases() void
        -findCycles() void
        -replaceProxyFunctionUsages() void
        -removeProxyFunctions() void
    }
    
    class ProxyFunction {
        +string id
        +Node node
        +Node parentNode
        +Scope scope
        +string name
        +BindingIdentifier[] params
        +Expression expression
        +getReplacement(Expression[] args) Expression
        -findParameterUsages() Map
        -duplicateExpression() Expression
    }
    
    Modification <|-- ProxyRemover
    ProxyRemover --> ProxyFunction : "creates and manages"
```

**Diagram: Proxy Function Removal Class Structure**

Sources: [src/modifications/proxies/proxyRemover.ts:11-40](), [src/modifications/proxies/proxyFunction.ts:9-42]()

## Workflow

The proxy function removal process follows a specific sequence of operations:

```mermaid
flowchart TD
    A["Start"] --> B["1. Find Proxy Functions"]
    B --> C["2. Find Aliases"]
    C --> D["3. Find Cycles"]
    D --> E["4. Replace Proxy Function Usages"]
    E --> F{"Remove Proxy Functions?"}
    F -->|"Yes"| G["5. Remove Proxy Functions"]
    F -->|"No"| H["End"]
    G --> H
```

**Diagram: Proxy Function Removal Workflow**

Sources: [src/modifications/proxies/proxyRemover.ts:45-54]()

## Detection of Proxy Functions

The system identifies proxy functions by looking for functions that simply return an expression without performing any complex operations. A function is considered a proxy function if:

1. It's a function declaration or a variable declaration with a function expression
2. It has a single return statement with an expression
3. The returned expression is a simple expression (call, binary, unary, computed member, identifier, or literal)
4. It doesn't contain any scoping constructs (blocks or function bodies) within the returned expression

```mermaid
flowchart TD
    subgraph "Proxy Function Detection"
        direction LR
        A["Traverse AST"] --> B{"Is node a function<br>declaration?"}
        B -->|"Yes"| C{"Has single return<br>statement?"}
        B -->|"No"| F{"Is node a function<br>expression variable<br>declaration?"}
        
        C -->|"Yes"| D{"Return expression is<br>simple?"}
        C -->|"No"| E["Not a proxy function"]
        
        D -->|"Yes"| K{"Contains no<br>scoping nodes?"}
        D -->|"No"| E
        
        K -->|"Yes"| G["Create ProxyFunction<br>object and record it"]
        K -->|"No"| E
        
        F -->|"Yes"| H{"Has single return<br>statement?"}
        F -->|"No"| E
        
        H -->|"Yes"| I{"Return expression is<br>simple?"}
        H -->|"No"| E
        
        I -->|"Yes"| J{"Contains no<br>scoping nodes?"}
        I -->|"No"| E
        
        J -->|"Yes"| G
        J -->|"No"| E
    end
```

**Diagram: Proxy Function Detection Logic**

Sources: [src/modifications/proxies/proxyRemover.ts:59-112](), [src/modifications/proxies/proxyRemover.ts:289-348]()

## Alias Detection

After identifying proxy functions, the system searches for aliases—variables assigned to existing proxy functions. These aliases are treated as equivalent to the original proxy functions.

```mermaid
flowchart TD
    A["Start Alias Detection"] --> B["Traverse AST"]
    B --> C{"Is node a variable<br>declarator?"}
    C -->|"No"| B
    C -->|"Yes"| D{"Is init an<br>identifier?"}
    D -->|"No"| B
    D -->|"Yes"| E{"Is init name a<br>known proxy function?"}
    E -->|"No"| B
    E -->|"Yes"| F["Register new name as<br>alias for proxy function"]
    F --> G["Remove alias<br>declaration node"]
    G --> B
```

**Diagram: Alias Detection Process**

Sources: [src/modifications/proxies/proxyRemover.ts:118-148](), [src/modifications/proxies/proxyRemover.ts:350-362]()

## Cycle Detection

The system builds a graph of proxy function calls to detect cycles—situations where proxy functions call each other in a loop. Functions involved in cycles are excluded from replacement to prevent infinite recursion.

```mermaid
flowchart TD
    A["Start Cycle Detection"] --> B["Create directed graph<br>of function calls"]
    B --> C["For each proxy function"]
    C --> D["Find calls to other<br>proxy functions"]
    D --> E["Add edges to graph"]
    E --> F{"More proxy functions?"}
    F -->|"Yes"| C
    F -->|"No"| G["Search for cycles<br>using DFS"]
    G --> H["Mark functions in<br>cycles for exclusion"]
```

**Diagram: Cycle Detection Process**

Sources: [src/modifications/proxies/proxyRemover.ts:154-225]()

## Proxy Function Replacement

For each call to a proxy function, the system replaces it with the expression that the proxy function would return, with appropriate parameter substitution.

```mermaid
flowchart TD
    A["Start Replacement"] --> B["Traverse AST"]
    B --> C{"Is node a function call?"}
    C -->|"No"| H
    C -->|"Yes"| D{"Is callee a proxy function?"}
    D -->|"No"| H
    D -->|"Yes"| E{"Is function in a cycle?"}
    E -->|"Yes"| H
    E -->|"No"| F["Get replacement expression<br>with parameters substituted"]
    F --> G["Replace call node<br>with expression"]
    G --> H{"More nodes?"}
    H -->|"Yes"| B
    H -->|"No"| I["End"]
```

**Diagram: Proxy Function Replacement Process**

Sources: [src/modifications/proxies/proxyRemover.ts:232-271](), [src/modifications/proxies/proxyFunction.ts:48-66]()

## Detailed Parameter Substitution

When replacing a proxy function call, the parameters from the call must be correctly substituted into the return expression:

```mermaid
flowchart LR
    subgraph "Parameter Substitution"
        direction TD
        A["Create duplicate of<br>return expression"] --> B["Find all parameter<br>usages in expression"]
        B --> C["For each parameter,<br>replace with argument"]
        C --> D["Return substituted<br>expression"]
    end
```

**Diagram: Parameter Substitution Process**

Sources: [src/modifications/proxies/proxyFunction.ts:48-66](), [src/modifications/proxies/proxyFunction.ts:73-103]()

## Function Removal

If configured to do so, the system removes proxy function declarations after replacing all their usages:

```mermaid
flowchart TD
    A["Start Removal"] --> B["For each proxy function<br>in the scope"]
    B --> C{"Is function in a cycle?"}
    C -->|"Yes"| F{"More functions?"}
    C -->|"No"| D["Remove function node<br>from AST"]
    D --> F
    F -->|"Yes"| B
    F -->|"No"| G["Process child scopes"]
    G --> H["End"]
```

**Diagram: Proxy Function Removal Process**

Sources: [src/modifications/proxies/proxyRemover.ts:276-287]()

## Technical Implementation Details

### ProxyRemover Class

The main class responsible for handling the proxy function removal process:

- Extends the `Modification` abstract class
- Maintains a registry of proxy functions and their names
- Uses a graph data structure to detect cycles in proxy function calls
- Uses a scope system to properly handle variable visibility

### ProxyFunction Class

Represents a detected proxy function:

- Stores information about the function's name, parameters, and return expression
- Provides functionality to generate replacements for calls to the proxy function
- Handles parameter substitution in the replacement expression

### Configuration Options

The proxy function removal system can be configured with the following options:

| Option | Description |
|--------|-------------|
| `replaceProxyFunctions` | Whether to replace proxy function calls with their expressions (default: true) |
| `removeProxyFunctions` | Whether to remove proxy function declarations after replacing their usages (default: true) |

Sources: [src/modifications/proxies/proxyRemover.ts:32-35](), [src/modifications/proxies/proxyRemover.ts:51-53]()

## Example Scenarios

### Simple Proxy Function

```javascript
// Before deobfuscation
function a(x) {
    return x * 2;
}
var result = a(10);

// After deobfuscation
var result = 10 * 2;
```

### Proxy Function Chain

```javascript
// Before deobfuscation
function a(x) {
    return x * 2;
}
function b(y) {
    return a(y + 1);
}
var result = b(5);

// After deobfuscation
var result = (5 + 1) * 2;
```

### Cyclic Proxy Functions

```javascript
// Before deobfuscation
function a(x) {
    return x == 0 ? 1 : b(x - 1);
}
function b(y) {
    return a(y);
}
var result = a(5);

// After deobfuscation (cyclic functions are preserved)
function a(x) {
    return x == 0 ? 1 : b(x - 1);
}
function b(y) {
    return a(y);
}
var result = a(5);
```

Sources: [src/modifications/proxies/proxyRemover.ts:289-348](), [src/modifications/proxies/proxyFunction.ts:48-66]()

---

# Page: Expression Simplification

# Expression Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modifications/expressions/expressionSimplifier.ts](src/modifications/expressions/expressionSimplifier.ts)

</details>



## Overview

Expression Simplification is a critical component in the JavaScript deobfuscator that focuses on identifying and evaluating expressions whose values can be determined at deobfuscation time. This process converts complex expressions into their simplified equivalents, improving code readability and enabling further deobfuscation steps.

For information about other deobfuscation techniques, see [Deobfuscation Pipeline](#3).

Sources: [src/modifications/expressions/expressionSimplifier.ts:1-296]()

## Purpose & Role

JavaScript obfuscators often create unnecessarily complex expressions to hide the original code's intent. The Expression Simplifier:

- Reduces complex mathematical and logical expressions to their simplified form
- Evaluates constant expressions at deobfuscation time
- Prepares the code for further transformations like Array Unpacking and String Decoding
- Improves readability by replacing obfuscated expressions with their computed values

For example, an obfuscated code might contain `(5 * 10) + (2 ** 3)` instead of simply `58`. The Expression Simplifier evaluates such expressions and replaces them with their computed values.

Sources: [src/modifications/expressions/expressionSimplifier.ts:6-45]()

## Position in Deobfuscation Pipeline

Expression Simplification is applied twice in the deobfuscation pipeline - first as an initial simplification pass, and then again after array unpacking to further simplify any expressions that may have been revealed.

```mermaid
flowchart TD
    subgraph "Deobfuscation Pipeline"
        direction LR
        start["Obfuscated Code"] --> parse["Parse to AST"]
        parse --> pr["ProxyRemover"]
        pr --> es1["ExpressionSimplifier (First Pass)"]
        es1 --> au["ArrayUnpacker"]
        au --> es2["ExpressionSimplifier (Second Pass)"]
        es2 --> dbr["DeadBranchRemover"]
        dbr --> ps["PropertySimplifier"]
        ps --> sd["StringDecoder"]
        sd --> vr["VariableRenamer"]
        vr --> end["Deobfuscated Code"]
    end
```

Two passes of Expression Simplification are necessary because:
1. The first pass handles obvious simplifications in the original code
2. After array unpacking, new expressions may be exposed (from array elements) that need simplification
3. This sequential approach maximizes the effectiveness of each deobfuscation stage

Sources: [src/modifications/expressions/expressionSimplifier.ts:47-52]()

## Supported Expression Types

The Expression Simplifier handles two main categories of expressions:

```mermaid
classDiagram
    class "Expression Types" {
        Simplifiable Expressions
    }
    
    class "Unary Expressions" {
        - "-" (negation)
        - "+" (unary plus)
        - "!" (logical NOT)
        - "~" (bitwise NOT)
        - "typeof"
        - "void"
    }
    
    class "Binary Expressions" {
        - Comparison: "==", "!=", "===", "!=="
        - Relational: "<", "<=", ">", ">="
        - Bitwise: "<<", ">>", ">>>", "|", "^", "&"
        - Arithmetic: "+", "-", "*", "/", "%", "**"
    }
    
    "Expression Types" --> "Unary Expressions"
    "Expression Types" --> "Binary Expressions"
```

Sources: [src/modifications/expressions/expressionSimplifier.ts:8-37]()

## Simplification Process

The Expression Simplifier works by recursively evaluating expressions whose operands are constants or other simplifiable expressions.

```mermaid
flowchart TD
    start["Start Simplification"] --> traverse["Traverse AST"]
    traverse --> expressionNode["Find Expression Node"]
    expressionNode --> checkType{"Check Node Type"}
    checkType -->|"Binary Expression"| binary["Process Binary Expression"]
    checkType -->|"Unary Expression"| unary["Process Unary Expression"]
    
    binary --> simplifyOperands["Simplify Left and Right Operands"]
    unary --> simplifyOperand["Simplify Operand"]
    
    simplifyOperands --> canResolve1{"Can Resolve Both Operands?"}
    simplifyOperand --> canResolve2{"Can Resolve Operand?"}
    
    canResolve1 -->|"Yes"| evaluate1["Evaluate Expression"]
    canResolve1 -->|"No"| nextNode1["Continue to Next Node"]
    
    canResolve2 -->|"Yes"| evaluate2["Evaluate Expression"]
    canResolve2 -->|"No"| nextNode2["Continue to Next Node"]
    
    evaluate1 --> replace1["Replace with Simplified Node"]
    evaluate2 --> replace2["Replace with Simplified Node"]
    
    replace1 --> nextNode1
    replace2 --> nextNode2
    
    nextNode1 --> expressionNode
    nextNode2 --> expressionNode
```

Sources: [src/modifications/expressions/expressionSimplifier.ts:57-71](), [src/modifications/expressions/expressionSimplifier.ts:77-88]()

## Simplification Logic

### Unary Expression Simplification

For unary expressions (like `-5` or `!true`), the simplifier:

1. Checks if the operator is resolvable (belongs to the `RESOLVABLE_UNARY_OPERATORS` set)
2. Recursively simplifies the operand
3. If the operand is resolvable (a literal or other constant value), applies the unary operation
4. Converts the result back to an AST expression node

Special handling is applied to negative numeric literals to preserve their representation.

Sources: [src/modifications/expressions/expressionSimplifier.ts:94-113](), [src/modifications/expressions/expressionSimplifier.ts:155-170]()

### Binary Expression Simplification

For binary expressions (like `5 + 3` or `x < 10`), the simplifier:

1. Checks if the operator is resolvable (belongs to the `RESOLVABLE_BINARY_OPERATORS` set)
2. Recursively simplifies both the left and right operands
3. If both operands are resolvable, applies the binary operation
4. Converts the result back to an AST expression node

The simplifier also handles special cases, such as converting double negations (`- -a`) to positive expressions (`+a`).

Sources: [src/modifications/expressions/expressionSimplifier.ts:119-147](), [src/modifications/expressions/expressionSimplifier.ts:179-222]()

## Resolvable Expressions

An important concept in the Expression Simplifier is the notion of "resolvable expressions" - expressions whose values can be determined at deobfuscation time:

```mermaid
classDiagram
    class "ResolvableExpression" {
        Expressions with deterministic values
    }
    
    class "Literal" {
        - LiteralNumericExpression
        - LiteralStringExpression
        - LiteralBooleanExpression
        - LiteralNullExpression
    }
    
    class "SpecialExpressions" {
        - Negative number (UnaryExpression with "-")
        - undefined (IdentifierExpression)
        - Empty array (ArrayExpression with no elements)
        - Empty object (ObjectExpression with no properties)
    }
    
    "ResolvableExpression" --> "Literal"
    "ResolvableExpression" --> "SpecialExpressions"
```

The ability to identify resolvable expressions allows the simplifier to make safe transformations without changing code behavior.

Sources: [src/modifications/expressions/expressionSimplifier.ts:278-285](), [src/modifications/expressions/expressionSimplifier.ts:298-304]()

## Technical Implementation Details

### Value Conversion

The Expression Simplifier needs to convert between JavaScript runtime values and AST nodes:

1. `getResolvableExpressionValue()` - Extracts primitive values from AST nodes
2. `convertValueToExpression()` - Converts JavaScript values back to AST nodes

This bidirectional conversion enables the system to evaluate expressions and represent the results in the AST.

For example, when simplifying `5 + 3`:
- The numeric literals are converted to values `5` and `3`
- The addition is performed, resulting in `8`
- The value `8` is converted back to a `LiteralNumericExpression` node with value `8`

Sources: [src/modifications/expressions/expressionSimplifier.ts:229-248](), [src/modifications/expressions/expressionSimplifier.ts:255-270]()

### AST Traversal and Replacement

The Expression Simplifier uses the AST traversal system (covered in [AST Traversal & Manipulation](#4.1)) to:

1. Identify expression nodes in the AST
2. Apply simplification logic to those nodes
3. Replace original expressions with simplified versions

The `TraversalHelper.replaceNode()` method is used to swap out complex expressions with their simplified forms while preserving the overall structure of the AST.

Sources: [src/modifications/expressions/expressionSimplifier.ts:60-70]()

## Example Transformation

Here's an example of how the Expression Simplifier transforms code:

| Before Simplification | After Simplification |
|-----------------------|----------------------|
| `(5 + 3) * 2` | `16` |
| `"hello" + " " + "world"` | `"hello world"` |
| `5 < 10` | `true` |
| `!false` | `true` |
| `- -42` | `42` |
| `void 0` | `undefined` |

This transformation both improves readability and enables further deobfuscation steps by revealing the actual values used in the code.

Sources: [src/modifications/expressions/expressionSimplifier.ts:155-170](), [src/modifications/expressions/expressionSimplifier.ts:179-222]()

---

# Page: Array Unpacking

# Array Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modifications/arrays/arrayUnpacker.ts](src/modifications/arrays/arrayUnpacker.ts)

</details>



## Purpose and Scope

This document describes the Array Unpacking component of the JavaScript Deobfuscator system. Array unpacking is a critical technique in the deobfuscation pipeline that identifies arrays used to store obfuscated values (often strings or numeric constants), replaces array access expressions with the actual values, and optionally removes the original array declarations.

For broader context on how this fits into the entire deobfuscation process, see [Deobfuscation Pipeline](#3). For information about expression simplification that often occurs before and after array unpacking, see [Expression Simplification](#3.2).

Sources: [src/modifications/arrays/arrayUnpacker.ts:8-148]()

## Overview

Array packing is a common obfuscation technique where values (typically strings) are stored in arrays and accessed by index throughout the code. This makes the code harder to understand by separating values from their usage context. The Array Unpacking module reverses this process by:

1. Identifying array declarations with literal values
2. Finding usages of these arrays
3. Replacing array access expressions with the corresponding literal values
4. Optionally removing the original array declarations

```mermaid
flowchart TD
    id1["Input AST"] --> id2["Find Arrays"]
    id2 --> id3["Unpack Arrays<br>(Replace usages)"]
    id3 --> id4{"More arrays<br>found?"}
    id4 -->|"Yes"| id2
    id4 -->|"No"| id5{"Remove arrays<br>enabled?"}
    id5 -->|"Yes"| id6["Remove Array<br>Declarations"]
    id5 -->|"No"| id7["Keep Array<br>Declarations"]
    id6 --> id8["Output AST"]
    id7 --> id8
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:29-37]()

## Implementation Details

The `ArrayUnpacker` class extends the base `Modification` class and implements the array unpacking logic. It maintains state about arrays and their scopes during the deobfuscation process.

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +execute() void
    }
    
    class ArrayUnpacker {
        -Set~string~ scopeTypes
        -boolean shouldRemoveArrays
        -Scope globalScope
        -Set~Shift.Node~ arrayNodes
        +constructor(ast, removeArrays)
        +execute() void
        -findArrays() boolean
        -unpackArrays() void
        -removeArrays(scope) void
        -isLiteralArrayDeclaration(node) boolean
        -isSimpleArrayAccess(node) boolean
    }
    
    class Array {
        +Shift.Node node
        +Shift.Node parentNode
        +string name
        +Shift.Node[] elements
        +number replaceCount
    }
    
    class Scope {
        +Shift.Node node
        +ScopeType type
        +Scope parent
        +Map~Shift.Node, Scope~ children
        +Map~string, Array~ elements
        +add(name, array) void
        +get(name) Array
    }
    
    Modification <|-- ArrayUnpacker
    ArrayUnpacker --> Scope : "uses"
    Scope --> Array : "contains"
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:8-24]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `scopeTypes` | `Set<string>` | Types of AST nodes that create new scopes (`'Block'`, `'FunctionBody'`) |
| `shouldRemoveArrays` | `boolean` | Configuration flag to determine if arrays should be removed after unpacking |
| `globalScope` | `Scope<Array>` | Root scope that contains all arrays found in the global scope |
| `arrayNodes` | `Set<Shift.Node>` | Set of array declaration nodes already processed |

Sources: [src/modifications/arrays/arrayUnpacker.ts:9-12]()

## Array Detection

The `findArrays()` method traverses the AST to identify array declarations that can be unpacked. Arrays are considered candidates for unpacking if they:

1. Are declared as variables
2. Contain only literal values (strings, numbers, etc.)

The method tracks scopes to properly handle arrays defined in different code blocks.

```mermaid
flowchart TD
    id1["Traverse AST"] --> id2{"Is node a<br>scope creator?"}
    id2 -->|"Yes"| id3["Create new scope"]
    id2 -->|"No"| id4{"Is literal array<br>declaration?"}
    id4 -->|"Yes"| id5{"Already<br>processed?"}
    id5 -->|"No"| id6["Create Array object"]
    id6 --> id7["Add to current scope"]
    id7 --> id8["Mark as processed"]
    id8 --> id9["Set foundArrays = true"]
    id4 -->|"No"| id10["Continue traversal"]
    id5 -->|"Yes"| id10
    id3 --> id10
    id9 --> id10
    id10 --> id11{"Leaving<br>scope node?"}
    id11 -->|"Yes"| id12["Return to parent scope"]
    id11 -->|"No"| id10
    id12 --> id10
    id10 --> id13["Return foundArrays"]
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:43-71](), [src/modifications/arrays/arrayUnpacker.ts:127-135]()

### Array Candidate Identification

An AST node is considered a literal array declaration if it meets these criteria:

```javascript
node.type == 'VariableDeclarator' &&
node.binding.type == 'BindingIdentifier' &&
node.init != null &&
node.init.type == 'ArrayExpression' &&
node.init.elements.find(e => e && !e.type.startsWith('Literal')) == undefined
```

This checks that the node is a variable declaration with an array expression that contains only literal values.

Sources: [src/modifications/arrays/arrayUnpacker.ts:127-135]()

## Array Unpacking Process

The `unpackArrays()` method traverses the AST to find array access expressions and replaces them with the literal values from the array. The method:

1. Tracks the current scope during traversal
2. Identifies array access expressions (`arr[0]`)
3. Looks up the array in the appropriate scope
4. Replaces the access expression with the actual value from the array
5. Tracks how many times each array has been successfully used for replacement

```mermaid
flowchart TD
    id1["Traverse AST"] --> id2{"Is node a<br>scope creator?"}
    id2 -->|"Yes"| id3["Set current scope"]
    id2 -->|"No"| id4{"Is array access<br>expression?"}
    id4 -->|"Yes"| id5["Get array name"]
    id5 --> id6["Look up array in scope"]
    id6 --> id7{"Array found?"}
    id7 -->|"Yes"| id8["Get element index"]
    id8 --> id9["Get element value"]
    id9 --> id10{"Replacement<br>available?"}
    id10 -->|"Yes"| id11["Increment array's replaceCount"]
    id11 --> id12["Replace node with<br>literal value"]
    id4 -->|"No"| id13["Continue traversal"]
    id7 -->|"No"| id13
    id10 -->|"No"| id13
    id3 --> id13
    id12 --> id13
    id13 --> id14{"Leaving<br>scope node?"}
    id14 -->|"Yes"| id15["Return to parent scope"]
    id14 -->|"No"| id13
    id15 --> id13
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:76-105](), [src/modifications/arrays/arrayUnpacker.ts:137-147]()

### Array Access Detection

An AST node is considered a simple array access if it matches:

```javascript
node.type == 'ComputedMemberExpression' &&
node.object.type == 'IdentifierExpression' &&
node.expression.type == 'LiteralNumericExpression'
```

This identifies expressions in the form `arrayName[numericLiteral]`.

Sources: [src/modifications/arrays/arrayUnpacker.ts:137-147]()

## Array Removal

If configured to remove arrays, the `removeArrays()` method recursively processes each scope to remove array declarations that have been successfully unpacked (at least one element has been replaced).

```mermaid
flowchart TD
    id1["removeArrays(scope)"] --> id2["For each array in scope"]
    id2 --> id3{"replaceCount > 0?"}
    id3 -->|"Yes"| id4["Remove array declaration node"]
    id3 -->|"No"| id5["Keep array declaration"]
    id4 --> id5
    id5 --> id6["Process next array"]
    id6 --> id7["For each child scope"]
    id7 --> id8["removeArrays(childScope)"]
    id8 --> id9["Process next child scope"]
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:111-121]()

## Integration in Deobfuscation Pipeline

Array unpacking is positioned strategically in the deobfuscation pipeline after the initial expression simplification phase and before a second pass of expression simplification. This sequence ensures:

1. Simple expressions are resolved first, which may reveal more array declarations
2. After array unpacking, a second pass of expression simplification can process the newly revealed literal values
3. Dead branch removal can then eliminate code paths that are now obviously unreachable

```mermaid
flowchart LR
    id1["ProxyRemover"] --> id2["ExpressionSimplifier<br>(First Pass)"]
    id2 --> id3["ArrayUnpacker"]
    id3 --> id4["ExpressionSimplifier<br>(Second Pass)"]
    id4 --> id5["DeadBranchRemover"]
    id5 --> id6["PropertySimplifier"]
    id6 --> id7["StringDecoder"]
    id7 --> id8["VariableRenamer"]
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:8-148]()

## Example Transformation

Consider the following obfuscated code:

```javascript
var a = ["hello", "world", "javascript"];
console.log(a[0] + " " + a[1]);
function greet() {
    return a[0] + ", " + a[2];
}
```

After array unpacking, it would be transformed to:

```javascript
var a = ["hello", "world", "javascript"];
console.log("hello" + " " + "world");
function greet() {
    return "hello" + ", " + "javascript";
}
```

And if array removal is enabled, the final result would be:

```javascript
console.log("hello" + " " + "world");
function greet() {
    return "hello" + ", " + "javascript";
}
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:76-105](), [src/modifications/arrays/arrayUnpacker.ts:111-121]()

## Configuration Options

The Array Unpacking functionality can be controlled through the deobfuscator's configuration system:

| Option | Description |
|--------|-------------|
| `arrays.unpackArrays` | Enables or disables the array unpacking functionality |
| `arrays.removeArrays` | Controls whether array declarations should be removed after unpacking |

For more detailed information about configuration options, see [Configuration System](#2.1).

Sources: [src/modifications/arrays/arrayUnpacker.ts:19-21]()

---

# Page: Variable Renaming

# Variable Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modifications/renaming/names.json](src/modifications/renaming/names.json)
- [src/modifications/renaming/variable.ts](src/modifications/renaming/variable.ts)
- [src/modifications/renaming/variableRenamer.ts](src/modifications/renaming/variableRenamer.ts)
- [webpack.config.js](webpack.config.js)

</details>



Variable renaming is a critical component in the JavaScript deobfuscator's pipeline that improves code readability by replacing obfuscated variable names (typically hexadecimal identifiers starting with "_0x") with human-readable names. This document details how the system identifies variables across different scopes, tracks their declarations and references, and intelligently renames them while preserving the code's semantics.

The variable renaming process runs as part of the modification pipeline described in [Deobfuscation Pipeline](#3), after other transformations like expression simplification and array unpacking have been performed.

## Table of Contents
- [System Overview](#system-overview)
- [Core Components](#core-components)
- [Variable Detection and Scope Management](#variable-detection-and-scope-management)
- [Name Generation Strategy](#name-generation-strategy)
- [Renaming Process](#renaming-process)

## System Overview

The variable renaming system analyzes JavaScript AST (Abstract Syntax Tree) to identify variable declarations and references throughout the code, respecting JavaScript's scoping rules. It then renames obfuscated variable identifiers using a predefined list of common human-readable names.

```mermaid
flowchart TD
    subgraph "Variable Renaming Process"
        direction TB
        ObfuscatedAST["AST with Obfuscated Variables"]
        CollectDecl["Collect Variable Declarations"]
        CollectRef["Collect Variable References"]
        GenerateNames["Generate Pool of Variable Names"]
        RenameVars["Rename Variables (Scope-aware)"]
        DeobfuscatedAST["AST with Readable Variables"]
        
        ObfuscatedAST --> CollectDecl
        CollectDecl --> CollectRef
        CollectRef --> GenerateNames
        GenerateNames --> RenameVars
        RenameVars --> DeobfuscatedAST
    end
```

Sources: [src/modifications/renaming/variableRenamer.ts:30-36](), [src/modifications/renaming/variableRenamer.ts:224-234]()

## Core Components

The variable renaming system consists of several key components that work together to track and rename variables:

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +execute()* void
    }
    
    class VariableRenamer {
        -Scope<Variable> globalScope
        -string[] variableNames
        -Set<string> usedVariableNames
        -NameMapping nameMapping
        +execute() void
        -collectDeclarations() void
        -collectReferences() void
        -renameVariables() void
        -generateNames() void
        -shouldRename(name) boolean
    }
    
    class Variable {
        +string name
        +VariableType type
        +BindingIdentifier[] declarations
        +Array references
        +rename(newName) void
        +isBlockScoped() boolean
    }
    
    class Scope~T~ {
        +Shift.Node node
        +ScopeType type
        +Scope parent
        +Map~Shift.Node, Scope~ children
        +Map~string, T~ elements
        +get(name) T
        +add(name, value) void
        +getDeclarationScope(kind) Scope
    }
    
    Modification <|-- VariableRenamer
    VariableRenamer --> Scope : uses
    Scope --> Variable : contains
```

Sources: [src/modifications/renaming/variableRenamer.ts:9-25](), [src/modifications/renaming/variable.ts:3-45]()

### Key Components:

1. **VariableRenamer**: Main class responsible for orchestrating the variable renaming process
2. **Variable**: Represents a variable with its name, type, declarations, and references
3. **Scope**: Manages variable scoping information (global, function, block)
4. **names.json**: Contains a list of common human names (like "linda", "james", "michael") used for renaming

## Variable Detection and Scope Management

The system uses sophisticated traversal of the AST to collect variable declarations and references while properly tracking JavaScript's scoping rules (global, function, and block scopes).

```mermaid
flowchart TD
    subgraph "Scope Management"
        direction TB
        GlobalScope["Global Scope"]
        FunctionScope1["Function Scope 1"]
        FunctionScope2["Function Scope 2"]
        BlockScope1["Block Scope 1"]
        BlockScope2["Block Scope 2"]
        BlockScope3["Block Scope 3"]
        
        GlobalScope --> FunctionScope1
        GlobalScope --> FunctionScope2
        FunctionScope1 --> BlockScope1
        FunctionScope1 --> BlockScope2
        FunctionScope2 --> BlockScope3
        
        VarA["var a (Global)"] -.-> GlobalScope
        VarB["let b (Function)"] -.-> FunctionScope1
        VarC["const c (Block)"] -.-> BlockScope1
        VarD["var d (Function hoisted)"] -.-> FunctionScope2
    end
```

Sources: [src/modifications/renaming/variableRenamer.ts:41-137](), [src/modifications/renaming/variableRenamer.ts:142-187]()

The variable detection process:

1. **Declaration Collection**: Traverses the AST to find all variable declarations:
   - Function declarations and parameters
   - Variable declarations (var, let, const)
   - Catch clause bindings

2. **Reference Collection**: Identifies all variable references:
   - IdentifierExpression nodes
   - AssignmentTargetIdentifier nodes

3. **Scope Handling**: Properly manages JavaScript's scoping rules:
   - Global scope for top-level variables
   - Function scope for function-scoped variables
   - Block scope for let and const declarations
   - Special handling for hoisted variables

## Name Generation Strategy

The system uses a predefined list of human-readable names stored in `names.json` to replace obfuscated variable names. These names are shuffled randomly to ensure variability between deobfuscation runs.

```mermaid
flowchart TD
    subgraph "Name Generation"
        direction TB
        NamesJSON["names.json<br>(Over 3500 common names)"]
        ShuffleNames["Shuffle Names Randomly"]
        FilterUsed["Filter Out Already Used Names"]
        NamePool["Pool of Available Names"]
        
        NamesJSON --> ShuffleNames
        ShuffleNames --> FilterUsed
        FilterUsed --> NamePool
        NamePool --> |"Pop next name"| VariableRenaming["Variable Renaming Process"]
    end
```

Sources: [src/modifications/renaming/variableRenamer.ts:224-262](), [src/modifications/renaming/names.json:1-3558]()

Key aspects of name generation:

1. **Name Source**: Uses common human names from `names.json` containing over 3,500 names
2. **Name Shuffling**: Randomly shuffles the list of names for unpredictability
3. **Name Exclusion**: Filters out JavaScript keywords (like "if", "do", "in") and already used names
4. **Sequential Assignment**: Assigns names from the pool sequentially to variables that need renaming

## Renaming Process

The renaming process applies the generated names to variables while respecting scope boundaries to ensure no naming conflicts or semantic changes occur.

```mermaid
flowchart TD
    subgraph "Renaming Process"
        direction TB
        
        ScopeTree["Traverse Scope Tree<br>(Starting from Global)"]
        FindRename["Find Variables to Rename<br>(_0x prefix)"]
        AssignNames["Assign New Names<br>from Name Pool"]
        UpdateDecl["Update All<br>Declarations"]
        UpdateRef["Update All<br>References"]
        ProcessChild["Process Child Scopes<br>(Recursive)"]
        
        ScopeTree --> FindRename
        FindRename --> AssignNames
        AssignNames --> UpdateDecl
        UpdateDecl --> UpdateRef
        UpdateRef --> ProcessChild
        ProcessChild --> |"For each child scope"| FindRename
    end
```

Sources: [src/modifications/renaming/variableRenamer.ts:194-212](), [src/modifications/renaming/variable.ts:33-40]()

The renaming algorithm:

1. **Scope Tree Traversal**: Processes variables scope by scope, starting from the global scope
2. **Selection Criteria**: Only renames variables with names starting with "_0x" (common in obfuscated code)
3. **Name Assignment**: Assigns a new name from the pool to each variable that meets the criteria
4. **Reference Updating**: Updates all declarations and references of the variable to use the new name
5. **Namespace Maintenance**: Uses a hierarchy of `NameMapping` objects to track renames across scopes

### Example:

Before renaming:
```javascript
function _0x4a2b() {
    var _0x12df = 10;
    if (_0x12df > 5) {
        let _0x57ab = _0x12df * 2;
        return _0x57ab;
    }
    return _0x12df;
}
```

After renaming:
```javascript
function james() {
    var linda = 10;
    if (linda > 5) {
        let michael = linda * 2;
        return michael;
    }
    return linda;
}
```

## Implementation Details

The `VariableRenamer` class controls the entire renaming process. It leverages the Shift-AST library for AST manipulation and provides several key methods:

1. **execute()**: Main entry point that orchestrates the renaming process
2. **collectDeclarations()**: Gathers all variable declarations with scope information
3. **collectReferences()**: Identifies all references to variables throughout the code
4. **renameVariables()**: Applies new names to variables in a scope-aware manner
5. **generateNames()**: Creates a pool of unique variable names for renaming
6. **shouldRename()**: Determines if a variable name needs to be renamed (checks for "_0x" prefix)

The renaming system handles various JavaScript constructs including:

- Function declarations and expressions
- Arrow functions and their parameters
- Block scopes (if, for, while, etc.)
- Variable declarations (var, let, const)
- Catch clauses in try/catch blocks
- Special handling for the "arguments" object in functions

Sources: [src/modifications/renaming/variableRenamer.ts:1-282](), [src/modifications/renaming/variable.ts:1-46]()

Human-Friendly Benefits of Variable Renaming:
- Makes obfuscated code significantly more readable
- Helps in understanding the purpose and flow of the code
- Enables easier debugging and further code analysis
- Preserves the program's original semantics while improving readability

---

# Page: String Decoding

# String Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [src/config.ts](src/config.ts)
- [src/modifications/expressions/stringDecoder.ts](src/modifications/expressions/stringDecoder.ts)

</details>



## Purpose and Overview

This document details the string decoding subsystem within the JavaScript deobfuscator. This component is responsible for identifying and transforming obfuscated strings into their original, readable form. String obfuscation is a common technique used to hide sensitive information or to make reverse engineering more difficult.

The string decoder targets three specific string obfuscation techniques:
1. Reversed strings
2. Character code strings
3. XOR-encoded strings (specific to JavaScript-Obfuscator tool)

Sources: [src/modifications/expressions/stringDecoder.ts:6-19]()`

## Position in Deobfuscation Pipeline

String decoding occurs after several other transformations in the modification pipeline, allowing it to work with code that has already been partially simplified.

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Parser["Parser"]
    Parser --> Pipeline["Modification Pipeline"]
    
    subgraph "Pipeline"
        direction LR
        ProxyRemover["ProxyRemover"] --> 
        ExpressionSimplifier1["ExpressionSimplifier"] -->
        ArrayUnpacker["ArrayUnpacker"] -->
        ExpressionSimplifier2["ExpressionSimplifier"] -->
        DeadBranchRemover["DeadBranchRemover"] -->
        PropertySimplifier["PropertySimplifier"] -->
        StringDecoder["StringDecoder"] -->
        VariableRenamer["VariableRenamer"]
    end
    
    Pipeline --> Output["Deobfuscated Code"]
```

The `StringDecoder` runs after property simplification and before variable renaming. This positioning is strategic as earlier transformations may expose or simplify string operations that would otherwise be more difficult to detect.

Sources: [src/modifications/expressions/stringDecoder.ts:1-5]()

## Configuration

String decoding is controlled by the `undoStringOperations` option within the `expressions` section of the configuration:

```typescript
interface ExpressionsConfig {
    simplifyExpressions: boolean;
    removeDeadBranches: boolean;
    undoStringOperations: boolean;
}
```

When `expressions.undoStringOperations` is set to `true`, the string decoding operations will be performed as part of the deobfuscation process.

Sources: [src/config.ts:20-24]()

## Implementation Details

The `StringDecoder` class extends the base `Modification` class and implements the string decoding functionality.

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +constructor(name, ast)
        +execute()* void
    }
    
    class StringDecoder {
        -StringEncodingFunctionProps? encodingFunctionProps
        +constructor(ast)
        +execute() void
        -findStringEncodingFunction() void
        -undoStringOperations() void
        -isReversedString(node) boolean
        -isCharCodesString(node) boolean
        -isXorStringEncodingFunction(node) boolean
        -isStringEncodingFunctionCall(node) boolean
    }
    
    class StringEncodingFunctionProps {
        +string name
        +number key
    }
    
    Modification <|-- StringDecoder
    StringDecoder ..> StringEncodingFunctionProps : uses
```

Sources: [src/modifications/expressions/stringDecoder.ts:21-41]()

### Processing Flow

The `StringDecoder` executes its modifications in two main steps:

1. First, it scans for XOR string encoding functions using `findStringEncodingFunction()`
2. Then, it processes the AST to replace obfuscated strings with their decoded versions using `undoStringOperations()`

```mermaid
flowchart TD
    Start["StringDecoder.execute()"] --> FindEncoding["findStringEncodingFunction()"]
    FindEncoding --> StoreProps["Store encoding function properties
    (if found)"]
    StoreProps --> UndoOps["undoStringOperations()"]
    
    subgraph "undoStringOperations()"
        AST["Traverse AST"] --> Check1{"Is
        Reversed
        String?"}
        Check1 -->|Yes| Decode1["Decode and
        Replace Node"]
        Check1 -->|No| Check2{"Is
        Character Code
        String?"}
        Check2 -->|Yes| Decode2["Decode and
        Replace Node"]
        Check2 -->|No| Check3{"Is XOR
        Encoded
        String?"}
        Check3 -->|Yes| Decode3["Decode and
        Replace Node"]
    end
    
    UndoOps --> End["End"]
```

Sources: [src/modifications/expressions/stringDecoder.ts:40-118]()

## Obfuscation Techniques

### 1. Reversed Strings

Detects and decodes strings that have been reversed using the pattern: `"dlroW olleH".split("").reverse().join("")`

```mermaid
flowchart LR
    Original["\"Hello World\""] -->|Obfuscation| Obfuscated["\"dlroW olleH\".split(\"\").reverse().join(\"\")"]
    Obfuscated -->|Deobfuscation| Deobfuscated["\"Hello World\""]
```

Detection is performed by matching the AST pattern using the `isReversedString()` method, which identifies the characteristic call chain: `split("")` → `reverse()` → `join("")`.

Sources: [src/modifications/expressions/stringDecoder.ts:72-82](), [src/modifications/expressions/stringDecoder.ts:125-145]()

### 2. Character Code Strings

Detects and decodes strings represented as character codes using `String.fromCharCode()`.

```mermaid
flowchart LR
    Original["\"Hello World\""] -->|Obfuscation| Obfuscated["String.fromCharCode(72,101,108,108,111,32,87,111,114,108,100)"]
    Obfuscated -->|Deobfuscation| Deobfuscated["\"Hello World\""]
```

The deobfuscator identifies these by looking for calls to `String.fromCharCode()` with numeric arguments and converts them back to their string representation.

Sources: [src/modifications/expressions/stringDecoder.ts:82-98](). [src/modifications/expressions/stringDecoder.ts:152-162]()

### 3. XOR-Encoded Strings

This targets a specific obfuscation technique used by the JavaScript-Obfuscator tool, where strings are encoded using an XOR function.

```mermaid
flowchart TD
    Original["\"Hello World\""] -->|Obfuscation| Encoded["String encoded with XOR"]
    Encoded --> Function["XOR Decoding Function"]
    Function --> Obfuscated["Obfuscated Code
    with function call:
    _0x6f26a(\"65.108.101.101.102.41.94.102.123.101.109.\")"]
    
    Obfuscated -->|Deobfuscation| Deobfuscated["\"Hello World\""]
```

The process involves:
1. Identifying the XOR encoding function pattern in the code
2. Extracting the XOR key used for encoding
3. Finding calls to this function and decoding the arguments

Sources: [src/modifications/expressions/stringDecoder.ts:98-115](). [src/modifications/expressions/stringDecoder.ts:169-190](). [src/modifications/expressions/stringDecoder.ts:197-207]()

## Technical Implementation Details

### Function Detection

The `StringDecoder` uses sophisticated pattern matching against AST nodes to identify different types of string obfuscation.

#### XOR String Encoding Function Detection

The detection of the XOR string encoding function is particularly complex, as it needs to match a specific function structure:

```javascript
function _0x6f26a(_4, _5) {
    _5 = 9;                               // Numeric constant (XOR key)
    var _, _2, _3 = "";                   // Variable declarations
    _2 = _4.split(".");                   // Split input by dots
    for (_ = 0; _ < _2.length - 1; _++) { // Loop through parts
        _3 += String.fromCharCode(_2[_] ^ _5); // XOR operation
    }
    return _3;                            // Return decoded string
}
```

This pattern matching is implemented in the `isXorStringEncodingFunction()` method which checks for:
- A function declaration with 2 parameters
- A specific sequence of 5 statements inside the function body
- The first statement setting a numeric value (the XOR key)

Sources: [src/modifications/expressions/stringDecoder.ts:169-190]()

### Type Definitions

The system uses TypeScript type assertions to safely work with AST nodes that match specific patterns:

1. `ReversedStringExpression` - Type representing the AST structure of a reversed string
2. `CharCodesString` - Type for String.fromCharCode() calls
3. `StringEncodingFunction` - Type for XOR encoding functions
4. `StringEncodingFunctionCall` - Type for calls to the XOR encoding function

These type definitions enable safe navigation of the complex nested structure of the AST.

Sources: [src/modifications/expressions/stringDecoder.ts:210-240]()

## Integration with AST Traversal

The `StringDecoder` uses the traversal system to walk through the AST and identify nodes that match obfuscated string patterns:

```mermaid
flowchart LR
    AST["AST"] --> Traverse["traverse()"]
    Traverse --> Enter["Node Enter Callback"]
    
    subgraph "Enter Callback"
        Check1{"isReversedString()"} -->|Yes| Replace1["Replace with decoded string"]
        Check1 -->|No| Check2{"isCharCodesString()"}
        Check2 -->|Yes| Replace2["Replace with decoded string"]
        Check2 -->|No| Check3{"isStringEncodingFunctionCall()"}
        Check3 -->|Yes| Replace3["Replace with decoded string"]
    end
    
    Enter --> AST
```

When a match is found, `TraversalHelper.replaceNode()` is used to replace the obfuscated expression with a simple string literal containing the decoded value.

Sources: [src/modifications/expressions/stringDecoder.ts:67-118]()

## Conclusion

The String Decoder is a specialized component of the JavaScript deobfuscator that targets common string obfuscation techniques. By recognizing specific patterns in the AST, it can recover original string values, significantly improving code readability. This component demonstrates the power of AST pattern matching for deobfuscation purposes and showcases how knowledge of common obfuscation techniques can be leveraged to reverse engineer obfuscated code.

---

# Page: Property Simplification

# Property Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/shift-validator.d.ts](src/types/shift-validator.d.ts)

</details>



## Purpose and Scope

This document explains the Property Simplification component of the JavaScript deobfuscator system, which transforms complex and obfuscated property access patterns into more readable forms. Property Simplification plays a key role in the deobfuscation pipeline by converting bracketed property access expressions into dot notation when possible and simplifying computed property expressions that can be evaluated at deobfuscation time.

For information about simplifying general expressions beyond property access, see [Expression Simplification](#3.2).

## Overview of Property Simplification

Property Simplification focuses on detecting and simplifying various techniques used to obscure property access in obfuscated JavaScript code. This makes the code more readable and easier to analyze by converting convoluted property access patterns to their simpler equivalents.

```mermaid
flowchart LR
    subgraph "Before Property Simplification"
        A1["obj['compl' + 'ex']"] 
        A2["obj[String.fromCharCode(112, 114, 111, 112)]"]
        A3["obj[someVar]"] 
        A4["obj[42]"]
    end

    subgraph "After Property Simplification"
        B1["obj.complex"]
        B2["obj.prop"]
        B3["obj[someVar]"] 
        B4["obj[42]"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
```

Sources: Inferred from the deobfuscation pipeline diagram and common JavaScript obfuscation techniques.

## Position in the Deobfuscation Pipeline

The Property Simplifier operates after the Dead Branch Remover and before the String Decoder in the deobfuscation pipeline. This strategic placement allows it to:

1. Work with a cleaner AST where unreachable code has been removed
2. Simplify property access patterns that might be needed for the String Decoder to recognize encoding patterns

```mermaid
flowchart TB
    DeadBranchRemover["DeadBranchRemover<br>Remove unreachable code"] --> 
    PropertySimplifier["PropertySimplifier<br>Simplify object properties"] -->
    StringDecoder["StringDecoder<br>Decode obfuscated strings"]
    
    classDef current fill:#eee,stroke:#333,stroke-width:2px;
    class PropertySimplifier current;
```

Sources: Based on the provided modification pipeline diagram.

## Common Obfuscation Techniques for Properties

Property access in JavaScript is commonly obfuscated using various techniques, which the PropertySimplifier addresses:

| Obfuscation Technique | Example (Obfuscated) | Simplified |
|---|---|---|
| String concatenation | `obj['pro' + 'perty']` | `obj.property` |
| Character codes | `obj[String.fromCharCode(112, 114, 111, 112)]` | `obj.prop` |
| Unicode escapes | `obj['\u0070\u0072\u006F\u0070']` | `obj.prop` |
| Hex escapes | `obj['\x70\x72\x6F\x70']` | `obj.prop` |
| Computed expressions | `obj[2 * 21]` | `obj[42]` |
| Mixed techniques | `obj['get' + String.fromCharCode(68, 97, 116, 97)]` | `obj.getData` |

Sources: Common JavaScript obfuscation patterns.

## Implementation Details

The Property Simplifier implementation likely follows this general approach:

```mermaid
flowchart TD
    start["Start Property Simplification"] --> traverse["Traverse AST"]
    traverse --> identify["Identify ComputedMemberExpression nodes"]
    identify --> evaluate["Evaluate the property expression<br>if it can be computed at deobfuscation time"]
    evaluate --> canEvaluate{"Can evaluate<br>to string?"}
    canEvaluate -->|"Yes"| convert["Convert to StaticMemberExpression<br>if result is a valid identifier"]
    canEvaluate -->|"No"| keep["Keep as ComputedMemberExpression"]
    convert --> next["Process next node"]
    keep --> next
    next --> done{"All nodes<br>processed?"}
    done -->|"No"| identify
    done -->|"Yes"| end["End Property Simplification"]
```

Sources: Common AST traversal patterns and JavaScript deobfuscation logic.

## Simplification Rules

The PropertySimplifier applies different rules based on the property expression:

1. **Static String Literals**: 
   - `obj['property']` → `obj.property` (if 'property' is a valid identifier)

2. **Concatenated Strings**:
   - `obj['prop' + 'erty']` → `obj.property`

3. **String Generation Functions**:
   - `obj[String.fromCharCode(112, 114, 111, 112)]` → `obj.prop`

4. **Computed Numeric Expressions**:
   - `obj[1 + 2]` → `obj[3]`

5. **Boolean Expressions**:
   - `obj[true]` → `obj['true']`
   - `obj[false]` → `obj['false']`

6. **Non-Deterministic Expressions**:
   - Expressions that cannot be evaluated at deobfuscation time remain unchanged
   - Example: `obj[Math.random()]` remains as `obj[Math.random()]`

Sources: Common JavaScript property access patterns and AST manipulation techniques.

## AST Node Types Involved

The Property Simplifier primarily works with these AST node types:

```mermaid
classDiagram
    class Expression {
        <<abstract>>
    }
    
    class MemberExpression {
        <<abstract>>
        +Expression object
    }
    
    class ComputedMemberExpression {
        +Expression expression
    }
    
    class StaticMemberExpression {
        +string property
    }
    
    class StringLiteral {
        +string value
    }
    
    class BinaryExpression {
        +string operator
        +Expression left
        +Expression right
    }
    
    Expression <|-- MemberExpression
    Expression <|-- StringLiteral
    Expression <|-- BinaryExpression
    MemberExpression <|-- ComputedMemberExpression
    MemberExpression <|-- StaticMemberExpression
```

Sources: Shift-AST structure and JavaScript language specification.

## Examples of Property Simplification

### Example 1: String Concatenation

```javascript
// Before
const value = object['prop' + 'erty'];

// After
const value = object.property;
```

### Example 2: Character Code Expression

```javascript
// Before
const data = config[String.fromCharCode(115, 101, 114, 118, 101, 114)];

// After
const data = config.server;
```

### Example 3: Mixed Obfuscation Techniques

```javascript
// Before
const result = api['\x67\x65\x74' + String.fromCharCode(85, 115, 101, 114)]('admin');

// After
const result = api.getUser('admin');
```

### Example 4: Numeric Properties

```javascript
// Before
const item = list[2 * 3 + 1];

// After
const item = list[7];
```

Sources: Common JavaScript obfuscation patterns.

## Integration with Other Components

Property Simplification works in conjunction with other components in the deobfuscation pipeline:

```mermaid
flowchart LR
    subgraph "Expression Simplifier"
        ES["Simplifies arithmetic<br>and logical expressions"]
    end
    
    subgraph "Dead Branch Remover"
        DBR["Removes unreachable code<br>and simplifies control flow"]
    end
    
    subgraph "Property Simplifier"
        PS["Simplifies property<br>access patterns"]
    end
    
    subgraph "String Decoder"
        SD["Decodes obfuscated strings<br>and string operations"]
    end
    
    ES --> DBR
    DBR --> PS
    PS --> SD
    
    PS -.->|"May find property<br>patterns to decode"| SD
    ES -.->|"Simplifies expressions<br>used in property access"| PS
    DBR -.->|"Reveals property<br>access patterns"| PS
```

Sources: Based on the provided modification pipeline diagram.

## Limitations

The Property Simplifier has several limitations:

1. It cannot simplify property expressions that depend on runtime values
2. It cannot convert numeric or symbol properties to dot notation
3. It may not be able to evaluate complex property access patterns that involve external functions
4. Properties with names that are not valid JavaScript identifiers cannot be converted to dot notation

Sources: Common limitations of static code analysis.

## Conclusion

Property Simplification is a critical component in the JavaScript deobfuscation pipeline that transforms complex property access patterns into more readable forms. By converting bracketed notation to dot notation where possible and evaluating computed property expressions, it significantly improves code readability while preserving the original functionality.

The next step in the pipeline after Property Simplification is [String Decoding](#3.5), which focuses on decoding obfuscated string values and operations.

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/cleanupHelper.ts](src/helpers/cleanupHelper.ts)
- [src/helpers/shiftSpec.js](src/helpers/shiftSpec.js)
- [src/helpers/traversalHelper.ts](src/helpers/traversalHelper.ts)
- [src/helpers/traverse.ts](src/helpers/traverse.ts)

</details>



This page documents the essential utility systems that underpin the JavaScript deobfuscator. These systems provide foundational capabilities that the deobfuscation modifications rely on to manipulate the Abstract Syntax Tree (AST) and track relationships between code elements. They handle common tasks like traversing the AST, manipulating nodes, managing variable scopes, and detecting cyclic dependencies.

For information about the deobfuscation modifications that use these supporting systems, see [Deobfuscation Pipeline](#3). For details about specific AST traversal techniques, see [AST Traversal & Manipulation](#4.1).

## Overview of Supporting Systems

The deobfuscator employs several critical supporting systems that work together to facilitate the deobfuscation process:

```mermaid
graph TD
    subgraph "Supporting Systems"
        Traversal["AST Traversal System<br>traverse.ts"]
        ShiftSpec["AST Definition<br>shiftSpec.js"]
        TraversalHelper["Node Manipulation<br>TraversalHelper"]
        CleanupHelper["AST Cleanup<br>CleanupHelper"]
        GraphSystem["Cycle Detection<br>(Graph, Node, Edge)"]
        ScopeSystem["Variable Scoping<br>(Scope)"]
        NamesList["Variable Naming<br>(names.json)"]
    end

    Traversal -->|"defines structure"| ShiftSpec
    Traversal -->|"enables"| TraversalHelper
    TraversalHelper -->|"uses"| CleanupHelper

    subgraph "Deobfuscation Modifications"
        ProxyRemover["ProxyRemover"]
        ArrayUnpacker["ArrayUnpacker"]
        ExpressionSimplifier["ExpressionSimplifier"]
        StringDecoder["StringDecoder"]
        VariableRenamer["VariableRenamer"]
    end

    TraversalHelper -->|"used by"| ProxyRemover
    TraversalHelper -->|"used by"| ArrayUnpacker
    TraversalHelper -->|"used by"| ExpressionSimplifier
    TraversalHelper -->|"used by"| StringDecoder
    
    GraphSystem -->|"used by"| ProxyRemover
    ScopeSystem -->|"used by"| ProxyRemover
    ScopeSystem -->|"used by"| ArrayUnpacker
    ScopeSystem -->|"used by"| VariableRenamer
    NamesList -->|"used by"| VariableRenamer
    CleanupHelper -->|"post-processes"| DeobfuscationPipeline["Deobfuscation Pipeline"]
```

Sources: [src/helpers/traversalHelper.ts](), [src/helpers/cleanupHelper.ts](), [src/helpers/traverse.ts](), [src/helpers/shiftSpec.js]()

## AST Traversal System

The AST Traversal System forms the backbone of the deobfuscator, providing the means to navigate and modify the AST.

### Traverse Module

The `traverse` module is adapted from the `shift-traverse-js` library, providing traversal capabilities specifically for Shift-format ASTs. It allows systematic navigation through the AST with visitor functions that are called for each node.

```mermaid
classDiagram
    class traverse {
        +function(node, visitors)
        +visitors enter(node, parent)
        +visitors leave(node, parent)
    }

    class replace {
        +function(node, visitors)
    }

    class ShiftSpec {
        +Node definitions
        +Type relationships
        +Field specifications
    }

    traverse --> ShiftSpec: uses
    replace --> ShiftSpec: uses
```

The traverse module customizes the estraverse environment to work with Shift-format ASTs by:
1. Cloning the estraverse environment
2. Removing standard ESTree syntax definitions
3. Adding Shift-specific node types and visitor keys

Sources: [src/helpers/traverse.ts:1-36]()

### ShiftSpec Definition

The `shiftSpec.js` file defines the entire specification for the Shift AST format. This detailed specification is crucial for the traverse module to understand the structure of the AST:

- It defines all node types in the Shift AST format
- It specifies the fields for each node type
- It establishes relationships between different node types

The specification is extensive, defining over 80 node types like `ArrayExpression`, `BinaryExpression`, `FunctionDeclaration`, etc., each with their specific fields.

Sources: [src/helpers/shiftSpec.js:1-1346]()

## Node Manipulation System

The node manipulation system provides utilities for modifying the AST structure.

### TraversalHelper

The `TraversalHelper` class provides methods to safely modify the AST by replacing or removing nodes:

```mermaid
classDiagram
    class TraversalHelper {
        +static replaceNode(root, node, replacement)
        +static removeNode(root, node)
    }
    
    class traverse {
        +function(node, visitors)
    }
    
    TraversalHelper --> traverse: uses
```

Key functions:

- `replaceNode(root, node, replacement)`: Replaces a node in the AST with another node or array of nodes
- `removeNode(root, node)`: Removes a node from the AST

The implementation handles various edge cases such as:
- Replacing a node in a property
- Replacing a node in an array
- Removing a node from an array

Sources: [src/helpers/traversalHelper.ts:1-55]()

### CleanupHelper

The `CleanupHelper` class removes redundant or useless code from the AST:

```mermaid
classDiagram
    class CleanupHelper {
        +static cleanup(ast)
        -static isEmptyVariableDeclarationStatement(node)
    }
    
    class TraversalHelper {
        +static replaceNode(root, node, replacement)
        +static removeNode(root, node)
    }
    
    class traverse {
        +function(node, visitors)
    }
    
    CleanupHelper --> TraversalHelper: uses
    CleanupHelper --> traverse: uses
```

Currently, it focuses on removing:
- Empty variable declaration statements (declarations with no declarators)

The `cleanup` method traverses the AST and removes any nodes that are identified as useless by the helper methods.

Sources: [src/helpers/cleanupHelper.ts:1-33]()

## Other Supporting Utilities

Beyond the core AST manipulation systems, the deobfuscator employs several other supporting utilities:

### Graph System for Cycle Detection

The Graph system enables the detection of cycles in proxy function calls, which is essential for safely removing proxy functions.

```mermaid
classDiagram
    class Graph {
        +addNode(name)
        +addEdge(from, to)
        +findCycles()
    }
    
    class Node {
        +name
        +edges
    }
    
    class Edge {
        +from
        +to
    }
    
    Graph --> "0..*" Node: contains
    Node --> "0..*" Edge: contains
    ProxyRemover --> Graph: uses
```

This system is used primarily by the `ProxyRemover` modification to identify and handle circular references between proxy functions.

### Scope Management System

The Scope system tracks variable declarations and their usage across different scopes, which is essential for:
- Identifying variables that can be safely renamed
- Understanding variable references in proxy functions
- Tracking array variables during array unpacking

```mermaid
classDiagram
    class Scope {
        +parent
        +declarations
        +references
        +addDeclaration(name, node)
        +addReference(name, node)
        +hasDeclaration(name)
    }
    
    Scope --> "0..1" Scope: parent
    ProxyRemover --> Scope: uses
    ArrayUnpacker --> Scope: uses
    VariableRenamer --> Scope: uses
```

The scope system builds a hierarchy that mirrors the lexical scoping of JavaScript, ensuring modifications respect variable visibility rules.

### Names List for Variable Renaming

The Names list provides common, readable variable names that can be used when renaming obfuscated identifiers:

```mermaid
graph TD
    NamesList["names.json<br>(Common variable names)"] -->|"provides names to"| VariableRenamer
    VariableRenamer -->|"renames"| ObfuscatedVariables["Obfuscated Variables<br>(e.g., a, b, c0, d1)"]
    ObfuscatedVariables -->|"become"| ReadableVariables["Readable Variables<br>(e.g., result, index, value)"]
```

This system enhances code readability by replacing meaningless variable names (often single letters or hex strings) with descriptive names.

## Integration with Deobfuscation Pipeline

The supporting systems integrate with the deobfuscation pipeline in the following ways:

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant AST as "AST"
    participant Modification as "Modification Pipeline"
    participant Support as "Supporting Systems"
    participant CodeGen as "Code Generator"
    
    Parser->>AST: Parse JavaScript
    
    loop For each modification
        Modification->>Support: Use TraversalHelper
        Support->>AST: Modify nodes
        
        alt ProxyRemover
            Modification->>Support: Use Graph system
            Support->>Modification: Return cycle information
        end
        
        alt VariableRenamer
            Modification->>Support: Use Scope system
            Modification->>Support: Use Names list
            Support->>AST: Rename variables
        end
    end
    
    Modification->>Support: Use CleanupHelper
    Support->>AST: Remove useless code
    
    AST->>CodeGen: Generate deobfuscated code
```

The supporting systems act as a bridge between the high-level deobfuscation strategies (implemented as modifications) and the low-level AST structure, providing the tools necessary to safely and effectively transform the code.

## Summary

The supporting systems provide the essential infrastructure that enables the deobfuscation modifications to perform their specialized tasks:

| System | Purpose | Primary Usage |
|--------|---------|---------------|
| Traverse | Navigate the AST | All modifications |
| TraversalHelper | Modify AST nodes | All modifications |
| CleanupHelper | Remove useless code | Final cleanup |
| Graph System | Detect cycles | ProxyRemover |
| Scope System | Track variable scoping | ProxyRemover, ArrayUnpacker, VariableRenamer |
| Names List | Provide readable names | VariableRenamer |

These systems work together to enable the complex transformations required for effective JavaScript deobfuscation, providing a solid foundation for the more specialized deobfuscation techniques.

---

# Page: AST Traversal & Manipulation

# AST Traversal & Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/cleanupHelper.ts](src/helpers/cleanupHelper.ts)
- [src/helpers/shiftSpec.js](src/helpers/shiftSpec.js)
- [src/helpers/traversalHelper.ts](src/helpers/traversalHelper.ts)
- [src/helpers/traverse.ts](src/helpers/traverse.ts)

</details>



This document describes the AST (Abstract Syntax Tree) traversal and manipulation system used in the JavaScript Deobfuscator. This system provides the foundation for all AST-based transformations performed during the deobfuscation process. For information about specific deobfuscation transformations that use this system, see [Deobfuscation Pipeline](#3).

## Overview

The AST traversal and manipulation system enables all modifications to navigate and modify the JavaScript AST. It serves as the underlying infrastructure for each deobfuscation technique implemented in the modification pipeline. The system consists of three primary components:

1. **Traversal System**: A mechanism to visit every node in the AST in a structured manner
2. **Node Manipulation Utilities**: Helper functions to replace or remove nodes within the AST
3. **AST Structure Definition**: A specification of the Shift-JS AST format used by the deobfuscator

```mermaid
graph TD
    subgraph "AST Traversal & Manipulation"
        Traverse["traverse/replace<br>Functions"] -->|"uses"| ShiftSpec["Shift AST<br>Specification"]
        Traverse -->|"used by"| TraversalHelper["TraversalHelper<br>Node Manipulation"]
        TraversalHelper -->|"used by"| CleanupHelper["CleanupHelper<br>AST Cleanup"]
    end
    
    subgraph "Used By Modifications"
        ProxyRemover["ProxyRemover"]
        ArrayUnpacker["ArrayUnpacker"]
        ExpressionSimplifier["ExpressionSimplifier"]
        StringDecoder["StringDecoder"]
        PropertySimplifier["PropertySimplifier"]
        DeadBranchRemover["DeadBranchRemover"]
        VariableRenamer["VariableRenamer"]
    end
    
    Traverse -->|"enables traversal"| ProxyRemover & ArrayUnpacker & ExpressionSimplifier & StringDecoder & PropertySimplifier & DeadBranchRemover & VariableRenamer
    TraversalHelper -->|"enables node manipulation"| ProxyRemover & ArrayUnpacker & ExpressionSimplifier & StringDecoder & PropertySimplifier & DeadBranchRemover
```

Sources: [src/helpers/traverse.ts](), [src/helpers/traversalHelper.ts](), [src/helpers/cleanupHelper.ts](), [src/helpers/shiftSpec.js]()

## Traversal System

The traversal system allows code to visit each node in the AST in a structured manner, typically in a depth-first traversal pattern. The system is built on top of the estraverse library but adapted to work with the Shift-JS AST format.

### The `traverse` Function

The core of the traversal system is the `traverse` function, which takes an AST node and a visitor object containing callback functions that are invoked for each node during traversal.

```mermaid
sequenceDiagram
    participant Client as "Modification Class"
    participant Traversal as "traverse function"
    participant AST as "AST Nodes"
    
    Client->>Traversal: traverse(rootNode, visitor)
    loop for each node in AST
        Traversal->>AST: visit node
        alt enter phase
            Traversal->>Client: visitor.enter(node, parent)
            Client-->>Traversal: continue, skip, or break
        end
        
        alt node has children
            Traversal->>Traversal: traverse children
        end
        
        alt exit phase
            Traversal->>Client: visitor.exit(node, parent)
            Client-->>Traversal: continue, skip, or break
        end
    end
```

Sources: [src/helpers/traverse.ts:1-36]()

### Visitor Pattern Implementation

The traversal system implements the visitor pattern, allowing clients to provide callback functions that are executed when each node is entered and exited during traversal. Typical usage:

```typescript
traverse(ast, {
    enter(node: Shift.Node, parent: Shift.Node) {
        // Code to run when entering a node
    },
    exit(node: Shift.Node, parent: Shift.Node) {
        // Code to run when exiting a node
    }
});
```

This pattern allows modification classes to examine and transform the AST without having to implement the traversal logic themselves.

Sources: [src/helpers/traverse.ts:10-36](), [src/helpers/cleanupHelper.ts:13-19]()

## Node Manipulation

The `TraversalHelper` class provides utilities for manipulating nodes within the AST, making it easier for modification classes to transform code.

### Node Replacement

The primary method for node manipulation is `replaceNode`, which replaces a node in the AST with another node or array of nodes:

```mermaid
graph TD
    subgraph "Before Replacement"
        ParentBefore["Parent Node"] -->|"contains"| TargetNode["Target Node"]
        ParentBefore -->|"contains"| OtherNode1["Other Node"]
        ParentBefore -->|"contains"| OtherNode2["Other Node"]
    end
    
    subgraph "After Replacement"
        ParentAfter["Parent Node"] -->|"contains"| ReplacementNode["Replacement Node"]
        ParentAfter -->|"contains"| OtherNode1Copy["Other Node"]
        ParentAfter -->|"contains"| OtherNode2Copy["Other Node"]
    end
    
    TargetNode -->|"replaced with"| ReplacementNode
```

The `replaceNode` method handles three cases:
1. Replacing a node with a single node
2. Replacing a node with an array of nodes (when the parent contains an array property)
3. Removing a node (when replacement is `null`)

Sources: [src/helpers/traversalHelper.ts:11-45]()

### Node Removal

The `removeNode` method is a convenience wrapper around `replaceNode` that simply removes a node from the AST:

```typescript
static removeNode(root: Shift.Node, node: Shift.Node): void {
    this.replaceNode(root, node, null);
}
```

This is commonly used to clean up dead code or remove unwanted structures from the AST.

Sources: [src/helpers/traversalHelper.ts:52-54]()

## AST Structure and Shift Specification

The deobfuscator uses the Shift-JS AST format, which is defined in the `shiftSpec.js` file. This specification describes all the different node types that can appear in a JavaScript AST, their properties, and their relationships.

### Key Node Types

The Shift AST includes many node types, representing different JavaScript language constructs:

| Category | Example Node Types |
|----------|-------------------|
| Expressions | `BinaryExpression`, `CallExpression`, `IdentifierExpression` |
| Statements | `VariableDeclarationStatement`, `ExpressionStatement`, `BlockStatement` |
| Declarations | `FunctionDeclaration`, `ClassDeclaration`, `VariableDeclarator` |
| Literals | `LiteralStringExpression`, `LiteralNumericExpression`, `LiteralBooleanExpression` |

Understanding the structure of these nodes is crucial for effective AST manipulation during deobfuscation.

Sources: [src/helpers/shiftSpec.js:42-1342]()

## Usage in Cleanup Operations

The `CleanupHelper` class demonstrates how the traversal and manipulation system is used in practice. It provides a `cleanup` method that removes empty variable declarations from the AST:

```mermaid
sequenceDiagram
    participant ModPipeline as "Modification Pipeline"
    participant CleanupHelper
    participant Traverse as "traverse function"
    participant TraversalHelper
    participant AST as "AST"
    
    ModPipeline->>CleanupHelper: cleanup(ast)
    CleanupHelper->>Traverse: traverse(ast, {...})
    
    loop for each node
        Traverse->>CleanupHelper: enter(node, parent)
        CleanupHelper->>CleanupHelper: isEmptyVariableDeclarationStatement(node)
        
        alt is empty declaration
            CleanupHelper->>TraversalHelper: removeNode(parent, node)
            TraversalHelper->>AST: remove node from parent
        end
    end
```

The cleanup helper traverses the AST and checks each node to see if it's an empty variable declaration. If it is, it uses the `TraversalHelper.removeNode` method to remove it from the AST.

Sources: [src/helpers/cleanupHelper.ts:5-32]()

## Integration with Modification Pipeline

The traversal and manipulation system forms the foundation of the modification pipeline, enabling each modification class to navigate and transform the AST. All modification classes in the pipeline use this system to implement their specific deobfuscation techniques.

```mermaid
graph TD
    AST["Abstract Syntax Tree"] -->|"input to"| ModificationPipeline["Modification Pipeline"]
    
    subgraph "Modification Pipeline"
        ModificationBase["Modification Base Class"]
        
        ModificationBase -->|"extends"| ProxyRemover["ProxyRemover"]
        ModificationBase -->|"extends"| ArrayUnpacker["ArrayUnpacker"]
        ModificationBase -->|"extends"| ExpressionSimplifier["ExpressionSimplifier"]
        ModificationBase -->|"extends"| DeadBranchRemover["DeadBranchRemover"]
    end
    
    subgraph "Traversal & Manipulation System"
        TraverseFunction["traverse function"]
        TraversalHelper["TraversalHelper"]
    end
    
    ProxyRemover & ArrayUnpacker & ExpressionSimplifier & DeadBranchRemover -->|"use"| TraverseFunction
    ProxyRemover & ArrayUnpacker & ExpressionSimplifier & DeadBranchRemover -->|"use"| TraversalHelper
    
    ModificationPipeline -->|"output"| TransformedAST["Transformed AST"]
```

Each modification class typically uses the traversal system to identify nodes of interest and the manipulation utilities to transform those nodes according to its specific deobfuscation strategy.

Sources: [src/helpers/traverse.ts](), [src/helpers/traversalHelper.ts]()

## Conclusion

The AST traversal and manipulation system provides the underlying infrastructure for all AST transformations in the JavaScript deobfuscator. By separating the concerns of traversal, node manipulation, and AST structure definition, the system enables modification classes to focus on their specific deobfuscation strategies without having to worry about the mechanics of AST navigation and manipulation.

Understanding this system is crucial for understanding how the various deobfuscation techniques work and for extending the deobfuscator with new techniques.

---

# Page: Scope Management

# Scope Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/scope/scope.ts](src/scope/scope.ts)

</details>



## Purpose

This document details the scope management system that is an essential supporting component of the JavaScript deobfuscator. Scope management tracks variable declarations and their visibility within different contexts of the code, enabling modifications like variable renaming and proxy function removal to operate correctly when manipulating the Abstract Syntax Tree (AST). For information about how the AST is traversed and manipulated, see [AST Traversal & Manipulation](#4.1).

Sources: [src/scope/scope.ts:1-121]()

## Overview

The scope management system is implemented using a generic `Scope<T>` class, which maintains a hierarchical structure of scopes that mirrors JavaScript's lexical scoping rules. Each scope contains a collection of named elements (typically variables or functions) and knows its parent scope, allowing for proper name resolution during deobfuscation.

```mermaid
classDiagram
    class Scope~T~ {
        +Node node
        +ScopeType type
        +Scope~T~ parent
        +Map~Node, Scope~T~~ children
        +Map~string, T~ elements
        +constructor(node, type, parent)
        +get(name): T|null
        +add(name, element, type): void
        +getDeclarationScope(type): Scope~T~
        -findScope(types): Scope~T~|undefined
    }

    class ScopeType {
        <<enumeration>>
        Global
        Function
        Other
    }

    class VariableType {
        <<type>>
        "var"
        "const"
        "let"
        "global"
    }

    Scope --> ScopeType: has type
    Scope ..> VariableType: uses
```

Sources: [src/scope/scope.ts:3-121]()

## Scope Hierarchy

The scope management system models JavaScript's lexical scoping rules by creating a tree of nested scopes. Each scope contains:

1. A reference to the AST node that created the scope
2. The type of scope (Global, Function, or Other)
3. A reference to its parent scope
4. A map of child scopes
5. A map of named elements in this scope

```mermaid
graph TD
    GS["Global Scope<br>(ScopeType.Global)"] -->|"parent of"| FS1["Function Scope 1<br>(ScopeType.Function)"]
    GS -->|"parent of"| FS2["Function Scope 2<br>(ScopeType.Function)"]
    FS1 -->|"parent of"| BS1["Block Scope 1<br>(ScopeType.Other)"]
    FS1 -->|"parent of"| BS2["Block Scope 2<br>(ScopeType.Other)"]
    BS1 -->|"parent of"| BS3["Nested Block Scope<br>(ScopeType.Other)"]
    
    VM1["var myVar (function)"] -.->|"stored in"| FS1
    VM2["let blockVar"] -.->|"stored in"| BS1
    VM3["const nestedVar"] -.->|"stored in"| BS3
    VM4["var globalVar"] -.->|"stored in"| GS
```

Sources: [src/scope/scope.ts:3-26](), [src/scope/scope.ts:115-121]()

## Variable Types and Scope Resolution

The system supports four types of variable declarations, each with different scoping behavior:

| Variable Type | Declaration Keyword | Scope Behavior |
|---------------|---------------------|----------------|
| `const` | `const` | Block-scoped, stored in the current scope |
| `let` | `let` | Block-scoped, stored in the current scope |
| `var` | `var` | Function-scoped, stored in nearest function/global scope |
| `global` | (no keyword, implicit global) | Global-scoped, stored in global scope |

When adding a variable to the scope system, the appropriate scope is determined based on the variable type:

```mermaid
flowchart TD
    Add["add(name, element, type)"] --> CheckType{"What is the\nvariable type?"}
    
    CheckType -->|"const/let"| StoreCurrentScope["Store in current scope"]
    
    CheckType -->|"var"| FindFunctionScope["Find nearest function\nor global scope"]
    FindFunctionScope --> StoreFunctionScope["Store in function/global scope"]
    
    CheckType -->|"global/undefined"| FindGlobalScope["Find global scope"]
    FindGlobalScope --> StoreGlobalScope["Store in global scope"]
```

Sources: [src/scope/scope.ts:42-73](), [src/scope/scope.ts:80-97]()

## Key Operations

### Element Retrieval

When retrieving an element by name, the scope system first checks if the element exists in the current scope. If not, it recursively checks parent scopes until it finds the element or reaches the global scope.

```mermaid
flowchart TD
    Get["get(name)"] --> CheckCurrent{"Element exists in\ncurrent scope?"}
    
    CheckCurrent -->|"Yes"| ReturnElement["Return element"]
    CheckCurrent -->|"No"| CheckParent{"Parent scope\nexists?"}
    
    CheckParent -->|"Yes"| ParentGet["Call get() on parent scope"]
    ParentGet --> ReturnParentResult["Return result"]
    
    CheckParent -->|"No"| ReturnNull["Return null"]
```

Sources: [src/scope/scope.ts:28-39]()

### Adding Elements

The `add()` method places elements in the appropriate scope based on their variable type:

1. For `const` and `let` variables, the element is added to the current scope
2. For `var` variables, the element is added to the nearest function or global scope
3. For global variables (undefined type), the element is added to the global scope

Sources: [src/scope/scope.ts:42-73]()

### Finding Appropriate Scopes

The `findScope()` private method searches up the scope hierarchy to find a scope matching one of the specified types:

```mermaid
flowchart TD
    FindScope["findScope(types)"] --> Init["scope = this"]
    Init --> CheckType{"Is scope type in\ndesired types?"}
    
    CheckType -->|"Yes"| ReturnScope["Return scope"]
    CheckType -->|"No"| CheckParent{"Parent exists?"}
    
    CheckParent -->|"Yes"| MoveToParent["scope = scope.parent"]
    MoveToParent --> CheckType
    
    CheckParent -->|"No"| ReturnUndefined["Return undefined"]
```

Sources: [src/scope/scope.ts:98-112]()

## Scope Management in Deobfuscation

The scope management system plays a crucial role in several deobfuscation techniques:

1. **Variable Renaming**: When renaming obfuscated variables, the deobfuscator needs to understand variable scope to ensure it doesn't create naming conflicts or change variable semantics.

2. **Proxy Function Removal**: When replacing proxy functions, the system needs to track which functions are declared where to ensure replacements respect the original scoping rules.

3. **Array Unpacking**: When unpacking arrays, the system needs to understand variable declarations to properly propagate values.

The generic type parameter `T` allows the scope system to store different types of metadata about variables depending on the specific modification being performed.

```mermaid
graph TD
    Scope["Scope Management System"] -->|"supports"| VR["VariableRenamer"]
    Scope -->|"supports"| PR["ProxyRemover"]
    Scope -->|"supports"| AU["ArrayUnpacker"]
    
    VR -->|"tracks"| Declarations["Variable declarations by scope"]
    PR -->|"tracks"| Functions["Function declarations and their references"]
    AU -->|"tracks"| Arrays["Array declarations and contents"]
    
    subgraph "Deobfuscation Pipeline"
        VR
        PR
        AU
    end
```

Sources: [src/scope/scope.ts:3-12]()

## Implementation Details

### Scope Creation

Scopes are created for different code blocks during AST traversal. Each new scope:
- References the AST node that created it
- Specifies its type (Global, Function, or Other)
- Sets up its parent relationship
- Initializes empty collections for children and elements
- Registers itself with its parent (if it has one)

Sources: [src/scope/scope.ts:10-26]()

### Variable Declaration Scoping

The `getDeclarationScope()` method determines the appropriate scope for a variable declaration based on its type, following JavaScript's scoping rules:

1. For `const` and `let`, the current scope is used
2. For `var`, the nearest function or global scope is used
3. For global variables, the global scope is used

Sources: [src/scope/scope.ts:75-97]()

## Best Practices

When utilizing the scope management system in the deobfuscator:

1. **Use the appropriate variable type** when adding elements to ensure they are placed in the correct scope
2. **Retrieve elements using the `get()` method** rather than accessing scopes directly to benefit from the hierarchical lookup
3. **Create child scopes appropriately** for each block or function to maintain the proper scope hierarchy
4. **Use the generic type parameter** effectively to store relevant metadata about variables

Sources: [src/scope/scope.ts:3-121]()

---

# Page: Graph System

# Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/edge.ts](src/graph/edge.ts)
- [src/graph/graph.ts](src/graph/graph.ts)
- [src/graph/node.ts](src/graph/node.ts)
- [src/modifications/proxies/proxyRemover.ts](src/modifications/proxies/proxyRemover.ts)

</details>



## Purpose and Scope

The Graph System is a utility component of the JavaScript deobfuscator that provides a directed graph data structure primarily used for cycle detection in proxy functions. This system enables the deobfuscator to identify circular dependencies in obfuscated JavaScript code that would otherwise cause infinite recursion if naively replaced.

This document covers the graph implementation and its application in the deobfuscation pipeline. For information about the proxy function removal process that uses this system, see [Proxy Function Removal](#3.1).

Sources: [src/graph/graph.ts:1-123](), [src/graph/node.ts:1-54](), [src/graph/edge.ts:1-43](), [src/modifications/proxies/proxyRemover.ts:12-26]()

## Architecture Overview

The Graph System consists of three main components organized in a simple but effective structure:

```mermaid
classDiagram
    class Graph {
        +Node[] nodes
        +Edge[] edges
        +Map~string,Node~ nodeMap
        +Map~string,Edge~ edgeMap
        +findNode(id: string)
        +hasNode(id: string)
        +findEdge(name: string)
        +hasEdge(name: string)
        +addNode(node: Node)
        +addEdge(edge: Edge)
        +removeNode(node: Node)
        +removeEdge(edge: Edge)
        +roots()
        +leaves()
    }
    
    class Node {
        +string id
        +Edge[] incomingEdges
        +Edge[] outgoingEdges
        +number inDegree
        +number outDegree
    }
    
    class Edge {
        +string name
        +Node source
        +Node target
    }
    
    Graph "1" o-- "*" Node: contains
    Graph "1" o-- "*" Edge: contains
    Edge "1" --> "1" Node: source
    Edge "1" --> "1" Node: target
    Node "1" --> "*" Edge: incomingEdges
    Node "1" --> "*" Edge: outgoingEdges
```

**Graph Component Relationships**

Sources: [src/graph/graph.ts:4-123](), [src/graph/node.ts:3-54](), [src/graph/edge.ts:3-43]()

## Core Components

### Graph Class

The `Graph` class serves as the main container for the graph structure, responsible for managing the collection of nodes and edges.

Key features:
- Storage for nodes and edges with efficient lookup via internal maps
- Methods for adding, finding, and removing nodes and edges
- Utility methods for graph analysis (finding roots and leaves)

```mermaid
flowchart TD
    A["Graph Creation"] --> B["Node Addition"]
    B --> C["Edge Addition"]
    C --> D["Graph Analysis"]
    
    subgraph "Methods"
        B1["addNode()"]
        B2["findNode()"]
        B3["hasNode()"]
        C1["addEdge()"]
        C2["findEdge()"]
        C3["hasEdge()"]
        D1["roots()"]
        D2["leaves()"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
```

**Graph Operations Flow**

Sources: [src/graph/graph.ts:13-122]()

### Node Class

The `Node` class represents a vertex in the graph structure:

- Each node has a unique identifier (`id`)
- Maintains lists of incoming and outgoing edges
- Provides utility getters for calculating in-degree and out-degree

Sources: [src/graph/node.ts:3-53]()

### Edge Class

The `Edge` class represents a directed connection between two nodes:

- Contains references to source and target nodes
- Automatically registers itself with its source and target nodes
- Name is derived from source and target node IDs

Sources: [src/graph/edge.ts:3-42]()

## Implementation Details

### Graph Construction

The graph is built incrementally by adding nodes and edges:

1. Nodes are created with unique identifiers
2. Edges are created by specifying source and target nodes
3. The graph maintains internal maps for efficient lookup of nodes and edges

```typescript
// Example of graph construction (from ProxyRemover)
this.graph = new Graph();
// Add nodes for each proxy function
this.graph.addNode(new Node(proxyFunction.id));
// Add edges for function calls
this.graph.addEdge(new Edge(thisNode, otherNode));
```

Sources: [src/modifications/proxies/proxyRemover.ts:39](), [src/modifications/proxies/proxyRemover.ts:102](), [src/modifications/proxies/proxyRemover.ts:177]()

### Node and Edge Management

The graph provides several methods for managing nodes and edges:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `addNode(node)` | Adds a node to the graph | Adds to array and map for lookup |
| `findNode(id)` | Retrieves a node by ID | Uses map for O(1) lookup |
| `hasNode(id)` | Checks if a node exists | Uses map containment check |
| `addEdge(edge)` | Adds an edge to the graph | Adds to array and map for lookup |
| `findEdge(name)` | Retrieves an edge by name | Uses map for O(1) lookup |
| `hasEdge(name)` | Checks if an edge exists | Uses map containment check |
| `removeNode(node)` | Removes a node | Updates array and map |
| `removeEdge(edge)` | Removes an edge | Updates array and map |

Sources: [src/graph/graph.ts:25-108]()

## Cycle Detection Algorithm

The primary application of the Graph System is detecting cycles in proxy function call relationships. This is implemented in the `ProxyRemover` class:

```mermaid
flowchart TB
    A["Build Graph"] --> B["Add Nodes for Proxy Functions"]
    B --> C["Add Edges for Function Calls"]
    C --> D["Detect Cycles"]
    D --> E["Mark Cyclic Functions"]
    
    subgraph "searchBranch Algorithm"
        F["Start at Node"] --> G["Track Current Branch"]
        G --> H{"Already in Branch?"}
        H -->|"Yes"| I["Mark Cycle"]
        H -->|"No"| J["Continue Search"]
        J --> H
    end
    
    D --- F
```

**Cycle Detection Process**

Sources: [src/modifications/proxies/proxyRemover.ts:151-225]()

### The Recursive Branch Search Algorithm

The cycle detection uses a depth-first search approach with branch tracking:

1. For each node in the graph, a search is initiated
2. The algorithm tracks:
   - All nodes seen across all searches (`seenNodes`)
   - Nodes in the current branch being explored (`branch`)
3. When a node already in the current branch is encountered, a cycle is detected
4. All nodes in the cycle are marked as "cyclic" to prevent their replacement during deobfuscation

```typescript
private searchBranch(node: Node, seenNodes: Set<Node>, branch?: Set<Node>): void {
    if (seenNodes.has(node)) {
        return;
    }
    seenNodes.add(node);

    branch ??= new Set<Node>();
    branch.add(node);

    for (const edge of node.outgoingEdges) {
        const target = edge.target;

        if (branch.has(target)) {
            // cycle found
            this.cyclicProxyFunctionIds.add(target.id);
            for (const node of branch) {
                this.cyclicProxyFunctionIds.add(node.id);
            }
        } else {
            this.searchBranch(target, seenNodes, branch);
        }
    }
}
```

Sources: [src/modifications/proxies/proxyRemover.ts:203-225]()

## Integration with Proxy Function Removal

The graph system is integral to the deobfuscator's proxy function removal process:

```mermaid
flowchart LR
    A["Find Proxy Functions"] --> B["Create Nodes for Functions"]
    B --> C["Create Edges for Function Calls"]
    C --> D["Detect Cycles"]
    D --> E["Replace Non-Cyclic Functions"]
    E --> F["Remove Proxy Functions"]
    
    subgraph "Graph System"
        B
        C
        D
    end
```

**Graph System in Deobfuscation Pipeline**

Key integration points:

1. In `ProxyRemover.findProxyFunctions()`:
   - Each identified proxy function is added as a node to the graph
   - Node IDs match the proxy function IDs

2. In `ProxyRemover.findCycles()`:
   - Edges are added between nodes when one proxy function calls another
   - The `searchBranch()` method detects cycles in the graph
   - Proxy functions involved in cycles are marked to prevent replacement

3. In `ProxyRemover.replaceProxyFunctionUsages()` and `ProxyRemover.removeProxyFunctions()`:
   - Only non-cyclic proxy functions are replaced and removed
   - This prevents potential infinite recursion issues

Sources: [src/modifications/proxies/proxyRemover.ts:102-103](), [src/modifications/proxies/proxyRemover.ts:176-179](), [src/modifications/proxies/proxyRemover.ts:191-194](), [src/modifications/proxies/proxyRemover.ts:249](), [src/modifications/proxies/proxyRemover.ts:279]()

## Performance Considerations

The Graph System is designed for efficiency:

- Node and edge lookups are O(1) operations using internal maps
- The cycle detection algorithm visits each node and edge at most once
- The graph is built incrementally during the deobfuscation process
- Memory usage scales linearly with the number of proxy functions

Sources: [src/graph/graph.ts:17-20](), [src/graph/graph.ts:26-28](), [src/graph/graph.ts:42-44]()

## Summary

The Graph System provides an efficient directed graph implementation used primarily for cycle detection in proxy functions. By identifying circular dependencies, the deobfuscator can safely replace and remove proxy functions without introducing infinite recursion issues. The system consists of three main classes (`Graph`, `Node`, and `Edge`) with clear responsibilities and well-defined interfaces.

Sources: [src/graph/graph.ts:1-123](), [src/graph/node.ts:1-54](), [src/graph/edge.ts:1-43](), [src/modifications/proxies/proxyRemover.ts:151-225]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [input/source.js](input/source.js)
- [output/output.js](output/output.js)

</details>



This page provides practical examples of JavaScript deobfuscation using the javascript-deobfuscator library. These examples demonstrate how different obfuscation techniques are transformed into clean, readable code. For information about the deobfuscation pipeline architecture, see [Deobfuscation Pipeline](#3).

## How to Use These Examples

The following examples demonstrate the capabilities of the deobfuscator for different obfuscation techniques. Each example includes the original obfuscated code, the deobfuscated result, and an explanation of the transformation process.

```mermaid
flowchart LR
    ObfuscatedCode["Obfuscated Code"] --> |"deobfuscate()"| DeobfuscatedCode["Deobfuscated Code"]
    
    subgraph "Applied Transformations"
        ArrayUnpacking["Array Unpacking"]
        ProxyRemoval["Proxy Function Removal"]
        ExpressionSimplification["Expression Simplification"]
        StringConcatenation["String Concatenation"]
        VariableRenaming["Variable Renaming"]
    end
    
    ObfuscatedCode -.-> ArrayUnpacking
    ArrayUnpacking -.-> ProxyRemoval
    ProxyRemoval -.-> ExpressionSimplification
    ExpressionSimplification -.-> StringConcatenation
    StringConcatenation -.-> VariableRenaming
    VariableRenaming -.-> DeobfuscatedCode
```

Sources: [README.md:14-22]()

## Array Unpacking

One common obfuscation technique is to store values (typically strings) in arrays and reference them by index. The deobfuscator can unpack these arrays and replace references with the actual values.

### Example:

In this example, an array contains string literals (some encoded with hex escape sequences), and the code references these array elements to build a message.

Original obfuscated code:
```
const a = ['\x20', '\x57\x6f\x72\x6c\x64', '\x48\x65\x6c\x6c\x6f'];
console.log(a[2] + a[0] + a[1]);
```

Deobfuscated result:
```
console.log('Hello' + ' ' + 'World');
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> identify["Identify Array Declaration"]
    identify --> extract["Extract Array Values"]
    extract --> replace["Replace Array References"]
    replace --> simplify["Simplify Expressions"]
    simplify --> result["Deobfuscated Code"]

    subgraph "Array Values"
        v1["a[0] = ' '"]
        v2["a[1] = 'World'"]
        v3["a[2] = 'Hello'"]
    end

    extract --> v1
    extract --> v2
    extract --> v3
    v1 -.-> replace
    v2 -.-> replace
    v3 -.-> replace
```

Sources: [README.md:27-41]()

## Proxy Function Removal

Proxy functions are functions that simply wrap other functions or operations, adding an unnecessary layer of indirection. The deobfuscator identifies and removes these proxy functions.

### Simple Proxy Functions

These functions directly call another function with the same arguments.

Original obfuscated code:
```
function a(b, c) {
    return someFunction(b, c);
}

const result = a(5, 6);
```

Deobfuscated result:
```
const result = someFunction(5, 6);
```

Sources: [README.md:47-63]()

### Arithmetic Proxy Functions

These functions perform arithmetic operations and return the result.

Original obfuscated code:
```
function a(b, c) {
    return c + 2 * b;
}

const result = a(5, 6);
```

Deobfuscated result:
```
const result = 6 + 2 * 5;
```

Sources: [README.md:67-83]()

### Chained Proxy Functions

Proxy functions can be chained together, creating multiple layers of indirection.

Original obfuscated code:
```
function a(b, c) {
    return c + 2 * b;
}
function b(c, d) {
    return a(c, d);
}
function c(d, e) {
    return b(d, e);
}

const result = c(5, 6);
```

Deobfuscated result:
```
const result = 6 + 2 * 5;
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> build["Build Function Call Graph"]
    build --> identify["Identify Proxy Functions"]
    identify --> replace["Replace Proxy Function Calls"]
    replace --> simplify["Simplify Expressions"]
    simplify --> result["Deobfuscated Code"]

    subgraph "Function Call Graph"
        direction LR
        fnC["c(d,e)"] --> fnB["b(c,d)"]
        fnB --> fnA["a(b,c)"]
        fnA --> expr["c+2*b"]
    end

    build -.-> fnC
    expr -.-> replace
```

Sources: [README.md:87-109]()

## Expression Simplification

The deobfuscator can simplify complex arithmetic expressions and string concatenations.

### Numeric Expression Simplification

Original obfuscated code:
```
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
for (let i = 0x1196 + 0x97b * 0x3 + -0x2e07; i < -0x95 * -0x38 + -0x1a75 + -0x619; i++) {
    total += i;
}
```

Deobfuscated result:
```
let total = 0;
for (let i = 0; i < 10; i++) {
    total += i;
}
```

Sources: [README.md:115-133](), [input/source.js:10-13](), [output/output.js:1-5]()

### String Concatenation Simplification

Original obfuscated code:
```
console.log('He' + 'll' + 'o' + ' Wo' + 'r' + 'ld');
```

Deobfuscated result:
```
console.log('Hello World');
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> identify["Identify Constant Expressions"]
    identify --> evaluate["Evaluate Constant Expressions"]
    evaluate --> replace["Replace With Simplified Values"]
    replace --> result["Deobfuscated Code"]

    subgraph "Expression Evaluation"
        direction TB
        hex1["0x2 * 0x109e"] --> |"Evaluate"| res1["8604"]
        hex2["-0xc * -0x16a"] --> |"Evaluate"| res2["3504"]
        hex3["-0x3234"] --> |"Evaluate"| res3["-12852"]
        add1["8604 + 3504"] --> |"Evaluate"| res4["12108"]
        res4 --> |"+ (-12852)"| final["0"]
    end

    identify -.-> hex1
    identify -.-> hex2
    identify -.-> hex3
    hex1 -.-> add1
    hex2 -.-> add1
    final -.-> replace
```

Sources: [README.md:136-149]()

## Comprehensive Example

This example demonstrates multiple deobfuscation techniques working together:
1. Array unpacking
2. Proxy function removal
3. Expression simplification
4. String concatenation

Original obfuscated code:
```
const ar = [
    '\x48\x65\x6c\x6c\x6f',
    0x95,
    '\x20',
    0x1a75,
    '\x57\x6f\x72\x6c\x64',
    -0x53,
    '\x6c\x6f\x67'
];
const a = function (b, c) {
        return c + 2 * b;
    },
    b = function (c, d) {
        return a(c, d);
    },
    c = function (d, e) {
        return b(d, e);
    };
const message = ar[0] + ar[2] + ar[4];
const result = c(ar[1] * 0x38 + ar[3] + 0x619, 0x12 * ar[5] + 0x1a13 + 0x621);
console[ar[6]](message + ' ' + result);
```

Deobfuscated result:
```
const message = 'Hello World';
const result = 40106;
console.log(message + ' ' + result);
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    
    parse --> extractArray["Extract Array Values"]
    parse --> buildCallGraph["Build Function Call Graph"]
    
    extractArray --> replaceArray["Replace Array References"]
    buildCallGraph --> replaceProxy["Replace Proxy Function Calls"]
    
    replaceArray --> simplify["Simplify Expressions"]
    replaceProxy --> simplify
    
    simplify --> result["Deobfuscated Code"]
    
    subgraph "Array Values"
        direction TB
        v0["ar[0] = 'Hello'"]
        v1["ar[1] = 0x95 (149)"]
        v2["ar[2] = ' '"]
        v3["ar[3] = 0x1a75 (6773)"]
        v4["ar[4] = 'World'"]
        v5["ar[5] = -0x53 (-83)"]
        v6["ar[6] = 'log'"]
    end
    
    subgraph "Function Call Chain"
        direction LR
        fnC["c(d,e)"] --> fnB["b(c,d)"]
        fnB --> fnA["a(b,c)"]
        fnA --> expr["c+2*b"]
    end
    
    extractArray -.-> v0
    extractArray -.-> v1
    extractArray -.-> v2
    extractArray -.-> v3
    extractArray -.-> v4
    extractArray -.-> v5
    extractArray -.-> v6
    
    buildCallGraph -.-> fnC
```

Sources: [README.md:153-189]()

## Real-World Example

Here's a more detailed real-world example from the repository's example files:

Original obfuscated code from input/source.js:
```
const _0x38a2db = ['\x54\x6f\x74a\x6c', '\x6c\x6f\x67', '\x3a\x20'];
const _0x9b58d9 = function(_0x39ddb7) {
    return _0x38a2db[_0x39ddb7 + (-0x6d5 + 0x58 + 0x11 * 0x62)];
}, _0x498b9b = function(_0x48d808, _0x14da1e) {
    return _0x9b58d9(_0x48d808);
}, _0x34c7bc = function(_0x16af1d, _0x27a29e) {
    return _0x498b9b(_0x16af1d);
}, _0x23a1 = _0x34c7bc;
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
for (let i = 0x1196 + 0x97b * 0x3 + -0x2e07; i < -0x95 * -0x38 + -0x1a75 + -0x619; i++) {
    total += i;
}
console[_0x34c7bc(-(0x1e7c + -0x1 * -0x1367 + 0x2ef * -0x11))](_0x498b9b(-(0x1020 + 0x253 + 0x7 * -0x2a2)) + _0x23a1(-(0x12c5 + -0x1887 + -0x1 * -0x5c5)) + total);
```

Deobfuscated result in output/output.js:
```
let total = 0;
for (let i = 0; i < 10; i++) {
  total += i;
}
console.log("Total: " + total);
```

### Transformation Steps:

1. Array unpacking:
   - `_0x38a2db` contains the strings "Total", "log", and ": "
   - These are unpacked and directly inserted into the code

2. Proxy function removal:
   - `_0x9b58d9`, `_0x498b9b`, `_0x34c7bc`, and `_0x23a1` are all proxy functions
   - The chain of function calls is simplified

3. Expression simplification:
   - Arithmetic expressions like `(-0x6d5 + 0x58 + 0x11 * 0x62)` are evaluated
   - The loop boundaries are simplified to `i = 0; i < 10`
   - `total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234` is evaluated to `total = 0`

4. Variable renaming:
   - Hex identifiers like `_0x38a2db` are removed

```mermaid
flowchart TD
    start["Obfuscated Code"] --> ArrayStep["Array Unpacking"]
    ArrayStep --> ProxyStep["Proxy Function Removal"]
    ProxyStep --> ExpressionStep["Expression Simplification"]
    ExpressionStep --> VariableStep["Variable Renaming"]
    VariableStep --> result["Deobfuscated Code"]
    
    subgraph "Deobfuscation Pipeline"
        direction LR
        mod1["ProxyRemover"]
        mod2["ExpressionSimplifier"]
        mod3["ArrayUnpacker"]
        mod4["DeadBranchRemover"]
        mod5["PropertySimplifier"]
        mod6["StringDecoder"]
        mod7["VariableRenamer"]
        
        mod1 --> mod2
        mod2 --> mod3
        mod3 --> mod2b["ExpressionSimplifier<br>(second pass)"]
        mod2b --> mod4
        mod4 --> mod5
        mod5 --> mod6
        mod6 --> mod7
    end
    
    ArrayStep -.-> mod3
    ProxyStep -.-> mod1
    ExpressionStep -.-> mod2
    ExpressionStep -.-> mod2b
    VariableStep -.-> mod7
```

Sources: [input/source.js:1-14](), [output/output.js:1-6]()

## Summary of Deobfuscation Techniques

The following table summarizes the main deobfuscation techniques demonstrated in these examples:

| Technique | Description | Example |
|-----------|-------------|---------|
| Array Unpacking | Replaces array references with their literal values | `a[0] + a[1]` → `'Hello' + 'World'` |
| Proxy Function Removal | Eliminates functions that simply wrap other functions | `function a(x) { return b(x); }` → direct call to `b(x)` |
| Expression Simplification | Evaluates constant expressions | `0x2 * 0x109e + -0x3234` → `0` |
| String Concatenation | Combines string literals | `'He' + 'llo'` → `'Hello'` |
| Property Simplification | Converts computed to static properties | `console['log']` → `console.log` |
| Variable Renaming | Renames obfuscated identifiers | `_0x1234` → meaningful names |

For more detailed information about each deobfuscation technique, see:
- [Proxy Function Removal](#3.1)
- [Expression Simplification](#3.2)
- [Array Unpacking](#3.3)
- [Variable Renaming](#3.4)
- [String Decoding](#3.5)
- [Property Simplification](#3.6)

Sources: [README.md:14-22]()

---

# Page: Example: Proxy Function Removal

# Example: Proxy Function Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input/source.js](input/source.js)
- [output/output.js](output/output.js)
- [src/modifications/proxies/proxyRemover.ts](src/modifications/proxies/proxyRemover.ts)

</details>



This page demonstrates the proxy function removal feature of the JavaScript deobfuscator through a practical example. It illustrates how the system identifies, analyzes, and replaces proxy functions to simplify obfuscated code. For details on the implementation of the proxy remover system itself, see [Proxy Function Removal](#3.1).

## What are Proxy Functions?

In the context of obfuscated JavaScript, proxy functions are functions that simply forward calls to other functions or return simple expressions without performing significant computation. They act as "middlemen" that make code harder to read by adding unnecessary indirection.

A typical proxy function pattern looks like:

```javascript
function a(x, y) {
  return b(x);
}
```

Where `a` is just a wrapper around `b`, often with unused parameters.

Sources: [src/modifications/proxies/proxyRemover.ts:293-316](), [src/modifications/proxies/proxyRemover.ts:323-348]()

## Proxy Function Chain Example

The example obfuscated code contains a chain of proxy functions that ultimately access elements from an array:

```mermaid
flowchart LR
    subgraph "Proxy Function Chain"
        direction LR
        A["Console.log call"] --> B["_0x34c7bc()"]
        A --> C["_0x498b9b()"]
        A --> D["_0x23a1()"]
        B --> C
        C --> E["_0x9b58d9()"]
        D --> B
        E --> F["_0x38a2db[index]"]
        F --> G["String value"]
    end
```

This chain creates multiple layers of indirection to make the code difficult to understand. The deobfuscator's goal is to collapse this chain and directly access the string values.

Sources: [input/source.js:3-9](), [input/source.js:14]()

## Before and After

### Before: Obfuscated Code

The original obfuscated code contains an array of encoded strings and several proxy functions that access these strings:

```mermaid
graph TD
    subgraph "Obfuscated Code Structure"
        A["Array _0x38a2db"] --> |"stores"| B["Encoded strings"]
        C["_0x9b58d9"] --> |"accesses"| A
        D["_0x498b9b"] --> |"calls"| C
        E["_0x34c7bc"] --> |"calls"| D
        F["_0x23a1"] --> |"alias of"| E
        G["console.log call"] --> |"uses"| D
        G --> |"uses"| E
        G --> |"uses"| F
    end
```

The code from the input file shows:
- An array storing encoded strings (`_0x38a2db`)
- A chain of proxy functions (`_0x9b58d9`, `_0x498b9b`, `_0x34c7bc`, `_0x23a1`)
- Usage of these functions to access strings and perform console logging

Sources: [input/source.js:1-14]()

### After: Deobfuscated Code

After proxy function removal, the code is significantly simpler:

```mermaid
graph TD
    subgraph "Deobfuscated Code Structure"
        A["console.log call"] --> |"directly uses"| B["String literals"]
        C["Simple arithmetic"] --> |"calculates"| D["total"]
        A --> |"displays"| D
    end
```

The deobfuscated code directly uses the string literals and performs straightforward operations without the indirection of proxy functions.

Sources: [output/output.js:1-5]()

## How Proxy Function Removal Works

The proxy function removal process in the deobfuscator follows these steps:

```mermaid
flowchart TD
    A["1. Find Proxy Functions"] --> B["2. Find Aliases"]
    B --> C["3. Find Cycles in Function Calls"]
    C --> D["4. Replace Proxy Function Usages"]
    D --> E["5. Optionally Remove Proxy Functions"]

    subgraph "Identification Criteria"
        F["Function with single return statement"]
        G["Return value is a simple expression"]
        H["No complex body or scope declarations"]
        I["Pattern matching for function declarations and expressions"]
    end
```

Sources: [src/modifications/proxies/proxyRemover.ts:45-53]()

### 1. Find Proxy Functions

The system identifies proxy functions by looking for functions that:
- Have a single `return` statement
- Return a simple expression (call, binary, unary, etc.)
- Don't contain complex nested scopes

It identifies both function declarations and function expressions assigned to variables.

Sources: [src/modifications/proxies/proxyRemover.ts:59-113](), [src/modifications/proxies/proxyRemover.ts:293-348]()

### 2. Find Aliases

The system also detects variable reassignments that create aliases for proxy functions, like:

```javascript
const a = function(x) { return b(x); };
const c = a; // This is an alias
```

Finding aliases is crucial because obfuscated code often creates multiple names for the same functionality.

Sources: [src/modifications/proxies/proxyRemover.ts:118-149](), [src/modifications/proxies/proxyRemover.ts:355-362]()

### 3. Cycle Detection

A critical step is detecting cycles in proxy function calls to prevent infinite recursion during replacement. The system:
- Builds a directed graph of function calls
- Uses a graph search algorithm to find cycles
- Marks functions involved in cycles to avoid replacing them

```mermaid
flowchart LR
    subgraph "Graph Based Cycle Detection"
        A["Create Graph"] --> B["Add nodes for each proxy function"]
        B --> C["Add edges for function calls"]
        C --> D["Search for cycles"]
        D --> E["Mark cyclic functions"]
    end
```

Sources: [src/modifications/proxies/proxyRemover.ts:154-225]()

### 4. Replace Proxy Function Usages

Once proxy functions are identified and cycles detected, the system replaces calls to proxy functions with their actual implementation:

- For each function call to a known proxy function
- If the function isn't part of a cycle
- Replace the call with the proxy function's body
- Apply replacements recursively to handle chains of proxy functions

Sources: [src/modifications/proxies/proxyRemover.ts:232-271](), [src/modifications/proxies/proxyRemover.ts:368-370]()

### 5. Optionally Remove Proxy Functions

Finally, if configured to do so, the system removes the proxy function definitions from the code, since they're no longer needed after replacement.

Sources: [src/modifications/proxies/proxyRemover.ts:276-287]()

## Example Transformation Analysis

Let's analyze how the proxy functions in our example are processed:

```mermaid
flowchart TD
    subgraph "Example Transformation"
        A["Original: console[_0x34c7bc(-0x1e7c)...]"] 
        B["Identify _0x34c7bc as proxy function<br>that calls _0x498b9b"]
        C["Identify _0x498b9b as proxy function<br>that calls _0x9b58d9"]
        D["Identify _0x9b58d9 as proxy function<br>that accesses array _0x38a2db"]
        E["Replace _0x34c7bc(-0x1e7c) with 'log'"]
        F["Replace other proxy calls with string literals"]
        G["Final: console.log('Total: ' + total)"]
        
        A --> B --> C --> D --> E --> F --> G
    end
```

The transformation eliminates all proxy functions and simplifies:
1. `_0x38a2db` array of obfuscated strings
2. `_0x9b58d9` function that accesses this array
3. `_0x498b9b` function that calls `_0x9b58d9`
4. `_0x34c7bc` function that calls `_0x498b9b`
5. `_0x23a1` alias of `_0x34c7bc`

Resulting in direct use of string literals and a clean `console.log("Total: " + total)` statement.

Sources: [input/source.js:1-14](), [output/output.js:1-5]()

## Summary

This example demonstrates how the JavaScript deobfuscator handles proxy functions - a common obfuscation technique. By identifying, analyzing, and replacing these functions, the deobfuscator significantly simplifies the code while preserving its original functionality.

The proxy function removal process is particularly effective when combined with other deobfuscation techniques like array unpacking (see [Example: Array Unpacking](#5.2)) and expression simplification, which together can transform highly obfuscated code into readable, maintainable JavaScript.

---

# Page: Example: Array Unpacking

# Example: Array Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input/source.js](input/source.js)
- [output/output.js](output/output.js)
- [src/modifications/arrays/arrayUnpacker.ts](src/modifications/arrays/arrayUnpacker.ts)

</details>



## Purpose and Scope

This document explains array unpacking in the context of JavaScript deobfuscation, using a specific example to demonstrate how the deobfuscator identifies, unpacks, and optionally removes obfuscated arrays. Array unpacking is a common technique needed to deobfuscate code where values (often strings) are stored in arrays and accessed by index to make the code harder to read. For information about the general deobfuscation pipeline, see [Deobfuscation Pipeline](#3).

## What is Array Unpacking?

Array unpacking refers to the process of identifying arrays used for obfuscation and replacing array access expressions with their literal values. Obfuscators commonly store strings and other values in arrays and then reference them by index throughout the code, making the original values difficult to read at a glance.

```mermaid
flowchart LR
    subgraph "Before Unpacking"
        A["const arr = ['hello', 'world']"]
        B["console.log(arr[0] + ' ' + arr[1])"]
    end
    
    subgraph "After Unpacking"
        C["const arr = ['hello', 'world']"]
        D["console.log('hello' + ' ' + 'world')"]
    end
    
    subgraph "After Removal (Optional)"
        E["console.log('hello' + ' ' + 'world')"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:29-37]()

## Example of Obfuscated Code Using Arrays

Let's examine an obfuscated code example that uses arrays:

```
const _0x38a2db = ['\x54\x6f\x74a\x6c', '\x6c\x6f\x67', '\x3a\x20'];
const _0x9b58d9 = function(_0x39ddb7) {
	return _0x38a2db[_0x39ddb7 + (-0x6d5 + 0x58 + 0x11 * 0x62)];
}, _0x498b9b = function(_0x48d808, _0x14da1e) {
    return _0x9b58d9(_0x48d808);
}, _0x34c7bc = function(_0x16af1d, _0x27a29e) {
    return _0x498b9b(_0x16af1d);
}, _0x23a1 = _0x34c7bc;
let total = 0x2 * 0x109e + -0xc * 0x16a + -0x3234;
for (let i = 0x1196 + 0x97b * 0x3 + -0x2e07; i < -0x95 * 0x38 + -0x1a75 + -0x619; i++) {
	total += i;
}
console[_0x34c7bc(-(0x1e7c + -0x1 * 0x1367 + 0x2ef * -0x11))](_0x498b9b(-(0x1020 + 0x253 + 0x7 * -0x2a2)) + _0x23a1(-(0x12c5 + -0x1887 + -0x1 * -0x5c5)) + total);
```

In this example:
1. The array `_0x38a2db` contains three hex-encoded strings: "Total", "log", and ": "
2. The functions `_0x9b58d9`, `_0x498b9b`, and `_0x34c7bc` are proxy functions that ultimately access the array values
3. The code calculates a sum but obscures both the algorithm and the output by using array access and complex numeric expressions

Sources: [input/source.js:1-14]()

## How Array Unpacking Works

The `ArrayUnpacker` class handles the array unpacking process through these main steps:

```mermaid
flowchart TD
    Start["Start ArrayUnpacker.execute()"] --> FindArrays["Find literal arrays 
    in the AST"]
    FindArrays --> AnyFound{"Were new arrays
    found?"}
    AnyFound -->|Yes| Unpack["Replace array accesses
    with literal values"]
    Unpack --> FindArrays
    AnyFound -->|No| ShouldRemove{"Should remove
    arrays?"}
    ShouldRemove -->|Yes| Remove["Remove array declarations
    that were unpacked"]
    ShouldRemove -->|No| End["End"]
    Remove --> End
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:29-37]()

### Array Identification

The deobfuscator identifies literal array declarations by looking for variable declarations with array expressions containing only literals.

```mermaid
classDiagram
    class ArrayDeclaration {
        Criteria: 
        - Node type is VariableDeclarator
        - Binding is a BindingIdentifier
        - Init is an ArrayExpression
        - All array elements are literals
    }
    
    class ArrayAccess {
        Criteria:
        - Node type is ComputedMemberExpression
        - Object is an IdentifierExpression
        - Expression is a LiteralNumericExpression
    }
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:127-147]()

### The Unpacking Process

For our example, the deobfuscator:

1. Identifies `_0x38a2db` as a literal array with string elements
2. Finds computed member expressions like `_0x38a2db[index]` 
3. Evaluates the index and replaces the expression with the corresponding array element
4. Optionally removes the array declaration if it's no longer needed

```mermaid
flowchart TB
    subgraph "AST Transformation"
        direction TB
        A["ComputedMemberExpression
        object: _0x38a2db
        expression: LiteralNumericExpression(0)"] 
        -->
        B["LiteralStringExpression
        value: 'Total'"]
    end
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:76-105]()

## The Deobfuscation Result

After array unpacking (and other deobfuscation steps), the obfuscated code becomes:

```
let total = 0;
for (let i = 0; i < 10; i++) {
  total += i;
}
console.log("Total: " + total);
```

Note how the array unpacking:
1. Replaced the array lookups with the actual string values
2. Removed the unnecessary array declaration
3. Made the code significantly more readable

Sources: [output/output.js:1-6]()

## Technical Implementation Details

The `ArrayUnpacker` class in the JavaScript Deobfuscator contains several key methods:

| Method | Purpose |
|--------|---------|
| `execute()` | Main entry point that runs the unpacking process |
| `findArrays()` | Identifies literal arrays and stores them in their respective scopes |
| `unpackArrays()` | Replaces array access expressions with their corresponding values |
| `removeArrays()` | Removes array declarations that have been unpacked |
| `isLiteralArrayDeclaration()` | Determines if a node is an array declaration with only literals |
| `isSimpleArrayAccess()` | Identifies nodes that are accessing an array by index |

Sources: [src/modifications/arrays/arrayUnpacker.ts:29-147]()

### Scope Management

The `ArrayUnpacker` maintains scope information to correctly handle arrays that might be defined in different scopes. Each array is stored in its appropriate scope using the `Scope` class.

```mermaid
flowchart TD
    subgraph "Scope Hierarchy"
        GlobalScope["Global Scope"] --> BlockScope1["Block Scope 1"]
        GlobalScope --> BlockScope2["Block Scope 2"]
        BlockScope1 --> FunctionScope["Function Body Scope"]
    end
    
    subgraph "Array Tracking"
        Array1["Array 1 in Global Scope"] -.-> GlobalScope
        Array2["Array 2 in Block Scope"] -.-> BlockScope1
    end
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:43-71](), [src/modifications/arrays/arrayUnpacker.ts:9-13]()

## Integration in the Deobfuscation Pipeline

The `ArrayUnpacker` is one component of the larger deobfuscation pipeline. Its position is strategic:

```mermaid
flowchart LR
    subgraph "Deobfuscation Pipeline"
        A["ProxyRemover"] --> B["ExpressionSimplifier (First Pass)"]
        B --> C["ArrayUnpacker"]
        C --> D["ExpressionSimplifier (Second Pass)"]
        D --> E["DeadBranchRemover"]
        E --> F["PropertySimplifier"]
        F --> G["StringDecoder"]
        G --> H["VariableRenamer"]
    end
```

The `ArrayUnpacker` is positioned after the first pass of expression simplification and before the second pass, because:
1. Some array indices might contain complex expressions that should be simplified first
2. After array unpacking, new expressions become available that can be further simplified

Sources: [src/modifications/arrays/arrayUnpacker.ts:1-7]()

## Configuration Options

The `ArrayUnpacker` supports two main configuration options:

1. **Array Unpacking** (enabled by default): Replaces array access expressions with their literal values
2. **Array Removal** (optional): Removes array declarations that have been successfully unpacked

These options can be controlled through the configuration object when using the deobfuscator:

```mermaid
classDiagram
    class Config {
        +Arrays arrays
    }
    
    class Arrays {
        +boolean unpackArrays
        +boolean removeArrays
    }
    
    Config *-- Arrays
```

Sources: [src/modifications/arrays/arrayUnpacker.ts:19-24]()

## Summary

Array unpacking is an essential deobfuscation technique that significantly improves code readability by replacing array access expressions with their literal values. The example demonstrated how arrays can be used to obscure strings and other values in obfuscated code, and how the deobfuscator successfully unpacks these arrays to restore the original, readable code.

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive guidance on building the JavaScript Deobfuscator from source and setting up a development environment for contributing to the project. For information about using the deobfuscator as a library or CLI tool, see [Installation & Usage](#1.1).

## Development Environment Setup

To begin working with the JavaScript Deobfuscator codebase, you'll need to set up a proper development environment.

### Prerequisites

- **Node.js** (v14 or later recommended)
- **npm** (v6 or later recommended)
- **Git**

### Setting Up Local Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/ben-sb/javascript-deobfuscator.git
   cd javascript-deobfuscator
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the TypeScript compiler in watch mode (optional for development):
   ```bash
   npx tsc --watch
   ```

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dependencies"]
    Install --> Develop["Make Code Changes"]
    Develop --> Build["Build Project"]
    Build --> Test["Test Changes"]
    Test --> Format["Format Code"]
    Format --> Commit["Commit & Push"]
```

Sources: [package.json:1-33]()

## Project Structure

The JavaScript Deobfuscator project follows a straightforward structure organized around the TypeScript/JavaScript ecosystem.

```mermaid
graph TD
    Root["Project Root"] --> Src["src/"]
    Root --> NodeModules["node_modules/"]
    Root --> Dist["dist/"]
    Root --> Config["Configuration Files"]
    
    Src --> IndexTs["index.ts<br>(Main API)"]
    Src --> CliTs["cli.ts<br>(CLI Interface)"]
    Src --> Core["deobfuscator.ts<br>(Core Logic)"]
    Src --> Modifications["modifications/<br>(Transformation Classes)"]
    Src --> Utils["utils/<br>(Helper Functions)"]
    
    Config --> Package["package.json"]
    Config --> TSConfig["tsconfig.json"]
    Config --> GitIgnore[".gitignore"]
    
    Dist --> IndexJs["index.js"]
    Dist --> CliJs["cli.js"]
    Dist --> TypeDefs["index.d.ts"]
```

### Key Directories

- **src/**: Source TypeScript files
  - **modifications/**: Contains all the transformation classes that inherit from the base `Modification` class
  - **utils/**: Helper functions and utilities
- **dist/**: Compiled JavaScript output (generated during build)
- **node_modules/**: External dependencies

### Configuration Files

- **package.json**: Defines project metadata, dependencies, and scripts
- **tsconfig.json**: TypeScript compiler configuration
- **.gitignore**: Specifies intentionally untracked files

Sources: [package.json:1-33](), [tsconfig.json:1-74](), [.gitignore:1-122]()

## Build Process

The project uses TypeScript for type safety and modern JavaScript features. The build process transpiles TypeScript code to JavaScript.

### Build Commands

| Command | Description |
|---------|-------------|
| `npm run prepare` | Compiles TypeScript code (runs automatically during installation) |
| `npm start` | Compiles TypeScript and runs the CLI |
| `npm run pretty` | Formats code using Prettier |

### Build Pipeline

```mermaid
graph TD
    Source["src/**/*.ts Files"] --> TSC["TypeScript Compiler (tsc)"]
    TSC --> CompiledJS["JavaScript Files"]
    TSC --> TypeDefs["Type Definitions (.d.ts)"]
    CompiledJS --> CLI["dist/cli.js<br>(Command Line Interface)"]
    CompiledJS --> API["dist/index.js<br>(Programmatic API)"]
    TypeDefs --> NPM["NPM Package<br>(js-deobfuscator)"]
    CLI --> NPM
    API --> NPM
```

The TypeScript compiler reads the configuration from `tsconfig.json` and outputs compiled JavaScript to the `dist/` directory.

Sources: [package.json:8-12](), [tsconfig.json:1-74]()

## TypeScript Configuration

The project uses TypeScript for strong typing and modern JavaScript features. The `tsconfig.json` file configures the TypeScript compiler with the following key settings:

- **Target**: ES2019 JavaScript
- **Module System**: CommonJS (for Node.js compatibility)
- **Output Directory**: ./dist
- **Declaration Files**: Enabled (generates .d.ts files)
- **Strict Type Checking**: Enabled

For the full configuration, see [tsconfig.json:1-74]().

Sources: [tsconfig.json:1-74]()

## Dependencies

The JavaScript Deobfuscator relies on several key dependencies:

### Runtime Dependencies

| Dependency | Purpose |
|------------|---------|
| commander | Powers the command-line interface |
| shift-parser | Parses JavaScript code into AST |
| shift-ast | Abstract Syntax Tree definitions |
| shift-codegen | Generates JavaScript code from AST |
| shift-validator | Validates AST structure |
| estraverse | Helps with AST traversal |
| uuid | Generates unique identifiers |

### Development Dependencies

| Dependency | Purpose |
|------------|---------|
| typescript | TypeScript compiler |
| @types/* | Type definitions for libraries |
| ts-loader | TypeScript loader for webpack |
| webpack | Module bundler |
| prettier | Code formatter |

Sources: [package.json:15-32]()

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant Remote as "GitHub Repository"
    
    Dev->>Local: 1. Clone repository
    Dev->>Local: 2. Install dependencies (npm install)
    Dev->>Local: 3. Make code changes
    Dev->>Local: 4. Build project (npm run prepare)
    Dev->>Local: 5. Format code (npm run pretty)
    Dev->>Local: 6. Commit changes
    Dev->>Remote: 7. Push changes / Create PR
```

### Making Changes

1. Create a feature branch
2. Implement your changes
3. Build the project using `npm run prepare`
4. Format your code with `npm run pretty`
5. Test your changes thoroughly
6. Commit your changes with a descriptive message
7. Push your branch and create a pull request

### Code Style Guidelines

The project uses Prettier for consistent code formatting. Before submitting changes, run:

```bash
npm run pretty
```

This ensures all code follows the project's formatting standards.

Sources: [package.json:8-12]()

## Release Process

Building for release follows these steps:

1. Ensure all tests pass
2. Update version number in `package.json`
3. Run the build process: `npm run prepare`
4. Publish to npm: `npm publish`

The `prepare` script ensures TypeScript is compiled before publishing.

Sources: [package.json:2-12]()

## Troubleshooting Common Build Issues

### Missing Dependencies
If you encounter errors about missing dependencies, ensure you've run `npm install` properly.

### TypeScript Compilation Errors
Make sure your TypeScript version matches the one specified in `package.json`. TypeScript compilation errors usually indicate type incompatibilities that must be fixed.

### Distribution Directory Missing
The `dist/` directory is excluded from version control (see `.gitignore`) and is generated during the build process. If missing, run `npm run prepare`.

Sources: [.gitignore:86-86](), [package.json:10-10]()

## Webpack Integration

While the primary build process uses TypeScript's compiler directly, webpack configuration is included for more advanced bundling scenarios. This can be helpful when creating browser-compatible bundles or optimizing output.

Sources: [package.json:29-31]()