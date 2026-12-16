<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 1 Overview · fetched 2026-11-16 -->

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

