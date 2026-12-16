<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/main.js](src/main.js)

</details>



## Purpose and Scope

Decode-js is a JavaScript deobfuscation framework built on Babel's Abstract Syntax Tree (AST) capabilities. It transforms heavily obfuscated JavaScript code into more readable and maintainable code by systematically analyzing and modifying the code's structure. This tool is designed for security researchers, developers, and analysts who need to understand or modify obfuscated JavaScript.

For installation and usage instructions, see [Installation and Setup](#2).

Sources: [README.md:1-17](), [package.json:1-27]()

## System Architecture

Decode-js employs a plugin-based architecture where specialized deobfuscation plugins handle different obfuscation techniques.

```mermaid
flowchart TD
    Input["Obfuscated JavaScript"] --> CLI["Command Line Interface"]
    CLI --> PluginSelection["Plugin Selection\n(main.js)"]
    
    PluginSelection -->|"type: obfuscator"| ObfuscatorPlugin["PluginObfuscator"]
    PluginSelection -->|"type: sojsonv7"| SojsonV7Plugin["PluginSojsonV7"]
    PluginSelection -->|"type: sojson"| SojsonPlugin["PluginSojson"]
    PluginSelection -->|"type: common"| CommonPlugin["PluginCommon"]
    PluginSelection -->|"type: jjencode"| JJEncodePlugin["PluginJjencode"]
    PluginSelection -->|"type: awsc"| AwscPlugin["PluginAwsc"]
    
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin & CommonPlugin & JJEncodePlugin & AwscPlugin --> DeobfuscatedCode["Deobfuscated JavaScript"]
    DeobfuscatedCode --> OutputFile["Output File"]
    
    subgraph "Core Components"
        BabelTools["Babel AST Tools\n(@babel/parser,\n@babel/traverse,\n@babel/generator)"]
        ASTVisitors["AST Visitors\n(Code Transformers)"]
        IsolatedVM["isolated-vm\n(Safe Code Execution)"]
    end
    
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin & CommonPlugin & JJEncodePlugin & AwscPlugin --- BabelTools
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin & CommonPlugin & JJEncodePlugin & AwscPlugin --- ASTVisitors
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin --- IsolatedVM
```

Sources: [src/main.js:1-8](), [src/main.js:28-46](), [package.json:12-21]()

## Deobfuscation Pipeline

The typical deobfuscation process follows a transformation pipeline that converts obfuscated code into more readable form:

```mermaid
flowchart LR
    Input["Obfuscated JS"] --> Parser["@babel/parser"]
    Parser --> AST["Abstract Syntax Tree"]
    
    subgraph "Transformation Process"
        direction LR
        StringArrayDecode["String Array Decoding"]
        ControlFlowFlatten["Control Flow Flattening Removal"]
        DeadCodeRemoval["Dead Code Elimination"]
        ConstantEvaluation["Constant Expression Evaluation"]
        CodeStructureCleanup["Code Structure Cleanup"]
    end
    
    AST --> StringArrayDecode
    StringArrayDecode --> ControlFlowFlatten
    ControlFlowFlatten --> DeadCodeRemoval
    DeadCodeRemoval --> ConstantEvaluation
    ConstantEvaluation --> CodeStructureCleanup
    
    CodeStructureCleanup --> TransformedAST["Transformed AST"]
    TransformedAST --> Generator["@babel/generator"]
    Generator --> Output["Deobfuscated JS"]
    
    IsolatedVM["isolated-vm"] -.- StringArrayDecode
    IsolatedVM -.- ControlFlowFlatten
```

Sources: [README.md:3-17](), [package.json:12-21]()

## Supported Deobfuscation Types

Decode-js supports multiple obfuscation techniques through specialized plugins:

| Plugin Type | Description | Main Target |
|-------------|-------------|------------|
| `obfuscator` | Handles code obfuscated by JavaScript Obfuscator tools | General JavaScript obfuscator output |
| `sojson` | Deobfuscates code processed by sojson.com | sojson.com obfuscated code |
| `sojsonv7` | Handles newer version of sojson obfuscation | jsjiami.com.v7 obfuscated code |
| `common` | Applies common deobfuscation techniques | High-frequency local obfuscation |
| `jjencode` | Processes JJEncoded JavaScript | JJEncoded JavaScript |
| `awsc` | Specific deobfuscator for certain patterns | Specialized case |

For more detailed information on each plugin, see [Deobfuscation Plugins](#3).

Sources: [src/main.js:34-46](), [README.md:49-53]()

## Obfuscation Techniques Addressed

Decode-js addresses the following obfuscation techniques:

- **String Array Obfuscation**: Conceals strings in arrays with accessor functions, including rotated arrays and chained calls
- **Control Flow Flattening**: Converts normal code flow into switch-case structures to hide execution logic
- **Dead Code Injection**: Adds non-functional code to confuse analysis
- **Code Transformations**: Handles object expressions, string splitting, and similar obfuscation techniques
- **Self-Protection Mechanisms**: Removes code that prevents debugging or console output

```mermaid
classDiagram
    class DeobfuscationCapabilities {
        StringArrayHandling
        ControlFlowRestoration
        DeadCodeRemoval
        CodeTransformation
        SelfProtectionRemoval
    }
    
    class StringArrayHandling {
        +Decodes obfuscated strings
        +Handles rotation mechanisms
        +Resolves wrapper functions
        +Processes chained calls
    }
    
    class ControlFlowRestoration {
        +Flattens switch-based control flow
        +Restores normal code execution path
    }
    
    class DeadCodeRemoval {
        +Eliminates non-functional code
        +Removes unused variables
        +Simplifies expressions
    }
    
    class CodeTransformation {
        +Resolves object expressions
        +Combines split strings
        +Simplifies complex expressions
    }
    
    class SelfProtectionRemoval {
        +Removes self-defending code
        +Eliminates debug protection
        +Restores console output
    }
    
    DeobfuscationCapabilities *-- StringArrayHandling
    DeobfuscationCapabilities *-- ControlFlowRestoration
    DeobfuscationCapabilities *-- DeadCodeRemoval
    DeobfuscationCapabilities *-- CodeTransformation
    DeobfuscationCapabilities *-- SelfProtectionRemoval
```

Sources: [README.md:3-17]()

## Core Components

### Command-Line Interface

Decode-js provides a simple command-line interface for executing deobfuscation tasks. The CLI accepts parameters for specifying the deobfuscation type, input file, and output file.

```
npm run decode -- -t [type] [-i input.js] [-o output.js]
```

The tool also provides shorthand commands for common deobfuscation types:

| Command | Description |
|---------|-------------|
| `npm run deob` | Run obfuscator plugin |
| `npm run deso` | Run sojson plugin |
| `npm run desov7` | Run sojsonv7 plugin |

Sources: [package.json:4-10](), [README.md:37-42](), [README.md:44-46](), [src/main.js:9-26]()

### Plugin System

The plugin system is the core of decode-js. Each plugin is responsible for a specific type of obfuscation and implements the appropriate deobfuscation techniques. Plugins are selected based on the `-t` parameter provided to the CLI.

```mermaid
flowchart TD
    Main["main.js"] --> ReadFile["Read Source Code"]
    ReadFile --> PluginSelection{"Select Plugin\nBased on Type"}
    
    PluginSelection -->|"type === 'obfuscator'"| ObfuscatorPlugin["PluginObfuscator()"]
    PluginSelection -->|"type === 'sojsonv7'"| SojsonV7Plugin["PluginSojsonV7()"]
    PluginSelection -->|"type === 'sojson'"| SojsonPlugin["PluginSojson()"]
    PluginSelection -->|"type === 'common'"| CommonPlugin["PluginCommon()"]
    PluginSelection -->|"type === 'jjencode'"| JJEncodePlugin["PluginJjencode()"]
    PluginSelection -->|"type === 'awsc'"| AwscPlugin["PluginAwsc()"]
    
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin & CommonPlugin & JJEncodePlugin & AwscPlugin --> ProcessedCode["Processed Code"]
    ProcessedCode --> WriteFile["Write Output File"]
```

Sources: [src/main.js:28-46]()

### AST Transformation System

The AST transformation system uses Babel's parser, traversal, and generator tools to manipulate the code structure. It relies on specialized AST visitors to perform various transformations:

- Constant expression calculation
- Unused variable removal
- Unreachable code elimination
- Control flow restoration
- Code structure simplification

For more details on AST visitors, see [AST Visitors](#4).

Sources: [package.json:12-15]()

### Evaluation System

Decode-js uses the `isolated-vm` module to safely execute code during deobfuscation. This is particularly important for string array decoding and control flow restoration, where executing parts of the obfuscated code in a controlled environment helps determine runtime values and behavior.

For more information on the plugin evaluation system, see [Plugin Evaluation System](#3.6).

Sources: [package.json:20](), [README.md:21-23]()

## Related Projects

Decode-js exists in an ecosystem of JavaScript deobfuscation tools. The project acknowledges the following related projects:

- cilame/v_jstools
- j4k0xb/webcrack
- NXY666/Jsjiemi

Sources: [README.md:63-67]()

---

