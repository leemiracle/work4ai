<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidriff/__init__.py](ghidriff/__init__.py)
- [setup.cfg](setup.cfg)

</details>



This document provides a comprehensive overview of `ghidriff`, a Ghidra-based binary diffing engine that provides command-line binary comparison capabilities with automated analysis and rich output formatting. The system is designed primarily for patch diffing workflows, enabling rapid identification of added, deleted, and modified functions between binary versions.

For detailed information about specific diffing algorithms, see [Diffing Implementations](#3). For command-line usage and configuration options, see [Command Line Interface](#4). For development environment setup, see [Development Environment](#5).

## Purpose and Core Capabilities

`ghidriff` leverages Ghidra's powerful binary analysis capabilities through `pyghidra` to perform automated binary diffing. The system processes two or more binary files, performs Ghidra analysis on each, and then uses various correlation algorithms to match functions between versions to identify changes.

**Core System Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["__main__.py<br/>main()"]
        PARSER["parser.py<br/>get_parser()"]
    end
    
    subgraph "Diff Engine Hierarchy" 
        GDE["GhidraDiffEngine<br/>(Abstract Base)"]
        VTD["VersionTrackingDiff"]
        SD["SimpleDiff"] 
        SGD["StructualGraphDiff"]
        
        GDE -.-> VTD
        GDE -.-> SD
        GDE -.-> SGD
    end
    
    subgraph "Ghidra Integration"
        PG["pyghidra<br/>Ghidra Python Bridge"]
        PROJ["Ghidra Project<br/>Management"]
        ANAL["Binary Analysis<br/>& Decompilation"]
    end
    
    subgraph "Output Generation"
        MD["GhidriffMarkdown<br/>Report Generator"]
        JSON["JSON Export"]
        HTML["Side-by-Side HTML"]
    end
    
    MAIN --> PARSER
    PARSER --> GDE
    GDE --> PG
    PG --> PROJ
    PROJ --> ANAL
    VTD --> MD
    SD --> MD  
    SGD --> MD
    MD --> JSON
    MD --> HTML
```

Sources: [README.md:11-17](), [ghidriff/__init__.py:5-8](), [setup.cfg:2-6]()

## System Workflow and Data Processing

The system follows a structured workflow that transforms binary files into comprehensive diff reports through Ghidra's analysis pipeline.

**Binary Processing Pipeline**

```mermaid
flowchart LR
    subgraph "Input Stage"
        OLD["Old Binary<br/>(e.g. ntoskrnl.exe.v1)"]
        NEW["New Binary<br/>(e.g. ntoskrnl.exe.v2)"]
        SYMS["Symbol Files<br/>(PDB, etc.)"]
        OPTS["Program Options<br/>(JSON Config)"]
    end
    
    subgraph "Ghidra Analysis"
        CREATE["create_project()<br/>GhidraDiffEngine"]
        IMPORT["import_to_ghidra()<br/>Binary Import"]
        ANALYZE["analyze_program()<br/>Ghidra Analysis"]
        DECOMP["Decompilation<br/>& Symbol Resolution"]
    end
    
    subgraph "Correlation Engine"
        FIND["find_matches()<br/>(Abstract Method)"]
        EXACT["ExactBytesFunctionHasher"]
        STRUCT["StructuralGraphHash"] 
        SYMBOLS["SymbolsHash"]
        BSIM["BSIM Integration"]
    end
    
    subgraph "Output Processing"
        PDIFF["pdiff Object<br/>(Structured Results)"]
        RENDER["render_diff()<br/>GhidriffMarkdown"]
        FILES["Output Files<br/>(.md, .json, .html)"]
    end
    
    OLD --> CREATE
    NEW --> CREATE
    SYMS --> IMPORT
    OPTS --> ANALYZE
    
    CREATE --> IMPORT
    IMPORT --> ANALYZE  
    ANALYZE --> DECOMP
    
    DECOMP --> FIND
    FIND --> EXACT
    FIND --> STRUCT
    FIND --> SYMBOLS
    FIND --> BSIM
    
    EXACT --> PDIFF
    STRUCT --> PDIFF
    SYMBOLS --> PDIFF
    BSIM --> PDIFF
    
    PDIFF --> RENDER
    RENDER --> FILES
```

Sources: [README.md:21-36](), [README.md:95-102]()

## Core Components and Class Hierarchy

The system is built around an extensible engine architecture with multiple implementation strategies for different diffing scenarios.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `GhidraDiffEngine` | Abstract base class defining diffing workflow | `find_matches()`, `create_project()`, `analyze_program()` |
| `VersionTrackingDiff` | Advanced correlator-based diffing (default) | Multiple correlation algorithms |
| `SimpleDiff` | Symbol-based diffing for basic scenarios | Symbol name matching |
| `StructualGraphDiff` | Graph-based structural comparison | Halvar's structural graph analysis | 
| `GhidriffMarkdown` | Report generation and formatting | `render_diff()`, format output |

**Engine Implementation Architecture**

```mermaid
graph TB
    subgraph "Abstract Interface"
        ABS["GhidraDiffEngine<br/>find_matches() @abstractmethod<br/>create_project()<br/>analyze_program()"]
    end
    
    subgraph "Concrete Implementations"
        VTD["VersionTrackingDiff<br/>find_matches()"]
        SD["SimpleDiff<br/>find_matches()"] 
        SGD["StructualGraphDiff<br/>find_matches()"]
    end
    
    subgraph "Correlation Algorithms"
        CORR["correlators.py"]
        EXACT["ExactBytesFunctionHasher"]
        INSTRUCT["ExactInstructionsFunctionHasher"]
        GRAPH["StructuralGraphHasher"]
        MNEMONIC["ExactMnemonicsFunctionHasher"]
        BSIM_CORR["BSIMCorrelator"]
    end
    
    subgraph "Output Generation"
        MARKDOWN["GhidriffMarkdown<br/>render_diff()<br/>generate_markdown()"]
        EXPORT["JSON/HTML Export"]
    end
    
    ABS -.-> VTD
    ABS -.-> SD
    ABS -.-> SGD
    
    VTD --> CORR
    CORR --> EXACT
    CORR --> INSTRUCT  
    CORR --> GRAPH
    CORR --> MNEMONIC
    CORR --> BSIM_CORR
    
    VTD --> MARKDOWN
    SD --> MARKDOWN
    SGD --> MARKDOWN
    MARKDOWN --> EXPORT
```

Sources: [README.md:128-136](), [ghidriff/__init__.py:5-8]()

## Key Features and Capabilities

`ghidriff` provides comprehensive binary analysis and comparison capabilities designed for security research and patch analysis:

### Primary Features

- **Single-Command Diffing**: Reduces complex patch diffing to a single command execution
- **Multiple Output Formats**: Generates markdown reports, JSON data, and side-by-side HTML comparisons  
- **Symbol Integration**: Automatic symbol server integration for enhanced analysis accuracy
- **Threaded Processing**: Parallel analysis and correlation for improved performance
- **Docker Support**: Containerized execution environment with pre-configured Ghidra

### Advanced Capabilities

- **Meta Diffing**: Analysis of binary strings, calling patterns, and metadata changes
- **Social Diffing**: Output optimized for sharing via GitHub Gists, blogs, and documentation
- **Custom Analysis**: Support for custom analyzer settings via JSON configuration
- **Base Address Handling**: Custom base address support for firmware and bootloader analysis
- **Multi-Version Support**: Comparison of multiple binary versions in sequence

### Performance Characteristics

The system is optimized for speed and accuracy, capable of processing large binaries efficiently:

- Full Windows kernel diffing in under a minute (post-analysis)
- Parallel function correlation using multiple algorithms
- Intelligent caching of analysis results via Ghidra projects
- Memory-efficient processing with configurable JVM parameters

Sources: [README.md:46-76](), [setup.cfg:30-32]()

## Architecture Benefits and Design Goals

The modular architecture supports the core design goals established for the system:

| Goal | Implementation |
|------|----------------|
| **Find all changes** | Multiple correlation algorithms with fallback strategies |
| **Automation foundation** | Command-line interface with scriptable JSON output |
| **Simple, Fast, Accurate** | Single-command execution with optimized correlation |
| **Resilient** | Error handling and graceful degradation |
| **Extendable** | Abstract base class for custom implementations |
| **Easy result sharing** | Markdown and HTML output formats |

The system leverages Ghidra's mature binary analysis capabilities while providing a streamlined workflow specifically optimized for patch diffing scenarios. The extensible engine architecture allows for custom diffing strategies while maintaining consistent project management and output formatting.

Sources: [README.md:68-77](), [README.md:104-126]()

---

