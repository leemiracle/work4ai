<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 2 Architecture · fetched 2026-11-16 -->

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

