<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 3 Architecture · fetched 2026-11-16 -->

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

