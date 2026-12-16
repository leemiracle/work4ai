# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [README.md](README.md)
- [debundle_logo.png](debundle_logo.png)
- [package.json](package.json)

</details>



This document provides an overview of the debundle tool, a JavaScript bundle reverse-engineering utility that converts webpack and browserify bundles back into individual source files. The tool parses bundled JavaScript code, extracts module information, and reconstructs the original file structure with appropriate `require()` statements and directory hierarchies.

For detailed installation and usage instructions, see [Getting Started](#1.1). For comprehensive configuration options, see [Configuration Reference](#1.2). For information about the internal architecture and processing pipeline, see [Architecture](#2).

## Purpose and Design Goals

Debundle is designed as a research tool for understanding JavaScript bundle structures and performing reverse engineering tasks. The tool addresses the challenge of analyzing minified, bundled JavaScript code by reconstructing readable file hierarchies with semantic names and proper module dependencies.

**Key capabilities:**
- Extracts individual modules from webpack and browserify bundles
- Reconstructs `require()` statements and dependency relationships  
- Generates proper directory structures including `node_modules` hierarchies
- Supports both minified and unminified bundle inputs
- Provides configurable path resolution and module naming

**Important limitations:**
- Research project status - no longer actively maintained
- Lossy process - original metadata and package.json files are not preserved
- Limited success rate on complex real-world bundles
- Requires manual configuration for optimal results

Sources: [README.md:1-112](), [package.json:1-45](), [ISSUE_TEMPLATE.md:1-6]()

## System Architecture

The debundle tool follows a pipeline architecture where JavaScript bundles flow through distinct processing stages: parsing, analysis, transformation, and output generation.

### Core System Components

```mermaid
graph TB
    subgraph "CLI_Layer" ["CLI Interface Layer"]
        CLI_INDEX["index.js<br/>CLI Entry Point"]
        CLI_CONFIG["Configuration Loader"]
    end
    
    subgraph "Bundle_Processing" ["Bundle Processing Engine"] 
        WEBPACK_DECODER["Webpack Decoder"]
        BROWSERIFY_DECODER["Browserify Decoder"]
        AST_PARSER["acorn AST Parser"]
        MODULE_EXTRACTOR["Module Array Extractor"]
    end
    
    subgraph "Transformation_Engine" ["AST Transformation Engine"]
        TRANSFORM_REQUIRES["transformRequires.js"]
        MODULE_TREE["makeModuleTree"]
        AST_REWRITER["recast AST Rewriter"]
    end
    
    subgraph "Path_Resolution" ["Path Resolution System"]
        GET_MODULE_LOCATION["getModuleLocation.js"]
        GET_MODULE_PATH["getModulePath.js"] 
        LOOKUP_TABLE["lookupTable.js"]
        KNOWN_PATHS["knownPaths Mapping"]
    end
    
    subgraph "Output_System" ["File Output System"]
        WRITE_TO_DISK["writeToDisk.js"]
        FILE_STRUCTURE["dist/ Directory Structure"]
    end

    CLI_INDEX --> CLI_CONFIG
    CLI_CONFIG --> AST_PARSER
    AST_PARSER --> WEBPACK_DECODER
    AST_PARSER --> BROWSERIFY_DECODER
    WEBPACK_DECODER --> MODULE_EXTRACTOR
    BROWSERIFY_DECODER --> MODULE_EXTRACTOR
    MODULE_EXTRACTOR --> MODULE_TREE
    MODULE_TREE --> TRANSFORM_REQUIRES
    TRANSFORM_REQUIRES --> AST_REWRITER
    AST_REWRITER --> GET_MODULE_LOCATION
    GET_MODULE_LOCATION --> GET_MODULE_PATH
    GET_MODULE_PATH --> LOOKUP_TABLE
    LOOKUP_TABLE --> KNOWN_PATHS
    KNOWN_PATHS --> WRITE_TO_DISK
    WRITE_TO_DISK --> FILE_STRUCTURE
```

Sources: [README.md:21-58](), [package.json:5](), [package.json:39-40]()

### Data Processing Pipeline

```mermaid
flowchart LR
    BUNDLE_JS["bundle.js<br/>Input File"] --> ACORN_PARSE["acorn.parse()<br/>AST Generation"]
    ACORN_PARSE --> BUNDLE_FORMAT{Bundle Format Detection}
    
    BUNDLE_FORMAT -->|"webpack"| WEBPACK_MODULE_AST["moduleAst Traversal<br/>Webpack Format"]
    BUNDLE_FORMAT -->|"browserify"| BROWSERIFY_MODULE_AST["moduleAst Traversal<br/>Browserify Format"]
    
    WEBPACK_MODULE_AST --> MODULE_ARRAY["modules[id] Array<br/>Raw Module Data"]
    BROWSERIFY_MODULE_AST --> MODULE_ARRAY
    
    MODULE_ARRAY --> TRANSFORM_REQUIRE_CALLS["transformRequires()<br/>ID to Path Conversion"]
    TRANSFORM_REQUIRE_CALLS --> ESCODEGEN_OUTPUT["escodegen.generate()<br/>Code Regeneration"]
    ESCODEGEN_OUTPUT --> WRITE_TO_DISK_FUNC["writeToDisk()<br/>File System Output"]
    WRITE_TO_DISK_FUNC --> DIST_DIRECTORY["dist/ Output Directory"]
    
    CONFIG_JSON["debundle.config.json"] -.->|"knownPaths"| TRANSFORM_REQUIRE_CALLS
    CONFIG_JSON -.->|"entryPoint"| MODULE_ARRAY
    CONFIG_JSON -.->|"moduleAst"| WEBPACK_MODULE_AST
    CONFIG_JSON -.->|"moduleAst"| BROWSERIFY_MODULE_AST
```

Sources: [README.md:36-57](), [package.json:22-32](), [DOCS.md:29-35]()

## Configuration System Architecture

The tool's behavior is controlled through a JSON configuration file that specifies bundle type, path mappings, and transformation strategies.

### Configuration Structure

| Configuration Key | Purpose | Code Integration |
|-------------------|---------|------------------|
| `type` | Bundle format detection | Selects webpack vs browserify decoder |
| `entryPoint` | Root module identification | Used by `makeModuleTree()` function |
| `knownPaths` | Module ID to file path mapping | Applied in `getModuleLocation()` |
| `moduleAst` | AST traversal path specification | Used for non-standard bundle layouts |
| `replaceRequires` | Require transformation strategy | Controls `transformRequires()` behavior |

```mermaid
graph TD
    CONFIG_FILE["debundle.config.json"] --> TYPE_FIELD["type: webpack/browserify"]
    CONFIG_FILE --> ENTRY_POINT["entryPoint: module ID"]
    CONFIG_FILE --> KNOWN_PATHS_MAP["knownPaths: {id: path}"]
    CONFIG_FILE --> MODULE_AST_PATH["moduleAst: [traversal, path]"]
    CONFIG_FILE --> REPLACE_STRATEGY["replaceRequires: inline/variable"]
    
    TYPE_FIELD --> DECODER_SELECTION["Bundle Decoder Selection"]
    ENTRY_POINT --> MODULE_TREE_ROOT["makeModuleTree() Root"]
    KNOWN_PATHS_MAP --> PATH_RESOLUTION["getModuleLocation() Logic"]
    MODULE_AST_PATH --> AST_TRAVERSAL["Custom AST Navigation"]
    REPLACE_STRATEGY --> REQUIRE_TRANSFORM["transformRequires() Strategy"]
    
    DECODER_SELECTION --> PROCESSING_PIPELINE["Main Processing Pipeline"]
    MODULE_TREE_ROOT --> PROCESSING_PIPELINE
    PATH_RESOLUTION --> PROCESSING_PIPELINE
    AST_TRAVERSAL --> PROCESSING_PIPELINE
    REQUIRE_TRANSFORM --> PROCESSING_PIPELINE
```

Sources: [README.md:38-42](), [README.md:63-73](), [DOCS.md:1-82]()

## Bundle Format Support

The tool supports two primary JavaScript bundle formats through dedicated decoder implementations:

### Webpack Bundle Processing
- **Module Array Access**: Uses `moduleAst` configuration to locate the webpack module array
- **ID-based Module System**: Webpack modules are referenced by numeric IDs
- **Entry Point Resolution**: Requires explicit `entryPoint` configuration (typically module `0`)
- **Path Reconstruction**: Uses `knownPaths` mapping to convert module IDs to file paths

### Browserify Bundle Processing  
- **Lookup Table Extraction**: Extracts module lookup tables from browserify bundle structure
- **Entry Point Detection**: Can automatically detect entry points in many cases
- **Dependency Resolution**: Processes browserify's module resolution format
- **File Path Generation**: Generates appropriate `node_modules` directory structures

For detailed format-specific processing information, see [Bundle Format Support](#3).

Sources: [README.md:71](), [DOCS.md:6-11](), [DOCS.md:94-98]()

## Key Dependencies and Technologies

The tool leverages several core JavaScript AST processing libraries:

| Dependency | Purpose | Integration Point |
|------------|---------|------------------|
| `acorn` | JavaScript AST parsing | Bundle code parsing and analysis |
| `escodegen` | AST to JavaScript code generation | Final code output generation |
| `recast` | AST manipulation with formatting preservation | Code transformation while maintaining structure |
| `arboreal` | Tree data structure operations | Module dependency tree construction |
| `minimist` | Command-line argument parsing | CLI interface implementation |

Sources: [package.json:22-32]()

## Project Status and Limitations

**Current Status**: This is a research project that is **no longer actively maintained**. The tool was developed to understand JavaScript bundle structures and may not work reliably on complex real-world bundles.

**Technical Limitations**:
- **Lossy Process**: Original `package.json` metadata and custom module configurations are not preserved
- **Limited Bundle Compatibility**: May fail on bundles with non-standard structures or advanced optimizations  
- **Manual Configuration Required**: Optimal results require careful configuration of `knownPaths` and other settings
- **Node.js Version Dependency**: Requires Node.js version 6 or higher (legacy requirement)

**Output Considerations**:
- Minified input bundles produce minified output files
- Module names default to numeric IDs unless overridden in `knownPaths`
- Generated code may require additional tooling for readability improvements

Sources: [README.md:11-13](), [README.md:77-92](), [package.json:42-44](), [ISSUE_TEMPLATE.md:1-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nvmrc](.nvmrc)
- [DOCS.md](DOCS.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [README.md](README.md)
- [debundle_logo.png](debundle_logo.png)

</details>



This document provides a comprehensive guide to installing, configuring, and running the debundle tool for the first time. It covers the basic workflow from installation through your first successful debundling operation.

This page focuses on practical usage and initial setup. For detailed configuration options, see [Configuration Reference](#1.2). For information about supported bundle formats, see [Bundle Format Support](#3). For development setup, see [Development Setup](#6).

## Overview

The debundle tool is a command-line utility that reverses JavaScript bundling processes by extracting individual modules from webpack and browserify bundles. It uses Abstract Syntax Tree (AST) parsing to analyze bundle structure and reconstruct the original file hierarchy.

**Key Capabilities:**
- Extract modules from webpack and browserify bundles
- Reconstruct directory structures with proper file paths
- Transform require statements for standalone execution
- Generate configuration-driven output layouts

**Important Limitations:**
- This is a research project that may fail on complex real-world bundles
- The debundling process is lossy (metadata and formatting may be lost)
- Requires Node.js v6 (as specified in [.nvmrc:1]())

Sources: [README.md:1-112](), [.nvmrc:1]()

## Installation

Install debundle globally using npm:

```bash
npm i -g debundle
```

The global installation provides the `debundle` command for use anywhere on your system.

Sources: [README.md:21-24]()

## Basic Usage Workflow

The debundle process follows a simple three-step workflow: input bundle analysis, configuration-based transformation, and output generation.

```mermaid
graph TB
    subgraph "Input Phase"
        BUNDLE["bundle.js<br/>(webpack/browserify)"]
        CONFIG["debundle.config.json<br/>(transformation rules)"]
    end
    
    subgraph "CLI Processing"
        CLI["debundle command<br/>src/index.js"]
        PARSE["Bundle Parser<br/>(AST analysis)"]
        TRANSFORM["Module Transformer<br/>(require rewriting)"]
    end
    
    subgraph "Output Phase"
        DIST["dist/ directory<br/>(individual files)"]
        STRUCT["Directory Structure<br/>(node_modules layout)"]
    end
    
    BUNDLE --> CLI
    CONFIG --> CLI
    CLI --> PARSE
    PARSE --> TRANSFORM
    TRANSFORM --> DIST
    TRANSFORM --> STRUCT
    
    CLI -.->|"--input/-i"| BUNDLE
    CLI -.->|"--config/-c"| CONFIG
    CLI -.->|"--output/-o"| DIST
```

The command syntax is:
```bash
debundle [input file] {OPTIONS}
```

**Available Options:**
- `--input, -i`: Bundle file to debundle
- `--output, -o`: Directory for debundled output
- `--config, -c`: Configuration file path

Sources: [README.md:26-35](), [src/index.js]()

## Configuration Structure

Debundle uses a JSON configuration file to control the transformation process. The configuration drives bundle type detection, module path resolution, and output structure generation.

```mermaid
graph TD
    subgraph "Configuration File Structure"
        CONFIG["debundle.config.json"]
        TYPE["type: 'webpack'|'browserify'<br/>(bundle format detection)"]
        ENTRY["entryPoint: number<br/>(main module ID)"]
        PATHS["knownPaths: object<br/>(ID to path mapping)"]
        AST["moduleAst: array<br/>(AST traversal path)"]
        REPLACE["replaceRequires: string<br/>(transformation strategy)"]
    end
    
    subgraph "Processing Components"
        DECODER["Bundle Decoder<br/>(format-specific parsing)"]
        RESOLVER["Path Resolver<br/>(getModuleLocation.js)"]
        TRANSFORMER["AST Transformer<br/>(transformRequires.js)"]
    end
    
    CONFIG --> TYPE
    CONFIG --> ENTRY
    CONFIG --> PATHS
    CONFIG --> AST
    CONFIG --> REPLACE
    
    TYPE --> DECODER
    ENTRY --> RESOLVER
    PATHS --> RESOLVER
    AST --> DECODER
    REPLACE --> TRANSFORMER
```

**Minimal Configuration Examples:**

For Browserify bundles:
```json
{
  "type": "browserify",
  "knownPaths": {}
}
```

For Webpack bundles:
```json
{
  "type": "webpack",
  "entryPoint": 0,
  "knownPaths": {}
}
```

Sources: [README.md:60-73](), [DOCS.md:1-82]()

## Step-by-Step Example

Here's a complete example demonstrating debundling a browserify bundle:

### 1. Download Sample Files
```bash
# Download sample browserify bundle
curl https://raw.githubusercontent.com/1egoman/debundle/master/test_bundles/browserify/bundle.js > bundle.js

# Download corresponding configuration
curl https://raw.githubusercontent.com/1egoman/debundle/master/test_bundles/browserify/debundle.config.json > debundle.config.json
```

### 2. Examine Configuration
```bash
cat debundle.config.json
```
```json
{
  "type": "browserify",
  "knownPaths": {}
}
```

### 3. Run Debundle
```bash
debundle -i bundle.js -o dist/ -c debundle.config.json
```

### 4. Examine Output Structure
```bash
tree dist/
```
```
dist/
├── index.js
└── node_modules
    ├── number
    │   └── index.js
    └── uuid
        ├── index.js
        ├── lib
        │   ├── bytesToUuid.js
        │   └── rng.js
        ├── v1.js
        └── v4.js
4 directories, 7 files
```

The output demonstrates how debundle reconstructs the original module structure:
- Main entry point becomes `index.js`
- npm packages are placed in `node_modules/`
- Directory hierarchies are preserved within packages

Sources: [README.md:36-58]()

## Path Resolution Behavior

The `knownPaths` configuration controls where modules are placed in the output:

| Path Pattern | Output Location | Example |
|--------------|-----------------|---------|
| `"./filename"` | Relative to output directory | `{"1": "./main"}` → `dist/main.js` |
| `"package/file"` | Inside node_modules | `{"2": "lodash/index"}` → `dist/node_modules/lodash/index.js` |
| Empty mapping | Uses module ID as filename | `{}` → `dist/1.js`, `dist/2.js` |

Sources: [DOCS.md:13-28]()

## Common Issues and Solutions

### Missing Entry Point
**Problem:** Webpack bundles fail without `entryPoint` specified.
**Solution:** Add `"entryPoint": 0` to configuration (webpack entry points typically use module ID 0).

### Unreadable Output
**Problem:** Debundled files contain minified code.
**Solution:** The tool preserves original bundle formatting. Use separate tools like Prettier to format the output.

### Execution Errors
**Problem:** Debundled code cannot be executed.
**Solution:** Verify the correct entry point file and ensure all required dependencies are properly mapped in `knownPaths`.

Sources: [README.md:87-93]()

## Next Steps

After successful installation and basic usage:

1. **Learn Advanced Configuration:** See [Configuration Reference](#1.2) for detailed options like `moduleAst` and `replaceRequires`
2. **Understand Bundle Formats:** Review [Webpack Bundle Processing](#3.1) and [Browserify Bundle Processing](#3.2) for format-specific details
3. **Explore Architecture:** Read [Architecture](#2) to understand the internal processing pipeline
4. **View More Examples:** Check [Test Bundle Examples](#5.1) for additional use cases

For development or contribution, see [Development Setup](#6).

Sources: [README.md:100-107]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [README.md](README.md)
- [debundle_logo.png](debundle_logo.png)
- [test_bundles/webpack-replace-requires-variable/debundle.config.json.bkp](test_bundles/webpack-replace-requires-variable/debundle.config.json.bkp)
- [test_bundles/webpack-with-known-paths/debundle.config.json.bkp](test_bundles/webpack-with-known-paths/debundle.config.json.bkp)

</details>



This document provides comprehensive documentation for the `debundle.config.json` configuration file that controls how the debundle tool processes JavaScript bundles. The configuration file determines bundle type detection, module path resolution, AST traversal strategies, and require statement transformation behavior.

For information about basic usage and getting started with debundle, see [Getting Started](#1.1). For details on the overall system architecture, see [Architecture](#2).

## Configuration File Structure

The debundle tool uses a JSON configuration file (typically named `debundle.config.json`) that contains an object with specific properties that control the debundling process. This configuration file is specified using the `-c` or `--config` command-line option.

## Configuration Schema Overview

```mermaid
graph TB
    CONFIG["debundle.config.json"]
    
    CONFIG --> TYPE["type (required)<br/>webpack | browserify"]
    CONFIG --> ENTRY["entryPoint (webpack only)<br/>number"]
    CONFIG --> PATHS["knownPaths (required)<br/>object"]
    CONFIG --> AST["moduleAst (optional)<br/>array"]
    CONFIG --> REPLACE["replaceRequires (optional)<br/>inline | variable"]
    
    PATHS --> RELATIVE["./path<br/>relative paths"]
    PATHS --> MODULE["package/path<br/>node_modules"]
    
    TYPE --> WEBPACK["Webpack Bundle Processing"]
    TYPE --> BROWSERIFY["Browserify Bundle Processing"]
    
    ENTRY --> WEBPACK
    AST --> WEBPACK
    AST --> BROWSERIFY
    REPLACE --> WEBPACK
    REPLACE --> BROWSERIFY
```

**Sources:** [DOCS.md:1-82](), [README.md:39-42]()

## Required Configuration Options

### `type`

**Type:** `string`  
**Values:** `"webpack"` | `"browserify"`  
**Required:** Yes

Specifies the type of JavaScript bundle being processed. This determines which parsing strategy and module extraction logic is used.

```json
{
  "type": "webpack"
}
```

### `knownPaths`

**Type:** `object`  
**Required:** Yes

Maps module IDs (as strings) to their desired output file paths. This is the primary mechanism for controlling where extracted modules are written to disk.

```json
{
  "knownPaths": {
    "1": "./foo",
    "2": "mypackage/index",
    "3": "./bar/baz"
  }
}
```

**Path Resolution Rules:**
- Paths starting with `./` are treated as relative to the output directory
- Other paths are treated as node modules, with the first directory becoming the package name in `node_modules/`

### `entryPoint` (Webpack Only)

**Type:** `number`  
**Required:** Yes (for webpack bundles)

Specifies the module ID that serves as the application entry point. For webpack bundles, this is often module `0`, but can vary depending on the bundle configuration.

```json
{
  "type": "webpack",
  "entryPoint": 0
}
```

**Sources:** [DOCS.md:6-11](), [DOCS.md:13-27](), [test_bundles/webpack-with-known-paths/debundle.config.json.bkp:1-9]()

## Optional Configuration Options

### `moduleAst`

**Type:** `array`  
**Default:** Automatically detected

Provides explicit instructions for traversing the AST to locate the modules array when automatic detection fails. This is an array of property names and array indices used to navigate the AST structure.

```json
{
  "moduleAst": ["foo", "bar", 0, "baz", 1]
}
```

This configuration would access `ast.foo.bar[0].baz[1]` to find the modules.

### `replaceRequires`

**Type:** `string`  
**Values:** `"inline"` | `"variable"`  
**Default:** `"inline"`

Controls how `require` statements are transformed when extracting modules from minified bundles where the require function parameter has been renamed.

## Require Transformation Strategies

```mermaid
graph TD
    MINIFIED["Minified Module<br/>function(module, exports, n) {...}"]
    
    MINIFIED --> INLINE_STRATEGY["replaceRequires: 'inline'"]
    MINIFIED --> VARIABLE_STRATEGY["replaceRequires: 'variable'"]
    
    INLINE_STRATEGY --> INLINE_OUTPUT["const myModule = require(5);<br/>// Direct replacement"]
    VARIABLE_STRATEGY --> VARIABLE_OUTPUT["const n = require;<br/>const myModule = n(5);<br/>// Preserve original structure"]
    
    INLINE_OUTPUT --> INLINE_PROS["✓ Webpack compatible<br/>✓ Browserify compatible<br/>✓ Node.js compatible"]
    INLINE_OUTPUT --> INLINE_CONS["✗ Poor scoping handling<br/>✗ May affect inner scopes"]
    
    VARIABLE_OUTPUT --> VARIABLE_PROS["✓ Proper scoping<br/>✓ Webpack compatible<br/>✓ Node.js compatible"]
    VARIABLE_OUTPUT --> VARIABLE_CONS["✗ Browserify incompatible<br/>✗ Less readable"]
```

**Sources:** [DOCS.md:36-81]()

## Complete Configuration Examples

### Basic Browserify Configuration

```json
{
  "type": "browserify",
  "knownPaths": {
    "1": "./index",
    "2": "number/index",
    "3": "uuid/index",
    "4": "uuid/v1",
    "5": "uuid/v4",
    "6": "uuid/lib/rng",
    "7": "uuid/lib/bytesToUuid"
  }
}
```

### Advanced Webpack Configuration

```json
{
  "type": "webpack",
  "entryPoint": 8,
  "knownPaths": {
    "8": "./index",
    "4": "./foo",
    "0": "uuid/index"
  },
  "replaceRequires": "variable"
}
```

**Sources:** [README.md:39-42](), [test_bundles/webpack-with-known-paths/debundle.config.json.bkp:1-9](), [test_bundles/webpack-replace-requires-variable/debundle.config.json.bkp:1-12]()

## Configuration-Driven Processing Flow

```mermaid
flowchart TD
    CONFIG_FILE["debundle.config.json"]
    
    CONFIG_FILE --> TYPE_CHECK{"type field"}
    TYPE_CHECK -->|webpack| WEBPACK_PARSER["webpackDecoder"]
    TYPE_CHECK -->|browserify| BROWSERIFY_PARSER["browserifyDecoder"]
    
    CONFIG_FILE --> ENTRY_POINT["entryPoint"]
    CONFIG_FILE --> KNOWN_PATHS["knownPaths"]
    CONFIG_FILE --> MODULE_AST["moduleAst"]
    CONFIG_FILE --> REPLACE_REQ["replaceRequires"]
    
    WEBPACK_PARSER --> MODULE_EXTRACTION["Module Extraction"]
    BROWSERIFY_PARSER --> MODULE_EXTRACTION
    
    MODULE_AST --> MODULE_EXTRACTION
    MODULE_EXTRACTION --> PATH_RESOLUTION["getModuleLocation"]
    
    KNOWN_PATHS --> PATH_RESOLUTION
    PATH_RESOLUTION --> TRANSFORM["transformRequires"]
    
    REPLACE_REQ --> TRANSFORM
    TRANSFORM --> OUTPUT["writeToDisk"]
    
    ENTRY_POINT --> MODULE_TREE["makeModuleTree"]
    MODULE_TREE --> PATH_RESOLUTION
```

**Sources:** [src/index.js](), [DOCS.md:1-82]()

## Path Resolution Behavior

The `knownPaths` configuration directly controls how module IDs are mapped to filesystem paths through the path resolution system:

| Path Pattern | Example | Output Location | Description |
|--------------|---------|-----------------|-------------|
| `./relative` | `"1": "./components/App"` | `dist/components/App.js` | Relative to output dir |
| `package/path` | `"2": "lodash/index"` | `dist/node_modules/lodash/index.js` | Node module |
| `package` | `"3": "uuid"` | `dist/node_modules/uuid/index.js` | Package root |

## Bundle-Specific Considerations

### Webpack Bundles
- **Always require** `entryPoint` specification
- Module IDs are typically numeric starting from 0
- Support both `inline` and `variable` require replacement strategies
- May require `moduleAst` for non-standard webpack configurations

### Browserify Bundles
- `entryPoint` can often be automatically detected
- Module IDs follow browserify's internal numbering
- Prefer `inline` require replacement for compatibility
- Lookup tables are extracted automatically

**Sources:** [DOCS.md:6-11](), [DOCS.md:77-81]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [README.md](README.md)
- [debundle_logo.png](debundle_logo.png)
- [src/index.js](src/index.js)

</details>



This document explains the overall system architecture of the debundle tool and how its major components work together to reverse-engineer JavaScript bundles back into individual source files. The architecture is designed as a configurable pipeline that can handle both webpack and browserify bundle formats.

For specific details about bundle format handling, see [Bundle Format Support](#3). For configuration options, see [Configuration Reference](#1.2).

## System Overview

The debundle tool implements a pipeline architecture that transforms bundled JavaScript code back into individual modules. The system consists of five main stages: configuration setup, bundle parsing, module extraction, AST transformation, and file output generation.

```mermaid
graph TD
    subgraph "Input Layer"
        CLI["CLI Interface<br/>src/index.js"]
        CONFIG["Configuration<br/>debundle.config.json"]
        BUNDLE["JavaScript Bundle<br/>(webpack/browserify)"]
    end
    
    subgraph "Processing Pipeline"
        PARSE["Bundle Parser<br/>acorn AST generation"]
        DECODE["Format Decoder<br/>webpack/browserify specific"]
        TRANSFORM["AST Transformer<br/>transformRequires"]
        RESOLVE["Path Resolver<br/>lookupTable"]
    end
    
    subgraph "Output Layer"
        WRITE["File Writer<br/>writeToDisk"]
        FILES["Output Files<br/>dist/ directory"]
    end
    
    CLI --> CONFIG
    CLI --> BUNDLE
    CONFIG --> PARSE
    BUNDLE --> PARSE
    PARSE --> DECODE
    DECODE --> TRANSFORM
    TRANSFORM --> RESOLVE
    RESOLVE --> WRITE
    WRITE --> FILES
    
    CONFIG -.-> DECODE
    CONFIG -.-> TRANSFORM
    CONFIG -.-> RESOLVE
```

Sources: [README.md:1-112](), [src/index.js:1-140]()

## Core Processing Pipeline

The main processing flow is orchestrated by `src/index.js` and follows a sequential pipeline pattern. Each stage takes the output of the previous stage and applies specific transformations.

### Pipeline Flow Diagram

```mermaid
flowchart LR
    A["Bundle File<br/>(.js)"] --> B["acorn.parse()<br/>Generate AST"]
    B --> C["moduleAst Traversal<br/>Extract module array"]
    C --> D{"Bundle Type<br/>Detection"}
    
    D -->|"config.type === 'webpack'"| E["webpackDecoder<br/>decoders/webpack"]
    D -->|"config.type === 'browserify'"| F["browserifyDecoder<br/>decoders/browserify"]
    
    E --> G["Normalized Modules<br/>Array of module objects"]
    F --> G
    
    G --> H["transformRequires<br/>ID to path conversion"]
    H --> I["lookupTable<br/>File path resolution"]
    I --> J["writeToDisk<br/>File system output"]
    
    K["config.knownPaths"] -.-> H
    K -.-> I
    L["config.entryPoint"] -.-> H
    L -.-> I
```

Sources: [src/index.js:55-140]()

### Processing Stages

| Stage | Function | Input | Output | Key Files |
|-------|----------|-------|--------|-----------|
| Parse | AST Generation | Bundle file | JavaScript AST | `acorn.parse()` |
| Extract | Module Discovery | AST + `moduleAst` path | Raw module array | `config.moduleAst` |
| Decode | Format Normalization | Raw modules + bundle type | Normalized modules | `decoders/webpack`, `decoders/browserify` |
| Transform | Require Rewriting | Modules + paths | Transformed AST | `transformRequires.js` |
| Resolve | Path Mapping | Transformed modules | File specifications | `lookupTable.js` |
| Write | File Output | File specs | Disk files | `writeToDisk.js` |

Sources: [src/index.js:94-140]()

## Component Architecture

The system is organized into specialized subsystems that handle different aspects of the debundling process.

### Major Subsystem Components

```mermaid
graph TB
    subgraph "Configuration System"
        CONFIG_FILE["debundle.config.json"]
        CONFIG_LOADER["JSON.parse + validation<br/>src/index.js:30-50"]
        CONFIG_DEFAULTS["Default AST paths<br/>src/index.js:38-47"]
    end
    
    subgraph "Bundle Processing Core"
        AST_PARSER["acorn parser<br/>src/index.js:58"]
        MODULE_EXTRACTOR["moduleAst traversal<br/>src/index.js:75-87"]
        WEBPACK_DECODER["decoders/webpack"]
        BROWSERIFY_DECODER["decoders/browserify"]
    end
    
    subgraph "Transformation Engine"
        REQUIRE_TRANSFORMER["transformRequires"]
        PATH_RESOLVER["lookupTable resolver"]
        AST_GENERATOR["Code generation"]
    end
    
    subgraph "I/O System"
        FILE_WRITER["writeToDisk"]
        DISK_OUTPUT["File system"]
    end
    
    CONFIG_FILE --> CONFIG_LOADER
    CONFIG_LOADER --> CONFIG_DEFAULTS
    CONFIG_DEFAULTS --> MODULE_EXTRACTOR
    CONFIG_DEFAULTS --> WEBPACK_DECODER
    CONFIG_DEFAULTS --> BROWSERIFY_DECODER
    
    AST_PARSER --> MODULE_EXTRACTOR
    MODULE_EXTRACTOR --> WEBPACK_DECODER
    MODULE_EXTRACTOR --> BROWSERIFY_DECODER
    
    WEBPACK_DECODER --> REQUIRE_TRANSFORMER
    BROWSERIFY_DECODER --> REQUIRE_TRANSFORMER
    REQUIRE_TRANSFORMER --> PATH_RESOLVER
    PATH_RESOLVER --> FILE_WRITER
    FILE_WRITER --> DISK_OUTPUT
```

Sources: [src/index.js:30-140]()

## Configuration-Driven Architecture

The system's behavior is heavily controlled by the `debundle.config.json` configuration file, which determines parsing strategies, path mappings, and transformation modes.

### Configuration Flow

```mermaid
graph TD
    A["debundle.config.json"] --> B["Configuration Validation<br/>src/index.js:32-36"]
    
    B --> C["type: webpack|browserify"]
    B --> D["entryPoint: module ID"]
    B --> E["knownPaths: ID→path mapping"]
    B --> F["moduleAst: AST traversal path"]
    B --> G["replaceRequires: transformation mode"]
    
    C --> H["Decoder Selection<br/>src/index.js:97-105"]
    D --> I["Entry Point Detection<br/>src/index.js:61-68"]
    E --> J["convertToIntegerKey<br/>src/index.js:33"]
    F --> K["AST Path Defaults<br/>src/index.js:38-47"]
    G --> L["Transform Strategy<br/>src/index.js:49"]
    
    H --> M["Bundle Processing Pipeline"]
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [src/index.js:30-50](), [DOCS.md:1-82]()

### Configuration Impact on Processing

| Config Key | Default Behavior | Impact on Pipeline |
|------------|------------------|-------------------|
| `type` | Required | Selects `webpackDecoder` vs `browserifyDecoder` |
| `entryPoint` | Auto-detect for browserify | Sets root module for path resolution |
| `knownPaths` | Required | Maps module IDs to output file paths |
| `moduleAst` | Format-specific defaults | Controls AST traversal to find modules |
| `replaceRequires` | `"inline"` | Determines require statement transformation |

Sources: [src/index.js:38-49](), [DOCS.md:6-82]()

## Data Flow Architecture

The system processes data through a series of transformations, with each stage modifying the representation of the bundled code.

### Data Transformation Pipeline

```mermaid
flowchart TD
    A["Raw Bundle String"] --> B["JavaScript AST<br/>(acorn parser)"]
    B --> C["Module Array Location<br/>(moduleAst traversal)"]
    C --> D["Raw Module Objects<br/>(format-specific structure)"]
    
    D --> E{"Bundle Format"}
    E -->|webpack| F["webpack module array"]
    E -->|browserify| G["browserify module object"]
    
    F --> H["Normalized Module Array<br/>{id, code, lookup}"]
    G --> H
    
    H --> I["Transformed Modules<br/>(require statements updated)"]
    I --> J["File Specifications<br/>{path, content}"]
    J --> K["Disk Files<br/>(.js files in dist/)"]
    
    L["config.knownPaths<br/>(ID→path mapping)"] -.-> I
    L -.-> J
    M["config.entryPoint<br/>(root module ID)"] -.-> I  
    M -.-> J
```

Sources: [src/index.js:75-140]()

### Module Data Structure Evolution

The module representation evolves through the pipeline:

1. **Raw Bundle**: Single JavaScript file with embedded modules
2. **AST Form**: Parsed abstract syntax tree structure  
3. **Module Array**: Extracted array/object of individual modules
4. **Normalized Modules**: Standardized `{id, code, lookup}` format
5. **Transformed Modules**: Modules with rewritten require statements
6. **File Specs**: `{path, content}` objects ready for disk writing
7. **Output Files**: Individual `.js` files in the output directory

Sources: [src/index.js:94-140]()

---

# Page: Bundle Parsing System

# Bundle Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoders/browserify.js](src/decoders/browserify.js)
- [src/decoders/webpack.js](src/decoders/webpack.js)
- [src/index.js](src/index.js)

</details>



## Purpose and Scope

The Bundle Parsing System is responsible for reading JavaScript bundle files, parsing them into Abstract Syntax Trees (ASTs), and extracting embedded module information. This system handles the initial phase of the debundling pipeline, converting bundled JavaScript code into a normalized module representation that can be further processed by the transformation engine.

For information about how the extracted modules are transformed and written to disk, see [Module Transformation Engine](#2.2) and [Output Generation](#2.4). For details on supported bundle formats, see [Bundle Format Support](#3).

## System Architecture

The parsing system follows a multi-stage pipeline that transforms raw bundle files into normalized module data structures:

**Bundle Parsing Pipeline**
```mermaid
graph LR
    A["Bundle File"] --> B["acorn.parse()"]
    B --> C["AST Navigation"]
    C --> D["Format Detection"]
    D --> E{"Bundle Type?"}
    E -->|webpack| F["webpackDecoder"]
    E -->|browserify| G["browserifyDecoder"]
    F --> H["Normalized Modules"]
    G --> H
```

Sources: [src/index.js:55-105]()

## AST Navigation System

The system uses a configurable navigation path to locate embedded modules within the bundle's AST structure. The `moduleAst` configuration parameter defines a sequence of property accesses to traverse from the root AST to the module container.

**AST Traversal Process**
```mermaid
graph TD
    A["Bundle AST Root"] --> B["moduleAst Path"]
    B --> C["ast.body[0]"]
    C --> D["expression"]
    D --> E["arguments[0]"]
    E --> F["Module Container"]
    F --> G{"Container Type?"}
    G -->|ArrayExpression| H["Webpack Modules"]
    G -->|ObjectExpression| I["Browserify Modules"]
```

The navigation algorithm iteratively applies each operation in the `moduleAst` array to traverse the AST:

| Bundle Type | Default Path | Target Structure |
|-------------|--------------|------------------|
| webpack | `["body", 0, "expression", "arguments", 0]` | ArrayExpression |
| browserify | `["body", 0, "expression", "arguments", 0]` | ObjectExpression |

Sources: [src/index.js:75-87](), [src/index.js:38-47]()

## Bundle Format Detection and Decoder Selection

The system supports two primary bundle formats, each requiring different parsing strategies:

**Decoder Architecture**
```mermaid
graph TB
    A["config.type"] --> B{"Bundle Format?"}
    B -->|webpack| C["webpackDecoder"]
    B -->|browserify| D["browserifyDecoder"]
    
    C --> E["ArrayExpression Processing"]
    E --> F["Extract module.id, module.code"]
    
    D --> G["ObjectExpression Processing"]  
    G --> H["Extract module.id, module.code, module.lookup"]
    
    F --> I["Normalized Module Array"]
    H --> I
```

### Webpack Decoder

The `webpackDecoder` processes webpack bundles where modules are stored as an array of functions:

```mermaid
graph LR
    A["moduleArrayAST"] --> B["ArrayExpression.elements"]
    B --> C["map((moduleDescriptor, id))"]
    C --> D["{ id, code: moduleDescriptor }"]
    D --> E["filter(i => i.code)"]
```

Sources: [src/decoders/webpack.js:16-28]()

### Browserify Decoder

The `browserifyDecoder` handles browserify bundles where modules are stored as object properties with lookup tables:

```mermaid
graph LR
    A["moduleArrayAST"] --> B["ObjectExpression.properties"]
    B --> C["map(moduleDescriptor)"]
    C --> D["Extract moduleDescriptor.key.value"]
    D --> E["Extract moduleDescriptor.value.elements[0]"]
    E --> F["Extract moduleDescriptor.value.elements[1]"]
    F --> G["Build lookupTable"]
    G --> H["{ id, code, lookup }"]
```

Sources: [src/decoders/browserify.js:22-110]()

## Module Data Structures

The parsing system normalizes modules from different bundle formats into consistent data structures:

### Webpack Module Structure
```javascript
{
  id: number,           // Array index
  code: ASTNode        // Function AST containing module code
}
```

### Browserify Module Structure  
```javascript
{
  id: number,          // Module identifier from object key
  code: ASTNode,       // Function AST containing module code
  lookup: Object       // Mapping of module names to IDs
}
```

## Entry Point Discovery

For browserify bundles, the system can automatically discover the entry point by examining the bundle structure:

**Entry Point Detection**
```mermaid
graph LR
    A["config.type === 'browserify'"] --> B["!config.entryPoint"]
    B --> C["ast.body[0].expression"]
    C --> D["arguments[2].elements[0].value"]
    D --> E["Auto-discovered Entry Point"]
```

Sources: [src/index.js:61-64]()

## Error Handling

The parsing system includes comprehensive error handling for common failure scenarios:

| Error Condition | Detection Point | Error Message |
|----------------|-----------------|---------------|
| Invalid moduleAst path | AST navigation | "Locating the module AST failed" |
| Wrong container type (webpack) | webpackDecoder | "didn't have an array for it's first parameter" |
| Wrong container type (browserify) | browserifyDecoder | "didn't have an object for it's first parameter" |
| Missing entry point | Configuration validation | "config.entryPoint is a required parameter" |

Sources: [src/index.js:80-81](), [src/decoders/webpack.js:18-20](), [src/decoders/browserify.js:24-26]()

## Integration Points

The Bundle Parsing System integrates with other components through well-defined interfaces:

- **Input**: Bundle file path, configuration (`type`, `moduleAst`, `entryPoint`)
- **Output**: Normalized module array with `id`, `code`, and optional `lookup` properties
- **Next Stage**: Module array passed to `transformRequires()` for AST transformation

Sources: [src/index.js:94-105](), [src/index.js:115-116]()

---

# Page: Module Transformation Engine

# Module Transformation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/transformRequires.js](src/transformRequires.js)
- [src/transformRequires.spec.js](src/transformRequires.spec.js)

</details>



The Module Transformation Engine is the core AST transformation system that converts bundled modules back into individual, standalone JavaScript files. This system performs the critical task of transforming numeric module references (e.g., `require(42)`) into proper file path references (e.g., `require('./utils/helper.js')`), while also handling minified variable names and different bundling formats.

For information about how modules are initially parsed from bundles, see [Bundle Parsing System](#2.1). For details on how output file paths are determined, see [Path Resolution System](#2.3).

## Core Transformation Process

The transformation engine operates through the `transformRequires` function, which processes an array of modules and transforms their AST representations to convert bundled code back to standard Node.js module format.

### Transformation Pipeline

```mermaid
flowchart TD
    INPUT["modules[]<br/>{id, code (AST), lookup}"] --> VALIDATE["validateModuleStructure()"]
    VALIDATE --> PARAMS["extractFunctionParams()"]
    PARAMS --> REQUIRE["identifyRequireFunction()"]
    PARAMS --> MODULE["identifyModuleParam()"]
    PARAMS --> EXPORTS["identifyExportsParam()"]
    
    REQUIRE --> TRANSFORM["transformRequireCalls()"]
    TRANSFORM --> PATHRES["resolveModulePaths()"]
    PATHRES --> REPLACE["replaceASTNodes()"]
    
    MODULE --> MODTRANS["transformModuleRefs()"]
    EXPORTS --> EXPTRANS["transformExportsRefs()"]
    
    REPLACE --> ALIAS{"replaceRequires mode?"}
    MODTRANS --> ALIAS
    EXPTRANS --> ALIAS
    
    ALIAS -->|"inline"| INLINE["directReplacement()"]
    ALIAS -->|"variable"| VARIABLE["prependAliases()"]
    
    INLINE --> OUTPUT["transformedModules[]"]
    VARIABLE --> OUTPUT
```

*Sources: [src/transformRequires.js:17-26](), [src/transformRequires.js:27-204]()*

## AST Transformation Mechanics

The engine operates on Abstract Syntax Trees (ASTs) representing function closures that wrap each bundled module. Each module follows the pattern:

```javascript
function(module, exports, require) { /* module code */ }
```

### Function Parameter Identification

The system identifies closure parameters differently based on bundle type:

| Bundle Type | module | exports | require |
|-------------|---------|---------|---------|
| webpack     | param[0] | param[1] | param[2] |
| browserify  | param[1] | param[2] | param[0] |

### Require Call Transformation

```mermaid
graph TD
    CALL["CallExpression Node"] --> CHECK{"node.arguments[0].type?"}
    CHECK -->|"Literal"| NUMERIC["Numeric Module ID"]
    CHECK -->|"Identifier"| VARIABLE["Variable Reference"]
    CHECK -->|"Empty"| BARE["Bare require()"]
    
    NUMERIC --> LOOKUP["findModuleById()"]
    LOOKUP --> FOUND{"Module found?"}
    FOUND -->|"Yes"| PATHCALC["calculateRelativePath()"]
    FOUND -->|"No"| WARN["console.warn()"]
    
    PATHCALC --> NODEMOD{"node_modules path?"}
    NODEMOD -->|"Yes"| STRIP["stripNodeModulesPrefix()"]
    NODEMOD -->|"No"| RELATIVE["ensureRelativePrefix()"]
    
    STRIP --> NEWAST["generateNewCallExpression()"]
    RELATIVE --> NEWAST
    VARIABLE --> PASSTHROUGH["preserveOriginalCall()"]
    BARE --> EMPTY["generateEmptyCall()"]
    WARN --> PASSTHROUGH
    
    NEWAST --> FINAL["Updated AST Node"]
    PASSTHROUGH --> FINAL
    EMPTY --> FINAL
```

*Sources: [src/transformRequires.js:44-130](), [src/transformRequires.js:64-105]()*

## Path Resolution Logic

The transformation engine calculates relative paths between modules using Node.js path utilities and the `getModuleLocation` helper function.

### Path Calculation Process

```mermaid
flowchart LR
    CURRENT["currentModule.id"] --> CURRLOC["getModuleLocation()"]
    TARGET["targetModule.id"] --> TARGLOC["getModuleLocation()"]
    
    CURRLOC --> CURRDIR["path.dirname()"]
    TARGLOC --> TARGPATH["targetPath"]
    
    CURRDIR --> RELATIVE["path.relative()"]
    TARGPATH --> RELATIVE
    
    RELATIVE --> NODECHECK{"contains 'node_modules/'?"}
    NODECHECK -->|"Yes"| EXTRACT["extractPackagePath()"]
    NODECHECK -->|"No"| DOTCHECK{"starts with '.'?"}
    
    EXTRACT --> PACKAGE["packageName/subpath"]
    DOTCHECK -->|"Yes"| KEEP["keepAsIs"]
    DOTCHECK -->|"No"| PREFIX["addDotSlash()"]
    
    PACKAGE --> FINAL["finalPath"]
    KEEP --> FINAL
    PREFIX --> FINAL
```

*Sources: [src/transformRequires.js:77-90](), [src/transformRequires.js:84-90]()*

## Minification Handling

The engine handles minified bundles where variable names like `require`, `module`, and `exports` have been mangled to shorter identifiers.

### Variable Transformation Strategies

The `replaceRequires` parameter controls how minified variables are handled:

#### Inline Replacement (`replaceRequires: "inline"`)
- Directly replaces all occurrences of mangled identifiers with standard names
- Uses the `replace` function from `extern/replace-method`
- Most common and straightforward approach

#### Variable Aliasing (`replaceRequires: "variable"`)
- Prepends alias declarations at the top of module closures
- Preserves original minified names in the code
- Adds statements like `const n = require;`

```mermaid
graph TD
    MANGLED["mangledIdentifier"] --> MODE{"replaceRequires mode?"}
    MODE -->|"inline"| INLINE["replace(mod.code)()"]
    MODE -->|"variable"| ALIAS["buildVariableAssignment()"]
    
    INLINE --> DIRECT["node.name = 'require'"]
    ALIAS --> PREPEND["mod.code.body.body.unshift()"]
    
    DIRECT --> FINAL["Updated AST"]
    PREPEND --> FINAL
```

*Sources: [src/transformRequires.js:134-197](), [src/transformRequires.js:206-218]()*

## Configuration Interface

The `transformRequires` function accepts several parameters that control its behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `modules` | Array | required | Array of module objects with `id`, `code`, `lookup` |
| `knownPaths` | Object | `{}` | Mapping of module IDs to file paths |
| `entryPointModuleId` | Number | required | ID of the main entry module |
| `type` | String | `"browserify"` | Bundle type: "webpack" or "browserify" |
| `replaceRequires` | String | `"inline"` | Transformation mode: "inline" or "variable" |

### Module Object Structure

Each module in the input array follows this structure:

```javascript
{
  id: Number,           // Unique module identifier
  code: ASTNode,        // Function AST representing the module
  lookup: Object        // Optional path-to-ID mapping for dependencies
}
```

*Sources: [src/transformRequires.js:17-26](), [src/transformRequires.js:12-16]()*

## Error Handling and Validation

The engine includes several validation and error handling mechanisms:

### Module Structure Validation
- Ensures each module has a function at its root (`FunctionDeclaration` or `FunctionExpression`)
- Warns when modules don't conform to expected structure
- Continues processing despite warnings

### Missing Module Handling
- Warns when a required module cannot be found
- Preserves original require calls for missing modules
- Prevents crashes due to incomplete module graphs

*Sources: [src/transformRequires.js:30-34](), [src/transformRequires.js:70-74]()*

## Integration Points

The Module Transformation Engine integrates with several other system components:

- **Bundle Parsers**: Receives parsed module arrays from webpack/browserify decoders
- **Path Resolution**: Uses `getModuleLocation` utility for file path calculations
- **AST Manipulation**: Leverages `extern/replace-method` for AST node replacement
- **Output Generation**: Provides transformed modules to the disk writer

*Sources: [src/transformRequires.js:1-3](), [src/transformRequires.js:220]()*

---

# Page: Path Resolution System

# Path Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extern/replace-method/index.js](src/extern/replace-method/index.js)
- [src/lookupTable.js](src/lookupTable.js)
- [src/utils/getModuleLocation.js](src/utils/getModuleLocation.js)
- [src/utils/getModulePath.js](src/utils/getModulePath.js)

</details>



The Path Resolution System is responsible for converting bundled module identifiers into meaningful file system paths during the debundling process. This system reconstructs the original directory structure and module relationships from the flattened bundle format, enabling the output of individual files that maintain their intended import/require relationships.

For information about how these resolved paths are used to write files to disk, see [Output Generation](#2.4). For details on how module transformations are applied before path resolution, see [Module Transformation Engine](#2.2).

## Core Components

The path resolution system consists of three primary components that work together to map module IDs to file paths:

```mermaid
graph TD
    A[Module Array] --> B["makeModuleTree()"]
    B --> C["Module Dependency Tree"]
    C --> D["getAllPathsToModule()"]
    D --> E["Path Candidates"]
    E --> F["getModuleLocation()"]
    F --> G["Final File Path"]
    
    H["knownPaths config"] --> F
    I["lookup tables"] --> D
    J["pathPrefix config"] --> F
```

**Module Tree Construction and Path Discovery**

Sources: [src/utils/getModulePath.js:1-139]()

### Module Tree Builder

The `makeModuleTree()` function constructs a hierarchical representation of module dependencies from the flat module array extracted during bundle parsing.

```mermaid
graph TD
    A["makeModuleTree(modules, moduleId)"] --> B["Find entry module"]
    B --> C["Create Arboreal tree node"]
    C --> D["Process module.lookup"]
    D --> E["For each dependency"]
    E --> F["appendChild(childModule)"]
    F --> G["Recursive call for child"]
    G --> H["Complete dependency tree"]
    
    I["MAX_RECURSION_DEPTH = 100"] --> G
    J["Circular reference detection"] --> G
```

**Tree Construction Process**

The tree building process handles several edge cases:

| Scenario | Handling |
|----------|----------|
| Missing modules | Throws error with module ID |
| Circular dependencies | Limited by `MAX_RECURSION_DEPTH` |
| Deep nesting | Recursion depth tracking |
| Lookup table format | `mod.lookup` object iteration |

Sources: [src/utils/getModulePath.js:5-31]()

### Path Discovery Engine

The `getAllPathsToModule()` function traverses the dependency tree to find all possible import paths that lead to a target module.

```mermaid
graph TD
    A["getAllPathsToModule(tree, moduleId)"] --> B["Initialize stack with root"]
    B --> C["Traverse tree children"]
    C --> D{"Is target module?"}
    D -->|Yes| E["Add to completeEvents"]
    D -->|No| F{"Has children?"}
    F -->|Yes| G["Recursive traversal"]
    F -->|No| H["Add to incompleteEvents"]
    G --> I["Merge results"]
    I --> J["Return complete/incomplete paths"]
    
    K["Circular import detection"] --> C
    L["knownPaths lookup"] --> B
    M["Stack duplication check"] --> C
```

**Path Stack Structure**

Each path is represented as a stack of objects containing:
- `id`: The module identifier
- `path`: The require string (from `knownPaths` or reversed lookup table)

Sources: [src/utils/getModulePath.js:57-108]()

## File Path Resolution

The main path resolution logic combines tree traversal results with configuration to produce final file system paths.

### Module Location Calculator

The `getModuleLocation()` function is the primary entry point that coordinates all path resolution logic:

```mermaid
graph TD
    A["getModuleLocation(modules, mod, knownPaths)"] --> B["Build module tree"]
    B --> C{"Module has lookup table?"}
    C -->|Yes| D["Reconstruct require path"]
    C -->|No| E{"Known path exists?"}
    E -->|Yes| F["Use known path"]
    E -->|No| G["Use module ID as fallback"]
    
    D --> H["getAllPathsToModule()"]
    H --> I["Process require paths"]
    F --> I
    G --> I
    
    I --> J["Handle node_modules detection"]
    J --> K["Build final file path"]
    K --> L["Validate path prefix"]
    L --> M["Return resolved path"]
```

**Path Resolution Strategies**

| Priority | Strategy | Source | Example |
|----------|----------|---------|---------|
| 1 | Lookup table reconstruction | `mod.lookup` | `./foo` → `dist/foo.js` |
| 2 | Known paths mapping | `knownPaths[mod.id]` | ID 5 → `./utils/helper.js` |
| 3 | Module ID fallback | `mod.id` | ID 42 → `dist/42.js` |

Sources: [src/utils/getModuleLocation.js:5-102]()

### Node Modules Path Handling

The system includes sophisticated logic for reconstructing `node_modules` directory structures:

```mermaid
graph TD
    A["Require path processing"] --> B{"Path starts with '.'?"}
    B -->|No| C["Set as rootNodeModule"]
    B -->|Yes| D{"Is last item in path?"}
    D -->|Yes| E["Include as filename"]
    D -->|No| F["Include as directory only"]
    
    C --> G["Reset path accumulator"]
    E --> H["Add to path array"]
    F --> H
    H --> I["Join path components"]
    I --> J{"Has rootNodeModule?"}
    J -->|Yes| K["Prepend node_modules/rootNodeModule/"]
    J -->|No| L["Use relative path"]
    
    M["appendTrailingIndexFilesToNodeModules"] --> K
```

**Path Transformation Examples**

The comments in [src/utils/getModuleLocation.js:43-49]() provide these transformation examples:

- `['./foo']` → `'./foo'`
- `['../foo']` → `'../foo'`
- `['uuid', './foo']` → `'node_modules/uuid/foo'`
- `['uuid', './foo', './bar']` → `'node_modules/uuid/bar'`
- `['abc', './foo', 'uuid', './bar']` → `'node_modules/uuid/bar'`

Sources: [src/utils/getModuleLocation.js:50-86]()

## Lookup Table Integration

The lookup table resolver provides a high-level interface that coordinates the entire path resolution process for batch module processing.

### Batch Resolution Process

```mermaid
graph TD
    A["lookupTableResolver(modules, knownPaths)"] --> B["For each module"]
    B --> C["getModuleLocation(modules, module)"]
    C --> D["Apply pathPrefix"]
    D --> E["Set appendTrailingIndexFilesToNodeModules"]
    E --> F["Return {filePath, code}"]
    F --> G["Collect all results"]
    G --> H["Return resolved modules array"]
    
    I["entryPointModuleId"] --> C
    J["pathPrefix='dist/'"] --> D
    K["type='browserify'"] --> A
```

**Resolution Configuration**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `pathPrefix` | Output directory base | `'dist/'` |
| `appendTrailingIndexFilesToNodeModules` | Add index files to packages | `true` |
| `entryPointModuleId` | Tree root module | From config |
| `type` | Bundle format hint | `'browserify'` |

Sources: [src/lookupTable.js:1-21]()

## Error Handling and Edge Cases

### Path Validation

The system includes validation to prevent invalid path resolution:

```mermaid
graph TD
    A["Generated filePath"] --> B{"Starts with pathPrefix?"}
    B -->|No| C["Path escaped output directory"]
    B -->|Yes| D["Valid path"]
    
    C --> E["Throw Error: Need explicit path"]
    E --> F["Log module hierarchy for debugging"]
    D --> G["Return resolved path"]
    
    H["Path with '../' sequences"] --> B
    I["Relative imports breaking out"] --> B
```

**Common Error Scenarios**

- Modules with complex relative imports that escape the output directory
- Missing entries in `knownPaths` for critical modules
- Circular dependencies causing incomplete path resolution
- Modules without lookup tables requiring manual path specification

Sources: [src/utils/getModuleLocation.js:92-99]()

### Circular Dependency Handling

The tree traversal includes protection against infinite recursion:

- **Depth limiting**: `MAX_RECURSION_DEPTH = 100` prevents runaway recursion
- **Duplicate detection**: Stack analysis identifies previously visited modules
- **Incomplete marking**: Circular paths are marked as incomplete rather than causing errors

Sources: [src/utils/getModulePath.js:14-17](), [src/utils/getModulePath.js:78-83]()

## Integration Points

The Path Resolution System interfaces with other components through well-defined contracts:

- **Input**: Module arrays from [Bundle Parsing System](#2.1)
- **Configuration**: `knownPaths` and `entryPoint` from [Configuration Reference](#1.2)
- **Output**: File path specifications for [Output Generation](#2.4)
- **AST Integration**: Works with transformed modules from [Module Transformation Engine](#2.2)

Sources: [src/utils/getModuleLocation.js:1-2](), [src/lookupTable.js:1]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/testHelpers.js](src/testHelpers.js)
- [src/writeToDisk.js](src/writeToDisk.js)
- [src/writeToDisk.spec.js](src/writeToDisk.spec.js)

</details>



This document covers the final stage of the debundling pipeline where transformed modules are written to the file system as individual JavaScript files. The output generation system handles AST-to-code conversion, directory structure creation, and proper module export formatting.

For information about how modules are transformed before output, see [Module Transformation Engine](#2.2). For details on path resolution that determines output file locations, see [Path Resolution System](#2.3).

## Overview

The output generation system takes an array of file specifications containing file paths and AST code, then writes them to disk as properly formatted JavaScript files. The system is implemented primarily in the `writeToDisk` function, which coordinates AST conversion, directory creation, and file writing operations.

## Output Pipeline Data Flow

```mermaid
flowchart TD
    A[Transformed_Modules] --> B["writeToDisk()"]
    B --> C{AST_Type_Check}
    
    C -->|BlockStatement| D["Unwrap_Function"]
    C -->|Program| E["Direct_Processing"]
    C -->|Other| F["Wrap_Module_Exports"]
    
    D --> G["escodegen.generate()"]
    E --> G
    F --> G
    
    G --> H["JavaScript_Code_String"]
    H --> I{Directory_Exists}
    
    I -->|Yes| J["writeFile()"]
    I -->|No| K["mkdirp()"]
    
    K --> L["Create_Directory"]
    L --> J
    
    J --> M["Write_to_Filesystem"]
    M --> N["Output_Files"]
```

Sources: [src/writeToDisk.js:53-90]()

## File Specification Structure

The output system processes file objects with the following structure:

| Property | Type | Description |
|----------|------|-------------|
| `filePath` | String | Target file path without `.js` extension |
| `code` | AST Object | JavaScript AST representing module code |

The system automatically appends `.js` extensions to all output files during the writing process.

## AST Processing and Code Generation

### Function Unwrapping

The system handles modules that were originally wrapped in functions during the bundling process. When a module's AST has a `BlockStatement` body type, it unwraps the function by promoting the block's contents to a `Program` node:

```mermaid
graph LR
    A["FunctionExpression"] --> B["BlockStatement_Body"]
    B --> C["AST_Transformation"]
    C --> D["Program_Node"]
    D --> E["JavaScript_Code"]
```

Sources: [src/writeToDisk.js:59-62]()

### Module Export Wrapping

Non-`Program` AST nodes are automatically wrapped with `module.exports = ` assignment statements using the `defaultExportData` function. This ensures proper CommonJS module export formatting for debundled modules.

Sources: [src/writeToDisk.js:7-46](), [src/writeToDisk.js:66]()

### Code Generation Process

The system uses `escodegen` to convert AST nodes to JavaScript code with specific formatting options:

```mermaid
flowchart LR
    A["AST_Node"] --> B["escodegen.generate()"]
    B --> C["Format_Options"]
    C --> D["JavaScript_String"]
    
    E["Indent_Style"] --> C
    F["Two_Space_Indentation"] --> C
```

Sources: [src/writeToDisk.js:65-68]()

## Directory Management

The output system automatically creates necessary directory structures using the `mkdirp` library. The process follows this logic:

1. Extract directory path from file path using `path.dirname()`
2. Check if directory exists with `fs.existsSync()`
3. If directory doesn't exist, create it recursively
4. Write file after directory creation is complete

```mermaid
graph TD
    A["File_Path"] --> B["path.dirname()"]
    B --> C["Directory_Path"]
    C --> D{Directory_Exists}
    
    D -->|Yes| E["Write_File_Directly"]
    D -->|No| F["mkdirp()"]
    
    F --> G["Recursive_Directory_Creation"]
    G --> H["Directory_Created"]
    H --> E
    
    E --> I["Output_File"]
```

Sources: [src/writeToDisk.js:55](), [src/writeToDisk.js:73-86]()

## File Writing Operations

The `writeFile` helper function handles the actual file system write operations with logging:

| Operation | Implementation |
|-----------|----------------|
| Path normalization | `path.normalize(filePath)` |
| File extension | Automatic `.js` appending |
| Write operation | `fs.writeFileSync()` |
| Logging | Console output for each file |

Sources: [src/writeToDisk.js:48-51](), [src/writeToDisk.js:74](), [src/writeToDisk.js:82]()

## Error Handling

The system includes error handling for AST parsing failures during code generation. When `escodegen.generate()` fails, it throws a descriptive error message including the problematic file path:

```javascript
throw new Error(`* Couldn't parse ast to file for ${filePath}: ${e}`);
```

Sources: [src/writeToDisk.js:69-71]()

## Promise-Based Execution

The `writeToDisk` function returns a Promise that resolves when all files have been successfully written. It uses `Promise.all()` to handle multiple file operations concurrently:

```mermaid
graph LR
    A["Array_of_Files"] --> B["Promise.all()"]
    B --> C["Concurrent_Processing"]
    C --> D["All_Files_Written"]
    D --> E["Promise_Resolved"]
```

Sources: [src/writeToDisk.js:54](), [src/writeToDisk.js:87]()

## Testing Infrastructure

The output generation system is tested using a mock filesystem provided by the `mock-fs` library. Tests validate:

- Basic file writing functionality
- Nested directory creation
- Proper file content generation
- AST-to-code conversion accuracy

Sources: [src/writeToDisk.spec.js:9-53]()

---

# Page: Bundle Format Support

# Bundle Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoders/browserify.js](src/decoders/browserify.js)
- [src/decoders/webpack.js](src/decoders/webpack.js)

</details>



This document provides an overview of the bundle formats supported by the debundle tool and explains how each format is detected and processed. The debundle tool currently supports two major JavaScript bundling formats: Webpack and Browserify. Each format has distinct structural characteristics that require specialized parsing and transformation logic.

For detailed processing specifics of each format, see [Webpack Bundle Processing](#3.1) and [Browserify Bundle Processing](#3.2). For information about the overall system architecture, see [Architecture](#2).

## Supported Bundle Formats

The debundle tool implements a decoder-based architecture where each supported bundle format has its own specialized decoder module. The system currently supports:

| Format | Decoder Module | Entry Point Function | Primary Characteristics |
|--------|---------------|---------------------|-------------------------|
| Webpack | `src/decoders/webpack.js` | `webpackDecoder` | Array-based module storage, numeric IDs |
| Browserify | `src/decoders/browserify.js` | `browserifyDecoder` | Object-based module storage, lookup tables |

## Bundle Format Detection Architecture

The following diagram shows how the debundle tool's decoder system determines which format-specific decoder to use:

```mermaid
flowchart TD
    A["Bundle Input"] --> B["AST Parsing"]
    B --> C["Structure Analysis"]
    C --> D{"Bundle Format Detection"}
    
    D -->|"ArrayExpression"| E["webpackDecoder"]
    D -->|"ObjectExpression"| F["browserifyDecoder"]
    
    E --> G["Webpack Module Array"]
    F --> H["Browserify Module Object"]
    
    G --> I["Module Processing Pipeline"]
    H --> I
    
    I --> J["Debundled Output"]
```

Sources: [src/decoders/webpack.js:16-28](), [src/decoders/browserify.js:22-26]()

## Bundle Structure Comparison

The fundamental difference between supported bundle formats lies in their module organization structure:

```mermaid
graph TB
    subgraph "Webpack Bundle Structure"
        WB["IIFE Function Call"] --> WA["ArrayExpression"]
        WA --> WM1["Module[0]: FunctionExpression"]
        WA --> WM2["Module[1]: FunctionExpression"]
        WA --> WM3["Module[n]: FunctionExpression"]
        
        WM1 --> WC1["__webpack_require__(id)"]
        WM2 --> WC2["__webpack_require__(id)"]
    end
    
    subgraph "Browserify Bundle Structure"
        BB["IIFE Function Call"] --> BA["ObjectExpression"]
        BA --> BM1["ModuleID: ArrayExpression"]
        BA --> BM2["ModuleID: ArrayExpression"]
        BA --> BM3["ModuleID: ArrayExpression"]
        
        BM1 --> BC1["[FunctionExpression, LookupTable]"]
        BM2 --> BC2["[FunctionExpression, LookupTable]"]
        
        BC1 --> BL1["require(path)"]
        BC2 --> BL2["require(path)"]
    end
```

Sources: [src/decoders/webpack.js:4-15](), [src/decoders/browserify.js:3-21]()

## Decoder Function Interfaces

Each decoder implements a consistent interface while handling format-specific parsing requirements:

### Webpack Decoder Interface

The `webpackDecoder` function processes webpack bundles by extracting modules from an array structure:

- **Input**: `moduleArrayAST` (ArrayExpression), `knownPaths` (object)
- **Output**: Array of module objects with `id` and `code` properties
- **Validation**: Ensures input is ArrayExpression type
- **Processing**: Maps array elements to module descriptors with sequential IDs

### Browserify Decoder Interface  

The `browserifyDecoder` function processes browserify bundles by extracting modules from an object structure:

- **Input**: `moduleArrayAST` (ObjectExpression) 
- **Output**: Array of module objects with `id`, `code`, and `lookup` properties
- **Validation**: Ensures input is ObjectExpression type
- **Processing**: Extracts module functions and lookup tables from nested arrays

Sources: [src/decoders/webpack.js:16-28](), [src/decoders/browserify.js:22-61]()

## Module Extraction Process

The following diagram illustrates how each decoder extracts individual modules from their respective bundle formats:

```mermaid
sequenceDiagram
    participant BP as "Bundle Parser"
    participant WD as "webpackDecoder" 
    participant BD as "browserifyDecoder"
    participant MT as "Module Tree"
    
    BP->>WD: moduleArrayAST (Array)
    WD->>WD: Validate ArrayExpression
    WD->>WD: Map elements to modules
    WD->>MT: [{id, code}, ...]
    
    BP->>BD: moduleArrayAST (Object)  
    BD->>BD: Validate ObjectExpression
    BD->>BD: Extract properties
    BD->>BD: Process [function, lookup] pairs
    BD->>BD: Transform require calls
    BD->>MT: [{id, code, lookup}, ...]
```

Sources: [src/decoders/webpack.js:22-27](), [src/decoders/browserify.js:29-109]()

## Require Call Transformation

A critical difference between the formats is how they handle module dependencies:

- **Webpack**: Uses numeric IDs in `__webpack_require__(id)` calls that reference array indices
- **Browserify**: Uses string paths in `require(path)` calls with lookup tables for resolution

The Browserify decoder performs inline transformation of require calls during the extraction process, while Webpack require transformation happens in a separate pipeline stage.

Sources: [src/decoders/webpack.js:30-33](), [src/decoders/browserify.js:68-102]()

## Limitations and Constraints

Both decoders have specific structural expectations:

1. **Webpack bundles** must have an ArrayExpression as the first parameter to the root IIFE
2. **Browserify bundles** must have an ObjectExpression as the first parameter to the root IIFE  
3. **Module validation** ensures each extracted module conforms to expected AST patterns
4. **Error handling** provides specific error messages for malformed bundle structures

Sources: [src/decoders/webpack.js:18-20](), [src/decoders/browserify.js:24-26](), [src/decoders/browserify.js:32-34](), [src/decoders/browserify.js:40-42](), [src/decoders/browserify.js:50-52]()

---

# Page: Webpack Bundle Processing

# Webpack Bundle Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoders/webpack.js](src/decoders/webpack.js)
- [test_bundles/webpack-replace-requires-variable/bundle.js](test_bundles/webpack-replace-requires-variable/bundle.js)
- [test_bundles/webpack-replace-requires-variable/debundle.config.json](test_bundles/webpack-replace-requires-variable/debundle.config.json)
- [test_bundles/webpack/bundle.js](test_bundles/webpack/bundle.js)

</details>



This document explains how the debundle tool processes Webpack bundles to extract individual modules and convert them back to separate files. It covers the specific structure of Webpack bundles, the module extraction process, and how `__webpack_require__` calls are transformed back to standard `require()` statements.

For information about Browserify bundle processing, see [Browserify Bundle Processing](#3.2). For broader bundle parsing concepts, see [Bundle Parsing System](#2.1).

## Webpack Bundle Structure

Webpack bundles follow a specific IIFE (Immediately Invoked Function Expression) pattern that wraps all modules in a single file. The bundle consists of:

1. **Bootstrap Code**: Runtime module loading system
2. **Module Array**: Array of functions representing individual modules  
3. **Entry Point**: Initial module to execute

```mermaid
graph TD
    A["IIFE Wrapper"] --> B["Bootstrap Runtime"]
    A --> C["Modules Array"]
    B --> D["__webpack_require__ function"]
    B --> E["Module cache (installedModules)"]
    B --> F["Entry point execution"]
    C --> G["Module 0"]
    C --> H["Module 1"] 
    C --> I["Module N"]
    G --> J["function(module, exports, __webpack_require__)"]
    H --> J
    I --> J
    F --> K["__webpack_require__(entryPoint)"]
```

The basic structure follows this pattern from [src/decoders/webpack.js:4-15]():

```javascript
// (function(modules) {
//   // webpack require shim is here
// })([
//   function(module, exports, __webpack_require__) {
//     var foo = __webpack_require__(2); // The index of the item to pull in within the array
//   },
//   function(module, exports, __webpack_require__) {
//     "I am foo!";
//   }
// ])
```

**Sources:** [src/decoders/webpack.js:4-15](), [test_bundles/webpack/bundle.js:1-67]()

## Module Extraction Process

The `webpackDecoder` function handles extracting individual modules from the webpack bundle's AST. It processes the modules array and creates a standardized module representation.

```mermaid
flowchart LR
    A["Bundle AST"] --> B["webpackDecoder"]
    B --> C["Validate ArrayExpression"]
    C --> D["Extract moduleArrayAST.elements"]
    D --> E["Map each element to module object"]
    E --> F["Filter out empty modules"]
    F --> G["Module objects with id and code"]
    
    H["knownPaths config"] -.-> B
    I["Module {id, code}"] --> G
```

The extraction process implemented in [src/decoders/webpack.js:16-28]():

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Validate `moduleArrayAST.type === 'ArrayExpression'` | Ensure proper webpack bundle structure |
| 2 | Map over `moduleArrayAST.elements` | Process each module function |
| 3 | Create module objects with `{id, code}` | Standardize module representation |
| 4 | Filter out falsy code values | Remove empty/invalid modules |

**Sources:** [src/decoders/webpack.js:16-28]()

## Require Statement Transformation

Webpack modules use `__webpack_require__(moduleId)` calls instead of standard `require()` statements. The debundling process must transform these back to proper module paths.

```mermaid
graph TB
    subgraph "Original Webpack Module"
        A["__webpack_require__(5)"]
        B["__webpack_require__(6)"]
    end
    
    subgraph "Transformation Process"
        C["getModuleFileName"]
        D["knownPaths lookup"]
        E["Path resolution"]
    end
    
    subgraph "Debundled Module"
        F["require('uuid/v1')"]
        G["require('uuid/v4')"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    
    H["knownPaths config"] -.-> D
```

The `getModuleFileName` function in [src/decoders/webpack.js:30-33]() handles this transformation:

- Extracts the module ID from `node.arguments[0].raw`
- Looks up the ID in the `knownPaths` configuration
- Falls back to a relative path format `"./${id}"` if no mapping exists

**Sources:** [src/decoders/webpack.js:30-33]()

## Configuration Integration

Webpack bundle processing relies heavily on configuration to properly resolve module paths and control transformation behavior.

### Required Configuration Fields

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `type` | string | Identifies bundle format | `"webpack"` |
| `entryPoint` | number | Entry module ID | `8` |
| `knownPaths` | object | ID to path mappings | `{"5": "uuid/v1"}` |
| `replaceRequires` | string | Transformation mode | `"variable"` |

### Path Resolution Strategy

```mermaid
flowchart TD
    A["Module ID from __webpack_require__"] --> B["Check knownPaths mapping"]
    B --> C{Found in knownPaths?}
    C -->|Yes| D["Use mapped path"]
    C -->|No| E["Generate relative path ./moduleId"]
    D --> F["Final require() statement"]
    E --> F
    
    G["knownPaths configuration"] -.-> B
```

Example from [test_bundles/webpack-replace-requires-variable/debundle.config.json:1-14]():

- Module ID `"1111190"` maps to `"uuid/v1"`
- Module ID `"1111191"` maps to `"uuid/rng"`  
- Module ID `"1111192"` maps to `"uuid/bytesToUuid"`

**Sources:** [test_bundles/webpack-replace-requires-variable/debundle.config.json:1-14](), [src/decoders/webpack.js:30-33]()

## Processing Pipeline Integration

The webpack decoder integrates with the broader debundling pipeline as a specialized handler for webpack bundle formats.

```mermaid
graph LR
    A["Bundle AST"] --> B["Format Detection"]
    B --> C{Bundle Type?}
    C -->|webpack| D["webpackDecoder"]
    C -->|browserify| E["browserifyDecoder"]
    D --> F["Standard Module Array"]
    E --> F
    F --> G["AST Transformation"]
    G --> H["Path Resolution"]
    H --> I["File Output"]
    
    J["debundle.config.json"] -.-> D
    J -.-> G
    J -.-> H
```

The webpack decoder serves as the entry point for webpack-specific processing, converting the webpack-specific module array format into a standardized representation that the rest of the debundling pipeline can process uniformly.

**Sources:** [src/decoders/webpack.js:1-36](), [test_bundles/webpack/bundle.js:1-474](), [test_bundles/webpack-replace-requires-variable/debundle.config.json:1-14]()

---

# Page: Browserify Bundle Processing

# Browserify Bundle Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/.DS_Store](src/.DS_Store)
- [src/decoders/.browserify.js.swp](src/decoders/.browserify.js.swp)
- [src/decoders/.webpack.js.swp](src/decoders/.webpack.js.swp)
- [src/decoders/browserify.js](src/decoders/browserify.js)

</details>



This document covers the processing of Browserify bundles within the debundle tool. It explains how Browserify-specific bundle structures are parsed, decoded, and transformed back into individual module files. For information about Webpack bundle processing, see [Webpack Bundle Processing](#3.1).

## Bundle Structure Analysis

Browserify bundles follow a specific pattern where modules are wrapped in an immediately invoked function expression (IIFE) with an object parameter containing numbered module entries. Each module consists of a function wrapper and an associated lookup table for dependency resolution.

### Browserify Bundle Format

```mermaid
graph TB
    subgraph "IIFE Structure"
        A[IIFE] --> B["Object Parameter"]
        B --> C["Module 1"]
        B --> D["Module 2"]
        B --> E["Module N"]
    end
    
    subgraph "Module Structure"
        C --> F["Function Wrapper"]
        C --> G["Lookup Table"]
        F --> H["require, module, exports"]
        G --> I["Path → Module ID Mapping"]
    end
    
    subgraph "Lookup Table Example"
        I --> J["'./foo': 2"]
        I --> K["'./bar': 3"]
    end
```

Sources: [src/decoders/browserify.js:3-21]()

## Core Processing Components

The `browserifyDecoder` function serves as the main entry point for processing Browserify bundles. It operates on the AST representation of the bundle's module object and extracts individual modules with their dependencies.

```mermaid
graph LR
    A["moduleArrayAST"] --> B["browserifyDecoder"]
    B --> C["Module Extraction"]
    C --> D["Lookup Table Processing"]
    D --> E["Require Transformation"]
    E --> F["Module Objects Array"]
    
    subgraph "Module Object"
        F --> G["id"]
        F --> H["code"]
        F --> I["lookup"]
    end
```

Sources: [src/decoders/browserify.js:22-112]()

### AST Validation and Processing

The decoder begins by validating the input AST structure to ensure it matches the expected Browserify format:

| Validation Step | Expected Type | Error Condition |
|----------------|---------------|-----------------|
| Root Object | `ObjectExpression` | Non-object parameter |
| Module Descriptors | `Property` | Invalid property structure |
| Module Arrays | `ArrayExpression` | Non-array module mapping |
| Lookup Tables | `ObjectExpression` | Invalid lookup structure |

Sources: [src/decoders/browserify.js:24-26](), [src/decoders/browserify.js:32-34](), [src/decoders/browserify.js:40-42](), [src/decoders/browserify.js:50-52]()

## Module Extraction Process

The decoder iterates through each module property in the bundle object, extracting three key components for each module.

```mermaid
flowchart TD
    A["moduleDescriptor.properties"] --> B["Extract Module ID"]
    B --> C["Extract Function Wrapper"]
    C --> D["Extract Lookup Table"]
    D --> E["Transform Require Calls"]
    E --> F["Generate Module Object"]
    
    subgraph "ID Extraction"
        B --> G["moduleDescriptor.key.value"]
    end
    
    subgraph "Function Extraction"
        C --> H["moduleDescriptor.value.elements[0]"]
    end
    
    subgraph "Lookup Extraction"
        D --> I["moduleDescriptor.value.elements[1]"]
        I --> J["Convert AST to JS Object"]
    end
```

Sources: [src/decoders/browserify.js:29-61]()

### Lookup Table Construction

The lookup table conversion process transforms the AST representation into a native JavaScript object for efficient dependency resolution:

```mermaid
graph LR
    A["moduleLookup.properties"] --> B["reduce operation"]
    B --> C["acc[i.key.value] = i.value.value"]
    C --> D["lookupTable object"]
    
    subgraph "Example Transformation"
        E["{'./foo': 2, './bar': 3}"] --> F["Path-to-ID mapping"]
    end
```

Sources: [src/decoders/browserify.js:57-61]()

## Require Call Transformation

The transformation process replaces module ID references with actual file paths using the `replace` utility from the external replace-method library.

### Transformation Logic

```mermaid
flowchart TD
    A["Module AST"] --> B["replace(moduleFunction)"]
    B --> C["Find require calls"]
    C --> D{"Call Type?"}
    
    D -->|"CallExpression with args"| E["Extract module ID"]
    D -->|"CallExpression without args"| F["Return bare require"]
    
    E --> G["Lookup path in lookupTable"]
    G --> H["Replace with file path"]
    H --> I["Updated AST"]
    
    F --> I
```

Sources: [src/decoders/browserify.js:68-102]()

### AST Node Structure

The transformation creates new AST nodes with the following structure for require calls:

| Property | Type | Purpose |
|----------|------|---------|
| `type` | `'CallExpression'` | Identifies as function call |
| `callee.type` | `'Identifier'` | Function identifier type |
| `callee.name` | `'require'` | Function name |
| `arguments[0]` | `Literal` | File path from lookup table |

Sources: [src/decoders/browserify.js:88-99]()

## Module Object Generation

The final step produces standardized module objects that integrate with the broader debundling pipeline:

```mermaid
graph TB
    A["Processed Module Data"] --> B["Module Object Creation"]
    
    subgraph "Module Object Properties"
        B --> C["id: Module identifier"]
        B --> D["code: Transformed AST"]
        B --> E["lookup: Dependency mapping"]
    end
    
    subgraph "Integration Points"
        C --> F["Path Resolution System"]
        D --> G["AST Transformation Engine"]
        E --> H["Dependency Analysis"]
    end
```

Sources: [src/decoders/browserify.js:104-108]()

The `browserifyDecoder` function returns an array of these module objects, each containing the extracted `id`, transformed `code` AST, and `lookup` table. This standardized format allows the debundling system to process Browserify modules consistently with other bundle formats.

Sources: [src/decoders/browserify.js:22-112]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filePathResolver.js](src/filePathResolver.js)
- [src/utils/convertToIntegerKey.js](src/utils/convertToIntegerKey.js)
- [src/utils/getModuleLocation.spec.js](src/utils/getModuleLocation.spec.js)

</details>



This document covers the utility functions and helper modules that support the core debundling functionality. These utilities handle low-level operations such as data structure conversion, path resolution, and module location determination that enable the main debundling pipeline to function correctly.

For information about the core transformation logic, see [Module Transformation Engine](#2.2). For details about bundle-specific processing, see [Bundle Format Support](#3).

## Overview

The utilities system provides foundational services for the debundling process, organized into several categories:

```mermaid
graph TB
    subgraph "Data Structure Utilities"
        A[convertToIntegerKey]
        B[reverseObject]
    end
    
    subgraph "Path Resolution Utilities"
        C[filePathResolver]
        D[getModulePath]
        E[getModuleLocation]
    end
    
    subgraph "Module Analysis Utilities"
        F[Module Hierarchy Builder]
        G[Lookup Table Processor]
    end
    
    subgraph "Core Debundling Pipeline"
        H[Bundle Parser]
        I[AST Transformer]
        J[File Writer]
    end
    
    A --> H
    B --> C
    C --> J
    D --> C
    E --> C
    F --> C
    G --> C
    
    C --> I
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

**Sources:** [src/utils/convertToIntegerKey.js:1-19](), [src/filePathResolver.js:1-96]()

## Data Structure Conversion Utilities

### convertToIntegerKey Function

The `convertToIntegerKey` utility handles conversion of object keys to integer format with configurable error handling.

```mermaid
flowchart LR
    A["Input Object"] --> B["convertToIntegerKey()"]
    B --> C{"Key is Integer?"}
    C -->|Yes| D["Parse as Integer"]
    C -->|No| E{"Graceful Failure?"}
    E -->|Yes| F["Keep Original Key"]
    E -->|No| G["Throw Error"]
    D --> H["Output Object"]
    F --> H
    
    style B fill:#f9f9f9
```

The function accepts two parameters:
- `obj`: The input object to process 
- `gracefulFailure`: Boolean flag controlling error behavior (default: `true`)

Key conversion logic:
- Integer keys are parsed using `parseInt()`
- Non-integer keys are preserved when `gracefulFailure` is enabled
- Throws error for non-integer keys when `gracefulFailure` is disabled

**Sources:** [src/utils/convertToIntegerKey.js:1-19]()

### Object Reversal Utility

The `reverseObject` function in `filePathResolver.js` swaps keys and values in an object structure:

```javascript
function reverseObject(obj) {
  return Object.keys(obj).reduce((acc, i) => {
    acc[obj[i]] = i; // Reverse keys and values
    return acc;
  }, {});
}
```

This utility supports debugging by reversing the `getModulePathMemory` object to map module IDs back to their paths.

**Sources:** [src/filePathResolver.js:89-94]()

## Path Resolution System

### filePathResolver Function

The `filePathResolver` is the primary utility for converting module arrays into file path specifications. It processes modules with the following signature:

```javascript
filePathResolver(modules, knownPaths, pathPrefix='dist/')
```

**Input Structure:**
- `modules`: Array of module objects with `{id, code, lookup}` structure
- `knownPaths`: Object mapping module IDs to known file paths
- `pathPrefix`: Base directory for output files

**Output Structure:**
- Array of objects with `{filePath, code}` structure

### Module Hierarchy Resolution

The path resolution process follows this algorithm:

```mermaid
flowchart TD
    A["Module with lookup table"] --> B["getModulePath()"]
    A2["Module without lookup"] --> B2["Use module.id as path"]
    
    B --> C["Module Hierarchy Array"]
    B2 --> C2["Simple path array"]
    
    C --> D{"Is Entry Point?"}
    C2 --> D
    
    D -->|Yes| E["Set path to 'index'"]
    D -->|No| F["Process hierarchy"]
    
    F --> G["Extract root node_module"]
    F --> H["Build require path"]
    F --> I["Apply path.join()"]
    
    G --> J["Final module path"]
    H --> J
    I --> J
    E --> J
    
    J --> K["Combine with pathPrefix"]
    K --> L["Validate path safety"]
    L --> M["Return filePath + code"]
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
```

**Path Construction Rules:**
1. Entry points default to `index` filename
2. Node modules are prefixed with `node_modules/`
3. Relative paths are resolved using `path.join()`
4. Final paths must remain within the `pathPrefix` directory

**Sources:** [src/filePathResolver.js:8-86]()

### Module Location Resolution

The `getModuleLocation` function (referenced in tests) determines the final file system location for each module:

**Core Resolution Strategies:**

| Strategy | Condition | Path Result |
|----------|-----------|-------------|
| Direct ID mapping | No knownPaths entry | `pathPrefix/moduleId` |
| Known path mapping | Module ID in knownPaths | `pathPrefix/knownPath` |
| Entry point default | Entry module with lookup | `pathPrefix/index` |
| Lookup table resolution | Module has lookup table | Resolved from parent module |
| Node module handling | Non-relative require | `pathPrefix/node_modules/moduleName` |

**Lookup Table Processing:**

```mermaid
graph TD
    A["Module with lookup table"] --> B["Find parent module"]
    B --> C["Get parent's known path"]
    C --> D["Find require string in lookup"]
    D --> E{"Require type?"}
    
    E -->|"./relative"| F["Resolve relative to parent"]
    E -->|"../relative"| G["Resolve with path.dirname()"]
    E -->|"node-module"| H["Place in node_modules/"]
    
    F --> I["Final resolved path"]
    G --> I
    H --> I
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
```

**Sources:** [src/utils/getModuleLocation.spec.js:8-257]()

## Error Handling and Validation

### Path Safety Validation

The `filePathResolver` includes safety checks to prevent path traversal attacks:

```javascript
if (!filePath.startsWith(pathPrefix)) {
  let err = `Don't have enough information to expand bundle into named files...`;
  throw new Error(err);
}
```

When paths break out of the designated output directory, the system:
1. Identifies the problematic module hierarchy
2. Lists required known paths for resolution
3. Throws detailed error with remediation steps

### Node Module Path Handling

The system provides configurable behavior for node module path generation:

- `appendTrailingIndexFilesToNodeModules=false`: `node_modules/foo/`
- `appendTrailingIndexFilesToNodeModules=true`: `node_modules/foo/index`

This flexibility accommodates different bundler conventions for node module resolution.

**Sources:** [src/filePathResolver.js:74-80](), [src/utils/getModuleLocation.spec.js:226-257]()

## Integration with Core Pipeline

### Memory Management

The utilities maintain state through the `getModulePathMemory` object, which tracks path resolution decisions for debugging purposes. This memory can be reversed using `reverseObject()` to map module IDs back to their resolution paths.

### Console Logging

The path resolution utilities provide detailed console output for debugging:
- Module path reconstruction status
- Entry point identification  
- Final path mappings

This logging integrates with the overall debundling process to provide visibility into the path resolution decisions.

**Sources:** [src/filePathResolver.js:19-29](), [src/filePathResolver.js:75-77]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [test_bundles/run_test.sh](test_bundles/run_test.sh)
- [test_bundles/webpack/package.json](test_bundles/webpack/package.json)
- [test_bundles/webpack/src/foo.js](test_bundles/webpack/src/foo.js)
- [test_bundles/webpack/src/index.js](test_bundles/webpack/src/index.js)

</details>



This document covers the test infrastructure and example bundles used to validate the debundling process. The testing system includes both unit tests and integration tests that verify the tool's ability to successfully debundle different types of JavaScript bundles.

For information about specific bundle format processing, see [Bundle Format Support](#3). For development setup and contribution guidelines, see [Development Setup](#6).

## Test Infrastructure Overview

The debundle tool uses a multi-layered testing approach that combines continuous integration, shell-based integration tests, and example bundles to ensure reliability across different bundling scenarios.

### CI/CD Pipeline

The testing pipeline is configured through Travis CI and executes both coverage analysis and integration tests across all test bundles.

```mermaid
flowchart TD
    A[".travis.yml"] --> B["Node.js v6 Environment"]
    B --> C["npm run coverage"]
    B --> D["Integration Test Loop"]
    
    D --> E["for bundle in test_bundles/*/"]
    E --> F["./test_bundles/run_test.sh $bundle"]
    
    F --> G["Test Bundle Execution"]
    G --> H["Exit Code Validation"]
    
    C --> I["Coverage Report"]
    H --> J["CI Results"]
    I --> J
```

**CI Pipeline Configuration**

The continuous integration setup executes two primary test phases:

| Phase | Command | Purpose |
|-------|---------|---------|
| Coverage Analysis | `npm run coverage` | Generate code coverage metrics |
| Integration Tests | `for bundle in $(ls -d test_bundles/*/); do ./test_bundles/run_test.sh $bundle; done` | Validate debundling across all test cases |

Sources: [.travis.yml:1-8]()

### Test Execution Framework

The test execution is handled by a shell script that standardizes the testing process across different bundle types.

```mermaid
flowchart LR
    A["run_test.sh"] --> B["Extract Bundle Path"]
    B --> C["Define Test Variables"]
    
    C --> D["TEST_BUNDLE_FILE"]
    C --> E["TEST_BUNDLE_OUTPUT"] 
    C --> F["TEST_BUNDLE_KNOWN"]
    C --> G["TEST_BUNDLE_CONFIG"]
    
    D --> H["Remove Previous Output"]
    H --> I["Execute Debundle Command"]
    I --> J["Return Exit Code"]
    
    K["Disabled: diff -r comparison"] -.-> J
```

**Test Script Variables**

The test execution script defines several key variables for each test run:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TEST_BUNDLE_FILE` | `$1/bundle.js` | Input bundle file path |
| `TEST_BUNDLE_OUTPUT` | `dist/` | Output directory for debundled files |
| `TEST_BUNDLE_KNOWN` | `$1/src/` | Expected source directory structure |
| `TEST_BUNDLE_CONFIG` | `$1/debundle.config.json` | Bundle-specific configuration |

Sources: [test_bundles/run_test.sh:1-28]()

## Test Bundle Structure

The test bundles are organized in a standardized directory structure that supports different bundling tools and scenarios.

### Webpack Test Bundle

The webpack test bundle demonstrates debundling of a complex bundle with multiple dependencies and module types.

```mermaid
graph TD
    A["test_bundles/webpack/"] --> B["package.json"]
    A --> C["src/"]
    A --> D["bundle.js"]
    A --> E["debundle.config.json"]
    
    C --> F["index.js"]
    C --> G["foo.js"]
    
    B --> H["Dependencies"]
    H --> I["@blueprintjs/core"]
    H --> J["lodash"] 
    H --> K["number"]
    H --> L["react-dom"]
    H --> M["uuid"]
    
    F --> N["require('number')"]
    F --> O["require('uuid')"]
    F --> P["require('./foo')"]
    
    G --> Q["require('uuid')"]
```

**Package Dependencies**

The webpack test bundle includes a diverse set of dependencies to test various module resolution scenarios:

| Dependency | Type | Purpose |
|------------|------|---------|
| `@blueprintjs/core` | Scoped package | Test scoped npm module handling |
| `lodash` | Utility library | Test large utility library debundling |
| `number` | Simple module | Test basic npm module resolution |
| `react-dom` | React ecosystem | Test React-specific bundling patterns |
| `uuid` | Utility module | Test module reuse across files |

Sources: [test_bundles/webpack/package.json:1-24]()

### Source File Dependencies

The test source files demonstrate different require patterns and dependency relationships.

**Main Entry Point (`index.js`)**
- Requires external module `number`
- Requires external module `uuid` 
- Requires local module `./foo`
- Contains commented reference to `@blueprintjs/core`

**Secondary Module (`foo.js`)**
- Requires external module `uuid` (shared dependency)
- Contains commented reference to `lodash`

Sources: [test_bundles/webpack/src/index.js:1-8](), [test_bundles/webpack/src/foo.js:1-3]()

## Test Bundle Execution Flow

The integration testing process follows a standardized workflow that can be executed both locally and in CI environments.

```mermaid
sequenceDiagram
    participant CI as "CI Environment"
    participant Script as "run_test.sh"
    participant Tool as "debundle CLI"
    participant FS as "File System"
    
    CI->>Script: Execute with bundle path
    Script->>FS: rm -rf dist/
    Script->>Tool: ./src/index.js -i bundle.js -o dist/ -c config.json
    Tool->>FS: Parse bundle.js
    Tool->>FS: Write debundled files to dist/
    Tool->>Script: Return exit code
    Script->>CI: Return test result
    
    Note over Script,FS: Disabled: diff -r src/ dist/
```

**Command Execution Pattern**

Each test bundle is processed using a standardized command pattern:

```bash
./src/index.js -i $TEST_BUNDLE_FILE -o $TEST_BUNDLE_OUTPUT -c $TEST_BUNDLE_CONFIG
```

Where:
- `-i` specifies the input bundle file
- `-o` specifies the output directory  
- `-c` specifies the configuration file

Sources: [test_bundles/run_test.sh:10-14]()

## Test Coverage and Validation

The testing framework includes both automated coverage analysis and manual validation capabilities.

### Coverage Analysis

The coverage analysis is integrated into the CI pipeline through the `npm run coverage` command, providing metrics on code execution during testing.

### Output Validation (Disabled)

The test script includes commented validation logic that would compare the debundled output against known good source files:

```bash
# diff -r $TEST_BUNDLE_KNOWN $TEST_BUNDLE_OUTPUT
```

This validation approach would perform a recursive directory comparison between the expected source structure and the actual debundled output, but is currently disabled in the test suite.

Sources: [test_bundles/run_test.sh:16-27]()

## Local Test Execution

Developers can execute individual test cases locally using the same script used by CI:

```bash
./test_bundles/run_test.sh test_bundles/webpack/
```

This approach allows for rapid iteration and debugging of specific bundle scenarios without running the full test suite.

Sources: [.travis.yml:7](), [test_bundles/run_test.sh:1-28]()

---

# Page: Test Bundle Examples

# Test Bundle Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_bundles/webpack-replace-requires-variable/package.json](test_bundles/webpack-replace-requires-variable/package.json)
- [test_bundles/webpack/bundle.js](test_bundles/webpack/bundle.js)
- [test_bundles/webpack/package.json](test_bundles/webpack/package.json)
- [test_bundles/webpack/src/foo.js](test_bundles/webpack/src/foo.js)
- [test_bundles/webpack/src/index.js](test_bundles/webpack/src/index.js)

</details>



This page provides a detailed walkthrough of the test bundles included with the debundle tool, demonstrating different bundling scenarios and their expected debundled outputs. These examples serve as both test cases for validating the debundling process and reference implementations for understanding how different bundle formats are structured.

For information about the overall testing infrastructure, see [Testing and Examples](#5). For details on specific bundle format processing, see [Webpack Bundle Processing](#3.1) and [Browserify Bundle Processing](#3.2).

## Test Bundle Structure Overview

The debundle tool includes several test bundles located in the `test_bundles/` directory, each representing different bundling scenarios and configurations. These bundles serve as controlled test cases for validating the debundling pipeline.

### Test Bundle Directory Layout

```mermaid
graph TD
    ROOT["test_bundles/"]
    WEBPACK["webpack/"]
    WEBPACK_VAR["webpack-replace-requires-variable/"]
    
    ROOT --> WEBPACK
    ROOT --> WEBPACK_VAR
    
    WEBPACK --> PKG1["package.json"]
    WEBPACK --> BUNDLE1["bundle.js"]
    WEBPACK --> SRC1["src/"]
    
    WEBPACK_VAR --> PKG2["package.json"]
    
    SRC1 --> INDEX["index.js"]
    SRC1 --> FOO["foo.js"]
    
    style ROOT fill:#f9f9f9
    style WEBPACK fill:#e3f2fd
    style WEBPACK_VAR fill:#e3f2fd
```

Sources: [test_bundles/webpack/package.json:1-24](), [test_bundles/webpack/bundle.js:1-474](), [test_bundles/webpack/src/index.js:1-8](), [test_bundles/webpack/src/foo.js:1-3]()

## Webpack Test Bundle Example

The primary webpack test bundle demonstrates a typical multi-module application with both npm dependencies and local modules. This bundle provides a comprehensive test case for webpack debundling functionality.

### Bundle Dependencies and Source Structure

The webpack test bundle includes several npm packages and local modules:

| Dependency Type | Module | Purpose |
|-----------------|--------|---------|
| npm package | `uuid` | UUID generation library |
| npm package | `number` | Number prototype extensions |
| npm package | `lodash` | Utility library (commented out) |
| npm package | `@blueprintjs/core` | UI components (commented out) |
| npm package | `react-dom` | React DOM renderer |
| Local module | `./foo` | Local utility module |

### Webpack Bundle Module Structure

The generated `bundle.js` contains the webpack runtime and module array. Each module is assigned a numeric ID and contains the original source code with webpack-specific require calls.

#### Webpack Bundle Module Mapping

```mermaid
graph TB
    subgraph "Webpack Bundle Modules"
        M0["Module 0<br/>uuid main"]
        M1["Module 1<br/>bytesToUuid"]
        M2["Module 2<br/>rng"]
        M3["Module 3<br/>number"]
        M4["Module 4<br/>./foo"]
        M5["Module 5<br/>uuid/v1"]
        M6["Module 6<br/>uuid/v4"]
        M7["Module 7<br/>global"]
        M8["Module 8<br/>./index.js"]
    end
    
    subgraph "Source Files"
        SRC_INDEX["src/index.js"]
        SRC_FOO["src/foo.js"]
    end
    
    subgraph "NPM Dependencies"
        UUID["uuid"]
        NUMBER["number"]
    end
    
    M8 --> SRC_INDEX
    M4 --> SRC_FOO
    M0 --> UUID
    M3 --> NUMBER
    
    M8 --> M3
    M8 --> M0
    M8 --> M4
    M4 --> M0
    
    M0 --> M5
    M0 --> M6
    M5 --> M2
    M5 --> M1
    M6 --> M2
    M6 --> M1
    M2 --> M7
    
    style M8 fill:#ffeb3b
    style M0 fill:#e1f5fe
    style M3 fill:#e1f5fe
```

Sources: [test_bundles/webpack/bundle.js:69-474](), [test_bundles/webpack/src/index.js:1-8](), [test_bundles/webpack/src/foo.js:1-3]()

### Module Dependencies and Require Transformations

The webpack bundle uses numeric module IDs instead of file paths for require calls. The debundling process must transform these back to proper module paths.

#### Entry Point Module (Module 8)
- **Source**: [test_bundles/webpack/src/index.js:1-8]()
- **Bundle Location**: [test_bundles/webpack/bundle.js:462-473]()
- **Requires**: `__webpack_require__(3)`, `__webpack_require__(0)`, `__webpack_require__(4)`
- **Expected Transformation**: `require('number')`, `require('uuid')`, `require('./foo')`

#### Local Module (Module 4)
- **Source**: [test_bundles/webpack/src/foo.js:1-3]()
- **Bundle Location**: [test_bundles/webpack/bundle.js:283-289]()
- **Requires**: `__webpack_require__(0)`
- **Expected Transformation**: `require('uuid')`

#### NPM Package Modules
- **UUID Main (Module 0)**: [test_bundles/webpack/bundle.js:71-83]()
- **Number Package (Module 3)**: [test_bundles/webpack/bundle.js:154-281]()

### Webpack Runtime Analysis

The webpack bundle includes the standard webpack runtime bootstrap code that handles module loading and caching:

```mermaid
graph LR
    subgraph "Webpack Runtime Functions"
        REQUIRE["__webpack_require__"]
        CACHE["installedModules"]
        MODULES["modules array"]
        ENTRY["entry point"]
    end
    
    subgraph "Runtime Properties"
        M["__webpack_require__.m"]
        C["__webpack_require__.c"]
        D["__webpack_require__.d"]
        N["__webpack_require__.n"]
        O["__webpack_require__.o"]
        P["__webpack_require__.p"]
    end
    
    REQUIRE --> CACHE
    REQUIRE --> MODULES
    MODULES --> ENTRY
    
    REQUIRE --> M
    REQUIRE --> C
    REQUIRE --> D
    REQUIRE --> N
    REQUIRE --> O
    REQUIRE --> P
    
    ENTRY --> M8["Module 8 Execution"]
```

Sources: [test_bundles/webpack/bundle.js:1-67]()

## Debundling Test Scenarios

The test bundles validate different aspects of the debundling process:

### Scenario 1: NPM Package Resolution
- **Test**: Modules 0, 1, 2, 3, 5, 6 represent npm packages
- **Challenge**: Converting numeric IDs back to package names
- **Expected Output**: Separate files with proper `require()` statements

### Scenario 2: Local Module Resolution  
- **Test**: Modules 4 and 8 represent local source files
- **Challenge**: Determining correct relative paths
- **Expected Output**: Files in `src/` directory with relative requires

### Scenario 3: Complex Dependency Chains
- **Test**: UUID package has internal dependencies (v1, v4, rng, bytesToUuid)
- **Challenge**: Maintaining internal package structure
- **Expected Output**: Proper npm package file organization

Sources: [test_bundles/webpack/bundle.js:69-474](), [test_bundles/webpack/package.json:16-22]()

## Webpack Replace Requires Variable Test

The `webpack-replace-requires-variable` test bundle appears to test scenarios where require statements use variables or different calling patterns. This tests the AST transformation logic's ability to handle various require patterns.

### Test Bundle Configuration Differences

| Bundle Type | Configuration Focus | Test Purpose |
|-------------|-------------------|--------------|
| `webpack/` | Standard requires | Basic webpack debundling |
| `webpack-replace-requires-variable/` | Variable requires | Advanced require pattern handling |

Sources: [test_bundles/webpack-replace-requires-variable/package.json:1-24]()

## Expected Debundling Output Structure

When these test bundles are processed by the debundling tool, the expected output structure should recreate the original source organization:

```mermaid
graph TD
    subgraph "Debundled Output"
        DIST["dist/"]
        SRC_OUT["src/"]
        NODE_MODULES["node_modules/"]
    end
    
    DIST --> SRC_OUT
    DIST --> NODE_MODULES
    
    SRC_OUT --> INDEX_OUT["index.js"]
    SRC_OUT --> FOO_OUT["foo.js"]
    
    NODE_MODULES --> UUID_PKG["uuid/"]
    NODE_MODULES --> NUMBER_PKG["number/"]
    
    UUID_PKG --> UUID_INDEX["index.js"]
    UUID_PKG --> UUID_V1["v1.js"]
    UUID_PKG --> UUID_V4["v4.js"]
    UUID_PKG --> UUID_UTILS["lib/"]
    
    NUMBER_PKG --> NUMBER_INDEX["index.js"]
    
    style DIST fill:#e8f5e8
    style SRC_OUT fill:#fff3e0
    style NODE_MODULES fill:#f3e5f5
```

The debundling process should transform webpack's numeric module IDs back to proper file paths and module names, recreating a structure that matches the original pre-bundled codebase.

Sources: [test_bundles/webpack/src/index.js:1-8](), [test_bundles/webpack/src/foo.js:1-3](), [test_bundles/webpack/package.json:16-22]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [.travis.yml](.travis.yml)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document provides comprehensive instructions for setting up a development environment for the debundle tool. It covers the installation process, development workflow, testing infrastructure, and integration with continuous integration systems. For information about using the tool as an end user, see [Getting Started](#1.1). For details about the overall system architecture, see [Architecture](#2).

## Prerequisites and Environment

The debundle project requires specific Node.js version constraints and development dependencies to function correctly.

### Node.js Version Requirements

The project is locked to Node.js version 6, as specified in the version constraint files:

```mermaid
graph LR
    A[".nvmrc"] --> B["Node v6"]
    C["package.json engines"] --> B
    D[".travis.yml"] --> B
    B --> E["Development Environment"]
```

**Node.js Version Constraint Sources:**
- [.nvmrc:1]() - Specifies `v6` for Node Version Manager
- [package.json:42-44]() - Defines `"engines": {"node": ">=6"}` 
- [.travis.yml:2-3]() - CI configuration uses `node_js: v6`

### Development Dependencies Overview

The project uses a comprehensive set of development and runtime dependencies for AST manipulation, testing, and code coverage:

```mermaid
graph TD
    subgraph "Core Dependencies"
        acorn["acorn: AST Parsing"]
        escodegen["escodegen: Code Generation"]
        recast["recast: AST Transformation"]
    end
    
    subgraph "Development Tools"
        mocha["mocha: Test Runner"]
        nyc["nyc: Code Coverage"]
        mockfs["mock-fs: File System Mocking"]
    end
    
    subgraph "CLI and Utilities"
        inquirer["inquirer: Interactive Prompts"]
        minimist["minimist: Argument Parsing"]
        mkdirp["mkdirp: Directory Creation"]
    end
    
    acorn --> escodegen
    recast --> acorn
    mocha --> nyc
    mockfs --> mocha
```

Sources: [package.json:22-38](), [package.json:34-38]()

## Initial Setup Process

### Repository Setup

1. **Clone and Install Dependencies**
   ```bash
   git clone <repository-url>
   cd debundle
   ```

2. **Node Version Management**
   If using nvm (Node Version Manager):
   ```bash
   nvm use  # Reads from .nvmrc automatically
   ```

3. **Dependency Installation**
   The project uses both npm and yarn configurations:
   ```bash
   npm install
   # OR
   yarn install  # Uses yarn.lock for consistent versions
   ```

### Development Scripts Configuration

The project provides several npm scripts for development workflows:

```mermaid
graph LR
    subgraph "Package Scripts"
        test["npm test"]
        coverage["npm run coverage"]
        coverageopen["npm run coverageopen"]
    end
    
    subgraph "Test Infrastructure"
        mocha_cmd["mocha src/*.spec.js src/**/*.spec.js"]
        nyc_cmd["nyc --exclude **/*.spec.js npm test"]
        coverage_report["nyc report --reporter=html"]
    end
    
    test --> mocha_cmd
    coverage --> nyc_cmd
    coverage --> coverage_report
    coverageopen --> coverage_report
```

**Script Definitions:**
- [package.json:7]() - `"test": "mocha src/*.spec.js src/**/*.spec.js"`
- [package.json:8]() - Coverage generation with exclusions
- [package.json:9]() - Opens HTML coverage report

Sources: [package.json:6-10]()

## Development Workflow

### Project Structure for Development

The development environment is organized around the main source directory and test infrastructure:

```mermaid
graph TD
    subgraph "Source Code"
        src_index["src/index.js: CLI Entry Point"]
        src_modules["src/*.js: Core Modules"]
        src_specs["src/*.spec.js: Unit Tests"]
    end
    
    subgraph "Test Infrastructure"
        test_bundles["test_bundles/: Example Bundles"]
        run_test["test_bundles/run_test.sh"]
        test_helpers["testHelpers.js"]
    end
    
    subgraph "Build Artifacts"
        dist["dist/: Output Directory"]
        coverage_dir["coverage/: Coverage Reports"]
        nyc_output[".nyc_output/: Coverage Data"]
    end
    
    src_index --> test_bundles
    src_specs --> test_helpers
    run_test --> src_index
```

**Key Development Files:**
- [package.json:5]() - Main entry point: `"main": "src/index.js"`
- [package.json:39-41]() - CLI binary: `"bin": {"debundle": "src/index.js"}`
- [.gitignore:4]() - Output directory: `dist/`
- [.gitignore:7-8]() - Coverage directories: `/.nyc_output`, `/coverage`

Sources: [package.json:5](), [package.json:39-41](), [.gitignore:1-8]()

### Code Coverage Setup

The project uses NYC (Istanbul) for comprehensive code coverage analysis:

```mermaid
graph LR
    subgraph "Coverage Configuration"
        exclude_specs["--exclude **/*.spec.js"]
        html_reporter["--reporter=html"]
        coverage_dir["coverage/index.html"]
    end
    
    subgraph "Coverage Workflow"
        run_tests["Run Tests with Coverage"]
        generate_report["Generate HTML Report"]
        open_browser["Open Coverage in Browser"]
    end
    
    exclude_specs --> run_tests
    html_reporter --> generate_report
    generate_report --> coverage_dir
    coverage_dir --> open_browser
```

**Coverage Commands:**
- [package.json:8]() - `"coverage": "./node_modules/.bin/nyc --exclude \"**/*.spec.js\" npm test && ./node_modules/.bin/nyc report --reporter=html"`
- [package.json:9]() - `"coverageopen": "open coverage/index.html"`

Sources: [package.json:8-9]()

## Testing Infrastructure

### Test Execution Framework

The project uses Mocha as the primary test runner with a comprehensive test discovery pattern:

```mermaid
graph TD
    subgraph "Test Discovery"
        pattern1["src/*.spec.js"]
        pattern2["src/**/*.spec.js"]
    end
    
    subgraph "Test Dependencies"
        mocha_runner["mocha: Test Runner"]
        mock_fs["mock-fs: File System Mocking"]
        test_helpers["testHelpers.js"]
    end
    
    subgraph "Test Execution"
        unit_tests["Unit Tests"]
        integration_tests["Integration Tests"]
        bundle_tests["Bundle Processing Tests"]
    end
    
    pattern1 --> mocha_runner
    pattern2 --> mocha_runner
    mock_fs --> unit_tests
    test_helpers --> integration_tests
    mocha_runner --> bundle_tests
```

**Test Configuration:**
- [package.json:34-38]() - Development dependencies including `mocha` and `mock-fs`
- [package.json:7]() - Test execution pattern matches all `.spec.js` files

### Test Bundle Integration

The project includes comprehensive test bundles for validation:

```mermaid
graph LR
    subgraph "Test Bundle System"
        test_bundles_dir["test_bundles/*/"]
        run_test_script["test_bundles/run_test.sh"]
        spotify_bundle["test_bundles/spotify/"]
    end
    
    subgraph "CI Integration"
        travis_config[".travis.yml"]
        test_loop["for bundle in $(ls -d test_bundles/*/); do"]
        debundle_execution["./test_bundles/run_test.sh $bundle"]
    end
    
    test_bundles_dir --> run_test_script
    travis_config --> test_loop
    test_loop --> debundle_execution
    spotify_bundle --> run_test_script
```

**Test Bundle Configuration:**
- [.travis.yml:7]() - `for bundle in $(ls -d test_bundles/*/); do ./test_bundles/run_test.sh $bundle; done`
- [.gitignore:5]() - Excludes `test_bundles/spotify/` from version control

Sources: [.travis.yml:5-7](), [.gitignore:5]()

## Continuous Integration Setup

### Travis CI Configuration

The project uses Travis CI for automated testing and validation:

```mermaid
graph TD
    subgraph "CI Pipeline"
        node_setup["language: node_js, node_js: v6"]
        coverage_step["npm run coverage"]
        bundle_tests["Test All Bundles"]
    end
    
    subgraph "Test Execution"
        coverage_run["Code Coverage Analysis"]
        bundle_iteration["Iterate Through test_bundles/"]
        individual_test["Run test_bundles/run_test.sh"]
    end
    
    node_setup --> coverage_step
    coverage_step --> coverage_run
    coverage_step --> bundle_tests
    bundle_tests --> bundle_iteration
    bundle_iteration --> individual_test
```

**CI Configuration Details:**
- [.travis.yml:1-3]() - Node.js v6 environment specification
- [.travis.yml:5-6]() - Runs coverage analysis before bundle tests
- [.travis.yml:7]() - Iterates through all test bundle directories

Sources: [.travis.yml:1-7]()

## Development Tools and Utilities

### File System and Output Management

The development environment includes specific configurations for managing build artifacts and temporary files:

```mermaid
graph LR
    subgraph "Ignored Files"
        node_modules["node_modules/"]
        editor_files[".*.sw*, .DS_Store"]
        build_output["dist/, coverage/"]
        ide_config["/.idea"]
    end
    
    subgraph "Development Artifacts"
        nyc_output["/.nyc_output"]
        test_spotify["test_bundles/spotify/"]
        swap_files[".*.sw*"]
    end
    
    subgraph "Output Directories"
        dist_dir["dist/: Debundled Output"]
        coverage_html["coverage/: HTML Reports"]
    end
    
    build_output --> dist_dir
    build_output --> coverage_html
    nyc_output --> coverage_html
```

**File Management Configuration:**
- [.gitignore:1]() - `node_modules/` exclusion
- [.gitignore:4]() - `dist/` build output directory
- [.gitignore:7-8]() - Coverage analysis directories

### Package Management

The project supports both npm and Yarn package managers with lockfile management:

- **NPM**: Standard `package.json` dependency management
- **Yarn**: [yarn.lock:1-2033]() provides deterministic dependency resolution
- **Version Constraints**: [package.json:42-44]() enforces Node.js >= 6 requirement

Sources: [.gitignore:1-8](), [package.json:42-44](), [yarn.lock:1-3]()