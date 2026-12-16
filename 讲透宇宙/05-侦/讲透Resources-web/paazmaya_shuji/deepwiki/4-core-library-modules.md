<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 4 Core Library Modules · fetched 2026-11-16 -->

# Core Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/find-files.js](lib/find-files.js)
- [lib/find-map.js](lib/find-map.js)
- [lib/read-sources.js](lib/read-sources.js)
- [lib/write-sources.js](lib/write-sources.js)

</details>



The core library modules in the `/lib` directory provide the fundamental data processing capabilities for extracting original source files from sourcemaps. These four modules work together in a sequential pipeline to discover, locate, extract, and write source files.

For detailed documentation of individual modules, see [File Discovery](#4.1), [Sourcemap Location](#4.2), [Source Extraction](#4.3), and [File Writing](#4.4).

## Module Architecture Overview

The core library consists of four specialized modules that handle distinct phases of the sourcemap extraction process:

Module Architecture and Data Flow
```mermaid
graph TD
    FF["find-files.js<br/>findFiles()"] --> FM["find-map.js<br/>findMap()"]
    FM --> RS["read-sources.js<br/>readSources()"]
    RS --> WS["write-sources.js<br/>writeSources()"]
    
    subgraph "Input Processing"
        INPUT["Input Files/Directories"] --> FF
    end
    
    subgraph "Sourcemap Processing" 
        FM --> SMC["SourceMapConsumer"]
        SMC --> RS
    end
    
    subgraph "Output Generation"
        WS --> OUTPUT["Extracted Source Files"]
    end
    
    subgraph "Utilities"
        CLEAN["cleanFileName()"]
        RS --> CLEAN
    end
```

Sources: [lib/find-files.js:22-47](), [lib/find-map.js:32-93](), [lib/read-sources.js:32-73](), [lib/write-sources.js:19-45]()

## Core Module Functions

| Module | Primary Function | Input | Output | Dependencies |
|--------|------------------|-------|--------|--------------|
| `find-files.js` | `findFiles(filepath, matcher)` | File path, RegExp matcher | Array of matching file paths | `node:fs`, `node:path` |
| `find-map.js` | `findMap(filepath, options)` | File path, options object | Sourcemap contents or `false` | `node:fs`, `node:path` |
| `read-sources.js` | `readSources(input, options)` | Sourcemap contents, options | Map of filenames to source contents | `source-map`, `node:path` |
| `write-sources.js` | `writeSources(filename, content, outdir, options)` | Filename, content, output directory, options | File system write operation | `fs-extra`, `node:path` |

Sources: [lib/find-files.js:14-21](), [lib/find-map.js:20-31](), [lib/read-sources.js:24-31](), [lib/write-sources.js:19]()

## Processing Pipeline Data Flow

Core Library Processing Pipeline
```mermaid
flowchart LR
    subgraph "File Discovery Phase"
        PATHS["File Paths"] --> MATCHER["RegExp Matcher"]
        MATCHER --> FILTERED["Filtered File List"]
    end
    
    subgraph "Sourcemap Location Phase" 
        FILTERED --> MAPCHECK["Map File Check"]
        MAPCHECK --> INLINE["Inline Sourcemap<br/>BASE64/URL Encoded"]
        MAPCHECK --> EXTERNAL["External .map File"]
        INLINE --> MAPDATA["Sourcemap Data"]
        EXTERNAL --> MAPDATA
    end
    
    subgraph "Source Extraction Phase"
        MAPDATA --> CONSUMER["SourceMapConsumer"]
        CONSUMER --> SOURCES["consumer.sources"]
        SOURCES --> CONTENTS["sourceContentFor()"]
        CONTENTS --> SOURCEMAP["filename → content Map"]
    end
    
    subgraph "File Writing Phase"
        SOURCEMAP --> ENSURE["ensureDirSync()"]
        ENSURE --> EXISTS["File Exists Check"]
        EXISTS --> WRITE["writeFileSync()"]
    end
```

Sources: [lib/find-files.js:35-46](), [lib/find-map.js:39-86](), [lib/read-sources.js:34-68](), [lib/write-sources.js:31-44]()

## Module Integration Patterns

The modules follow specific integration patterns that enable flexible usage across both CLI and programmatic interfaces:

### Sequential Processing Pattern
Each module accepts well-defined inputs and produces outputs that serve as inputs to the next module in the pipeline. This design enables:
- Independent testing of each module
- Flexible composition for different use cases  
- Clear separation of concerns

### Options Threading Pattern
All modules accept an `options` parameter that controls behavior:
- `verbose`: Controls logging output [lib/find-map.js:34](), [lib/read-sources.js:38-44](), [lib/write-sources.js:27-29]()
- `preserve`: Controls whether to maintain original folder structure [lib/read-sources.js:51-53]()

### Error Handling Pattern
Each module implements consistent error handling:
- File access errors are caught and logged [lib/find-files.js:29-33](), [lib/find-map.js:76-83]()
- Write operations include existence checks and error recovery [lib/write-sources.js:33-44]()
- Invalid or missing sourcemap data returns predictable fallback values [lib/find-map.js:92]()

Sources: [lib/find-files.js:26-33](), [lib/find-map.js:33-35](), [lib/read-sources.js:32](), [lib/write-sources.js:19]()

## External Dependencies

The core modules leverage both Node.js built-ins and external libraries:

Module Dependencies and External Integrations
```mermaid
graph TB
    subgraph "Core Modules"
        FF["find-files.js"]
        FM["find-map.js"] 
        RS["read-sources.js"]
        WS["write-sources.js"]
    end
    
    subgraph "Node.js Built-ins"
        NODEFS["node:fs"]
        NODEPATH["node:path"]
    end
    
    subgraph "External Libraries"
        SOURCEMAP["source-map<br/>SourceMapConsumer"]
        FSEXTRA["fs-extra<br/>ensureDirSync, writeFileSync"]
    end
    
    FF --> NODEFS
    FF --> NODEPATH
    FM --> NODEFS  
    FM --> NODEPATH
    RS --> NODEPATH
    RS --> SOURCEMAP
    WS --> NODEPATH
    WS --> FSEXTRA
```

Sources: [lib/find-files.js:11-12](), [lib/find-map.js:11-12](), [lib/read-sources.js:11-15](), [lib/write-sources.js:11-13]()

## Key Algorithms and Utilities

### File Pattern Matching
The `findFiles` function uses recursive directory traversal with RegExp-based filtering [lib/find-files.js:35-46](). This enables flexible file discovery based on filename patterns.

### Sourcemap Detection
The `findMap` function implements multiple sourcemap detection strategies using regular expressions:
- Direct `.map` file detection: `MATCH_MAP` [lib/find-map.js:14]()
- Inline base64 sourcemaps: `FIND_SOURCE_BASE64` [lib/find-map.js:17]()
- External file references: `FIND_SOURCE_FILE` [lib/find-map.js:16]()

### Filename Sanitization  
The `cleanFileName` utility removes unsafe characters and normalizes paths [lib/read-sources.js:17-22](), ensuring safe file system operations.

Sources: [lib/find-files.js:22-47](), [lib/find-map.js:14-18](), [lib/read-sources.js:17-22]()

---

