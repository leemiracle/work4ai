# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides comprehensive instructions for installing and configuring the `decode-js` JavaScript deobfuscation framework. It covers the system requirements, installation process, configuration options, and basic usage patterns to help you get started with the tool.

## Prerequisites

Before installing `decode-js`, ensure your system meets the following requirements:

- **Node.js**: Version 18.x or higher
- **npm**: For package management (usually comes with Node.js)
- **C++ Build Tools**: Required by the `isolated-vm` dependency

The framework relies heavily on `isolated-vm`, which has specific system requirements that might vary based on your operating system. If you encounter issues during installation, please refer to the [isolated-vm requirements documentation](https://github.com/laverdet/isolated-vm?tab=readme-ov-file#requirements).

Sources: [README.md:21-23](), [package.json:12-21]()

## Installation Process

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Verify Installation"]
    C --> D["Ready to Use"]
    
    subgraph "Installation Commands"
        B1["npm install"]
    end
    
    B -.-> B1
```

### Step 1: Clone the Repository

Clone the `decode-js` repository to your local machine:

```bash
git clone https://github.com/echo094/decode-js.git
cd decode-js
```

### Step 2: Install Dependencies

Install all required dependencies using npm:

```bash
npm install
```

This command will install all dependencies listed in the package.json file, including:

| Category | Key Dependencies |
|----------|-----------------|
| AST Processing | @babel/parser, @babel/traverse, @babel/generator, @babel/types |
| Code Execution | isolated-vm |
| Code Quality | eslint, prettier |
| Testing | vitest |

Sources: [package.json:12-26]()

## Configuration and Usage

### Input and Output Files

By default, `decode-js` looks for an input file named `input.js` in the project root directory and outputs the deobfuscated code to `output.js`. Both of these can be overridden using command-line arguments.

**Important**: The input file should only contain obfuscated code without any additional non-obfuscated content.

Sources: [README.md:55-61](), [.gitignore:106-107]()

### Command Structure

```mermaid
flowchart TD
    Start["Execute Command"] --> CommandType{"Command Type"}
    CommandType -->|"Shorthand Script"| NPMRun["npm run xxx"]
    CommandType -->|"Full Command"| FullCmd["npm run decode -- -t type [-i input.js] [-o output.js]"]
    
    NPMRun --> Predefined["Predefined Plugin Commands:<br/>deob - obfuscator<br/>deso - sojson<br/>desov7 - sojsonv7"]
    
    FullCmd --> Arguments["Command Arguments:<br/>-t: Plugin type<br/>-i: Input file path<br/>-o: Output file path"]
    
    Predefined --> ProcessFile["Process File"]
    Arguments --> ProcessFile
    
    ProcessFile --> Output["Generate Deobfuscated Code"]
```

### Basic Usage

The framework can be run using either predefined scripts or a full command with options:

#### Using Predefined Scripts

```bash
npm run deob    # For obfuscator-type deobfuscation
npm run deso    # For sojson-type deobfuscation
npm run desov7  # For sojsonv7-type deobfuscation
```

#### Using Full Command

```bash
npm run decode -- -t obfuscator -i ./path/to/input.js -o ./path/to/output.js
```

Command-line arguments:
- `-t`: Deobfuscation plugin type
- `-i`: Input file path (default: `input.js`)
- `-o`: Output file path (default: `output.js`)

Sources: [package.json:4-10](), [README.md:37-46]()

## Supported Deobfuscation Types

The framework supports various types of obfuscation, each addressed by a specific plugin:

| Plugin Type | Description | Command |
|-------------|-------------|---------|
| `obfuscator` | Handles javascript-obfuscator style obfuscation | `npm run deob` |
| `sojson` | Handles sojson.com obfuscation | `npm run deso` |
| `sojsonv7` | Handles jsjiami.com.v7 obfuscation | `npm run desov7` |
| `common` | General purpose deobfuscation for high-frequency local obfuscation | `-t common` |
| `jjencode` | Handles JJEncode obfuscation | `-t jjencode` |
| `awsc` | Specialized plugin for specific obfuscation types | `-t awsc` |

Each plugin is designed to handle specific obfuscation techniques and patterns.

Sources: [README.md:49-53](), [package.json:6-8]()

## Plugin Selection and Execution Flow

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> CLI["Command Line Interface"]
    CLI --> PluginSelect{"Plugin Selection"}
    
    PluginSelect -->|"-t obfuscator"| Obfuscator["obfuscator.js Plugin"]
    PluginSelect -->|"-t sojson"| Sojson["sojson.js Plugin"]
    PluginSelect -->|"-t sojsonv7"| SojsonV7["sojsonv7.js Plugin"]
    PluginSelect -->|"-t common"| Common["common.js Plugin"]
    PluginSelect -->|"-t jjencode"| JJEncode["jjencode.js Plugin"]
    PluginSelect -->|"-t awsc"| AWSC["awsc.js Plugin"]
    
    Obfuscator & Sojson & SojsonV7 & Common & JJEncode & AWSC --> DeobfuscationProcess["Deobfuscation Process"]
    DeobfuscationProcess --> Output["Deobfuscated Code"]
```

## Troubleshooting

### Common Installation Issues

Most installation issues are related to the `isolated-vm` dependency, which requires C++ build tools to compile native components.

#### Windows
- Ensure you have installed Visual Studio Build Tools with C++ support
- You might need to run `npm config set msvs_version 2017` before installation

#### macOS
- Ensure Xcode and Command Line Tools are installed: `xcode-select --install`

#### Linux
- Install build essentials: `sudo apt-get install build-essential` (Ubuntu/Debian)
- For other distributions, install the equivalent C++ development tools

For more detailed troubleshooting of `isolated-vm` issues, refer to their official documentation.

Sources: [README.md:21-23]()

## Next Steps

After successful installation and setup, you can proceed to learn more about:

- The available deobfuscation plugins and their capabilities (see [Deobfuscation Plugins](#3))
- Specific techniques used by each plugin for handling different obfuscation patterns
- Advanced configuration options for fine-tuning the deobfuscation process

Sources: [README.md:3-17]()

---

# Page: Deobfuscation Plugins

# Deobfuscation Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/main.js](src/main.js)

</details>



## Purpose and Scope

This document provides an overview of the deobfuscation plugins in the decode-js system, which are specialized modules designed to handle different types of JavaScript obfuscation techniques. Each plugin is responsible for transforming obfuscated code into a more readable and maintainable form by implementing specific deobfuscation strategies for particular obfuscation tools or patterns.

For detailed information about specific plugins, refer to their dedicated documentation pages:
- For Obfuscator plugin details, see [Obfuscator Plugin](#3.1)
- For SojsonV7 plugin details, see [SojsonV7 Plugin](#3.2)
- For Sojson plugin details, see [Sojson Plugin](#3.3)
- For Common plugin details, see [Common Plugin](#3.4)
- For JJEncode plugin details, see [JJEncode Plugin](#3.5)
- For the plugin evaluation system, see [Plugin Evaluation System](#3.6)

## Plugin System Architecture

The plugin system is designed with a clear structure that allows for specialized handling of different obfuscation techniques while maintaining a consistent interface.

### Plugin Selection Flow

```mermaid
flowchart TD
    InputFile["Input File"] --> Main["main.js"]
    Main --> TypeSelection{"Type Parameter\n(-t flag)"}
    TypeSelection -->|"type=obfuscator"| ObfuscatorPlugin["PluginObfuscator"]
    TypeSelection -->|"type=sojson"| SojsonPlugin["PluginSojson"]
    TypeSelection -->|"type=sojsonv7"| SojsonV7Plugin["PluginSojsonV7"]
    TypeSelection -->|"type=jjencode"| JJEncodePlugin["PluginJjencode"]
    TypeSelection -->|"type=awsc"| AwscPlugin["PluginAwsc"]
    TypeSelection -->|"type=common\n(default)"| CommonPlugin["PluginCommon"]
    
    ObfuscatorPlugin & SojsonPlugin & SojsonV7Plugin & JJEncodePlugin & AwscPlugin & CommonPlugin --> DeobfuscatedCode["Deobfuscated Code"]
    DeobfuscatedCode --> OutputFile["Output File"]
```

Sources: [src/main.js:32-46]()

### Plugin Integration with Core Components

```mermaid
flowchart LR
    subgraph "Plugin System"
        ObfuscatorPlugin["PluginObfuscator"]
        SojsonV7Plugin["PluginSojsonV7"]
        SojsonPlugin["PluginSojson"]
        CommonPlugin["PluginCommon"]
        JJEncodePlugin["PluginJjencode"]
        AwscPlugin["PluginAwsc"]
    end
    
    subgraph "Core Components"
        direction TB
        BabelParser["@babel/parser"]
        BabelTraverse["@babel/traverse"]
        BabelGenerator["@babel/generator"]
        AST["Abstract Syntax Tree"]
        Visitors["AST Visitors"]
        IsolatedVM["isolated-vm"]
    end
    
    ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin & CommonPlugin & JJEncodePlugin & AwscPlugin --> BabelParser
    BabelParser --> AST
    AST --> BabelTraverse
    BabelTraverse --> Visitors
    Visitors --> AST
    AST --> BabelGenerator
    IsolatedVM -.-> ObfuscatorPlugin & SojsonV7Plugin & SojsonPlugin
    BabelGenerator --> DeobfuscatedCode["Deobfuscated Code"]
```

Sources: [src/main.js:1-7](), [package.json:12-21]()

## Available Plugins

The decode-js system includes several specialized plugins to handle different types of obfuscated JavaScript code:

| Plugin | Type Flag | Description | Target Obfuscation |
|--------|-----------|-------------|-------------------|
| PluginObfuscator | `obfuscator` | Handles code obfuscated with javascript-obfuscator | Code obfuscated using the javascript-obfuscator tool |
| PluginSojsonV7 | `sojsonv7` | Handles code obfuscated with jsjiami.com.v7 | Code obfuscated with jsjiami.com's version 7 obfuscator |
| PluginSojson | `sojson` | Handles code obfuscated with sojson.com | Code obfuscated with sojson.com |
| PluginCommon | `common` | Applies general-purpose deobfuscation techniques | Generic obfuscated JavaScript or code with simple obfuscation |
| PluginJjencode | `jjencode` | Handles JJEncoded JavaScript | Code obfuscated with JJEncode |
| PluginAwsc | `awsc` | Specialized plugin for Alibaba Web Security Center | Code with AWSC obfuscation |

Sources: [src/main.js:2-7](), [src/main.js:34-46]()

## Plugin Execution Flow

The decode-js tool follows a consistent execution flow when processing obfuscated code:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Main as "main.js"
    participant Plugin as "Selected Plugin"
    participant Core as "Core Deobfuscation Components"
    
    User->>CLI: Run command with type parameter (-t)
    CLI->>Main: Process arguments
    Main->>Main: Read input file
    Main->>Main: Determine plugin type
    Main->>Plugin: Pass source code
    Plugin->>Core: Parse code to AST
    Core->>Core: Apply transformations
    Plugin->>Core: Execute specialized deobfuscation
    Core->>Plugin: Return transformed AST
    Plugin->>Main: Return deobfuscated code
    Main->>User: Write output file
```

Sources: [src/main.js:28-52]()

## Using the Plugin System

The decode-js tool provides command-line shortcuts for the most commonly used plugins:

```
npm run deob     # Use the obfuscator plugin
npm run deso     # Use the sojson plugin
npm run desov7   # Use the sojsonv7 plugin
npm run decode   # Use custom parameters
```

For custom usage with any plugin:

```
node src/main.js -t <plugin-type> -i <input-file> -o <output-file>
```

Where:
- `-t` specifies the plugin type (default: `common`)
- `-i` specifies the input file (default: `input.js`)
- `-o` specifies the output file (default: `output.js`)

Sources: [package.json:4-10](), [src/main.js:9-26]()

## Plugin Selection Guidelines

When choosing a plugin for deobfuscation, consider the following guidelines:

1. **Identify the obfuscation tool**: If you know which tool was used to obfuscate the code, select the corresponding plugin:
   - For javascript-obfuscator: use `obfuscator`
   - For jsjiami.com v7: use `sojsonv7`
   - For sojson.com: use `sojson`
   - For JJEncode: use `jjencode`
   - For Alibaba WSC: use `awsc`

2. **When obfuscation tool is unknown**: Start with the `common` plugin, which applies general deobfuscation techniques.

3. **For complex obfuscation**: You may need to apply multiple plugins in sequence, starting with the most specific one and then applying the `common` plugin for additional cleanup.

Sources: [src/main.js:32-46]()

## Technical Implementation

The plugin system is designed with a consistent interface. Each plugin is implemented as a function that:

1. Takes obfuscated source code as input
2. Performs specific deobfuscation operations
3. Returns the deobfuscated code

While the implementation details vary between plugins based on the specific obfuscation techniques they target, they all leverage the core Babel-based AST transformation system.

The main components used by plugins include:

- **@babel/parser**: For parsing JavaScript code into an Abstract Syntax Tree
- **@babel/traverse**: For traversing and manipulating the AST
- **@babel/generator**: For generating JavaScript code from the transformed AST
- **@babel/types**: For AST node type utilities
- **isolated-vm**: For safely executing code during the deobfuscation process

Sources: [package.json:12-21](), [src/main.js:2-7]()

---

# Page: Obfuscator Plugin

# Obfuscator Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/obfuscator.js](src/plugin/obfuscator.js)
- [src/visitor/lint-if-statement.js](src/visitor/lint-if-statement.js)
- [src/visitor/merge-object.js](src/visitor/merge-object.js)

</details>



The Obfuscator Plugin is the core deobfuscation engine in decode-js, designed to reverse various JavaScript obfuscation techniques used by tools such as javascript-obfuscator. This document details the architecture, components, and functionality of the Obfuscator Plugin.

For information about other specific deobfuscation plugins, see their respective pages:
- [SojsonV7 Plugin](#3.2)
- [Sojson Plugin](#3.3)
- [Common Plugin](#3.4)
- [JJEncode Plugin](#3.5)

## Overview

The Obfuscator Plugin implements a multi-stage deobfuscation process that systematically transforms obfuscated JavaScript back into human-readable code. The plugin can handle various obfuscation techniques including:

- String array obfuscation
- Control flow flattening
- Dead code injection
- Self-defending mechanisms
- Anti-debugging traps
- Object property obfuscation

```mermaid
flowchart TB
    subgraph "Obfuscator Plugin Deobfuscation Pipeline"
        direction TB
        Input["Obfuscated JavaScript"] --> Parse["Parse to AST"]
        Parse --> CleanBasic["Basic Cleanup"]
        CleanBasic --> DecodeObjects["Decode Objects"]
        DecodeObjects --> DecodeGlobal["Decode Global Arrays"]
        DecodeGlobal --> PurifyCode["Purify Code"]
        PurifyCode --> DecodeCodeBlocks["Decode Code Blocks"]
        DecodeCodeBlocks --> CleanDeadCode["Clean Dead Code"]
        CleanDeadCode --> FinalPurify["Final Purification"]
        FinalPurify --> UnlockEnv["Remove Environment Restrictions"]
        UnlockEnv --> Generate["Generate Code"]
        Generate --> Output["Deobfuscated JavaScript"]
    end
```

Sources: [src/plugin/obfuscator.js:1038-1094]()

## Architecture

The Obfuscator Plugin uses a modular architecture organized around specialized transformation functions and AST visitors to identify and transform obfuscated patterns.

```mermaid
classDiagram
    class "obfuscator.js" {
        +default(code)
    }
    
    class "AST Processing" {
        +parse()
        +traverse()
        +generator()
    }
    
    class "String Array Deobfuscation" {
        +stringArrayV0()
        +stringArrayV2()
        +stringArrayV3()
        +stringArrayLite()
    }
    
    class "Object Deobfuscation" {
        +decodeObject()
    }
    
    class "Control Flow Deobfuscation" {
        +cleanSwitchCode()
        +decodeCodeBlock()
    }
    
    class "Code Cleaning" {
        +cleanDeadCode()
        +purifyCode()
        +unlockEnv()
    }
    
    class "Visitors" {
        +calculateConstantExp
        +mergeObject
        +parseControlFlowStorage
        +pruneIfBranch
        +splitAssignment
        +splitSequence
        +deleteUnusedVar
        +deleteIllegalReturn
        +splitVarDeclaration
    }
    
    class "Isolated VM" {
        +virtualGlobalEval()
    }
    
    "obfuscator.js" --> "AST Processing" : uses
    "obfuscator.js" --> "String Array Deobfuscation" : contains
    "obfuscator.js" --> "Object Deobfuscation" : contains
    "obfuscator.js" --> "Control Flow Deobfuscation" : contains
    "obfuscator.js" --> "Code Cleaning" : contains
    "obfuscator.js" --> "Visitors" : imports
    "obfuscator.js" --> "Isolated VM" : uses for safe execution
```

Sources: [src/plugin/obfuscator.js:6-24](), [src/plugin/obfuscator.js:25-29]()

## Entry Point and Main Process

The main function of the Obfuscator Plugin serves as its entry point, orchestrating the entire deobfuscation process:

```mermaid
flowchart TD
    Start["Entry Point"] --> Unpack["PluginEval.unpack()"]
    Unpack --> Parse["Parse to AST"]
    Parse --> BasicCleanup["Basic AST Cleanup"]
    BasicCleanup --> DecodeObj["decodeObject()"]
    DecodeObj --> DecodeGlobal["decodeGlobal()"]
    DecodeGlobal --> PurifyCode["purifyCode()"]
    PurifyCode --> StringArrayLite["stringArrayLite()"]
    StringArrayLite --> DecodeCodeBlock["decodeCodeBlock()"]
    DecodeCodeBlock --> CleanDeadCode["cleanDeadCode()"]
    CleanDeadCode --> RefreshAST["Refresh AST"]
    RefreshAST --> FinalPurify["purifyCode()"]
    FinalPurify --> UnlockEnv["unlockEnv()"]
    UnlockEnv --> Generate["Generate Code"]
    Generate --> Pack["PluginEval.pack()"]
    Pack --> End["Return Deobfuscated Code"]

    class Start,End emphasis
```

Sources: [src/plugin/obfuscator.js:1038-1094]()

## Key Components

### 1. String Array Deobfuscation

The plugin can detect and decode three different versions of string array obfuscation techniques:

```mermaid
flowchart LR
    subgraph "String Array Deobfuscation"
        direction TB
        DetectVersion["Detect Version"] --> V3["stringArrayV3()"]
        V3 -- "Not Found" --> V2["stringArrayV2()"]
        V2 -- "Not Found" --> V0["stringArrayV0()"]
        V3 -- "Found" --> Eval["Evaluate String Array"]
        V2 -- "Found" --> Eval
        V0 -- "Found" --> Eval
        Eval --> Replace["Replace References"]
    end
```

Sources: [src/plugin/obfuscator.js:105-435](), [src/plugin/obfuscator.js:437-578]()

#### Version Detection

- **V3 Mode (≥ 2.19.0)**: Detects string array functions by matching string array function patterns in newer obfuscator versions.
- **V2 Mode (< 2.19.0)**: Finds string arrays by locating the StringArrayRotateFunction.
- **V0 Mode (Legacy)**: Verifies a string array by checking the StringArrayCallsWrapper.

### 2. Object Deobfuscation 

Handles objects whose properties have been split into multiple assignments:

```javascript
// Before
var obj = {};
obj.prop1 = "value1";
obj.prop2 = "value2";

// After deobfuscation
var obj = {
  prop1: "value1",
  prop2: "value2"
};
```

Sources: [src/plugin/obfuscator.js:41-96](), [src/visitor/merge-object.js:1-212]()

### 3. Control Flow Deobfuscation

Restores natural control flow from flattened switch-case constructs:

```mermaid
flowchart TD
    subgraph "Control Flow Deobfuscation"
        direction TB
        Identify["Identify Flattened Control Flow"] --> ExtractArray["Extract Control Array"]
        ExtractArray --> IdentifySwitch["Identify Switch Statement"]
        IdentifySwitch --> RebuildFlow["Rebuild Natural Code Flow"]
        RebuildFlow --> ReplaceWhile["Replace with Original Code"]
    end
```

Sources: [src/plugin/obfuscator.js:631-727](), [src/plugin/obfuscator.js:619-629]()

### 4. Code Cleaning and Purification

A series of transformations to improve code readability:

| Transformation | Purpose |
|----------------|---------|
| `standardIfStatement` | Standardizes if-statements with proper block structure |
| `standardLoop` | Standardizes loops with proper block structure |
| `deleteUnusedVar` | Removes unused variable declarations |
| `splitSequence` | Breaks up sequence expressions into separate statements |
| `splitAssignment` | Separates assignment expressions from if statements |

Sources: [src/plugin/obfuscator.js:736-844](), [src/visitor/lint-if-statement.js:1-25]()

### 5. Environment Protection Removal

Removes anti-debugging and self-defending mechanisms:

```mermaid
flowchart LR
    subgraph "Environment Protection Removal"
        direction TB
        Detect["Detect Protection Code"] --> SelfDefending["Remove Self-Defending Code"]
        SelfDefending --> DebugProtection["Remove Debug Protection"]
        DebugProtection --> ConsoleOutput["Remove Console Output Protection"]
    end
```

Sources: [src/plugin/obfuscator.js:858-1036]()

### 6. Safe Code Execution with Isolated VM

The plugin uses the `isolated-vm` module to safely evaluate potentially malicious code during the deobfuscation process:

```mermaid
flowchart TD
    subgraph "Isolated VM Execution"
        direction LR
        CreateIsolate["Create Isolate"] --> CreateContext["Create Context"]
        CreateContext --> EvalFunction["virtualGlobalEval() Function"]
        EvalFunction --> StringArrayEval["Evaluate String Array Code"]
        EvalFunction --> PatternEval["Evaluate Pattern Code"]
        EvalFunction --> LiteralEval["Evaluate Literals"]
    end
```

Sources: [src/plugin/obfuscator.js:25-29](), [src/plugin/obfuscator.js:452-468]()

## Detailed Deobfuscation Process

### Phase 1: Initial Setup and Parsing

1. Unpack the code if it's wrapped in an eval statement
2. Parse the code into an AST using Babel
3. Clean up the AST by removing illegal returns and standardizing statements

Sources: [src/plugin/obfuscator.js:1038-1057]()

### Phase 2: Object and Global Array Decoding

1. Decode objects by extracting literal values and removing the objects if all references are replaced
2. Decode global string arrays by detecting the string array pattern and version
3. Execute the string array code in an isolated VM to safely evaluate it
4. Replace all references to the string array with the actual string values

Sources: [src/plugin/obfuscator.js:1068-1074]()

### Phase 3: Code Purification and Block Decoding

1. Purify the code to improve readability (standardize statements, remove empty statements, etc.)
2. Decode lite string arrays (simpler string array patterns)
3. Decode obfuscated code blocks, including control flow flattening

Sources: [src/plugin/obfuscator.js:1075-1079]()

### Phase 4: Dead Code Removal and Final Cleanup

1. Clean up dead code (remove unreachable code, prune conditional branches with constant conditions)
2. Refresh the AST by regenerating and reparsing the code
3. Perform another round of code purification
4. Remove environment protection mechanisms (self-defending code, debug protection, console output protection)

Sources: [src/plugin/obfuscator.js:1080-1089]()

### Phase 5: Code Generation

1. Generate the final deobfuscated code from the cleaned AST
2. Re-wrap the code in an eval statement if it was originally packed

Sources: [src/plugin/obfuscator.js:1089-1094]()

## Utility Functions

The plugin includes several utility functions that support the deobfuscation process:

| Function | Purpose |
|----------|---------|
| `checkPattern` | Checks if a code string matches a specific pattern |
| `virtualGlobalEval` | Safely evaluates code in an isolated VM |
| `decodeObject` | Extracts the literal value of objects and removes them if all references are replaced |
| `cleanSwitchCode` | Reconstructs the original code flow from flattened switch statements |
| `standardIfStatement` | Standardizes if statements by ensuring proper block structure |

Sources: [src/plugin/obfuscator.js:846-856](), [src/plugin/obfuscator.js:25-29](), [src/plugin/obfuscator.js:41-96](), [src/plugin/obfuscator.js:631-727](), [src/plugin/obfuscator.js:736-772]()

## Integration with Visitors

The Obfuscator Plugin integrates with multiple AST visitors to perform various transformation tasks:

```mermaid
flowchart TD
    subgraph "Visitor Integration"
        direction TB
        ObfuscatorPlugin["obfuscator.js"] --> CalculateConstantExp["calculateConstantExp"]
        ObfuscatorPlugin --> DeleteIllegalReturn["deleteIllegalReturn"]
        ObfuscatorPlugin --> DeleteUnusedVar["deleteUnusedVar"]
        ObfuscatorPlugin --> LintIfStatement["lintIfStatement"]
        ObfuscatorPlugin --> MergeObject["mergeObject"]
        ObfuscatorPlugin --> ParseControlFlowStorage["parseControlFlowStorage"]
        ObfuscatorPlugin --> PruneIfBranch["pruneIfBranch"]
        ObfuscatorPlugin --> SplitAssignment["splitAssignment"]
        ObfuscatorPlugin --> SplitSequence["splitSequence"]
        ObfuscatorPlugin --> SplitVarDeclaration["splitVarDeclaration"]
    end
```

Sources: [src/plugin/obfuscator.js:6-24]()

## Performance and Limitations

The Obfuscator Plugin is designed to handle a wide range of obfuscation techniques, but it may have limitations with:

1. Highly customized obfuscation configurations
2. Newer versions of obfuscation tools that introduce techniques not yet covered
3. Complex combinations of multiple obfuscation layers

In these cases, manual intervention or additional plugins may be required to achieve complete deobfuscation.

Sources: [src/plugin/obfuscator.js:437-445]()

## Summary

The Obfuscator Plugin provides a comprehensive framework for deobfuscating JavaScript code that has been obfuscated with various techniques. By systematically analyzing and transforming the AST, it can restore the original structure and meaning of the code, making it more readable and maintainable.

---

# Page: SojsonV7 Plugin

# SojsonV7 Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/sojsonv7.js](src/plugin/sojsonv7.js)
- [src/visitor/delete-illegal-return.js](src/visitor/delete-illegal-return.js)

</details>



## Purpose and Scope

The SojsonV7 Plugin is a specialized deobfuscation tool designed to handle JavaScript code obfuscated with jsjiami.com.v7 (also known as sojson v7). This plugin targets specific obfuscation patterns that include string table encryption, control flow flattening, and anti-debugging mechanisms. The plugin systematically reverses these obfuscation techniques to produce more readable and maintainable JavaScript code.

For general JavaScript deobfuscation, see the [Obfuscator Plugin](#3.1). For handling older sojson versions, refer to the [Sojson Plugin](#3.3).

Sources: [src/plugin/sojsonv7.js:1-3]()

## Deobfuscation Pipeline Overview

The SojsonV7 plugin implements a multi-stage deobfuscation process to transform heavily obfuscated code into a more readable form.

```mermaid
flowchart TD
    InputCode["Obfuscated JavaScript"] --> Unpacking{"PluginEval.unpack"}
    Unpacking --> ParseCode["Parse with Babel"]
    ParseCode --> IllegalReturnCleanup["Remove Illegal Returns"]
    IllegalReturnCleanup --> BinaryCleanup["Clean Binary Display"]
    BinaryCleanup --> DecodeGlobal["decodeGlobal()"]
    DecodeGlobal --> ControlFlowParsing["parseControlFlowStorage()"]
    ControlFlowParsing --> DeadCodeRemoval["cleanDeadCode()"]
    DeadCodeRemoval --> CodePurification["purifyCode()"]
    CodePurification --> EnvUnlocking["unlockEnv()"]
    EnvUnlocking --> CodeGeneration["generator()"]
    CodeGeneration --> OutputCode["Deobfuscated JavaScript"]
```

Sources: [src/plugin/sojsonv7.js:755-812]()

## Key Components and Techniques

### String Table Decoding

The SojsonV7 plugin's primary challenge is decoding obfuscated string tables. The plugin uses a process of identifying and executing the string decryption functions within an isolated VM environment.

```mermaid
flowchart TD
    Start["decodeGlobal()"] --> CleanEmptyStatements["Clean Empty Statements"]
    CleanEmptyStatements --> FindVersionVar["Find Version Variable"]
    FindVersionVar --> LocateDecryptComponents["Locate String Table and Decrypt Function"]
    LocateDecryptComponents --> PrepareDecryptCode["Prepare Decrypt Code for Execution"]
    PrepareDecryptCode --> ExecuteVM["Execute in virtualGlobalEval()"]
    ExecuteVM --> ReplaceReferences["Replace Encrypted References"]
    ReplaceReferences --> CleanupAST["Clean Up AST"]
    CleanupAST --> End["Return Transformed AST"]
```

The string table decoding process identifies three key elements in the obfuscated code:
1. A version variable (identified at the beginning of the file)
2. A string array containing the encrypted strings
3. A decryption function that transforms indexes into strings

The plugin executes the decryption code in an isolated VM to safely decode the strings without executing potentially malicious code.

Sources: [src/plugin/sojsonv7.js:31-341]()

### Control Flow Restoration

The SojsonV7 plugin tackles control flow flattening by identifying specific patterns of switch-based control flow obfuscation and restoring the original flow.

```mermaid
flowchart TD
    Start["Control Flow Restoration"] --> DetectWhilePattern["cleanSwitchCode1()"]
    Start --> DetectForPattern["cleanSwitchCode2()"]
    
    DetectWhilePattern --> WhileTest{"While with true test?"}
    WhileTest -->|Yes| ExtractWhileSwitch["Extract Switch Statement"]
    WhileTest -->|No| NoActionWhile["No Action"]
    
    DetectForPattern --> ForTest{"Empty For Statement?"}
    ForTest -->|Yes| ExtractForSwitch["Extract Switch Statement"]
    ForTest -->|No| NoActionFor["No Action"]
    
    ExtractWhileSwitch --> FindControlArray["Find Control Array"]
    ExtractForSwitch --> FindControlArray
    
    FindControlArray --> ReconstructFlow["Reconstruct Original Flow"]
    ReconstructFlow --> ReplaceStatement["Replace with Original Statements"]
```

The plugin identifies two main patterns of control flow flattening:
1. A while loop with a constant true condition containing a switch statement
2. An empty for loop containing a switch statement

Both patterns use a control array to determine the execution order of case blocks.

Sources: [src/plugin/sojsonv7.js:343-496]()

### Environment Unlocking

The SojsonV7 plugin removes various anti-debugging and environment protection mechanisms commonly added by jsjiami.com.v7.

| Protection Type | Function | Description |
|----------------|----------|-------------|
| Anti-Debugging | `unlockDebugger()` | Removes infinite loops and debugger statements |
| Console Restrictions | `unlockConsole()` | Restores normal console functionality |
| Code Lint Restrictions | `unlockLint()` | Removes regex patterns that prevent certain code usages |
| Domain Locks | `unlockDomainLock()` | Removes domain verification mechanisms |

Sources: [src/plugin/sojsonv7.js:537-663]()

### Code Purification

After the main deobfuscation steps, the plugin improves code readability through various transformations:

```mermaid
flowchart TD
    Start["purifyCode()"] --> SimplifyFunctions["purifyFunction()"]
    SimplifyFunctions --> CalculateConstants["calculateConstantExp()"]
    CalculateConstants --> FormatMembers["FormatMember()"]
    FormatMembers --> SplitSequences["splitSequence()"]
    SplitSequences --> RemoveEmpty["Remove EmptyStatements"]
    RemoveEmpty --> RemoveUnused["deleteUnusedVar()"]
```

These transformations include:
- Converting string concatenation functions to direct binary expressions
- Calculating constant expressions
- Converting array-style property access to dot notation
- Splitting sequence expressions
- Removing unused variables

Sources: [src/plugin/sojsonv7.js:672-753]()

## Implementation Details

### Virtual Machine Integration

The SojsonV7 plugin uses isolated-vm to safely execute potentially malicious code during the deobfuscation process.

```mermaid
graph LR
    DeobfuscationEngine["SojsonV7 Plugin"] --> VirtualMachines
    
    subgraph "VirtualMachines"
        GlobalVM["globalContext (persistent)"]
        OneTimeVM["One-time VM (disposable)"]
    end
    
    GlobalVM --> GlobalEval["virtualGlobalEval()"]
    OneTimeVM --> EvalOneTime["evalOneTime()"]
    
    GlobalEval --> StringDecoding["String Table Decoding"]
    EvalOneTime --> ControlFlowAnalysis["Control Flow Analysis"]
```

Two types of VM execution are used:
1. `virtualGlobalEval()` - Uses a persistent context for ongoing string decoding
2. `evalOneTime()` - Creates and disposes of single-use VMs for safer execution

Sources: [src/plugin/sojsonv7.js:19-29]()

### Dead Code and Illegal Return Handling

The plugin removes code that cannot be reached and statements that are invalid in certain contexts:

1. Illegal return statements outside of functions are removed using the `deleteIllegalReturn` visitor.
2. Dead code resulting from constant conditions is removed during the dead code cleaning phase.

Sources: [src/plugin/sojsonv7.js:498-504](), [src/visitor/delete-illegal-return.js:1-10]()

## Integration with the Decode-JS Framework

The SojsonV7 plugin fits into the larger decode-js framework as a specialized plugin for handling jsjiami.com.v7 obfuscation.

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> PluginSelection{"Plugin Selection"}
    
    PluginSelection -->|"type: sojsonv7"| SojsonV7["sojsonv7.js"]
    PluginSelection -->|Other plugins| OtherPlugins["Other Plugins"]
    
    SojsonV7 --> ParseCode["Parse Code"]
    SojsonV7 --> AST["Babel AST Tools"]
    SojsonV7 --> SafeExecution["isolated-vm for Safe Execution"]
    
    ParseCode & AST & SafeExecution --> DeobfuscationPipeline["SojsonV7 Deobfuscation Pipeline"]
    DeobfuscationPipeline --> DeobfuscatedCode["Deobfuscated Code"]
```

When selected through the CLI, the SojsonV7 plugin applies its specialized deobfuscation techniques to handle code specifically obfuscated with jsjiami.com.v7.

Sources: [src/plugin/sojsonv7.js:755-812]()

## Handling Specific Obfuscation Patterns

### String Concatenation Function Purification

The plugin identifies and simplifies functions that exist only to concatenate strings:

```mermaid
flowchart LR
    Before["A = function(p1, p2) { return p1 + p2 }
A(a, b)"] --> purifyFunction
    purifyFunction --> After["a + b"]
```

This transformation significantly improves code readability by removing unnecessary function wrappers.

Sources: [src/plugin/sojsonv7.js:672-714]()

### Anti-Debug Function Detection

The plugin handles sophisticated anti-debugging techniques by identifying specific patterns:

```mermaid
flowchart TD
    Entry["unlockDebugger()"] --> CheckDebugger["Identify debugger statements"]
    CheckDebugger --> CheckInfiniteLoop["Look for infinite loops"]
    CheckInfiniteLoop --> FindReferences["Find function references"]
    FindReferences --> RemoveSetInterval["Remove setInterval calls"]
    RemoveSetInterval --> RemoveDeclaration["Remove function declaration"]
```

These anti-debugging mechanisms often involve infinite loops, debugger statements, and interval timers designed to freeze the browser when debugging tools are detected.

Sources: [src/plugin/sojsonv7.js:537-578]()

## Conclusion

The SojsonV7 Plugin is a specialized tool within the decode-js framework that targets the specific obfuscation patterns used by jsjiami.com.v7. Through a multi-stage process, it systematically identifies and reverses string table encryption, control flow flattening, and environment protection mechanisms to produce more readable and maintainable JavaScript code.

---

# Page: Sojson Plugin

# Sojson Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/sojson.js](src/plugin/sojson.js)

</details>



## Purpose and Scope

The Sojson Plugin is a specialized deobfuscation tool designed to process JavaScript code that has been obfuscated using the sojson.com service. This plugin implements various techniques to transform heavily obfuscated code back into a more readable and maintainable form. For information about other obfuscation techniques, see [Obfuscator Plugin](#3.1) or [SojsonV7 Plugin](#3.2).

Sources: [src/plugin/sojson.js:1-537]()

## Overview

The plugin implements a comprehensive deobfuscation pipeline that handles the specific patterns and protection mechanisms used by the sojson.com obfuscator. It processes code through multiple stages, starting with a global decoding phase, followed by control flow restoration, dead code removal, code purification, and finally removing environmental restrictions.

### Deobfuscation Pipeline

```mermaid
flowchart TD
    Input["Obfuscated JS"] --> Check["Check for eval wrapping"]
    Check --> Parse["Parse to AST"]
    Parse --> GlobalDecode["decodeGlobal()
    Decrypt strings globally"]
    GlobalDecode --> ControlFlow["parseControlFlowStorage()
    Restore control flow"]
    ControlFlow --> DeadCode["cleanDeadCode()
    Remove unreachable code"]
    DeadCode --> Refresh["Parse fresh AST"]
    Refresh --> Purify["purifyCode()
    Improve readability"]
    Purify --> Unlock["unlockEnv()
    Remove protection mechanisms"]
    Unlock --> Generate["Generate code"]
    Generate --> Output["Deobfuscated JS"]
```

Sources: [src/plugin/sojson.js:489-537]()

## Key Components

The plugin consists of several specialized functions that target specific aspects of sojson obfuscation:

### Global Decoding

The `decodeGlobal` function handles the primary string decryption mechanism used by sojson. It works by:

1. Extracting the decryption function from the beginning of the code
2. Executing it in an isolated VM context
3. Using it to decrypt strings throughout the code by replacing encrypted calls with their decrypted values

```mermaid
flowchart LR
    subgraph "decodeGlobal"
        direction TB
        Clean["Clean empty statements"] --> Extract["Extract decrypt code (first 3 statements)"]
        Extract --> Execute["Execute decrypt code in isolated VM"]
        Execute --> Replace["Replace encryption calls with real values"]
        Replace --> Return["Return transformed AST"]
    end
    
    input["Obfuscated AST"] --> decodeGlobal
    decodeGlobal --> output["AST with decrypted strings"]
```

Sources: [src/plugin/sojson.js:24-93]()

### Control Flow Restoration

Sojson uses a flattening technique that transforms normal code flow into switch-based control flow. The `cleanSwitchCode` function identifies and restores these patterns:

| Original Pattern | Obfuscated Pattern |
|------------------|------------------|
| Sequential statements | While(true) → Switch → Cases determined by array |

The plugin reconstructs the original code flow by:
1. Identifying the control array variable
2. Following the execution order specified in the array
3. Rebuilding the proper code sequence

Sources: [src/plugin/sojson.js:95-171](), [src/plugin/sojson.js:514-516]()

### Environmental Protection Removal

Sojson implements several anti-debugging and self-defending mechanisms. The plugin identifies and removes these:

```mermaid
flowchart TD
    subgraph "unlockEnv"
        direction TB
        DeleteSelf["deleteSelfDefendingCode
        Remove code that prevents tampering"] --> 
        DeleteDebug["deleteDebugProtectionCode
        Remove debug prevention"] -->
        DeleteConsole["deleteConsoleOutputCode
        Remove console output blocking"] -->
        DeleteVersion["deleteVersionCheck
        Remove version check popups"]
    end
    
    AST["Protected AST"] --> unlockEnv
    unlockEnv --> Clean["Unrestricted AST"]
```

Sources: [src/plugin/sojson.js:401-411](), [src/plugin/sojson.js:200-399]()

## Protection Mechanisms and Countermeasures

The Sojson Plugin addresses several obfuscation techniques:

### 1. Self-Defending Code

Sojson implements self-defense mechanisms that prevent code manipulation by checking for formatting or using unicode escapes. The plugin identifies and removes these checks.

Sources: [src/plugin/sojson.js:200-242]()

### 2. Debug Protection

The obfuscator injects code to prevent debugging by:
- Setting up intervals that trigger debugger statements
- Detecting when dev tools are open

The plugin locates and removes these protection mechanisms.

Sources: [src/plugin/sojson.js:249-308]()

### 3. Console Output Blocking

Sojson may override console methods to prevent visibility into code execution. The plugin restores normal console behavior.

Sources: [src/plugin/sojson.js:310-384]()

### 4. Version Check Popups

The plugin removes periodic popup messages that indicate the code was processed by sojson.com.

Sources: [src/plugin/sojson.js:386-399]()

## Code Purification

After removing protection mechanisms, the plugin applies several transformations to improve code readability:

```mermaid
flowchart TD
    subgraph "purifyCode"
        direction TB
        Purify["purifyFunction
        Simplify string concatenation functions"] -->
        Calculate["calculateConstantExp
        Compute constant expressions"] -->
        Format["Format member expressions
        Convert ['prop'] to .prop"] -->
        Split["splitSequence
        Break sequence expressions"] -->
        Clean["Remove empty statements"] -->
        Delete["deleteUnusedVar
        Remove unused variables"]
    end
    
    AST["Raw AST"] --> purifyCode
    purifyCode --> Cleaned["Readable AST"]
```

Sources: [src/plugin/sojson.js:449-487](), [src/plugin/sojson.js:413-447]()

## Integration with Evaluation System

The Sojson Plugin leverages the isolated-vm system to safely execute potentially malicious code during deobfuscation. This is particularly important for:

1. Executing the decryption function to decrypt strings
2. Evaluating constant expressions

```mermaid
flowchart LR
    subgraph "Evaluation System"
        direction LR
        Isolate["ivm.Isolate"] --> Context["globalContext"]
        Context --> Eval["virtualGlobalEval()"]
    end
    
    DecodeGlobal["decodeGlobal()"] --> Eval
    Eval --> "Decrypted Value"
```

Sources: [src/plugin/sojson.js:18-22](), [src/plugin/sojson.js:65-75](), [src/plugin/sojson.js:11]()

## Usage

The Sojson Plugin exposes a default export function that orchestrates the entire deobfuscation process. This function:

1. Takes the obfuscated code as input
2. Checks if the code is wrapped in an eval
3. Processes the code through the deobfuscation pipeline
4. Returns the deobfuscated code

The plugin handles both eval-wrapped and direct code formats, making it versatile for different variations of sojson obfuscation.

Sources: [src/plugin/sojson.js:489-537]()

## Technical Details

### String Decryption Strategy

Sojson's obfuscator typically places decryption functions at the beginning of the file. The plugin:
1. Extracts these first 3 non-empty statements
2. Identifies the decryption variable (`decrypt_val`)
3. Executes the decryption code in an isolated VM
4. Replaces all calls to the decryption function with their literal values

This approach effectively removes the encryption layer while preserving the code's functionality.

Sources: [src/plugin/sojson.js:24-93]()

### Control Flow Recovery

Sojson obfuscation employs control flow flattening by:
1. Converting sequential code into a switch statement
2. Using a while(true) loop to contain the switch
3. Controlling execution order via an array of case indices

The plugin reconstructs the original control flow by:
1. Identifying the control array and its values
2. Following the specified sequence to rebuild the original code order
3. Removing the artificial control structures

Sources: [src/plugin/sojson.js:95-171]()

## Dependencies and Connections

The Sojson Plugin relies on several visitors from the decode-js framework:

| Visitor | Purpose |
|---------|---------|
| calculateConstantExp | Computes constant expressions at compile time |
| deleteUnusedVar | Removes unused variable declarations |
| parseControlFlowStorage | Identifies and transforms control flow storage patterns |
| pruneIfBranch | Removes/simplifies conditional branches with static conditions |
| splitSequence | Breaks down sequence expressions into separate statements |

It also depends on the PluginEval module for handling eval-wrapped code.

Sources: [src/plugin/sojson.js:12-16](), [src/plugin/sojson.js:11]()

---

# Page: Common Plugin

# Common Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/common.js](src/plugin/common.js)

</details>



## Purpose and Scope

The Common Plugin is a general-purpose JavaScript code transformation tool that applies basic cleanup and optimization transformations to JavaScript code. Unlike more specialized plugins in the decode-js framework, the Common Plugin focuses on universal code improvements that benefit most JavaScript code regardless of the specific obfuscation technique used.

For specialized deobfuscation of specific obfuscators, see other plugins such as [Obfuscator Plugin](#3.1), [SojsonV7 Plugin](#3.2), or [Sojson Plugin](#3.3).

## Overview

The Common Plugin serves as a lightweight code cleanup tool that performs the following key functions:

- Removes unreachable code blocks
- Simplifies unnecessarily nested block statements
- Calculates constant expressions at compile time
- Evaluates and simplifies string operations

These transformations help improve code readability without requiring knowledge of specific obfuscation patterns.

## Architecture

The Common Plugin follows a straightforward processing pipeline where JavaScript code is parsed into an Abstract Syntax Tree (AST), transformed through a series of visitors, and then regenerated into cleaner JavaScript code.

```mermaid
flowchart LR
    Input["Input Code"] --> Parser["@babel/parser"]
    Parser --> AST["Abstract Syntax Tree"]
    
    subgraph "Transformation Pipeline"
        V1["deleteUnreachableCode"]
        V2["deleteNestedBlocks"]
        V3["calculateConstantExp"]
        V4["calculateRString"]
    end
    
    AST --> V1 --> V2 --> V3 --> V4 --> TransformedAST["Transformed AST"]
    TransformedAST --> Generator["@babel/generator"] --> Output["Output Code"]
```

Sources: [src/plugin/common.js:11-25]()

## Implementation Details

The Common Plugin is implemented as a single function that takes JavaScript code as input and returns transformed code. The implementation is relatively simple compared to other plugins in the system.

```mermaid
classDiagram
    class CommonPlugin {
        +function(code)
        -parse(code)
        -traverse(ast, visitor)
        -generator(ast)
    }
    
    class Visitors {
        +deleteUnreachableCode
        +deleteNestedBlocks
        +calculateConstantExp
        +calculateRString
    }
    
    CommonPlugin --> Visitors : uses
```

Sources: [src/plugin/common.js:6-25]()

### Code Parsing

The plugin uses Babel's parser to convert the input JavaScript code into an AST, with error recovery enabled to handle potential syntax issues:

```javascript
ast = parse(code, { errorRecovery: true })
```

If parsing fails, the plugin logs an error message and returns null.

Sources: [src/plugin/common.js:12-18]()

### Transformation Pipeline

The Common Plugin applies four AST visitors in sequence:

1. **deleteUnreachableCode**: Removes code blocks that are unreachable during execution
2. **deleteNestedBlocks**: Simplifies unnecessarily nested block statements
3. **calculateConstantExp**: Evaluates constant expressions at compile time (e.g., `1 + 2` becomes `3`)
4. **calculateRString**: Evaluates and simplifies string operations

Each visitor is applied to the AST in turn, modifying it in place.

Sources: [src/plugin/common.js:19-22]()

### Code Generation

After all transformations are applied, the modified AST is converted back to JavaScript code using Babel's generator.

Sources: [src/plugin/common.js:23-24]()

## Visitor Components

The Common Plugin uses four AST visitors that each handle a specific aspect of code cleanup:

### 1. Delete Unreachable Code

The `deleteUnreachableCode` visitor identifies and removes code that cannot be reached during execution, such as code after a `return` statement or in a conditional branch with a constant `false` condition.

See [Unreachable Code Removal](#4.2.2) for more details on this visitor.

### 2. Delete Nested Blocks

The `deleteNestedBlocks` visitor simplifies code by removing unnecessary nested block statements, flattening the code structure where possible.

See [AST Node Cleaning](#4.4) for more information on this type of transformation.

### 3. Calculate Constant Expressions

The `calculateConstantExp` visitor evaluates constant expressions at compile time, replacing them with their computed values. For example, `const x = 1 + 2;` would be transformed to `const x = 3;`.

See [Constant Expression Calculation](#4.1) for more details on this visitor.

### 4. Calculate String Operations

The `calculateRString` visitor evaluates and simplifies string operations, potentially resolving template strings and string concatenations to their final values when all inputs are known at transformation time.

## Usage Example

The Common Plugin is typically used through the CLI interface of decode-js. When you need simple cleanup without targeted deobfuscation, you can specify the "common" plugin type:

```
node src/main.js --type common --input obfuscated.js --output clean.js
```

You can also use it programmatically:

```javascript
import commonPlugin from './src/plugin/common.js';

const obfuscatedCode = '/* obfuscated code */';
const cleanedCode = commonPlugin(obfuscatedCode);
```

## Comparison with Other Plugins

The following table compares the Common Plugin with other plugins in the decode-js framework:

| Plugin | Primary Focus | Complexity | Use Case |
|--------|---------------|------------|----------|
| Common | General code cleanup | Low | Basic improvements for any JavaScript code |
| Obfuscator | JavaScript-Obfuscator | High | Specialized deobfuscation for code obfuscated with javascript-obfuscator |
| SojsonV7 | jsjiami.com.v7 | High | Specialized deobfuscation for code obfuscated with jsjiami.com.v7 |
| Sojson | sojson.com | High | Specialized deobfuscation for code obfuscated with sojson.com |

## Limitations

While the Common Plugin provides useful code transformations, it has several limitations:

1. It does not handle complex obfuscation techniques (use specialized plugins instead)
2. It cannot deobfuscate code with runtime-dependent values
3. String operations can only be simplified if they are constant and evaluable at transform time
4. If parsing fails, the entire process fails (returns null)

## Summary

The Common Plugin provides a set of basic transformations that improve code readability by removing unreachable code, simplifying nested blocks, calculating constant expressions, and simplifying string operations. While it doesn't target specific obfuscation techniques, it serves as a useful tool for general code cleanup and can be used as a first step before applying more specialized deobfuscation plugins.

Sources: [src/plugin/common.js:1-26]()

---

# Page: JJEncode Plugin

# JJEncode Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/jjencode.js](src/plugin/jjencode.js)

</details>



## Purpose and Scope

The JJEncode Plugin is a specialized component of the decode-js framework designed to decode JavaScript that has been encoded using the JJEncode method. JJEncode (originally from http://utf-8.jp/public/jjencode.html) is not a true obfuscator but rather an encoder that transforms code into a specific pattern without altering its functionality. This document explains how the plugin identifies JJEncoded content and decodes it back to its original form.

For information about other obfuscation techniques, see [Deobfuscation Plugins](#3).

## JJEncode Pattern Structure

JJEncode transforms JavaScript code into a characteristic pattern consisting of several code blocks separated by semicolons. The encoded output typically follows a recognizable structure that uses character manipulation to construct and execute the original code.

### Diagram: JJEncode Structure

```mermaid
flowchart TD
    A["JJEncoded JavaScript"] -->|"Split by semicolons"| B["6 Code Blocks"]
    B --> C["Block 1: Variable Definition"]
    B --> D["Blocks 2-4: Character Set Definition"]
    B --> E["Block 5: Self-Executing Function"]
    B --> F["Block 6: Target Code Expression"]
    
    C -->|"Contains"| G["Global Variable = ~[]"]
    F -->|"Contains"| H["Variable.$(Variable.$(Variable.$$ + \"\\\" + ... + \\\"\")())()"]
```

Sources: [src/plugin/jjencode.js:7-54]()

## Decoding Algorithm

The JJEncode plugin uses a strategic approach to decode the transformed code by identifying key structural elements and extracting the essential parts for evaluation.

### Diagram: Decoding Process

```mermaid
flowchart TD
    Input["Input: JJEncoded Code"] --> Split["Split Code by Semicolons"]
    Split --> Validate["Validate Block Count (Must be 6)"]
    
    Validate -->|"Valid"| ExtractVar["Extract Global Variable Name"]
    Validate -->|"Invalid"| Error1["Error: Incorrect Block Count"]
    
    ExtractVar -->|"Success"| LocateTarget["Locate Target Code in Block 6"]
    ExtractVar -->|"Failure"| Error2["Error: Cannot Find Variable Name"]
    
    LocateTarget -->|"Success"| Extract["Extract Code Expression"]
    LocateTarget -->|"Failure"| Error3["Error: Cannot Find Target Code"]
    
    Extract --> Reconstruct["Reconstruct Executable Statement"]
    Reconstruct --> Evaluate["Evaluate Code"]
    Evaluate --> Output["Output: Decoded JavaScript"]
```

Sources: [src/plugin/jjencode.js:7-54]()

## Implementation Details

The JJEncode plugin consists of two main functions:

1. `getCode(code)`: The core function that performs the decoding process
2. An exported default function that serves as the entry point for the plugin

### Code Analysis Process

The decoding algorithm follows these steps:

1. Splits the input code by semicolons into separate blocks
2. Validates that there are exactly 6 blocks (characteristic of JJEncode)
3. Extracts the global variable name from the first block
4. Identifies the target code in the last block using pattern matching
5. Reconstructs a valid JavaScript statement
6. Evaluates the statement to recover the original code

#### Block Structure Validation

```mermaid
flowchart TD
    A["Input: JJEncoded Code"] --> B["Split by Semicolons into Blocks"]
    B --> C{"Block Count == 6?"}
    C -->|"Yes"| D["Continue with Decoding"]
    C -->|"No"| E["Return Error"]
    
    D --> F{"First Block Contains Variable = ~[]?"}
    F -->|"Yes"| G["Extract Variable Name"]
    F -->|"No"| H["Return Error"]
    
    G --> I["Process Final Block"]
```

Sources: [src/plugin/jjencode.js:9-18](), [src/plugin/jjencode.js:19-24]()

### Target Code Extraction

The plugin uses a specific algorithm to locate the target code within the final block:

1. Defines expected prefix and suffix patterns based on the extracted variable name
2. Uses a sliding window approach to match these patterns within the final block
3. Extracts the code between the matched patterns
4. Reconstructs the code into a valid expression for evaluation

```mermaid
flowchart TD
    A["Final Block"] --> B["Define Expected Prefix Pattern"]
    A --> C["Define Expected Suffix Pattern"]
    
    B --> D["Forward Scan to Match Prefix"]
    C --> E["Backward Scan to Match Suffix"]
    
    D --> F{"Found Prefix Position?"}
    E --> G{"Found Suffix Position?"}
    
    F & G -->|"Both Found"| H["Extract Code Between Positions"]
    F & G -->|"Either Not Found"| I["Return Error"]
    
    H --> J["Reconstruct for Evaluation"]
    J --> K["Call eval() to Execute"]
```

Sources: [src/plugin/jjencode.js:26-53]()

## Usage Example

The JJEncode plugin is integrated with the decode-js framework and can be used by selecting the 'jjencode' plugin type when running the tool. The plugin will automatically analyze the input code, determine if it matches the JJEncode pattern, and decode it if possible.

### Integration with decode-js

```mermaid
flowchart LR
    Input["Obfuscated JS Input"] --> CLI["Command Line Interface"]
    CLI --> Select["Plugin Selection"]
    Select -->|"type: jjencode"| JJPlugin["JJEncode Plugin"]
    JJPlugin --> Process["Process Code"]
    Process -->|"Success"| Output["Deobfuscated JS"]
    Process -->|"Failure"| Error["Error Message"]
```

Sources: [src/plugin/jjencode.js:60-66]()

## Limitations

The JJEncode plugin has the following limitations:

1. It specifically targets code encoded with the JJEncode method and will not work with other obfuscation techniques
2. The code must follow the expected 6-block structure
3. The plugin relies on the characteristic patterns of JJEncode and may fail if the code has been modified
4. The decoding process uses `eval()`, which comes with inherent security considerations

## Summary

The JJEncode Plugin provides a specialized solution for decoding JavaScript that has been encoded using the JJEncode method. It works by identifying the structural patterns specific to JJEncode, extracting the relevant code sections, and evaluating them to recover the original content. While focused on a single encoding method, it complements the other plugins in the decode-js framework to provide comprehensive deobfuscation capabilities.

Sources: [src/plugin/jjencode.js]()

---

# Page: Plugin Evaluation System

# Plugin Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/eval.js](src/plugin/eval.js)

</details>



## Purpose and Scope

The Plugin Evaluation System provides utilities for handling JavaScript code that employs runtime evaluation techniques during the deobfuscation process. This component is critical for deobfuscation plugins that need to extract, transform, and safely execute code segments from obfuscated JavaScript.

The system specifically addresses:
1. Extracting and evaluating code from `eval()` statements
2. Creating controlled execution contexts through code wrapping
3. Supporting safe execution of potentially malicious code

For information about specific plugins that use this evaluation system, see [Deobfuscation Plugins](#3).

## System Architecture

### Overview of the Evaluation System

```mermaid
flowchart TD
    subgraph "Plugin Evaluation System"
        evalJS["eval.js Utilities"]
        safeExec["Safe Execution Mechanism"]
    end
    
    obfCode["Obfuscated JavaScript"] --> deobPlugin["Deobfuscation Plugin"]
    deobPlugin -->|"Uses"| evalJS
    deobPlugin -->|"Uses"| safeExec
    
    evalJS -->|"unpack()"| extractCode["Extract Code from eval"]
    evalJS -->|"pack()"| wrapCode["Wrap Code in IIFE"]
    
    extractCode --> execCode["Extracted Code"]
    wrapCode --> isoContext["Isolated Context"]
    
    execCode --> safeExec
    isoContext --> safeExec
    
    safeExec --> evalResult["Evaluation Result"]
    evalResult --> deobPlugin
    deobPlugin --> deobCode["Deobfuscated JavaScript"]
```

Sources: [src/plugin/eval.js]()

## Core Components

The Plugin Evaluation System is implemented in the `eval.js` module, which provides two primary functions:

### The `unpack` Function

The `unpack` function extracts and evaluates code from within `eval()` statements, a common pattern in obfuscated JavaScript.

```mermaid
sequenceDiagram
    participant plugin as "DeobfuscationPlugin"
    participant unpack as "unpack()"
    participant parser as "BabelParser"
    participant generator as "BabelGenerator"
    participant jsEval as "JavaScript eval()"
    
    plugin->>unpack: Call with obfuscated code
    unpack->>parser: Parse code to AST
    parser-->>unpack: Return AST
    
    unpack->>unpack: Search for eval(someFunction())
    
    alt No valid eval pattern found
        unpack-->>plugin: Return null
    else Valid eval pattern found
        unpack->>unpack: Extract inner function call
        unpack->>generator: Generate code from extracted AST
        generator-->>unpack: Return generated code
        unpack->>jsEval: Execute extracted code
        jsEval-->>unpack: Return evaluation result
        unpack-->>plugin: Return evaluated result
    end
```

**Implementation Details:**

The `unpack` function [src/plugin/eval.js:8-35]() performs these operations:
1. Parses the input code into an AST using Babel parser
2. Iterates through top-level statements
3. Identifies statements matching the pattern `eval(someFunction())`
4. Extracts the inner function call
5. Generates executable code from the extracted AST node
6. Evaluates the code and returns the result
7. Returns `null` if no valid pattern is found

This function is particularly effective for handling obfuscated code where actual logic is hidden inside nested `eval()` calls.

Sources: [src/plugin/eval.js:8-35]()

### The `pack` Function

The `pack` function wraps JavaScript code in an immediately invoked function expression (IIFE), creating isolated execution contexts.

```mermaid
sequenceDiagram
    participant plugin as "DeobfuscationPlugin"
    participant pack as "pack()"
    participant parser as "BabelParser"
    participant traverse as "BabelTraverse"
    participant generator as "BabelGenerator"
    
    plugin->>pack: Call with code to wrap
    pack->>parser: Parse IIFE template: (function(){}())
    parser-->>pack: Return IIFE AST
    pack->>parser: Parse input code
    parser-->>pack: Return code AST
    pack->>traverse: Replace empty function body with code AST
    traverse-->>pack: AST modified
    pack->>generator: Generate code from modified AST
    generator-->>pack: Return wrapped code
    pack-->>plugin: Return wrapped code
```

**Implementation Details:**

The `pack` function [src/plugin/eval.js:37-49]() performs these steps:
1. Parses an IIFE template (`(function(){}())`) into an AST
2. Parses the input code into its own AST
3. Uses Babel's traverse API to replace the empty function body with the code from the input
4. Generates the combined code as a string
5. Returns the wrapped code

Sources: [src/plugin/eval.js:37-49]()

## Safe Execution Integration

While the `eval.js` module itself uses JavaScript's native `eval()` function, the broader deobfuscation framework incorporates safety mechanisms for controlled code execution through integration with isolated-vm.

The implementation provides:
1. Isolation from the host system
2. Memory and execution time limits
3. Controlled access to resources
4. Protection against malicious code

This sandboxed approach allows plugins to safely execute potentially harmful code without compromising the security or stability of the host system.

## Usage in Deobfuscation Workflows

In the deobfuscation process, the Plugin Evaluation System serves these key purposes:

| Use Case | Description | Relevant Plugins |
|----------|-------------|------------------|
| String Array Decoding | Evaluates functions that decode obfuscated string arrays | Obfuscator, SojsonV7 |
| Control Flow Restoration | Executes code to analyze control flow obfuscation | Obfuscator, Sojson |
| Environment Unlocking | Safely runs code that checks for browser environments | Common, Obfuscator |
| Dynamic Code Analysis | Analyzes runtime behavior of obfuscated code | All plugins |

The combination of code extraction, wrapping, and safe execution capabilities makes the Plugin Evaluation System an essential component for handling sophisticated JavaScript obfuscation techniques.

Sources: [src/plugin/eval.js]()

## Code Processing Workflow

```mermaid
flowchart LR
    input["Obfuscated Code with eval"] --> unpack["unpack()"]
    unpack --> extracted["Extracted Inner Function"]
    extracted --> safeExecution["Safe Execution Environment"]
    safeExecution --> result["Evaluated Result"]
    result --> plugin["Plugin Processing"]
    
    codeFragment["Code Fragment to Isolate"] --> pack["pack()"]
    pack --> wrapped["IIFE-Wrapped Code"]
    wrapped --> safeExecution
    
    plugin --> output["Deobfuscated Code"]
```

Sources: [src/plugin/eval.js]()

## Practical Example

When handling obfuscated code like:

```javascript
eval(function(p,a,c,k,e,d){/*obfuscated code*/}('param1','param2',...))
```

The `unpack` function:
1. Recognizes the eval pattern
2. Extracts `function(p,a,c,k,e,d){/*obfuscated code*/}('param1','param2',...)`
3. Evaluates this expression to get the deobfuscated content
4. Returns the result for further processing by the deobfuscation plugin

This approach allows the deobfuscator to handle complex obfuscation techniques that rely on runtime evaluation to hide code functionality.

Sources: [src/plugin/eval.js:8-35]()

---

# Page: AST Visitors

# AST Visitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/obfuscator.js](src/plugin/obfuscator.js)
- [src/visitor/calculate-constant-exp.js](src/visitor/calculate-constant-exp.js)
- [src/visitor/lint-if-statement.js](src/visitor/lint-if-statement.js)
- [src/visitor/merge-object.js](src/visitor/merge-object.js)

</details>



This page provides a comprehensive overview of the Abstract Syntax Tree (AST) visitor implementations used throughout the decode-js deobfuscation framework. These visitors are the core components that perform transformations on JavaScript code to reverse obfuscation techniques.

For information about how these visitors are used by specific plugins, see [Deobfuscation Plugins](#3).

## Overview

AST visitors in decode-js examine and transform the Abstract Syntax Tree representation of JavaScript code. Each visitor is designed to address specific aspects of obfuscated code, from calculating constant expressions to restructuring control flow.

```mermaid
flowchart TD
    subgraph "AST Visitor System"
        direction TB
        InputAST["Obfuscated Code AST"] --> VisitorPipeline
        VisitorPipeline --> OutputAST["Transformed AST"]
        
        subgraph "VisitorPipeline"
            direction TB
            ConstantFolding["Constant Expression Calculation"] --> CodeStructure["Code Structure Transformation"]
            CodeStructure --> DeadCode["Dead Code Removal"]
            DeadCode --> CodeCleanup["Code Cleanup"]
            CodeCleanup --> EnvUnlocking["Environment Protection Removal"]
        end
    end
```

Sources: [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:1076-1087]()

## Visitor Architecture

The AST visitors in decode-js follow Babel's visitor pattern. Each visitor targets specific AST node types and implements transformation logic for those nodes.

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class ConstantExpressionVisitors {
        +calculateConstantExp
    }
    
    class CleanupVisitors {
        +deleteUnusedVar
        +lintIfStatement 
        +pruneIfBranch
    }
    
    class StructureVisitors {
        +mergeObject
        +parseControlFlowStorage
    }
    
    class CodeSplittingVisitors {
        +splitSequence
        +splitAssignment
        +splitVarDeclaration
    }
    
    class EnvironmentVisitors {
        +deleteSelfDefendingCode
        +deleteDebugProtectionCode
        +deleteConsoleOutputCode
    }
    
    BabelVisitor <|-- ConstantExpressionVisitors
    BabelVisitor <|-- CleanupVisitors
    BabelVisitor <|-- StructureVisitors
    BabelVisitor <|-- CodeSplittingVisitors
    BabelVisitor <|-- EnvironmentVisitors
```

Sources: [src/plugin/obfuscator.js:14-23](), [src/plugin/obfuscator.js:858-1028]()

## Constant Expression Visitors

These visitors evaluate and simplify static expressions that can be computed at transformation time.

### calculateConstantExp

Simplifies expressions with constant values like binary operations (e.g., `1 + 2`) and unary operations (e.g., `![]`, `-1`).

```mermaid
flowchart LR
    BinaryExpr["BinaryExpression with\nConstant Operands"] -->|"calculateBinaryExpression()"| SimplifiedValue["Literal Value"]
    UnaryExpr["UnaryExpression with\nConstant Argument"] -->|"calculateUnaryExpression()"| SimplifiedValue
```

Key operations:
- Computes results of binary expressions with literal operands
- Simplifies unary expressions like `!`, `-`, `+`, `~`, `void`, and `typeof` when argument is a literal
- Uses JavaScript's own `eval()` to calculate the simplified value

Sources: [src/visitor/calculate-constant-exp.js:1-108]()

## Code Cleanup Visitors

These visitors improve code readability by eliminating unnecessary code constructs and standardizing code patterns.

### lintIfStatement

Standardizes if statements to ensure they use proper block structures.

```mermaid
flowchart LR
    IfWithoutBlock["if(cond) stmt;"] -->|"LintIfStatement"| IfWithBlock["if(cond) { stmt; }"]
    IfWithoutElseBlock["if(cond) { stmt; } else stmt2;"] -->|"LintIfStatement"| IfWithBlock2["if(cond) { stmt; } else { stmt2; }"]
```

Sources: [src/visitor/lint-if-statement.js:1-24]()

### deleteUnusedVar

Removes variable declarations that are never used, reducing code clutter and improving performance.

### pruneIfBranch

Optimizes conditional statements by removing branches with static conditions and replacing them with their predictable outcome.

## Code Structure Transformation Visitors

These visitors reconstruct code structures that were deliberately obfuscated.

### mergeObject

Collects properties of an object defined in separate assignments and merges them back into a single object declaration.

```mermaid
flowchart TD
    subgraph "Before Transformation"
        ObjDecl["var obj = {};"]
        PropAssign1["obj.a = 1;"]
        PropAssign2["obj.b = 'text';"]
        PropAssign3["obj.c = function() {...};"]
    end
    
    subgraph "After Transformation"
        MergedObj["var obj = {
            a: 1,
            b: 'text',
            c: function() {...}
        };"]
    end
    
    ObjDecl --> MergedObj
    PropAssign1 --> MergedObj
    PropAssign2 --> MergedObj
    PropAssign3 --> MergedObj
```

Key features:
- Identifies empty object declarations followed by property assignments
- Verifies all assignments occur before any other usage of the object
- Collects properties and their values
- Rebuilds a consolidated object expression
- Removes individual assignment statements

Sources: [src/visitor/merge-object.js:1-211]()

### parseControlFlowStorage

Handles code obfuscation techniques that split logical blocks of code into separate fragmented functions, reconstructing the original control flow.

## Code Splitting Visitors

These visitors break down complex expressions into simpler, more readable ones.

### splitSequence

Splits JavaScript's sequence expressions (e.g., `a = 1, b = 2, c()`) into separate statements for better readability.

### splitAssignment

Separates assignment expressions within if statements and variable declarations.

### splitVarDeclaration

Splits multi-variable declarations (e.g., `var a = 1, b = 2;`) into separate declarations for each variable.

## Environment Protection Removal Visitors

These visitors identify and remove anti-debugging and self-defending code mechanisms that obfuscators add to prevent analysis.

### deleteSelfDefendingCode

Identifies and removes code patterns that detect and prevent tampering with the script itself.

```mermaid
flowchart TD
    SelfDefendingPattern["Self-defending code pattern detection"] -->|"Identify pattern"| RemoveSelfDefending["Remove self-defending function"]
    RemoveSelfDefending -->|"Remove references"| Cleanup["Cleanup calling functions"]
```

Sources: [src/plugin/obfuscator.js:858-911]()

### deleteDebugProtectionCode

Identifies and removes code designed to crash or make debugging difficult.

Sources: [src/plugin/obfuscator.js:913-984]()

### deleteConsoleOutputCode

Removes code that interferes with or captures console.log output.

Sources: [src/plugin/obfuscator.js:986-1028]()

## Visitor Application Pipeline

The visitors are applied in a specific order to properly deobfuscate code:

```mermaid
flowchart LR
    Start["Input AST"] --> Purification["Code Purification
    - standardize if statements
    - standardize loops
    - remove empty statements"]
    
    Purification --> ConstantExp["Constant Expression Calculation
    - calculate binary expressions
    - calculate unary expressions"]
    
    ConstantExp --> MergeObj["Merge Object Properties
    - consolidate scattered object definitions"]
    
    MergeObj --> ControlFlow["Control Flow Analysis
    - parse control flow storage
    - restore original structure"]
    
    ControlFlow --> ConstantExp2["Constant Expression Recalculation"]
    
    ConstantExp2 --> Cleanup["Code Cleanup
    - remove dead code
    - remove unused variables
    - split complex expressions"]
    
    Cleanup --> EnvUnlock["Environment Unlocking
    - remove self-defending code
    - remove anti-debugging code"]
    
    EnvUnlock --> End["Output AST"]
```

Sources: [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:729-734](), [src/plugin/obfuscator.js:781-843](), [src/plugin/obfuscator.js:1030-1036](), [src/plugin/obfuscator.js:1075-1089]()

## Integration with the Deobfuscation System

The AST visitors are integrated into the deobfuscation system and are employed by different plugins to handle specific obfuscation patterns:

```mermaid
flowchart TD
    subgraph "Plugin System"
        ObfuscatorPlugin["obfuscator.js"]
        SojsonV7Plugin["sojsonv7.js"] 
        SojsonPlugin["sojson.js"]
        CommonPlugin["common.js"]
    end
    
    subgraph "AST Visitor System"
        CalculateConstantExp["calculateConstantExp"]
        MergeObject["mergeObject"]
        LintIfStatement["lintIfStatement"]
        ParseControlFlow["parseControlFlowStorage"]
        PruneIfBranch["pruneIfBranch"]
        SplitSequence["splitSequence"]
        DeleteUnusedVar["deleteUnusedVar"]
        SplitAssignment["splitAssignment"]
        DeleteSelfDefendingCode["deleteSelfDefendingCode"]
    end
    
    ObfuscatorPlugin --> CalculateConstantExp & MergeObject & LintIfStatement & ParseControlFlow & PruneIfBranch & SplitSequence & DeleteUnusedVar & SplitAssignment & DeleteSelfDefendingCode
    
    SojsonV7Plugin & SojsonPlugin & CommonPlugin -.-> CalculateConstantExp & MergeObject & LintIfStatement & ParseControlFlow & PruneIfBranch & SplitSequence
```

Sources: [src/plugin/obfuscator.js:14-23](), [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:1076-1087]()

## Summary

The AST visitors form the backbone of the decode-js deobfuscation system. They provide a modular approach to code transformation, with each visitor targeting a specific aspect of obfuscated code. By applying these visitors in a carefully designed sequence, the system can systematically transform heavily obfuscated JavaScript into clean, readable code.

For more detailed information about specific types of visitors, see:
- [Constant Expression Calculation](#4.1)
- [Code Cleanup Visitors](#4.2) 
- [Code Structure Transformation](#4.3)
- [AST Node Cleaning](#4.4)

---

# Page: Constant Expression Calculation

# Constant Expression Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/calculate-constant-exp.js](src/visitor/calculate-constant-exp.js)

</details>



## Purpose and Scope

This document describes the Constant Expression Calculation system in decode-js - a critical optimization component that evaluates constant expressions at compile time rather than runtime. This system transforms expressions with static values (like `2 + 3` or `!true`) into their evaluated results during the code transformation process, resulting in cleaner deobfuscated output.

For information about other code transformation visitors, see [AST Visitors](#4) and its subpages, particularly [Code Cleanup Visitors](#4.2) for related optimizations.

Sources: [src/visitor/calculate-constant-exp.js:1-108]()

## Overview

The Constant Expression Calculation visitor examines the Abstract Syntax Tree (AST) for expressions whose values can be determined without executing the program. It then replaces these expressions with their calculated results, simplifying the code.

```mermaid
flowchart LR
    subgraph "Constant Expression Calculation Process"
        direction LR
        ObfuscatedCode["Obfuscated JS Code"] --> Parser["Babel Parser"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> CE["CalculateConstantExp Visitor"]
        CE --> TransformedAST["Transformed AST"]
        TransformedAST --> Generator["Babel Generator"]
        Generator --> DeobfuscatedCode["Deobfuscated JS Code"]
    end
```

Sources: [src/visitor/calculate-constant-exp.js:1-108]()

## System Components

The Constant Expression Calculation visitor consists of several key components that work together to identify and transform constant expressions:

```mermaid
classDiagram
    class CalculateConstantExpVisitor {
        +BinaryExpression.exit()
        +UnaryExpression.exit()
    }
    
    class checkLiteral {
        +function(node)
        +returns: "positive"|"negative"|"literal"|false
    }
    
    class calculateBinaryExpression {
        +function(path)
        +handles: +, -, *, /, %, etc.
    }
    
    class calculateUnaryExpression {
        +function(path)
        +handles: !, -, +, ~, void, typeof
    }

    CalculateConstantExpVisitor --> calculateBinaryExpression : calls
    CalculateConstantExpVisitor --> calculateUnaryExpression : calls
    calculateBinaryExpression --> checkLiteral : uses
    calculateUnaryExpression --> checkLiteral : uses
```

Sources: [src/visitor/calculate-constant-exp.js:5-108]()

## Expression Evaluation

The visitor evaluates two main types of expressions:

### Binary Expressions

Binary expressions involve two operands and an operator (e.g., `2 + 3`, `"a" + "b"`, `5 * 10`). 

```mermaid
flowchart TD
    BE["Binary Expression"] --> Check{"Both operands\nare literals?"}
    Check -->|"Yes"| Generate["Generate source code"]
    Generate --> Evaluate["Evaluate with eval()"]
    Evaluate --> Replace["Replace with result"]
    Check -->|"No"| Skip["Skip transformation"]
```

Sources: [src/visitor/calculate-constant-exp.js:29-47]()

### Unary Expressions

Unary expressions involve a single operand and an operator (e.g., `!true`, `-5`, `typeof "string"`).

```mermaid
flowchart TD
    UE["Unary Expression"] --> CheckOp{"Operator type?"}
    
    CheckOp -->|"!"| NotOp["Handle negation"]
    NotOp --> CheckArray{"Is array?"}
    CheckArray -->|"Empty array"| ReplaceF["Replace with false"]
    CheckArray -->|"Other"| CheckL1{"Is literal?"}
    CheckL1 -->|"Yes"| Eval1["Evaluate !literal"]
    CheckL1 -->|"No"| Skip1["Skip transformation"]
    
    CheckOp -->|"-"| MinusOp["Handle minus"]
    MinusOp --> CheckNeg{"Is negative number?"}
    CheckNeg -->|"Yes"| Eval2["Evaluate -(-number)"]
    CheckNeg -->|"No"| Skip2["Skip transformation"]
    
    CheckOp -->|"+ or ~"| NumOp["Handle numeric operators"]
    NumOp --> CheckNum{"Is number?"}
    CheckNum -->|"Yes"| Eval3["Evaluate operator(number)"]
    CheckNum -->|"No"| Skip3["Skip transformation"]
    
    CheckOp -->|"void"| VoidOp["Handle void"]
    VoidOp --> CheckL2{"Is literal?"}
    CheckL2 -->|"Yes"| ReplaceU["Replace with undefined"]
    CheckL2 -->|"No"| Skip4["Skip transformation"]
    
    CheckOp -->|"typeof"| TypeOp["Handle typeof"]
    TypeOp --> CheckL3{"Is literal?"}
    CheckL3 -->|"Yes"| Eval4["Evaluate typeof literal"]
    CheckL3 -->|"No"| Skip5["Skip transformation"]
```

Sources: [src/visitor/calculate-constant-exp.js:60-103]()

## Literal Type Detection

Before calculating expressions, the system determines whether nodes are literals and what type they are:

| Return Value | Description | Example |
|--------------|-------------|---------|
| `"positive"` | Numeric literal | `5`, `3.14` |
| `"literal"` | String, boolean, null, etc. | `"hello"`, `true`, `null` |
| `"negative"` | Negative number (UnaryExpression) | `-5` |
| `false` | Not a literal | Variables, function calls |

Sources: [src/visitor/calculate-constant-exp.js:5-22]()

## Transformation Examples

### Binary Expression Examples

| Before | After | Process |
|--------|-------|---------|
| `2 + 3` | `5` | Both operands are numeric literals, calculate result |
| `"Hello, " + "World!"` | `"Hello, World!"` | Both operands are string literals, concatenate |
| `5 * 10` | `50` | Both operands are numeric literals, multiply |
| `x + 5` | `x + 5` | Left operand is not a literal, no change |

Sources: [src/visitor/calculate-constant-exp.js:29-47]()

### Unary Expression Examples

| Before | After | Process |
|--------|-------|---------|
| `!true` | `false` | Boolean literal negation |
| `![]` | `false` | Empty array negation |
| `-(-5)` | `5` | Double negation of number |
| `+"-123"` | `-123` | String to number conversion |
| `~5` | `-6` | Bitwise NOT operation |
| `void 0` | `undefined` | void operator with literal |
| `typeof "abc"` | `"string"` | typeof operator with string literal |

Sources: [src/visitor/calculate-constant-exp.js:60-103]()

## Integration with AST Visitor System

The Constant Expression Calculation visitor is part of decode-js's AST transformation pipeline. It integrates with the Babel AST visitor system and registers handlers for the "exit" phase of relevant node types:

```mermaid
flowchart TB
    subgraph "AST Visitor Pipeline"
        direction LR
        Parser["Babel Parser"] --> AST["Initial AST"]
        AST --> Visitor1["Visitor 1"]
        Visitor1 --> Visitor2["CalculateConstantExp"]
        Visitor2 --> Visitor3["Visitor 3"]
        Visitor3 --> FinalAST["Final AST"]
        FinalAST --> Generator["Code Generator"]
    end

    subgraph "CalculateConstantExp Visitor Phases"
        direction TB
        Enter["Enter phase (not used)"] 
        Exit["Exit phase (used)"]
        Exit --> BExit["BinaryExpression.exit"]
        Exit --> UExit["UnaryExpression.exit"]
    end

    Visitor2 --- Enter
    Visitor2 --- Exit
```

Sources: [src/visitor/calculate-constant-exp.js:105-108]()

## Implementation Details

### Code Generation and Evaluation

The visitor uses Babel's code generator to convert AST nodes back to JavaScript code strings, which are then evaluated using JavaScript's `eval()` function. This approach allows the system to leverage JavaScript's native expression evaluation capabilities.

Special handling is implemented for string results, as string literals cannot be directly replaced using `replaceWithSourceString` without causing parsing issues.

Sources: [src/visitor/calculate-constant-exp.js:34-43](), [src/visitor/calculate-constant-exp.js:71-72]()

### Error Handling

The evaluation of expressions is wrapped in try-catch blocks to prevent failures when evaluating complex or invalid expressions. If evaluation fails, the original expression is retained.

Sources: [src/visitor/calculate-constant-exp.js:35-46]()

## Usage Considerations

- This system only evaluates expressions where all components are literals or constant expressions
- It does not handle expressions that depend on runtime values
- The transformation occurs at the "exit" phase of the visitor to ensure all child nodes have been processed first
- The system handles special cases like empty arrays and void operations

Sources: [src/visitor/calculate-constant-exp.js:24-28](), [src/visitor/calculate-constant-exp.js:50-59]()

---

# Page: Code Cleanup Visitors

# Code Cleanup Visitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/delete-nested-blocks.js](src/visitor/delete-nested-blocks.js)
- [src/visitor/delete-unreachable-code.js](src/visitor/delete-unreachable-code.js)
- [src/visitor/delete-unused-var.js](src/visitor/delete-unused-var.js)

</details>



## Purpose and Scope

Code Cleanup Visitors are a collection of AST (Abstract Syntax Tree) transformation modules designed to simplify and clean up JavaScript code during the deobfuscation process. These visitors focus on removing redundant code constructs, eliminating unreachable code, and optimizing the structure of the AST to improve readability and maintainability of the output code.

This page provides an overview of the code cleanup visitor system in decode-js. For more detailed information about specific cleanup visitors, see [Unused Variable Removal](#4.2.1), [Unreachable Code Removal](#4.2.2), and [Conditional Branch Pruning](#4.2.3).

## Architecture Overview

Code cleanup visitors operate within the broader deobfuscation pipeline, transforming the AST after initial parsing and before final code generation.

```mermaid
flowchart LR
    subgraph "Deobfuscation Pipeline"
        direction LR
        Parser["Babel Parser"] --> AST["Initial AST"]
        AST --> StringTransforms["String Array Decoding"]
        StringTransforms --> ControlFlow["Control Flow Restoration"]
        
        subgraph "Code Cleanup Phase"
            direction TB
            ControlFlow --> DeleteUnusedVar["Delete Unused Variables"]
            DeleteUnusedVar --> DeleteUnreachable["Delete Unreachable Code"]
            DeleteUnreachable --> DeleteNested["Delete Nested Blocks"]
            DeleteNested --> PruneIf["Prune If Branches"]
        end
        
        PruneIf --> FinalTransforms["Additional Transformations"]
        FinalTransforms --> GeneratedAST["Final AST"]
        GeneratedAST --> Generator["Babel Generator"]
        Generator --> Output["Deobfuscated JS"]
    end
```

Sources: [src/visitor/delete-unused-var.js:1-38](), [src/visitor/delete-unreachable-code.js:1-50](), [src/visitor/delete-nested-blocks.js:1-33]()

## Core Cleanup Visitor Components

The code cleanup system consists of several specialized visitor modules that each target specific code patterns for cleanup:

```mermaid
classDiagram
    class "BabelVisitor" {
        <<interface>>
        +visit(path)
    }
    
    class "DeleteUnusedVar" {
        +VariableDeclarator(path)
        -Removes unused variable declarations
    }
    
    class "DeleteUnreachableCode" {
        +BlockStatement(path)
        -Removes code after return statements
        +checkReturnLocation(body)
    }
    
    class "DeleteNestedBlocks" {
        +BlockStatement(path)
        -Simplifies unnecessarily nested blocks
        +isIntersect(path, bindings)
    }
    
    BabelVisitor <|-- DeleteUnusedVar
    BabelVisitor <|-- DeleteUnreachableCode
    BabelVisitor <|-- DeleteNestedBlocks
```

Sources: [src/visitor/delete-unused-var.js:1-38](), [src/visitor/delete-unreachable-code.js:1-50](), [src/visitor/delete-nested-blocks.js:1-33]()

## Key Cleanup Visitors

### Delete Unused Variables

The `delete-unused-var.js` visitor identifies and removes variables that are declared but never used in the code. This reduces clutter and improves readability.

Key characteristics:
- Targets `VariableDeclarator` nodes in the AST
- Only removes variables that are never referenced and are constant
- Preserves variables used in special contexts like `for...of` and `for...in` loops
- Removes the entire variable declaration if it contains only the unused variable

```mermaid
flowchart TD
    Start["VariableDeclarator Visit"] --> Check1{"Is variable\nreferenced?"}
    Check1 -->|"Yes"| Exit["Exit (keep variable)"]
    Check1 -->|"No"| Check2{"Is variable\nconstant?"}
    Check2 -->|"No"| Exit
    Check2 -->|"Yes"| Check3{"Is init complex\n(non-literal)?"}
    Check3 -->|"Yes"| Exit
    Check3 -->|"No"| Check4{"In for...of or\nfor...in loop?"}
    Check4 -->|"Yes"| Exit
    Check4 -->|"No"| Log["Log unused variable"]
    Log --> Check5{"Only variable\nin declaration?"}
    Check5 -->|"Yes"| Remove1["Remove entire declaration"]
    Check5 -->|"No"| Remove2["Remove just this variable"]
    Remove1 & Remove2 --> Crawl["Recrawl scope"]
```

Sources: [src/visitor/delete-unused-var.js:3-38]()

### Delete Unreachable Code

The `delete-unreachable-code.js` visitor identifies and removes code that appears after a `return` statement, as this code would never be executed.

Key characteristics:
- Analyzes `BlockStatement` nodes to find unreachable code
- Uses depth-first search to locate return statements
- Preserves function declarations even if they appear after a return statement
- Special handling for return statements inside nested blocks

```mermaid
flowchart TD
    Start["BlockStatement Visit"] --> DFS["Find first non-conditional\nreturn statement (DFS)"]
    DFS --> Check{"Found return?"}
    Check -->|"No"| Exit["Exit (nothing to do)"]
    Check -->|"Yes"| Loop["Iterate over code after return"]
    Loop --> Check2{"Is node a\nFunctionDeclaration?"}
    Check2 -->|"Yes"| Continue["Keep function\n(continue loop)"]
    Check2 -->|"No"| Remove["Remove unreachable node"]
    Continue & Remove --> CheckMore{"More nodes\nto check?"}
    CheckMore -->|"Yes"| Loop
    CheckMore -->|"No"| Optimize["Optimize structure\nif needed"]
    Optimize --> Crawl["Recrawl scope"]
```

Sources: [src/visitor/delete-unreachable-code.js:3-50]()

### Delete Nested Blocks

The `delete-nested-blocks.js` visitor simplifies code by removing unnecessary nesting of block statements, which is a common pattern in obfuscated code.

Key characteristics:
- Targets `BlockStatement` nodes that are directly inside another block statement
- Checks if it's safe to unwrap the nested block by analyzing variable scope
- Replaces the nested block with its body content when it's safe to do so

```mermaid
flowchart TD
    Start["BlockStatement Visit"] --> Check1{"Is parent a block\nor program?"}
    Check1 -->|"No"| Exit["Exit (keep as is)"]
    Check1 -->|"Yes"| Check2{"Is the only statement\nin container?"}
    Check2 -->|"Yes"| Valid["Mark as valid for unwrapping"]
    Check2 -->|"No"| Check3{"No scope intersection\nwith parent?"}
    Check3 -->|"Yes"| Valid
    Check3 -->|"No"| Exit
    Valid --> Unwrap["Replace nested block\nwith its body statements"]
    Unwrap --> Crawl["Recrawl scope"]
```

Sources: [src/visitor/delete-nested-blocks.js:1-33]()

## Implementation Details

### Visitor Registration and Application

These cleanup visitors are registered with the Babel traversal system and applied to the AST in a specific order to ensure proper cleanup without conflicts. Each visitor targets specific AST node types:

| Visitor | Node Type | Function |
|---------|-----------|----------|
| DeleteUnusedVar | VariableDeclarator | Removes unused variable declarations |
| DeleteUnreachableCode | BlockStatement | Removes code after return statements |
| DeleteNestedBlocks | BlockStatement | Simplifies nested blocks |

Sources: [src/visitor/delete-unused-var.js:10-38](), [src/visitor/delete-unreachable-code.js:29-50](), [src/visitor/delete-nested-blocks.js:17-33]()

### Scope Handling

A critical aspect of these cleanup visitors is careful handling of JavaScript scopes:

1. **Scope Crawling**: After making changes to the AST, visitors call `path.scope.crawl()` to update the scope information.
2. **Binding Analysis**: Before removing code, visitors check if variables are referenced or have bindings in other scopes.
3. **Intersection Detection**: The `isIntersect` function in delete-nested-blocks prevents unsafe transformations by checking for variable scope conflicts.

This ensures that the code transformations preserve the original program semantics while removing redundant or unreachable elements.

Sources: [src/visitor/delete-unused-var.js:14-16](), [src/visitor/delete-unreachable-code.js:48](), [src/visitor/delete-nested-blocks.js:1-9]()

## Related Components

The code cleanup visitors work alongside other AST transformation components in the deobfuscation pipeline:

- For constant expression calculations, see [Constant Expression Calculation](#4.1)
- For structural transformations of code, see [Code Structure Transformation](#4.3)
- For more general AST node cleaning, see [AST Node Cleaning](#4.4)

These visitors collectively form a comprehensive system for transforming obfuscated JavaScript into more readable and maintainable code.

---

# Page: Unused Variable Removal

# Unused Variable Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/delete-unused-var.js](src/visitor/delete-unused-var.js)

</details>



This document covers the "Unused Variable Removal" visitor, which analyzes JavaScript code to identify and eliminate unused variable declarations during the deobfuscation process. This is part of the code cleanup phase that improves readability and reduces clutter in the transformed code.

For information about related code cleanup techniques, see [Unreachable Code Removal](#4.2.2) and [Conditional Branch Pruning](#4.2.3).

## Purpose and Context

The Unused Variable Removal visitor is designed to detect variables that are declared but never used throughout their scope, and safely remove them from the code. This results in cleaner, more maintainable code by eliminating unnecessary declarations.

```mermaid
flowchart TB
    subgraph "AST Transformation Pipeline"
        direction LR
        Parser["Babel Parser"] --> AST["JavaScript AST"]
        AST --> TransformPhase["Transformation Phase"]
        
        subgraph "Code Cleanup Phase"
            direction TB
            DeleteUnusedVar["DeleteUnusedVar Visitor"] 
            DeleteUnreachableCode["DeleteUnreachableCode Visitor"]
            PruneIfBranch["PruneIfBranch Visitor"]
        end
        
        TransformPhase --> CodeCleanupPhase["Code Cleanup Phase"]
        CodeCleanupPhase --> DeleteUnusedVar
        CodeCleanupPhase --> DeleteUnreachableCode
        CodeCleanupPhase --> PruneIfBranch
        DeleteUnusedVar & DeleteUnreachableCode & PruneIfBranch --> FinalAST["Transformed AST"]
        
        FinalAST --> Generator["Babel Generator"]
        Generator --> Output["Deobfuscated JS"]
    end
```

*Sources: [src/visitor/delete-unused-var.js:3-9]()*

## Implementation Details

The Unused Variable Removal visitor is implemented as a Babel AST visitor that specifically targets `VariableDeclarator` nodes. It is exported as an object with a single visitor method.

```mermaid
classDiagram
    class DeleteUnusedVar {
        +VariableDeclarator(path)
    }
    
    class VariableDeclarator {
        +id: Identifier
        +init: Expression
    }
    
    class Binding {
        +referenced: boolean
        +constant: boolean
    }
    
    class Scope {
        +getBinding(name): Binding
        +crawl(): void
    }
    
    DeleteUnusedVar --> VariableDeclarator: "processes"
    VariableDeclarator --> Binding: "has binding"
    Binding --> Scope: "belongs to"
```

*Sources: [src/visitor/delete-unused-var.js:10-38]()*

### Variable Eligibility Criteria

For a variable to be considered safely removable, it must meet all of the following criteria:

1. The variable must not be referenced anywhere in its scope
2. The variable must be constant (never reassigned)
3. The variable must either:
   - Have no initializer, or
   - Have a literal value initializer (e.g., strings, numbers, booleans)
4. The variable must not be used in a for-of or for-in loop

These criteria ensure that removing the variable won't affect program behavior by eliminating expressions with potential side effects.

*Sources: [src/visitor/delete-unused-var.js:11-27]()*

### Decision Flow

The following diagram illustrates the decision-making process for determining whether a variable should be removed:

```mermaid
flowchart TD
    Start["Variable Declarator"] --> HasBinding{"Binding exists?"}
    HasBinding -->|"No"| Keep["Keep Variable"]
    HasBinding -->|"Yes"| IsReferenced{"Is Referenced?"}
    
    IsReferenced -->|"Yes"| Keep
    IsReferenced -->|"No"| IsConstant{"Is Constant?"}
    
    IsConstant -->|"No"| Keep
    IsConstant -->|"Yes"| CheckInit{"Has Initializer?"}
    
    CheckInit -->|"No"| CheckLoop["Check Loop Context"]
    CheckInit -->|"Yes"| IsLiteral{"Is Initializer a Literal?"}
    
    IsLiteral -->|"No"| Keep
    IsLiteral -->|"Yes"| CheckLoop
    
    CheckLoop --> ForOfLoop{"In ForOf Loop?"}
    ForOfLoop -->|"Yes"| Keep
    ForOfLoop -->|"No"| ForInLoop{"In ForIn Loop?"}
    
    ForInLoop -->|"Yes"| Keep
    ForInLoop -->|"No"| LogRemoval["Log Removal"]
    
    LogRemoval --> IsSingleDecl{"Only Declaration?"}
    IsSingleDecl -->|"Yes"| RemoveStatement["Remove Entire Statement"]
    IsSingleDecl -->|"No"| RemoveDeclarator["Remove Only This Declarator"]
    
    RemoveStatement --> UpdateScope["Update Scope"]
    RemoveDeclarator --> UpdateScope
```

*Sources: [src/visitor/delete-unused-var.js:11-36]()*

### Removal Process

When a variable is identified as unused and safe to remove, the visitor takes one of two approaches:

1. If the variable is the only declaration in a variable declaration statement:
   - The entire statement is removed using `up1.remove()`
   - The parent scope is updated with `up1.scope.crawl()`

2. If the variable is one of multiple declarations in a statement:
   - Only that specific variable declarator is removed using `path.remove()`
   - The current scope is updated with `scope.crawl()`

This ensures that the AST remains valid and that scope information is correctly maintained after the removal.

*Sources: [src/visitor/delete-unused-var.js:29-36]()*

## Loop Protection Mechanisms

The visitor specifically avoids removing variables that are used in loop constructs, even if they appear unused in the loop body:

```mermaid
flowchart LR
    VariableDeclaration["VariableDeclaration"] --> VariableDeclarator["VariableDeclarator"]
    VariableDeclarator --> ParentCheck{"Check Parent"}
    
    ParentCheck -->|"ForOfStatement"| Keep["Keep Variable"]
    ParentCheck -->|"ForInStatement"| Keep
    ParentCheck -->|"Other"| Evaluate["Evaluate for Removal"]
```

This protection prevents the elimination of variables that are necessary for the iteration mechanism in for-of and for-in loops, which could lead to broken code.

*Sources: [src/visitor/delete-unused-var.js:22-28]()*

## Example Transformations

### Example 1: Simple Unused Variable

Before:
```javascript
function calculate() {
    var x = 5;     // Unused literal value
    var result = 10;
    return result * 2;
}
```

After:
```javascript
function calculate() {
    var result = 10;
    return result * 2;
}
```

### Example 2: Multiple Declarations

Before:
```javascript
function process() {
    var a = 1, b = 2, c = 3;  // Only 'b' is used
    return b * 10;
}
```

After:
```javascript
function process() {
    var b = 2;
    return b * 10;
}
```

### Example 3: Protected Variables

Before:
```javascript
function iterateObject(obj) {
    for(var key in obj) {  // 'key' is protected even if not used in body
        console.log("Found a key");
    }
}
```

After (remains unchanged):
```javascript
function iterateObject(obj) {
    for(var key in obj) {
        console.log("Found a key");
    }
}
```

## Technical Implementation

The DeleteUnusedVar visitor relies on Babel's binding and scope tracking mechanisms to identify unused variables. When a variable is removed, the scope must be re-analyzed (via `scope.crawl()`) to ensure all binding references remain correct.

The implementation makes conservative decisions, particularly when dealing with non-literal initializers, to avoid removing code that might have side effects. This ensures the transformation preserves the original program's behavior while still cleaning up obvious dead code.

*Sources: [src/visitor/delete-unused-var.js:1-38]()*

---

# Page: Unreachable Code Removal

# Unreachable Code Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/delete-nested-blocks.js](src/visitor/delete-nested-blocks.js)
- [src/visitor/delete-unreachable-code.js](src/visitor/delete-unreachable-code.js)

</details>



## Purpose

This document describes the implementation of unreachable code removal systems in the decode-js framework. These systems are designed to improve code readability during deobfuscation by:

1. Eliminating code that appears after unconditional return statements
2. Simplifying unnecessary nested block statements

These transformations are implemented as Babel AST visitors that operate on JavaScript code during the deobfuscation process. They belong to the code cleanup category of visitors described in section [Code Cleanup Visitors](#4.2).

Sources: [src/visitor/delete-unreachable-code.js:1-51](), [src/visitor/delete-nested-blocks.js:1-34]()

## Visitor Components

The unreachable code removal functionality is implemented through two separate visitor components:

```mermaid
classDiagram
    class "DeleteUnreachableCode" {
        +BlockStatement(path)
        -checkReturnLocation(body)
    }
    
    class "DeleteNestedBlocks" {
        +BlockStatement(path)
        -isIntersect(path, bindings)
    }
```

**Diagram: Unreachable Code Removal Visitor Components**

Sources: [src/visitor/delete-unreachable-code.js:29-50](), [src/visitor/delete-nested-blocks.js:17-33]()

## DeleteUnreachableCode Visitor

This visitor identifies and removes code statements that follow unconditional return statements, as they can never be executed.

### Algorithm

The core functionality is implemented through two primary methods:

1. `checkReturnLocation(body)` - A utility function that performs depth-first search to find the first unconditional return statement
2. `BlockStatement(path)` - The main visitor method that handles the code removal

```mermaid
flowchart TD
    Start["BlockStatement visitor"] --> FindReturn["Locate first unconditional return"]
    FindReturn --> ReturnExists{"Return found?"}
    ReturnExists -->|"No"| End["Exit without changes"]
    ReturnExists -->|"Yes"| RemoveCode["Remove subsequent statements\n(preserve function declarations)"]
    RemoveCode --> CheckSpecialCase{"Return in block at index 0?"}
    CheckSpecialCase -->|"No"| UpdateScope["Update scope"]
    CheckSpecialCase -->|"Yes"| FlattenBlock["Flatten nested block"]
    FlattenBlock --> UpdateScope
    UpdateScope --> End
```

**Diagram: DeleteUnreachableCode Processing Flow**

Sources: [src/visitor/delete-unreachable-code.js:7-20](), [src/visitor/delete-unreachable-code.js:29-50]()

### Key Implementation Details

1. The visitor uses depth-first search to find the first return statement not inside a conditional block
2. It carefully preserves function declarations even if they appear after a return statement
3. It handles a special case where a return statement is inside a nested block at position 0
4. After modifications, it triggers scope crawling to update binding references

### Example Transformation

Before:
```javascript
function example() {
  console.log("This will execute");
  return true;
  console.log("This will never execute"); // Unreachable code
  function preservedFunction() {} // This will be preserved
}
```

After:
```javascript
function example() {
  console.log("This will execute");
  return true;
  function preservedFunction() {} // Preserved despite being after return
}
```

Sources: [src/visitor/delete-unreachable-code.js:36-40]()

## DeleteNestedBlocks Visitor

This visitor simplifies code by removing unnecessary nested blocks, resulting in flatter and more readable code structure.

### Algorithm

The visitor determines if a nested block can be safely replaced with its contents by checking:

1. If the block is directly inside another block or program scope
2. If it's the only statement in its parent block or
3. If there are no variable binding conflicts between the block and its parent

```mermaid
flowchart TD
    Start["BlockStatement visitor"] --> CheckParent{"Parent is Block\nor Program?"}
    CheckParent -->|"No"| End["Exit without changes"]
    CheckParent -->|"Yes"| CheckSingle{"Is single statement\nin container?"}
    CheckSingle -->|"Yes"| ValidReplace["Valid for replacement"]
    CheckSingle -->|"No"| CheckBindings{"Any binding conflicts\nwith parent scope?"}
    CheckBindings -->|"Yes"| End
    CheckBindings -->|"No"| ValidReplace
    ValidReplace --> ReplaceBlock["Replace block with its body statements"]
    ReplaceBlock --> UpdateScope["Update scope"]
    UpdateScope --> End
```

**Diagram: DeleteNestedBlocks Processing Flow**

Sources: [src/visitor/delete-nested-blocks.js:1-9](), [src/visitor/delete-nested-blocks.js:17-33]()

### Key Implementation Details

1. The visitor checks if the parent path is a BlockStatement or Program
2. It considers a block valid for replacement if it's the only statement in its container
3. Even if the block isn't the only statement, it checks for binding conflicts with the parent scope
4. If no conflicts are found, the block is replaced with its body statements
5. After modifications, it triggers scope crawling to update binding references

### Example Transformation

Before:
```javascript
{
  {
    console.log("Deeply nested statement");
    anotherStatement();
  }
}
```

After:
```javascript
{
  console.log("Deeply nested statement");
  anotherStatement();
}
```

Sources: [src/visitor/delete-nested-blocks.js:23-32]()

## Integration in the Deobfuscation Pipeline

These visitors play a critical role in the deobfuscation process by simplifying code structure after major transformations.

```mermaid
flowchart LR
    Input["Obfuscated JS"] --> Parser["Babel Parser"]
    Parser --> AST["AST"]
    
    subgraph "Transformation Pipeline"
        direction LR
        ControlFlow["Control Flow\nRestoration"]
        ConstantCalc["Constant\nExpression\nCalculation"]
        UnusedVar["Unused Variable\nRemoval"]
        Unreachable["Unreachable Code\nRemoval"]
        NestedBlocks["Nested Blocks\nRemoval"]
        BranchPruning["Conditional Branch\nPruning"]
    end
    
    AST --> ControlFlow
    ControlFlow --> ConstantCalc
    ConstantCalc --> UnusedVar
    UnusedVar --> Unreachable
    Unreachable --> NestedBlocks
    NestedBlocks --> BranchPruning
    
    BranchPruning --> GeneratedAST["Transformed AST"]
    GeneratedAST --> Generator["Babel Generator"]
    Generator --> Output["Deobfuscated JS"]
```

**Diagram: Position of Unreachable Code Removal in Deobfuscation Pipeline**

Sources: [src/visitor/delete-unreachable-code.js:29-50](), [src/visitor/delete-nested-blocks.js:17-33]()

## Comparison of Visitors

| Visitor | Purpose | Key Features | Implementation Notes |
|---------|---------|--------------|---------------------|
| `DeleteUnreachableCode` | Removes statements after return | - DFS to find returns<br>- Preserves function declarations<br>- Handles special case of block at index 0 | Slightly different from @putout/plugin-remove-unreachable-code |
| `DeleteNestedBlocks` | Eliminates unnecessary nested blocks | - Checks parent type<br>- Validates binding isolation<br>- Flattens block structure | Slightly different from @putout/plugin-remove-nested-blocks |

Sources: [src/visitor/delete-unreachable-code.js:22-28](), [src/visitor/delete-nested-blocks.js:11-16]()

## Technical Considerations

Both visitors include special handling that differentiates them from similar plugins in other libraries:

1. `DeleteUnreachableCode` preserves function declarations even after return statements, which maintains hoisting behavior
2. `DeleteNestedBlocks` carefully checks scope binding intersections to prevent variable collision issues

After each transformation, both visitors call `path.scope.crawl()` to ensure that all scope information is properly updated, maintaining the integrity of the AST for subsequent transformations.

Sources: [src/visitor/delete-unreachable-code.js:48](), [src/visitor/delete-nested-blocks.js:31]()

---

# Page: Conditional Branch Pruning

# Conditional Branch Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/prune-if-branch.js](src/visitor/prune-if-branch.js)

</details>



Conditional Branch Pruning is an optimization technique within the decode-js framework that identifies and eliminates conditional statements with constant conditions. This visitor analyzes the AST nodes and replaces or removes conditional structures whose outcomes can be determined at transformation time, thereby simplifying the code structure and improving readability.

For related code cleanup techniques, see [Unused Variable Removal](#4.2.1) and [Unreachable Code Removal](#4.2.2).

## Overview and Purpose

The `PruneIfBranch` visitor targets two specific types of AST nodes:
- `IfStatement` nodes (traditional if-else statements)
- `ConditionalExpression` nodes (ternary expressions)

When these nodes contain conditions that can be statically evaluated (such as literal values or simple comparisons of literals), the visitor evaluates the condition and applies the appropriate transformation.

## Implementation Details

The conditional branch pruning functionality is implemented in `prune-if-branch.js` and consists of two main functions:

1. `pruneIfBranch`: The main visitor function that analyzes conditional statements
2. `clear`: A helper function that performs the actual node replacement based on the condition evaluation

The visitor identifies conditions that fall into two categories:
- Direct literals (string, number, boolean)
- Binary expressions where both operands are literals

Sources: [src/visitor/prune-if-branch.js:16-29]()

## Decision Logic

The visitor applies the following transformation rules based on the condition evaluation:

```mermaid
flowchart TD
    Start["Encounter conditional node"] --> CheckTest["Check test condition"]
    CheckTest --> IsPrunable{"Is condition statically\nevaluable?"}
    
    IsPrunable -->|"No"| NoAction["No pruning action"]
    IsPrunable -->|"Yes"| EvaluateCondition["Evaluate condition"]
    
    EvaluateCondition --> ConditionResult{"Condition result?"}
    
    ConditionResult -->|"True"| ReplaceWithConsequent["Replace with consequent\n(then branch)"]
    ConditionResult -->|"False"| HasAlternate{"Has alternate\n(else branch)?"}
    
    HasAlternate -->|"Yes"| ReplaceWithAlternate["Replace with alternate\n(else branch)"]
    HasAlternate -->|"No"| RemoveStatement["Remove entire statement"]
    
    ReplaceWithConsequent & ReplaceWithAlternate & RemoveStatement --> End["Continue AST traversal"]
    NoAction --> End
```

Sources: [src/visitor/prune-if-branch.js:1-30]()

## Transformation Process

The transformation process follows these specific rules:

1. **If condition is always true**:
   - Replace the entire conditional with its consequent (the "then" branch)
   - This is handled by the `clear` function when `toggle` is `true`

2. **If condition is always false and has an alternate**:
   - Replace the entire conditional with its alternate (the "else" branch)
   - This is handled by the `clear` function when `toggle` is `false` and the node has an alternate

3. **If condition is always false and has no alternate**:
   - Remove the entire conditional statement
   - This is handled by the `clear` function when `toggle` is `false` and the node has no alternate

Sources: [src/visitor/prune-if-branch.js:2-14]()

## Code Transformation Examples

The following diagram illustrates the before and after states of code transformations performed by this visitor:

```mermaid
graph TD
    subgraph "Before Pruning"
        A1["if (true) {"] --> B1["doSomething();"]
        A1 --> C1["} else {"]
        C1 --> D1["doSomethingElse();"]
        C1 --> E1["}"]
        
        F1["if (false) {"] --> G1["neverExecuted();"]
        F1 --> H1["}"]
        
        I1["const result = 5 === 5 ? 'equal' : 'not equal';"]
    end
    
    subgraph "After Pruning"
        A2["doSomething();"]
        
        F2["// Statement completely removed"]
        
        I2["const result = 'equal';"]
    end
```

### Example Scenarios

Here are some concrete examples of transformations:

| Before | After | Rule Applied |
|--------|-------|--------------|
| `if (true) { x = 1; } else { x = 2; }` | `x = 1;` | True condition |
| `if (false) { x = 1; } else { x = 2; }` | `x = 2;` | False condition with alternate |
| `if (false) { x = 1; }` | *statement removed* | False condition without alternate |
| `const x = 1 < 2 ? 'yes' : 'no';` | `const x = 'yes';` | Ternary with true condition |
| `const x = 'a' === 'b' ? 'yes' : 'no';` | `const x = 'no';` | Ternary with false condition |

Sources: [src/visitor/prune-if-branch.js:1-30]()

## Integration in the Visitor Pipeline

Conditional branch pruning is positioned among other AST visitors in the code cleanup process:

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class CodeCleanupVisitors {
        <<group>>
    }
    
    class CalculateConstantExp {
        +BinaryExpression.exit(path)
        +UnaryExpression.exit(path)
    }
    
    class DeleteUnusedVar {
        +VariableDeclarator(path)
    }
    
    class DeleteUnreachableCode {
        +BlockStatement(path)
    }
    
    class PruneIfBranch {
        +IfStatement(path)
        +ConditionalExpression(path)
    }
    
    BabelVisitor <|-- CalculateConstantExp
    BabelVisitor <|-- CodeCleanupVisitors
    
    CodeCleanupVisitors <|-- DeleteUnusedVar
    CodeCleanupVisitors <|-- DeleteUnreachableCode
    CodeCleanupVisitors <|-- PruneIfBranch
    
    note for PruneIfBranch "Exports handlers for IfStatement and ConditionalExpression"
```

The visitor is typically applied after constant expression calculation (which creates more opportunities for pruning) and works in conjunction with other cleanup visitors for maximum code simplification.

Sources: [src/visitor/prune-if-branch.js:37-40]()

## Technical Implementation Notes

1. The visitor uses `JSON.stringify` to safely convert literal values to strings before evaluation
2. The `eval` function is used to evaluate the constant expressions, but only in a controlled context where the inputs are known literals
3. The visitor effectively handles all conditional nodes that have static test conditions
4. As mentioned in the code comment, after applying this transformation, the code must be reloaded to update references

Sources: [src/visitor/prune-if-branch.js:23-28](), [src/visitor/prune-if-branch.js:32-36]()

## Practical Applications

This visitor is particularly useful for deobfuscation because:

1. Obfuscation tools often introduce redundant conditional branches to complicate code understanding
2. Removing these branches significantly improves code readability
3. It can expose hidden code paths that were obscured behind complex conditional logic
4. It works as a preliminary step before other more complex transformations

By pruning conditional branches with constant conditions, the deobfuscation process can produce cleaner and more maintainable code that better represents the original functionality.

---

# Page: Code Structure Transformation

# Code Structure Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/parse-control-flow-storage.js](src/visitor/parse-control-flow-storage.js)
- [src/visitor/split-assignment.js](src/visitor/split-assignment.js)
- [src/visitor/split-sequence.js](src/visitor/split-sequence.js)

</details>



## Introduction

Code structure transformation focuses on refactoring obfuscated code into more readable and maintainable forms by reorganizing and restructuring the code's syntax while preserving its semantic functionality. This page documents the visitors responsible for transforming obfuscated code structures within the decode-js deobfuscation framework.

For more detailed information about specific transformation techniques, see [Control Flow Parsing](#4.3.1), [Sequence Splitting](#4.3.2), and [Assignment Splitting](#4.3.3).

## Overview of Code Structure Transformations

The decode-js framework employs several AST visitors that transform JavaScript code structure to increase readability. These transformations are critical in the deobfuscation pipeline as they help simplify complex obfuscated structures into more standard patterns that are easier to understand.

```mermaid
flowchart TD
    ObfuscatedAST[Obfuscated AST] --> TransformationPhase
    
    subgraph TransformationPhase["Code Structure Transformation Phase"]
        direction LR
        ControlFlow["Control Flow Parsing
        parse-control-flow-storage.js"] --> SequenceSplit["Sequence Expression Splitting
        split-sequence.js"] --> AssignmentSplit["Assignment Splitting
        split-assignment.js"]
    end
    
    TransformationPhase --> TransformedAST[Transformed AST]
    
    class ObfuscatedAST,TransformedAST secondaryNode
    class TransformationPhase primaryNode
```

Sources: [src/visitor/parse-control-flow-storage.js:1-198](), [src/visitor/split-sequence.js:1-54](), [src/visitor/split-assignment.js:1-50]()

## Key Transformation Types

The code structure transformation system implements three main transformation types:

1. **Control Flow Parsing**: Transforms obfuscated control flow storage objects back into direct code expressions.
2. **Sequence Expression Splitting**: Splits comma-separated sequence expressions into individual statements.
3. **Assignment Expression Splitting**: Extracts assignment expressions from conditions and declarations.

Each transformation type is implemented as a specialized AST visitor.

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class ParseControlFlowStorage {
        +VariableDeclarator.exit(path)
        -parseObject(path)
        -getReplaceFunc(node)
    }
    
    class SplitSequence {
        +SequenceExpression(path)
        -doSplit(insertPath, path)
    }
    
    class SplitAssignment {
        +IfStatement(path)
        +VariableDeclaration(path)
    }
    
    BabelVisitor <|-- ParseControlFlowStorage
    BabelVisitor <|-- SplitSequence
    BabelVisitor <|-- SplitAssignment
```

Sources: [src/visitor/parse-control-flow-storage.js:194-198](), [src/visitor/split-sequence.js:51-53](), [src/visitor/split-assignment.js:9-50]()

## Control Flow Transformation

Control flow obfuscation often hides operations inside object structures that store various code fragments. The `ParseControlFlowStorage` visitor identifies these objects and transforms code that references them back to their original form.

### How It Works

1. Identifies variable declarations that initialize an object containing specific patterns
2. Maps object properties to transformation functions
3. Finds all references to the object in the AST
4. Replaces object property access with the original operation
5. Optionally removes the object declaration if all references are resolved

```mermaid
flowchart TD
    VarDec["Variable Declaration"] --> CheckObj{"Is Object Expression?"}
    CheckObj -->|No| End["Skip"]
    CheckObj -->|Yes| AnalyzeProps["Analyze Properties"]
    AnalyzeProps --> MapTransform["Map Properties to Transformations"]
    MapTransform --> FindRefs["Find All References"]
    FindRefs --> ProcessRefs["Process References"]
    ProcessRefs --> ReplaceOps["Replace with Original Operations"]
    ReplaceOps --> AllUsed{"All References Processed?"}
    AllUsed -->|Yes| RemoveObj["Remove Object Declaration"]
    AllUsed -->|No| Keep["Keep Object Declaration"]
```

Sources: [src/visitor/parse-control-flow-storage.js:5-148](), [src/visitor/parse-control-flow-storage.js:150-193]()

### Example Transformation

Before:
```javascript
var _0xb28de8 = {
    "abcd": function(_0x22293f, _0x5a165e) {
        return _0x22293f == _0x5a165e;
    },
    "dbca": function(_0xfbac1e, _0x23462f, _0x556555) {
        return _0xfbac1e(_0x23462f, _0x556555);
    }
};
var aa = _0xb28de8["abcd"](123, 456);
var bb = _0xb28de8["dbca"](func, 11, 22);
```

After:
```javascript
var aa = 123 == 456;
var bb = func(11, 22);
```

Sources: [src/visitor/parse-control-flow-storage.js:150-193]()

## Sequence Expression Splitting

Sequence expressions (expressions separated by commas) are a common obfuscation technique that combines multiple operations into a single expression. The `SplitSequence` visitor transforms these into separate statements to improve readability.

### How It Works

1. Identifies sequence expressions in specific contexts:
   - Variable declarations
   - Return statements
   - Expression statements
2. Extracts all expressions except the last one into separate statements
3. Replaces the original sequence with only the last expression

```mermaid
flowchart TD
    SeqExp["Sequence Expression"] --> CheckContext{"Valid Container?"}
    CheckContext -->|No| Skip["Skip"]
    CheckContext -->|Yes| Extract["Extract Expressions"]
    Extract --> LastExp["Keep Last Expression in Place"]
    Extract --> PrevExps["Insert Previous Expressions Before"]
```

Sources: [src/visitor/split-sequence.js:3-42](), [src/visitor/split-sequence.js:44-50]()

### Example Transformation

Before:
```javascript
var x = (doSomething(), a = getValue(), a + 10);
```

After:
```javascript
doSomething();
a = getValue();
var x = a + 10;
```

Sources: [src/visitor/split-sequence.js:3-42]()

## Assignment Splitting

The `SplitAssignment` visitor addresses cases where assignment expressions are embedded within conditional statements or variable declarations. This transformation separates side effects from logical operations.

### How It Works

1. For if statements:
   - If the test condition contains an assignment, extract it
   - Insert the assignment before the if statement
   - Replace the test condition with just the variable

2. For variable declarations:
   - If a variable is initialized with an assignment expression
   - Extract the assignment and insert it before the declaration
   - Update the declaration to use the variable from the assignment

```mermaid
flowchart TD
    subgraph "If Statement Transformation"
        IfWithAssign["if (x = getValue()) {...}"] --> Extract1["Extract Assignment"]
        Extract1 --> InsertBefore1["Insert Before If"]
        InsertBefore1 --> UpdateTest["Update Test Condition"]
        UpdateTest --> TransformedIf["x = getValue();
if (x) {...}"]
    end
    
    subgraph "Variable Declaration Transformation"
        VarWithAssign["var x = y = 5;"] --> Extract2["Extract Assignment"]
        Extract2 --> InsertBefore2["Insert Before Declaration"]
        InsertBefore2 --> UpdateInit["Update Initialization"]
        UpdateInit --> TransformedVar["y = 5;
var x = y;"]
    end
```

Sources: [src/visitor/split-assignment.js:10-49]()

### Example Transformations

For if statements:
```javascript
// Before
if (x = getValue()) {
    doSomething();
}

// After
x = getValue();
if (x) {
    doSomething();
}
```

For variable declarations:
```javascript
// Before
var result = count = getCount() + 1;

// After
count = getCount() + 1;
var result = count;
```

Sources: [src/visitor/split-assignment.js:10-34](), [src/visitor/split-assignment.js:35-49]()

## Integration with Deobfuscation Pipeline

The code structure transformations are an integral part of the deobfuscation process, positioned between the initial parsing and final code cleanup phases. These transformations make subsequent deobfuscation and analysis steps more effective by normalizing code structure.

```mermaid
flowchart LR
    Input[Obfuscated Code] --> Parser[Parser]
    Parser --> InitialAST[Initial AST]
    
    subgraph DeobfuscationPipeline[Deobfuscation Pipeline]
        direction LR
        
        subgraph StructureTransformation[Code Structure Transformation]
            CFParse["Control Flow Parsing"] --> SeqSplit["Sequence Splitting"]
            SeqSplit --> AssignSplit["Assignment Splitting"]
        end
        
        StringDecoding[String Array Decoding] --> StructureTransformation
        StructureTransformation --> ConstFolding[Constant Folding]
        ConstFolding --> DeadCodeRemoval[Dead Code Removal]
    end
    
    InitialAST --> DeobfuscationPipeline
    DeobfuscationPipeline --> FinalAST[Final AST]
    FinalAST --> Generator[Generator]
    Generator --> Output[Deobfuscated Code]
```

Sources: [src/visitor/parse-control-flow-storage.js:194-198](), [src/visitor/split-sequence.js:51-53](), [src/visitor/split-assignment.js:9-50]()

## Benefits of Code Structure Transformation

The transformations provided by these visitors offer several key benefits:

1. **Improved Readability**: By breaking down complex expressions into simpler components, the code becomes easier to read and understand.

2. **Simplified Analysis**: The normalization of code structures makes subsequent analysis more straightforward and reliable.

3. **Better Deobfuscation**: Other deobfuscation techniques become more effective when operating on standardized code structures.

4. **Enhanced Debugging**: Transformed code is easier to debug as operations are separated into distinct statements with clear purposes.

5. **Reduced Complexity**: By converting obfuscated patterns into standard JavaScript idioms, the overall complexity of the code is reduced.

These transformations are particularly effective against obfuscators that use structural techniques to hide code functionality, such as JavaScript-Obfuscator and SoJSON.

Sources: [src/visitor/parse-control-flow-storage.js:1-198](), [src/visitor/split-sequence.js:1-54](), [src/visitor/split-assignment.js:1-50]()

---

# Page: Control Flow Parsing

# Control Flow Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/parse-control-flow-storage.js](src/visitor/parse-control-flow-storage.js)

</details>



## Purpose and Scope

This document describes the Control Flow Parsing visitor, a critical component in the decode-js framework responsible for undoing control flow obfuscation techniques. Control flow obfuscation is a common method used to hide code logic by transforming expressions into object property lookups and function calls, making the code more difficult to understand and analyze.

The Control Flow Parsing visitor identifies and restores these obfuscated expressions back to their original form, significantly improving code readability. For other code structure transformations, see [Code Structure Transformation](#4.3) and related pages on [Sequence Splitting](#4.3.2) and [Assignment Splitting](#4.3.3).

Sources: [src/visitor/parse-control-flow-storage.js:150-192]()

## Control Flow Obfuscation Pattern

Control flow obfuscation typically involves replacing standard JavaScript expressions with object property access and function calls to specialized intermediary objects. These objects contain functions or values that reproduce the original expression when invoked or accessed.

### Common Control Flow Obfuscation Pattern

```mermaid
flowchart LR
    Original["Original Expression
    (x == y)"] --> Obfuscated["Obfuscated Expression
    controlFlowStorage['abcd'](x, y)"]
    
    subgraph "Storage Object"
        StorageDef["var controlFlowStorage = {
            'abcd': function(a, b) { return a == b; },
            'efgh': function(a, b) { return a + b; },
            ...
        }"]
    end
    
    Obfuscated --> |"references"| StorageDef
    StorageDef --> |"parsed by"| Visitor["ParseControlFlowStorage Visitor"]
    Visitor --> Restored["Restored Expression
    (x == y)"]
```

Sources: [src/visitor/parse-control-flow-storage.js:150-192]()

## Supported Transformation Patterns

The visitor handles several patterns of control flow obfuscation:

| Pattern Type | Obfuscated Code | Deobfuscated Code |
|--------------|-----------------|-------------------|
| Binary Expression | `_0xb28de8["abcd"](123, 456)` | `123 == 456` |
| Call Expression | `_0xb28de8["dbca"](bcd, 11, 22)` | `bcd(11, 22)` |
| Simple Call | `_0xb28de8["aaa"](dcb)` | `dcb()` |
| String Literal | `_0xb28de8["bbb"]` | `"eee"` |
| Member Expression | `_0xb28de8["ccc"]` | `A[x][y][...]` |

Sources: [src/visitor/parse-control-flow-storage.js:5-148](), [src/visitor/parse-control-flow-storage.js:179-192]()

## Implementation Details

### Visitor Architecture

```mermaid
classDiagram
    class ParseControlFlowStorage {
        +VariableDeclarator.exit(path)
    }
    
    class parseObject {
        -identifies control flow storage objects
        -extracts transformation functions
        -replaces references to storage
    }
    
    class getReplaceFunc {
        -retrieves appropriate replacement function
        -tracks usage of object properties
    }
    
    ParseControlFlowStorage --> parseObject : uses
    parseObject --> getReplaceFunc : uses
    
    note for ParseControlFlowStorage "Babel AST visitor that\ntargets variable declarators\nthat could be control flow\nobfuscation storage objects"
```

Sources: [src/visitor/parse-control-flow-storage.js:194-198]()

### Core Algorithm

The Control Flow Parsing visitor works through the following process:

1. **Identify Control Flow Storage Objects**: The visitor targets variable declarations that initialize an object containing potential control flow transformation functions.

2. **Extract Transformation Functions**: For each property in the object, the visitor analyzes its structure to determine if it's a valid control flow transformation function.

3. **Create Replacement Functions**: For each valid property, the visitor creates a replacement function that will convert object property accesses back to their original expressions.

4. **Replace References**: The visitor identifies all references to the control flow storage object and replaces them with the original expressions using the replacement functions.

5. **Clean Up**: If all references are successfully replaced, the visitor removes the original control flow storage object declaration.

Sources: [src/visitor/parse-control-flow-storage.js:5-148]()

## Storage Recognition Process

```mermaid
flowchart TD
    VariableDecl["Variable Declarator"] --> CheckObject{"Is init an
    ObjectExpression?"}
    CheckObject -->|"No"| Exit["Exit (Not Control Flow Storage)"]
    CheckObject -->|"Yes"| ProcessProperties["Process Object Properties"]
    
    ProcessProperties --> CheckBinaryExpr{"Binary
    Expression
    Pattern?"}
    ProcessProperties --> CheckLogicalExpr{"Logical
    Expression
    Pattern?"}
    ProcessProperties --> CheckCallExpr{"Call
    Expression
    Pattern?"}
    ProcessProperties --> CheckStringLiteral{"String
    Literal
    Pattern?"}
    ProcessProperties --> CheckMemberExpr{"Member
    Expression
    Pattern?"}
    
    CheckBinaryExpr -->|"Yes"| CreateBinaryReplacement["Create Binary Expression
    Replacement Function"]
    CheckLogicalExpr -->|"Yes"| CreateLogicalReplacement["Create Logical Expression
    Replacement Function"]
    CheckCallExpr -->|"Yes"| CreateCallReplacement["Create Call Expression
    Replacement Function"]
    CheckStringLiteral -->|"Yes"| CreateStringReplacement["Create String Literal
    Replacement Function"]
    CheckMemberExpr -->|"Yes"| CreateMemberReplacement["Create Member Expression
    Replacement Function"]
    
    CreateBinaryReplacement & CreateLogicalReplacement & CreateCallReplacement & CreateStringReplacement & CreateMemberReplacement --> StoreReplacements["Store Replacement Functions"]
    
    StoreReplacements --> ReplaceReferences["Replace All References to
    Control Flow Storage Object"]
    
    ReplaceReferences --> AllReplaced{"All References
    Replaced?"}
    
    AllReplaced -->|"Yes"| RemoveOriginal["Remove Original
    Storage Object"]
    AllReplaced -->|"No"| KeepOriginal["Keep Original
    Storage Object"]
```

Sources: [src/visitor/parse-control-flow-storage.js:5-147]()

## Pattern Recognition Details

The visitor identifies several specific patterns in the control flow storage object:

### Binary Expression Pattern
Functions that return a binary operation between two parameters:
```javascript
{
  "abcd": function(a, b) {
    return a == b;  // Could be any binary operator: +, -, *, /, etc.
  }
}
```

Sources: [src/visitor/parse-control-flow-storage.js:41-47]()

### Logical Expression Pattern
Functions that return a logical operation between two parameters:
```javascript
{
  "efgh": function(a, b) {
    return a && b;  // Could be any logical operator: &&, ||
  }
}
```

Sources: [src/visitor/parse-control-flow-storage.js:48-54]()

### Call Expression Pattern
Functions that facilitate function calls, passing the first parameter as the function and the rest as arguments:
```javascript
{
  "ijkl": function(fn, ...args) {
    return fn(...args);
  }
}
```

Sources: [src/visitor/parse-control-flow-storage.js:55-66]()

### String Literal Pattern
Properties that simply store string values:
```javascript
{
  "mnop": "some string value"
}
```

Sources: [src/visitor/parse-control-flow-storage.js:71-76]()

### Member Expression Pattern
Properties that store member expressions:
```javascript
{
  "qrst": someObject.someProperty
}
```

Sources: [src/visitor/parse-control-flow-storage.js:77-83]()

## Reference Replacement Process

```mermaid
flowchart LR
    FindReferences["Find All References to
    Control Flow Storage"] --> ReverseLookup["Process References in
    Reverse Order"]
    
    ReverseLookup --> CheckMemberAccess{"Is Reference in
    Member Expression?"}
    
    CheckMemberAccess -->|"No"| Skip["Skip (Invalid Pattern)"]
    
    CheckMemberAccess -->|"Yes"| GetKey["Extract Key from
    Property Access"]
    
    GetKey --> LookupReplacementFunc["Look Up Replacement
    Function by Key"]
    
    LookupReplacementFunc --> IsCall{"Is Member Access
    Used as Function Call?"}
    
    IsCall -->|"Yes"| ReplaceCall["Replace with
    Appropriate Expression
    Using Call Arguments"]
    
    IsCall -->|"No"| ReplaceValue["Replace with
    Appropriate Value"]
    
    ReplaceCall & ReplaceValue --> UpdateScope["Update AST Scope"]
```

Sources: [src/visitor/parse-control-flow-storage.js:118-147]()

## Integration with Deobfuscation Pipeline

The Control Flow Parsing visitor is typically applied after string array decoding but before other code structure transformations like sequence splitting and assignment splitting. This sequence is important because:

1. String arrays often need to be decoded first to reveal the property keys in control flow storage objects
2. Control flow parsing must be done before dead code removal to ensure correct code execution paths are preserved
3. After control flow is restored, other code structure transformations can safely operate on the more readable code

```mermaid
flowchart TD
    Input["Obfuscated Code"] --> Parser["Babel Parser"]
    Parser --> AST["AST"]
    
    subgraph "Transformation Pipeline"
        StringArray["String Array Decoding"] --> ControlFlow["Control Flow Parsing"]
        ControlFlow --> DeadCode["Dead Code Removal"]
        DeadCode --> CodeStructure["Other Code Structure
        Transformations"]
    end
    
    AST --> StringArray
    CodeStructure --> FinalAST["Transformed AST"]
    FinalAST --> Generator["Babel Generator"]
    Generator --> Output["Deobfuscated Code"]
```

Sources: [src/visitor/parse-control-flow-storage.js:150-192]()

## Limitations and Edge Cases

The Control Flow Parsing visitor has a few limitations:

1. **Incomplete Replacements**: If not all properties in the control flow storage object match recognized patterns, the visitor logs a warning and continues without replacing the object.

2. **Nested Obfuscation**: The visitor processes references in reverse order to handle nested cases correctly, but extremely complex nested patterns may need multiple passes.

3. **Incomplete Usage**: If not all references to the control flow storage object are successfully replaced, the visitor keeps the original object to maintain program correctness.

4. **Multiple Obfuscation Layers**: If code has been obfuscated multiple times, some property accesses may use complex expressions that cannot be statically analyzed.

Sources: [src/visitor/parse-control-flow-storage.js:85-94](), [src/visitor/parse-control-flow-storage.js:106-109](), [src/visitor/parse-control-flow-storage.js:143-146]()

---

# Page: Sequence Splitting

# Sequence Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/split-sequence.js](src/visitor/split-sequence.js)

</details>



## Purpose and Overview

Sequence Splitting is a code transformation technique used in the decode-js deobfuscation framework that improves code readability by breaking down JavaScript sequence expressions into separate statements. This transformation is particularly helpful when dealing with obfuscated code that uses sequence expressions extensively to hide the program's logic flow.

For related code structure transformations, see [Control Flow Parsing](#4.3.1) and [Assignment Splitting](#4.3.3).

Sources: [src/visitor/split-sequence.js:1-54]()

## What are Sequence Expressions?

In JavaScript, sequence expressions (denoted by comma operators) allow multiple expressions to be evaluated in a single statement, with the result of the sequence being the value of the last expression. Obfuscators often use sequence expressions to condense multiple operations into a single line, making the code harder to follow.

For example, a sequence expression might look like:
```javascript
(doSomething(), calculateValue(), returnResult());
```

The Sequence Splitting visitor transforms this into separate statements:
```javascript
doSomething();
calculateValue();
returnResult();
```

Sources: [src/visitor/split-sequence.js:44-50]()

## Implementation Details

The Sequence Splitting functionality is implemented as an AST (Abstract Syntax Tree) visitor that operates on `SequenceExpression` nodes during the deobfuscation process.

```mermaid
flowchart TD
    subgraph "Sequence Splitting Implementation"
        SE["SequenceExpression node"] --> |"Visited by"| SV["splitSequence() visitor"]
        SV --> PC{"Parent Check"}
        PC -->|"VariableDeclarator"| VD["Process Variable Declarator"]
        PC -->|"ReturnStatement"| RS["Process Return Statement"]
        PC -->|"ExpressionStatement"| ES["Process Expression Statement"]
        VD & RS & ES --> |"Call"| DS["doSplit()"]
    end
```

Sources: [src/visitor/split-sequence.js:13-42]()

### splitSequence Function

The `splitSequence` function analyzes the parent of the sequence expression and determines if and how to split it. It handles three types of parent nodes:

1. **VariableDeclarator** - When a sequence expression is part of a variable declaration
2. **ReturnStatement** - When a sequence expression is inside a return statement
3. **ExpressionStatement** - When a sequence expression forms an expression statement

For each case, the function verifies whether splitting is possible (checking if the parent is part of a statement list) and then calls the `doSplit` function to perform the actual transformation.

Sources: [src/visitor/split-sequence.js:13-42]()

### doSplit Function

The `doSplit` function performs the actual transformation:

1. It removes the last expression from the sequence
2. It inserts each of the remaining expressions as separate expression statements before the parent node
3. It replaces the original sequence expression with just the last expression
4. It refreshes the scope to account for the structural changes

```mermaid
flowchart LR
    subgraph "doSplit() Function"
        direction TB
        I["Input: insertPath, path"] --> E["Extract expressions array"]
        E --> P["Pop last expression"]
        P --> L["Loop through remaining expressions"]
        L --> IS["Insert as separate statements"]
        IS --> R["Replace sequence with last expression"]
        R --> S["Update scope"]
    end
```

Sources: [src/visitor/split-sequence.js:3-11]()

## Transformation Process

The sequence splitting transformation can be visualized as follows:

```mermaid
flowchart LR
    subgraph "Before Splitting"
        O["Original Code"] --> |"Parsed into AST"| SE["SequenceExpression
        (a, b, c, d)"]
    end
    
    subgraph "After Splitting"
        SE --> |"Transformed"| R["Resulting Code"]
        R --> S1["Statement a;"]
        R --> S2["Statement b;"]
        R --> S3["Statement c;"]
        R --> S4["Statement d;"]
    end
```

### Examples for Different Parent Types

```mermaid
flowchart TB
    subgraph "Variable Declarator"
        VDB["var x = (a, b, c);"] --> |"Transformed to"| VDA["a;
b;
var x = c;"]
    end
    
    subgraph "Return Statement"
        RSB["return (a, b, c);"] --> |"Transformed to"| RSA["a;
b;
return c;"]
    end
    
    subgraph "Expression Statement"
        ESB["(a, b, c);"] --> |"Transformed to"| ESA["a;
b;
c;"]
    end
```

Sources: [src/visitor/split-sequence.js:15-41]()

## Integration with the Deobfuscation Pipeline

Sequence Splitting is one of the many AST transformation visitors in the decode-js framework. It fits into the broader AST Visitor hierarchy and the code structure transformation category.

```mermaid
flowchart TD
    subgraph "AST Visitor Hierarchy"
        BV["BabelVisitor Interface"]
        CST["Code Structure Transformation"]
        SS["SplitSequence Visitor"]
        
        BV --> CST
        CST --> SS
        CST --> CP["Control Flow Parsing"]
        CST --> AS["Assignment Splitting"]
    end
    
    subgraph "Deobfuscation Pipeline Integration"
        IC["Input Code"] --> P["Parser"]
        P --> AST["AST"]
        AST --> V["Visitors"]
        V --> SSV["Sequence Splitting"]
        V --> OV["Other Visitors"]
        SSV & OV --> TAST["Transformed AST"]
        TAST --> G["Generator"]
        G --> OC["Output Code"]
    end
```

Sources: [src/visitor/split-sequence.js:51-53]()

## Limitations and Considerations

The Sequence Splitting visitor is selective about which sequence expressions it transforms:

1. It only processes sequence expressions in specific contexts (variable declarations, return statements, expression statements)
2. It verifies that the parent node is part of a statement list before performing the transformation
3. For variable declarations, it only processes the first declarator in a declaration list

These constraints ensure that the transformation is applied only where it's safe and beneficial for code readability.

Sources: [src/visitor/split-sequence.js:16-26](), [src/visitor/split-sequence.js:28-41]()

---

# Page: Assignment Splitting

# Assignment Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/split-assignment.js](src/visitor/split-assignment.js)
- [test/visitor/split-assignment.test.js](test/visitor/split-assignment.test.js)
- [test/visitor/split-assignment/if-assignment-valid.fix.js](test/visitor/split-assignment/if-assignment-valid.fix.js)
- [test/visitor/split-assignment/if-assignment-valid.js](test/visitor/split-assignment/if-assignment-valid.js)
- [test/visitor/split-assignment/if-invalid.js](test/visitor/split-assignment/if-invalid.js)
- [test/visitor/split-assignment/if-member-valid.fix.js](test/visitor/split-assignment/if-member-valid.fix.js)
- [test/visitor/split-assignment/if-member-valid.js](test/visitor/split-assignment/if-member-valid.js)
- [test/visitor/split-assignment/variable-invalid.js](test/visitor/split-assignment/variable-invalid.js)
- [test/visitor/split-assignment/variable-valid.fix.js](test/visitor/split-assignment/variable-valid.fix.js)

</details>



## Purpose and Scope

Assignment Splitting is an AST (Abstract Syntax Tree) transformation that focuses on improving code readability by splitting assignment expressions that are embedded within other constructs. This visitor specifically targets two scenarios:

1. Assignment expressions within `if` statement test conditions
2. Assignment expressions within variable declaration initializers

For more general code structure transformations, see [Code Structure Transformation](#4.3). For related sequence expression splitting, see [Sequence Splitting](#4.3.2).

Sources: [src/visitor/split-assignment.js:3-8]()

## How Assignment Splitting Works

The visitor traverses the AST and identifies assignments embedded in specific locations, extracts them into separate statements, and then simplifies the original context to reference only the result of the assignment.

```mermaid
flowchart TD
    A["Input Code with Embedded Assignments"] --> B["AST Parsing"]
    B --> C{"Identify Assignment Location"}
    C -->|"In if test condition"| D["Extract to statement before if"]
    C -->|"In variable declaration"| E["Extract to statement before declaration"]
    D & E --> F["Replace original with variable reference"]
    F --> G["Updated AST"]
    G --> H["Deobfuscated Output Code"]
```

Sources: [src/visitor/split-assignment.js:9-50]()

### If Statement Assignment Splitting

When an assignment expression appears in the test condition of an `if` statement, it is extracted and placed as a separate statement before the `if`, then the condition is replaced with a reference to the variable.

```mermaid
flowchart LR
    A["Before: if (x = getValue()) {...}"] --> B["After:
x = getValue();
if (x) {...}"]

    C["Before: if ((obj = getObj())[prop = 'name']) {...}"] --> D["After:
obj = getObj();
prop = 'name';
if (obj[prop]) {...}"]
```

This transformation only applies to `if` statements that are direct children of block statements or the program root.

Sources: [src/visitor/split-assignment.js:10-34](), [test/visitor/split-assignment/if-assignment-valid.js](), [test/visitor/split-assignment/if-member-valid.js]()

### Variable Declaration Assignment Splitting

When a variable declaration initializes a variable with an assignment expression, the visitor extracts the assignment as a separate statement and updates the initialization to use the result.

```mermaid
flowchart LR
    A["Before: let x = y = getValue();"] --> B["After:
y = getValue();
let x = y;"]
```

Like with `if` statements, this transformation only applies to variable declarations that are direct children of block statements or the program root.

Sources: [src/visitor/split-assignment.js:35-49](), [test/visitor/split-assignment/variable-valid.js]()

## Implementation Details

The Assignment Splitting visitor is implemented with two primary methods that handle the two cases described above:

1. **IfStatement visitor**: Processes `if` statements with assignments in their test conditions
2. **VariableDeclaration visitor**: Processes variable declarations with assignments in their initializers

### If Statement Processing

```mermaid
flowchart TD
    A["Enter IfStatement visitor"] --> B{"Parent is BlockStatement or Program?"}
    B -->|"No"| C["Skip transformation"]
    B -->|"Yes"| D{"Test is AssignmentExpression?"}
    D -->|"Yes"| E["Insert assignment before if"]
    E --> F["Replace test with assignment's left side"]
    D -->|"No"| G{"Test is MemberExpression?"}
    G -->|"No"| H["Done"]
    G -->|"Yes"| I{"Object is AssignmentExpression?"}
    I -->|"Yes"| J["Insert object assignment before if"]
    J --> K["Replace object with assignment's left side"]
    I -->|"No"| L{"Property is AssignmentExpression?"}
    L -->|"Yes"| M["Insert property assignment before if"]
    M --> N["Replace property with assignment's left side"]
    F & K & N & L -->|"No"| O["Update scope"]
```

Sources: [src/visitor/split-assignment.js:10-34]()

### Variable Declaration Processing

```mermaid
flowchart TD
    A["Enter VariableDeclaration visitor"] --> B{"Parent is BlockStatement or Program?"}
    B -->|"No"| C["Skip transformation"]
    B -->|"Yes"| D["Iterate through all declarations"]
    D --> E{"Init is AssignmentExpression?"}
    E -->|"No"| F["Continue to next declaration"]
    E -->|"Yes"| G["Insert assignment before declaration"]
    G --> H["Replace init with assignment's left side"]
    H --> I["Continue to next declaration"]
    F & I --> J{"More declarations?"}
    J -->|"Yes"| D
    J -->|"No"| K["Update scope"]
```

Sources: [src/visitor/split-assignment.js:35-49]()

## Examples

### If Statement Assignment Splitting

**Before:**
```javascript
let a = 1;
let b;
if (b = a) {}
```

**After:**
```javascript
let a = 1;
let b;
b = a;
if (b) {}
```

Sources: [test/visitor/split-assignment/if-assignment-valid.js](), [test/visitor/split-assignment/if-assignment-valid.fix.js]()

### If Statement with Member Expression Assignment

**Before:**
```javascript
let a = { b: 1 };
let b;
let c;
if ((b = a)[c = 'b']) {}
```

**After:**
```javascript
let a = { b: 1 };
let b;
let c;
b = a;
c = 'b';
if (b[c]) {}
```

Sources: [test/visitor/split-assignment/if-member-valid.js](), [test/visitor/split-assignment/if-member-valid.fix.js]()

### Variable Declaration Assignment Splitting

**Before:**
```javascript
let a = 1;
let b;
let c = a = b;
```

**After:**
```javascript
let a = 1;
let b;
a = b;
let c = a;
```

Sources: [test/visitor/split-assignment/variable-valid.js](), [test/visitor/split-assignment/variable-valid.fix.js]()

## Limitations and Edge Cases

The Assignment Splitting visitor has specific limitations:

1. It only operates on `if` statements and variable declarations that are direct children of block statements or the program root
2. It doesn't handle nested assignments beyond one level in member expressions
3. It doesn't process assignments in loop control structures

For example, the following patterns won't be transformed:

```javascript
// If statement not directly in a block
while (1) if (b = a) {}

// Variable declaration in a loop initialization
for (let c = a = b;;) {}
```

Sources: [test/visitor/split-assignment/if-invalid.js](), [test/visitor/split-assignment/variable-invalid.js]()

## Technical Implementation

The visitor relies on Babel's AST manipulation capabilities to:

1. Create new expression statements for the extracted assignments
2. Insert them before the original node
3. Replace the original assignment with a reference to the left-hand side
4. Update the scope to reflect these changes

After each transformation, the `crawl()` method is called on the scope to ensure variable bindings remain valid.

Sources: [src/visitor/split-assignment.js:18](), [src/visitor/split-assignment.js:32](), [src/visitor/split-assignment.js:48]()

---

# Page: AST Node Cleaning

# AST Node Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/calculate-rstring.js](src/visitor/calculate-rstring.js)
- [src/visitor/delete-extra.js](src/visitor/delete-extra.js)

</details>



## Purpose and Scope

This document covers the AST Node Cleaning components within the decode-js deobfuscation framework. These components focus on simplifying and normalizing AST (Abstract Syntax Tree) nodes, making obfuscated code more readable by converting complex literal representations into simpler forms and evaluating certain string operations at transformation time. Unlike AST visitors that modify code structure (see [Code Structure Transformation](#4.3)) or remove code elements (see [Code Cleanup Visitors](#4.2)), node cleaning focuses on making individual nodes more readable while preserving their semantic meaning.

## Overview of AST Node Cleaning

The AST Node Cleaning system consists of specialized visitors that target specific node types in the JavaScript AST. These visitors perform targeted transformations that simplify how literals are represented without changing their values.

```mermaid
flowchart TB
    subgraph "AST Node Cleaning"
        direction TB
        DeleteExtra["DeleteExtra Visitor"]
        CalculateRString["CalculateRString Visitor"]
    end
    
    AST[/"JavaScript AST"/] --> DeleteExtra
    DeleteExtra --> ProcessedAST1[/"AST with normalized literals"/]
    ProcessedAST1 --> CalculateRString
    CalculateRString --> FinalAST[/"AST with evaluated string operations"/]
    
    DeleteExtra -- "Transforms" --> StringLiteral["StringLiteral nodes"]
    DeleteExtra -- "Transforms" --> NumericLiteral["NumericLiteral nodes"]
    CalculateRString -- "Evaluates" --> StringOperations["String operation chains"]
```

Sources: [src/visitor/delete-extra.js:1-12](), [src/visitor/calculate-rstring.js:1-38]()

## DeleteExtra Visitor

The DeleteExtra visitor simplifies how string and numeric literals appear in the generated code by removing the "extra" property that Babel uses to preserve the original format of literals in the source code.

### Purpose

When JavaScript code is parsed into an AST, Babel preserves the original representation of literals in an "extra" property. For instance, a hexadecimal number like `0x10` or a Unicode escape sequence like `"\u0058"` will have their original format stored in this property. By removing this property, the literals are normalized during code generation:

- Hexadecimal numbers are converted to decimal (e.g., `0x10` → `16`)
- Unicode escape sequences are converted to characters (e.g., `"\u0058"` → `"X"`)

### Implementation

```mermaid
classDiagram
    class DeleteExtraVisitor {
        +StringLiteral(path)
        +NumericLiteral(path)
    }
    
    DeleteExtraVisitor --> "StringLiteral" : removes extra property
    DeleteExtraVisitor --> "NumericLiteral" : removes extra property
```

The visitor is implemented with two simple methods:

1. `StringLiteral`: Removes the "extra" property from string literal nodes
2. `NumericLiteral`: Removes the "extra" property from numeric literal nodes

Sources: [src/visitor/delete-extra.js:5-12]()

### Example Transformation

Before:
```javascript
const hex = 0x10;
const unicode = "\u0058";
```

After:
```javascript
const hex = 16;
const unicode = "X";
```

Note: The implementation includes a comment that this transformation is not ASCII-safe. The comment indicates that by disabling the `jsescOption:minimal` option, ASCII-safe behavior could be preserved.

Sources: [src/visitor/delete-extra.js:1-4]()

## CalculateRString Visitor

The CalculateRString visitor evaluates certain string operation chains at transformation time, replacing complex operations with their resulting string literal.

### Purpose

Obfuscated code often uses chains of string operations to hide string literals. A common pattern is `"string".split("").reverse().join("")` to reverse a string. This visitor identifies these patterns and replaces them with their computed result, making the deobfuscated code more readable.

### Implementation

```mermaid
flowchart TD
    Start["Enter StringLiteral node"] --> CheckContext{"Is node in\nobject position?"}
    CheckContext -->|"No"| End["Skip node"]
    CheckContext -->|"Yes"| FindParentChain["Traverse up to find\ncomplete operation chain"]
    FindParentChain --> CheckChainLength{"Is chain\ncomplete?"}
    CheckChainLength -->|"No"| End
    CheckChainLength -->|"Yes"| GenerateCode["Generate code\nfrom chain AST"]
    GenerateCode --> EvaluateCode["Evaluate code\nusing eval()"]
    EvaluateCode --> ReplaceNode["Replace chain with\nresulting string literal"]
    ReplaceNode --> End
```

The visitor works as follows:

1. It targets `StringLiteral` nodes that are in the object position of an expression
2. It traverses up the AST to find a complete chain of operations (up to 6 levels deep)
3. It generates code for the entire operation chain
4. It evaluates this code using `eval()`
5. It replaces the entire chain with a simple string literal containing the result

Sources: [src/visitor/calculate-rstring.js:8-37]()

### Example Transformation

Before:
```javascript
const hidden = "emiTssalc".split("").reverse().join("");
```

After:
```javascript
const hidden = "classTime";
```

## Integration in the Deobfuscation Pipeline

AST Node Cleaning visitors are typically applied after the main structural transformations and before code generation. They serve as a final "polishing" step to make the deobfuscated code more readable.

```mermaid
flowchart LR
    Input["Obfuscated JS"] --> Parser["Babel Parser"]
    Parser --> RawAST["Raw AST"]
    
    subgraph "Main Transformations"
        StructureTransform["Structure Transformations"]
        CodeCleanup["Code Cleanup"]
    end
    
    RawAST --> StructureTransform
    StructureTransform --> CodeCleanup
    
    subgraph "AST Node Cleaning"
        direction LR
        DeleteExtra["Delete Extra Properties"]
        CalculateRString["Calculate String Operations"]
    end
    
    CodeCleanup --> DeleteExtra
    DeleteExtra --> CalculateRString
    CalculateRString --> CleanAST["Cleaned AST"]
    
    CleanAST --> Generator["Babel Generator"]
    Generator --> Output["Deobfuscated JS"]
```

Sources: [src/visitor/delete-extra.js:1-12](), [src/visitor/calculate-rstring.js:1-38]()

## Summary

The AST Node Cleaning system in decode-js consists of specialized visitors that simplify the representation of literals and evaluate certain string operations at transformation time. These transformations make the deobfuscated code more readable without changing its semantic meaning. The system currently includes two main components:

| Visitor | Target Nodes | Transformation |
|---------|--------------|----------------|
| DeleteExtra | StringLiteral, NumericLiteral | Removes the "extra" property to normalize how literals are represented (e.g., `0x10` → `16`, `"\u0058"` → `"X"`) |
| CalculateRString | String operation chains | Evaluates chains of string operations and replaces them with their result (e.g., `"sh".split("").reverse().join("")` → `"hs"`) |

These visitors form an important part of the decode-js framework's ability to produce clean, readable JavaScript from obfuscated code.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/helper.js](test/helper.js)
- [vitest.config.js](vitest.config.js)

</details>



This document describes the testing framework in the decode-js repository for validating the JavaScript deobfuscation functionality. The primary focus is on testing Abstract Syntax Tree (AST) visitors that perform code transformations during the deobfuscation process.

## Overview

The decode-js project uses Vitest as its testing framework with a specialized helper utility for testing AST visitors. This approach ensures that each deobfuscation transformation produces the expected clean JavaScript output.

```mermaid
flowchart TD
    subgraph "Testing System Components"
        VitestConfig["vitest.config.js"]
        HelperJS["test/helper.js"]
        VisitorTests["Visitor Test Files (.test.js)"]
        InputFiles["Input Files (.js)"]
        ExpectedFiles["Expected Files (.fix.js)"]
    end
    
    subgraph "External Dependencies"
        BabelParser["@babel/parser"]
        BabelTraverse["@babel/traverse"]
        BabelGenerator["@babel/generator"]
        VitestFramework["Vitest Framework"]
    end
    
    subgraph "Under Test"
        Visitors["AST Visitors"]
    end
    
    VitestConfig --> VitestFramework
    VisitorTests --> HelperJS
    VisitorTests --> VitestFramework
    InputFiles --> HelperJS
    ExpectedFiles --> HelperJS
    HelperJS --> BabelParser
    HelperJS --> BabelTraverse
    HelperJS --> BabelGenerator
    BabelTraverse --> Visitors
    Visitors --> BabelTraverse
    HelperJS --> VitestFramework
```

Sources: [vitest.config.js](), [test/helper.js]()

## Vitest Configuration

The project uses Vitest for testing, configured in `vitest.config.js` with the following settings:

1. Path aliases for simplified imports in test files:
   - `#plugin` resolves to `./src/plugin`
   - `#visitor` resolves to `./src/visitor`
   
2. Code coverage configuration:
   - Enabled by default
   - Includes all files in the `src` directory
   
3. Test behavior settings:
   - Configured to pass even when no tests are found (`passWithNoTests: true`)

Sources: [vitest.config.js:4-18]()

## Testing Helper Utility

The core of the testing approach is a helper utility defined in `test/helper.js`. This function streamlines the process of testing AST visitors by providing a standardized way to apply visitors to code and verify the results.

```mermaid
sequenceDiagram
    participant TestFile as "Test File"
    participant Helper as "test/helper.js"
    participant FileSystem as "File System"
    participant BabelParser as "@babel/parser"
    participant BabelTraverse as "@babel/traverse"
    participant BabelGenerator as "@babel/generator"
    participant Visitor as "AST Visitor"
    
    TestFile->>Helper: Call helper(visitor, fix, inputPath)
    Helper->>FileSystem: Read source code from {input}.js
    FileSystem-->>Helper: Return source code
    Helper->>BabelParser: parse(sourceCode)
    BabelParser-->>Helper: Return AST
    Helper->>BabelTraverse: traverse(ast, visitor)
    BabelTraverse->>Visitor: Visit each node
    Visitor-->>BabelTraverse: Transform nodes if needed
    BabelTraverse-->>Helper: Return modified AST
    Helper->>BabelGenerator: generate(ast).code
    BabelGenerator-->>Helper: Return generated code
    
    alt fix is true
        Helper->>FileSystem: Read expected code from {input}.fix.js
        FileSystem-->>Helper: Return expected code
        Helper->>Helper: expect(generatedCode).toBe(expectedCode)
    else fix is false
        Helper->>Helper: expect(generatedCode).toBe(sourceCode)
    end
    
    Helper-->>TestFile: Test result
```

Sources: [test/helper.js:1-17]()

### Helper Function Details

The helper function in `test/helper.js` takes three parameters:

1. `visitor`: The AST visitor object to test
2. `fix`: Boolean flag indicating whether the visitor should transform the code
3. `input`: Path to the input file (without extension)

The function performs these steps:

1. Reads the source code from `{input}.js`
2. Parses the code into an AST using `@babel/parser`
3. Applies the visitor to the AST using `@babel/traverse`
4. Generates code from the potentially modified AST
5. Performs assertions based on the `fix` flag:
   - If `fix` is `true`: Compares the generated code with the expected output in `{input}.fix.js`
   - If `fix` is `false`: Verifies the code remains unchanged after applying the visitor

Sources: [test/helper.js:7-17]()

## Testing Approach

The testing approach for visitors revolves around two key scenarios:

1. **Transformation Tests** (`fix = true`):
   - Verify that a visitor correctly transforms specific code patterns
   - Compare the transformed code against a predefined expected output

2. **No-Change Tests** (`fix = false`):
   - Ensure visitors don't modify code that doesn't match their transformation criteria
   - Verify the code remains unchanged after applying the visitor

This dual approach ensures that each visitor:
- Correctly transforms the code patterns it's designed to handle
- Doesn't inadvertently modify code it shouldn't

## Test Input and Output Files

For each test case, there are typically two files:

| File Type | Path Format | Purpose |
|-----------|-------------|---------|
| Input file | `{input}.js` | Contains JavaScript code to be processed by the visitor |
| Expected output | `{input}.fix.js` | Contains the expected JavaScript code after transformation (only needed when `fix=true`) |

The `{input}` parameter passed to the helper function determines which files are used for the test.

## Code Coverage

The Vitest configuration enables code coverage tracking for the source code. Coverage reports identify areas of the codebase that may need additional testing and help ensure thorough test coverage of the deobfuscation functionality.

```mermaid
flowchart LR
    TestRun["Test Run"] --> CoverageTracker["Coverage Tracker"]
    CoverageTracker --> SourceCode["Source Code Analysis"]
    SourceCode --> CoverageReport["Coverage Report"]
    CoverageReport --> TestGaps["Identify Test Gaps"]
    TestGaps --> NewTests["Create New Tests"]
    NewTests --> TestRun
```

Sources: [vitest.config.js:10-15]()

## Running Tests

Tests can be run using the standard Vitest commands:

```
npm test                   # Run all tests
npm test -- --watch        # Run tests in watch mode
npm test -- --coverage     # Generate coverage report
```

The coverage report will include information about statement coverage, branch coverage, function coverage, and line coverage for all files in the `src` directory.

Sources: [vitest.config.js:10-15]()

## Expected Test File Structure

Based on the helper function implementation, the typical organization for visitor tests would follow this pattern:

```
decode-js/
├── src/
│   └── visitor/
│       └── someVisitor.js       # Visitor implementation
├── test/
│   ├── helper.js                # Testing helper
│   └── fixtures/
│       └── someVisitor/
│           ├── case1.js         # Input code
│           └── case1.fix.js     # Expected output
```

This structure allows for organized testing of each visitor with multiple test cases, each with its own input and expected output files.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)

</details>



This guide provides comprehensive instructions for contributing to the decode-js project, a JavaScript deobfuscation framework based on Babel AST. It covers the development environment setup, coding standards, testing procedures, and the pull request process. For information about using the deobfuscation tool, see [Overview](#1) and [Installation and Setup](#2).

## Development Environment Setup

### Prerequisites

- Node.js 18.x or higher
- Git
- Knowledge of JavaScript/ECMAScript
- Familiarity with AST (Abstract Syntax Tree) concepts
- Basic understanding of code obfuscation techniques

### Installation for Development

1. Fork the repository to your GitHub account
2. Clone your fork to your local machine
   ```bash
   git clone https://github.com/YOUR-USERNAME/decode-js.git
   cd decode-js
   ```
3. Install dependencies
   ```bash
   npm install
   ```

Note: The project depends on [isolated-vm](https://github.com/laverdet/isolated-vm), which has specific platform requirements. If you encounter issues during installation, refer to isolated-vm's documentation.

Sources: [package.json:1-27](), [README.md:19-31]()

## Project Structure

The following diagram illustrates the primary components of the decode-js codebase:

```mermaid
flowchart TD
    subgraph "decode-js Repository"
        direction TB
        src["src/"]
        tests["test/"]
        main["src/main.js"]
        plugin["src/plugin/"]
        visitor["src/visitor/"]
        util["src/util/"]

        src --> main
        src --> plugin
        src --> visitor
        src --> util
        
        subgraph "Plugins"
            direction LR
            obfuscator["obfuscator.js"]
            sojson["sojson.js"]
            sojsonv7["sojsonv7.js"]
            common["common.js"]
            jjencode["jjencode.js"]
            awsc["awsc.js"]
        end
        
        subgraph "Visitors"
            direction LR
            astVisitors["AST transformation visitors"]
        end
        
        plugin --> Plugins
        visitor --> Visitors
    end
```

When contributing, focus on the appropriate area of the codebase based on the type of contribution:

- **Plugin development**: Add or modify files in the `src/plugin/` directory
- **AST visitor enhancements**: Work in the `src/visitor/` directory
- **Core functionality**: Modify `src/main.js` or utilities in `src/util/`
- **Testing**: Add test cases to the `test/` directory

Sources: [package.json:1-27](), [README.md:1-17]()

## Coding Standards

The project follows strict coding standards enforced by ESLint and Prettier. These tools ensure consistent code style across the codebase.

### Style Guidelines

- Use ES modules for imports/exports
- Follow the existing coding style of the project
- Write clear, descriptive function and variable names
- Add comments for complex logic
- Keep functions small and focused on a single responsibility

### Linting

Before submitting a pull request, ensure your code passes the linting check:

```bash
npm run lint
```

This will run ESLint with the Prettier plugin to check and automatically fix many style issues.

Sources: [package.json:10](), [package.json:17-21]()

## Testing Framework

The decode-js project uses Vitest for testing. The testing framework is designed to validate the functionality of deobfuscation plugins and AST visitors.

```mermaid
flowchart LR
    ContributorCode["New code contribution"] --> WriteTests["Write tests for new functionality"]
    WriteTests --> RunTests["Run test suite: npm test"]
    RunTests --> |Pass| ReadyForPR["Ready for pull request"]
    RunTests --> |Fail| FixIssues["Fix issues"]
    FixIssues --> RunTests
```

### Writing Tests

When adding new functionality:

1. Create test files in the `test/` directory following the existing pattern
2. Write tests for both positive and negative cases
3. Include tests for edge cases and error handling

### Running Tests

Run the test suite with:

```bash
npm test
```

For testing specific components, you can use Vitest's filtering capabilities.

Sources: [package.json:9](), [package.json:23-26]()

## Pull Request Process

The following diagram illustrates the pull request workflow for contributing to decode-js:

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Fork repository
    Contributor->>Contributor: Create feature branch
    Contributor->>Contributor: Make changes
    Contributor->>Contributor: Run tests (npm test)
    Contributor->>Contributor: Run lint (npm run lint)
    Contributor->>Repository: Submit pull request
    Repository->>Maintainer: Notify of PR
    Maintainer->>Repository: Review code
    alt PR approved
        Maintainer->>Repository: Merge changes
        Repository->>Contributor: Notify merge success
    else PR needs changes
        Maintainer->>Contributor: Request changes
        Contributor->>Repository: Update PR
    end
```

### Steps for Pull Requests

1. **Fork and Clone**: Fork the repository and clone it locally
2. **Create Branch**: Create a branch for your feature or fix
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Develop**: Make your changes, following the coding standards
4. **Test**: Add tests and run the test suite
   ```bash
   npm test
   ```
5. **Lint**: Ensure code passes linting
   ```bash
   npm run lint
   ```
6. **Commit**: Commit your changes with a descriptive message
7. **Push**: Push your branch to your fork
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Pull Request**: Open a pull request against the main repository
9. **Review**: Address any feedback from maintainers

Sources: [package.json:9-10]()

## Plugin Development Guide

Plugins are the core components that handle specific types of obfuscated code. When developing a new plugin, follow these guidelines:

```mermaid
flowchart TD
    start["New Plugin Development"] --> identify["Identify Obfuscation Technique"]
    identify --> analyze["Analyze Patterns in Obfuscated Code"]
    analyze --> design["Design Deobfuscation Strategy"]
    design --> implement["Implement Plugin Function"]
    implement --> test["Test with Sample Obfuscated Code"]
    test --> |Success| doc["Document Plugin Usage"]
    test --> |Issues| refine["Refine Implementation"]
    refine --> test
    doc --> pr["Submit Pull Request"]
```

### Plugin Structure

A typical deobfuscation plugin has the following components:

1. **Entry Function**: The main function that processes the input code
2. **AST Transformations**: Sequence of AST visitor applications
3. **Evaluation Logic**: Safe execution of code parts using isolated-vm
4. **Output Generation**: Final code generation

When developing a new plugin:

1. Study existing plugins (obfuscator.js, sojson.js) to understand the structure
2. Create a new file in the `src/plugin/` directory
3. Implement the plugin logic following the established patterns
4. Add the plugin to the plugin selection logic in main.js
5. Write tests in the test directory

Sources: [README.md:37-61]()

## AST Visitor Development

AST visitors are the transformation components that modify the code's Abstract Syntax Tree. The project includes various visitors for different transformation purposes.

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class NewVisitor {
        +TargetNodeType(path)
        +process()
    }
    
    BabelVisitor <|-- NewVisitor
    
    note for NewVisitor "When implementing a new visitor:\n1. Identify the AST node types to target\n2. Define transformation logic\n3. Ensure tree integrity"
```

### Creating a New Visitor

When developing a new AST visitor:

1. **Identify Purpose**: Determine what specific transformation your visitor will perform
2. **Target Nodes**: Identify which AST node types your visitor needs to process
3. **Implementation**: Create a new file in `src/visitor/` following the existing pattern
4. **Testing**: Write tests that verify your visitor's behavior

### Visitor Categories

Consider which category your visitor falls into:

- **Code Cleanup**: Removing unused variables, dead code, etc.
- **Constant Calculation**: Evaluating expressions at compile time
- **Structure Transformation**: Modifying control flow, splitting sequences, etc.
- **AST Node Cleaning**: Simplifying complex AST structures

Each category has established patterns that your implementation should follow.

Sources: [README.md:3-17]()

## Documentation Guidelines

Clear documentation is essential for maintaining and expanding the project. When contributing, follow these guidelines for documentation:

1. **Code Comments**: Add inline comments for complex logic
2. **JSDoc**: Use JSDoc for documenting functions, parameters, and return values
3. **README Updates**: Update the README.md if your contribution adds or changes functionality
4. **Example Code**: Include examples for new features when appropriate

Document both the "what" and the "why" of your code to help others understand it.

## Release Process

The project follows semantic versioning. The release process is managed by the project maintainers, but contributors should be aware of the versioning system:

- **Patch (0.0.x)**: Bug fixes and minor improvements
- **Minor (0.x.0)**: New features, backward compatible
- **Major (x.0.0)**: Breaking changes

## Additional Resources

- [Overview](#1) - General overview of decode-js
- [AST Visitors](#4) - Detailed documentation on AST visitors
- [Testing Framework](#5) - Information on the testing system

## Community Guidelines

- Be respectful and professional in all interactions
- Provide constructive feedback on pull requests
- Help new contributors get started
- Report issues with clear, reproducible steps

By contributing to decode-js, you agree to abide by the terms of the MIT License.

Sources: [LICENSE:1-22]()