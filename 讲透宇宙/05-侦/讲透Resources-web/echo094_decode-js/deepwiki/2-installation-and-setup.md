<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 2 Installation and Setup · fetched 2026-11-16 -->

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

