<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 3 Deobfuscation Plugins · fetched 2026-11-16 -->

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

