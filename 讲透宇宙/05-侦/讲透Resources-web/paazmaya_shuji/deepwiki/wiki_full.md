# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/shuji.js](bin/shuji.js)
- [package.json](package.json)
- [tests/cli_test.js](tests/cli_test.js)

</details>



This document provides step-by-step instructions for installing, configuring, and using shuji to extract original JavaScript and CSS source files from sourcemaps. It covers both command-line usage and programmatic integration patterns.

For detailed information about the internal architecture and processing pipeline, see [Architecture](#3). For comprehensive documentation of individual library modules, see [Core Library Modules](#4).

## System Requirements

shuji requires Node.js version 22.11.0 or higher, which corresponds to the current Long Term Support (LTS) release. This requirement is enforced in [package.json:38]().

**Supported Platforms:**
- Linux (primary development platform)
- Windows (tested via AppVeyor CI)
- macOS (Node.js LTS compatible)

**Dependencies:**
The tool relies on three core external libraries as defined in [package.json:41-44]():
- `source-map` (0.7.4) - Mozilla's sourcemap parsing library
- `fs-extra` (11.3.0) - Enhanced file system operations
- `optionator` (0.9.4) - Command-line argument parsing

Sources: [package.json:37-44](), [README.md:31]()

## Installation

### Global Installation (Recommended for CLI Usage)

Install shuji globally to use it as a command-line tool:

```bash
npm install --global shuji
```

This makes the `shuji` command available system-wide. The binary is configured in [package.json:7-9]() and points to [bin/shuji.js]().

### Local Installation (For Programmatic Usage)

Install shuji as a project dependency:

```bash
npm install shuji
```

This allows you to import and use shuji programmatically in your Node.js applications via the main entry point defined in [package.json:5]().

Sources: [README.md:18-23](), [package.json:5,7-9]()

## Usage Patterns

### CLI Interface Flow

```mermaid
graph TB
    subgraph "Input Sources"
        FILES["Input Files/Directories"]
        MAPS[".map files"]
        JS[".js files with inline sourcemaps"]
        CSS[".css files with sourcemaps"]
    end
    
    subgraph "CLI Processing"
        BINARY["bin/shuji.js"]
        OPTIONATOR["optionator parser"]
        FINDFILES["findFiles()"]
        SHUJI["shuji()"]
        WRITESOURCES["writeSources()"]
    end
    
    subgraph "Output"
        EXTRACTED["Extracted Source Files"]
        FOLDER["Output Directory Structure"]
    end
    
    FILES --> BINARY
    MAPS --> BINARY
    JS --> BINARY  
    CSS --> BINARY
    
    BINARY --> OPTIONATOR
    OPTIONATOR --> FINDFILES
    FINDFILES --> SHUJI
    SHUJI --> WRITESOURCES
    WRITESOURCES --> EXTRACTED
    WRITESOURCES --> FOLDER
```

Sources: [bin/shuji.js:15-21,137-148]()

### Programmatic API Flow

```mermaid
graph LR
    subgraph "Application Code"
        IMPORT["import shuji"]
        CALL["await shuji(filepath, options)"]
    end
    
    subgraph "Core Processing"
        FINDMAP["findMap()"]
        READSOURCES["readSources()"]
    end
    
    subgraph "Return Value"
        ARRAY["Array of [filename, content] tuples"]
    end
    
    IMPORT --> CALL
    CALL --> FINDMAP
    FINDMAP --> READSOURCES
    READSOURCES --> ARRAY
```

Sources: [index.js](), [bin/shuji.js:142]()

## Command Line Usage

### Basic File Processing

Process a single sourcemap file:

```bash
shuji file.js.map -o output-folder
```

Process all `.map` files in a directory:

```bash
shuji src/ -o extracted-sources/
```

### Common Command Line Options

The CLI options are defined in [bin/shuji.js:26-73]() using the `optionator` library:

| Option | Alias | Default | Description |
|--------|-------|---------|-------------|
| `--output-dir` | `-o` | `.` | Output directory for extracted sources |
| `--preserve` | `-p` | `false` | Preserve original folder structure |
| `--match` | `-M` | `\.map$` | RegExp pattern for file filtering |
| `--verbose` | `-v` | `false` | Enable detailed processing output |
| `--help` | `-h` | - | Display usage instructions |
| `--version` | `-V` | - | Show version number |

### Advanced Usage Examples

**Filter specific file types:**
```bash
shuji build/ --match "\.min\.js$" -o sources/
```

**Preserve directory structure:**
```bash
shuji webpack-output/ --preserve -o reconstructed/ -v
```

**Process with verbose output:**
```bash
shuji dist/ -v -o extracted/
```

The CLI processing flow begins at [bin/shuji.js:103-111]() where input arguments are validated and file lists are generated using `findFiles()`.

Sources: [README.md:25-51](), [bin/shuji.js:26-73,103-148]()

## Programmatic Usage

### Basic API Usage

The main programmatic interface is exposed through [index.js]():

```javascript
import shuji from 'shuji';

// Process a sourcemap file
const sourceFiles = await shuji('path/to/file.js.map', options);

// sourceFiles is an array of [filename, content] tuples
sourceFiles.forEach(([filename, content]) => {
  console.log(`Extracted: ${filename}`);
  // Handle the extracted source content
});
```

### Options Object

The options parameter accepts the same configuration used by the CLI:

```javascript
const options = {
  verbose: true,      // Enable detailed logging
  preserve: false,    // Preserve folder structure
  match: '\\.map$'    // File matching pattern
};

const sources = await shuji(inputPath, options);
```

### Integration Example

```javascript
import shuji from 'shuji';
import { writeFileSync } from 'fs';
import { join } from 'path';

async function extractSources(sourcemapPath, outputDir) {
  try {
    const sources = await shuji(sourcemapPath, { verbose: true });
    
    for (const [filename, content] of sources) {
      const outputPath = join(outputDir, filename);
      writeFileSync(outputPath, content);
      console.log(`Extracted: ${filename}`);
    }
  } catch (error) {
    console.error('Extraction failed:', error.message);
  }
}
```

The programmatic API internally uses the same core modules as the CLI: `findMap()` from [lib/find-map.js]() and `readSources()` from [lib/read-sources.js]().

Sources: [index.js](), [bin/shuji.js:142-146]()

## Common Use Cases

### Development Workflow Integration

**Build Process Integration:**
```bash
# Extract sources after build for debugging
npm run build && shuji dist/ -o debug-sources/ -v
```

**CI/CD Pipeline Usage:**
```bash
# Validate sourcemap integrity in CI
shuji build/*.map -o /tmp/validation/
```

### Debugging Minified Code

**Extract from inline sourcemaps:**
```bash
shuji production.min.js -o debug/ -M "\.min\.js$"
```

**Batch processing webpack bundles:**
```bash
shuji webpack-bundles/ --preserve -o original-sources/ -v
```

### Programmatic Integration Patterns

**Webpack Plugin Integration:**
```javascript
class SourceExtractionPlugin {
  apply(compiler) {
    compiler.hooks.afterEmit.tapAsync('SourceExtraction', async (compilation, callback) => {
      const sources = await shuji('dist/bundle.js.map');
      // Process extracted sources...
      callback();
    });
  }
}
```

**Build Tool Integration:**
```javascript
import shuji from 'shuji';
import { glob } from 'glob';

async function processAllSourcemaps() {
  const maps = await glob('**/*.map');
  
  for (const mapFile of maps) {
    const sources = await shuji(mapFile, { verbose: true });
    // Handle extracted sources...
  }
}
```

Sources: [tests/cli_test.js:59-96](), [README.md:25-29]()

## Error Handling

### Common CLI Errors

The CLI validates inputs at [bin/shuji.js:103-111]() and provides specific error messages:

- **File not found:** `Error: File "filename" not found`
- **No valid input files:** `Error: No valid input files given`
- **Invalid arguments:** Handled by `optionator` parser

### Programmatic Error Handling

```javascript
try {
  const sources = await shuji('invalid-file.map');
} catch (error) {
  if (error.message.includes('ENOENT')) {
    console.error('Sourcemap file not found');
  } else if (error.message.includes('Invalid sourcemap')) {
    console.error('Malformed sourcemap data');
  } else {
    console.error('Unexpected error:', error.message);
  }
}
```

Sources: [bin/shuji.js:77-83,104-121]()

## Next Steps

- For detailed architecture information, see [Architecture](#3)
- For CLI-specific documentation, see [CLI Interface](#3.2)  
- For programmatic API details, see [Programmatic API](#3.3)
- For development and testing, see [Development](#6)

Sources: [README.md:16-96](), [package.json](), [bin/shuji.js]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/shuji.js](bin/shuji.js)
- [index.js](index.js)
- [lib/find-files.js](lib/find-files.js)
- [lib/find-map.js](lib/find-map.js)
- [lib/read-sources.js](lib/read-sources.js)
- [lib/write-sources.js](lib/write-sources.js)

</details>



This document explains the overall system architecture of shuji, detailing how the different components work together to process sourcemaps and extract original source files. It covers the system's modular design, data flow patterns, and the integration points between core modules.

For specific implementation details of individual modules, see [Core Library Modules](#4). For CLI usage patterns, see [CLI Interface](#3.2). For programmatic usage, see [Programmatic API](#3.3).

## System Overview

Shuji implements a dual-interface architecture that provides both command-line and programmatic access to sourcemap processing functionality. The system follows a modular pipeline design where each processing stage is handled by a specialized module.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["bin/shuji.js"]
        API["index.js"]
    end
    
    subgraph "Core Processing Modules"
        FindFiles["lib/find-files.js<br/>findFiles()"]
        FindMap["lib/find-map.js<br/>findMap()"]
        ReadSources["lib/read-sources.js<br/>readSources()"]
        WriteSources["lib/write-sources.js<br/>writeSources()"]
    end
    
    subgraph "External Libraries"
        Optionator["optionator<br/>optsParser"]
        SourceMap["source-map<br/>SourceMapConsumer"]
        FsExtra["fs-extra<br/>File Operations"]
    end
    
    CLI --> FindFiles
    CLI --> FindMap
    CLI --> ReadSources
    CLI --> WriteSources
    CLI --> Optionator
    
    API --> FindMap
    API --> ReadSources
    
    FindMap --> SourceMap
    ReadSources --> SourceMap
    WriteSources --> FsExtra
    
    style CLI fill:#f9f9f9
    style API fill:#f9f9f9
    style ReadSources fill:#e8f4fd
```

**System Architecture Overview**

The architecture separates concerns into distinct layers: entry points handle user interfaces, core modules implement processing logic, and external libraries provide specialized functionality.

Sources: [bin/shuji.js:1-149](), [index.js:1-53](), [lib/find-files.js:1-49](), [lib/find-map.js:1-96](), [lib/read-sources.js:1-76](), [lib/write-sources.js:1-47]()

## Data Processing Pipeline

The core data processing follows a linear pipeline where each stage transforms the input for the next stage. The pipeline can be initiated from either the CLI or programmatic interface.

```mermaid
flowchart LR
    Input["Input Files<br/>(.map, .js, .css)"] --> FindFiles["findFiles()<br/>File Discovery"]
    FindFiles --> FileList["File List Array"]
    FileList --> ProcessLoop["Processing Loop"]
    
    ProcessLoop --> FindMap["findMap()<br/>Sourcemap Location"]
    FindMap --> MapContent["Sourcemap JSON"]
    MapContent --> ReadSources["readSources()<br/>Source Extraction"]
    ReadSources --> SourceArray["[filename, content] pairs"]
    SourceArray --> WriteSources["writeSources()<br/>File Writing"]
    WriteSources --> Output["Extracted Source Files"]
    
    subgraph "Processing Options"
        Verbose["opts.verbose"]
        Preserve["opts.preserve"]
        Match["opts.match RegExp"]
        OutputDir["opts.outputDir"]
    end
    
    Verbose --> FindMap
    Verbose --> ReadSources
    Verbose --> WriteSources
    Preserve --> ReadSources
    Match --> FindFiles
    OutputDir --> WriteSources
```

**Core Data Processing Flow**

The pipeline processes files through distinct stages: discovery, sourcemap location, source extraction, and file writing. Options control behavior at each stage.

Sources: [bin/shuji.js:137-148](), [index.js:22-50](), [lib/find-files.js:22-47](), [lib/find-map.js:32-93](), [lib/read-sources.js:32-73](), [lib/write-sources.js:19-45]()

## Module Interaction Graph

The following diagram shows how the core modules interact with each other and their dependencies on Node.js built-ins and external libraries.

```mermaid
graph TB
    subgraph "CLI Implementation"
        BinShuji["bin/shuji.js<br/>CLI Entry Point"]
        OptsParser["optsParser<br/>(optionator instance)"]
        ProcessArgv["process.argv parsing"]
    end
    
    subgraph "API Implementation"  
        IndexJs["index.js<br/>handleInput()"]
    end
    
    subgraph "File Discovery"
        FindFilesFunc["findFiles(filepath, matcher)"]
        FsStatSync["fs.statSync()"]
        FsReaddirSync["fs.readdirSync()"]
    end
    
    subgraph "Sourcemap Processing"
        FindMapFunc["findMap(filepath, options)"]
        MapRegexes["MATCH_MAP, FIND_SOURCE_*"]
        FsReadFileSync["fs.readFileSync()"]
    end
    
    subgraph "Source Extraction"
        ReadSourcesFunc["readSources(input, options)"]
        SourceMapConsumer["SourceMapConsumer"]
        CleanFileName["cleanFileName()"]
    end
    
    subgraph "Output Generation"
        WriteSourcesFunc["writeSources(filename, content, outdir, options)"]
        FsExtra["fs-extra operations"]
        EnsureDirSync["fs.ensureDirSync()"]
    end
    
    BinShuji --> OptsParser
    BinShuji --> FindFilesFunc
    BinShuji --> IndexJs
    BinShuji --> WriteSourcesFunc
    
    IndexJs --> FindMapFunc
    IndexJs --> ReadSourcesFunc
    
    FindFilesFunc --> FsStatSync
    FindFilesFunc --> FsReaddirSync
    
    FindMapFunc --> MapRegexes
    FindMapFunc --> FsReadFileSync
    
    ReadSourcesFunc --> SourceMapConsumer
    ReadSourcesFunc --> CleanFileName
    
    WriteSourcesFunc --> FsExtra
    WriteSourcesFunc --> EnsureDirSync
```

**Module Interaction and Dependencies**

Each module has specific responsibilities and dependencies. The CLI orchestrates the full pipeline while the API provides a simplified interface for programmatic use.

Sources: [bin/shuji.js:15-21](), [bin/shuji.js:137-148](), [index.js:11-12](), [index.js:27-42](), [lib/find-files.js:26-39](), [lib/find-map.js:37-86](), [lib/read-sources.js:13-15](), [lib/read-sources.js:34-68](), [lib/write-sources.js:13-31]()

## CLI Processing Flow

The CLI implementation in `bin/shuji.js` provides the complete file processing workflow with extensive option handling and validation.

```mermaid
flowchart TD
    Start["CLI Startup"] --> ParseArgs["optsParser.parse(process.argv)"]
    ParseArgs --> CheckHelp{"opts.help || opts.version?"}
    CheckHelp -->|Yes| ShowHelp["Display Help/Version"]
    CheckHelp -->|No| ValidateInput["Validate Input Files"]
    
    ValidateInput --> BuildFileList["Build fileList using findFiles()"]
    BuildFileList --> CheckFiles{"fileList.length > 0?"}
    CheckFiles -->|No| ExitError["Exit with Error"]
    CheckFiles -->|Yes| SetupOutput["Setup outputDir"]
    
    SetupOutput --> ProcessLoop["forEach(inputFilepath)"]
    ProcessLoop --> CallShuji["await shuji(inputFilepath, opts)"]
    CallShuji --> WriteLoop["forEach([filename, content])"]
    WriteLoop --> CallWrite["writeSources(filename, content, outdir, opts)"]
    
    ShowHelp --> Exit["process.exit()"]
    ExitError --> Exit
    CallWrite --> ProcessLoop
```

**CLI Processing Workflow**

The CLI handles argument parsing, input validation, file discovery, and orchestrates the complete processing pipeline with proper error handling.

Sources: [bin/shuji.js:77-83](), [bin/shuji.js:94-97](), [bin/shuji.js:103-121](), [bin/shuji.js:137-148]()

## Configuration and Options Processing

The system uses a comprehensive options system that affects behavior throughout the processing pipeline.

| Option | Type | Default | Affects Modules | Purpose |
|--------|------|---------|-----------------|---------|
| `verbose` | Boolean | false | All modules | Enable detailed logging |
| `preserve` | Boolean | false | `readSources` | Maintain original folder structure |
| `match` | String | `\\.map$` | `findFiles` | File filtering regex |
| `outputDir` | String | `.` | `writeSources` | Output directory path |

```mermaid
graph LR
    OptsParser["optsParser<br/>(optionator)"] --> OptsObject["opts object"]
    OptsObject --> VerboseOpt["opts.verbose"]
    OptsObject --> PreserveOpt["opts.preserve"] 
    OptsObject --> MatchOpt["opts.match"]
    OptsObject --> OutputOpt["opts.outputDir"]
    
    VerboseOpt --> FindMapVerbose["findMap() logging"]
    VerboseOpt --> ReadSourcesVerbose["readSources() logging"]
    VerboseOpt --> WriteSourcesVerbose["writeSources() logging"]
    
    PreserveOpt --> ReadSourcesPreserve["source path preservation"]
    MatchOpt --> FindFilesMatch["MATCH_FILE RegExp"]
    OutputOpt --> WriteSourcesOutput["output path resolution"]
```

**Options Flow and Impact**

Options configured through the CLI are passed down to affect behavior in specific processing modules.

Sources: [bin/shuji.js:26-73](), [bin/shuji.js:100](), [index.js:34-41](), [lib/read-sources.js:38-45](), [lib/read-sources.js:51-53](), [lib/write-sources.js:27-29]()

---

# Page: Core Processing Pipeline

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [lib/find-map.js](lib/find-map.js)
- [lib/read-sources.js](lib/read-sources.js)
- [lib/write-sources.js](lib/write-sources.js)

</details>



## Purpose and Scope

This document details the core data processing pipeline that transforms input files containing sourcemaps into extracted original source files. The pipeline consists of four sequential processing stages: sourcemap location, source extraction, and optional file writing. This covers the essential data transformation flow from input to output.

For information about the command-line interface that orchestrates this pipeline, see [CLI Interface](#3.2). For details about the programmatic API wrapper, see [Programmatic API](#3.3). For comprehensive documentation of individual processing modules, see [Core Library Modules](#4).

## Pipeline Overview

The core processing pipeline implements a linear data transformation flow that processes sourcemap-containing files to reconstruct original source code. The pipeline consists of three primary processing stages coordinated by the main API entry point.

```mermaid
flowchart TD
    A["Input File"] --> B["handleInput()"]
    B --> C["findMap()"]
    C --> D["readSources()"]
    D --> E["writeSources()"]
    E --> F["Output Files"]
    
    B --> G["Options Processing"]
    G --> C
    G --> D
    G --> E
    
    C --> H["Sourcemap Data"]
    H --> D
    D --> I["Source Map"]
    I --> E
```

**Pipeline Orchestration Flow**

The `handleInput` function in [index.js:22-50]() serves as the primary orchestrator that coordinates the entire pipeline execution with error handling and logging.

Sources: [index.js:22-50]()

## Processing Stages

### Stage 1: Input Processing and Validation

The pipeline begins with input validation and options processing in the `handleInput` function. This stage handles file path validation and prepares configuration options for downstream processing.

```mermaid
flowchart LR
    A["inputFilepath"] --> B["handleInput()"]
    A2["options"] --> B
    B --> C["options.verbose"]
    B --> D["options.preserve"]
    C --> E["Console Logging"]
    D --> F["File Structure Control"]
    B --> G["findMap() Call"]
```

**Input Processing Details**

The input processing validates the file path and normalizes options before passing control to the sourcemap location stage:

- File path validation occurs at [index.js:24]()
- Options normalization happens at [index.js:35-41]()
- Error handling for invalid inputs at [index.js:28-32]()

Sources: [index.js:22-32](), [index.js:35-41]()

### Stage 2: Sourcemap Location and Extraction  

The `findMap` function locates sourcemap data from three possible sources: standalone `.map` files, inline Base64-encoded data, or external file references within JavaScript/CSS files.

```mermaid
flowchart TD
    A["Input File"] --> B["findMap()"]
    B --> C{"File Extension Check"}
    C -->|".map"| D["Return File Contents"]
    C -->|".js/.css"| E["Parse Source File"]
    E --> F{"Sourcemap Type"}
    F -->|"Base64"| G["FIND_SOURCE_BASE64"]
    F -->|"URL Encoded"| H["FIND_SOURCE_UENC"]  
    F -->|"External File"| I["FIND_SOURCE_FILE"]
    G --> J["Buffer.from(base64)"]
    H --> K["Buffer.from(ascii)"]
    I --> L["fs.readFileSync()"]
    J --> M["Sourcemap Content"]
    K --> M
    L --> M
    D --> M
```

**Sourcemap Detection Patterns**

The module uses three regex patterns to identify different sourcemap embedding methods:

- `MATCH_MAP` at [lib/find-map.js:14]() for `.map` file detection
- `FIND_SOURCE_BASE64` at [lib/find-map.js:17]() for inline Base64 sourcemaps
- `FIND_SOURCE_FILE` at [lib/find-map.js:16]() for external sourcemap file references

Sources: [lib/find-map.js:14-18](), [lib/find-map.js:32-93]()

### Stage 3: Source Extraction and Reconstruction

The `readSources` function processes the sourcemap data using the `SourceMapConsumer` to extract original source file contents and reconstruct the source file structure.

```mermaid
flowchart TD
    A["Sourcemap Content"] --> B["SourceMapConsumer()"]
    B --> C["consumer.sources"]
    C --> D["forEach() Processing"]
    D --> E{"options.preserve"}
    E -->|true| F["Use Full Path"]
    E -->|false| G["path.basename()"]
    F --> H["cleanFileName()"]
    G --> H
    H --> I["consumer.sourceContentFor()"]
    I --> J{"Contents Available"}
    J -->|"null"| K["Skip Source"]
    J -->|"valid"| L["Add to Map"]
    L --> M["Source Map Object"]
    K --> D
    D --> N["consumer.destroy()"]
    N --> M
```

**Source Processing Logic**

The source extraction process handles file path preservation and content retrieval:

- Source iteration occurs at [lib/read-sources.js:47-68]()
- File path processing at [lib/read-sources.js:51-53]()
- Content extraction at [lib/read-sources.js:57]()
- Path cleaning function at [lib/read-sources.js:17-22]()

Sources: [lib/read-sources.js:32-73](), [lib/read-sources.js:17-22]()

### Stage 4: File Output Generation

The `writeSources` function handles the final stage by writing extracted source contents to the filesystem with directory structure creation and conflict resolution.

```mermaid
flowchart TD
    A["filename"] --> B["writeSources()"]
    A2["content"] --> B
    A3["outdir"] --> B
    B --> C["filename.replace(AFTER_QUESTION)"]
    C --> D["path.join(outdir, filename)"]
    D --> E["fs.ensureDirSync()"]
    E --> F{"fs.existsSync()"}
    F -->|true| G["Skip - File Exists"]
    F -->|false| H["fs.writeFileSync()"]
    H --> I["Success"]
    H --> J["Error Handling"]
```

**File Writing Operations**

The writing process includes safety checks and directory management:

- Query parameter removal at [lib/write-sources.js:20]()
- Output path construction at [lib/write-sources.js:22]()
- Directory creation at [lib/write-sources.js:31]()
- Conflict detection at [lib/write-sources.js:33-35]()

Sources: [lib/write-sources.js:19-44]()

## Data Flow and State Management

The pipeline maintains minimal state, passing data through function parameters and return values. Each stage produces output that serves as input for the subsequent stage.

| Stage | Input | Output | State |
|-------|-------|--------|-------|
| Input Processing | File path, options | Validated parameters | Stateless |
| Sourcemap Location | File path | Sourcemap string | File system reads |
| Source Extraction | Sourcemap string | Source map object | SourceMapConsumer |
| File Writing | Source map, output directory | Written files | File system writes |

**Pipeline Data Types**

- Input: `string` (file path) + `object` (options)
- Intermediate: `string` (sourcemap content) → `object` (source map)
- Output: `Array` (source file entries) or written files

Sources: [index.js:43-49](), [lib/read-sources.js:36](), [lib/write-sources.js:19]()

## Error Handling and Recovery

The pipeline implements error handling at each stage with informative error messages and graceful degradation.

```mermaid
flowchart TD
    A["Pipeline Stage"] --> B{"Error Occurred"}
    B -->|"findMap fails"| C["Return empty array"]
    B -->|"readSources fails"| D["Log error + continue"]
    B -->|"writeSources fails"| E["Log error + skip file"]
    B -->|"No errors"| F["Continue Pipeline"]
    C --> G["Pipeline Termination"]
    D --> H["Partial Success"]
    E --> H
    F --> I["Pipeline Success"]
```

**Error Recovery Mechanisms**

- Sourcemap not found: [index.js:28-32]()
- No sources extracted: [index.js:45-47]()
- File write failures: [lib/write-sources.js:40-43]()
- Source content unavailable: [lib/read-sources.js:59-65]()

Sources: [index.js:28-32](), [index.js:45-47](), [lib/write-sources.js:37-44](), [lib/read-sources.js:59-65]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/shuji.js](bin/shuji.js)
- [tests/cli_test.js](tests/cli_test.js)

</details>



This document covers the command-line interface implementation for shuji, including option parsing, execution flow, and file processing coordination. The CLI serves as the primary user interface for the tool, handling argument validation, file discovery, and orchestrating the sourcemap extraction pipeline.

For information about the programmatic API, see [Programmatic API](#3.3). For details about the core processing modules called by the CLI, see [Core Library Modules](#4).

## Command Line Options

The CLI interface is implemented using the `optionator` library and provides the following options:

| Option | Alias | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--help` | `-h` | Boolean | false | Display help and usage instructions |
| `--version` | `-V` | Boolean | false | Show version number |
| `--verbose` | `-v` | Boolean | false | Enable verbose output during processing |
| `--output-dir` | `-o` | String | `.` | Specify output directory for extracted sources |
| `--preserve` | `-p` | Boolean | false | Preserve original folder structure in output |
| `--match` | `-M` | String | `\\.map$` | Regular expression for file filtering |

**Sources:** [bin/shuji.js:26-73]()

## CLI Architecture and Execution Flow

### CLI Option Parsing Structure

```mermaid
flowchart TD
    A["process.argv"] --> B["optionator.parse()"]
    B --> C{"Parsing Success?"}
    C -->|No| D["console.error()"]
    D --> E["process.exit(1)"]
    C -->|Yes| F["opts object"]
    F --> G{"opts.version?"}
    G -->|Yes| H["console.log(pkg.version)"]
    H --> I["process.exit()"]
    G -->|No| J{"opts.help || opts._.length === 0?"}
    J -->|Yes| K["optsParser.generateHelp()"]
    K --> L["process.exit()"]
    J -->|No| M["Continue to file processing"]
```

**Sources:** [bin/shuji.js:75-97]()

### File Processing Pipeline

```mermaid
flowchart LR
    A["CLI Arguments"] --> B["MATCH_FILE RegExp"]
    B --> C["findFiles()"]
    C --> D["fileList array"]
    D --> E["fs.ensureDirSync(outputDir)"]
    E --> F["fileList.forEach()"]
    F --> G["shuji(inputFilepath, opts)"]
    G --> H["sourceFiles array"]
    H --> I["writeSources()"]
    I --> J["Extracted source files"]
    
    subgraph "Per-file processing"
        G
        H
        I
    end
```

**Sources:** [bin/shuji.js:100-148]()

## Option Parsing Implementation

The CLI uses the `optionator` library to define and parse command line arguments. The configuration is defined as a structured object:

### Optionator Configuration

```mermaid
graph TB
    A["optsParser"] --> B["prepend: Usage string"]
    A --> C["append: Version string"]
    A --> D["options array"]
    D --> E["help option"]
    D --> F["version option"]
    D --> G["verbose option"]
    D --> H["output-dir option"]
    D --> I["preserve option"]
    D --> J["match option"]
    
    E --> E1["alias: 'h'"]
    E --> E2["type: 'Boolean'"]
    F --> F1["alias: 'V'"]
    F --> F2["type: 'Boolean'"]
    G --> G1["alias: 'v'"]
    G --> G2["type: 'Boolean'"]
    H --> H1["alias: 'o'"]
    H --> H2["type: 'String'"]
    I --> I1["alias: 'p'"]
    I --> I2["type: 'Boolean'"]
    J --> J1["alias: 'M'"]
    J --> J2["type: 'String'"]
```

**Sources:** [bin/shuji.js:26-73]()

## File Discovery and Processing

The CLI coordinates file discovery and processing through several key operations:

### File Validation and Discovery Flow

```mermaid
sequenceDiagram
    participant CLI as "bin/shuji.js"
    participant FS as "fs.existsSync()"
    participant FF as "findFiles()"
    participant RE as "MATCH_FILE RegExp"
    
    CLI->>+FS: Check each opts._ item exists
    FS-->>-CLI: Boolean result
    alt File exists
        CLI->>+FF: findFiles(item, MATCH_FILE)
        FF->>+RE: Apply regex filter
        RE-->>-FF: Matching files
        FF-->>-CLI: Filtered file list
    else File missing
        CLI->>CLI: console.error() and continue
    end
```

**Sources:** [bin/shuji.js:100-111]()

### Output Directory Management

The CLI handles output directory creation and structure preservation:

```mermaid
flowchart TD
    A["outputDir = path.resolve(opts.outputDir)"] --> B{"fs.existsSync(outputDir)?"}
    B -->|No| C["fs.ensureDirSync(outputDir)"]
    B -->|Yes| D["Continue processing"]
    C --> D
    D --> E["For each input file"]
    E --> F["outdir = path.join(outputDir, path.dirname(inputFilepath))"]
    F --> G["fs.ensureDirSync(outdir)"]
    G --> H["Process file with shuji()"]
```

**Sources:** [bin/shuji.js:123-146]()

## Error Handling and Validation

The CLI implements several error handling mechanisms:

### Error Conditions

| Error Type | Condition | Action | Exit Code |
|------------|-----------|--------|-----------|
| Argument parsing error | Invalid CLI options | `console.error()` | 1 |
| File not found | Input file doesn't exist | `console.error()` and continue | - |
| No valid files | Empty file list after filtering | `console.error()` | 1 |

**Sources:** [bin/shuji.js:80-83](), [bin/shuji.js:104-106](), [bin/shuji.js:117-121]()

## Verbose Output Integration

When the `--verbose` flag is enabled, the CLI provides detailed processing information:

### Verbose Output Points

```mermaid
graph TD
    A["opts.verbose check"] --> B["Total files count"]
    A --> C["Output directory path"]
    A --> D["Directory creation notices"]
    A --> E["Per-file processing status"]
    
    B --> F["console.log(fileList.length)"]
    C --> G["console.log(outputDir)"]
    D --> H["Console message for mkdir"]
    E --> I["Passed to core modules"]
```

**Sources:** [bin/shuji.js:113-114](), [bin/shuji.js:125-126](), [bin/shuji.js:130-132]()

## Integration with Core Modules

The CLI serves as the orchestration layer, importing and coordinating calls to core library modules:

### Module Import and Usage

```mermaid
graph LR
    A["bin/shuji.js"] --> B["import shuji from '../index.js'"]
    A --> C["import writeSources from '../lib/write-sources.js'"]
    A --> D["import findFiles from '../lib/find-files.js'"]
    
    B --> E["shuji(inputFilepath, opts)"]
    C --> F["writeSources(filename, content, outdir, opts)"]
    D --> G["findFiles(item, MATCH_FILE)"]
```

**Sources:** [bin/shuji.js:18-20](), [bin/shuji.js:109](), [bin/shuji.js:142](), [bin/shuji.js:145]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [tests/index_test.js](tests/index_test.js)

</details>



The programmatic API provides a JavaScript interface for integrating shuji's sourcemap extraction functionality into other Node.js applications. This API allows developers to process sourcemap files and extract original source code programmatically without using the command-line interface.

For information about the command-line interface, see [CLI Interface](#3.2). For details about the core processing pipeline that the API utilizes, see [Core Processing Pipeline](#3.1).

## Main API Function

The programmatic API exposes a single default export function called `handleInput` that serves as the primary entry point for processing sourcemap files.

**API Function Signature**

```mermaid
graph LR
    INPUT["inputFilepath: string"] --> HANDLE_INPUT["handleInput()"]
    OPTIONS["options: object"] --> HANDLE_INPUT
    HANDLE_INPUT --> OUTPUT["Promise<Array<[string, string]>>"]
    
    subgraph "Options Properties"
        VERBOSE["verbose: boolean"]
        PRESERVE["preserve: boolean"]
    end
    
    OPTIONS --> VERBOSE
    OPTIONS --> PRESERVE
```

Sources: [index.js:14-21]()

## Function Parameters

The `handleInput` function accepts two parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputFilepath` | `string` | Path to the sourcemap file or file containing sourcemap reference |
| `options` | `object` | Configuration object controlling processing behavior |

### Options Object

The options object supports the following properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `verbose` | `boolean` | `false` | Enable detailed console output during processing |
| `preserve` | `boolean` | `false` | Preserve original folder structure in extracted sources |

Sources: [index.js:15-18](), [index.js:35-41]()

## Return Value

The function returns a Promise that resolves to an array of tuples, where each tuple contains:
- `[0]`: Source file path (string)
- `[1]`: Source file contents (string)

If no sources can be extracted, an empty array is returned.

Sources: [index.js:20](), [index.js:43-49]()

## API Processing Flow

```mermaid
flowchart TD
    START["`handleInput(inputFilepath, options)`"] --> VERBOSE_CHECK{"`options.verbose?`"}
    VERBOSE_CHECK -->|true| LOG["`console.log() processing message`"]
    VERBOSE_CHECK -->|false| FIND_MAP["`findMap(inputFilepath)`"]
    LOG --> FIND_MAP
    
    FIND_MAP --> MAP_CHECK{"`sourcemap found?`"}
    MAP_CHECK -->|false| ERROR_LOG["`console.error() sourcemap not found`"]
    ERROR_LOG --> RETURN_EMPTY["`return []`"]
    
    MAP_CHECK -->|true| READ_SOURCES["`readSources(input, options)`"]
    READ_SOURCES --> ENTRIES["`Object.entries(output)`"]
    ENTRIES --> LENGTH_CHECK{"`sourceFiles.length > 0?`"}
    
    LENGTH_CHECK -->|false| ERROR_SOURCES["`console.error() no sources`"]
    ERROR_SOURCES --> RETURN_EMPTY
    
    LENGTH_CHECK -->|true| RETURN_SOURCES["`return sourceFiles`"]
```

Sources: [index.js:22-50]()

## Core Module Integration

The programmatic API integrates with two core library modules to perform its processing:

```mermaid
graph TB
    HANDLE_INPUT["`handleInput`<br/>Main API Function"] --> FIND_MAP["`findMap`<br/>lib/find-map.js"]
    HANDLE_INPUT --> READ_SOURCES["`readSources`<br/>lib/read-sources.js"]
    
    FIND_MAP --> MAP_DATA["`Sourcemap Data`<br/>JSON or inline"]
    READ_SOURCES --> SOURCE_FILES["`Extracted Sources`<br/>Object with file contents"]
    
    subgraph "Input Processing"
        INPUT_FILE["`inputFilepath`<br/>File path string"]
        OPTIONS["`options`<br/>Configuration object"]
    end
    
    subgraph "Output Processing"
        OBJECT_ENTRIES["`Object.entries()`<br/>Convert to array of tuples"]
        FINAL_OUTPUT["`Array<[string, string]>`<br/>File paths and contents"]
    end
    
    INPUT_FILE --> FIND_MAP
    OPTIONS --> READ_SOURCES
    MAP_DATA --> READ_SOURCES
    SOURCE_FILES --> OBJECT_ENTRIES
    OBJECT_ENTRIES --> FINAL_OUTPUT
```

Sources: [index.js:11-12](), [index.js:27](), [index.js:34]()

## Error Handling

The API includes built-in error handling for common failure scenarios:

### Sourcemap Not Found
When `findMap` cannot locate a sourcemap from the input file, the function logs an error and returns an empty array.

### No Sources Extracted
When `readSources` successfully processes a sourcemap but extracts no source files, the function logs an error and returns an empty array.

### Console Output
All error messages are written to `console.error()`, while verbose output uses `console.log()`.

Sources: [index.js:28-32](), [index.js:45-47]()

## Usage Integration

The programmatic API is designed for integration into larger Node.js applications. The function is exported as the default export from the main module entry point:

```mermaid
graph LR
    APP["`Client Application`"] --> IMPORT["`import shuji from 'shuji'`"]
    IMPORT --> CALL["`await shuji(filepath, options)`"]
    CALL --> RESULT["`Array of [path, content] tuples`"]
    
    subgraph "API Module Structure"
        INDEX["`index.js`<br/>Default export: handleInput"]
        FIND_MAP_MOD["`lib/find-map.js`<br/>Named export: findMap"]
        READ_SOURCES_MOD["`lib/read-sources.js`<br/>Named export: readSources"]
    end
    
    INDEX --> FIND_MAP_MOD
    INDEX --> READ_SOURCES_MOD
```

Sources: [index.js:52](), [tests/index_test.js:13](), [tests/index_test.js:18]()

---

# Page: Core Library Modules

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

# Page: File Discovery (find-files.js)

# File Discovery (find-files.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/find-files.js](lib/find-files.js)
- [tests/fixtures/main.931f74c5.js.map](tests/fixtures/main.931f74c5.js.map)
- [tests/lib/find-files_test.js](tests/lib/find-files_test.js)

</details>



## Purpose and Scope

The `find-files.js` module provides file system discovery functionality for the shuji tool. It recursively traverses directories to locate files matching specified patterns, serving as the entry point for the sourcemap processing pipeline. This module handles the initial file collection phase before sourcemap analysis begins.

For information about sourcemap location and extraction, see [Sourcemap Location (find-map.js)](#4.2). For details about the overall processing pipeline, see [Core Processing Pipeline](#3.1).

## Function Overview

The module exports a single default function `findFiles` that performs recursive file discovery with pattern-based filtering. It accepts a starting filepath and a regular expression matcher, returning an array of matching file paths.

**Function Signature**
```javascript
findFiles(filepath, matcher) → Array<string>
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | string | Starting path (file or directory) |
| `matcher` | RegExp | Pattern for filtering filenames |
| **Returns** | Array<string> | List of matching files with full paths |

Sources: [lib/find-files.js:14-21]()

## Implementation Details

### Core Algorithm

The function implements a depth-first recursive traversal with the following logic:

```mermaid
flowchart TD
    START["findFiles(filepath, matcher)"] --> STAT["fs.statSync(filepath)"]
    STAT --> ERROR_CHECK{"Error reading file?"}
    ERROR_CHECK -->|Yes| LOG_ERROR["Log error message"] --> RETURN_EMPTY["Return empty array"]
    ERROR_CHECK -->|No| IS_DIR{"stat.isDirectory()"}
    
    IS_DIR -->|Yes| READ_DIR["fs.readdirSync(filepath)"]
    READ_DIR --> FOREACH["forEach item in directory"]
    FOREACH --> RECURSIVE["Recursive call: findFiles(path.join(filepath, item), matcher)"]
    RECURSIVE --> CONCAT["Concatenate results to files array"]
    CONCAT --> FOREACH
    
    IS_DIR -->|No| IS_FILE{"matcher.exec(filepath) && stat.isFile()"}
    IS_FILE -->|Yes| ADD_FILE["files.push(filepath)"]
    IS_FILE -->|No| SKIP["Skip file"]
    ADD_FILE --> RETURN_FILES["Return files array"]
    SKIP --> RETURN_FILES
    CONCAT --> RETURN_FILES
    RETURN_EMPTY --> END["End"]
    RETURN_FILES --> END
```

**File Discovery Algorithm Flow**

Sources: [lib/find-files.js:22-47]()

### Directory Processing

When the input path is a directory, the function:

1. Reads the directory contents using `fs.readdirSync(filepath)`
2. Iterates through each item in the directory
3. Recursively calls itself for each item with `path.join(filepath, item)`
4. Concatenates results from all recursive calls

Sources: [lib/find-files.js:35-41]()

### File Filtering

For individual files, the function applies two conditions:
- Pattern matching using `matcher.exec(filepath)`
- File type verification using `stat.isFile()`

Only files that satisfy both conditions are added to the results.

Sources: [lib/find-files.js:42-44]()

## Usage Patterns

### Pattern Matching Examples

The module supports various file patterns through regular expressions:

| Pattern | RegExp | Purpose |
|---------|--------|---------|
| Sourcemap files | `/\.map$/` | Find all `.map` files |
| Minified JavaScript | `/\.min\.js$/` | Find minified JS files |
| CSS files | `/\.css$/` | Find stylesheet files |
| All files | `/.*/` | Match any file |

Sources: [tests/lib/find-files_test.js:18-36]()

### Integration with CLI

```mermaid
graph LR
    CLI["bin/shuji.js"] --> PARSE_ARGS["Parse CLI arguments"]
    PARSE_ARGS --> BUILD_MATCHER["Build RegExp from --match option"]
    BUILD_MATCHER --> FIND_FILES["findFiles(inputPath, matcher)"]
    FIND_FILES --> FILE_LIST["Array of discovered files"]
    FILE_LIST --> NEXT_STAGE["Pass to find-map.js"]
    
    subgraph "find-files.js Module"
        FIND_FILES
        TRAVERSE["Recursive directory traversal"]
        FILTER["Pattern-based filtering"]
        FIND_FILES --> TRAVERSE
        TRAVERSE --> FILTER
        FILTER --> FILE_LIST
    end
```

**Integration with CLI and Processing Pipeline**

Sources: [lib/find-files.js:1-49]()

## Error Handling

The module implements defensive programming practices for file system operations:

### File System Errors

When `fs.statSync()` fails, the function:
1. Catches the exception using a try-catch block
2. Logs an error message to `console.error`
3. Returns an empty array to maintain function contract

```javascript
// Error handling pattern from the source
try {
  stat = fs.statSync(filepath);
} catch {
  console.error(`Filepath "${filepath}" could not be read`);
  return files;
}
```

Sources: [lib/find-files.js:26-33]()

### Non-existent Paths

The function gracefully handles non-existent paths by returning an empty array rather than throwing exceptions, allowing the calling code to continue processing other inputs.

Sources: [tests/lib/find-files_test.js:31-37]()

## Module Dependencies

```mermaid
graph TD
    FIND_FILES["findFiles function"] --> FS["node:fs"]
    FIND_FILES --> PATH["node:path"]
    
    subgraph "Node.js Built-ins"
        FS --> STAT_SYNC["fs.statSync()"]
        FS --> READ_DIR_SYNC["fs.readdirSync()"]
        PATH --> JOIN["path.join()"]
    end
    
    subgraph "External Callers"
        CLI["bin/shuji.js"]
        API["index.js (via CLI)"]
    end
    
    CLI --> FIND_FILES
    API --> FIND_FILES
```

**Module Dependencies and Relationships**

The module has minimal dependencies, relying only on Node.js built-in modules:
- `node:fs` for file system operations
- `node:path` for path manipulation

Sources: [lib/find-files.js:11-12]()

## Test Coverage

The module is tested with three primary scenarios:

| Test Case | Input | Expected Output | Purpose |
|-----------|-------|-----------------|---------|
| Map files discovery | `tests/fixtures` + `/\.map$/` | 6 files | Verify sourcemap file detection |
| Minified JS discovery | `tests/fixtures` + `/\.min\.js$/` | 3 files | Verify JavaScript file filtering |
| Non-existent path | `not even existing` + `/.*/` | 0 files | Verify error handling |

Sources: [tests/lib/find-files_test.js:15-37]()

---

# Page: Sourcemap Location (find-map.js)

# Sourcemap Location (find-map.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/find-map.js](lib/find-map.js)
- [tests/lib/find-map_test.js](tests/lib/find-map_test.js)

</details>



## Purpose and Scope

The `find-map.js` module provides the core sourcemap detection and extraction functionality within the shuji processing pipeline. It handles locating and retrieving sourcemap data from various sources including standalone `.map` files, inline Base64-encoded sourcemaps, URL-encoded sourcemaps, and external file references within JavaScript and CSS files.

This module operates as the second stage in the core processing pipeline, receiving file paths from the file discovery phase and preparing sourcemap content for the source extraction phase. For information about file discovery patterns, see [File Discovery (find-files.js)](#4.1). For details on how the extracted sourcemap data is processed, see [Source Extraction (read-sources.js)](#4.3).

## Sourcemap Detection Strategies

The module employs a multi-strategy approach to locate sourcemap data, using regular expression patterns to identify different sourcemap reference formats commonly found in web development workflows.

### Detection Pattern Overview

| Pattern | Purpose | File Types | Format |
|---------|---------|------------|---------|
| `MATCH_MAP` | Direct .map file detection | `.map` | File extension matching |
| `MATCH_CODE` | Code file identification | `.js`, `.css` | File extension matching |
| `FIND_SOURCE_FILE` | External sourcemap reference | `.js`, `.css` | `//# sourceMappingURL=file.map` |
| `FIND_SOURCE_BASE64` | Inline Base64 sourcemap | `.js`, `.css` | `//# sourceMappingURL=data:...base64,` |
| `FIND_SOURCE_UENC` | URL-encoded sourcemap | `.js`, `.css` | `//# sourceMappingURL=data:...` |

**Sourcemap Detection Flow**
```mermaid
flowchart TD
    A["findMap(filepath, options)"] --> B["fs.readFileSync(filepath)"]
    B --> C{"MATCH_MAP.exec(filepath)"}
    C -->|".map file"| D["Return file contents directly"]
    C -->|"Not .map"| E{"MATCH_CODE.exec(filepath)"}
    E -->|"Not .js/.css"| F["Return false"]
    E -->|".js/.css file"| G["Check sourcemap patterns"]
    
    G --> H{"input.match(FIND_SOURCE_BASE64)"}
    H -->|"Found"| I["Extract Base64 data"]
    I --> J["Buffer.from(data, 'base64')"]
    J --> K["Return decoded sourcemap"]
    
    H -->|"Not found"| L{"input.match(FIND_SOURCE_UENC)"}
    L -->|"Found"| M["Extract URL-encoded data"]
    M --> N["Buffer.from(data, 'ascii')"]
    N --> O["Return decoded sourcemap"]
    
    L -->|"Not found"| P{"input.match(FIND_SOURCE_FILE)"}
    P -->|"Found"| Q["path.join(dirname, mapfile)"]
    Q --> R["fs.accessSync(mapFile)"]
    R -->|"Success"| S["fs.readFileSync(mapFile)"]
    R -->|"Error"| T["Return false"]
    S --> U["Return external sourcemap"]
    
    P -->|"Not found"| V["Return false"]
```

Sources: [lib/find-map.js:14-18](), [lib/find-map.js:32-93]()

## Regular Expression Patterns

The module defines five critical regular expressions that drive the sourcemap detection logic:

**Pattern Definitions and Matching Logic**
```mermaid
graph LR
    subgraph "File Type Detection"
        A["MATCH_MAP<br/>/\.map$/iu"] --> B[".map files"]
        C["MATCH_CODE<br/>/\.(js|css)$/iu"] --> D[".js and .css files"]
    end
    
    subgraph "Sourcemap Reference Detection"
        E["FIND_SOURCE_FILE<br/>//# sourceMappingURL=file.map"] --> F["External file reference"]
        G["FIND_SOURCE_BASE64<br/>base64 encoded data"] --> H["Inline Base64 sourcemap"]
        I["FIND_SOURCE_UENC<br/>URL encoded data"] --> J["URL-encoded sourcemap"]
    end
    
    D --> E
    D --> G  
    D --> I
```

The regex patterns capture different sourcemap embedding strategies:

- **External File References**: `FIND_SOURCE_FILE` captures the filename from `//# sourceMappingURL=filename.map` comments
- **Base64 Inline**: `FIND_SOURCE_BASE64` extracts Base64-encoded sourcemap data from data URIs
- **URL Encoded**: `FIND_SOURCE_UENC` handles URL-encoded sourcemap data in data URIs

Sources: [lib/find-map.js:14-18]()

## Processing Flow and Input Handling

The `findMap` function implements a cascading detection strategy that processes input files through multiple stages based on file type and content analysis.

### Function Signature and Options

The function accepts two parameters:
- `filepath` (string): Path to the input file to analyze
- `options` (object): Configuration object with optional `verbose` flag for detailed logging

**Input Processing Pipeline**
```mermaid
flowchart TD
    A["Input: filepath + options"] --> B["Read file content<br/>fs.readFileSync(filepath, 'utf8')"]
    B --> C{"File Extension Check"}
    
    C -->|".map extension"| D["Direct Return<br/>Return file content as-is"]
    
    C -->|".js or .css extension"| E["Content Analysis Phase"]
    E --> F["Parse sourceMappingURL comments"]
    F --> G{"Sourcemap Type Detection"}
    
    G -->|"Base64 pattern"| H["Base64 Processing<br/>Buffer.from(data, 'base64')"]
    G -->|"URL-encoded pattern"| I["URL Decode Processing<br/>Buffer.from(data, 'ascii')"]  
    G -->|"External file pattern"| J["External File Resolution<br/>path.join + fs.readFileSync"]
    
    H --> K["Return decoded content"]
    I --> K
    J --> L{"File Access Check<br/>fs.accessSync"}
    L -->|"Success"| K
    L -->|"Error"| M["Error Logging + Return false"]
    
    C -->|"Other extension"| N["Return false"]
    G -->|"No pattern match"| N
```

Sources: [lib/find-map.js:32-42](), [lib/find-map.js:43-86]()

## Error Handling and Verbose Logging

The module provides comprehensive error handling and optional verbose logging throughout the processing pipeline.

### Error Scenarios and Responses

| Error Condition | Detection Method | Response | Code Location |
|----------------|------------------|----------|---------------|
| External file not accessible | `fs.accessSync` | Log error message, return `false` | [lib/find-map.js:76-83]() |
| Invalid file extension | Pattern matching | Silent return `false` | [lib/find-map.js:88-92]() |
| No sourcemap reference found | Pattern matching | Silent return `false` | [lib/find-map.js:92]() |

### Verbose Logging Output

When `options.verbose` is enabled, the module provides detailed progress information:

```javascript
// Base64 detection logging
console.log(`Input file "${filepath}" contains Base64 of ${length} length`);

// URL-encoded detection logging  
console.log(`Input file "${filepath}" contains URL encoded of ${length} length`);

// External file reference logging
console.log(`Input file "${filepath}" points to "${mapfilename}"`);

// File type error logging
console.error(`Input file "${filepath}" was not a map nor a code file`);
```

**Error Handling Flow**
```mermaid
flowchart TD
    A["Process Input File"] --> B{"File Extension Valid?"}
    B -->|"No"| C["options.verbose?"]
    C -->|"Yes"| D["Log: 'not a map nor code file'"]
    C -->|"No"| E["Silent Return false"]
    D --> E
    
    B -->|"Yes"| F["Process Sourcemap References"]
    F --> G{"External File Found?"}
    G -->|"Yes"| H["fs.accessSync(mapFile)"]
    H -->|"Success"| I["Return File Content"]
    H -->|"Error"| J["console.error Access Error"]
    J --> K["console.error Error Message"]
    K --> L["Return false"]
    
    G -->|"No"| M{"Inline Sourcemap Found?"}
    M -->|"Yes"| N["Decode and Return"]
    M -->|"No"| E
```

Sources: [lib/find-map.js:46-48](), [lib/find-map.js:57-59](), [lib/find-map.js:68-70](), [lib/find-map.js:78-82](), [lib/find-map.js:88-90]()

## Integration with Processing Pipeline

The `findMap` function serves as a critical bridge between file discovery and source extraction phases, converting various sourcemap reference formats into standardized JSON sourcemap content ready for processing by the `source-map` library.

**Pipeline Integration**
```mermaid
graph LR
    A["find-files.js<br/>File Discovery"] --> B["find-map.js<br/>Sourcemap Location"]
    B --> C["read-sources.js<br/>Source Extraction"]
    
    subgraph "find-map.js Outputs"
        D["JSON Sourcemap String"]
        E["false (not found)"]
    end
    
    B --> D
    B --> E
    D --> C
    E --> F["Skip Processing"]
```

The module's return value directly influences downstream processing - successful sourcemap extraction returns a JSON string ready for `SourceMapConsumer` parsing, while failed extraction returns `false` to signal the file should be skipped.

Sources: [lib/find-map.js:30](), [lib/find-map.js:95]()

---

# Page: Source Extraction (read-sources.js)

# Source Extraction (read-sources.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/read-sources.js](lib/read-sources.js)
- [tests/lib/read-sources_test.js](tests/lib/read-sources_test.js)

</details>



This document covers the core source extraction functionality implemented in `lib/read-sources.js`. This module is responsible for processing sourcemap content and extracting the original source files embedded within the sourcemap data structure. For information about locating sourcemap files, see [Sourcemap Location (find-map.js)](#4.2). For information about writing extracted sources to disk, see [File Writing (write-sources.js)](#4.4).

## Core Functionality

The `read-sources.js` module provides the central logic for parsing sourcemap content and reconstructing the original source files. It serves as the critical processing step in the sourcemap reverse engineering pipeline, taking raw sourcemap JSON data and producing a mapping of original filenames to their source content.

### Function Signature

The module exports a single asynchronous function `readSources` with the following signature:

| Parameter | Type | Description |
|-----------|------|-------------|
| `input` | `string` | Contents of the sourcemap file (JSON string) |
| `options` | `object` | Configuration options |
| `options.verbose` | `boolean` | Enable detailed console output |
| `options.preserve` | `boolean` | Preserve original folder structure in filenames |

**Return Value**: `Promise<object>` - A map where keys are cleaned filenames and values are the original source content.

Sources: [lib/read-sources.js:25-31]()

## Source Extraction Workflow

```mermaid
flowchart TD
    A["input: sourcemap JSON string"] --> B["SourceMapConsumer.constructor()"]
    B --> C["consumer.sources.forEach()"]
    C --> D{"options.preserve?"}
    D -->|true| E["fileName = source"]
    D -->|false| F["fileName = path.basename(source)"]
    E --> G["cleanFileName(fileName)"]
    F --> G
    G --> H["consumer.sourceContentFor(source, true)"]
    H --> I{"contents === null?"}
    I -->|true| J["Skip source (log warning if verbose)"]
    I -->|false| K["map[cleanedFileName] = contents"]
    J --> L["Continue to next source"]
    K --> L
    L --> M{"More sources?"}
    M -->|true| C
    M -->|false| N["consumer.destroy()"]
    N --> O["return map"]
```

The extraction process follows these key steps:

1. **Consumer Initialization**: Creates a `SourceMapConsumer` instance from the input JSON [lib/read-sources.js:34]()
2. **Source Iteration**: Processes each source file referenced in the sourcemap [lib/read-sources.js:47]()
3. **Filename Processing**: Determines the output filename based on the `preserve` option [lib/read-sources.js:51-53]()
4. **Content Extraction**: Retrieves the source content using `sourceContentFor()` [lib/read-sources.js:57]()
5. **Result Mapping**: Builds the final map of cleaned filenames to source content [lib/read-sources.js:67]()

Sources: [lib/read-sources.js:32-73]()

## Filename Sanitization

```mermaid
flowchart LR
    A["Original filename"] --> B["Replace '//' with '/'"]
    B --> C["Match [\w\-. /]+ pattern"]
    C --> D["Join matched characters"]
    D --> E["Clean filename"]
    
    subgraph "cleanFileName Function"
        B
        C
        D
    end
```

The `cleanFileName` utility function sanitizes filenames by:

- Normalizing double slashes to single slashes
- Extracting only safe characters using the regex pattern `[\w\-. /]+`
- Joining the matched character groups to form the final clean filename

This prevents filesystem issues and security vulnerabilities from malformed filenames in sourcemaps.

Sources: [lib/read-sources.js:17-22]()

## Error Handling and Edge Cases

### Null Source Content

When `consumer.sourceContentFor()` returns `null`, indicating the source content is not embedded in the sourcemap:

```mermaid
flowchart TD
    A["consumer.sourceContentFor(source, true)"] --> B{"contents === null?"}
    B -->|true| C{"options.verbose?"}
    B -->|false| D["Add to result map"]
    C -->|true| E["console.warn('Not exported')"]
    C -->|false| F["Silent skip"]
    E --> G["return (skip to next source)"]
    F --> G
```

Sources: [lib/read-sources.js:59-65]()

### Source Availability Checking

The module provides verbose feedback about source availability:

| Condition | Output |
|-----------|--------|
| `consumer.hasContentsOfAllSources() === true` | "All sources were included in the sourcemap" |
| `consumer.hasContentsOfAllSources() === false` | "Not all sources were included in the sourcemap" |

Sources: [lib/read-sources.js:38-45]()

## Integration Points

### Dependencies

| Dependency | Usage | Import Statement |
|------------|-------|------------------|
| `node:path` | Filename manipulation with `path.basename()` | [lib/read-sources.js:11]() |
| `source-map` | Sourcemap parsing with `SourceMapConsumer` | [lib/read-sources.js:13-15]() |

### Data Flow Integration

```mermaid
flowchart LR
    A["find-map.js"] --> B["Sourcemap Content"]
    B --> C["readSources()"]
    C --> D["Source Map Object"]
    D --> E["write-sources.js"]
    
    subgraph "readSources Processing"
        F["SourceMapConsumer"]
        G["cleanFileName()"]
        H["Content Extraction"]
    end
    
    C --> F
    F --> G
    G --> H
    H --> D
```

The `readSources` function receives sourcemap content from the sourcemap location module and produces a structured map that the file writing module uses to create output files.

Sources: [lib/read-sources.js:32-73]()

## Test Coverage

The module is tested with three primary scenarios:

| Test Case | Fixture | Expected Sources |
|-----------|---------|------------------|
| CSS sourcemap | `stretchy-inline.css.map` | `['stretchy.scss', '_svg.scss']` |
| JS with embedded sources | `stretchy-with-sources.min.js.map` | `['stretchy.js']` |
| Standard JS sourcemap | `main.931f74c5.js.map` | `['index.js']` |

Each test verifies that the correct source filenames are extracted and available in the returned map object.

Sources: [tests/lib/read-sources_test.js:17-54]()

---

# Page: File Writing (write-sources.js)

# File Writing (write-sources.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/write-sources.js](lib/write-sources.js)
- [tests/lib/write-sources_test.js](tests/lib/write-sources_test.js)

</details>



This document covers the file writing module that handles the final stage of the shuji processing pipeline - writing extracted source files to the filesystem. The `write-sources.js` module provides safe file output functionality with directory creation, conflict detection, and error handling.

For information about source extraction that precedes file writing, see [Source Extraction (read-sources.js)](#4.3). For details about the overall processing pipeline, see [Core Processing Pipeline](#3.1).

## Function Overview

The `write-sources.js` module exports a single function that serves as the final step in the sourcemap processing pipeline.

### Function Signature and Role

```mermaid
graph LR
    subgraph "writeSources Function"
        FUNC["writeSources(filename, content, outdir, options)"]
    end
    
    subgraph "Input Parameters"
        FILENAME["filename<br/>Source file path"]
        CONTENT["content<br/>Extracted source code"]
        OUTDIR["outdir<br/>Output directory"]
        OPTIONS["options<br/>Configuration object"]
    end
    
    subgraph "Processing Steps"
        SANITIZE["Path Sanitization<br/>AFTER_QUESTION regex"]
        CONSTRUCT["Path Construction<br/>path.join()"]
        ENSURE["Directory Creation<br/>fs.ensureDirSync()"]
        CHECK["Conflict Detection<br/>fs.existsSync()"]
        WRITE["File Writing<br/>fs.writeFileSync()"]
    end
    
    FILENAME --> FUNC
    CONTENT --> FUNC
    OUTDIR --> FUNC
    OPTIONS --> FUNC
    
    FUNC --> SANITIZE
    SANITIZE --> CONSTRUCT
    CONSTRUCT --> ENSURE
    ENSURE --> CHECK
    CHECK --> WRITE
```

Sources: [lib/write-sources.js:19-47]()

## Processing Flow

The `writeSources` function follows a structured approach to safely write extracted source files to the filesystem.

### Step-by-Step Processing

```mermaid
flowchart TD
    START["writeSources called"]
    
    SANITIZE["filename.replace(AFTER_QUESTION, '')<br/>Remove query parameters"]
    
    JOIN["path.join(outdir, filename)<br/>Construct output path"]
    
    VERBOSE{"options.verbose?"}
    LOG["console.log output path"]
    
    ENSURE["fs.ensureDirSync(path.dirname(outputFilepath))<br/>Create directory structure"]
    
    EXISTS{"fs.existsSync(outputFilepath)?"}
    SKIP["console.error 'already exists'<br/>Skip file writing"]
    
    TRY["Try fs.writeFileSync()"]
    SUCCESS["File written successfully"]
    CATCH["Catch error<br/>console.error()"]
    
    START --> SANITIZE
    SANITIZE --> JOIN
    JOIN --> VERBOSE
    VERBOSE -->|true| LOG
    VERBOSE -->|false| ENSURE
    LOG --> ENSURE
    ENSURE --> EXISTS
    EXISTS -->|true| SKIP
    EXISTS -->|false| TRY
    TRY --> SUCCESS
    TRY --> CATCH
```

Sources: [lib/write-sources.js:19-45]()

## File Path Sanitization

The module includes path sanitization to handle URLs and query parameters that may appear in sourcemap file references.

### Query Parameter Removal

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `AFTER_QUESTION` regex | Remove query parameters from filenames | `/(\?\S+)/gu` |
| Path cleaning | Ensure clean file paths | `filename.replace(AFTER_QUESTION, '')` |

The regex pattern `AFTER_QUESTION` at [lib/write-sources.js:17]() removes any query string parameters (e.g., `?v=1.2.3`) that might be present in source file references within sourcemaps.

Sources: [lib/write-sources.js:17-20]()

## Directory Management

The module ensures that the complete directory structure exists before attempting to write files.

### Directory Creation Strategy

```mermaid
graph TB
    PATH["outputFilepath = path.join(outdir, filename)"]
    DIRNAME["path.dirname(outputFilepath)"]
    ENSURE["fs.ensureDirSync()"]
    
    subgraph "Directory Operations"
        CREATE["Create missing directories"]
        RECURSIVE["Recursive creation"]
        SAFE["Safe if already exists"]
    end
    
    PATH --> DIRNAME
    DIRNAME --> ENSURE
    ENSURE --> CREATE
    ENSURE --> RECURSIVE
    ENSURE --> SAFE
```

The `fs.ensureDirSync()` call at [lib/write-sources.js:31]() creates the entire directory path if it doesn't exist, similar to `mkdir -p` in Unix systems.

Sources: [lib/write-sources.js:22-31]()

## Conflict Detection and Error Handling

The module implements safe file writing with conflict detection and comprehensive error handling.

### File Existence Checking

| Scenario | Condition | Action |
|----------|-----------|--------|
| File exists | `fs.existsSync(outputFilepath)` returns `true` | Skip writing, log error message |
| File doesn't exist | `fs.existsSync(outputFilepath)` returns `false` | Proceed with writing |
| Write error | `fs.writeFileSync()` throws exception | Catch and log error details |

### Error Handling Flow

```mermaid
flowchart LR
    CHECK["fs.existsSync(outputFilepath)"]
    EXISTS["File exists"]
    NOTEXISTS["File doesn't exist"]
    SKIP["console.error 'already exists'"]
    TRYWRITE["fs.writeFileSync(outputFilepath, content, 'utf8')"]
    SUCCESS["Write successful"]
    ERROR["Catch error"]
    LOGERROR["console.error error details"]
    
    CHECK --> EXISTS
    CHECK --> NOTEXISTS
    EXISTS --> SKIP
    NOTEXISTS --> TRYWRITE
    TRYWRITE --> SUCCESS
    TRYWRITE --> ERROR
    ERROR --> LOGERROR
```

Sources: [lib/write-sources.js:33-44]()

## Integration with Processing Pipeline

The `writeSources` function serves as the final stage in the shuji processing pipeline, receiving extracted source content from the read-sources module.

### Pipeline Integration

| Stage | Module | Output to `writeSources` |
|-------|--------|--------------------------|
| File Discovery | `find-files.js` | Not directly connected |
| Sourcemap Location | `find-map.js` | Not directly connected |
| Source Extraction | `read-sources.js` | `filename`, `content` parameters |
| File Writing | `write-sources.js` | Written files to filesystem |

### Options Integration

The function accepts an `options` parameter that integrates with the CLI and API options:

- `options.verbose`: Controls detailed logging output
- Other pipeline options (like `preserve`) are handled by calling modules

Sources: [lib/write-sources.js:19](), [lib/write-sources.js:27-29]()

## Testing Coverage

The module includes basic test coverage to verify core functionality.

### Test Structure

```mermaid
graph LR
    TESTFILE["tests/lib/write-sources_test.js"]
    TAPE["tape testing framework"]
    TESTCASE["writeSources - nothing"]
    PARAMS["Test parameters:<br/>filename, content, outdir, options"]
    ASSERTION["test.notOk(output)"]
    
    TESTFILE --> TAPE
    TESTFILE --> TESTCASE
    TESTCASE --> PARAMS
    TESTCASE --> ASSERTION
```

The test at [tests/lib/write-sources_test.js:15-28]() verifies basic function execution with empty content and verbose options enabled.

Sources: [tests/lib/write-sources_test.js:15-28]()

---

# Page: Configuration & Dependencies

# Configuration & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [npm-shrinkwrap.json](npm-shrinkwrap.json)
- [package.json](package.json)
- [renovate.json](renovate.json)

</details>



This document covers the project configuration, dependency management, code quality settings, and automated dependency update processes for the shuji codebase. For information about the development workflow and testing setup, see [Development](#6). For details about the continuous integration pipeline, see [Continuous Integration](#6.2).

## Package Configuration

The project is configured as an ES module Node.js package through [package.json:1-54](). The core configuration defines shuji as a command-line tool with both CLI and programmatic interfaces.

### Package Metadata and Structure

```mermaid
graph TB
    subgraph "Package Definition"
        PKG["package.json"]
        SHRINK["npm-shrinkwrap.json"]
    end
    
    subgraph "Project Identity"
        NAME["name: shuji"]
        VERSION["version: 0.8.0"]
        DESC["description: Reverse engineering JavaScript and CSS sources from sourcemaps"]
        TYPE["type: module"]
    end
    
    subgraph "Entry Points"
        MAIN["main: index.js"]
        BIN["bin: bin/shuji.js"]
        FILES["files: [bin, lib, npm-shrinkwrap.json, LICENSE, README.md, index.js]"]
    end
    
    subgraph "Runtime Requirements"
        ENGINE["engines: node >=22.11.0"]
        LICENSE["license: MIT"]
    end
    
    PKG --> NAME
    PKG --> VERSION
    PKG --> DESC
    PKG --> TYPE
    PKG --> MAIN
    PKG --> BIN
    PKG --> FILES
    PKG --> ENGINE
    PKG --> LICENSE
    
    SHRINK --> PKG
```

**Package Configuration Overview**

| Configuration | Value | Purpose |
|---------------|--------|---------|
| `name` | `"shuji"` | Package identifier for npm |
| `type` | `"module"` | Enables ES module syntax |
| `main` | `"index.js"` | Programmatic API entry point |
| `bin.shuji` | `"bin/shuji.js"` | CLI executable |
| `engines.node` | `">=22.11.0"` | Minimum Node.js version requirement |

Sources: [package.json:1-54]()

### Build and Development Scripts

The project defines three primary npm scripts for development and quality assurance:

```mermaid
graph LR
    subgraph "NPM Scripts"
        LINT["npm run lint"]
        TEST["npm run test"]
        COV["npm run coverage"]
    end
    
    subgraph "Underlying Commands"
        ESLINT["eslint *.js bin lib"]
        C8_TEST["c8 --exclude tests --exclude tmp tape tests/*_test.js tests/lib/*_test.js && rm -rf tmp"]
        C8_COV["c8 --exclude tests --exclude tmp report --reporter=text-lcov > coverage.lcov"]
    end
    
    LINT --> ESLINT
    TEST --> C8_TEST
    COV --> C8_COV
    
    subgraph "Output Artifacts"
        LINT_REPORT["Code Quality Report"]
        TEST_REPORT["Test Results"]
        COVERAGE_FILE["coverage.lcov"]
    end
    
    ESLINT --> LINT_REPORT
    C8_TEST --> TEST_REPORT
    C8_COV --> COVERAGE_FILE
```

**Script Configuration**

| Script | Command | Purpose |
|--------|---------|---------|
| `lint` | `eslint *.js bin lib` | Code quality analysis |
| `test` | `c8 --exclude tests --exclude tmp tape tests/*_test.js tests/lib/*_test.js && rm -rf tmp` | Test execution with coverage |
| `coverage` | `c8 --exclude tests --exclude tmp report --reporter=text-lcov > coverage.lcov` | Coverage report generation |

Sources: [package.json:10-14]()

## Dependency Management

The project uses a two-tier dependency management approach with runtime dependencies and development dependencies, locked through npm shrinkwrap for deterministic builds.

### Runtime Dependencies

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        SHUJI["shuji Application"]
        FS_EXTRA["fs-extra@11.3.0"]
        OPTIONATOR["optionator@0.9.4"]
        SOURCE_MAP["source-map@0.7.4"]
    end
    
    subgraph "Core Functionality"
        FILE_OPS["Enhanced File System Operations"]
        CLI_PARSING["Command Line Argument Parsing"]
        SOURCEMAP_PROC["Sourcemap Processing"]
    end
    
    SHUJI --> FS_EXTRA
    SHUJI --> OPTIONATOR
    SHUJI --> SOURCE_MAP
    
    FS_EXTRA --> FILE_OPS
    OPTIONATOR --> CLI_PARSING
    SOURCE_MAP --> SOURCEMAP_PROC
```

**Production Dependencies**

| Package | Version | Purpose |
|---------|---------|---------|
| `fs-extra` | `11.3.0` | Enhanced file system operations with promise support |
| `optionator` | `0.9.4` | Command-line option parsing and validation |
| `source-map` | `0.7.4` | Sourcemap parsing and manipulation |

Sources: [package.json:41-45]()

### Development Dependencies

The development environment includes tools for code quality, testing, and build processes:

```mermaid
graph TB
    subgraph "Development Tools"
        DEV_DEPS["Development Dependencies"]
        
        subgraph "Linting & Quality"
            BABEL_PARSER["@babel/eslint-parser@7.27.5"]
            ESLINT["eslint@9.29.0"]
            ESLINT_CONFIG["eslint-config-paazmaya@9.0.1"]
            ESLINT_PLUGIN["eslint-plugin-n@17.20.0"]
        end
        
        subgraph "Testing & Coverage"
            C8["c8@10.1.3"]
            TAPE["tape@5.9.0"]
        end
    end
    
    subgraph "Quality Gates"
        CODE_ANALYSIS["Code Analysis"]
        TEST_EXECUTION["Test Execution"]
        COVERAGE_REPORTING["Coverage Reporting"]
    end
    
    DEV_DEPS --> BABEL_PARSER
    DEV_DEPS --> ESLINT
    DEV_DEPS --> ESLINT_CONFIG
    DEV_DEPS --> ESLINT_PLUGIN
    DEV_DEPS --> C8
    DEV_DEPS --> TAPE
    
    ESLINT --> CODE_ANALYSIS
    TAPE --> TEST_EXECUTION
    C8 --> COVERAGE_REPORTING
```

**Development Dependencies Overview**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Linting | `eslint` | `9.29.0` | JavaScript linting engine |
| Linting | `eslint-config-paazmaya` | `9.0.1` | ESLint configuration preset |
| Linting | `eslint-plugin-n` | `17.20.0` | Node.js specific ESLint rules |
| Parsing | `@babel/eslint-parser` | `7.27.5` | Babel-based ESLint parser |
| Testing | `tape` | `5.9.0` | Minimal testing framework |
| Coverage | `c8` | `10.1.3` | Code coverage tool using V8 |

Sources: [package.json:46-53]()

### Dependency Locking

The project uses `npm-shrinkwrap.json` to ensure deterministic dependency resolution across different environments:

```mermaid
graph LR
    subgraph "Dependency Lock Management"
        PACKAGE_JSON["package.json"]
        SHRINKWRAP["npm-shrinkwrap.json"]
        NODE_MODULES["node_modules/"]
    end
    
    subgraph "Lock File Contents"
        VERSION_LOCK["version: 0.8.0"]
        LOCKFILE_VERSION["lockfileVersion: 2"]
        DEPENDENCIES["Complete dependency tree with exact versions"]
    end
    
    PACKAGE_JSON --> SHRINKWRAP
    SHRINKWRAP --> NODE_MODULES
    SHRINKWRAP --> VERSION_LOCK
    SHRINKWRAP --> LOCKFILE_VERSION
    SHRINKWRAP --> DEPENDENCIES
    
    subgraph "Benefits"
        DETERMINISTIC["Deterministic builds"]
        SECURITY["Security through exact versions"]
        REPRODUCIBLE["Reproducible installations"]
    end
    
    NODE_MODULES --> DETERMINISTIC
    NODE_MODULES --> SECURITY  
    NODE_MODULES --> REPRODUCIBLE
```

The shrinkwrap file contains 2,985 lines of dependency specifications, ensuring that every transitive dependency is locked to a specific version.

Sources: [npm-shrinkwrap.json:1-30](), [package.json:24-30]()

## Code Quality Configuration

The project implements comprehensive code quality controls through ESLint configuration with custom rules and plugins.

### ESLint Configuration

```mermaid
graph TB
    subgraph "ESLint Configuration"
        CONFIG["eslint.config.js"]
        BASE_CONFIG["eslint-config-paazmaya"]
        NODE_PLUGIN["eslint-plugin-n"]
    end
    
    subgraph "Configuration Layers"
        PAAZMAYA["Paazmaya Base Rules"]
        NODE_RULES["Node.js Specific Rules"]
        CUSTOM_OVERRIDES["Custom Rule Overrides"]
    end
    
    subgraph "Rule Overrides"
        NO_CONSOLE["no-console: 0"]
        NO_PROCESS_EXIT["no-process-exit: 0"]
    end
    
    CONFIG --> BASE_CONFIG
    CONFIG --> NODE_PLUGIN
    
    BASE_CONFIG --> PAAZMAYA
    NODE_PLUGIN --> NODE_RULES
    CONFIG --> CUSTOM_OVERRIDES
    
    CUSTOM_OVERRIDES --> NO_CONSOLE
    CUSTOM_OVERRIDES --> NO_PROCESS_EXIT
```

**ESLint Setup**

The configuration extends `eslint-config-paazmaya` and includes Node.js-specific linting rules with selective overrides for CLI-appropriate patterns:

- **Base Configuration**: `eslint-config-paazmaya` provides comprehensive JavaScript linting rules
- **Node.js Plugin**: `eslint-plugin-n` adds Node.js-specific best practices
- **Console Usage**: `no-console: 0` allows console output (appropriate for CLI tools)  
- **Process Exit**: `no-process-exit: 0` permits `process.exit()` calls (necessary for CLI applications)

Sources: [eslint.config.js:1-16]()

## Automated Dependency Updates

The project uses Renovate for automated dependency management and security updates.

### Renovate Configuration

```mermaid
graph TB
    subgraph "Renovate Configuration"
        RENOVATE_JSON["renovate.json"]
        SCHEMA["JSON Schema Validation"]
        BASE_CONFIG["config:recommended"]
    end
    
    subgraph "Update Policies"
        AUTOMERGE["automerge: true"]
        MAJOR_POLICY["major.automerge: false"]
        LABELS["labels: [dependencies]"]
        COMMIT_SIGNING["commitBody: Signed-off-by"]
    end
    
    subgraph "Update Behavior"
        MINOR_PATCH["Minor & Patch Updates"]
        MAJOR_UPDATES["Major Version Updates"]
        AUTO_MINOR["Automatic merge"]
        MANUAL_MAJOR["Manual review required"]
    end
    
    RENOVATE_JSON --> SCHEMA
    RENOVATE_JSON --> BASE_CONFIG
    RENOVATE_JSON --> AUTOMERGE
    RENOVATE_JSON --> MAJOR_POLICY
    RENOVATE_JSON --> LABELS
    RENOVATE_JSON --> COMMIT_SIGNING
    
    AUTOMERGE --> MINOR_PATCH
    MAJOR_POLICY --> MAJOR_UPDATES
    MINOR_PATCH --> AUTO_MINOR
    MAJOR_UPDATES --> MANUAL_MAJOR
```

**Renovate Policy Configuration**

| Setting | Value | Purpose |
|---------|-------|---------|
| `extends` | `["config:recommended"]` | Uses Renovate's recommended baseline |
| `automerge` | `true` | Automatically merges minor/patch updates |
| `major.automerge` | `false` | Requires manual review for major versions |
| `labels` | `["dependencies"]` | Tags PRs for easy identification |
| `commitBody` | `"Signed-off-by: {{{gitAuthor}}}"` | Ensures commit signing |

This configuration provides automated security and feature updates while maintaining stability by requiring human review for potentially breaking changes.

Sources: [renovate.json:1-14]()

## Node.js Runtime Requirements

The project specifies strict Node.js version requirements to ensure compatibility with modern JavaScript features:

```mermaid
graph LR
    subgraph "Runtime Requirements"
        NODE_VERSION["node >=22.11.0"]
        ES_MODULES["type: module"]
        MODERN_JS["Modern JavaScript Support"]
    end
    
    subgraph "Feature Dependencies"
        TOP_LEVEL_AWAIT["Top-level await"]
        NATIVE_ESM["Native ES modules"]
        MODERN_APIs["Latest Node.js APIs"]
    end
    
    NODE_VERSION --> ES_MODULES
    ES_MODULES --> MODERN_JS
    
    MODERN_JS --> TOP_LEVEL_AWAIT
    MODERN_JS --> NATIVE_ESM  
    MODERN_JS --> MODERN_APIs
    
    subgraph "Compatibility"
        NO_BABEL["No transpilation needed"]
        NATIVE_PERFORMANCE["Native performance"]
        CURRENT_STANDARDS["Current ECMAScript standards"]
    end
    
    MODERN_JS --> NO_BABEL
    MODERN_JS --> NATIVE_PERFORMANCE
    MODERN_JS --> CURRENT_STANDARDS
```

The minimum Node.js version of 22.11.0 ensures access to the latest JavaScript features and Node.js APIs without requiring transpilation or polyfills.

Sources: [package.json:37-39]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)

</details>



This document provides guidance for developers contributing to the shuji project, including project history, development setup, licensing information, and contribution guidelines. For detailed information about testing procedures, see [Testing](#6.1). For CI/CD pipeline configuration, see [Continuous Integration](#6.2).

## Project History and Evolution

The shuji project has evolved significantly since its initial release in 2016, with major architectural changes and Node.js version requirements updates over time.

### Development Timeline

```mermaid
timeline
    title "Shuji Project Evolution"
    
    section "Early Development (2016)"
        2016-02-12 : "v0.1.0 Initial Release"
                   : "Basic sourcemap extraction"
        2016-03-14 : "v0.2.0 File Protection"
                   : "Skip existing files"
        2016-07-07 : "v0.3.0 Code Quality"
                   : "ESLint configuration"
                   : "Node.js v6 support"
        2016-08-08 : "v0.3.1 Windows Support"
                   : "AppVeyor CI integration"
    
    section "Maturation (2017-2019)"
        2017-08-10 : "v0.4.0 Node.js v6.9.5+"
                   : "Code coverage improvements"
        2018-10-24 : "v0.5.0 Node.js v8.11.1+"
                   : "Filename query parameter handling"
        2019-05-21 : "v0.5.1 Security Updates"
                   : "Dependency vulnerabilities fixed"
        2019-05-27 : "v0.6.0 Inline Sourcemaps"
                   : "Always recursive operation"
                   : "JavaScript and CSS inline support"
                   : "npm-shrinkwrap.json added"
        2019-09-13 : "v0.6.1 Coverage Improvements"
                   : "Better unit test coverage"
    
    section "Modern Era (2021-2024)"
        2021-02-16 : "v0.7.0 Node.js v10.13.0+"
                   : "Multi-platform CI testing"
        2023-12-04 : "v0.8.0 ESM Migration"
                   : "Node.js v14.15.0+"
                   : "--preserve option added"
                   : "c8 coverage tool adoption"
        2024-XX-XX : "Unreleased Node.js v22.11.0+"
                   : "Modern Node.js requirement"
```

### Major Architectural Changes

| Version | Change | Impact |
|---------|--------|---------|
| v0.6.0 | Always recursive operation | Simplified usage, removed recursion option |
| v0.6.0 | Inline sourcemap support | Expanded input format compatibility |
| v0.6.0 | npm-shrinkwrap.json | Deterministic dependency resolution |
| v0.8.0 | ESM conversion | Modern JavaScript module system |
| v0.8.0 | `--preserve` option | Enhanced output organization |
| v0.8.0 | c8 coverage tool | Improved test coverage reporting |

Sources: [CHANGELOG.md:1-54]()

## Development Workflow

The development process follows a structured approach with multiple quality gates and platform testing.

### Developer Contribution Flow

```mermaid
flowchart TD
    A["Local Development"] --> B["Code Changes"]
    B --> C["ESLint Validation"]
    C --> D["Unit Tests"]
    D --> E["Coverage Check"]
    E --> F["Git Commit"]
    F --> G["GitHub Push"]
    
    G --> H["GitHub Actions CI"]
    G --> I["AppVeyor Windows CI"]
    
    H --> J["Multi-Node Testing"]
    I --> K["Windows Compatibility"]
    
    J --> L["Code Coverage Report"]
    K --> L
    L --> M["Codecov Integration"]
    
    M --> N["Quality Gates Passed"]
    N --> O["Ready for Review"]
    
    subgraph "Local Quality Checks"
        C
        D
        E
    end
    
    subgraph "CI Validation"
        H
        I
        J
        K
    end
    
    subgraph "Coverage Reporting"
        L
        M
    end
```

### Development Dependencies Structure

```mermaid
graph TB
    subgraph "Package Management"
        PKG["package.json<br/>Dependency Specification"]
        SHRINK["npm-shrinkwrap.json<br/>Dependency Lock"]
        RENO["Renovate Bot<br/>Automated Updates"]
    end
    
    subgraph "Code Quality Tools"
        ESLINT["eslint.config.js<br/>Linting Rules"]
        C8["c8<br/>Coverage Tool"]
        TAPE["tape<br/>Test Framework"]
    end
    
    subgraph "CI Configuration"
        GHA[".github/workflows/<br/>GitHub Actions"]
        AV["appveyor.yml<br/>Windows CI"]
    end
    
    subgraph "Development Files"
        GIT[".gitignore<br/>Version Control Exclusions"]
        LIC["LICENSE<br/>MIT License"]
    end
    
    PKG --> SHRINK
    PKG --> RENO
    PKG --> ESLINT
    PKG --> C8
    PKG --> TAPE
    
    ESLINT --> GHA
    C8 --> GHA
    TAPE --> GHA
    TAPE --> AV
    
    style PKG fill:#e8f5e8
    style SHRINK fill:#fff3e0
    style GHA fill:#e1f5fe
```

Sources: [CHANGELOG.md:8-16](), [.gitignore:1-40]()

## Development Setup

### Prerequisites

- Node.js version 22.11.0 or higher (as of unreleased version)
- npm package manager
- Git for version control

### Local Development Environment

The project uses several configuration files to maintain code quality and consistency:

| File | Purpose | Description |
|------|---------|-------------|
| `.gitignore` | Version Control | Excludes coverage reports, logs, node_modules |
| `eslint.config.js` | Code Quality | Linting rules and standards |
| `npm-shrinkwrap.json` | Dependencies | Locked dependency versions |
| `package.json` | Project Config | Scripts, dependencies, metadata |

### Git Ignore Configuration

The project excludes common development artifacts and build outputs from version control:

- Coverage directories (`coverage*`, `.nyc_output`)
- Log files (`*.log`, `logs/`)
- Runtime data (`pids/`, `*.pid`, `*.seed`)
- Build artifacts (`build/Release`, `lib-cov/`)
- Dependency directories (`node_modules/`)
- Profiling data (`*.cpuprofile`, `*.heapsnapshot`)

Sources: [.gitignore:1-40]()

## Licensing

The shuji project is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Terms

- **Copyright**: Juga Paazmaya <paazmaya@yahoo.com>
- **License Type**: MIT License
- **Permissions**: Use, copy, modify, merge, publish, distribute, sublicense, sell
- **Conditions**: Include copyright notice and license text
- **Limitations**: No warranty, no liability

### Contributor Requirements

All contributions to the project are subject to the MIT License terms. Contributors retain their own copyright but grant the same permissions as specified in the project license.

Sources: [LICENSE:1-10]()

## Node.js Version Policy

The project maintains compatibility with modern Node.js versions and periodically updates minimum requirements:

### Version History

| Release | Minimum Node.js | Rationale |
|---------|----------------|-----------|
| v0.1.0 - v0.3.x | 4.2.0 | Early LTS support |
| v0.4.0 | 6.9.5 | Modern JavaScript features |
| v0.5.0 | 8.11.1 | Async/await support |
| v0.7.0 | 10.13.0 | LTS maintenance |
| v0.8.0 | 14.15.0 | ESM module support |
| Unreleased | 22.11.0 | Current LTS alignment |

### Deprecation Policy

The project follows Node.js LTS (Long Term Support) lifecycle for version support decisions. When minimum Node.js versions are updated, it typically coincides with major feature releases and follows semantic versioning principles.

Sources: [CHANGELOG.md:8-34]()

## Contributing Guidelines

### Code Quality Standards

The project maintains high code quality through:

- **ESLint Configuration**: Shared configuration for consistent code style
- **Unit Testing**: Comprehensive test coverage using tape framework
- **Coverage Reporting**: c8 tool for coverage analysis with Codecov integration
- **Cross-Platform Testing**: GitHub Actions (Linux/macOS) and AppVeyor (Windows)

### Development Process

1. Fork the repository and create a feature branch
2. Make changes following existing code patterns
3. Ensure all tests pass locally
4. Verify ESLint compliance
5. Submit pull request with clear description
6. Await CI validation and code review

### Release Management

Version releases follow semantic versioning and include:

- Changelog updates documenting all changes
- Dependency updates and security patches
- Cross-platform compatibility verification
- Coverage and quality metric validation

Sources: [CHANGELOG.md:10-47]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_test.js](tests/cli_test.js)
- [tests/expected/stretchy.js](tests/expected/stretchy.js)
- [tests/fixtures/main.931f74c5.js.map](tests/fixtures/main.931f74c5.js.map)
- [tests/fixtures/preserve-folder-structure.min.js](tests/fixtures/preserve-folder-structure.min.js)
- [tests/fixtures/preserve-folder-structure.min.js.map](tests/fixtures/preserve-folder-structure.min.js.map)
- [tests/fixtures/stretchy-inline-sources.min.js](tests/fixtures/stretchy-inline-sources.min.js)
- [tests/fixtures/stretchy-with-sources.min.js.map](tests/fixtures/stretchy-with-sources.min.js.map)
- [tests/fixtures/stretchy.min.js.map](tests/fixtures/stretchy.min.js.map)
- [tests/index_test.js](tests/index_test.js)
- [tests/lib/find-files_test.js](tests/lib/find-files_test.js)
- [tests/lib/find-map_test.js](tests/lib/find-map_test.js)
- [tests/lib/read-sources_test.js](tests/lib/read-sources_test.js)
- [tests/lib/write-sources_test.js](tests/lib/write-sources_test.js)

</details>



This document provides comprehensive documentation of the testing strategy, test suites, fixtures, and execution processes for the shuji project. It covers unit tests for individual library modules, integration tests for the CLI interface, and the overall testing architecture.

For information about continuous integration and automated quality gates, see [Continuous Integration](#6.2).

## Testing Architecture

The shuji project employs a comprehensive testing strategy that validates both the programmatic API and command-line interface through unit tests and integration tests. The testing architecture is built around the `tape` testing framework with organized test fixtures and expected output validation.

```mermaid
graph TB
    subgraph "Test Categories"
        CLI_TESTS[CLI_TESTS<br/>"tests/cli_test.js"]
        API_TESTS[API_TESTS<br/>"tests/index_test.js"] 
        UNIT_TESTS[UNIT_TESTS<br/>"tests/lib/*.js"]
    end
    
    subgraph "Test Framework"
        TAPE[TAPE<br/>"tape framework"]
        EXECFILE[EXECFILE<br/>"node:child_process"]
        FS[FS<br/>"node:fs"]
    end
    
    subgraph "Test Data"
        FIXTURES[FIXTURES<br/>"tests/fixtures/*"]
        EXPECTED[EXPECTED<br/>"tests/expected/*"]
        TMP[TMP<br/>"tmp/* output"]
    end
    
    subgraph "Source Code Under Test"
        BIN[BIN<br/>"bin/shuji.js"] 
        INDEX[INDEX<br/>"index.js"]
        LIB_MODULES[LIB_MODULES<br/>"lib/*.js"]
    end
    
    CLI_TESTS --> TAPE
    CLI_TESTS --> EXECFILE
    CLI_TESTS --> BIN
    CLI_TESTS --> FIXTURES
    CLI_TESTS --> TMP
    
    API_TESTS --> TAPE
    API_TESTS --> INDEX
    
    UNIT_TESTS --> TAPE
    UNIT_TESTS --> FS
    UNIT_TESTS --> LIB_MODULES
    UNIT_TESTS --> FIXTURES
    UNIT_TESTS --> EXPECTED
    
    style CLI_TESTS fill:#f9f9f9
    style UNIT_TESTS fill:#f9f9f9
    style FIXTURES fill:#e8f4f8
```

Sources: `tests/cli_test.js`, `tests/index_test.js`, `tests/lib/find-files_test.js`, `tests/lib/find-map_test.js`, `tests/lib/read-sources_test.js`, `tests/lib/write-sources_test.js`

## Test Suite Structure

The test suite is organized into distinct categories that map directly to the system's modular architecture:

| Test Category | File Path | Target Module | Test Count | Purpose |
|---------------|-----------|---------------|------------|---------|
| CLI Interface | `tests/cli_test.js` | `bin/shuji.js` | 7 tests | End-to-end CLI functionality |
| Main API | `tests/index_test.js` | `index.js` | 1 test | API export validation |
| File Discovery | `tests/lib/find-files_test.js` | `lib/find-files.js` | 3 tests | File system traversal |
| Sourcemap Location | `tests/lib/find-map_test.js` | `lib/find-map.js` | 8 tests | Sourcemap extraction |
| Source Reading | `tests/lib/read-sources_test.js` | `lib/read-sources.js` | 3 tests | Source reconstruction |
| File Writing | `tests/lib/write-sources_test.js` | `lib/write-sources.js` | 1 test | Output generation |

```mermaid
graph LR
    subgraph "Source Modules"
        BIN_SHUJI[bin_shuji<br/>"bin/shuji.js"]
        INDEX_JS[index_js<br/>"index.js"]
        FIND_FILES[find_files<br/>"lib/find-files.js"]
        FIND_MAP[find_map<br/>"lib/find-map.js"]
        READ_SOURCES[read_sources<br/>"lib/read-sources.js"]
        WRITE_SOURCES[write_sources<br/>"lib/write-sources.js"]
    end
    
    subgraph "Test Files"
        CLI_TEST[cli_test<br/>"tests/cli_test.js"]
        INDEX_TEST[index_test<br/>"tests/index_test.js"]
        FIND_FILES_TEST[find_files_test<br/>"tests/lib/find-files_test.js"]
        FIND_MAP_TEST[find_map_test<br/>"tests/lib/find-map_test.js"]
        READ_SOURCES_TEST[read_sources_test<br/>"tests/lib/read-sources_test.js"]
        WRITE_SOURCES_TEST[write_sources_test<br/>"tests/lib/write-sources_test.js"]
    end
    
    CLI_TEST --> BIN_SHUJI
    INDEX_TEST --> INDEX_JS
    FIND_FILES_TEST --> FIND_FILES
    FIND_MAP_TEST --> FIND_MAP
    READ_SOURCES_TEST --> READ_SOURCES
    WRITE_SOURCES_TEST --> WRITE_SOURCES
    
    style CLI_TEST fill:#fff3e0
    style INDEX_TEST fill:#fff3e0
    style FIND_FILES_TEST fill:#e8f5e8
    style FIND_MAP_TEST fill:#e8f5e8
    style READ_SOURCES_TEST fill:#e8f5e8
    style WRITE_SOURCES_TEST fill:#e8f5e8
```

Sources: `tests/cli_test.js`, `tests/index_test.js`, `tests/lib/find-files_test.js`, `tests/lib/find-map_test.js`, `tests/lib/read-sources_test.js`, `tests/lib/write-sources_test.js`

## CLI Integration Tests

The CLI integration tests in `tests/cli_test.js` validate the complete command-line interface functionality using the `execFile` function from Node.js to spawn actual CLI processes. These tests ensure the binary works correctly with various argument combinations.

### CLI Test Cases

The CLI tests cover the following scenarios:

1. **Version Output**: Tests `shuji -V` returns correct version from `package.json` [tests/cli_test.js:23-33]()
2. **Help Display**: Tests default help output and `--help` flag [tests/cli_test.js:35-57]()
3. **Output Directory Creation**: Tests `-o` flag creates output directories [tests/cli_test.js:59-70]()
4. **Single File Processing**: Tests processing individual JS files [tests/cli_test.js:72-84]()
5. **File Matching**: Tests `--match` flag with regex patterns [tests/cli_test.js:86-96]()
6. **Folder Structure Preservation**: Tests `--preserve` flag maintains directory structure [tests/cli_test.js:98-111]()

### CLI Test Execution Pattern

```mermaid
sequenceDiagram
    participant TEST as "tape test"
    participant EXEC as "execFile"
    participant BIN as "bin/shuji.js"
    participant FS as "File System"
    
    TEST->>EXEC: execFile('node', [binary, args])
    EXEC->>BIN: spawn CLI process
    BIN->>FS: read input files
    BIN->>FS: write output files
    BIN->>EXEC: return stdout/stderr
    EXEC->>TEST: callback(error, stdout)
    TEST->>FS: verify output exists
    TEST->>TEST: assert results
```

Sources: `tests/cli_test.js:23-111`

## Library Unit Tests

The library unit tests validate individual modules in isolation, testing their specific functionality with controlled inputs and expected outputs.

### File Discovery Tests (`find-files_test.js`)

Tests the `findFiles` function with different directory paths and regex patterns:

- **Map File Discovery**: Finds 6 `.map` files in `tests/fixtures` [tests/lib/find-files_test.js:15-21]()
- **Minified JS Discovery**: Finds 3 `.min.js` files [tests/lib/find-files_test.js:23-29]()
- **Non-existent Path Handling**: Returns empty array for invalid paths [tests/lib/find-files_test.js:31-37]()

### Sourcemap Location Tests (`find-map_test.js`)

Tests the `findMap` function's ability to extract sourcemap content from various file types:

- **Invalid File Handling**: Returns falsy for non-sourcemap files like `LICENSE` [tests/lib/find-map_test.js:15-24]()
- **Inline Sourcemap Extraction**: Extracts 3269 characters from inline sourcemap [tests/lib/find-map_test.js:26-35]()
- **External Sourcemap Files**: Reads various `.map` files with expected byte counts [tests/lib/find-map_test.js:37-89]()

### Source Reading Tests (`read-sources_test.js`)

Tests the core `readSources` function that processes sourcemap content and reconstructs original sources:

- **CSS Source Extraction**: Extracts `stretchy.scss` and `_svg.scss` from CSS sourcemap [tests/lib/read-sources_test.js:17-28]()
- **JS Source Extraction**: Extracts `stretchy.js` from JavaScript sourcemap [tests/lib/read-sources_test.js:30-41]()
- **React App Sources**: Extracts `index.js` from React build sourcemap [tests/lib/read-sources_test.js:43-54]()

### File Writing Tests (`write-sources_test.js`)

Tests the `writeSources` function with minimal coverage:

- **Empty Content Handling**: Returns falsy for empty content [tests/lib/write-sources_test.js:15-28]()

Sources: `tests/lib/find-files_test.js`, `tests/lib/find-map_test.js`, `tests/lib/read-sources_test.js`, `tests/lib/write-sources_test.js`

## Test Fixtures and Data

The test suite uses a comprehensive set of fixtures to validate different sourcemap scenarios and edge cases.

### Test Fixture Categories

```mermaid
graph TB
    subgraph "Test Fixtures Directory"
        FIXTURES_DIR[FIXTURES_DIR<br/>"tests/fixtures/"]
    end
    
    subgraph "Sourcemap Files"
        CSS_MAP[CSS_MAP<br/>"stretchy-inline.css.map"]
        JS_MAP[JS_MAP<br/>"stretchy.min.js.map"] 
        INLINE_MAP[INLINE_MAP<br/>"stretchy-inline-sources.min.js"]
        PRESERVE_MAP[PRESERVE_MAP<br/>"preserve-folder-structure.min.js.map"]
        REACT_MAP[REACT_MAP<br/>"main.931f74c5.js.map"]
    end
    
    subgraph "Expected Output"
        EXPECTED_DIR[EXPECTED_DIR<br/>"tests/expected/"]
        STRETCHY_JS[STRETCHY_JS<br/>"stretchy.js"]
    end
    
    subgraph "Temporary Output"
        TMP_DIR[TMP_DIR<br/>"tmp/"]
        OUT_DIR[OUT_DIR<br/>"tmp/out/"]
        COMMAND_DIR[COMMAND_DIR<br/>"tmp/command/"]
        INLINE_DIR[INLINE_DIR<br/>"tmp/inline/"]
        PRESERVE_DIR[PRESERVE_DIR<br/>"tmp/preserve-folder-structure/"]
    end
    
    FIXTURES_DIR --> CSS_MAP
    FIXTURES_DIR --> JS_MAP
    FIXTURES_DIR --> INLINE_MAP
    FIXTURES_DIR --> PRESERVE_MAP
    FIXTURES_DIR --> REACT_MAP
    
    EXPECTED_DIR --> STRETCHY_JS
    
    TMP_DIR --> OUT_DIR
    TMP_DIR --> COMMAND_DIR
    TMP_DIR --> INLINE_DIR
    TMP_DIR --> PRESERVE_DIR
    
    style FIXTURES_DIR fill:#e8f4f8
    style EXPECTED_DIR fill:#c8e6c9
    style TMP_DIR fill:#fff3e0
```

### Key Test Fixtures

| Fixture File | Purpose | Size/Content | Used By |
|--------------|---------|-------------|---------|
| `stretchy-inline.css.map` | CSS sourcemap with inline sources | 10,466 chars | `read-sources_test.js`, `find-map_test.js` |
| `stretchy.min.js.map` | External JS sourcemap | 3,286 chars | `find-map_test.js` |
| `stretchy-inline-sources.min.js` | JS file with inline sourcemap | 3,269 chars | `cli_test.js`, `find-map_test.js` |
| `preserve-folder-structure.min.js.map` | Webpack bundle sourcemap | Complex structure | `cli_test.js` |
| `main.931f74c5.js.map` | React app sourcemap | React build output | `read-sources_test.js` |

Sources: `tests/fixtures/stretchy-inline.css.map`, `tests/fixtures/stretchy.min.js.map`, `tests/fixtures/stretchy-inline-sources.min.js`, `tests/fixtures/preserve-folder-structure.min.js.map`, `tests/fixtures/main.931f74c5.js.map`, `tests/expected/stretchy.js`

## Test Framework and Tools

The testing infrastructure uses the `tape` testing framework for its simplicity and minimal setup requirements.

### Testing Dependencies

- **tape**: Primary test runner and assertion library
- **node:child_process**: For CLI integration testing via `execFile`
- **node:fs**: For file system operations and output verification

### Test Execution Flow

```mermaid
flowchart TD
    START[START<br/>"npm test"] --> DISCOVER[DISCOVER<br/>"tape finds test files"]
    DISCOVER --> CLI_TESTS[CLI_TESTS<br/>"tests/cli_test.js"]
    DISCOVER --> LIB_TESTS[LIB_TESTS<br/>"tests/lib/*_test.js"] 
    DISCOVER --> API_TESTS[API_TESTS<br/>"tests/index_test.js"]
    
    CLI_TESTS --> EXEC_BINARY[EXEC_BINARY<br/>"execFile bin/shuji.js"]
    LIB_TESTS --> IMPORT_MODULES[IMPORT_MODULES<br/>"import lib modules"]
    API_TESTS --> IMPORT_INDEX[IMPORT_INDEX<br/>"import index.js"]
    
    EXEC_BINARY --> VERIFY_OUTPUT[VERIFY_OUTPUT<br/>"check stdout/files"]
    IMPORT_MODULES --> CALL_FUNCTIONS[CALL_FUNCTIONS<br/>"test individual functions"]
    IMPORT_INDEX --> CHECK_EXPORTS[CHECK_EXPORTS<br/>"verify exports"]
    
    VERIFY_OUTPUT --> REPORT[REPORT<br/>"tape assertions"]
    CALL_FUNCTIONS --> REPORT
    CHECK_EXPORTS --> REPORT
    
    REPORT --> END[END<br/>"test results"]
    
    style START fill:#e8f5e8
    style END fill:#c8e6c9
    style REPORT fill:#fff3e0
```

### Common Test Patterns

The tests follow consistent patterns for different types of validation:

1. **File Processing Tests**: Use `fs.readFileSync` to load fixtures, call functions, assert results
2. **CLI Tests**: Use `execFile` with `test.plan()` for async coordination  
3. **Output Verification**: Check file existence with `fs.existsSync` and content validation
4. **Error Handling**: Test invalid inputs and edge cases

Sources: `tests/cli_test.js:16-17`, `tests/lib/read-sources_test.js:11-13`, `tests/lib/find-files_test.js:11`, `tests/lib/find-map_test.js:11`, `tests/lib/write-sources_test.js:11`, `tests/index_test.js:11`

## Running Tests

Tests are executed through the standard npm test script, which runs all test files through the tape framework. The testing process validates both individual module functionality and complete end-to-end CLI workflows.

Coverage reporting is handled by the `c8` tool, which provides detailed code coverage metrics for both unit and integration tests. The CI/CD pipeline automatically runs the full test suite on multiple Node.js versions and platforms to ensure compatibility.

Sources: Based on overall project structure and standard Node.js testing practices

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting-and-unit-testing.yml](.github/workflows/linting-and-unit-testing.yml)
- [appveyor.yml](appveyor.yml)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) pipeline configuration for the shuji project. It details the automated testing infrastructure, quality gates, and cross-platform validation that ensures code quality and reliability across multiple environments.

For information about the testing strategy and test suites themselves, see [Testing](#6.1). For project configuration and dependency management, see [Configuration & Dependencies](#5).

## CI/CD Pipeline Overview

The shuji project employs a multi-platform CI/CD strategy using GitHub Actions as the primary CI system and AppVeyor for Windows-specific validation. The pipeline enforces code quality through automated linting, comprehensive testing, and coverage reporting.

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    A["push"] --> B["linting-and-unit-testing.yml"]
    A --> C["appveyor.yml"]
    
    B --> D["ubuntu-latest"]
    C --> E["windows"]
    
    D --> F["actions/checkout@v4"]
    D --> G["actions/setup-node@v4"]
    D --> H["npm ci"]
    D --> I["npm run lint"]
    D --> J["npm test"]
    D --> K["npm run coverage"]
    D --> L["codecov/codecov-action@v5"]
    
    E --> M["Install-Product node"]
    E --> N["npm install"]
    E --> O["npm run lint"]
    E --> P["npm test"]
    
    L --> Q["codecov.io"]
    
    subgraph "Quality Gates"
        I
        J
        K
        O
        P
    end
```

Sources: [.github/workflows/linting-and-unit-testing.yml:1-32](), [appveyor.yml:1-31]()

## GitHub Actions Workflow

The primary CI pipeline runs on GitHub Actions using the workflow defined in `linting-and-unit-testing.yml`. This workflow executes on every push to any branch and provides comprehensive validation on Ubuntu Linux.

### Workflow Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| Name | `Node.js v22 CI` | Workflow identifier |
| Trigger | `on: [push]` | Runs on every push event |
| Runner | `ubuntu-latest` | Linux environment |
| Node Version | `22.x` | Latest LTS Node.js |

### Pipeline Steps

The GitHub Actions workflow executes the following steps in sequence:

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Repo as "Repository"
    participant Node as "Node.js Runtime"
    participant Codecov as "codecov.io"
    
    GHA->>Repo: "actions/checkout@v4"
    GHA->>Node: "actions/setup-node@v4"
    Note over Node: "node-version: 22.x"
    GHA->>Node: "npm ci"
    GHA->>Node: "npm run lint"
    GHA->>Node: "npm test"
    GHA->>Node: "npm run coverage"
    GHA->>Codecov: "codecov/codecov-action@v5"
    Note over Codecov: "files: coverage.lcov"
```

The workflow uses pinned action versions for security:
- `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4)
- `actions/setup-node@v4`
- `codecov/codecov-action@v5`

Sources: [.github/workflows/linting-and-unit-testing.yml:11-32]()

## AppVeyor Configuration

AppVeyor provides Windows-specific CI validation, ensuring cross-platform compatibility. The configuration is optimized for fast execution with caching and matrix build strategies.

### AppVeyor Settings

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Node Version | `22` | Matches GitHub Actions |
| Clone Depth | `1` | Shallow clone for speed |
| Cache | `node_modules` | Dependency caching |
| Matrix Strategy | `fast_finish: true` | Fail fast on errors |

### Windows Pipeline Steps

```mermaid
graph LR
    A["git config longpaths"] --> B["Install-Product node"]
    B --> C["npm install"]
    C --> D["npm run lint"]
    D --> E["npm test"]
    
    subgraph "Environment Setup"
        A
        B
    end
    
    subgraph "Quality Validation"
        D
        E
    end
```

The AppVeyor pipeline enables long path support for Windows compatibility and runs the core quality gates without coverage reporting.

Sources: [appveyor.yml:9-28]()

## Quality Gates

Both CI systems enforce identical quality gates to ensure consistent code standards across platforms.

### Quality Gate Matrix

| Gate | GitHub Actions | AppVeyor | Purpose |
|------|----------------|----------|---------|
| Linting | `npm run lint` | `npm run lint` | Code style validation |
| Testing | `npm test` | `npm test` | Functional validation |
| Coverage | `npm run coverage` | ❌ | Coverage measurement |

### Quality Gate Flow

```mermaid
flowchart TD
    A["Code Push"] --> B["eslint.config.js"]
    A --> C["tape tests"]
    A --> D["c8 coverage"]
    
    B --> E["ESLint Analysis"]
    C --> F["Unit Test Execution"]
    D --> G["Coverage Measurement"]
    
    E --> H{Pass?}
    F --> I{Pass?}
    G --> J{Pass?}
    
    H -->|No| K["CI Failure"]
    I -->|No| K
    J -->|No| K
    
    H -->|Yes| L["Quality Gate Passed"]
    I -->|Yes| L
    J -->|Yes| L
    
    L --> M["codecov.io Upload"]
```

Sources: [.github/workflows/linting-and-unit-testing.yml:22-25](), [appveyor.yml:27-28]()

## Coverage Reporting

The GitHub Actions workflow integrates with Codecov for coverage reporting and tracking. Coverage data is generated using the `c8` tool and uploaded in LCOV format.

### Coverage Integration

The coverage reporting process uses the `codecov/codecov-action@v5` action with the following configuration:

```yaml
token: ${{ secrets.CODECOV_TOKEN }}
files: coverage.lcov
```

The `CODECOV_TOKEN` secret provides authenticated access to the Codecov service for coverage report uploads.

Sources: [.github/workflows/linting-and-unit-testing.yml:27-32]()

## Cross-Platform Testing

The dual CI system ensures shuji works correctly across different operating systems and environments.

### Platform Coverage Matrix

| Platform | CI System | Environment | Node Version |
|----------|-----------|-------------|--------------|
| Linux | GitHub Actions | `ubuntu-latest` | `22.x` |
| Windows | AppVeyor | Windows Server | `22` |

### Platform-Specific Configurations

```mermaid
graph TB
    subgraph "GitHub Actions (Linux)"
        GA1["actions/checkout@v4"]
        GA2["actions/setup-node@v4"]
        GA3["npm ci"]
        GA4["Quality Gates"]
        GA5["codecov upload"]
    end
    
    subgraph "AppVeyor (Windows)"
        AV1["git config longpaths"]
        AV2["Install-Product node"]
        AV3["npm install"]
        AV4["Quality Gates"]
    end
    
    GA1 --> GA2 --> GA3 --> GA4 --> GA5
    AV1 --> AV2 --> AV3 --> AV4
```

The Windows configuration includes the `git config --global core.longpaths true` setting to handle Windows path length limitations that might affect the shuji file processing functionality.

Sources: [.github/workflows/linting-and-unit-testing.yml:1-32](), [appveyor.yml:9-31]()