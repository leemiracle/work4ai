<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [package.json](package.json)

</details>



This document provides a comprehensive overview of the `shuji` repository, which implements a tool for reverse engineering JavaScript and CSS sources from sourcemaps. It covers the system architecture, core components, and data flow patterns that enable the extraction and reconstruction of original source files from minified code bundles.

For detailed information about installation and usage patterns, see [Getting Started](#2). For in-depth technical details about individual modules, see [Core Library Modules](#4).

## Purpose and Functionality

`shuji` is a Node.js application designed to reverse engineer original JavaScript and CSS source files from sourcemaps. The tool processes sourcemap files (`.map` extensions) and reconstructs the original source code that was compressed, minified, or bundled during the build process.

The system operates in two primary modes:
- **Command Line Interface**: Global CLI tool accessible via the `shuji` command
- **Programmatic API**: Node.js module that can be imported and used within other applications

Sources: [package.json:1-54](), [README.md:1-104]()

## System Architecture Overview

The `shuji` system follows a modular architecture with clear separation between user interfaces, core processing logic, and external dependencies.

### Main System Components

```mermaid
graph TB
    subgraph "User_Interfaces"
        CLI_BIN["`bin/shuji.js`<br/>CLI Entry Point"]
        MAIN_API["`index.js`<br/>Programmatic API"]
    end
    
    subgraph "Core_Processing_Modules"
        FIND_FILES["`lib/find-files.js`<br/>File Discovery"]
        FIND_MAP["`lib/find-map.js`<br/>Sourcemap Location"]
        READ_SOURCES["`lib/read-sources.js`<br/>Source Extraction"]
        WRITE_SOURCES["`lib/write-sources.js`<br/>File Writing"]
    end
    
    subgraph "External_Dependencies"
        SOURCE_MAP_LIB["`source-map@0.7.4`<br/>Sourcemap Parser"]
        FS_EXTRA["`fs-extra@11.3.0`<br/>File System Utils"]
        OPTIONATOR["`optionator@0.9.4`<br/>CLI Parser"]
    end
    
    CLI_BIN --> FIND_FILES
    CLI_BIN --> FIND_MAP
    CLI_BIN --> READ_SOURCES
    CLI_BIN --> WRITE_SOURCES
    CLI_BIN --> OPTIONATOR
    
    MAIN_API --> FIND_MAP
    MAIN_API --> READ_SOURCES
    
    FIND_MAP --> SOURCE_MAP_LIB
    FIND_MAP --> FS_EXTRA
    READ_SOURCES --> SOURCE_MAP_LIB
    WRITE_SOURCES --> FS_EXTRA
    FIND_FILES --> FS_EXTRA
```

Sources: [package.json:7-8](), [package.json:41-44](), [index.js:11-12]()

### Core Processing Pipeline

The system processes sourcemaps through a sequential pipeline that transforms input files into extracted source code.

```mermaid
flowchart LR
    INPUT_FILES["`Input Files`<br/>(.map, .js, .css)"] --> FIND_FILES_FUNC["`findFiles()`<br/>File Discovery"]
    FIND_FILES_FUNC --> FIND_MAP_FUNC["`findMap()`<br/>Sourcemap Location"]
    FIND_MAP_FUNC --> READ_SOURCES_FUNC["`readSources()`<br/>Source Extraction"]
    READ_SOURCES_FUNC --> WRITE_SOURCES_FUNC["`writeSources()`<br/>File Writing"]
    WRITE_SOURCES_FUNC --> OUTPUT_FILES["`Output Files`<br/>Original Sources"]
    
    subgraph "Processing_Options"
        PRESERVE_OPT["`options.preserve`<br/>Folder Structure"]
        MATCH_OPT["`options.match`<br/>File Filtering"]
        VERBOSE_OPT["`options.verbose`<br/>Logging Output"]
    end
    
    PRESERVE_OPT --> WRITE_SOURCES_FUNC
    MATCH_OPT --> FIND_FILES_FUNC
    VERBOSE_OPT --> READ_SOURCES_FUNC
```

Sources: [index.js:22-50](), [README.md:37-49]()

## Key Components and Interfaces

### Main Entry Points

| Component | File Path | Purpose | Interface Type |
|-----------|-----------|---------|----------------|
| CLI Interface | `bin/shuji.js` | Command line tool execution | Global CLI command |
| Programmatic API | `index.js` | Library interface | ES Module export |

### Core Processing Functions

| Function | Module | Input | Output | Purpose |
|----------|--------|-------|---------|---------|
| `handleInput` | `index.js` | `inputFilepath`, `options` | `Array<[filename, content]>` | Main API entry point |
| `findMap` | `lib/find-map.js` | File path | Sourcemap data | Locate and extract sourcemap |
| `readSources` | `lib/read-sources.js` | Sourcemap data, options | Source file mappings | Extract original sources |

Sources: [index.js:14-21](), [index.js:22-50]()

## Input and Output Flow

The system accepts various input formats and produces structured output containing the original source files.

### Input Processing

```mermaid
graph TD
    subgraph "Input_Types"
        MAP_FILES["`*.map files`<br/>Standalone sourcemaps"]
        JS_FILES["`*.js files`<br/>With sourcemap comments"]
        CSS_FILES["`*.css files`<br/>With sourcemap comments"]
        DIRECTORIES["`Directories`<br/>Recursive processing"]
    end
    
    subgraph "Input_Validation"
        FILE_DISCOVERY["`File Discovery`<br/>Pattern matching"]
        MAP_EXTRACTION["`Sourcemap Extraction`<br/>Inline or external"]
        FORMAT_VALIDATION["`Format Validation`<br/>Sourcemap structure"]
    end
    
    MAP_FILES --> FILE_DISCOVERY
    JS_FILES --> FILE_DISCOVERY
    CSS_FILES --> FILE_DISCOVERY
    DIRECTORIES --> FILE_DISCOVERY
    
    FILE_DISCOVERY --> MAP_EXTRACTION
    MAP_EXTRACTION --> FORMAT_VALIDATION
```

### Output Generation

```mermaid
graph TD
    subgraph "Source_Reconstruction"
        SOURCEMAP_PARSING["`Sourcemap Parsing`<br/>VLQ decoding"]
        SOURCE_MAPPING["`Source Mapping`<br/>Position reconstruction"]
        CONTENT_EXTRACTION["`Content Extraction`<br/>Original source code"]
    end
    
    subgraph "Output_Options"
        PRESERVE_STRUCTURE["`Preserve Structure`<br/>options.preserve"]
        FLAT_OUTPUT["`Flat Output`<br/>Default behavior"]
        VERBOSE_LOGGING["`Verbose Logging`<br/>options.verbose"]
    end
    
    SOURCEMAP_PARSING --> SOURCE_MAPPING
    SOURCE_MAPPING --> CONTENT_EXTRACTION
    CONTENT_EXTRACTION --> PRESERVE_STRUCTURE
    CONTENT_EXTRACTION --> FLAT_OUTPUT
    VERBOSE_LOGGING --> SOURCEMAP_PARSING
```

Sources: [index.js:27-41](), [README.md:42-48]()

## Runtime Requirements and Dependencies

The system requires Node.js version 22.11.0 or higher and depends on three main external libraries:

- **`source-map@0.7.4`**: Provides sourcemap parsing and VLQ decoding capabilities
- **`fs-extra@11.3.0`**: Enhanced file system operations with promise support
- **`optionator@0.9.4`**: Command line argument parsing and validation

The tool supports ES Module syntax and requires the `"type": "module"` configuration in `package.json`.

Sources: [package.json:6](), [package.json:37-38](), [package.json:41-44]()

---

