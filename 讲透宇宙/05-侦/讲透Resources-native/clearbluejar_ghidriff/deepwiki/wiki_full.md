# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/ghidra_diff_engine.py](ghidriff/ghidra_diff_engine.py)
- [ghidriff/markdown.py](ghidriff/markdown.py)

</details>



This document provides a detailed examination of ghidriff's core architecture, focusing on the abstract base class design, the integration between diffing engines and report generation, and the overall system design patterns that enable extensible binary analysis workflows.

For information about specific diffing implementation strategies, see [Diffing Implementations](#3). For command-line usage and configuration, see [Command Line Interface](#4).

## Purpose and Design Philosophy

The ghidriff architecture is built around a pluggable diffing engine system where different correlation strategies can be implemented while sharing common infrastructure for Ghidra integration, symbol analysis, and report generation. The system follows these key design principles:

- **Abstract Base Class Pattern**: `GhidraDiffEngine` defines the contract for all diffing implementations
- **Composition over Inheritance**: Core functionality is mixed in through the `GhidriffMarkdown` base class
- **Separation of Concerns**: Distinct layers for Ghidra integration, analysis, and reporting
- **Configurable Analysis Pipeline**: Extensive configuration options for different analysis scenarios

## System Overview

```mermaid
graph TB
    subgraph "Core Engine Architecture"
        GDE["GhidraDiffEngine<br/>(Abstract Base Class)"]
        GMD["GhidriffMarkdown<br/>(Report Generation)"]
        
        GDE --> |inherits from| GMD
    end
    
    subgraph "Ghidra Integration"
        HLP["HeadlessLoggingPyGhidraLauncher"]
        PROJ["Ghidra Project Management"]
        DECOMP["Decompiler Pool"]
        SYMS["Symbol Enhancement"]
        
        HLP --> PROJ
        PROJ --> DECOMP
        PROJ --> SYMS
    end
    
    subgraph "Analysis Pipeline"
        SETUP["setup_project()"]
        ANALYZE["analyze_program()"]
        FIND["find_matches()"]
        DIFF["diff_bins()"]
        
        SETUP --> ANALYZE
        ANALYZE --> FIND
        FIND --> DIFF
    end
    
    subgraph "Output Generation"
        PDIFF["pdiff Dictionary"]
        JSON["JSON Output"]
        MD["Markdown Report"]
        HTML["Side-by-Side HTML"]
        
        PDIFF --> JSON
        PDIFF --> MD
        PDIFF --> HTML
    end
    
    GDE --> HLP
    GDE --> SETUP
    DIFF --> PDIFF
    GMD --> JSON
    GMD --> MD
    GMD --> HTML
```

**Sources:** [ghidriff/ghidra_diff_engine.py:51-79](), [ghidriff/markdown.py:13-30]()

## Core Class Architecture

The system's architecture centers around two primary classes that work together to provide comprehensive binary diffing capabilities:

```mermaid
classDiagram
    class GhidriffMarkdown {
        +setup_logger()
        +gen_diff_md()
        +gen_sxs_html_from_pdiff()
        +gen_metadata_diff()
        +gen_mermaid_diff_flowchart()
        +gen_table_from_dict()
    }
    
    class GhidraDiffEngine {
        <<abstract>>
        +__init__(args, verbose, threaded, ...)
        +setup_project()
        +analyze_program()
        +diff_bins()
        +enhance_sym()
        +find_matches()* 
        +dump_pdiff_to_path()
        -decompilers: dict
        -project: GhidraProject
        -esym_memo: dict
    }
    
    class HeadlessLoggingPyGhidraLauncher {
        +__init__(verbose, log_path)
        +_launch()
        -log_path: Path
    }
    
    GhidraDiffEngine --|> GhidriffMarkdown : inherits
    GhidraDiffEngine --> HeadlessLoggingPyGhidraLauncher : uses
    
    note for GhidraDiffEngine "Abstract base class for all diffing implementations"
    note for GhidriffMarkdown "Provides report generation capabilities"
```

**Sources:** [ghidriff/ghidra_diff_engine.py:51-174](), [ghidriff/markdown.py:13-30](), [ghidriff/ghidra_diff_engine.py:28-49]()

## Analysis Pipeline Architecture

The core analysis pipeline follows a structured workflow from binary import through final report generation:

```mermaid
flowchart TD
    START["Engine Initialization"] --> LAUNCHER["HeadlessLoggingPyGhidraLauncher.start()"]
    LAUNCHER --> PROJECT["setup_project()"]
    
    PROJECT --> IMPORT["Import Binaries"]
    IMPORT --> SYMBOLS["Configure Symbol Servers"]
    SYMBOLS --> ANALYZE["analyze_program()"]
    
    ANALYZE --> DECOMP_SETUP["setup_decompliers()"]
    DECOMP_SETUP --> FIND["find_matches()"]
    
    FIND --> ENHANCE["enhance_sym() Pool"]
    ENHANCE --> DIFF_PROCESS["Process Matches & Unmatched"]
    DIFF_PROCESS --> PDIFF["Generate pdiff Dictionary"]
    
    PDIFF --> OUTPUT_JSON["dump_pdiff_to_path()"]
    PDIFF --> OUTPUT_MD["gen_diff_md()"]
    PDIFF --> OUTPUT_HTML["gen_sxs_html_from_pdiff()"]
    
    OUTPUT_JSON --> CLEANUP["shutdown_decompilers()"]
    OUTPUT_MD --> CLEANUP
    OUTPUT_HTML --> CLEANUP
```

**Sources:** [ghidriff/ghidra_diff_engine.py:453-602](), [ghidriff/ghidra_diff_engine.py:849-943](), [ghidriff/ghidra_diff_engine.py:1367-1742]()

## Symbol Enhancement System

The `enhance_sym()` method is central to ghidriff's analysis capability, providing detailed symbol information through memoization for performance:

```mermaid
graph TB
    subgraph "Symbol Enhancement Pipeline"
        SYM["Symbol Input"]
        MEMO_CHECK["esym_memo Cache Check"]
        FUNC_CHECK["Function Type Check"]
        
        SYM --> MEMO_CHECK
        MEMO_CHECK --> |"Cache Miss"| FUNC_CHECK
        MEMO_CHECK --> |"Cache Hit"| RETURN["Return Cached esym"]
        
        FUNC_CHECK --> |"SymbolType.FUNCTION"| FUNC_PROC["Function Processing"]
        FUNC_CHECK --> |"Other Symbol"| SYM_PROC["Symbol Processing"]
        
        FUNC_PROC --> DECOMP["Decompilation"]
        FUNC_PROC --> INSTR["Instruction Analysis"]
        FUNC_PROC --> BLOCKS["Basic Block Analysis"]
        FUNC_PROC --> REFS["Reference Analysis"]
        
        DECOMP --> ESYM["Enhanced Symbol Dict"]
        INSTR --> ESYM
        BLOCKS --> ESYM
        REFS --> ESYM
        
        SYM_PROC --> REF_ANALYSIS["Reference Type Analysis"]
        REF_ANALYSIS --> ESYM
        
        ESYM --> CACHE["Cache in esym_memo"]
        CACHE --> RETURN
    end
```

The enhanced symbol structure contains comprehensive metadata:

| Field | Function Symbols | Non-Function Symbols | Description |
|-------|------------------|---------------------|-------------|
| `name` | ✓ | ✓ | Symbol name |
| `fullname` | ✓ | ✓ | Full qualified name |
| `address` | ✓ | ✓ | Memory address |
| `refcount` | ✓ | ✓ | Reference count |
| `code` | ✓ | ✗ | Decompiled C code |
| `instructions` | ✓ | ✗ | Assembly instructions |
| `blocks` | ✓ | ✗ | Basic block mnemonics |
| `called` | ✓ | ✗ | Called functions |
| `calling` | ✓ | ✗ | Calling functions |
| `sig` | ✓ | ✗ | Function signature |
| `reftypes` | ✗ | ✓ | Reference types |

**Sources:** [ghidriff/ghidra_diff_engine.py:323-451](), [ghidriff/ghidra_diff_engine.py:1528-1540]()

## Decompiler Management

The system manages multiple decompiler instances for parallel processing:

```mermaid
graph LR
    subgraph "Decompiler Pool Architecture"
        SETUP["setup_decompliers()"]
        
        subgraph "Per-Program Decompilers"
            P1_DECOMP["Program 1 Decompilers"]
            P2_DECOMP["Program 2 Decompilers"]
            
            subgraph "Thread Pool"
                D1["DecompInterface[0]"]
                D2["DecompInterface[1]"]
                DN["DecompInterface[n]"]
                AVAIL["Available Queue"]
            end
        end
        
        DECOMPILE["decompile_func()"]
        RESULT["DecompileResults"]
        
        SETUP --> P1_DECOMP
        SETUP --> P2_DECOMP
        P1_DECOMP --> D1
        P1_DECOMP --> D2
        P2_DECOMP --> D1
        P2_DECOMP --> D2
        D1 --> AVAIL
        D2 --> AVAIL
        DN --> AVAIL
        
        AVAIL --> DECOMPILE
        DECOMPILE --> RESULT
        RESULT --> AVAIL
    end
```

**Sources:** [ghidriff/ghidra_diff_engine.py:604-652](), [ghidriff/ghidra_diff_engine.py:672-705]()

## Configuration and Extensibility

The engine supports extensive configuration through the argument system and program options:

```mermaid
graph TB
    subgraph "Configuration Architecture"
        ARGS["Command Line Arguments"]
        DEFAULTS["get_default_args()"]
        PARSER["add_ghidra_args_to_parser()"]
        
        ARGS --> ENGINE_INIT["GhidraDiffEngine.__init__()"]
        DEFAULTS --> PARSER
        PARSER --> ARGS
        
        subgraph "Configuration Categories"
            GHIDRA_OPTS["Ghidra Project Options"]
            ENGINE_OPTS["Engine Options"]
            BSIM_OPTS["BSIM Options"]
            JVM_OPTS["JVM Options"]
            MD_OPTS["Markdown Options"]
        end
        
        ENGINE_INIT --> GHIDRA_OPTS
        ENGINE_INIT --> ENGINE_OPTS
        ENGINE_INIT --> BSIM_OPTS
        ENGINE_INIT --> JVM_OPTS
        ENGINE_INIT --> MD_OPTS
        
        GHIDRA_OPTS --> PROJECT_SETUP["Project Setup"]
        ENGINE_OPTS --> ANALYSIS_BEHAVIOR["Analysis Behavior"]
        BSIM_OPTS --> CORRELATION["Correlation Strategy"]
        JVM_OPTS --> PERFORMANCE["Performance Tuning"]
        MD_OPTS --> OUTPUT_FORMAT["Output Formatting"]
    end
```

**Sources:** [ghidriff/ghidra_diff_engine.py:175-269](), [ghidriff/ghidra_diff_engine.py:56-172]()

## Abstract Method Contract

The `find_matches()` method defines the core contract that all diffing implementations must fulfill:

```python
@abstractmethod
def find_matches(
        self,
        p1: "ghidra.program.model.listing.Program",
        p2: "ghidra.program.model.listing.Program"
) -> list:
    """
    Find matching and unmatched functions between `p1` and `p2`
    return `[unmatched, matched, skip_types]`
    `unmatched` : list of symbols that have not been matched
    `matched` : list of symbols that have been matched  
    `skip_types`: list of match combinations that should not be considered for diffing
    """
```

This contract enables different correlation strategies while maintaining consistent data flow through the analysis pipeline.

**Sources:** [ghidriff/ghidra_diff_engine.py:1207-1220]()

---

# Page: Diffing Engine Base Class

# Diffing Engine Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/__init__.py](ghidriff/__init__.py)
- [ghidriff/ghidra_diff_engine.py](ghidriff/ghidra_diff_engine.py)
- [ghidriff/markdown.py](ghidriff/markdown.py)

</details>



This document covers the `GhidraDiffEngine` abstract base class, which serves as the foundation for all binary diffing implementations in ghidriff. The class orchestrates the entire diffing process from PyGhidra initialization through binary analysis to final result generation.

For information about specific diffing implementations, see [Version Tracking Diff](#3.1), [Simple and Structural Graph Diff](#3.3). For report generation details, see [Report Generation](#2.2).

## Purpose and Architecture

The `GhidraDiffEngine` class provides a standardized framework for binary diffing by handling common operations like Ghidra project management, binary analysis, and symbol processing. It defines the contract that all diffing engines must implement while providing extensive shared functionality.

### Class Hierarchy

```mermaid
classDiagram
    class GhidriffMarkdown {
        +gen_diff_md()
        +gen_esym_table()
        +gen_code_table_diff_html()
    }
    
    class GhidraDiffEngine {
        <<abstract>>
        +__init__()
        +setup_project()
        +analyze_project()
        +diff_bins()
        +find_matches()* 
        +enhance_sym()
        -esym_memo
        -decompilers
        -project
    }
    
    class VersionTrackingDiff {
        +find_matches()
        +run_correlators()
    }
    
    class SimpleDiff {
        +find_matches()
    }
    
    class StructualGraphDiff {
        +find_matches()
    }
    
    GhidriffMarkdown <|-- GhidraDiffEngine
    GhidraDiffEngine <|-- VersionTrackingDiff
    GhidraDiffEngine <|-- SimpleDiff
    GhidraDiffEngine <|-- StructualGraphDiff
```

Sources: [ghidriff/ghidra_diff_engine.py:51-54](), [ghidriff/__init__.py:5-8]()

## Initialization and Configuration

The `GhidraDiffEngine` constructor accepts extensive configuration options for controlling PyGhidra, JVM settings, analysis parameters, and diffing behavior.

### PyGhidra and JVM Management

```mermaid
flowchart TD
    A["HeadlessLoggingPyGhidraLauncher"] --> B["JVM Configuration"]
    B --> C["Memory Settings"]
    B --> D["Crash Handling"]
    B --> E["Custom JVM Args"]
    C --> F["-XX:MaxRAMPercentage"]
    D --> G["-XX:+CrashOnOutOfMemoryError"]
    D --> H["-XX:+HeapDumpOnOutOfMemoryError"]
    E --> I["User Provided Args"]
    A --> J["Application Launch"]
    J --> K["Ghidra Installation"]
    K --> L["Version Logging"]
```

The engine uses a custom `HeadlessLoggingPyGhidraLauncher` that extends PyGhidra's launcher to support configurable log file paths. Key JVM configurations include:

- **Memory Management**: Configurable RAM percentage allocation via `max_ram_percent`
- **Error Handling**: Automatic crash dumps on out-of-memory conditions
- **Logging**: Separate application and engine log paths

Sources: [ghidriff/ghidra_diff_engine.py:28-49](), [ghidriff/ghidra_diff_engine.py:94-129]()

### Configuration Parameters

The engine accepts numerous configuration parameters grouped into logical categories:

| Category | Key Parameters | Purpose |
|----------|----------------|---------|
| **Analysis** | `force_analysis`, `force_diff`, `verbose_analysis` | Control analysis behavior |
| **Threading** | `threaded`, `max_workers` | Concurrent processing |
| **Symbols** | `no_symbols`, `gdts`, `base_address` | Symbol and binary configuration |
| **BSIM** | `bsim`, `bsim_full` | Binary similarity matching |
| **Filtering** | `min_func_len`, `max_section_funcs` | Result filtering |

Sources: [ghidriff/ghidra_diff_engine.py:56-79](), [ghidriff/ghidra_diff_engine.py:176-261]()

## Project Setup and Binary Management

The engine manages Ghidra projects through a structured workflow that handles binary import, symbol configuration, and analysis preparation.

### Project Setup Workflow

```mermaid
flowchart TD
    A["setup_project()"] --> B["Create/Open GhidraProject"]
    B --> C["Import Binary Files"]
    C --> D["Generate Unique Names"]
    D --> E["Configure Base Address"]
    E --> F["Setup Symbol Server"]
    F --> G["Configure PDB Analyzers"]
    G --> H["Validate Analysis State"]
    
    D --> I["gen_proj_bin_name_from_path()"]
    I --> J["filename-sha1hash"]
    
    F --> K["LocalSymbolStore"]
    F --> L["HttpSymbolServer"]
    F --> M["SymbolServerService"]
```

The project setup process includes several critical steps:

1. **Binary Import**: Files are imported with unique names based on filename and SHA1 hash to prevent collisions
2. **Symbol Configuration**: Automatic setup of Microsoft symbol servers for Windows binaries
3. **PDB Integration**: Configuration of PDB analyzers with appropriate trust settings
4. **Analysis Validation**: Verification of import success and symbol availability

Sources: [ghidriff/ghidra_diff_engine.py:453-602](), [ghidriff/ghidra_diff_engine.py:1327-1333]()

## Symbol Enhancement and Memoization

The engine implements sophisticated symbol enhancement with memoization for performance optimization.

### Enhanced Symbol Structure

```mermaid
flowchart LR
    A["Symbol"] --> B["enhance_sym()"]
    B --> C{"Symbol Type"}
    C -->|Function| D["Function Analysis"]
    C -->|Non-Function| E["Reference Analysis"]
    
    D --> F["Instructions"]
    D --> G["Basic Blocks"]
    D --> H["Called Functions"]
    D --> I["Calling Functions"]
    D --> J["Decompilation"]
    
    E --> K["Reference Types"]
    E --> L["Parent Symbol"]
    E --> M["Reference Count"]
    
    F --> N["esym_memo Cache"]
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

The `enhance_sym` method creates standardized enhanced symbol objects (`esym`) containing:

- **Function Symbols**: Instructions, mnemonics, basic blocks, calling relationships, decompiled code
- **Non-Function Symbols**: Reference types, parent symbols, calling functions
- **Memoization**: Results cached in `esym_memo` for performance

Sources: [ghidriff/ghidra_diff_engine.py:323-451](), [ghidriff/ghidra_diff_engine.py:151-152]()

## Decompiler Management

The engine manages multiple decompiler instances for concurrent processing, with separate pools for each program.

### Decompiler Architecture

```mermaid
flowchart TD
    A["setup_decompliers()"] --> B{"Threading Mode"}
    B -->|Threaded| C["Multiple DecompInterface"]
    B -->|Single| D["Single DecompInterface"]
    
    C --> E["Program 1 Pool"]
    C --> F["Program 2 Pool"]
    
    E --> G["Worker 0"]
    E --> H["Worker 1"]
    E --> I["Worker N"]
    
    F --> J["Worker 0"]
    F --> K["Worker 1"]
    F --> L["Worker N"]
    
    G --> M["Available Queue"]
    H --> M
    I --> M
    J --> N["Available Queue"]
    K --> N
    L --> N
    
    O["decompile_func()"] --> P["Get Available Worker"]
    P --> Q["Decompile Function"]
    Q --> R["Return to Available"]
```

The decompiler management system:

- **Concurrent Processing**: Multiple decompiler instances per program for parallel decompilation
- **Resource Pooling**: Available worker tracking with atomic list operations
- **Configuration**: Increased payload size (100MB) and program-specific options

Sources: [ghidriff/ghidra_diff_engine.py:604-705](), [ghidriff/ghidra_diff_engine.py:144-145]()

## Abstract Interface and Diffing Workflow

The core abstraction is the `find_matches` method that each implementation must provide.

### Abstract Method Contract

```python
@abstractmethod
def find_matches(
    self,
    p1: "ghidra.program.model.listing.Program",
    p2: "ghidra.program.model.listing.Program"
) -> list:
    """
    Find matching and unmatched functions between `p1` and `p2`
    return `[unmatched, matched, skip_types]`
    """
```

### Binary Diffing Workflow

```mermaid
flowchart TD
    A["diff_bins()"] --> B["Load Programs"]
    B --> C["Setup Decompilers"]
    C --> D["Architecture Validation"]
    D --> E["Symbol Count Validation"]
    E --> F["Find Non-Function Symbols"]
    F --> G["find_matches() - Abstract"]
    G --> H["Process Matches"]
    H --> I["Enhance Symbols"]
    I --> J["Generate Statistics"]
    J --> K["Create pdiff Object"]
    
    G --> L["unmatched"]
    G --> M["matched"]
    G --> N["skip_types"]
    
    I --> O["ThreadPoolExecutor"]
    O --> P["enhance_sym() calls"]
    P --> Q["Decompilation"]
    P --> R["Function Analysis"]
```

The diffing workflow coordinates:

1. **Program Loading**: Opening binaries from the Ghidra project
2. **Validation**: Architecture and symbol count consistency checks
3. **Symbol Processing**: Non-function symbol matching and function matching via `find_matches`
4. **Enhancement**: Parallel symbol enhancement with threading
5. **Result Generation**: Statistics calculation and `pdiff` object creation

Sources: [ghidriff/ghidra_diff_engine.py:1367-1680](), [ghidriff/ghidra_diff_engine.py:1207-1220]()

## Analysis Configuration

The engine provides sophisticated analysis configuration management supporting custom analyzer options and program-specific settings.

### Analysis Options Management

```mermaid
flowchart LR
    A["Program Options"] --> B["JSON Configuration"]
    B --> C["set_analysis_option()"]
    C --> D{"Option Type"}
    
    D -->|BOOLEAN_TYPE| E["setBoolean()"]
    D -->|STRING_TYPE| F["setString()"]
    D -->|INT_TYPE| G["setInt()"]
    D -->|ENUM_TYPE| H["setEnum()"]
    D -->|DOUBLE_TYPE| I["setDouble()"]
    
    J["Default Optimizations"] --> K["Shared Return Calls"]
    J --> L["Decompiler Parameter ID"]
    J --> M["PDB Universal"]
```

The analysis system supports:

- **Type-Safe Configuration**: Automatic type detection and appropriate setter methods
- **JSON-Based Options**: External configuration file support
- **Performance Optimizations**: Automatic adjustments for large binaries
- **Symbol Integration**: PDB analyzer configuration based on symbol availability

Sources: [ghidriff/ghidra_diff_engine.py:1055-1131](), [ghidriff/ghidra_diff_engine.py:849-943]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/ghidra_diff_engine.py](ghidriff/ghidra_diff_engine.py)
- [ghidriff/markdown.py](ghidriff/markdown.py)

</details>



This document covers the report generation system in ghidriff, which transforms binary diff results into human-readable formats including Markdown reports, JSON output, and side-by-side HTML comparisons. The system takes structured diff data (`pdiff` dictionaries) produced by the diffing engines and converts them into various output formats for analysis and sharing.

For information about the underlying diffing algorithms that produce the data for reports, see [Diffing Engine Base Class](#2.1). For details about specific diffing implementations, see [Diffing Implementations](#3).

## Architecture Overview

The report generation system is built around the `GhidriffMarkdown` class, which is inherited by `GhidraDiffEngine` to provide report generation capabilities to all diffing engines.

```mermaid
graph TB
    subgraph "Report Generation Pipeline"
        PDIFF["pdiff Dictionary<br/>Structured Diff Results"]
        
        subgraph "GhidriffMarkdown Class"
            GENMD["gen_diff_md()"]
            GENSXS["gen_sxs_html_from_pdiff()"]
            GENCOMB["gen_combined_sxs_html_from_pdiff()"]
            GENHTML["gen_code_table_diff_html()"]
        end
        
        subgraph "GhidraDiffEngine Methods"
            DUMP["dump_pdiff_to_path()"]
            MIN["minimise_pdiff()"]
            CRED["gen_credits()"]
        end
        
        subgraph "Output Formats"
            MD["Markdown Report<br/>.md files"]
            JSON["JSON Data<br/>.json files"]
            HTML["Side-by-Side HTML<br/>.html files"]
            MATCHES["Match Data<br/>.matches.json"]
        end
    end
    
    PDIFF --> GENMD
    PDIFF --> GENSXS
    PDIFF --> GENCOMB
    PDIFF --> DUMP
    
    DUMP --> MIN
    DUMP --> CRED
    
    GENMD --> MD
    DUMP --> JSON
    GENSXS --> HTML
    DUMP --> MATCHES
```

**Sources:** [ghidriff/ghidra_diff_engine.py:51](), [ghidriff/markdown.py:13-31](), [ghidriff/ghidra_diff_engine.py:859-1954]()

## Core Components

### GhidriffMarkdown Class

The `GhidriffMarkdown` class provides the foundation for all report generation functionality. It includes methods for creating tables, charts, and formatted output.

```mermaid
graph LR
    subgraph "GhidriffMarkdown Methods"
        DIFF["gen_diff_md()"]
        TABLE["gen_esym_table()"]
        CHART["gen_mermaid_pie_from_dict()"]
        META["gen_metadata_diff()"]
        STRINGS["gen_strings_diff()"]
        FLOW["gen_mermaid_diff_flowchart()"]
    end
    
    subgraph "Helper Methods"
        WRAP["_wrap_with_diff()"]
        CODE["_wrap_with_code()"]
        DETAILS["_wrap_with_details()"]
        CLEAN["_clean_md_header()"]
    end
    
    DIFF --> TABLE
    DIFF --> CHART
    DIFF --> META
    DIFF --> STRINGS
    DIFF --> FLOW
    
    TABLE --> WRAP
    META --> CODE
    STRINGS --> DETAILS
    FLOW --> CLEAN
```

**Sources:** [ghidriff/markdown.py:13-31](), [ghidriff/markdown.py:565-862](), [ghidriff/markdown.py:32-77]()

### Report Output Pipeline

The main entry point for report generation is the `dump_pdiff_to_path()` method, which orchestrates the creation of multiple output formats.

```mermaid
flowchart TD
    START["dump_pdiff_to_path()"]
    MINIMIZE["minimise_pdiff()"]
    
    subgraph "Output Generation"
        WRITEMD["write_diff = True"]
        WRITEJSON["write_json = True"]
        WRITEMATCHES["write_matches = True"]
        WRITESXS["side_by_side = True"]
    end
    
    subgraph "File Creation"
        MDFILE["name.md"]
        JSONFILE["json/name.json"]
        MATCHFILE["json/name.matches.json"]
        HTMLDIR["sxs_html/"]
        COMBINED["combined.html"]
    end
    
    START --> MINIMIZE
    MINIMIZE --> WRITEMD
    MINIMIZE --> WRITEJSON
    MINIMIZE --> WRITEMATCHES
    MINIMIZE --> WRITESXS
    
    WRITEMD --> MDFILE
    WRITEJSON --> JSONFILE
    WRITEMATCHES --> MATCHFILE
    WRITESXS --> HTMLDIR
    WRITESXS --> COMBINED
```

**Sources:** [ghidriff/ghidra_diff_engine.py:859-1954](), [ghidriff/ghidra_diff_engine.py:1828-1857]()

## Markdown Report Generation

The markdown report is the primary human-readable output format, generated by the `gen_diff_md()` method. It includes comprehensive analysis sections with interactive elements.

### Report Structure

```mermaid
graph TD
    TITLE["Report Title"]
    
    subgraph "Visual Charts Section"
        FLOWCHART["Mermaid Diff Flowchart"]
        FUNCPIE["Function Match Pie Chart"]
        SIMPIE["Similarity Pie Chart"]
    end
    
    subgraph "Metadata Section"
        CMDLINE["Command Line Info"]
        BINMETA["Binary Metadata Diff"]
        PROGOPTS["Program Options"]
        STATS["Diff Statistics"]
    end
    
    subgraph "Analysis Sections"
        STRINGS["String Analysis"]
        DELETED["Deleted Functions"]
        ADDED["Added Functions"]
        MODIFIED["Modified Functions"]
        SLIGHT["Slightly Modified"]
    end
    
    TITLE --> FLOWCHART
    FLOWCHART --> FUNCPIE
    FUNCPIE --> SIMPIE
    SIMPIE --> CMDLINE
    CMDLINE --> BINMETA
    BINMETA --> PROGOPTS
    PROGOPTS --> STATS
    STATS --> STRINGS
    STRINGS --> DELETED
    DELETED --> ADDED
    ADDED --> MODIFIED
    MODIFIED --> SLIGHT
```

**Sources:** [ghidriff/markdown.py:565-862](), [ghidriff/markdown.py:399-470](), [ghidriff/markdown.py:472-505]()

### Function Analysis Tables

The system generates detailed tables for function analysis using the `gen_esym_table()` and `gen_esym_table_diff()` methods.

```mermaid
graph LR
    subgraph "Function Metadata"
        NAME["name"]
        FULLNAME["fullname"]
        ADDRESS["address"]
        LENGTH["length"]
        REFCOUNT["refcount"]
        CALLED["called"]
        CALLING["calling"]
        SIGNATURE["sig"]
    end
    
    subgraph "Table Generation"
        SINGLE["gen_esym_table()"]
        DIFF["gen_esym_table_diff()"]
        META["gen_esym_table_diff_meta()"]
    end
    
    subgraph "Output"
        TABLE["Markdown Table"]
        HIGHLIGHT["Highlighted Differences"]
    end
    
    NAME --> SINGLE
    FULLNAME --> DIFF
    ADDRESS --> META
    LENGTH --> SINGLE
    REFCOUNT --> DIFF
    CALLED --> META
    CALLING --> SINGLE
    SIGNATURE --> DIFF
    
    SINGLE --> TABLE
    DIFF --> HIGHLIGHT
    META --> TABLE
```

**Sources:** [ghidriff/markdown.py:79-101](), [ghidriff/markdown.py:103-135](), [ghidriff/markdown.py:137-155]()

## HTML Side-by-Side Generation

The system provides detailed side-by-side HTML comparisons for code differences using Python's `difflib.HtmlDiff`.

### HTML Generation Pipeline

```mermaid
flowchart TD
    PDIFF["pdiff Data"]
    
    subgraph "HTML Generation Methods"
        SINGLE["gen_sxs_html_from_pdiff()"]
        COMBINED["gen_combined_sxs_html_from_pdiff()"]
        TABLE["gen_code_table_diff_html()"]
    end
    
    subgraph "Processing"
        SPLIT["Split Code Lines"]
        STYLE["Apply CSS Styles"]
        TEMPLATE["HTML Template"]
        DEDENT["Dedent for Markdown"]
    end
    
    subgraph "Output Files"
        INDIVIDUAL["Individual Function HTMLs"]
        COMBO["Combined HTML File"]
        CREDITS["Credits Integration"]
    end
    
    PDIFF --> SINGLE
    PDIFF --> COMBINED
    SINGLE --> TABLE
    COMBINED --> TABLE
    
    TABLE --> SPLIT
    SPLIT --> STYLE
    STYLE --> TEMPLATE
    TEMPLATE --> DEDENT
    
    DEDENT --> INDIVIDUAL
    DEDENT --> COMBO
    DEDENT --> CREDITS
```

**Sources:** [ghidriff/markdown.py:220-243](), [ghidriff/markdown.py:176-218](), [ghidriff/markdown.py:245-315]()

### HTML Template Integration

The HTML generation uses difflib's built-in templates but provides customization options:

```mermaid
graph TD
    subgraph "HTML Types"
        INLINE["inline<br/>Table + Style"]
        TABLEONLY["table-only<br/>Just Table"]
        FILE["file<br/>Complete HTML"]
    end
    
    subgraph "Customization"
        TABSIZE["tabsize Parameter"]
        DEDENT["dedent_table Option"]
        CREDITS["Bottom Credits"]
        CHARSET["UTF-8 Encoding"]
    end
    
    subgraph "Template Elements"
        STYLES["CSS Styles"]
        LEGEND["Diff Legend"]
        TABLE["Diff Table"]
        BODY["HTML Body"]
    end
    
    INLINE --> STYLES
    TABLEONLY --> TABLE
    FILE --> BODY
    
    TABSIZE --> TABLE
    DEDENT --> TABLE
    CREDITS --> BODY
    CHARSET --> BODY
```

**Sources:** [ghidriff/markdown.py:245-315](), [ghidriff/markdown.py:310-314]()

## Data Minimization

The `minimise_pdiff()` method reduces memory footprint by converting large arrays to hash values while preserving essential information.

```mermaid
flowchart LR
    subgraph "Function Types"
        ADDED["added"]
        DELETED["deleted"]
        MODIFIED["modified"]
    end
    
    subgraph "Fields to Hash"
        INST["instructions"]
        MNEM["mnemonics"]
        BLOCKS["blocks"]
    end
    
    subgraph "Processing"
        CHECK["Check if List"]
        HASH["hash(tuple(list))"]
        REPLACE["Replace Original"]
    end
    
    ADDED --> INST
    DELETED --> MNEM
    MODIFIED --> BLOCKS
    
    INST --> CHECK
    MNEM --> CHECK
    BLOCKS --> CHECK
    
    CHECK --> HASH
    HASH --> REPLACE
```

**Sources:** [ghidriff/ghidra_diff_engine.py:1828-1857]()

## Visual Chart Generation

The system generates interactive Mermaid diagrams for visual analysis of diff results.

### Chart Types

```mermaid
graph TB
    subgraph "Chart Generation Methods"
        PIE["gen_mermaid_pie_from_dict()"]
        FLOW["gen_mermaid_diff_flowchart()"]
        TABLE["gen_table_from_dict()"]
    end
    
    subgraph "Chart Applications"
        MATCH["Function Matches"]
        SIMILARITY["Code Similarity"]
        STATS["Statistics Overview"]
        BINFLOW["Binary Flow Analysis"]
    end
    
    subgraph "Data Sources"
        COUNTER["Counter Objects"]
        DICTDATA["Dictionary Data"]
        PDIFFSTATS["pdiff['stats']"]
    end
    
    PIE --> MATCH
    PIE --> SIMILARITY
    PIE --> STATS
    FLOW --> BINFLOW
    
    COUNTER --> PIE
    DICTDATA --> FLOW
    PDIFFSTATS --> TABLE
```

**Sources:** [ghidriff/markdown.py:472-505](), [ghidriff/markdown.py:399-470](), [ghidriff/markdown.py:317-332]()

## Command Line Integration

Report generation parameters are configured through command line arguments handled by `add_ghidra_args_to_parser()`.

### Report Options

| Option | Description | Default |
|--------|-------------|---------|
| `--sxs` | Include side-by-side HTML diffs | False |
| `--max-section-funcs` | Max functions per section | 200 |
| `--md-title` | Custom markdown title | None |

```mermaid
graph LR
    subgraph "CLI Arguments"
        SXS["--sxs / side_by_side"]
        MAXFUNC["--max-section-funcs"]
        TITLE["--md-title"]
    end
    
    subgraph "Report Generation"
        DUMPMETHOD["dump_pdiff_to_path()"]
        GENMD["gen_diff_md()"]
        GENSXS["gen_sxs_html_from_pdiff()"]
    end
    
    subgraph "Output Control"
        SECTIONS["Section Limits"]
        HTMLGEN["HTML Generation"]
        MDTITLE["Markdown Title"]
    end
    
    SXS --> HTMLGEN
    MAXFUNC --> SECTIONS
    TITLE --> MDTITLE
    
    HTMLGEN --> GENSXS
    SECTIONS --> GENMD
    MDTITLE --> GENMD
    
    GENSXS --> DUMPMETHOD
    GENMD --> DUMPMETHOD
```

**Sources:** [ghidriff/ghidra_diff_engine.py:262-268](), [ghidriff/ghidra_diff_engine.py:859-1954]()

---

# Page: Diffing Implementations

# Diffing Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/correlators.py](ghidriff/correlators.py)
- [ghidriff/decomp_correlate.py](ghidriff/decomp_correlate.py)
- [ghidriff/simple_diff.py](ghidriff/simple_diff.py)
- [ghidriff/structural_graph_diff.py](ghidriff/structural_graph_diff.py)
- [ghidriff/version_tracking_diff.py](ghidriff/version_tracking_diff.py)

</details>



This document provides an overview of the different binary diffing strategies available in ghidriff. It covers the architectural patterns, implementation classes, and correlation algorithms used to identify matching and modified functions between binary versions.

For detailed information about the base diffing engine architecture, see [Core Architecture](#2). For specific correlator algorithms and function matching techniques, see [Function Correlators](#3.2). For BSIM integration details, see [BSIM Integration](#3.4).

## Diffing Engine Architecture

The ghidriff system implements multiple diffing strategies through a common inheritance pattern. All diffing implementations extend the `GhidraDiffEngine` base class and implement the `find_matches` method to return function correlations.

```mermaid
classDiagram
    class GhidraDiffEngine {
        <<abstract>>
        +find_matches(p1, p2) list
        +enhance_sym(sym) dict
        +get_funcs_from_addr_set(program, addr_set) list
    }
    
    class VersionTrackingDiff {
        +find_matches(p1, p2) list
        +debug_function_hasher(functions, correlators, p1, p2)
        -bsim: bool
        -bsim_full: bool
        -min_func_len: int
    }
    
    class SimpleDiff {
        +find_matches(p1, p2, ignore_FUN) dict
        -_get_compare_key(sym, func) tuple
        -_syms_match(esym, esym2) tuple
    }
    
    class StructualGraphDiff {
        +find_matches(p1, p2, ignore_FUN) dict
        -_get_compare_key(sym, func) tuple
        -_get_compare_key2(sym, func) tuple
    }
    
    GhidraDiffEngine <|-- VersionTrackingDiff
    GhidraDiffEngine <|-- SimpleDiff
    GhidraDiffEngine <|-- StructualGraphDiff
```

**Sources:** [ghidriff/version_tracking_diff.py:17-22](), [ghidriff/simple_diff.py:12-15](), [ghidriff/structural_graph_diff.py:12-15]()

## Implementation Strategies

### VersionTrackingDiff

The `VersionTrackingDiff` class implements the most sophisticated diffing strategy, inspired by Ghidra's Version Tracking functionality. It uses a multi-stage correlation process with exact and fuzzy matching algorithms.

| Stage | Correlator Type | Purpose |
|-------|----------------|---------|
| 1 | Symbol Hash | Match functions by symbol names and metadata |
| 2 | Exact Correlators | Byte-level, instruction-level, and structural exact matches |
| 3 | BSIM | Binary similarity analysis for complex functions |
| 4 | Fuzzy Correlators | Instruction hashing, string references, structural analysis |
| 5 | Implied Matching | Infer matches from existing correlations |
| 6 | Decompilation | Match remaining functions by decompiled code similarity |

**Sources:** [ghidriff/version_tracking_diff.py:17-23](), [ghidriff/version_tracking_diff.py:62-81]()

### SimpleDiff

The `SimpleDiff` class provides basic function matching using simple heuristics. It focuses on name-based matching, parameter counts, and function lengths without complex analysis.

```mermaid
flowchart TD
    A["SimpleDiff.find_matches()"] --> B["Extract symbol sets"]
    B --> C["Identify deleted/added symbols"]
    C --> D["Build function compare keys"]
    D --> E["Match by name + param count"]
    E --> F["Match by heuristics"]
    F --> G["Return matches/unmatched"]
    
    D --> H["_get_compare_key()"]
    H --> I["(namespace, name, refcount, length, paramcount, hash)"]
    
    F --> J["_syms_match()"]
    J --> K["Name+Length"]
    J --> L["Address+Length"]
    J --> M["Param+Length"]
    J --> N["Fullname"]
```

**Sources:** [ghidriff/simple_diff.py:29-48](), [ghidriff/simple_diff.py:50-72]()

### StructualGraphDiff

The `StructualGraphDiff` class implements structural comparison based on control flow graph analysis. It calculates function signatures using basic block counts, edge relationships, and call patterns.

The structural signature includes:
- Function name (cleaned of generated prefixes)
- Number of basic blocks
- Number of edges between blocks  
- Number of call instructions
- Function body size
- Parameter count

**Sources:** [ghidriff/structural_graph_diff.py:59-101]()

## Function Correlator System

The `VersionTrackingDiff` implementation uses a sophisticated correlator system with multiple `FunctionHasher` implementations. Each correlator applies a specific matching algorithm in a defined sequence.

```mermaid
graph TD
    subgraph "Exact Correlators"
        A["ExactBytesFunctionHasher"] --> B["ExactInstructionsFunctionHasher"]
        B --> C["StructuralGraphExactHasher"]
        C --> D["ExactMnemonicsFunctionHasher"]
    end
    
    subgraph "Advanced Correlators"
        E["BSIM"] --> F["BulkInstructionsHasher"]
        F --> G["SigCallingCalledHasher"]
        G --> H["StringsRefsHasher"]
    end
    
    subgraph "Fuzzy Correlators"
        I["StructuralGraphHasher"] --> J["BulkBasicBlockMnemonicHasher"]
        J --> K["StrUniqueFuncRefsHasher"]
        K --> L["SwitchSigHasher"]
    end
    
    D --> E
    H --> I
```

**Sources:** [ghidriff/version_tracking_diff.py:62-81](), [ghidriff/correlators.py:14-509]()

## Matching Process Flow

The complete matching process follows a systematic approach to maximize accuracy while minimizing false positives:

```mermaid
sequenceDiagram
    participant VTD as VersionTrackingDiff
    participant SM as SymbolMatcher
    participant FC as FunctionCorrelators
    participant BSIM as BSIMCorrelator
    participant IM as ImpliedMatching
    participant DC as DecompCorrelate
    
    VTD->>SM: matchSymbol(p1, p2, monitor)
    SM-->>VTD: symbol matches
    
    loop For each correlator
        VTD->>FC: matchFunctions(p1_unmatched, p2_unmatched, hasher)
        FC-->>VTD: function matches
        VTD->>VTD: subtract matches from unmatched sets
    end
    
    VTD->>BSIM: correlate_bsim(matches, p1, p2, address_sets)
    BSIM-->>VTD: similarity matches
    
    VTD->>IM: correlate_implied_matches(matches, missing_funcs)
    IM-->>VTD: implied matches
    
    VTD->>DC: decomp_correlate(matches, missing_funcs)
    DC-->>VTD: decompilation matches
    
    VTD-->>VTD: return [unmatched, matched, skip_types]
```

**Sources:** [ghidriff/version_tracking_diff.py:24-259](), [ghidriff/implied_matches.py](), [ghidriff/decomp_correlate.py:8-47]()

## Correlator Configuration

Each correlator in the `VersionTrackingDiff` sequence is configured with specific parameters:

| Correlator | one_to_one | one_to_many | Purpose |
|------------|------------|-------------|---------|
| `ExactBytesFunctionHasher` | True | False | Identical byte sequences |
| `StructuralGraphExactHasher` | True | False | Identical control flow graphs |
| `BulkInstructionsHasher` | True | False | Instruction set similarity |
| `StructuralGraphHasher` | True | True | Fuzzy structural matching |
| `StringsRefsHasher` | True | False | String reference patterns |

The `one_to_many` flag allows correlators to match multiple functions, which can introduce false positives but captures legitimate code refactoring scenarios.

**Sources:** [ghidriff/version_tracking_diff.py:62-81](), [ghidriff/correlators.py:15-509]()

---

# Page: Version Tracking Diff

# Version Tracking Diff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/correlators.py](ghidriff/correlators.py)
- [ghidriff/decomp_correlate.py](ghidriff/decomp_correlate.py)
- [ghidriff/version_tracking_diff.py](ghidriff/version_tracking_diff.py)

</details>



The Version Tracking Diff is ghidriff's primary binary diffing implementation that uses a multi-stage correlation process to identify matching functions between two binary programs. It leverages Ghidra's built-in correlators along with custom function hashers to achieve high accuracy in function matching across binary versions.

This page covers the `VersionTrackingDiff` class implementation and its correlation strategies. For information about the base diffing engine architecture, see [Diffing Engine Base Class](#2.1). For details on the specific correlator implementations, see [Function Correlators](#3.2).

## Overview

The `VersionTrackingDiff` class extends `GhidraDiffEngine` and implements a sophisticated matching algorithm inspired by Ghidra's Version Tracking feature. The implementation focuses on speed and accuracy by running correlators in a carefully ordered sequence, with each stage removing matched functions from consideration in subsequent stages.

```mermaid
graph TB
    subgraph "VersionTrackingDiff Process Flow"
        START["find_matches()"]
        SYMBOLS["SymbolsHash<br/>Correlator"]
        EXACT["Exact Function<br/>Correlators"]
        FUZZY["Fuzzy Function<br/>Correlators"]
        BSIM["BSIM Binary<br/>Similarity"]
        IMPLIED["Implied<br/>Matching"]
        DECOMP["Decompilation<br/>Correlation"]
        RESULT["Match Results"]
        
        START --> SYMBOLS
        SYMBOLS --> EXACT
        EXACT --> FUZZY
        FUZZY --> BSIM
        BSIM --> IMPLIED
        IMPLIED --> DECOMP
        DECOMP --> RESULT
    end
    
    subgraph "Address Set Management"
        P1_UNMATCHED["p1_unmatched<br/>AddressSet"]
        P2_UNMATCHED["p2_unmatched<br/>AddressSet"]
        P1_MATCHES["p1_matches<br/>AddressSet"]
        P2_MATCHES["p2_matches<br/>AddressSet"]
        
        P1_UNMATCHED -.-> |"subtract matches"| P1_MATCHES
        P2_UNMATCHED -.-> |"subtract matches"| P2_MATCHES
    end
```

**VersionTrackingDiff Multi-Stage Correlation Process**

Sources: [ghidriff/version_tracking_diff.py:17-28](), [ghidriff/version_tracking_diff.py:46-58]()

## Correlation Strategy

The `VersionTrackingDiff` engine implements a hierarchical matching strategy where more reliable correlators run first, removing their matches from consideration by subsequent, less reliable correlators. This approach maximizes accuracy while maintaining reasonable performance.

### Symbol Matching Phase

The process begins with symbol-based correlation using Ghidra's `MatchSymbol.matchSymbol()` function. This phase identifies functions with identical symbol names between the two programs.

```mermaid
graph LR
    subgraph "Symbol Matching Process"
        P1_SYMS["p1 Symbols"]
        P2_SYMS["p2 Symbols"]
        MATCH_SYM["MatchSymbol.matchSymbol()"]
        VALIDATED["Symbol Validation"]
        SYM_MATCHES["SymbolsHash<br/>Matches"]
        
        P1_SYMS --> MATCH_SYM
        P2_SYMS --> MATCH_SYM
        MATCH_SYM --> VALIDATED
        VALIDATED --> SYM_MATCHES
    end
    
    subgraph "Parameters"
        MIN_LEN["min_sym_name_len: 3"]
        ONE_TO_ONE["one_to_one: True"]
        EXTERNALS["include_externals: True"]
    end
```

**Symbol Matching Configuration**

Sources: [ghidriff/version_tracking_diff.py:88-108]()

### Function Hash Correlators

The core of the matching process uses a carefully ordered sequence of function hashers. Each correlator implements the `FunctionHasher` interface and produces hash values for functions based on different characteristics.

| Correlator Order | Name | Type | One-to-Many | Purpose |
|------------------|------|------|-------------|---------|
| 1 | `ExactBytesFunctionHasher` | Exact | False | Identical byte sequences |
| 2 | `ExactInstructionsFunctionHasher` | Exact | False | Identical instruction sequences |
| 3 | `StructuralGraphExactHasher` | Exact | False | Identical control flow graphs |
| 4 | `ExactMnemonicsFunctionHasher` | Exact | False | Identical mnemonic sequences |
| 5 | `BSIM` | Fuzzy | False | Binary similarity analysis |
| 6 | `BulkInstructionsHasher` | Fuzzy | False | Unordered instruction matching |
| 7 | `SigCallingCalledHasher` | Fuzzy | False | Function signature and call relationships |
| 8 | `StringsRefsHasher` | Fuzzy | False | String reference patterns |
| 9 | `StrUniqueFuncRefsHasher` | Fuzzy | False | Unique string references |
| 10 | `SwitchSigHasher` | Fuzzy | False | Switch statement signatures |
| 11 | `StructuralGraphHasher` | Fuzzy | True | Approximate control flow graphs |
| 12 | `BulkBasicBlockMnemonicHasher` | Fuzzy | True | Unordered basic block mnemonics |

Sources: [ghidriff/version_tracking_diff.py:62-81]()

### Correlator Execution Loop

Each correlator runs against the remaining unmatched functions, with successful matches being removed from the unmatched sets for subsequent correlators.

```mermaid
flowchart TD
    START["Start Correlator Loop"]
    GET_COR["Get Next Correlator"]
    CHECK_BSIM{"Is BSIM?"}
    RUN_BSIM["correlate_bsim()"]
    RUN_MATCH["MatchFunctions.matchFunctions()"]
    UPDATE_MATCHES["Update Match Sets"]
    SUBTRACT["Subtract Matched<br/>from Unmatched"]
    MORE_COR{"More Correlators?"}
    END_LOOP["End Loop"]
    
    START --> GET_COR
    GET_COR --> CHECK_BSIM
    CHECK_BSIM -->|Yes| RUN_BSIM
    CHECK_BSIM -->|No| RUN_MATCH
    RUN_BSIM --> UPDATE_MATCHES
    RUN_MATCH --> UPDATE_MATCHES
    UPDATE_MATCHES --> SUBTRACT
    SUBTRACT --> MORE_COR
    MORE_COR -->|Yes| GET_COR
    MORE_COR -->|No| END_LOOP
```

**Function Correlator Execution Flow**

Sources: [ghidriff/version_tracking_diff.py:122-162]()

## Advanced Matching Techniques

After the primary correlator phase, `VersionTrackingDiff` employs additional sophisticated matching techniques to identify functions missed by the hash-based approaches.

### Implied Matching

The implied matching phase uses existing function matches to infer additional correlations based on function relationships and references. This technique identifies functions that should match based on their connections to already-matched functions.

```mermaid
graph TB
    subgraph "Implied Matching Process"
        EXISTING["Existing Matches"]
        UNMATCHED["Remaining Unmatched<br/>Functions"]
        CORRELATE_IMPLIED["correlate_implied_matches()"]
        NEW_MATCHES["New Implied<br/>Matches"]
        
        EXISTING --> CORRELATE_IMPLIED
        UNMATCHED --> CORRELATE_IMPLIED
        CORRELATE_IMPLIED --> NEW_MATCHES
    end
    
    subgraph "Analysis Parameters"
        MAX_WORKERS["max_workers<br/>Thread Pool"]
        P1_P2["Program References"]
        MONITOR["ConsoleTaskMonitor"]
    end
```

**Implied Matching Integration**

Sources: [ghidriff/version_tracking_diff.py:173-183]()

### Decompilation Correlation

As a final fallback, the system attempts to match functions by comparing their decompiled C code. This computationally expensive technique can identify functions that are semantically identical despite differences in their binary representation.

```mermaid
graph LR
    subgraph "Decompilation Correlation"
        P1_MISSING["p1_missing<br/>Functions"]
        P2_MISSING["p2_missing<br/>Functions"]
        DECOMP_CORRELATE["decomp_correlate()"]
        ENHANCE_SYM["enhance_sym()<br/>with decomp_info"]
        REMOVE_SIG["remove_code_sig()<br/>Normalization"]
        DECOMP_MATCHES["Decompilation<br/>Matches"]
        
        P1_MISSING --> DECOMP_CORRELATE
        P2_MISSING --> DECOMP_CORRELATE
        DECOMP_CORRELATE --> ENHANCE_SYM
        ENHANCE_SYM --> REMOVE_SIG
        REMOVE_SIG --> DECOMP_MATCHES
    end
```

**Decompilation-Based Function Correlation**

Sources: [ghidriff/version_tracking_diff.py:192-192](), [ghidriff/decomp_correlate.py:8-47]()

## External Function Handling

The implementation includes specialized handling for external functions (imports/exports), comparing them by name rather than binary content. This ensures that changes in external library usage are properly tracked.

```mermaid
graph TD
    subgraph "External Function Processing"
        P1_EXT["p1.functionManager<br/>.getExternalFunctions()"]
        P2_EXT["p2.functionManager<br/>.getExternalFunctions()"]
        FILTER["Filter Apple Mach-O<br/>EXT_FUN_ entries"]
        COMPARE["Set Operations"]
        DELETED["deleted_externs"]
        ADDED["added_externs"]
        MATCHED["matched_externs"]
        
        P1_EXT --> FILTER
        P2_EXT --> FILTER
        FILTER --> COMPARE
        COMPARE --> DELETED
        COMPARE --> ADDED
        COMPARE --> MATCHED
    end
```

**External Function Correlation Process**

Sources: [ghidriff/version_tracking_diff.py:210-244]()

## Integration with Base Engine

The `VersionTrackingDiff.find_matches()` method returns results in the format expected by the `GhidraDiffEngine` base class: a list containing unmatched functions, matched function pairs, and skip types for reduced processing.

| Return Element | Type | Contents |
|----------------|------|----------|
| `unmatched` | `list` | Function symbols with no matches |
| `matched` | `list` | Tuples of `[func1_symbol, func2_symbol, match_types]` |
| `skip_types` | `list` | Match types to skip in detailed processing |

The matched functions include correlation metadata indicating which correlators successfully matched each function pair, enabling detailed analysis of matching confidence and methodology.

Sources: [ghidriff/version_tracking_diff.py:245-259]()

---

# Page: Function Correlators

# Function Correlators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/correlators.py](ghidriff/correlators.py)
- [ghidriff/decomp_correlate.py](ghidriff/decomp_correlate.py)
- [ghidriff/version_tracking_diff.py](ghidriff/version_tracking_diff.py)

</details>



Function correlators are the core algorithms that identify matching functions between two binary programs in ghidriff's `VersionTrackingDiff` engine. They implement various hashing and comparison strategies to find functional equivalence despite differences in compilation, optimization, or code layout.

For information about BSIM-based correlation, see [BSIM Integration](#3.4). For details about inferring matches from existing correlations, see [Implied Matching](#3.5). For the overall diffing process that orchestrates these correlators, see [Version Tracking Diff](#3.1).

## Correlator Architecture

Function correlators in ghidriff implement Ghidra's `FunctionHasher` interface, allowing them to integrate seamlessly with Ghidra's native matching infrastructure. The correlators are executed in a specific sequence, with each stage removing matched functions from consideration in subsequent stages.

### Correlator Execution Flow

```mermaid
flowchart TD
    START["Start with all functions"] --> SYMBOL["SymbolsHash<br/>Match by symbol names"]
    SYMBOL --> EXACT_BYTES["ExactBytesFunctionHasher<br/>Exact byte matching"]
    EXACT_BYTES --> EXACT_INST["ExactInstructionsFunctionHasher<br/>Exact instruction matching"]
    EXACT_INST --> STRUCT_EXACT["StructuralGraphExactHasher<br/>Exact CFG structure"]
    STRUCT_EXACT --> EXACT_MNEM["ExactMnemonicsFunctionHasher<br/>Exact mnemonic matching"]
    EXACT_MNEM --> BSIM["BSIM<br/>Binary similarity analysis"]
    BSIM --> BULK_INST["BulkInstructionsHasher<br/>Instruction set matching"]
    BULK_INST --> SIG_CALL["SigCallingCalledHasher<br/>Signature + call graph"]
    SIG_CALL --> STRINGS["StringsRefsHasher<br/>String reference patterns"]
    STRINGS --> UNIQUE_STR["StrUniqueFuncRefsHasher<br/>Unique string refs"]
    UNIQUE_STR --> SWITCH["SwitchSigHasher<br/>Switch statement patterns"]
    SWITCH --> STRUCT_FUZZY["StructuralGraphHasher<br/>Fuzzy CFG matching"]
    STRUCT_FUZZY --> BB_MNEM["BulkBasicBlockMnemonicHasher<br/>Basic block patterns"]
    BB_MNEM --> REPEAT["Repeat correlators<br/>for remaining matches"]
    REPEAT --> IMPLIED["Implied Matching<br/>Infer from existing matches"]
    IMPLIED --> DECOMP["Decompilation Matching<br/>C code comparison"]
    DECOMP --> END["Final matched/unmatched sets"]
```

Sources: [ghidriff/version_tracking_diff.py:62-81](), [ghidriff/version_tracking_diff.py:122-162]()

### Correlator Interface Implementation

All custom correlators implement the `FunctionHasher` interface using JPype's Java integration capabilities:

```mermaid
classDiagram
    class FunctionHasher {
        <<interface>>
        +hash(Function, TaskMonitor) int
        +commonBitCount(Function, Function, TaskMonitor) int
    }
    
    class StructuralGraphHasher {
        +MATCH_TYPE: str
        +MIN_FUNC_LEN: int
        +hash(Function, TaskMonitor) int
    }
    
    class BulkInstructionsHasher {
        +MATCH_TYPE: str
        +MIN_FUNC_LEN: int
        +hash(Function, TaskMonitor) int
    }
    
    class StringsRefsHasher {
        +MATCH_TYPE: str
        +MIN_FUNC_LEN: int
        +hash(Function, TaskMonitor) int
    }
    
    class SigCallingCalledHasher {
        +MATCH_TYPE: str
        +DEBUG: bool
        +hash(Function, TaskMonitor) int
    }
    
    FunctionHasher <|.. StructuralGraphHasher
    FunctionHasher <|.. BulkInstructionsHasher
    FunctionHasher <|.. StringsRefsHasher
    FunctionHasher <|.. SigCallingCalledHasher
```

Sources: [ghidriff/correlators.py:5-6](), [ghidriff/correlators.py:14]()

## Correlator Categories

Function correlators can be classified into several categories based on their matching strategies:

| Category | Correlators | Strategy | Reliability |
|----------|-------------|----------|-------------|
| **Exact Matching** | `ExactBytesFunctionHasher`<br/>`ExactInstructionsFunctionHasher`<br/>`ExactMnemonicsFunctionHasher` | Byte-for-byte or instruction-for-instruction comparison | Highest |
| **Structural Analysis** | `StructuralGraphExactHasher`<br/>`StructuralGraphHasher` | Control flow graph topology analysis | High |
| **Bulk Content** | `BulkInstructionsHasher`<br/>`BulkMnemonicHasher`<br/>`BulkBasicBlockMnemonicHasher` | Sorted instruction/mnemonic sets | Medium-High |
| **Semantic Analysis** | `SigCallingCalledHasher`<br/>`StringsRefsHasher`<br/>`StrUniqueFuncRefsHasher` | Function relationships and data references | Medium |
| **Pattern Matching** | `SwitchSigHasher` | Control structure patterns | Medium |
| **Code Similarity** | BSIM<br/>Decompilation Matching | Advanced similarity algorithms | Variable |

## Built-in Ghidra Correlators

ghidriff leverages several of Ghidra's native function hashers for the most reliable exact matching:

### ExactBytesFunctionHasher
Performs exact byte-for-byte comparison of function bodies. This is the most reliable correlator but only matches functions that are identical at the binary level.

### ExactInstructionsFunctionHasher  
Compares the exact sequence of instructions in functions, ignoring address differences but requiring identical instruction flow.

### ExactMnemonicsFunctionHasher
Matches functions based on the exact sequence of instruction mnemonics, providing slightly more flexibility than instruction matching.

Sources: [ghidriff/version_tracking_diff.py:41](), [ghidriff/version_tracking_diff.py:63-66]()

## Custom Structural Correlators

### StructuralGraphExactHasher and StructuralGraphHasher

These correlators implement the graph-centric comparison approach from Halvar Flake's "Structural Comparison of Executable Objects" paper. They analyze the control flow graph structure of functions:

```mermaid
flowchart LR
    FUNC_CFG["Function CFG"] --> EXTRACT["Extract Metrics<br/>• Basic blocks count<br/>• Edge count<br/>• Call instructions"]
    EXTRACT --> HASH_EXACT["StructuralGraphExactHasher<br/>hash(blocks, calls, edges)"]
    EXTRACT --> HASH_FUZZY["StructuralGraphHasher<br/>hash(name, blocks, calls, edges,<br/>size, params, refs)"]
    HASH_EXACT --> MATCH_EXACT["Exact Structure Match"]
    HASH_FUZZY --> MATCH_FUZZY["Fuzzy Structure Match<br/>(one_to_many=True)"]
```

The key difference is that `StructuralGraphHasher` includes additional metadata like function name, size, parameter count, and reference count to reduce false positives when allowing one-to-many matching.

Sources: [ghidriff/correlators.py:15-104]()

### Bulk Content Correlators

These correlators analyze function content without considering instruction order:

- **`BulkInstructionsHasher`**: Creates hash from sorted complete instruction strings
- **`BulkMnemonicHasher`**: Creates hash from sorted instruction mnemonics only  
- **`BulkBasicBlockMnemonicHasher`**: Creates hash from sorted basic block mnemonics

Sources: [ghidriff/correlators.py:107-195]()

## Semantic and Context-Aware Correlators

### String Reference Analysis

The string-based correlators analyze how functions interact with string data:

```mermaid
flowchart TD
    PROGRAM["Binary Program"] --> SCAN_STRINGS["get_defined_data()<br/>Scan for string data"]
    SCAN_STRINGS --> MAP_FUNCS["Build function→strings map"]
    MAP_FUNCS --> STR_HASH["StringsRefsHasher<br/>hash(sorted_strings)"]
    MAP_FUNCS --> UNIQUE_HASH["StrUniqueFuncRefsHasher<br/>hash(unique_strings, ref_count)"]
    
    STR_HASH --> MATCH_STR["Match by string usage patterns"]
    UNIQUE_HASH --> MATCH_UNIQUE["Match by unique strings + refs"]
```

The `get_defined_data()` function uses caching to efficiently build mappings between functions and the strings they reference.

Sources: [ghidriff/correlators.py:308-441]()

### Function Relationship Analysis

`SigCallingCalledHasher` analyzes function relationships by examining:
- Function signature (with name removed)
- Functions called by this function
- Functions calling this function

This correlator filters out generic function names like "FUN_*" to focus on meaningful relationships.

Sources: [ghidriff/correlators.py:262-295]()

### Switch Statement Analysis

`SwitchSigHasher` identifies functions containing switch statements by:
1. Scanning for symbols starting with "switchD" or "caseD"
2. Mapping these symbols to containing functions
3. Hashing based on function signature and switch symbol patterns

Sources: [ghidriff/correlators.py:443-509]()

## Decompilation-Based Correlation

For functions that remain unmatched after all hash-based correlators, ghidriff employs decompilation-based matching:

```mermaid
flowchart LR
    UNMATCHED["Remaining unmatched<br/>functions"] --> DECOMP1["Decompile p1 functions<br/>enhance_sym(get_decomp_info=True)"]
    DECOMP1 --> DECOMP2["Decompile p2 functions<br/>enhance_sym(get_decomp_info=True)"]
    DECOMP2 --> NORMALIZE["remove_code_sig()<br/>Normalize C code"]
    NORMALIZE --> COMPARE["Compare normalized<br/>decompiled code"]
    COMPARE --> MATCH["'Decomp Match'<br/>correlation"]
```

This approach is computationally expensive but can identify functions that have been heavily optimized or refactored while maintaining the same core logic.

Sources: [ghidriff/decomp_correlate.py:8-47]()

## Correlator Configuration

### Execution Parameters

Each correlator in the execution sequence is configured with specific parameters:

| Parameter | Description | Impact |
|-----------|-------------|---------|
| `one_to_one` | Enforce 1:1 function matching | Prevents ambiguous matches |
| `one_to_many` | Allow 1:N function matching | Increases recall but may reduce precision |
| `min_func_len` | Minimum function size threshold | Filters out trivial functions |

### Order Dependency

The comment in the code emphasizes: "DO NOT CHANGE ORDER UNLESS INTENDED, ORDER HAS MAJOR IMPACT ON ACCURACY AND EFFICIENCY". This is because:

1. **Exact correlators run first** to establish high-confidence matches
2. **Each stage removes matched functions** from subsequent consideration  
3. **Fuzzy correlators run later** to avoid false positives on already-matched functions
4. **Some correlators run multiple times** to catch functions revealed by earlier matches

Sources: [ghidriff/version_tracking_diff.py:61](), [ghidriff/version_tracking_diff.py:153-155]()

## Performance Considerations

The correlator system includes several performance optimizations:

- **Address set subtraction** removes matched functions from consideration in each round
- **LRU caching** on expensive operations like `get_defined_data()` and `get_func_to_switch()`
- **Monitor switching** to reduce logging overhead after initial correlator runs
- **Early termination** in decompilation matching when a match is found

Sources: [ghidriff/correlators.py:308](), [ghidriff/correlators.py:443](), [ghidriff/version_tracking_diff.py:160-161]()

---

# Page: Simple and Structural Graph Diff

# Simple and Structural Graph Diff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/simple_diff.py](ghidriff/simple_diff.py)
- [ghidriff/structural_graph_diff.py](ghidriff/structural_graph_diff.py)

</details>



This document covers the `SimpleDiff` and `StructualGraphDiff` implementations, which provide alternative diffing strategies to the main `VersionTrackingDiff` engine. These implementations offer different approaches to binary comparison - one focusing on basic symbol properties and the other on control flow graph analysis.

For comprehensive diffing with correlators and multi-stage matching, see [Version Tracking Diff](#3.1). For advanced function similarity analysis using Ghidra's BSIM system, see [BSIM Integration](#3.4).

## Overview

Both `SimpleDiff` and `StructualGraphDiff` inherit from the `GhidraDiffEngine` base class and implement the `find_matches` method to identify corresponding functions between two binary programs. They represent simplified alternatives to the full `VersionTrackingDiff` implementation, each with distinct matching strategies.

## Simple Diff Implementation

The `SimpleDiff` class provides a straightforward comparison mechanism based on symbol properties and basic function characteristics.

### Core Algorithm

```mermaid
flowchart TD
    A["find_matches()"] --> B["Extract Symbols from p1 and p2"]
    B --> C["Identify Added/Deleted Symbols"]
    C --> D["Build Compare Keys for Functions"]
    D --> E["_get_compare_key()"]
    E --> F["Generate Mnemonic Hash"]
    F --> G["Create Modified Function Lists"]
    G --> H["Match by Name + Param Count"]
    H --> I["Match using _syms_match()"]
    I --> J["Return [unmatched, matches, []]"]
    
    E --> |"Tuple"| K["parent_namespace<br/>symbol_name<br/>reference_count<br/>function_length<br/>param_count<br/>mnemonic_hash"]
```

*Sources: [ghidriff/simple_diff.py:12-287]()*

### Compare Key Generation

The `_get_compare_key` function creates a comprehensive fingerprint for each function:

```mermaid
graph LR
    A["Function Symbol"] --> B["_get_compare_key()"]
    B --> C["Parent Namespace"]
    B --> D["Symbol Name"]
    B --> E["Reference Count"]
    B --> F["Function Length"]
    B --> G["Parameter Count"]
    B --> H["Mnemonic Hash"]
    
    H --> I["SHA-256 of<br/>Concatenated<br/>Mnemonics"]
```

*Sources: [ghidriff/simple_diff.py:29-48]()*

### Matching Strategies

The `_syms_match` function employs multiple matching criteria:

| Match Type | Criteria | Priority |
|------------|----------|----------|
| Name:Length | `name == name` AND `length == length` | High |
| Address:Length | `address == address` AND `length == length` | High |
| Param:Length | `param_count == param_count` AND `length == length` | Medium |
| Fullname | `fullname == fullname` | Low |

*Sources: [ghidriff/simple_diff.py:50-72]()*

## Structural Graph Diff Implementation

The `StructualGraphDiff` class analyzes control flow graph structure to identify function similarities based on program flow rather than just symbol properties.

### Dual Compare Key Strategy

```mermaid
flowchart TD
    A["StructualGraphDiff"] --> B["_get_compare_key()"]
    A --> C["_get_compare_key2()"]
    
    B --> D["Mnemonic Hash<br/>with Memoization"]
    
    C --> E["BasicBlockModel Analysis"]
    E --> F["Count Basic Blocks"]
    E --> G["Count Block Edges"]
    E --> H["Count CALL Instructions"]
    
    F --> I["Structural Signature"]
    G --> I
    H --> I
    
    I --> J["fname<br/>num_basic_blocks<br/>num_edges_of_blocks<br/>num_call_subfunctions<br/>body_addresses<br/>param_count"]
```

*Sources: [ghidriff/structural_graph_diff.py:31-101]()*

### Control Flow Analysis

The structural analysis leverages Ghidra's `BasicBlockModel` to extract graph properties:

```mermaid
graph TB
    A["Function Body"] --> B["BasicBlockModel"]
    B --> C["getCodeBlocksContaining()"]
    C --> D["For each Basic Block"]
    
    D --> E["Count Destinations<br/>(Edges)"]
    D --> F["Analyze Code Units"]
    F --> G["Count CALL Instructions"]
    
    E --> H["num_edges_of_blocks"]
    G --> I["num_call_subfunctions"]
    D --> J["num_basic_blocks"]
    
    H --> K["Structural Signature Tuple"]
    I --> K
    J --> K
```

*Sources: [ghidriff/structural_graph_diff.py:64-87]()*

### Function Name Normalization

Structural matching normalizes function names to focus on actual program logic rather than compiler-generated symbols:

```python
# Filtered prefixes from structural_graph_diff.py:89
gen_sym_prefix = ['FUN_', 'lambda', 'destructor', '~', 'dynamic_initializer', 'dtor', '::']
```

Names containing `@` or `$` symbols are truncated to remove address-specific suffixes.

*Sources: [ghidriff/structural_graph_diff.py:89-100]()*

## Performance and Complexity Analysis

### SimpleDiff Characteristics

- **Time Complexity**: O(n²) for symbol comparison loops
- **Memory Usage**: Minimal - stores symbol lists and compare keys
- **Best For**: Quick comparisons of binaries with stable symbol naming

### StructualGraphDiff Characteristics

- **Time Complexity**: O(n²) plus graph analysis overhead
- **Memory Usage**: Higher due to memoization and graph structures
- **Best For**: Binaries with stripped symbols or heavy code transformations

The structural implementation includes performance monitoring:

```mermaid
gantt
    title Structural Analysis Timing
    dateFormat X
    axisFormat %s
    
    section Program 1
    Calculate Signatures :0, 5
    
    section Program 2  
    Calculate Signatures :5, 10
    
    section Matching
    Compare Functions :10, 12
```

*Sources: [ghidriff/structural_graph_diff.py:129-144]()*

## Match Type Classification

Both implementations return structured match results with classification:

| Implementation | Match Types |
|----------------|-------------|
| SimpleDiff | `Name:Length`, `Address:Length`, `Param:Length`, `Fullname`, `FullName:Param`, `Direct` |
| StructualGraphDiff | `FullName:Param`, `FullName:Param:NumCalls`, `Direct`, `MnemonicOrdered:Hash` |

## Return Value Structure

Both classes return a consistent tuple format:

```mermaid
graph LR
    A["find_matches()"] --> B["[unmatched, matches, skip_types]"]
    
    B --> C["unmatched<br/>List of unmatched symbols"]
    B --> D["matches<br/>List of [sym1, sym2, match_type]"]
    B --> E["skip_types<br/>Empty list (SimpleDiff)<br/>or filtering criteria"]
```

*Sources: [ghidriff/simple_diff.py:286](), [ghidriff/structural_graph_diff.py:353]()*

## Integration with GhidraDiffEngine

Both implementations leverage the base class infrastructure:

```mermaid
classDiagram
    class GhidraDiffEngine {
        +enhance_sym()
        +logger
        +find_matches()*
    }
    
    class SimpleDiff {
        +find_matches()
        -_get_compare_key()
        -_syms_match()
    }
    
    class StructualGraphDiff {
        +find_matches()
        -_get_compare_key()
        -_get_compare_key2()
        -_syms_match()
    }
    
    GhidraDiffEngine <|-- SimpleDiff
    GhidraDiffEngine <|-- StructualGraphDiff
```

*Sources: [ghidriff/simple_diff.py:5-12](), [ghidriff/structural_graph_diff.py:5-12]()*

---

# Page: BSIM Integration

# BSIM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/bsim.py](ghidriff/bsim.py)
- [ghidriff/utils.py](ghidriff/utils.py)

</details>



This document covers ghidriff's integration with Ghidra's Binary Similarity (BSIM) correlator, which provides advanced function matching capabilities based on structural similarity analysis. BSIM integration is part of the broader correlation engine used by the Version Tracking diffing implementation.

For information about the overall correlation process and other correlators, see [Function Correlators](#3.2). For details about the Version Tracking diff engine that orchestrates BSIM, see [Version Tracking Diff](#3.1).

## Overview

BSIM (Binary Similarity) is an advanced correlator that leverages Ghidra's built-in binary similarity analysis to identify matching functions based on structural characteristics rather than exact matches. Unlike simpler correlators that rely on exact byte or instruction matching, BSIM can identify functions that have been modified but retain similar control flow and structural patterns.

The BSIM integration in ghidriff operates as a secondary correlator that runs after initial "seed" matches have been established by more reliable correlators. It uses these seed matches to bootstrap the similarity analysis and find additional function correlations.

```mermaid
graph TD
    subgraph "Correlation Pipeline"
        EXACT["Exact Correlators<br/>(Bytes, Instructions, Symbols)"]
        STRUCT["Structural Correlators<br/>(Graph Hash, Mnemonics)"]
        BSIM["BSIM Correlator<br/>(Binary Similarity)"]
        IMPLIED["Implied Matching<br/>(Reference Analysis)"]
    end
    
    EXACT --> STRUCT
    STRUCT --> BSIM
    BSIM --> IMPLIED
    
    subgraph "BSIM Process"
        SEEDS["Seed Matches<br/>from Reliable Correlators"]
        VTSESSION["VTSession Creation<br/>Ghidra Version Tracking"]
        CORRELATOR["BSimProgramCorrelator<br/>Similarity Analysis"]
        RESULTS["New Match Results<br/>Added to Match Dictionary"]
    end
    
    SEEDS --> VTSESSION
    VTSESSION --> CORRELATOR
    CORRELATOR --> RESULTS
    BSIM --> SEEDS
```

Sources: [ghidriff/bsim.py:1-134]()

## Core Function Implementation

The BSIM integration is implemented in the `correlate_bsim` function, which serves as the main entry point for binary similarity correlation. This function takes existing matches as input and uses them to seed the BSIM analysis process.

### Function Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `matches` | dict | Previously matched functions used for seeding |
| `p1`, `p2` | Program | Source and destination Ghidra programs |
| `p1_matches`, `p2_matches` | set | Sets to track matched addresses |
| `monitor` | TaskMonitor | Progress monitoring for long-running operations |
| `seed_match_types` | list | Types of matches to consider for seeding |
| `p1_addr_set`, `p2_addr_set` | AddressSetView | Address ranges to analyze |
| `enabled` | bool | Flag to enable/disable BSIM correlation |

The function includes early exit conditions for when BSIM is disabled or unavailable in the current Ghidra installation.

```mermaid
flowchart TD
    START["correlate_bsim() Entry"]
    CHECK_ENABLED["Check if BSIM enabled<br/>--no-bsim flag"]
    CHECK_AVAILABLE["Check if BSimProgramCorrelatorFactory<br/>available in Ghidra"]
    CREATE_SESSION["Create VTSession<br/>with SystemUtilities fix"]
    SEED_MATCHES["Create seed matches<br/>from reliable correlators"]
    RUN_BSIM["Execute BSimProgramCorrelator<br/>similarity analysis"]
    EXTRACT_RESULTS["Extract matches and update<br/>ghidriff match dictionary"]
    CLEANUP["Release VTSession resources"]
    
    START --> CHECK_ENABLED
    CHECK_ENABLED -->|disabled| RETURN["Early return"]
    CHECK_ENABLED -->|enabled| CHECK_AVAILABLE
    CHECK_AVAILABLE -->|not available| RETURN
    CHECK_AVAILABLE -->|available| CREATE_SESSION
    CREATE_SESSION --> SEED_MATCHES
    SEED_MATCHES --> RUN_BSIM
    RUN_BSIM --> EXTRACT_RESULTS
    EXTRACT_RESULTS --> CLEANUP
```

Sources: [ghidriff/bsim.py:11-19](), [ghidriff/bsim.py:21-30]()

## Seeding Mechanism

BSIM requires high-quality seed matches to perform effective similarity analysis. The seeding process filters existing matches based on their correlation types, focusing on the most reliable match types as seeds.

### Default Seed Match Types

The default seed match types are configured to use the most reliable correlators:

- `SymbolsHash`: Matches based on symbol names and hashes
- `ExactBytesFunctionHasher`: Exact byte-for-byte function matches  
- `ExactInstructionsFunctionHasher`: Exact instruction sequence matches
- `StructuralGraphExactHasher`: Exact control flow graph matches
- `ExactMnemonicsFunctionHasher`: Exact mnemonic sequence matches

The seeding logic iterates through existing matches and creates `VTMatchInfo` objects for matches that belong to the approved seed types. These seed matches are then marked as "accepted" in the Version Tracking session to guide the BSIM analysis.

```mermaid
graph LR
    subgraph "Match Filtering"
        ALL_MATCHES["All Existing Matches<br/>matches dictionary"]
        FILTER["Filter by seed_match_types<br/>Default: 5 reliable types"]
        SEED_MATCHES["Filtered Seed Matches"]
    end
    
    subgraph "VT Session Setup"
        CREATE_INFO["_create_match_info()<br/>VTMatchInfo creation"]
        ADD_TO_SET["match_set.addMatch()<br/>Add to manual match set"]
        MARK_ACCEPTED["match.association.setAccepted()<br/>Mark as accepted seeds"]
    end
    
    ALL_MATCHES --> FILTER
    FILTER --> SEED_MATCHES
    SEED_MATCHES --> CREATE_INFO
    CREATE_INFO --> ADD_TO_SET
    ADD_TO_SET --> MARK_ACCEPTED
```

Sources: [ghidriff/bsim.py:80-88](), [ghidriff/bsim.py:95-98]()

## Ghidra Version Tracking Integration

The BSIM correlator integrates deeply with Ghidra's Version Tracking (VT) system, requiring the creation of a complete VT session and match sets. This integration includes handling Ghidra-specific requirements and workarounds.

### VTSession Creation

The integration creates a `VTSessionDB` to manage the correlation process. This includes a workaround for Ghidra 11.1+ where the system must be placed in testing mode temporarily to allow VT session creation outside of the GUI environment.

### Match Set Management

The process creates and manages VT match sets:
- Manual match set for seed matches
- BSIM-generated match set for new correlations

The `_create_match_info` helper function constructs proper `VTMatchInfo` objects with required fields including source/destination addresses, function lengths, similarity scores, and association types.

```mermaid
sequenceDiagram
    participant CF as "correlate_bsim()"
    participant VT as "VTSessionDB"
    participant MS as "Manual Match Set"
    participant BC as "BSimProgramCorrelator"
    participant BMS as "BSIM Match Set"
    
    CF->>VT: createVTSession(factory, p1, p2)
    Note over CF,VT: SystemUtilities testing mode fix
    CF->>MS: getManualMatchSet()
    CF->>MS: addMatch(vt_match_info) for seeds
    CF->>MS: setAccepted() on all seed matches
    CF->>BC: createCorrelator(p1, p2, options)
    CF->>BC: correlate(session, monitor)
    BC->>BMS: Generate new matches
    CF->>BMS: Extract matches to ghidriff format
    CF->>VT: release(session_ref)
```

Sources: [ghidriff/bsim.py:60-73](), [ghidriff/bsim.py:34-48](), [ghidriff/bsim.py:76-99]()

## Result Processing

BSIM correlation results are processed and integrated back into ghidriff's match tracking system. The results extraction process iterates through all match sets in the VT session and identifies those created by the BSIM correlator.

### Match Integration

For each BSIM-generated match:
1. The match is added to the main `matches` dictionary with the key `'BSIM'`
2. Source and destination addresses are added to the respective match tracking sets
3. Match counts are incremented to handle duplicate findings

The integration maintains consistency with ghidriff's match data structure while preserving the correlation type information for later analysis and reporting.

```mermaid
graph TD
    subgraph "Result Processing"
        MATCH_SETS["session.getMatchSets()<br/>All VT match sets"]
        FILTER_BSIM["Filter by correlator name<br/>BSimProgramCorrelatorFactory.name"]
        EXTRACT["Extract sourceAddress,<br/>destinationAddress pairs"]
        UPDATE_DICT["Update matches dictionary<br/>with 'BSIM' key"]
        UPDATE_SETS["Update p1_matches,<br/>p2_matches sets"]
    end
    
    MATCH_SETS --> FILTER_BSIM
    FILTER_BSIM --> EXTRACT
    EXTRACT --> UPDATE_DICT
    UPDATE_DICT --> UPDATE_SETS
    
    subgraph "Data Structure"
        MATCH_KEY["(sourceAddr, destAddr)"]
        MATCH_VALUE["{'BSIM': count}"]
        MATCH_KEY --> MATCH_VALUE
    end
    
    UPDATE_DICT --> MATCH_KEY
```

Sources: [ghidriff/bsim.py:115-131]()

## Error Handling and Compatibility

The BSIM integration includes robust error handling and compatibility checks to ensure graceful operation across different Ghidra versions and configurations.

### Version Compatibility

The code checks for the presence of `BSimProgramCorrelatorFactory` in the Ghidra API, allowing it to skip BSIM correlation on older Ghidra versions that don't include BSIM support. This ensures backward compatibility while providing enhanced functionality when available.

### Testing Mode Workaround

A specific workaround addresses issues with Ghidra 11.1+ where VT session creation requires testing mode to be enabled. The code temporarily modifies the `SystemUtilities.isInTestingMode` flag using reflection to enable session creation, then restores the original state.

### Resource Management

The integration properly manages Ghidra resources by releasing the VT session and associated objects after correlation is complete, preventing memory leaks in long-running operations.

Sources: [ghidriff/bsim.py:17-25](), [ghidriff/bsim.py:60-73](), [ghidriff/bsim.py:132-133](), [ghidriff/utils.py:72-85]()

---

# Page: Implied Matching

# Implied Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/implied_matches.py](ghidriff/implied_matches.py)

</details>



This document covers the implied matching system in ghidriff, which leverages existing function correlations to infer new matches between unmatched functions. Implied matching operates on the principle that if two functions are already matched and they both call unmatched functions, those called functions may also be matches.

For information about the broader correlation framework that uses implied matching, see [Function Correlators](#3.2). For details on the Version Tracking Diff engine that orchestrates implied matching, see [Version Tracking Diff](#3.1).

## Conceptual Overview

Implied matching works by analyzing call relationships between functions. When two functions have already been correlated across binary versions, the system examines the functions they call to identify potential new correlations.

**Implied Matching Process Flow**

```mermaid
flowchart TD
    AM["Already Matched Functions"] --> CG["Call Graph Analysis"]
    UM["Unmatched Functions"] --> CG
    
    CG --> CF["Find Calling Functions"]
    CF --> AR["Address Range Correlation"]
    AR --> RV["Reference Validation"]
    RV --> NM["New Matches"]
    
    subgraph "Validation Steps"
        RV --> CT["Check Reference Type"]
        CT --> MA["Memory Address Check"] 
        MA --> TF["Thunk Function Resolution"]
        TF --> FM["Function Match Verification"]
    end
    
    NM --> IM["Implied Match Result"]
```

Sources: [ghidriff/implied_matches.py:97-115](), [ghidriff/implied_matches.py:117-205]()

## Implementation Architecture

The implied matching system consists of several key functions that work together to identify and validate potential correlations:

**Code Structure and Function Relationships**

```mermaid
graph TB
    subgraph "Main Functions"
        correlate_implied_matches["correlate_implied_matches()"]
        find_implied_matches["find_implied_matches()"]
        find_implied_match["find_implied_match()"]
    end
    
    subgraph "Helper Functions"
        get_actual_reference["get_actual_reference()"]
        find_matching_ref["find_matching_ref()"]
    end
    
    subgraph "Ghidra Integration"
        VTHashedFunctionAddressCorrelation["VTHashedFunctionAddressCorrelation"]
        ReferenceManager["ReferenceManager"]
        FunctionManager["FunctionManager"]
    end
    
    correlate_implied_matches --> find_implied_matches
    find_implied_matches --> find_implied_match
    find_implied_match --> get_actual_reference
    find_implied_match --> find_matching_ref
    find_implied_match --> VTHashedFunctionAddressCorrelation
    
    correlate_implied_matches --> ReferenceManager
    correlate_implied_matches --> FunctionManager
```

Sources: [ghidriff/implied_matches.py:11-31](), [ghidriff/implied_matches.py:33-95](), [ghidriff/implied_matches.py:97-115](), [ghidriff/implied_matches.py:117-205]()

## Algorithm Details

### Reference Analysis Process

The system analyzes function references to establish correlations between programs. It focuses specifically on call references while filtering out data references to reduce noise.

| Component | Purpose | Key Logic |
|-----------|---------|-----------|
| `find_implied_match()` | Core matching logic for single reference | Validates reference type, resolves thunk functions, correlates addresses |
| `get_actual_reference()` | Thunk function resolution | Follows thunk chains to find actual function targets |
| `find_matching_ref()` | Reference type matching | Finds corresponding reference with same type in destination program |

The reference validation process follows these steps:

1. **Reference Type Check**: Only processes call references, ignoring data references [ghidriff/implied_matches.py:40-43]()
2. **Memory Address Validation**: Ensures reference targets are in memory space [ghidriff/implied_matches.py:48-51]()
3. **Thunk Resolution**: Resolves thunk functions to their actual targets [ghidriff/implied_matches.py:53]()
4. **Address Correlation**: Uses `VTHashedFunctionAddressCorrelation` to map addresses between programs [ghidriff/implied_matches.py:63-69]()

### Correlation Orchestration

The `correlate_implied_matches()` function orchestrates the entire process using concurrent execution for performance:

**Implied Match Correlation Flow**

```mermaid
sequenceDiagram
    participant CM as "correlate_implied_matches()"
    participant MA as "Matched Addresses"
    participant CF as "Calling Functions"
    participant TE as "ThreadPoolExecutor"
    participant FIM as "find_implied_matches()"
    
    CM->>MA: Build matched address dictionaries
    CM->>CF: Find potential calling functions
    CM->>TE: Create thread pool
    
    loop For each matched function pair
        TE->>FIM: Submit find_implied_matches task
        FIM-->>TE: Return implied matches
    end
    
    CM->>CM: Validate and store new matches
    CM->>CM: Update match collections
```

Sources: [ghidriff/implied_matches.py:126-132](), [ghidriff/implied_matches.py:177-205]()

## Integration with Version Tracking

Implied matching integrates with the broader Version Tracking system as one of several correlation strategies. The system operates after initial correlators have established a foundation of matched functions.

### Input Requirements

The implied matching system requires:

- **Existing Matches**: Already correlated function pairs that serve as ground truth
- **Unmatched Functions**: Collections of functions (`p1_missing`, `p2_missing`) that need correlation
- **Program Objects**: Ghidra program instances with loaded binaries
- **Match Collections**: Sets tracking which functions have been matched (`p1_matches`, `p2_matches`)

### Performance Optimization

The system uses concurrent execution to improve performance when analyzing large numbers of function pairs:

```python
# Concurrent execution with configurable thread pool
with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
    futures = (executor.submit(find_implied_matches, f1, f2) 
               for f1, f2 in potential_accepted_matches)
```

Sources: [ghidriff/implied_matches.py:177-179]()

### Match Validation

The system includes validation to ensure implied matches are meaningful:

- **Function Type Validation**: Only processes function matches, not data matches [ghidriff/implied_matches.py:193]()
- **Unmatched Verification**: Ensures implied matches target actually unmatched functions [ghidriff/implied_matches.py:195]()
- **Duplicate Prevention**: Checks for existing matches to avoid duplicates [ghidriff/implied_matches.py:196]()

The final results are stored in the matches dictionary with the correlator name "Implied Match", allowing the system to track which matches came from this specific correlation strategy.

Sources: [ghidriff/implied_matches.py:190-205]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidriff/__main__.py](ghidriff/__main__.py)
- [setup.cfg](setup.cfg)
- [tests/test_gdt.py](tests/test_gdt.py)
- [tests/test_gzfs.py](tests/test_gzfs.py)

</details>



The Command Line Interface (CLI) provides the primary user interface for ghidriff, enabling binary diffing operations through a single command. This document covers the argument parsing system, configuration options, and execution workflow from command invocation to diff output generation.

For information about the underlying diffing engines, see [Diffing Implementations](#3). For development environment setup, see [Development Environment](#5).

## CLI Architecture and Flow

The ghidriff CLI follows a structured workflow from argument parsing through engine execution to output generation.

### Command Line Entry Point Flow

```mermaid
flowchart TD
    CLI["ghidriff command"] --> MAIN["__main__.py:main()"]
    MAIN --> PARSER["get_parser()"]
    PARSER --> GHIDRA_ARGS["GhidraDiffEngine.add_ghidra_args_to_parser()"]
    GHIDRA_ARGS --> PARSE["parser.parse_args()"]
    PARSE --> VALIDATE["Binary Path Validation"]
    VALIDATE --> PATHS["Path Resolution & Setup"]
    PATHS --> ENGINE["Engine Class Selection"]
    ENGINE --> INSTANTIATE["DiffEngine Instantiation"]
    INSTANTIATE --> SETUP["d.setup_project()"]
    SETUP --> ANALYZE["d.analyze_project()"]
    ANALYZE --> DIFF["d.diff_bins()"]
    DIFF --> OUTPUT["d.dump_pdiff_to_path()"]
```

**Sources:** [ghidriff/__main__.py:1-112](), [ghidriff/parser.py](), [README.md:140-224]()

### Argument Parser Architecture

The CLI uses a modular argument parsing system that separates core ghidriff options from Ghidra-specific configuration.

```mermaid
flowchart LR
    subgraph "Argument Processing"
        GET_PARSER["get_parser()"] --> BASE_ARGS["Base Arguments<br/>• engine<br/>• output_path<br/>• summary"]
        BASE_ARGS --> GHIDRA_ARGS["add_ghidra_args_to_parser()"]
        GHIDRA_ARGS --> FULL_PARSER["Complete ArgumentParser"]
    end
    
    subgraph "Engine Classes"
        GET_ENGINES["get_engine_classes()"] --> ENGINE_MAP["engines = {<br/>'SimpleDiff': SimpleDiff,<br/>'StructualGraphDiff': StructualGraphDiff,<br/>'VersionTrackingDiff': VersionTrackingDiff<br/>}"]
    end
    
    FULL_PARSER --> ARGS["args = parser.parse_args()"]
    ENGINE_MAP --> SELECT["DiffEngine = engines[args.engine]"]
```

**Sources:** [ghidriff/__main__.py:14-18](), [ghidriff/parser.py:6](), [ghidriff/__main__.py:55-56]()

## Basic Usage Pattern

The fundamental ghidriff command requires only two binary paths:

```bash
ghidriff old_binary new_binary
```

The CLI automatically handles project creation, binary analysis, and diff output generation. All configuration uses sensible defaults while allowing extensive customization through optional parameters.

### Positional Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `old` | Path to old version of binary | `ntoskrnl.exe.old` |
| `new` | Path(s) to new version(s) of binary | `ntoskrnl.exe.new` |

Multiple new binaries can be provided for sequential diffing, with each compared against the previous version in chronological order.

**Sources:** [README.md:152-154](), [ghidriff/__main__.py:45-47]()

## Command Line Options

### Core Options

```mermaid
graph TD
    subgraph "Engine Selection"
        ENGINE["--engine"] --> SIMPLE["SimpleDiff"]
        ENGINE --> STRUCT["StructualGraphDiff"]  
        ENGINE --> VERSION["VersionTrackingDiff<br/>(default)"]
    end
    
    subgraph "Output Configuration"
        OUTPUT_PATH["-o, --output-path"] --> OUTPUT_DIR["ghidriffs/"]
        SUMMARY["--summary"] --> SUMMARY_DIFF["Add summary diff"]
        MD_TITLE["--md-title"] --> TITLE_OVERRIDE["Custom markdown title"]
        SXS["--sxs"] --> SIDE_BY_SIDE["Side-by-side HTML output"]
    end
    
    subgraph "Analysis Control"
        FORCE_ANALYSIS["--force-analysis"] --> REANALYZE["Force new analysis"]
        FORCE_DIFF["--force-diff"] --> IGNORE_MISMATCH["Ignore arch/symbol mismatch"]
        NO_SYMBOLS["--no-symbols"] --> DISABLE_SYMBOLS["Turn off symbol analysis"]
    end
```

**Sources:** [README.md:158-163](), [ghidriff/__main__.py:20-21]()

### Ghidra Project Options

The CLI provides extensive control over Ghidra project configuration and binary analysis settings.

| Option | Default | Description |
|--------|---------|-------------|
| `-p, --project-location` | `ghidra_projects` | Ghidra project directory |
| `-n, --project-name` | `ghidriff` | Base project name |
| `-s, --symbols-path` | `symbols` | Symbol store directory |
| `-g, --gzfs-path` | `gzfs` | GZF storage location |
| `--ba, --base-address` | None | Custom base address (hex or decimal) |
| `--program-options` | None | JSON file with analyzer settings |

**Sources:** [README.md:174-187](), [ghidriff/__main__.py:30-43]()

### Engine and Analysis Options

| Option | Default | Description |
|--------|---------|-------------|
| `--threaded/--no-threaded` | True | Enable threaded execution |
| `--min-func-len` | 10 | Minimum function length for diffing |
| `--use-calling-counts/--no-use-calling-counts` | False | Include call reference counts |
| `--bsim/--no-bsim` | True | Use BSIM correlation |
| `--bsim-full/--no-bsim-full` | False | Full BSIM matching (slower) |
| `--gdt` | [] | GDT files for analysis |

**Sources:** [README.md:188-206](), [tests/test_gdt.py:45-46]()

## Path Resolution and Configuration

The CLI implements intelligent path resolution that creates output-relative paths when defaults are used, while respecting absolute paths when explicitly provided.

### Path Resolution Logic

```mermaid
flowchart TD
    subgraph "Path Processing"
        CHECK_DEFAULT{"Is default value?"}
        CHECK_DEFAULT -->|Yes| RELATIVE["output_path / default"]
        CHECK_DEFAULT -->|No| ABSOLUTE["Path(args.path)"]
        
        RELATIVE --> PROJECT_PATH["project_path"]
        RELATIVE --> SYMBOLS_PATH["symbols_path"] 
        RELATIVE --> GZFS_PATH["gzfs_path"]
        RELATIVE --> LOG_PATH["engine_log_path"]
        
        ABSOLUTE --> PROJECT_PATH
        ABSOLUTE --> SYMBOLS_PATH
        ABSOLUTE --> GZFS_PATH
        ABSOLUTE --> LOG_PATH
    end
    
    subgraph "Binary Validation"
        BINARY_PATHS["binary_paths = args.old + args.new"]
        BINARY_PATHS --> EXISTS_CHECK["Path.exists() for all"]
        EXISTS_CHECK -->|Missing| ERROR["FileNotFoundError"]
        EXISTS_CHECK -->|Valid| PROJECT_NAME["Generate project_name"]
    end
```

**Sources:** [ghidriff/__main__.py:23-43](), [ghidriff/__main__.py:49-53]()

## Engine Instantiation and Configuration

The CLI creates a fully configured diffing engine instance with all parsed arguments, handling complex parameter mapping between CLI options and engine constructor parameters.

### Engine Configuration Mapping

```mermaid
graph LR
    subgraph "CLI Arguments"
        ARGS["Parsed Arguments"] --> ENGINE_ARGS["Engine Constructor Args"]
    end
    
    subgraph "Engine Constructor"
        ENGINE_ARGS --> VERBOSE["verbose=True"]
        ENGINE_ARGS --> THREADED["threaded=args.threaded"]
        ENGINE_ARGS --> RAM["max_ram_percent=args.max_ram_percent"]
        ENGINE_ARGS --> JVM_FLAGS["print_jvm_flags=args.print_flags"]
        ENGINE_ARGS --> JVM_ARGS["jvm_args=args.jvm_args"]
        ENGINE_ARGS --> FORCE_ANALYSIS["force_analysis=args.force_analysis"]
        ENGINE_ARGS --> FORCE_DIFF["force_diff=args.force_diff"]
        ENGINE_ARGS --> LOG_LEVEL["engine_log_level=args.log_level"]
        ENGINE_ARGS --> BASE_ADDR["base_address=args.base_address"]
    end
    
    subgraph "Engine Instance"
        VERBOSE --> DIFF_ENGINE["DiffEngine Instance"]
        THREADED --> DIFF_ENGINE
        RAM --> DIFF_ENGINE
        JVM_FLAGS --> DIFF_ENGINE
        JVM_ARGS --> DIFF_ENGINE
        FORCE_ANALYSIS --> DIFF_ENGINE
        FORCE_DIFF --> DIFF_ENGINE
        LOG_LEVEL --> DIFF_ENGINE
        BASE_ADDR --> DIFF_ENGINE
    end
```

**Sources:** [ghidriff/__main__.py:58-78]()

## Execution Workflow

Once configured, the CLI orchestrates the complete diffing workflow through the engine instance.

### Project Setup and Analysis Pipeline

```mermaid
sequenceDiagram
    participant CLI as "CLI Main"
    participant Engine as "DiffEngine"
    participant Ghidra as "Ghidra Project"
    participant Output as "Output Generation"
    
    CLI->>Engine: setup_project(binary_paths, project_path, project_name, symbols_path, gzfs_path)
    Engine->>Ghidra: Create/Open Project
    Ghidra->>Engine: Project Ready
    
    CLI->>Engine: analyze_project()
    Engine->>Ghidra: Import Binaries
    Engine->>Ghidra: Run Analysis
    Ghidra->>Engine: Analysis Complete
    
    loop For each diff pair
        CLI->>Engine: diff_bins(old_path, new_path)
        Engine->>Engine: Run Correlators
        Engine->>CLI: pdiff object
        
        CLI->>CLI: json.dumps(pdiff)
        CLI->>Engine: validate_diff_json(pdiff_json)
        CLI->>Engine: dump_pdiff_to_path(diff_name, pdiff, output_path, options)
        Engine->>Output: Generate .md, .json, .html files
    end
```

**Sources:** [ghidriff/__main__.py:80-108]()

## Advanced Configuration Examples

### Custom Base Address for Firmware

For firmware or bootloader analysis requiring specific memory layout:

```bash
ghidriff --base-address 0x80000 firmware_v1.bin firmware_v2.bin
```

**Sources:** [README.md:276-278]()

### Custom Analyzer Settings

Using program options JSON file for specific analyzer configuration:

```bash
ghidriff --program-options custom_analyzers.json binary1 binary2
```

The program options file structure supports full Ghidra analyzer configuration with nested settings for each analyzer component.

**Sources:** [README.md:232-270]()

### JVM Memory Tuning

For large binary analysis requiring additional memory allocation:

```bash
ghidriff --max-ram-percent 80 --print-flags ntoskrnl_old.exe ntoskrnl_new.exe
```

**Sources:** [README.md:213-217]()

## Output Generation and Validation

The CLI automatically generates multiple output formats and validates the resulting JSON structure before writing files.

### Output File Generation

```mermaid
graph TD
    PDIFF["pdiff object"] --> JSON_DUMP["json.dumps(pdiff)"]
    JSON_DUMP --> VALIDATE["validate_diff_json()"]
    VALIDATE --> DIFF_NAME["Generate diff_name"]
    DIFF_NAME --> DUMP["dump_pdiff_to_path()"]
    
    subgraph "Output Files"
        DUMP --> MD_FILE[".ghidriff.md"]
        DUMP --> JSON_FILE[".ghidriff.json"] 
        DUMP --> HTML_FILE[".side-by-side.html<br/>(if --sxs)"]
    end
```

**Sources:** [ghidriff/__main__.py:95-107]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidriff/__main__.py](ghidriff/__main__.py)
- [setup.cfg](setup.cfg)
- [tests/test_gdt.py](tests/test_gdt.py)
- [tests/test_gzfs.py](tests/test_gzfs.py)

</details>



This document covers the fundamental command-line usage patterns for ghidriff, from basic binary comparison to common workflow scenarios. It focuses on the essential commands and options needed to perform binary diffing operations.

For advanced configuration options like custom analyzers, JVM tuning, and program options, see [Advanced Configuration](#4.2). For development and contribution workflows, see [Development Environment](#5).

## Command Structure

The ghidriff command-line interface follows a straightforward pattern where you specify an old binary and one or more new binaries to compare:

```bash
ghidriff [options] <old_binary> <new_binary> [additional_new_binaries...]
```

The tool automatically handles Ghidra project creation, binary analysis, function matching, and report generation. The core workflow is implemented in [ghidriff/__main__.py:9-111](), which serves as the console script entry point defined in [setup.cfg:34-36]().

## Basic Workflow

### Command Execution Flow

```mermaid
flowchart TD
    CMD["ghidriff old.bin new.bin"]
    PARSE["get_parser()"]
    SETUP["Setup paths & validation"]
    ENGINE["Initialize DiffEngine"]
    PROJECT["setup_project()"]
    ANALYZE["analyze_project()"]
    DIFF["diff_bins()"]
    OUTPUT["Generate reports"]
    
    CMD --> PARSE
    PARSE --> SETUP
    SETUP --> ENGINE
    ENGINE --> PROJECT
    PROJECT --> ANALYZE
    ANALYZE --> DIFF
    DIFF --> OUTPUT
    
    subgraph "Output Files"
        MD["*.ghidriff.md"]
        JSON["*.ghidriff.json"] 
        HTML["*.side-by-side.html"]
    end
    
    OUTPUT --> MD
    OUTPUT --> JSON
    OUTPUT --> HTML
```

Sources: [ghidriff/__main__.py:9-111](), [README.md:140-163]()

### File System Organization

```mermaid
flowchart LR
    subgraph "Input"
        OLD["old_binary"]
        NEW["new_binary"]
    end
    
    subgraph "Working Directory Structure"
        GHIDRIFFS["ghidriffs/"]
        PROJECTS["ghidra_projects/"]
        SYMBOLS["symbols/"]
        GZFS["gzfs/"]
        JSON_DIR["json/"]
    end
    
    subgraph "Output Files"
        DIFF_MD["binary1-binary2.ghidriff.md"]
        DIFF_JSON["binary1-binary2.ghidriff.json"]
        DIFF_HTML["binary1-binary2.side-by-side.html"]
        LOG["ghidriff.log"]
    end
    
    OLD --> GHIDRIFFS
    NEW --> GHIDRIFFS
    
    GHIDRIFFS --> PROJECTS
    GHIDRIFFS --> SYMBOLS
    GHIDRIFFS --> GZFS
    GHIDRIFFS --> JSON_DIR
    GHIDRIFFS --> DIFF_MD
    GHIDRIFFS --> DIFF_JSON
    GHIDRIFFS --> DIFF_HTML
    GHIDRIFFS --> LOG
```

Sources: [ghidriff/__main__.py:20-44](), [README.md:335-356]()

## Essential Commands

### Simple Binary Comparison

The most basic usage compares two binary files:

```bash
ghidriff old_version.exe new_version.exe
```

This command creates a `ghidriffs/` directory containing:
- Analysis results in `ghidra_projects/`
- Symbol files in `symbols/` 
- Diff reports as `.ghidriff.md` and `.ghidriff.json`

### Specifying Output Location

Control where results are stored using the `-o` option:

```bash
ghidriff -o /path/to/results old.dll new.dll
```

The output path becomes the root for all generated files and directories, as handled in [ghidriff/__main__.py:20-21]().

### Working with Symbols

When analyzing Windows binaries, ghidriff automatically downloads symbols from Microsoft's symbol server. You can specify a custom symbols directory:

```bash
ghidriff -s /path/to/symbols old.sys new.sys
```

Symbol resolution is configured in the engine setup process, with automatic fallback to public symbol servers.

## Common Usage Patterns

### Multiple Binary Comparison

Compare a sequence of related binaries to track changes across multiple versions:

```bash
ghidriff old.bin intermediate.bin latest.bin
```

This generates pairwise comparisons between consecutive binaries, with an optional summary diff using the `--summary` flag.

### Custom Project Management

Specify custom Ghidra project location and naming:

```bash
ghidriff -p /custom/projects -n my_analysis old.bin new.bin
```

The project name is automatically extended with binary names as shown in [ghidriff/__main__.py:53]().

### Engine Selection

Choose different diffing implementations based on your needs:

```bash
# Fast, advanced correlation (default)
ghidriff --engine VersionTrackingDiff old.bin new.bin

# Simple symbol-based matching
ghidriff --engine SimpleDiff old.bin new.bin

# Structural graph comparison
ghidriff --engine StructualGraphDiff old.bin new.bin
```

The available engines are retrieved dynamically using `get_engine_classes()` as shown in [ghidriff/__main__.py:55-56]().

## Output Structure

### Generated Files

| File Type | Extension | Description |
|-----------|-----------|-------------|
| Markdown Report | `.ghidriff.md` | Human-readable diff summary with function changes |
| JSON Data | `.ghidriff.json` | Structured diff data for programmatic consumption |
| HTML Comparison | `.side-by-side.html` | Visual side-by-side code comparison (with `--sxs`) |
| Log File | `.log` | Detailed execution and analysis logs |

### Directory Structure

The working directory organization follows the pattern established in [ghidriff/__main__.py:25-43]():

```
output_path/
├── ghidra_projects/          # Ghidra analysis projects
├── symbols/                  # Downloaded symbol files  
├── gzfs/                    # Compressed analysis files
├── json/                    # JSON diff outputs
├── binary1-binary2.ghidriff.md
├── binary1-binary2.ghidriff.json
└── ghidriff.log
```

### Validation and Error Handling

The tool includes built-in validation for:
- Binary file existence checking in [ghidriff/__main__.py:49-51]()
- JSON diff schema validation via `validate_diff_json()`
- Project setup verification

Missing binaries trigger a `FileNotFoundError` with specific details about which files are unavailable.

Sources: [ghidriff/__main__.py:9-111](), [README.md:140-163](), [README.md:366-420](), [setup.cfg:34-36](), [tests/test_gzfs.py:15-89](), [tests/test_gdt.py:11-98]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidriff/__main__.py](ghidriff/__main__.py)
- [tests/test_custom_base_address.py](tests/test_custom_base_address.py)
- [tests/test_custom_program_options.py](tests/test_custom_program_options.py)
- [tests/test_gdt.py](tests/test_gdt.py)
- [tests/test_gzfs.py](tests/test_gzfs.py)

</details>



This document covers advanced configuration options for ghidriff that allow fine-grained control over Ghidra analysis behavior, JVM settings, and specialized diffing scenarios. These options extend beyond the basic usage patterns covered in [Basic Usage](#4.1) and provide precise control over the underlying Ghidra engine.

For information about development environment configuration, see [DevContainer Setup](#5.1). For CI/CD configuration details, see [CI/CD Workflows](#6.2).

## Configuration Architecture

The advanced configuration system in ghidriff provides multiple layers of customization that flow from command-line arguments through the argument parser to the diffing engine.

### Configuration Flow

```mermaid
graph TB
    CLI["Command Line Arguments"] --> PARSER["get_parser()"]
    PARSER --> GHIDRA_ARGS["GhidraDiffEngine.add_ghidra_args_to_parser()"]
    GHIDRA_ARGS --> ARGS_OBJ["Parsed Arguments Object"]
    
    ARGS_OBJ --> ENGINE_INIT["DiffEngine Constructor"]
    ENGINE_INIT --> PROJECT_SETUP["setup_project()"]
    ENGINE_INIT --> ANALYZE["analyze_project()"]
    
    subgraph "Advanced Options"
        BASE_ADDR["base_address"]
        PROG_OPTS["program_options"]
        JVM_ARGS["jvm_args"]
        MAX_RAM["max_ram_percent"]
        GDTS["gdts"]
        LOG_OPTS["Logging Options"]
    end
    
    ARGS_OBJ --> BASE_ADDR
    ARGS_OBJ --> PROG_OPTS
    ARGS_OBJ --> JVM_ARGS
    ARGS_OBJ --> MAX_RAM
    ARGS_OBJ --> GDTS
    ARGS_OBJ --> LOG_OPTS
```

Sources: [ghidriff/__main__.py:14-78]()

## Custom Base Addresses

The `--base-address` option allows you to override the default base address used during binary analysis. This is particularly useful when analyzing position-independent executables or when you need consistent addressing across different analysis runs.

### Base Address Configuration

| Format | Example | Description |
|--------|---------|-------------|
| Hexadecimal | `0x2f000` | Standard hex notation with 0x prefix |
| Decimal | `192512` | Decimal integer value |

```mermaid
graph LR
    CMD["--base-address 0x2f000"] --> PARSER["args.base_address"]
    PARSER --> ENGINE["DiffEngine(base_address=args.base_address)"]
    ENGINE --> GHIDRA["Ghidra Project Setup"]
    GHIDRA --> RESULT["Minimum Address: 0002f000"]
```

The base address is applied during project setup and affects how Ghidra maps the binary into memory space. This ensures consistent addressing for correlation algorithms that rely on absolute addresses.

**Example Usage:**
```bash
ghidriff binary1.exe binary2.exe --base-address 0x2f000
```

Sources: [tests/test_custom_base_address.py:49-50](), [tests/test_custom_base_address.py:148-149](), [ghidriff/__main__.py:76]()

## Program Options

The `--program-options` parameter accepts a JSON file containing Ghidra analyzer configuration settings. This allows precise control over how Ghidra processes binaries during analysis.

### Program Options Structure

```mermaid
graph TB
    JSON_FILE["prog_options.json"] --> PARSER["args.program_options"]
    PARSER --> ENGINE["DiffEngine(program_options=args.program_options)"]
    
    subgraph "JSON Structure"
        ANALYZERS["Analyzers Section"]
        ASCII_STRINGS["ASCII Strings.Force Model Reload"]
        OTHER_OPTS["Other Analyzer Options"]
        
        ANALYZERS --> ASCII_STRINGS
        ANALYZERS --> OTHER_OPTS
    end
    
    ENGINE --> ANALYZERS
```

The program options are applied to each binary during analysis and stored in the diff output for reproducibility. The configuration affects analyzer behavior such as string detection, function analysis, and symbol resolution.

**JSON Format Example:**
```json
{
  "Analyzers": {
    "ASCII Strings.Force Model Reload": "true"
  }
}
```

Sources: [tests/test_custom_program_options.py:46-47](), [tests/test_custom_program_options.py:112-113](), [ghidriff/__main__.py:77]()

## JVM Configuration

Advanced JVM tuning options control the Java Virtual Machine that runs Ghidra's analysis engine. These settings are critical for analyzing large binaries or running multiple concurrent analyses.

### JVM Memory and Threading Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--max-ram-percent` | JVM heap size as percentage of system RAM | `75` |
| `--jvm-args` | Custom JVM arguments | `"-Xmx8g -XX:+UseG1GC"` |
| `--threaded` | Enable multithreaded analysis | `True` |
| `--print-flags` | Display JVM flags before execution | `True` |

```mermaid
graph TD
    SYSTEM_RAM["System RAM"] --> MAX_RAM_CALC["max_ram_percent Calculation"]
    JVM_ARGS["Custom JVM Args"] --> JVM_CONFIG["JVM Configuration"]
    MAX_RAM_CALC --> JVM_CONFIG
    
    JVM_CONFIG --> GHIDRA_JVM["Ghidra JVM Instance"]
    THREADED["--threaded"] --> ANALYSIS_MODE["Analysis Execution Mode"]
    
    GHIDRA_JVM --> BINARY_ANALYSIS["Binary Analysis Process"]
    ANALYSIS_MODE --> BINARY_ANALYSIS
```

The JVM configuration is established during engine initialization and affects all subsequent Ghidra operations. Memory settings are particularly important for large binaries or complex analysis tasks.

Sources: [ghidriff/__main__.py:61-63](), [tests/test_custom_base_address.py:69-70]()

## Ghidra Data Type Archives (GDT)

The `--gdt` option applies Ghidra Data Type (GDT) archives to improve type information during analysis. GDT files contain predefined data structures, function signatures, and type definitions.

### GDT Application Process

```mermaid
graph LR
    GDT_FILE["ntddk_64.gdt"] --> GDT_ARG["--gdt argument"]
    GDT_ARG --> ENGINE["DiffEngine(gdts=args.gdt)"]
    ENGINE --> PROJECT_SETUP["setup_project()"]
    PROJECT_SETUP --> APPLY_GDT["Apply GDT to Programs"]
    APPLY_GDT --> TYPED_FUNCTIONS["Enhanced Function Signatures"]
    
    subgraph "Type Enhancement"
        BEFORE["UNDEFINED return_type"]
        AFTER["BOOLEAN IoIs32bitProcess(PIRP Irp)"]
        BEFORE --> AFTER
    end
```

GDT files significantly improve analysis quality by providing proper type information for system APIs and data structures. This is especially valuable for Windows kernel modules and system libraries.

**Usage Example:**
```bash
ghidriff driver1.sys driver2.sys --gdt ntddk_64.gdt
```

Sources: [tests/test_gdt.py:45-46](), [tests/test_gdt.py:88-98](), [ghidriff/__main__.py:75]()

## Logging Configuration

Comprehensive logging options provide detailed insights into the analysis process and enable debugging of complex diffing scenarios.

### Logging Option Matrix

| Option | Purpose | Default | Valid Values |
|--------|---------|---------|--------------|
| `--log-level` | Console log level | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `--file-log-level` | File log level | `DEBUG` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `--log-path` | Log file location | `ghidriff.log` | File path or `None` |
| `--va` | Verbose analysis output | `False` | `True`, `False` |

```mermaid
graph TB
    subgraph "Logging Destinations"
        CONSOLE["Console Output"]
        LOG_FILE["Log File"]
        ENGINE_LOG["Engine Log"]
    end
    
    LOG_LEVEL["--log-level"] --> CONSOLE
    FILE_LOG_LEVEL["--file-log-level"] --> LOG_FILE
    LOG_PATH["--log-path"] --> LOG_FILE
    VA["--va (verbose analysis)"] --> ENGINE_LOG
    
    subgraph "Log Content"
        ANALYSIS_STEPS["Analysis Steps"]
        CORRELATION_DETAILS["Correlation Details"]
        ERROR_INFO["Error Information"]
        PERFORMANCE_METRICS["Performance Metrics"]
    end
    
    CONSOLE --> ANALYSIS_STEPS
    LOG_FILE --> CORRELATION_DETAILS
    ENGINE_LOG --> ERROR_INFO
    LOG_FILE --> PERFORMANCE_METRICS
```

Sources: [ghidriff/__main__.py:68-71](), [ghidriff/__main__.py:23-28]()

## Advanced Analysis Options

Additional analysis options provide fine-grained control over the diffing process and output generation.

### Analysis Control Parameters

| Parameter | Function | Impact |
|-----------|----------|---------|
| `--min-func-len` | Minimum function length for analysis | Filters small functions |
| `--use-calling-counts` | Include function call statistics | Enhanced correlation data |
| `--force-analysis` | Regenerate analysis even if cached | Ensures fresh analysis |
| `--force-diff` | Regenerate diff even if cached | Ensures fresh diff results |
| `--no-symbols` | Skip symbol file loading | Faster analysis for stripped binaries |

```mermaid
graph TD
    subgraph "Analysis Control Flow"
        FORCE_ANALYSIS["--force-analysis"] --> CACHE_CHECK["Analysis Cache Check"]
        CACHE_CHECK --> ANALYZE["analyze_project()"]
        
        MIN_FUNC_LEN["--min-func-len"] --> FUNC_FILTER["Function Filtering"]
        FUNC_FILTER --> CORRELATION["Function Correlation"]
        
        USE_CALLING["--use-calling-counts"] --> STATS["Call Statistics"]
        STATS --> CORRELATION
        
        NO_SYMBOLS["--no-symbols"] --> SYMBOL_SKIP["Skip Symbol Loading"]
        SYMBOL_SKIP --> ANALYZE
    end
    
    CORRELATION --> DIFF_RESULTS["Diff Results"]
```

These options allow optimization of the analysis process for specific use cases, such as analyzing stripped binaries or focusing on significant functions only.

Sources: [ghidriff/__main__.py:64-77]()

## Output Path Configuration

Advanced path configuration options control where ghidriff stores intermediate files and output artifacts.

### Path Resolution Logic

```mermaid
graph TD
    subgraph "Path Arguments"
        OUTPUT_PATH["--output-path"]
        PROJECT_LOCATION["--project-location"]
        SYMBOLS_PATH["--symbols-path"]
        GZFS_PATH["--gzfs-path"]
    end
    
    subgraph "Default Resolution"
        DEFAULT_CHECK["Check if Default Value"]
        RELATIVE_PATH["Relative to Output Path"]
        ABSOLUTE_PATH["Use Absolute Path"]
    end
    
    OUTPUT_PATH --> PATH_MKDIR["Create Output Directory"]
    PROJECT_LOCATION --> DEFAULT_CHECK
    DEFAULT_CHECK --> RELATIVE_PATH
    DEFAULT_CHECK --> ABSOLUTE_PATH
    
    RELATIVE_PATH --> FINAL_PATH["Final Path Resolution"]
    ABSOLUTE_PATH --> FINAL_PATH
```

The path resolution system automatically handles relative paths by making them relative to the output directory, while respecting explicitly provided absolute paths.

Sources: [ghidriff/__main__.py:30-43](), [tests/test_gzfs.py:80-82]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



This document provides a comprehensive guide for setting up a development environment for contributing to ghidriff. It covers the DevContainer-based development setup, VS Code integration, and the automated environment initialization process.

For specific DevContainer configuration details, see [DevContainer Setup](#5.1). For VS Code-specific settings and debugging configuration, see [VS Code Configuration](#5.2).

## Purpose and Scope

The ghidriff development environment is designed to provide a consistent, reproducible setup across different development machines. The environment includes:

- Pre-configured Ghidra installation with Python integration
- Python virtual environment with required dependencies
- Code quality tools (linting, formatting)
- Ghidra type stubs for IDE autocomplete
- Test data and PyGhidra initialization

## Development Environment Architecture

The development environment is built around a DevContainer that provides all necessary tools and dependencies in a containerized environment.

### DevContainer Infrastructure

```mermaid
graph TB
    subgraph "Base Container"
        BASE_IMG["ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm"]
        GHIDRA_INSTALL["$GHIDRA_INSTALL_DIR<br/>Ghidra Installation"]
        PYTHON_RUNTIME["Python 3.12<br/>Runtime Environment"]
        
        BASE_IMG --> GHIDRA_INSTALL
        BASE_IMG --> PYTHON_RUNTIME
    end
    
    subgraph "Development Workspace"
        WORKSPACE_FOLDER["${workspaceFolder}<br/>ghidriff Source"]
        VENV[".env/<br/>Python Virtual Environment"]
        TEST_DATA["tests/data/<br/>ghidriff-test-data Repository"]
        
        WORKSPACE_FOLDER --> VENV
        WORKSPACE_FOLDER --> TEST_DATA
    end
    
    subgraph "VS Code Integration"
        DEVCONTAINER_JSON[".devcontainer/devcontainer.json<br/>Container Configuration"]
        POST_CREATE_SH[".devcontainer/post-create.sh<br/>Setup Script"]
        VSCODE_SETTINGS["VS Code Settings<br/>Python, Linting, Formatting"]
        
        DEVCONTAINER_JSON --> POST_CREATE_SH
        DEVCONTAINER_JSON --> VSCODE_SETTINGS
    end
    
    POST_CREATE_SH --> VENV
    POST_CREATE_SH --> TEST_DATA
    VSCODE_SETTINGS --> VENV
```

**Sources:** [.devcontainer/devcontainer.json:1-54](), [.devcontainer/post-create.sh:1-51]()

### Environment Setup Process

The development environment initialization follows a structured sequence to ensure all components are properly configured.

```mermaid
flowchart TD
    START["DevContainer Startup"]
    
    subgraph "Container Initialization"
        LOAD_IMAGE["Load ghidra-python Image<br/>ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm"]
        MOUNT_WORKSPACE["Mount Workspace<br/>${workspaceFolder}"]
        SET_USER["Set Remote User<br/>vscode"]
    end
    
    subgraph "Post-Create Script Execution"
        CREATE_VENV["python3 -m venv .env<br/>Create Virtual Environment"]
        UPGRADE_PIP["pip install --upgrade pip<br/>Upgrade Package Manager"]
        INSTALL_STUBS["pip install ghidra-stubs<br/>Install Type Stubs"]
        CHECK_ARCH["uname -a | grep -q 'aarch64'<br/>Check ARM64 Architecture"]
        BUILD_NATIVES["$GHIDRA_INSTALL_DIR/support/buildNatives<br/>Build Native Binaries (ARM64)"]
        INSTALL_PACKAGE["pip install -e '.[testing]'<br/>Install Development Package"]
        CLONE_TEST_DATA["git clone ghidriff-test-data<br/>Clone Test Repository"]
        INIT_PYGHIDRA["python tests/init_pyghidra.py<br/>Initialize PyGhidra"]
    end
    
    subgraph "VS Code Configuration"
        PYTHON_INTERPRETER["python.defaultInterpreterPath<br/>/usr/local/bin/python"]
        LINTING_CONFIG["python.linting.enabled<br/>flake8, pylint, autopep8"]
        STUB_PATHS["python.analysis.stubPath<br/>ghidra-stubs/"]
        EXTENSIONS["Install Extensions<br/>ms-python.python, ms-python.vscode-pylance"]
    end
    
    START --> LOAD_IMAGE
    LOAD_IMAGE --> MOUNT_WORKSPACE
    MOUNT_WORKSPACE --> SET_USER
    SET_USER --> CREATE_VENV
    
    CREATE_VENV --> UPGRADE_PIP
    UPGRADE_PIP --> INSTALL_STUBS
    INSTALL_STUBS --> CHECK_ARCH
    CHECK_ARCH --> BUILD_NATIVES
    BUILD_NATIVES --> INSTALL_PACKAGE
    INSTALL_PACKAGE --> CLONE_TEST_DATA
    CLONE_TEST_DATA --> INIT_PYGHIDRA
    
    INIT_PYGHIDRA --> PYTHON_INTERPRETER
    PYTHON_INTERPRETER --> LINTING_CONFIG
    LINTING_CONFIG --> STUB_PATHS
    STUB_PATHS --> EXTENSIONS
```

**Sources:** [.devcontainer/post-create.sh:1-51](), [.devcontainer/devcontainer.json:47-50]()

## Development Dependencies

The development environment includes specific Python packages and tools for ghidriff development:

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| `ghidra-stubs` | Type hints and autocomplete for Ghidra APIs | `pip install ghidra-stubs` |
| `ghidriff[testing]` | Development package with test dependencies | `pip install -e ".[testing]"` |
| `ghidriff-test-data` | Test binary samples and fixtures | `git clone` from separate repository |
| Native binaries | ARM64 Ghidra native libraries | `buildNatives` or `gradle buildNatives` |

**Sources:** [.devcontainer/post-create.sh:9-25]()

## Code Quality Tools

The development environment includes pre-configured code quality tools integrated with VS Code:

### Python Tooling Configuration

```mermaid
graph LR
    subgraph "Linting Tools"
        FLAKE8["/usr/local/py-utils/bin/flake8<br/>Style Guide Enforcement"]
        PYLINT["/usr/local/py-utils/bin/pylint<br/>Static Analysis"]
        MYPY["/usr/local/py-utils/bin/mypy<br/>Type Checking"]
    end
    
    subgraph "Formatting Tools"
        AUTOPEP8["/usr/local/py-utils/bin/autopep8<br/>PEP8 Formatting"]
        BLACK["/usr/local/py-utils/bin/black<br/>Code Formatting"]
        YAPF["/usr/local/py-utils/bin/yapf<br/>Alternative Formatter"]
    end
    
    subgraph "VS Code Integration"
        FORMAT_ON_SAVE["editor.formatOnSave: true<br/>Automatic Formatting"]
        PYTHON_LINTING["python.linting.enabled: true<br/>Real-time Linting"]
    end
    
    AUTOPEP8 --> FORMAT_ON_SAVE
    FLAKE8 --> PYTHON_LINTING
    PYLINT --> PYTHON_LINTING
```

**Sources:** [.devcontainer/devcontainer.json:14-24](), [.devcontainer/devcontainer.json:33-35]()

## Ghidra Integration Setup

The development environment provides comprehensive Ghidra integration through type stubs and PyGhidra initialization:

### Type Stub Configuration

The `ghidra-stubs` package provides type hints for Ghidra's Java APIs accessible through PyGhidra. The VS Code configuration includes multiple paths to ensure proper autocomplete functionality:

- `python.analysis.stubPath`: `${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/`
- `python.autoComplete.extraPaths`: Includes ghidra-stubs directory
- `python.analysis.extraPaths`: Includes ghidra-stubs directory

**Sources:** [.devcontainer/devcontainer.json:25-32]()

### PyGhidra Initialization

The `tests/init_pyghidra.py` script is executed during environment setup to initialize PyGhidra and ensure proper integration with the Ghidra installation.

**Sources:** [.devcontainer/post-create.sh:38-39]()

## Architecture-Specific Considerations

The development environment handles architecture-specific requirements, particularly for ARM64 systems:

### Native Binary Building

For ARM64 architectures, the setup script automatically builds native Ghidra binaries:

```bash
if uname -a | grep -q 'aarch64'; then
    if [ -e $GHIDRA_INSTALL_DIR/support/buildNatives ]
    then
        $GHIDRA_INSTALL_DIR/support/buildNatives
    else
        # needed for Ghidra 11.2+
        pushd $GHIDRA_INSTALL_DIR/support/gradle/
        gradle buildNatives
        popd
    fi
fi
```

This ensures that Ghidra's native components are properly compiled for the target architecture.

**Sources:** [.devcontainer/post-create.sh:11-22]()

## Test Data Management

The development environment automatically clones the separate test data repository to provide binary samples for testing:

- Repository: `ghidriff-test-data`
- Local path: `tests/data/`
- SSH remote configuration for development contributions

**Sources:** [.devcontainer/post-create.sh:28-36]()

---

# Page: DevContainer Setup

# DevContainer Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



This document explains how to use the provided DevContainer configuration for ghidriff development. The DevContainer provides a consistent, pre-configured development environment with Ghidra, Python, and all necessary dependencies installed.

For VS Code-specific configuration details beyond the DevContainer setup, see [VS Code Configuration](#5.2).

## DevContainer Configuration

The DevContainer setup is defined in [.devcontainer/devcontainer.json:1-54]() and provides a complete development environment based on the `ghidra-python` Docker image.

### Base Image and Environment

```mermaid
graph TD
    BaseImage["ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm"]
    DevContainer["ghidriff devcontainer"]
    Python["Python 3.12"]
    Ghidra["Ghidra 11.3.2"]
    Tools["Development Tools"]
    
    BaseImage --> DevContainer
    BaseImage --> Python
    BaseImage --> Ghidra
    BaseImage --> Tools
    
    DevContainer --> VirtualEnv[".env Virtual Environment"]
    DevContainer --> GhidraStubs["ghidra-stubs Type Hints"]
    DevContainer --> TestData["tests/data Repository"]
```

**DevContainer Base Image Configuration**

The container uses a specialized image that combines Ghidra and Python:

| Component | Version | Source |
|-----------|---------|---------|
| Base Image | `ghcr.io/clearbluejar/ghidra-python:11.3.2ghidra3.12python-bookworm` | [.devcontainer/devcontainer.json:6]() |
| Container Name | `ghidriff` | [.devcontainer/devcontainer.json:4]() |
| Remote User | `vscode` | [.devcontainer/devcontainer.json:53]() |

*Sources: [.devcontainer/devcontainer.json:1-54]()*

### VS Code Integration

The DevContainer includes comprehensive VS Code configuration for Python development with Ghidra integration:

```mermaid
graph LR
    VSCode["VS Code Settings"]
    Python["Python Configuration"]
    Linting["Code Quality Tools"]
    Ghidra["Ghidra Integration"]
    Extensions["VS Code Extensions"]
    
    VSCode --> Python
    VSCode --> Linting
    VSCode --> Ghidra
    VSCode --> Extensions
    
    Python --> Interpreter["/usr/local/bin/python"]
    Python --> FormatOnSave["Format on Save"]
    
    Linting --> flake8["/usr/local/py-utils/bin/flake8"]
    Linting --> autopep8["/usr/local/py-utils/bin/autopep8"]
    Linting --> pylint["/usr/local/py-utils/bin/pylint"]
    
    Ghidra --> StubPath["python.analysis.stubPath"]
    Ghidra --> ExtraPaths["python.autoComplete.extraPaths"]
    
    Extensions --> PythonExt["ms-python.python"]
    Extensions --> Pylance["ms-python.vscode-pylance"]
    Extensions --> Markdown["yzhang.markdown-all-in-one"]
```

**Python and Ghidra Integration Settings**

Key configuration paths for Ghidra development:

| Setting | Path | Purpose |
|---------|------|---------|
| `python.analysis.stubPath` | `${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/` | Type hints for Ghidra APIs |
| `python.autoComplete.extraPaths` | `${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/` | Autocomplete support |
| `python.analysis.extraPaths` | `${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/` | Static analysis support |

*Sources: [.devcontainer/devcontainer.json:25-32]()*

## Post-Create Setup Process

The [.devcontainer/post-create.sh:1-51]() script automatically configures the development environment after container creation:

```mermaid
flowchart TD
    Start["Container Created"]
    CreateVenv["python3 -m venv .env"]
    ActivateVenv["source .env/bin/activate"]
    UpgradePip["pip install --upgrade pip"]
    
    InstallStubs["pip install ghidra-stubs"]
    CheckArch{"uname -a | grep aarch64"}
    BuildNatives["Build Ghidra Native Binaries"]
    
    InstallPackage["pip install -e .[testing]"]
    CheckTestData{"tests/data exists?"}
    CloneTestData["git clone ghidriff-test-data"]
    InitPyGhidra["python tests/init_pyghidra.py"]
    
    Complete["Development Environment Ready"]
    
    Start --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> UpgradePip
    UpgradePip --> InstallStubs
    
    InstallStubs --> CheckArch
    CheckArch -->|Yes ARM64| BuildNatives
    CheckArch -->|No x86_64| InstallPackage
    BuildNatives --> InstallPackage
    
    InstallPackage --> CheckTestData
    CheckTestData -->|No| CloneTestData
    CheckTestData -->|Yes| InitPyGhidra
    CloneTestData --> InitPyGhidra
    InitPyGhidra --> Complete
```

### Virtual Environment Setup

The post-create script establishes a Python virtual environment in `.env/`:

```bash
# Commands from post-create.sh
python3 -m venv .env
source .env/bin/activate
pip install --upgrade pip
```

*Sources: [.devcontainer/post-create.sh:1-6]()*

### Ghidra Stubs Installation

Type hints for Ghidra APIs are installed via the `ghidra-stubs` package:

```bash
pip install ghidra-stubs
```

This enables IDE features like autocomplete and type checking for Ghidra's Java APIs accessed through PyGhidra.

*Sources: [.devcontainer/post-create.sh:8-9]()*

### Architecture-Specific Setup

For ARM64 systems, native Ghidra binaries must be compiled:

```bash
if uname -a | grep -q 'aarch64'; then
    if [ -e $GHIDRA_INSTALL_DIR/support/buildNatives ]; then
        $GHIDRA_INSTALL_DIR/support/buildNatives
    else
        pushd $GHIDRA_INSTALL_DIR/support/gradle/
        gradle buildNatives
        popd
    fi
fi
```

*Sources: [.devcontainer/post-create.sh:11-22]()*

### Test Data Repository

The setup process clones the external test data repository:

```bash
TEST_DATA_PATH="tests/data"
if [ ! -d "$TEST_DATA_PATH" ] ; then
    git clone https://github.com/clearbluejar/ghidriff-test-data.git tests/data
    pushd $TEST_DATA_PATH
    git remote set-url origin git@github.com:clearbluejar/ghidriff-test-data.git
    popd
fi
```

*Sources: [.devcontainer/post-create.sh:28-36]()*

### PyGhidra Initialization

The final step initializes PyGhidra for the development environment:

```bash
python tests/init_pyghidra.py
```

This ensures the Ghidra-Python bridge is properly configured before development begins.

*Sources: [.devcontainer/post-create.sh:38-39]()*

## Development Workflow

The DevContainer provides a complete development environment with the following capabilities:

```mermaid
graph TD
    DevEnv["DevContainer Environment"]
    
    subgraph "Development Tools"
        VSCode["VS Code with Extensions"]
        Python["Python 3.12 + Virtual Env"]
        Ghidra["Ghidra 11.3.2"]
        Stubs["ghidra-stubs Type Hints"]
    end
    
    subgraph "Code Quality"
        Linting["flake8, pylint, autopep8"]
        Formatting["Format on Save"]
        TypeCheck["Pylance Type Checking"]
    end
    
    subgraph "Testing Infrastructure"
        TestData["ghidriff-test-data Repository"]
        PyGhidra["Initialized PyGhidra"]
        TestSuite["pytest Test Suite"]
    end
    
    DevEnv --> VSCode
    DevEnv --> Python
    DevEnv --> Ghidra
    
    VSCode --> Stubs
    VSCode --> Linting
    VSCode --> TypeCheck
    
    Python --> TestData
    Python --> PyGhidra
    Ghidra --> PyGhidra
    
    TestData --> TestSuite
    PyGhidra --> TestSuite
```

**Key Development Features:**

- **Ghidra Integration**: Full Ghidra installation with PyGhidra bridge configured
- **Type Safety**: Complete type hints for Ghidra APIs via `ghidra-stubs`
- **Code Quality**: Automated linting and formatting with `flake8`, `pylint`, and `autopep8`
- **Testing**: Pre-configured test data and PyGhidra initialization
- **Cross-Platform**: ARM64 support with automatic native binary compilation

*Sources: [.devcontainer/devcontainer.json:1-54](), [.devcontainer/post-create.sh:1-51]()*

---

# Page: VS Code Configuration

# VS Code Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/devcontainer.json](.github/workflows/devcontainer.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This document covers the Visual Studio Code configuration for the ghidriff development environment, including workspace settings, launch configurations for debugging, and integration with Ghidra development tools. This configuration works in conjunction with the DevContainer setup - for information about the containerized development environment, see [DevContainer Setup](#5.1).

## Settings Configuration

The VS Code configuration for ghidriff is defined in two primary locations: workspace-specific settings and devcontainer-integrated settings.

### Workspace Settings

The local workspace settings configure Python interpreter paths and Ghidra integration for developers working outside the devcontainer environment.

**Python Interpreter Configuration**
```mermaid
graph TD
    subgraph "Local Development"
        WS[".vscode/settings.json"]
        VENV["Virtual Environment<br/>.env/bin/python"]
        STUBS["Ghidra Stubs<br/>.env/lib/python3.11/site-packages/ghidra-stubs/"]
    end
    
    WS --> |"python.defaultInterpreterPath"| VENV
    WS --> |"python.analysis.stubPath"| STUBS
    WS --> |"python.autoComplete.extraPaths"| STUBS
    WS --> |"python.analysis.extraPaths"| STUBS
```

The workspace settings [.vscode/settings.json:3-10]() configure the Python interpreter to use the local virtual environment and integrate Ghidra stubs for autocomplete functionality. The `python.analysis.stubPath` and related settings point to the ghidra-stubs package location for IDE support.

### DevContainer Settings

The devcontainer configuration provides additional VS Code settings that are automatically applied when working in the containerized environment.

**Container-Specific Configuration**
```mermaid
graph TD
    subgraph "DevContainer Environment"
        DC[".devcontainer/devcontainer.json"]
        INTERP["/usr/local/bin/python"]
        TOOLS["/usr/local/py-utils/bin/*"]
        CONT_STUBS["Container Ghidra Stubs<br/>python3.12/site-packages/ghidra-stubs/"]
    end
    
    subgraph "Linting Tools"
        AUTOPEP8["autopep8"]
        FLAKE8["flake8"] 
        PYLINT["pylint"]
        MYPY["mypy"]
    end
    
    DC --> |"python.defaultInterpreterPath"| INTERP
    DC --> |"Various tool paths"| TOOLS
    DC --> |"python.analysis.stubPath"| CONT_STUBS
    
    TOOLS --> AUTOPEP8
    TOOLS --> FLAKE8
    TOOLS --> PYLINT
    TOOLS --> MYPY
```

The devcontainer settings [.devcontainer/devcontainer.json:12-36]() configure comprehensive Python development tools including linting, formatting, and type checking. The `python.formatting.autopep8Path` and similar settings point to containerized tool installations.

Sources: [.vscode/settings.json:1-18](), [.devcontainer/devcontainer.json:8-44]()

## Launch Configurations for Debugging

The launch configuration provides multiple debugging scenarios for different ghidriff use cases and test data sets.

### Debug Configuration Architecture

```mermaid
graph TB
    subgraph "Launch Configurations"
        LAUNCH[".vscode/launch.json"]
        
        subgraph "Binary Diff Scenarios"
            NTOS["ghidriff module run: ntos"]
            NTOS_GZF["ghidriff ntos gzf"]
            AFD["pytest afd"]
            AFD_GZF["pytest afd both gzf"]
            AFD_MIXED["pytest afd gzf"]
        end
    end
    
    subgraph "Test Data"
        NTOS_BINS["ntoskrnl.exe binaries<br/>22621.1105 vs 22621.1194"]
        NTOS_GZF_FILES["ntoskrnl.exe.gzf files<br/>22621.2792 vs 22621.2861"]
        AFD_BINS["afd.sys binaries<br/>22621.1028 vs 22621.1415"]
        AFD_GZF_FILES["afd.sys.gzf files"]
    end
    
    NTOS --> |"args"| NTOS_BINS
    NTOS_GZF --> |"args"| NTOS_GZF_FILES
    AFD --> |"args"| AFD_BINS
    AFD_GZF --> |"args"| AFD_GZF_FILES
    AFD_MIXED --> |"args"| AFD_GZF_FILES
```

### Configuration Details

Each launch configuration [.vscode/launch.json:6-68]() is set up to run the `ghidriff` module with specific binary pairs for debugging different scenarios:

| Configuration | Purpose | Binary Type | File Arguments |
|---------------|---------|-------------|----------------|
| `ghidriff module run: ntos` | Debug Windows kernel diffing | Raw binaries | `ntoskrnl.exe` versions |
| `ghidriff ntos gzf` | Debug with pre-analyzed files | GZF archives | `ntoskrnl.exe.gzf` versions |
| `pytest afd` | Debug network driver diffing | Raw binaries | `afd.sys` versions |
| `pytest afd both gzf` | Debug with GZF input/output | GZF archives | `afd.sys.gzf` versions |
| `pytest afd gzf` | Debug mixed GZF scenario | Mixed formats | Multiple `afd.sys` files |

All configurations use `"module": "ghidriff"` to launch the main module with `"justMyCode": true` for focused debugging on ghidriff code rather than dependencies.

Sources: [.vscode/launch.json:1-69]()

## Extensions and IDE Features

The VS Code configuration specifies essential extensions for Python development and documentation work.

### Required Extensions

```mermaid
graph LR
    subgraph "VS Code Extensions"
        PYTHON["ms-python.python<br/>Core Python Support"]
        PYLANCE["ms-python.vscode-pylance<br/>Language Server"]
        MARKDOWN["yzhang.markdown-all-in-one<br/>Documentation"]
    end
    
    subgraph "Features Enabled"
        LINT["Code Linting"]
        FORMAT["Auto Formatting"]
        COMPLETE["IntelliSense"]
        DEBUG["Debugging"]
        DOCS["Markdown Preview"]
    end
    
    PYTHON --> LINT
    PYTHON --> FORMAT
    PYLANCE --> COMPLETE
    PYTHON --> DEBUG
    MARKDOWN --> DOCS
```

The extensions [.devcontainer/devcontainer.json:38-42]() provide comprehensive Python development support with automatic formatting enabled via `"editor.formatOnSave": true` for Python files.

### Code Quality Integration

The settings integrate multiple code quality tools:

- **autopep8**: Default formatter for Python files [.vscode/settings.json:16]()
- **flake8**: Linting for style guide enforcement [.devcontainer/devcontainer.json:20]()
- **pylint**: Advanced static analysis [.devcontainer/devcontainer.json:24]()
- **mypy**: Type checking support [.devcontainer/devcontainer.json:21]()

Sources: [.devcontainer/devcontainer.json:37-43](), [.vscode/settings.json:15-17]()

## Ghidra Integration Setup

The VS Code configuration includes specialized setup for Ghidra development with autocomplete and IntelliSense support.

### Ghidra Stubs Configuration

```mermaid
graph TB
    subgraph "Development Environment"
        LOCAL["Local (.vscode/settings.json)"]
        CONTAINER["Container (devcontainer.json)"]
    end
    
    subgraph "Ghidra Stubs Paths"
        LOCAL_STUBS["${workspaceFolder}/.env/lib/python3.11/site-packages/ghidra-stubs/"]
        CONTAINER_STUBS["${workspaceFolder}/.env/lib/python3.12/site-packages/ghidra-stubs/"]
    end
    
    subgraph "Python Analysis Settings"
        STUB_PATH["python.analysis.stubPath"]
        EXTRA_PATHS["python.autoComplete.extraPaths"]
        ANALYSIS_PATHS["python.analysis.extraPaths"]
    end
    
    LOCAL --> |"Points to"| LOCAL_STUBS
    CONTAINER --> |"Points to"| CONTAINER_STUBS
    
    LOCAL_STUBS --> STUB_PATH
    LOCAL_STUBS --> EXTRA_PATHS
    LOCAL_STUBS --> ANALYSIS_PATHS
    
    CONTAINER_STUBS --> STUB_PATH
    CONTAINER_STUBS --> EXTRA_PATHS
    CONTAINER_STUBS --> ANALYSIS_PATHS
```

The configuration supports both local development [.vscode/settings.json:4-10]() and containerized development [.devcontainer/devcontainer.json:26-32]() environments with appropriate Python version paths (3.11 for local, 3.12 for container).

### Environment Variables

Additional environment configuration includes:
- `GHIDRA_INSTALL_DIR`: References the system Ghidra installation [.vscode/settings.json:12]()
- `sarif-viewer.connectToGithubCodeScanning`: Disabled for security [.vscode/settings.json:13]()
- `liveServer.settings.port`: Custom port for documentation preview [.vscode/settings.json:14]()

Sources: [.vscode/settings.json:1-18](), [.devcontainer/devcontainer.json:25-32]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_decomp_unmatched.py](tests/test_decomp_unmatched.py)
- [tests/test_diff.py](tests/test_diff.py)
- [tests/test_ghidra_zip_format_import.py](tests/test_ghidra_zip_format_import.py)
- [tests/test_import.py](tests/test_import.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This document provides an overview of ghidriff's comprehensive testing infrastructure, which ensures reliability across multiple Python and Ghidra versions through automated testing, forked process execution, and continuous integration workflows.

For detailed information about specific test categories, see [Test Categories](#6.1). For CI/CD implementation details, see [CI/CD Workflows](#6.2). For PyPI package validation, see [PyPI Testing Pipeline](#6.3). For code quality enforcement, see [Code Quality](#6.4).

## Testing Architecture Overview

The ghidriff testing framework is built around pytest with specialized configurations to handle the unique challenges of testing Ghidra-integrated Python code, particularly the JVM initialization constraints and binary analysis workflows.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        PYTEST["pytest Framework"]
        FORKED["@pytest.mark.forked<br/>JVM Isolation"]
        FIXTURE["shared_datadir Fixture<br/>Test Data Management"]
    end
    
    subgraph "Test Categories"
        IMPORT["Import Tests<br/>test_import.py"]
        DIFF["Diff Tests<br/>test_diff.py"]
        GZF["GZF Format Tests<br/>test_ghidra_zip_format_import.py"]
        STARTUP["Startup Tests<br/>test_startup.py"]
        DECOMP["Decompilation Tests<br/>test_decomp_unmatched.py"]
    end
    
    subgraph "Test Data Sources"
        SHARED["shared_datadir<br/>Test Data Directory"]
        BINS["bins/ Directory<br/>Binary Samples"]
        SYMBOLS["symbols/ Directory<br/>Symbol Files"]
        EXTERNAL["ghidriff-test-data<br/>External Repository"]
    end
    
    subgraph "Validation Targets"
        ENGINE["GhidraDiffEngine<br/>Core Functionality"]
        VTD["VersionTrackingDiff<br/>Diff Engine"]
        PYGHIDRA["PyGhidra Integration<br/>Ghidra Bridge"]
        OUTPUT["Output Generation<br/>JSON/Markdown"]
    end
    
    PYTEST --> FORKED
    FORKED --> IMPORT
    FORKED --> DIFF
    FORKED --> GZF
    FORKED --> STARTUP
    FORKED --> DECOMP
    
    FIXTURE --> SHARED
    SHARED --> BINS
    SHARED --> SYMBOLS
    EXTERNAL --> BINS
    
    IMPORT --> ENGINE
    DIFF --> VTD
    GZF --> PYGHIDRA
    STARTUP --> PYGHIDRA
    DECOMP --> OUTPUT
```

Sources: [tests/test_import.py:1-98](), [tests/test_diff.py:1-222](), [tests/test_startup.py:1-73](), [tests/test_ghidra_zip_format_import.py:1-196](), [tests/test_decomp_unmatched.py:1-93]()

## Forked Process Testing Strategy

A critical aspect of the testing framework is the use of forked processes to handle JVM initialization constraints. Since PyGhidra can only initialize the JVM once per process, tests that require Ghidra functionality use the `@pytest.mark.forked` decorator.

```mermaid
flowchart LR
    subgraph "Test Process Management"
        MAIN["Main pytest Process"]
        FORK1["Forked Process 1<br/>test_diff_afd_cve_2023_21768"]
        FORK2["Forked Process 2<br/>test_diff_afd_cve_2023_21768_gzf"]
        FORK3["Forked Process 3<br/>test_gzf_import_program"]
        FORK4["Forked Process 4<br/>test_diff_ntoskrnl_decomp_unmatched"]
    end
    
    subgraph "JVM Lifecycle"
        INIT["PyGhidra.start()<br/>JVM Initialization"]
        ANALYSIS["Binary Analysis<br/>Ghidra Processing"]
        CLEANUP["Process Termination<br/>JVM Cleanup"]
    end
    
    MAIN --> FORK1
    MAIN --> FORK2
    MAIN --> FORK3
    MAIN --> FORK4
    
    FORK1 --> INIT
    FORK2 --> INIT
    FORK3 --> INIT
    FORK4 --> INIT
    
    INIT --> ANALYSIS
    ANALYSIS --> CLEANUP
```

Sources: [tests/test_diff.py:31](), [tests/test_ghidra_zip_format_import.py:13](), [tests/test_import.py:13](), [tests/test_decomp_unmatched.py:11]()

## Test Data Management

The testing framework uses a structured approach to manage test data through the `shared_datadir` fixture, which provides access to binary samples and symbol files stored in separate directories.

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `bins/` | Binary samples for testing | `afd.sys.x64.10.0.22621.1028`, `ntoskrnl.exe.x64.10.0.22621.2792.10-1-5.gzf` |
| `symbols/` | Symbol files (PDB, etc.) | Symbol files for binary analysis |

The test data is organized to support various testing scenarios:

```mermaid
graph TD
    subgraph "Test Data Structure"
        DATADIR["shared_datadir<br/>Test Data Root"]
        BINS_DIR["bins/<br/>Binary Samples"]
        SYMBOLS_DIR["symbols/<br/>Symbol Files"]
    end
    
    subgraph "Binary Types"
        RAW["Raw Binaries<br/>afd.sys.x64.10.0.22621.1028"]
        GZF["GZF Files<br/>afd.sys.x64.10.0.22621.1028.gzf"]
        KERNEL["Kernel Images<br/>ntoskrnl.exe.x64.10.0.22621.2792.10-1-5.gzf"]
    end
    
    subgraph "Test Scenarios"
        CVE["CVE Testing<br/>afd.sys versions"]
        IMPORT["Import Testing<br/>Multiple formats"]
        DECOMP["Decompilation Testing<br/>Function analysis"]
    end
    
    DATADIR --> BINS_DIR
    DATADIR --> SYMBOLS_DIR
    
    BINS_DIR --> RAW
    BINS_DIR --> GZF
    BINS_DIR --> KERNEL
    
    RAW --> CVE
    GZF --> IMPORT
    KERNEL --> DECOMP
```

Sources: [tests/test_import.py:9-11](), [tests/test_diff.py:7-8](), [tests/test_ghidra_zip_format_import.py:9-10]()

## Test Validation Patterns

The testing framework employs consistent validation patterns to ensure diff results meet expected criteria. Tests validate both structural aspects and specific function-level changes.

### Common Validation Patterns

1. **Function Count Validation**: Tests verify exact counts of added, deleted, and modified functions
2. **Specific Function Validation**: Tests check for presence of specific functions like `AfdNotifyRemoveIoCompletion`
3. **JSON Schema Validation**: Tests validate the structure of output JSON using `validate_diff_json()`
4. **Match Type Validation**: Tests verify specific correlation types like `"Decomp Match"`

Example validation from CVE-2023-21768 tests:
```python
assert len(pdiff['functions']['modified']) == 12
assert len(pdiff['functions']['added']) == 28
assert len(pdiff['functions']['deleted']) == 0

func_name = "AfdNotifyRemoveIoCompletion"
assert any([func_name in func['old']['name'] or func_name in func['new']['name']
           for func in pdiff['functions']['modified']]) is True
```

Sources: [tests/test_diff.py:126-132](), [tests/test_ghidra_zip_format_import.py:97-104](), [tests/test_decomp_unmatched.py:88-92]()

## Test Engine Integration

Tests instantiate and configure `GhidraDiffEngine` instances with comprehensive parameter coverage to validate all aspects of the diffing process.

```mermaid
graph LR
    subgraph "Test Configuration"
        PARSER["get_parser()<br/>Argument Parser"]
        ARGS["Parsed Arguments<br/>Configuration"]
        ENGINE_ARGS["Engine Parameters<br/>verbose, threaded, etc."]
    end
    
    subgraph "Engine Creation"
        DIFF_ENGINE["VersionTrackingDiff<br/>Test Engine Instance"]
        SETUP["setup_project()<br/>Binary Import"]
        ANALYZE["analyze_project()<br/>Ghidra Analysis"]
        DIFFERENCE["diff_bins()<br/>Comparison Logic"]
    end
    
    subgraph "Output Validation"
        PDIFF["pdiff Object<br/>Structured Results"]
        JSON_VAL["validate_diff_json()<br/>Schema Check"]
        OUTPUT["dump_pdiff_to_path()<br/>File Generation"]
    end
    
    PARSER --> ARGS
    ARGS --> ENGINE_ARGS
    ENGINE_ARGS --> DIFF_ENGINE
    
    DIFF_ENGINE --> SETUP
    SETUP --> ANALYZE
    ANALYZE --> DIFFERENCE
    
    DIFFERENCE --> PDIFF
    PDIFF --> JSON_VAL
    PDIFF --> OUTPUT
```

Sources: [tests/test_diff.py:91-106](), [tests/test_import.py:69-84](), [tests/test_ghidra_zip_format_import.py:62-77]()

## Version Compatibility Testing

The testing framework includes version-specific logic to handle compatibility across different Ghidra versions, particularly for GZF (Ghidra Zip Format) files which require Ghidra 11.0+.

```python
if HeadlessPyGhidraLauncher().app_info.version < '11.0':
    # gzf files were made with 11.0
    print('Skip testing gzf on < 11.0')
    return
```

This ensures tests gracefully handle version differences while maintaining comprehensive coverage across supported Ghidra versions.

Sources: [tests/test_import.py:20-23](), [tests/test_ghidra_zip_format_import.py:22-25]()

---

# Page: Test Categories

# Test Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_apple.py](tests/test_apple.py)
- [tests/test_custom_base_address.py](tests/test_custom_base_address.py)
- [tests/test_custom_program_options.py](tests/test_custom_program_options.py)
- [tests/test_ghidra_zip_format_import.py](tests/test_ghidra_zip_format_import.py)
- [tests/test_import.py](tests/test_import.py)

</details>



This document explains the different categories of tests in the ghidriff testing framework, their purposes, and how they validate the functionality of the binary diffing system. The testing framework ensures ghidriff works correctly across different platforms, binary formats, and configuration options.

For information about CI/CD workflows and automated testing infrastructure, see [CI/CD Workflows](#6.2). For details about PyPI package testing, see [PyPI Testing Pipeline](#6.3).

## Test Organization

The ghidriff test suite is organized into several distinct categories based on functionality and testing scope. Each category validates specific aspects of the system while maintaining isolation through pytest's forked process execution.

### Test Architecture Overview

```mermaid
graph TB
    subgraph "Test Categories"
        IMPORT["Import Tests<br/>test_import.py"]
        DIFF["Diff Tests<br/>test_ghidra_zip_format_import.py<br/>test_apple.py"]
        CONFIG["Configuration Tests<br/>test_custom_base_address.py<br/>test_custom_program_options.py"]
        PLATFORM["Platform-Specific Tests<br/>Windows, macOS, iOS"]
    end
    
    subgraph "Test Infrastructure"
        PYTEST["pytest Framework"]
        FORKED["@pytest.mark.forked<br/>JVM Isolation"]
        SHARED["shared_datadir<br/>Test Data Fixture"]
    end
    
    subgraph "Test Data"
        BINS["bins/<br/>Binary Files"]
        SYMBOLS["symbols/<br/>Symbol Files"]
        PROG_OPT["prog_options/<br/>Configuration Files"]
    end
    
    IMPORT --> PYTEST
    DIFF --> PYTEST
    CONFIG --> PYTEST
    PLATFORM --> PYTEST
    
    PYTEST --> FORKED
    FORKED --> SHARED
    
    SHARED --> BINS
    SHARED --> SYMBOLS
    SHARED --> PROG_OPT
```

Sources: [tests/test_import.py:1-98](), [tests/test_ghidra_zip_format_import.py:1-196](), [tests/test_apple.py:1-187](), [tests/test_custom_base_address.py:1-211](), [tests/test_custom_program_options.py:1-114]()

## Import Tests

Import tests validate the core functionality of loading and importing binary files into Ghidra projects. These tests ensure that both raw binaries and Ghidra Zip Format (GZF) files can be successfully imported with expected program names.

### Import Test Flow

```mermaid
flowchart LR
    subgraph "test_gzf_import_program"
        START["Test Start"]
        VERSION_CHECK["HeadlessPyGhidraLauncher<br/>Version Check"]
        SETUP_PATHS["Setup Test Paths<br/>bins/, symbols/"]
        BIN_LIST["Binary List<br/>afd.sys, ntoskrnl.exe"]
    end
    
    subgraph "Import Process"
        PARSER["get_parser()"]
        ENGINE["VersionTrackingDiff<br/>Engine Creation"]
        PROJECT["setup_project()<br/>Binary Import"]
        VALIDATE["Assert Expected<br/>Program Names"]
    end
    
    START --> VERSION_CHECK
    VERSION_CHECK --> SETUP_PATHS
    SETUP_PATHS --> BIN_LIST
    BIN_LIST --> PARSER
    PARSER --> ENGINE
    ENGINE --> PROJECT
    PROJECT --> VALIDATE
```

The import tests verify specific binary-to-program name mappings:

| Binary File | Expected Program Name |
|-------------|----------------------|
| `afd.sys.x64.10.0.22621.1028` | `afd.sys.x64.10.0.22621.1028-00a2b7` |
| `afd.sys.x64.10.0.22621.1415` | `afd.sys.x64.10.0.22621.1415-095200` |
| `afd.sys.x64.10.0.22621.1028.gzf` | `afd.sys.x64.10.0.22621.1028.gzf-338a92` |
| `afd.sys.x64.10.0.22621.1415.gzf` | `afd.sys.x64.10.0.22621.1415.gzf-fc498a` |

Sources: [tests/test_import.py:34-43](), [tests/test_import.py:94-97]()

## Diff Tests

Diff tests perform end-to-end validation of the binary diffing process, ensuring that the complete workflow from binary loading to diff result generation functions correctly across different platforms and binary formats.

### GZF Diff Tests

GZF (Ghidra Zip Format) diff tests validate the ability to diff pre-analyzed Ghidra projects, which significantly speeds up testing by skipping the analysis phase.

```mermaid
graph TD
    subgraph "test_diff_afd_cve_2023_21768_gzf"
        GZF_OLD["afd.sys.x64.10.0.22621.1028.gzf"]
        GZF_NEW["afd.sys.x64.10.0.22621.1415.gzf"]
        DIFF_ENGINE["VersionTrackingDiff"]
        PDIFF_RESULT["pdiff Object"]
    end
    
    subgraph "Expected Results"
        MODIFIED["12 Modified Functions"]
        ADDED["28 Added Functions"]
        DELETED["0 Deleted Functions"]
        TARGET_FUNC["AfdNotifyRemoveIoCompletion<br/>Function Present"]
    end
    
    GZF_OLD --> DIFF_ENGINE
    GZF_NEW --> DIFF_ENGINE
    DIFF_ENGINE --> PDIFF_RESULT
    PDIFF_RESULT --> MODIFIED
    PDIFF_RESULT --> ADDED
    PDIFF_RESULT --> DELETED
    PDIFF_RESULT --> TARGET_FUNC
```

Sources: [tests/test_ghidra_zip_format_import.py:14-104](), [tests/test_ghidra_zip_format_import.py:97-103]()

### Platform-Specific Diff Tests

Platform-specific tests validate ghidriff functionality across different operating systems and architectures, particularly focusing on Apple platforms (macOS and iOS).

**iOS ARM64 Test (`test_diff_ios_dylib_arm64`)**:
- Tests: `libcorecrypto.dylib` differences between iOS 14.2.1 and 14.3
- Validates: CVE-2024-23218 detection
- Expected: 39 modified functions, 6-14 added functions, 0 deleted functions

**macOS x64 Test (`test_diff_macos_macho_x64`)**:
- Tests: `Contacts` binary differences between macOS versions
- Validates: No changes between versions
- Expected: 100% function match rate

Sources: [tests/test_apple.py:12-96](), [tests/test_apple.py:99-187]()

## Configuration Tests

Configuration tests validate the ability to customize ghidriff behavior through various command-line options and configuration files. These tests ensure that advanced configuration options work correctly and produce expected results.

### Custom Base Address Tests

These tests validate the `--base-address` option for setting custom base addresses during binary import.

```mermaid
graph LR
    subgraph "Base Address Test Flow"
        HEX_TEST["test_custom_base_addr_hex_afd<br/>--base-address 0x2f000"]
        DEC_TEST["test_custom_base_addr_dec_afd<br/>--base-address 192512"]
        VALIDATION["Minimum Address<br/>Validation: 0002f000"]
    end
    
    subgraph "Test Binaries"
        OLD_BIN["afd.sys.x64.10.0.22621.1028"]
        NEW_BIN["afd.sys.x64.10.0.22621.1415"]
    end
    
    HEX_TEST --> VALIDATION
    DEC_TEST --> VALIDATION
    OLD_BIN --> HEX_TEST
    NEW_BIN --> HEX_TEST
    OLD_BIN --> DEC_TEST
    NEW_BIN --> DEC_TEST
```

Both hexadecimal (`0x2f000`) and decimal (`192512`) base address formats are tested, with validation that the resulting `pdiff['old_meta']['Minimum Address']` and `pdiff['new_meta']['Minimum Address']` match the expected value `0002f000`.

Sources: [tests/test_custom_base_address.py:11-12](), [tests/test_custom_base_address.py:109-111](), [tests/test_custom_base_address.py:208-210]()

### Custom Program Options Tests

Program options tests validate the ability to override default Ghidra analysis settings through JSON configuration files.

```mermaid
graph TD
    subgraph "Program Options Test"
        PROG_OPTIONS["prog_options/prog_options.json<br/>Configuration File"]
        OPTION_OVERRIDE["ASCII Strings.Force Model Reload<br/>false → true"]
        VALIDATION_CHECK["pdiff['program_options']<br/>Validation"]
    end
    
    subgraph "Expected Result"
        OLD_SETTING["afd.sys.x64.10.0.22621.1028<br/>Force Model Reload: true"]
        NEW_SETTING["afd.sys.x64.10.0.22621.1415<br/>Force Model Reload: true"]
    end
    
    PROG_OPTIONS --> OPTION_OVERRIDE
    OPTION_OVERRIDE --> VALIDATION_CHECK
    VALIDATION_CHECK --> OLD_SETTING
    VALIDATION_CHECK --> NEW_SETTING
```

The test validates that custom program options are correctly applied by checking that the `ASCII Strings.Force Model Reload` setting is changed from its default value of `false` to `true` as specified in the configuration file.

Sources: [tests/test_custom_program_options.py:24](), [tests/test_custom_program_options.py:112-113]()

## Test Execution Patterns

All tests in the ghidriff test suite follow a consistent execution pattern that ensures reliable and isolated testing of the Ghidra integration.

### Forked Process Execution

Every test uses the `@pytest.mark.forked` decorator to run in a separate process. This is required because the JVM (Java Virtual Machine) used by Ghidra can only be initialized once per process.

```mermaid
graph TB
    subgraph "Test Process Isolation"
        MAIN_PROCESS["Main pytest Process"]
        FORKED_PROC["Forked Test Process<br/>@pytest.mark.forked"]
        JVM_INIT["JVM Initialization<br/>PyGhidra Setup"]
        TEST_EXEC["Test Execution<br/>GhidraDiffEngine"]
        CLEANUP["Process Cleanup<br/>JVM Shutdown"]
    end
    
    MAIN_PROCESS --> FORKED_PROC
    FORKED_PROC --> JVM_INIT
    JVM_INIT --> TEST_EXEC
    TEST_EXEC --> CLEANUP
```

### Common Test Structure

All tests follow a standardized structure:

1. **Setup Phase**: Create output directories, locate test binaries
2. **Parser Creation**: Initialize argument parser with `get_parser()`
3. **Engine Creation**: Instantiate `VersionTrackingDiff` or other engine
4. **Project Setup**: Call `setup_project()` to import binaries
5. **Analysis Phase**: Run `analyze_project()` if needed
6. **Diff Execution**: Execute `diff_bins()` to generate results
7. **Validation Phase**: Assert expected function counts and specific results

Sources: [tests/test_import.py:13](), [tests/test_ghidra_zip_format_import.py:13](), [tests/test_apple.py:11](), [tests/test_custom_base_address.py:15](), [tests/test_custom_program_options.py:12]()

## Test Data Management

The test suite relies on a structured test data directory managed through the `shared_datadir` pytest fixture. This ensures consistent test data across all test categories.

### Test Data Structure

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `bins/` | Binary files | Raw executables, GZF files |
| `symbols/` | Symbol files | PDB files, debug symbols |
| `prog_options/` | Configuration files | JSON program options |

Sources: [tests/test_import.py:9-10](), [tests/test_custom_program_options.py:9]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest-devcontainer-repo-all.yml](.github/workflows/pytest-devcontainer-repo-all.yml)
- [.github/workflows/pytest-devcontainer.yml](.github/workflows/pytest-devcontainer.yml)
- [.github/workflows/pytest-docker.yml](.github/workflows/pytest-docker.yml)
- [tests/init_pyghidra.py](tests/init_pyghidra.py)

</details>



This document explains the GitHub Actions CI/CD pipeline that automatically tests ghidriff across multiple environments and Ghidra versions. The workflows ensure compatibility and reliability by running comprehensive test suites in containerized environments that mirror production deployments.

For information about the test categories and structure, see [Test Categories](#6.1). For package distribution workflows, see [PyPI Testing Pipeline](#6.3).

## Workflow Architecture Overview

The ghidriff project implements a multi-tiered CI/CD strategy using GitHub Actions to validate code changes across different Ghidra and Python version combinations.

### CI/CD Workflow Structure

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
        SCHEDULE["Scheduled Runs<br/>cron: 30 5,15 * * *"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Core Workflows"
        REPO_ALL["pytest-devcontainer-repo-all.yml<br/>Matrix Testing"]
        REPO_SINGLE["pytest-devcontainer.yml<br/>Single Version"]
        DOCKER["pytest-docker.yml<br/>Direct Docker"]
    end
    
    subgraph "Test Execution Environment"
        DEVCONTAINER["devcontainers/ci@v0.3<br/>Action"]
        DOCKER_DIRECT["Container Runtime<br/>ghcr.io/clearbluejar/ghidra-python"]
        MATRIX["Matrix Strategy<br/>Multiple Images"]
    end
    
    subgraph "Test Pipeline Steps"
        VENV["Python Virtual Environment<br/>Creation"]
        INSTALL["Package Installation<br/>pip install -e .[testing]"]
        INIT["PyGhidra Initialization<br/>tests/init_pyghidra.py"]
        DATA["Test Data Download<br/>ghidriff-test-data"]
        PYTEST["Test Execution<br/>pytest -rA -n auto"]
    end
    
    PUSH --> REPO_ALL
    PR --> REPO_ALL
    SCHEDULE --> REPO_ALL
    MANUAL --> REPO_ALL
    
    PUSH --> REPO_SINGLE
    PR --> REPO_SINGLE
    
    MANUAL --> DOCKER
    
    REPO_ALL --> DEVCONTAINER
    REPO_SINGLE --> DEVCONTAINER
    DOCKER --> DOCKER_DIRECT
    
    DEVCONTAINER --> MATRIX
    DOCKER_DIRECT --> MATRIX
    
    MATRIX --> VENV
    VENV --> INSTALL
    INSTALL --> INIT
    INIT --> DATA
    DATA --> PYTEST
```

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:1-65](), [.github/workflows/pytest-devcontainer.yml:1-42](), [.github/workflows/pytest-docker.yml:1-68]()

## Matrix Testing Strategy

The primary testing workflow implements a matrix strategy to validate ghidriff against multiple Ghidra and Python version combinations.

### Version Matrix Configuration

| Workflow | Image Versions | Python Versions | Ghidra Versions |
|----------|----------------|-----------------|-----------------|
| `pytest-devcontainer-repo-all.yml` | `latest`, `11.3.2ghidra3.12python-bookworm`, `11.3.1ghidra3.11python-bookworm`, `11.3ghidra3.10python-bookworm` | 3.10, 3.11, 3.12 | 11.3, 11.3.1, 11.3.2 |
| `pytest-devcontainer.yml` | `latest` | Latest | Latest |
| `pytest-docker.yml` | Same as repo-all | 3.10, 3.11, 3.12 | 11.3, 11.3.1, 11.3.2 |

The matrix configuration ensures backward compatibility while testing against the latest Ghidra releases:

```mermaid
graph LR
    subgraph "Matrix Dimensions"
        GHIDRA_VER["Ghidra Versions<br/>11.3, 11.3.1, 11.3.2"]
        PYTHON_VER["Python Versions<br/>3.10, 3.11, 3.12"]
        OS_BASE["OS Base<br/>bookworm"]
    end
    
    subgraph "Generated Images"
        IMG1["11.3ghidra3.10python-bookworm"]
        IMG2["11.3.1ghidra3.11python-bookworm"]
        IMG3["11.3.2ghidra3.12python-bookworm"]
        LATEST["latest<br/>(current stable)"]
    end
    
    subgraph "Test Execution"
        FAIL_FAST["fail-fast: false<br/>Continue on Failure"]
        PARALLEL["Parallel Execution<br/>Ubuntu Runners"]
    end
    
    GHIDRA_VER --> IMG1
    PYTHON_VER --> IMG1
    OS_BASE --> IMG1
    
    GHIDRA_VER --> IMG2
    PYTHON_VER --> IMG2
    OS_BASE --> IMG2
    
    GHIDRA_VER --> IMG3
    PYTHON_VER --> IMG3
    OS_BASE --> IMG3
    
    IMG1 --> FAIL_FAST
    IMG2 --> FAIL_FAST
    IMG3 --> FAIL_FAST
    LATEST --> FAIL_FAST
    
    FAIL_FAST --> PARALLEL
```

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:22-33](), [.github/workflows/pytest-docker.yml:21-31]()

## Devcontainer vs Docker Execution Models

The CI/CD pipeline implements two distinct execution models for running tests in containerized environments.

### Devcontainer Execution Model

The devcontainer workflows use the `devcontainers/ci@v0.3` action to execute tests within development containers:

```mermaid
graph TB
    subgraph "Devcontainer Workflow"
        CHECKOUT["actions/checkout@v3<br/>Repository Checkout"]
        OVERWRITE["Overwrite devcontainer.json<br/>Workflow-Specific Config"]
        DEVCI["devcontainers/ci@v0.3<br/>Container Execution"]
    end
    
    subgraph "Container Configuration"
        BASE_IMAGE["imageName:<br/>ghcr.io/clearbluejar/ghidra-python"]
        CACHE_FROM["cacheFrom:<br/>ghcr.io/clearbluejar/ghidra-python"]
        IMAGE_TAG["imageTag:<br/>DC_IMAGE_TAG Environment Variable"]
        PUSH_NEVER["push: never<br/>No Registry Push"]
    end
    
    subgraph "Runtime Commands"
        ENV_CHECK["env<br/>Environment Inspection"]
        INCLUDES["ls /usr/local/include/<br/>System Libraries Check"]
        PIP_UPGRADE["pip install --upgrade pip"]
        VENV_CREATE["python -m venv env<br/>Virtual Environment"]
        VENV_ACTIVATE["source env/bin/activate"]
        PKG_INSTALL["pip install -e .[testing]<br/>Editable Install"]
        PYGHIDRA_INIT["python tests/init_pyghidra.py<br/>Plugin Installation"]
        DATA_CLONE["git clone ghidriff-test-data<br/>Test Data Setup"]
        PYTEST_RUN["pytest -rA -n auto<br/>Parallel Test Execution"]
    end
    
    CHECKOUT --> OVERWRITE
    OVERWRITE --> DEVCI
    
    DEVCI --> BASE_IMAGE
    BASE_IMAGE --> CACHE_FROM
    CACHE_FROM --> IMAGE_TAG
    IMAGE_TAG --> PUSH_NEVER
    
    PUSH_NEVER --> ENV_CHECK
    ENV_CHECK --> INCLUDES
    INCLUDES --> PIP_UPGRADE
    PIP_UPGRADE --> VENV_CREATE
    VENV_CREATE --> VENV_ACTIVATE
    VENV_ACTIVATE --> PKG_INSTALL
    PKG_INSTALL --> PYGHIDRA_INIT
    PYGHIDRA_INIT --> DATA_CLONE
    DATA_CLONE --> PYTEST_RUN
```

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:35-65](), [.github/workflows/pytest-devcontainer.yml:22-42]()

### Docker Container Execution Model

The direct Docker workflow runs tests within pre-built container images without the devcontainer abstraction layer:

```mermaid
graph TB
    subgraph "Docker Workflow Configuration"
        CONTAINER_SPEC["Container Specification<br/>image: ghcr.io/clearbluejar/ghidra-python"]
        ENV_VARS["Environment Variables<br/>GHIDRA_INSTALL_DIR: /ghidra"]
        MATRIX_IMAGE["Matrix Image Tag<br/>${{ matrix.image }}"]
    end
    
    subgraph "Container Setup Steps"
        CHECKOUT_PATH["actions/checkout@v3<br/>path: ghidriff"]
        HOME_SYMLINK["ln -s /root $HOME<br/>Home Directory Symlink"]
        WORK_DIR["cd ghidriff<br/>Working Directory"]
    end
    
    subgraph "Test Execution Pipeline"
        ENV_INSPECT["env<br/>Environment Variables"]
        ROOT_INSPECT["ls -R ~/./<br/>Home Directory Structure"]
        PIP_UPGRADE["pip install --upgrade pip"]
        PKG_INSTALL["pip install .[testing]<br/>Package Installation"]
        ROOT_CHECK["ls -R /root<br/>Installation Verification"]
        PYGHIDRA_INIT["python tests/init_pyghidra.py<br/>PyGhidra Plugin Setup"]
        DATA_SETUP["git clone ghidriff-test-data<br/>Test Data Repository"]
        PYTEST_VERBOSE["pytest -rAv<br/>Verbose Test Execution"]
    end
    
    CONTAINER_SPEC --> ENV_VARS
    ENV_VARS --> MATRIX_IMAGE
    
    MATRIX_IMAGE --> CHECKOUT_PATH
    CHECKOUT_PATH --> HOME_SYMLINK
    HOME_SYMLINK --> WORK_DIR
    
    WORK_DIR --> ENV_INSPECT
    ENV_INSPECT --> ROOT_INSPECT
    ROOT_INSPECT --> PIP_UPGRADE
    PIP_UPGRADE --> PKG_INSTALL
    PKG_INSTALL --> ROOT_CHECK
    ROOT_CHECK --> PYGHIDRA_INIT
    PYGHIDRA_INIT --> DATA_SETUP
    DATA_SETUP --> PYTEST_VERBOSE
```

Sources: [.github/workflows/pytest-docker.yml:32-68]()

## Test Data Management and Initialization

The CI/CD workflows implement a standardized approach to test data management and PyGhidra initialization.

### PyGhidra Plugin Initialization

All workflows execute the `tests/init_pyghidra.py` script to ensure PyGhidra plugins are properly installed:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `tests/init_pyghidra.py` | Plugin installation verification | `pyghidra.start()` with exception handling |
| Plugin directory | Ghidra plugin storage | Created during `pyghidra.start()` |
| JVM initialization | Java Virtual Machine setup | Handled by PyGhidra bridge |

The initialization process ensures that Ghidra's Java environment is properly configured before test execution begins.

### Test Data Repository Integration

The workflows automatically clone the external test data repository when needed:

```bash
if [ ! -d "tests/data" ]; then 
    git clone https://github.com/clearbluejar/ghidriff-test-data.git tests/data; 
fi
```

This conditional cloning approach ensures test data availability while avoiding unnecessary network operations in cached environments.

Sources: [tests/init_pyghidra.py:1-8](), [.github/workflows/pytest-devcontainer-repo-all.yml:64-65](), [.github/workflows/pytest-devcontainer.yml:41-42](), [.github/workflows/pytest-docker.yml:65-66]()

## Workflow Trigger Configuration

The CI/CD system implements multiple trigger mechanisms to ensure comprehensive testing coverage across different development scenarios.

### Trigger Event Matrix

| Workflow | Push to main | Pull Request | Scheduled | Manual Dispatch | Path Filters |
|----------|--------------|--------------|-----------|-----------------|--------------|
| `pytest-devcontainer-repo-all.yml` | ✓ | ✓ | ✓ (cron: 30 5,15 * * *) | ✓ | `ghidriff/**`, `tests/**`, workflow file |
| `pytest-devcontainer.yml` | ✓ | ✓ | ✗ | ✓ | `ghidriff/**`, `tests/**`, workflow file |
| `pytest-docker.yml` | ✗ (disabled) | ✗ (disabled) | ✗ | ✓ | N/A |

The scheduled execution runs twice daily (5:30 and 15:30 UTC) to catch issues that may arise from external dependencies or time-sensitive behaviors.

Path filters ensure workflows only execute when relevant code changes, optimizing CI/CD resource usage and reducing unnecessary test runs.

Sources: [.github/workflows/pytest-devcontainer-repo-all.yml:6-18](), [.github/workflows/pytest-devcontainer.yml:6-15](), [.github/workflows/pytest-docker.yml:6-15]()

---

# Page: PyPI Testing Pipeline

# PyPI Testing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest-devcontainer-pypi.yml](.github/workflows/pytest-devcontainer-pypi.yml)

</details>



This document covers the specialized GitHub Actions workflow that validates the published PyPI package of ghidriff against multiple Ghidra and Python version combinations. This pipeline ensures that the distributed package works correctly across different environments after publication.

For information about general CI/CD workflows and source code testing, see [CI/CD Workflows](#6.2). For details about other test categories, see [Test Categories](#6.1).

## Workflow Overview

The PyPI testing pipeline is implemented as a dedicated GitHub Actions workflow that differs from standard CI/CD testing by installing and testing the published `ghidriff` package from PyPI rather than testing the source code directly.

### Workflow Structure

```mermaid
flowchart TD
    trigger[Workflow Triggers]
    matrix[Matrix Strategy]
    install[PyPI Installation]
    test[Test Execution]
    
    trigger --> matrix
    matrix --> install
    install --> test
    
    subgraph "Trigger Events"
        push["Push to main<br/>(workflow changes only)"]
        schedule["Scheduled Runs<br/>(5:30, 15:30 UTC)"]
        manual["Manual Dispatch"]
    end
    
    subgraph "Matrix Dimensions"
        latest["latest"]
        v1132["11.3.2ghidra3.12python-bookworm"]
        v1131["11.3.1ghidra3.11python-bookworm"]
        v113["11.3ghidra3.10python-bookworm"]
    end
    
    subgraph "Package Validation"
        pip_install["pip install ghidriff[testing]"]
        plugin_init["python tests/init_pyghidra.py"]
        data_clone["git clone ghidriff-test-data"]
        pytest_run["pytest -rA -n auto"]
    end
    
    trigger --> push
    trigger --> schedule
    trigger --> manual
    
    matrix --> latest
    matrix --> v1132
    matrix --> v1131
    matrix --> v113
    
    install --> pip_install
    pip_install --> plugin_init
    plugin_init --> data_clone
    data_clone --> pytest_run
```

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:1-62]()

## Matrix Testing Strategy

The workflow employs a matrix strategy to test across different combinations of Ghidra and Python versions using pre-built Docker images from the `ghcr.io/clearbluejar/ghidra-python` registry.

### Image Matrix Configuration

| Image Tag | Ghidra Version | Python Version | Base OS |
|-----------|----------------|----------------|---------|
| `latest` | Current latest | Current latest | bookworm |
| `11.3.2ghidra3.12python-bookworm` | 11.3.2 | 3.12 | bookworm |
| `11.3.1ghidra3.11python-bookworm` | 11.3.1 | 3.11 | bookworm |
| `11.3ghidra3.10python-bookworm` | 11.3 | 3.10 | bookworm |

The matrix configuration uses `fail-fast: false` to ensure all combinations are tested even if some fail.

```mermaid
flowchart LR
    subgraph "Matrix Execution"
        job1["Job 1<br/>latest"]
        job2["Job 2<br/>11.3.2ghidra3.12python"]
        job3["Job 3<br/>11.3.1ghidra3.11python"]
        job4["Job 4<br/>11.3ghidra3.10python"]
    end
    
    subgraph "Docker Registry"
        ghcr["ghcr.io/clearbluejar/<br/>ghidra-python"]
    end
    
    subgraph "PyPI Registry"
        pypi["PyPI<br/>ghidriff package"]
    end
    
    ghcr --> job1
    ghcr --> job2
    ghcr --> job3
    ghcr --> job4
    
    pypi --> job1
    pypi --> job2
    pypi --> job3
    pypi --> job4
```

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:19-29]()

## PyPI Package Validation Process

The pipeline validates the published PyPI package through a multi-step process that mirrors real-world installation scenarios.

### Installation and Setup Process

The workflow follows these steps within each matrix job:

1. **Environment Setup**: Creates a Python virtual environment
2. **PyPI Installation**: Installs `ghidriff[testing]` from PyPI
3. **Plugin Initialize**: Runs `tests/init_pyghidra.py` to configure PyGhidra
4. **Test Data**: Clones the external test data repository
5. **Test Execution**: Runs the full pytest suite with parallel execution

```mermaid
sequenceDiagram
    participant "GitHub Actions" as GHA
    participant "DevContainer" as DC
    participant "PyPI" as PyPI
    participant "Test Data Repo" as TDR
    participant "pytest" as PT
    
    GHA->>DC: Start devcontainer with matrix image
    DC->>DC: python -m venv env
    DC->>DC: source env/bin/activate
    DC->>PyPI: pip install "ghidriff[testing]"
    PyPI-->>DC: Package installed
    DC->>DC: python tests/init_pyghidra.py
    DC->>TDR: git clone ghidriff-test-data.git
    TDR-->>DC: Test data downloaded
    DC->>PT: pytest -rA -n auto
    PT-->>GHA: Test results
```

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:48-62]()

## Test Environment Configuration

The workflow uses a specialized devcontainer configuration that supports dynamic image selection through environment variables.

### DevContainer Override

The workflow overwrites the default devcontainer configuration with a workflow-specific version:

```bash
cp .github/workflows/devcontainer.json .devcontainer/devcontainer.json
```

The `DC_IMAGE_TAG` environment variable controls which Docker image is used for testing, allowing the matrix strategy to test against different Ghidra/Python combinations.

### Virtual Environment Isolation

Each test run uses a dedicated Python virtual environment to ensure clean package installation:

- Creates fresh virtual environment with `python -m venv env`
- Activates environment with `source env/bin/activate`
- Installs package from PyPI with all testing dependencies
- Runs tests in isolated environment

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:32-46]()

## Scheduling and Triggers

The workflow is configured with multiple trigger mechanisms to ensure comprehensive package validation.

### Trigger Configuration

| Trigger Type | Configuration | Purpose |
|--------------|---------------|---------|
| **Push** | `branches: ["main"]`, `paths: [workflow file]` | Tests when workflow itself changes |
| **Schedule** | `cron: '30 5,15 * * *'` | Twice-daily validation runs |
| **Manual** | `workflow_dispatch` | On-demand testing |

The scheduled runs occur at 5:30 and 15:30 UTC daily, providing regular validation that the PyPI package remains compatible with the supported environment matrix.

### Path-Based Triggering

The push trigger is specifically configured to only run when the workflow file itself changes, preventing unnecessary runs on every commit to main:

```yaml
paths:
  - '.github/workflows/pytest-devcontainer-pypi.yml'
```

This targeted approach ensures the pipeline runs when its configuration changes while relying on the schedule for regular validation.

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:6-14]()

## Integration with DevContainers CI

The workflow leverages the `devcontainers/ci@v0.3` action to provide consistent containerized testing environments. Key configuration parameters include:

- **Image Name**: `ghcr.io/clearbluejar/ghidra-python`
- **Cache Strategy**: Uses `cacheFrom` for faster builds
- **Push Policy**: Set to `never` since this is testing-only
- **Run Command**: Executes the complete package validation sequence

The devcontainer approach ensures that PyPI package testing occurs in the same environment that developers use, maintaining consistency between development and validation environments.

Sources: [.github/workflows/pytest-devcontainer-pypi.yml:40-62]()

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-python-package.yml](.github/workflows/lint-python-package.yml)

</details>



This document covers the code quality tools, linting configuration, and automated quality checks integrated into the ghidriff development workflow. It focuses on the static analysis tools, formatting standards, and CI/CD enforcement mechanisms that maintain code consistency and quality.

For information about the broader testing framework, see [Testing Framework](#6). For CI/CD workflows beyond quality checks, see [CI/CD Workflows](#6.2).

## Overview

The ghidriff project implements comprehensive code quality controls through automated linting, formatting, and static analysis tools. These quality checks are enforced through GitHub Actions workflows and integrated into the development process to ensure consistent code style and catch potential issues early.

## Code Quality Workflow

The primary quality enforcement mechanism is the `lint-python-package.yml` GitHub Actions workflow, which runs on every push to main and pull request.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Environment Setup"
        UBUNTU["ubuntu-latest"]
        PYTHON["Python 3.11"]
        DEPS["Dependencies Installation"]
    end
    
    subgraph "Quality Tools"
        FLAKE8["flake8 Linting"]
        AUTOPEP8["autopep8 Formatting"]
        PYTEST["pytest Installation"]
    end
    
    subgraph "Quality Gates"
        SYNTAX["Syntax Error Check"]
        STYLE["Style Guide Enforcement"]
        FORMAT["Format Verification"]
    end
    
    PUSH --> UBUNTU
    PR --> UBUNTU
    MANUAL --> UBUNTU
    
    UBUNTU --> PYTHON
    PYTHON --> DEPS
    DEPS --> FLAKE8
    DEPS --> AUTOPEP8
    DEPS --> PYTEST
    
    FLAKE8 --> SYNTAX
    FLAKE8 --> STYLE
    AUTOPEP8 --> FORMAT
```

Sources: [.github/workflows/lint-python-package.yml:1-45]()

## Linting Configuration

The project uses `flake8` as the primary linting tool with a two-stage approach for different severity levels of issues.

### Critical Error Detection

The first stage catches critical syntax errors and undefined names that would prevent code execution:

| Error Code | Description |
|------------|-------------|
| E9 | Runtime errors (syntax errors, indentation errors) |
| F63 | Invalid syntax in type comments |
| F7 | Syntax errors in f-strings |
| F82 | Undefined name in `__all__` |

These errors cause immediate build failure and must be fixed before merging.

### Style Guide Enforcement

The second stage enforces coding standards with more lenient treatment:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `max-complexity` | 10 | Limit cyclomatic complexity |
| `max-line-length` | 130 | Line length limit |
| `exit-zero` | true | Treat style violations as warnings |

### Ignored Warnings

The following warnings are explicitly ignored to accommodate common Python patterns:

| Code | Description | Rationale |
|------|-------------|-----------|
| F405 | `from module import *` may be undefined | Common in Ghidra scripts |
| F401 | Module imported but unused | Import organization flexibility |
| F403 | Unable to detect undefined names from `import *` | Ghidra API usage patterns |

```mermaid
graph TB
    subgraph "flake8 Configuration"
        STAGE1["Stage 1: Critical Errors"]
        STAGE2["Stage 2: Style Guide"]
        IGNORED["Ignored Warnings"]
    end
    
    subgraph "Error Categories"
        SYNTAX_ERR["E9: Syntax Errors"]
        FSTRING_ERR["F7: F-string Errors"]
        UNDEF_ERR["F82: Undefined Names"]
        TYPE_ERR["F63: Type Comment Errors"]
    end
    
    subgraph "Style Rules"
        COMPLEXITY["max-complexity: 10"]
        LINELEN["max-line-length: 130"]
        EXITMODE["exit-zero: warnings"]
    end
    
    subgraph "Ignored Patterns"
        STAR_IMPORT["F405: Star Imports"]
        UNUSED_IMPORT["F401: Unused Imports"]
        STAR_UNDEF["F403: Star Import Undefined"]
    end
    
    STAGE1 --> SYNTAX_ERR
    STAGE1 --> FSTRING_ERR
    STAGE1 --> UNDEF_ERR
    STAGE1 --> TYPE_ERR
    
    STAGE2 --> COMPLEXITY
    STAGE2 --> LINELEN
    STAGE2 --> EXITMODE
    
    IGNORED --> STAR_IMPORT
    IGNORED --> UNUSED_IMPORT
    IGNORED --> STAR_UNDEF
```

Sources: [.github/workflows/lint-python-package.yml:36-41]()

## Code Formatting

The project uses `autopep8` for automated code formatting verification. The tool runs in diff mode to show formatting inconsistencies without modifying files.

### Autopep8 Configuration

The autopep8 tool is configured with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-r` | Recursive | Process all Python files in subdirectories |
| `-d` | Diff mode | Show differences without modifying files |
| `.` | Current directory | Process entire codebase |

The formatting check ensures consistent code style across the project by identifying deviations from PEP 8 standards.

Sources: [.github/workflows/lint-python-package.yml:42-45]()

## Dependency Management

The quality workflow installs a minimal set of dependencies required for linting and formatting:

```mermaid
graph LR
    subgraph "Core Dependencies"
        PIP["pip (upgraded)"]
        AUTOPEP8["autopep8"]
        FLAKE8["flake8"]
        PYTEST["pytest"]
    end
    
    subgraph "Optional Dependencies"
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "Package Installation"
        EDITABLE["pip install -e ."]
    end
    
    PIP --> AUTOPEP8
    PIP --> FLAKE8
    PIP --> PYTEST
    PIP --> REQUIREMENTS
    
    REQUIREMENTS --> EDITABLE
    AUTOPEP8 --> EDITABLE
    FLAKE8 --> EDITABLE
    PYTEST --> EDITABLE
```

The workflow installs the package in editable mode (`-e .`) to ensure import statements work correctly during linting.

Sources: [.github/workflows/lint-python-package.yml:28-35]()

## Quality Gate Enforcement

The quality checks serve as gates in the development process:

### Build Failure Conditions

1. **Critical Errors**: Syntax errors, undefined names, and f-string issues cause immediate build failure
2. **Import Errors**: Issues with module imports that prevent code execution

### Warning Conditions

1. **Complexity Violations**: Functions exceeding cyclomatic complexity of 10
2. **Line Length**: Lines exceeding 130 characters
3. **Style Deviations**: Other PEP 8 violations

### Integration Points

The linting workflow integrates with:
- Pull request checks (required for merging)
- Main branch protection
- Development environment setup
- Local development workflow

Sources: [.github/workflows/lint-python-package.yml:6-11]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-publish.yaml](.github/workflows/docker-build-publish.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers how ghidriff is packaged, distributed, and deployed to end users. It explains the Docker containerization process, automated publishing workflows, and the multi-platform distribution strategy that makes ghidriff accessible through both PyPI and GitHub Container Registry.

For information about the development environment setup, see [Development Environment](#5). For details about the testing infrastructure that validates releases, see [Testing Framework](#6).

## Distribution Channels

ghidriff is distributed through two primary channels: PyPI for Python package installation and GitHub Container Registry (GHCR) for containerized deployments.

### PyPI Distribution

The core ghidriff package is published to PyPI as `ghidriff`, allowing users to install it via pip. The Docker build process relies on this PyPI distribution as the source of truth for version information and package installation.

### Container Distribution

Docker images are built and published to `ghcr.io/clearbluejar/ghidriff`, providing a complete runtime environment with Ghidra, Python, and ghidriff pre-configured.

**Distribution Architecture**

```mermaid
graph TB
    subgraph "Source"
        PYPI["PyPI Package<br/>ghidriff"]
        BASE["Base Image<br/>ghcr.io/clearbluejar/ghidra-python"]
    end
    
    subgraph "Build Process"
        DOCKER_BUILD["Docker Build<br/>Dockerfile"]
        VERSION_CHECK["Version Detection<br/>get-ver job"]
    end
    
    subgraph "Registry"
        GHCR["GitHub Container Registry<br/>ghcr.io/clearbluejar/ghidriff"]
        TAGS["Image Tags<br/>latest, version"]
    end
    
    subgraph "Platforms"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
    end
    
    PYPI --> VERSION_CHECK
    BASE --> DOCKER_BUILD
    VERSION_CHECK --> DOCKER_BUILD
    DOCKER_BUILD --> GHCR
    GHCR --> TAGS
    TAGS --> AMD64
    TAGS --> ARM64
```

Sources: [.github/workflows/docker-build-publish.yaml:1-116](), [Dockerfile:1-18]()

## Docker Image Architecture

The ghidriff Docker image is built on top of the `ghidra-python` base image, which provides a complete Ghidra installation with Python integration.

### Image Layers

The Docker image consists of several key layers:

| Layer | Purpose | Source |
|-------|---------|--------|
| Base OS | Debian Bookworm | `ghcr.io/clearbluejar/ghidra-python` |
| Ghidra | Reverse engineering platform | `ghcr.io/clearbluejar/ghidra-python` |
| Python | Python 3.12 runtime | `ghcr.io/clearbluejar/ghidra-python` |
| ghidriff | Binary diffing tool | PyPI package |

### Container Configuration

The container is configured with specific environment variables and file system layout:

- `GHIDRA_INSTALL_DIR=/ghidra` - Points to Ghidra installation
- Working directory: `/home/vscode/`
- User: `vscode` (non-root)
- Entrypoint: `/home/vscode/.local/bin/ghidriff`

**Docker Image Structure**

```mermaid
graph TD
    subgraph "ghidriff Container"
        ENTRYPOINT["/home/vscode/.local/bin/ghidriff<br/>Container Entry Point"]
        SYMLINK["/ghidriffs -> /home/vscode/<br/>Volume Mount Support"]
        WORKDIR["/home/vscode/<br/>Working Directory"]
    end
    
    subgraph "Base Image ghidra-python"
        GHIDRA_DIR["/ghidra<br/>GHIDRA_INSTALL_DIR"]
        PYTHON_ENV["Python 3.12<br/>vscode user"]
        DEBIAN["Debian Bookworm<br/>Base OS"]
    end
    
    subgraph "Installed Package"
        PIP_INSTALL["pip install ghidriff<br/>Latest from PyPI"]
        LOCAL_BIN[".local/bin/ghidriff<br/>Executable"]
    end
    
    DEBIAN --> PYTHON_ENV
    PYTHON_ENV --> GHIDRA_DIR
    GHIDRA_DIR --> PIP_INSTALL
    PIP_INSTALL --> LOCAL_BIN
    LOCAL_BIN --> ENTRYPOINT
    WORKDIR --> SYMLINK
```

Sources: [Dockerfile:2-16]()

## Automated Deployment Pipeline

The deployment process is fully automated through GitHub Actions, triggered weekly and on-demand to ensure the Docker image stays current with PyPI releases.

### Pipeline Stages

The deployment pipeline consists of several coordinated jobs:

1. **Version Detection** - Determines the latest ghidriff version from PyPI
2. **Multi-platform Build** - Creates images for AMD64 and ARM64 architectures  
3. **Registry Push** - Publishes images to GitHub Container Registry
4. **Image Signing** - Signs images with cosign for security verification

### Version Synchronization

The pipeline automatically synchronizes Docker image versions with PyPI releases:

```bash
VERSION=`python -m pip install --upgrade ghidriff== 2>&1 | grep "from versions:" | sed "s/^.*from versions: \(.*\))/\1/" | awk -F ", " '{print $NF}'`
```

This ensures Docker images always reflect the latest published package version.

**Deployment Workflow**

```mermaid
graph TB
    subgraph "Triggers"
        SCHEDULE["Weekly Cron<br/>31 19 * * 0"]
        MANUAL["Manual Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "Version Detection Job"
        GET_VER["get-ver<br/>ubuntu-latest"]
        PIP_CHECK["pip install ghidriff==<br/>Parse Error Output"]
        VERSION_OUT["version output<br/>Job Output"]
    end
    
    subgraph "Build Job"
        BUILD_SETUP["Build Setup<br/>ubuntu-latest"]
        CHECKOUT["Checkout Code<br/>actions/checkout@v3"]
        COSIGN["Install cosign<br/>sigstore/cosign-installer"]
        BUILDX["Setup Docker Buildx<br/>Multi-platform Support"]
        LOGIN["Registry Login<br/>GITHUB_TOKEN"]
    end
    
    subgraph "Docker Operations"
        METADATA["Extract Metadata<br/>Tags and Labels"]
        BUILD_PUSH["Build and Push<br/>linux/amd64,linux/arm64"]
        SIGN["Sign Images<br/>cosign --yes"]
    end
    
    SCHEDULE --> GET_VER
    MANUAL --> GET_VER
    GET_VER --> PIP_CHECK 
    PIP_CHECK --> VERSION_OUT
    VERSION_OUT --> BUILD_SETUP
    BUILD_SETUP --> CHECKOUT
    CHECKOUT --> COSIGN
    COSIGN --> BUILDX
    BUILDX --> LOGIN
    LOGIN --> METADATA
    METADATA --> BUILD_PUSH
    BUILD_PUSH --> SIGN
```

Sources: [.github/workflows/docker-build-publish.yaml:11-115]()

## Multi-platform Support

The deployment system builds images for multiple CPU architectures to support diverse deployment environments.

### Supported Platforms

- **linux/amd64** - Standard x86-64 architecture for most cloud and desktop environments  
- **linux/arm64** - ARM64 architecture for Apple Silicon Macs and ARM-based cloud instances

### Build Configuration

Multi-platform builds are enabled through Docker Buildx:

```yaml
platforms: linux/amd64,linux/arm64
```

The build process uses GitHub Actions cache to optimize build times across platforms while maintaining separate image manifests for each architecture.

**Platform Build Matrix**

```mermaid
graph TB
    subgraph "Docker Buildx"
        BUILDX_SETUP["docker/setup-buildx-action<br/>Multi-platform Builder"]
        BUILD_CONTEXT["Build Context<br/>Repository Root"]
    end
    
    subgraph "Target Platforms"
        AMD64["linux/amd64<br/>x86-64 Architecture"]
        ARM64["linux/arm64<br/>ARM64 Architecture"]
    end
    
    subgraph "Registry Output"
        MANIFEST["Multi-arch Manifest<br/>Platform-specific Images"]
        LATEST_TAG["latest<br/>Multi-platform Tag"]
        VERSION_TAG["version<br/>Multi-platform Tag"]
    end
    
    BUILDX_SETUP --> BUILD_CONTEXT
    BUILD_CONTEXT --> AMD64
    BUILD_CONTEXT --> ARM64
    AMD64 --> MANIFEST
    ARM64 --> MANIFEST
    MANIFEST --> LATEST_TAG
    MANIFEST --> VERSION_TAG
```

Sources: [.github/workflows/docker-build-publish.yaml:64-100]()

## Security and Signing

The deployment pipeline implements security best practices through image signing and verification.

### Cosign Integration

Images are signed using cosign, a tool for signing and verifying container images:

- **Keyless Signing** - Uses ephemeral certificates from Sigstore Fulcio
- **Transparency Log** - Records signatures in public Rekor transparency log  
- **OIDC Authentication** - Leverages GitHub's OIDC token for identity verification

### Security Workflow

The signing process runs only for non-PR builds and uses GitHub's identity token for authentication:

```bash
echo "${TAGS}" | xargs -I {} cosign sign --yes {}@${DIGEST}
```

This ensures all published images have cryptographic signatures that can be verified by end users.

**Security Architecture**

```mermaid
graph TB
    subgraph "Identity Provider"
        GITHUB_OIDC["GitHub OIDC<br/>id-token: write"]
        FULCIO["Sigstore Fulcio<br/>Certificate Authority"]
    end
    
    subgraph "Signing Process"
        COSIGN_INSTALL["cosign v2.2.4<br/>Signing Tool"]
        EPHEMERAL_CERT["Ephemeral Certificate<br/>Short-lived Identity"]
        SIGN_IMAGES["Sign Published Images<br/>cosign sign --yes"]
    end
    
    subgraph "Transparency"
        REKOR["Public Rekor Log<br/>Transparency Record"]
        VERIFICATION["Image Verification<br/>cosign verify"]
    end
    
    GITHUB_OIDC --> FULCIO
    FULCIO --> EPHEMERAL_CERT
    EPHEMERAL_CERT --> COSIGN_INSTALL
    COSIGN_INSTALL --> SIGN_IMAGES
    SIGN_IMAGES --> REKOR
    REKOR --> VERIFICATION
```

Sources: [.github/workflows/docker-build-publish.yaml:52-115]()

## Container Usage Patterns

The Docker image supports flexible usage patterns through volume mounting and configuration options.

### Volume Mounting

The container supports absolute path mapping for output directories:

```bash
docker run --rm -it -v ${PWD}/ghidriffs:/ghidriffs ghidriff /bin/cat1 /bin/cat2
```

The symbolic link `/ghidriffs -> /home/vscode/` enables this pattern by mapping the container-internal path to the user's working directory.

### Entrypoint Configuration

The container entrypoint is configured to directly execute ghidriff commands:

- **Entrypoint**: `/home/vscode/.local/bin/ghidriff`
- **User Context**: `vscode` (non-root)
- **Working Directory**: `/home/vscode/`

This configuration allows users to run ghidriff commands directly by passing arguments to the container.

Sources: [Dockerfile:13-16]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-publish.yaml](.github/workflows/docker-build-publish.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers the Docker containerization system for ghidriff, including image structure, automated build pipeline, and deployment to GitHub Container Registry. The Docker images provide a ready-to-use environment with Ghidra, Python, and ghidriff pre-installed for immediate binary diffing capabilities.

For information about the development container setup, see [DevContainer Setup](#5.1). For details about the CI/CD testing workflows, see [CI/CD Workflows](#6.2).

## Image Architecture

The ghidriff Docker images are built on top of the `ghidra-python` base image, which provides a complete Ghidra installation with Python integration through PyGhidra. The image structure follows a layered approach for optimal size and caching.

### Docker Image Structure

```mermaid
graph TB
    BASE["ghcr.io/clearbluejar/ghidra-python:11.3.1ghidra3.12python-bookworm"]
    GHIDRA["Ghidra 11.3.1 Installation<br/>/ghidra"]
    PYTHON["Python 3.12 Runtime<br/>vscode user environment"]
    PIP["ghidriff PyPI Package<br/>Latest Release"]
    LINK["Symbolic Link<br/>/ghidriffs → /home/vscode/"]
    ENTRY["ENTRYPOINT<br/>/home/vscode/.local/bin/ghidriff"]
    
    BASE --> GHIDRA
    BASE --> PYTHON
    PYTHON --> PIP
    PIP --> LINK
    LINK --> ENTRY
```

The Dockerfile implements a minimal layer strategy where the base image provides Ghidra and Python, and only the ghidriff package installation is added as a new layer.

Sources: [Dockerfile:1-18]()

### Environment Configuration

The Docker image configures several key environment variables and filesystem mappings:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| `GHIDRA_INSTALL_DIR` | `/ghidra` | Points to Ghidra installation directory |
| Working Directory | `/home/vscode/` | User workspace for analysis projects |
| User Context | `vscode` | Non-root user for security |
| Symbolic Link | `/ghidriffs` → `/home/vscode/` | Supports absolute path mounting |
| Entry Point | `/home/vscode/.local/bin/ghidriff` | Direct command execution |

Sources: [Dockerfile:4-16]()

## Automated Build Pipeline

The Docker image build and publication process is fully automated through GitHub Actions, ensuring consistent releases that match PyPI package versions.

### Build Workflow Architecture

```mermaid
flowchart TD
    TRIGGER["Workflow Triggers<br/>Schedule: Weekly Sunday<br/>Manual: workflow_dispatch"]
    GETVER["get-ver Job<br/>Query Latest PyPI Version"]
    BUILD["build Job<br/>Multi-platform Build"]
    
    subgraph "Version Detection"
        PYPI["PyPI API Query<br/>pip install ghidriff=="]
        PARSE["Version Parsing<br/>sed + awk extraction"]
        OUTPUT["Job Output<br/>version variable"]
    end
    
    subgraph "Image Build Process"
        CHECKOUT["Repository Checkout<br/>actions/checkout@v3"]
        COSIGN["Cosign Installation<br/>Image Signing Tool"]
        BUILDX["Docker Buildx Setup<br/>Multi-platform Support"]
        REGISTRY["GHCR Login<br/>GitHub Container Registry"]
    end
    
    subgraph "Publishing"
        METADATA["Docker Metadata<br/>Tags: latest + version"]
        BUILDPUSH["Build and Push<br/>linux/amd64, linux/arm64"]
        SIGN["Image Signing<br/>Cosign + Fulcio"]
    end
    
    TRIGGER --> GETVER
    GETVER --> PYPI
    PYPI --> PARSE
    PARSE --> OUTPUT
    OUTPUT --> BUILD
    
    BUILD --> CHECKOUT
    CHECKOUT --> COSIGN
    COSIGN --> BUILDX
    BUILDX --> REGISTRY
    REGISTRY --> METADATA
    METADATA --> BUILDPUSH
    BUILDPUSH --> SIGN
```

The workflow implements a two-job architecture where version detection is separated from the build process, allowing for precise version matching between PyPI releases and Docker image tags.

Sources: [.github/workflows/docker-build-publish.yaml:1-116]()

### Version Synchronization

The build pipeline automatically synchronizes Docker image versions with PyPI releases using a shell command that queries the pip package index:

```bash
VERSION=`python -m pip install --upgrade ghidriff== 2>&1 | grep "from versions:" | sed "s/^.*from versions: \(.*\))/\1/" | awk -F ", " '{print $NF}'`
```

This approach ensures that Docker images are always tagged with the exact version available on PyPI, maintaining consistency across distribution channels.

Sources: [.github/workflows/docker-build-publish.yaml:33]()

### Multi-platform Support

The build process generates images for multiple CPU architectures using Docker Buildx:

| Platform | Architecture | Support Level |
|----------|-------------|---------------|
| `linux/amd64` | x86_64 | Primary platform |
| `linux/arm64` | ARM64/AArch64 | Apple Silicon, ARM servers |

The multi-platform build is achieved through the `platforms` configuration in the build step, enabling deployment across diverse hardware environments.

Sources: [.github/workflows/docker-build-publish.yaml:100]()

## Security and Signing

The Docker images implement cryptographic signing using Cosign and the Sigstore ecosystem for supply chain security.

### Image Signing Process

```mermaid
sequenceDiagram
    participant Workflow as "GitHub Workflow"
    participant Buildx as "Docker Buildx"
    participant GHCR as "GitHub Container Registry"
    participant Cosign as "Cosign Tool"
    participant Fulcio as "Fulcio CA"
    participant Rekor as "Rekor Transparency Log"
    
    Workflow->>Buildx: Build multi-platform image
    Buildx->>GHCR: Push image with digest
    GHCR-->>Workflow: Return image digest
    Workflow->>Cosign: Sign image with digest
    Cosign->>Fulcio: Request ephemeral certificate
    Fulcio-->>Cosign: Issue certificate
    Cosign->>Rekor: Submit signature to transparency log
    Cosign->>GHCR: Attach signature to image
```

The signing process uses GitHub's OIDC token to authenticate with Fulcio, creating an ephemeral certificate that signs the image digest. This provides cryptographic proof of the image's authenticity and build provenance.

Sources: [.github/workflows/docker-build-publish.yaml:107-115]()

## Usage Patterns

The Docker images support multiple usage patterns for different deployment scenarios and user preferences.

### Direct Command Execution

The image's `ENTRYPOINT` configuration allows direct execution of ghidriff commands:

```bash
docker run --rm -it ghcr.io/clearbluejar/ghidriff:latest /path/to/old /path/to/new
```

### Volume Mounting for Analysis

The symbolic link configuration enables absolute path mounting for persistent analysis workflows:

```bash
docker run --rm -it -v ${PWD}/ghidriffs:/ghidriffs ghcr.io/clearbluejar/ghidriff:latest /bin/cat1 /bin/cat2
```

This pattern allows users to maintain analysis results outside the container while using absolute paths within ghidriff commands.

Sources: [Dockerfile:13-16]()

### Container Registry Location

The images are published to GitHub Container Registry (GHCR) under the repository namespace:

| Registry | Repository | Tag Format |
|----------|------------|------------|
| `ghcr.io` | `clearbluejar/ghidriff` | `latest`, `<version>` |

The `latest` tag always points to the most recent PyPI release, while specific version tags provide reproducible builds for CI/CD pipelines and production deployments.

Sources: [.github/workflows/docker-build-publish.yaml:18-20](), [.github/workflows/docker-build-publish.yaml:83-85]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/diffs/Samples/Mac/_category_.json](www/diffs/Samples/Mac/_category_.json)
- [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md](www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md)
- [www/docs/guides/Diffing the Windows Kernel.md](www/docs/guides/Diffing the Windows Kernel.md)
- [www/static/img/ghidriff-learning-mac.jpeg](www/static/img/ghidriff-learning-mac.jpeg)

</details>



This document provides real-world examples and use cases for ghidriff, demonstrating how to use the tool for binary analysis and reverse engineering workflows. These examples showcase the tool's capabilities across different platforms and binary types, from system libraries to kernel components.

For information about the core diffing algorithms and engines, see [Diffing Implementations](#3). For command-line configuration details, see [Command Line Interface](#4).

## Overview of Use Cases

Ghidriff supports several primary use cases for binary analysis:

**Security Research and Vulnerability Analysis**
- Analyzing security patches to identify vulnerable functions
- Tracking changes in cryptographic libraries
- Identifying new attack surfaces in system updates

**Reverse Engineering and Software Analysis**
- Understanding software evolution between versions
- Identifying new features and deprecated functionality
- Analyzing proprietary software changes

**Malware Analysis and Threat Intelligence**
- Comparing malware variants to track evolution
- Identifying code reuse across malware families
- Analyzing packer and obfuscation changes

**System and Kernel Analysis**
- Tracking operating system security patches
- Understanding driver updates and changes
- Analyzing firmware modifications

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:1-50](), [www/docs/guides/Diffing the Windows Kernel.md:1-20]()

## macOS System Library Analysis

### libcorecrypto Analysis Example

The analysis of macOS libcorecrypto.dylib between versions 14.2.1 and 14.3 demonstrates ghidriff's capability to track cryptographic library changes. This example shows how to identify new cryptographic functions and security-related modifications.

```mermaid
flowchart TD
    subgraph "Binary Analysis Pipeline"
        OLD["libcorecrypto.dylib-14.2.1<br/>794544 bytes<br/>2021 functions"] 
        NEW["libcorecrypto.dylib-14.3<br/>794600 bytes<br/>2028 functions"]
        
        OLD --> ANALYSIS["Ghidra Analysis<br/>Symbol Resolution<br/>Function Decompilation"]
        NEW --> ANALYSIS
        
        ANALYSIS --> CORRELATION["Function Correlation<br/>SymbolsHash: 1978<br/>BSIM: 3<br/>StructuralGraphHash: 18"]
        
        CORRELATION --> RESULTS["Diff Results<br/>99.8% Function Match<br/>7 Added Functions<br/>13 Code Changes"]
    end
    
    subgraph "Key Changes Identified"
        KYBER["Kyber Post-Quantum Crypto<br/>_PQCLEAN_KYBER_CLEAN_*"]
        RSA["RSA Security Enhancements<br/>_ccrsa_eme_pkcs1v15_decode_safe"]
        BFV["BFV Homomorphic Encryption<br/>_CCBFV_*_WORKSPACE_N"]
        UTILS["Utility Functions<br/>_cc_xor_safe"]
    end
    
    RESULTS --> KYBER
    RESULTS --> RSA
    RESULTS --> BFV
    RESULTS --> UTILS
```

**Command Line Usage:**
```bash
ghidriff --project-location ghidra_projects --project-name ghidriff \
         --symbols-path symbols --threaded --log-level INFO \
         --bsim --max-ram-percent 60.0 --max-section-funcs 200 \
         libcorecrypto.dylib-14.2.1 libcorecrypto.dylib-14.3
```

**Key Findings:**
- **Post-Quantum Cryptography Integration**: Addition of Kyber key encapsulation mechanism functions
- **RSA Security Improvements**: New constant-time RSA decoding functions to prevent timing attacks
- **Homomorphic Encryption Support**: BFV scheme workspace calculation functions
- **Utility Enhancements**: Safe XOR operations for cryptographic contexts

The analysis identified 7 new functions including `_PQCLEAN_KYBER_CLEAN_crypto_kem_keypair_coins` and `_ccrsa_eme_pkcs1v15_decode_safe_ws`, indicating Apple's preparation for post-quantum cryptography standards.

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:148-165](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:682-740]()

## Windows Kernel Security Analysis

### CVE Analysis Workflow

The Windows kernel analysis example demonstrates tracking security vulnerabilities through binary diffing. This workflow identifies specific functions patched for CVE-2023-23420.

```mermaid
flowchart LR
    subgraph "Kernel Analysis Pipeline"
        DOWNLOAD["Download Kernel Binaries<br/>ntoskrnl.exe.10.0.22621.1344<br/>ntoskrnl.exe.10.0.22621.1413"]
        
        DOWNLOAD --> SYMBOLS["Symbol Server Integration<br/>Microsoft Symbol Server<br/>PDB Download & Processing"]
        
        SYMBOLS --> GHIDRA_ANALYSIS["Ghidra Analysis<br/>16772 → 16809 symbols<br/>60664 total functions"]
        
        GHIDRA_ANALYSIS --> CORRELATION["Multi-Stage Correlation<br/>SymbolsHash: 27893<br/>StructuralGraphHash: 693<br/>ExactInstructionsFunctionHasher: 123"]
        
        CORRELATION --> RESULTS["Security Analysis Results<br/>99.99% Function Match<br/>5 Code Changes<br/>CVE-2023-23420 Patch"]
    end
    
    subgraph "Analysis Tools"
        VTD["VersionTrackingDiff Engine"]
        BSIM["BSIM Correlator"]
        DECOMPILER["Ghidra Decompiler"]
    end
    
    GHIDRA_ANALYSIS --> VTD
    CORRELATION --> BSIM
    RESULTS --> DECOMPILER
```

**Command Line Usage:**
```bash
# Download vulnerable and patched kernel versions
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/F7E31BA91047000/ntoskrnl.exe \
     -O ntoskrnl.exe.10.0.22621.1344
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/17B6B7221047000/ntoskrnl.exe \
     -O ntoskrnl.exe.10.0.22621.1413

# Run ghidriff with automatic symbol resolution
ghidriff ntoskrnl.exe.10.0.22621.1344 ntoskrnl.exe.10.0.22621.1413
```

**Analysis Results:**
- **High Precision Matching**: 99.9967% function match rate with 60,662 matched functions
- **Minimal Changes**: Only 5 functions with code changes, indicating targeted security fix
- **Symbol Server Integration**: Automatic PDB download and processing for full symbol information
- **CVE Identification**: Specific function changes related to CVE-2023-23420 vulnerability

The analysis revealed that the security patch modified specific kernel functions handling memory management, demonstrating how ghidriff can pinpoint exact security fixes in large binaries.

Sources: [www/docs/guides/Diffing the Windows Kernel.md:56-90](), [www/docs/guides/Diffing the Windows Kernel.md:340-375]()

## Analysis Output Formats

### Visual Diff Charts

Ghidriff generates multiple visualization formats to help understand binary changes:

```mermaid
flowchart TD
    subgraph "Output Generation Pipeline"
        PDIFF["pdiff Object<br/>Structured Results"]
        
        PDIFF --> MERMAID["Mermaid Flow Charts<br/>Function Relationships<br/>Match Visualization"]
        PDIFF --> PIE["Pie Charts<br/>Match Statistics<br/>Change Distribution"]
        PDIFF --> MARKDOWN["Markdown Reports<br/>Function Diffs<br/>Metadata Tables"]
        PDIFF --> JSON["JSON Export<br/>Structured Data<br/>Tool Integration"]
        PDIFF --> HTML["Side-by-Side HTML<br/>Code Comparison<br/>Interactive Viewer"]
    end
    
    subgraph "Visualization Types"
        FLOW["Function Flow Diagrams"]
        STATS["Statistical Charts"]
        CODE["Code Comparison"]
        META["Metadata Analysis"]
    end
    
    MERMAID --> FLOW
    PIE --> STATS
    MARKDOWN --> CODE
    JSON --> META
```

**Function Relationship Visualization:**
The libcorecrypto example generates flow charts showing function matches and similarity percentages:

- **Match Relationships**: Visual connections between old and new function versions
- **Similarity Metrics**: Percentage-based similarity scores for code changes
- **Category Grouping**: Functions grouped by added, modified, and unchanged status

**Statistical Analysis Charts:**
- **Function Match Distribution**: 99.8271% overall match rate
- **Code Change Analysis**: 13 functions with code changes, 25 with metadata changes
- **Correlator Performance**: Breakdown of which matching algorithms succeeded

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:62-142](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:584-636]()

## Advanced Analysis Features

### Multi-Engine Correlation

Ghidriff employs multiple correlation engines to achieve high-precision function matching:

```mermaid
graph TD
    subgraph "Correlation Engine Pipeline"
        INPUT["Binary Functions<br/>Old vs New Programs"]
        
        INPUT --> SYMBOLS["SymbolsHash<br/>Fast Symbol Matching<br/>Primary Correlator"]
        
        SYMBOLS --> EXACT_BYTES["ExactBytesFunctionHasher<br/>Byte-level Comparison<br/>Unchanged Functions"]
        
        EXACT_BYTES --> EXACT_INST["ExactInstructionsFunctionHasher<br/>Instruction Sequence<br/>Minor Optimizations"]
        
        EXACT_INST --> STRUCTURAL["StructuralGraphHash<br/>Control Flow Analysis<br/>Logic Preservation"]
        
        STRUCTURAL --> BSIM["BSIM Correlator<br/>Semantic Similarity<br/>Complex Changes"]
        
        BSIM --> IMPLIED["Implied Matching<br/>Reference Analysis<br/>Context Relationships"]
        
        IMPLIED --> RESULTS["Final Match Set<br/>High Confidence Pairs<br/>Unmatched Functions"]
    end
    
    subgraph "Match Quality Metrics"
        PRECISION["Match Precision<br/>False Positive Rate"]
        RECALL["Match Recall<br/>Coverage Rate"]
        CONFIDENCE["Confidence Scores<br/>Match Reliability"]
    end
    
    RESULTS --> PRECISION
    RESULTS --> RECALL
    RESULTS --> CONFIDENCE
```

**Correlation Strategy Hierarchy:**
1. **Symbol-based Matching**: Fastest, highest confidence for unchanged functions
2. **Exact Matching**: Byte and instruction-level comparison for minor changes
3. **Structural Analysis**: Control flow graph comparison for refactored code
4. **Semantic Analysis**: BSIM-based similarity for complex transformations
5. **Implied Correlation**: Reference-based matching for remaining functions

**Performance Characteristics:**
- **SymbolsHash**: Processes thousands of functions in seconds
- **StructuralGraphHash**: Handles complex refactoring scenarios
- **BSIM Integration**: Provides semantic similarity scoring
- **Implied Matching**: Fills gaps using call relationship analysis

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:569-606](), [www/docs/guides/Diffing the Windows Kernel.md:245-315]()

## Best Practices and Recommendations

### Configuration Optimization

**Memory Management:**
```bash
# Large binary analysis with memory optimization
ghidriff --max-ram-percent 60.0 --max-section-funcs 200 old.bin new.bin
```

**Symbol Integration:**
```bash
# Automatic symbol server configuration
ghidriff --symbols-path .symbols --threaded old.bin new.bin
```

**Advanced Correlation:**
```bash
# Enable BSIM for semantic analysis
ghidriff --bsim --threaded old.bin new.bin
```

### Analysis Workflow Guidelines

**Pre-Analysis Preparation:**
1. Ensure adequate system resources (RAM, disk space)
2. Configure symbol servers for proprietary binaries
3. Set appropriate logging levels for debugging

**Analysis Execution:**
1. Start with default settings for initial assessment
2. Enable BSIM for complex code transformations
3. Use threading for performance on multi-core systems

**Post-Analysis Review:**
1. Examine high-level statistics for analysis quality
2. Focus on functions with low similarity scores
3. Validate security-critical changes manually

**Output Interpretation:**
- **Match percentages > 95%**: High confidence in analysis accuracy
- **Structural changes**: Indicate refactoring or optimization
- **New functions**: Potential feature additions or security patches
- **Deleted functions**: Deprecated functionality or dead code removal

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:555-581](), [www/docs/guides/Diffing the Windows Kernel.md:56-61]()

---

# Page: Sample Binary Diffs

# Sample Binary Diffs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/diffs/Samples/Mac/_category_.json](www/diffs/Samples/Mac/_category_.json)
- [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md](www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md)
- [www/docs/guides/Diffing the Windows Kernel.md](www/docs/guides/Diffing the Windows Kernel.md)
- [www/static/img/ghidriff-learning-mac.jpeg](www/static/img/ghidriff-learning-mac.jpeg)

</details>



This page analyzes real-world examples of `ghidriff` output to demonstrate the tool's capabilities and typical usage patterns. The samples showcase different binary types, diff complexity levels, and output formats generated by the various diffing engines.

For information about configuring and running `ghidriff`, see [Basic Usage](#4.1). For details about the underlying diffing algorithms, see [Diffing Implementations](#3).

## Sample Diff Categories

The `ghidriff` project maintains curated sample diffs that demonstrate different use cases and binary analysis scenarios:

```mermaid
graph TB
    subgraph "Sample Categories"
        MAC["Mac Binaries<br/>libcorecrypto.dylib"]
        WIN["Windows Binaries<br/>ntoskrnl.exe"]
        CRYPTO["Cryptographic Libraries<br/>Security Updates"]
        KERNEL["Operating System Kernels<br/>CVE Patches"]
    end
    
    subgraph "Output Formats"
        MD["Markdown Reports<br/>Human Readable"]
        JSON["JSON Data<br/>Machine Processable"]
        HTML["Side-by-Side HTML<br/>Interactive Comparison"]
    end
    
    subgraph "Analysis Depth"
        META["Binary Metadata<br/>Headers, Symbols"]
        FUNC["Function Analysis<br/>Code Changes"]
        STRUCT["Structural Changes<br/>Control Flow"]
    end
    
    MAC --> MD
    WIN --> MD
    MAC --> JSON
    WIN --> JSON
    
    MD --> META
    MD --> FUNC  
    MD --> STRUCT
```

Sources: [www/diffs/Samples/Mac/_category_.json:1-13](), [www/docs/guides/Diffing the Windows Kernel.md:1-419]()

## Diff Output Structure

Each `ghidriff` analysis produces a comprehensive report with standardized sections:

```mermaid
flowchart TD
    INPUT["Binary Pair<br/>old.bin + new.bin"]
    
    subgraph "Analysis Pipeline"
        IMPORT["Ghidra Import<br/>Parse Formats"]
        ANALYZE["Binary Analysis<br/>Functions, Symbols"]
        CORRELATE["Function Correlation<br/>Multiple Algorithms"]
        GENERATE["Report Generation<br/>GhidriffMarkdown"]
    end
    
    subgraph "Report Sections"
        VISUAL["Visual Charts<br/>Mermaid Diagrams"]
        META["Metadata Comparison<br/>Binary Properties"]
        STATS["Diff Statistics<br/>Match Percentages"]
        FUNCTIONS["Function Details<br/>Added/Modified/Deleted"]
    end
    
    INPUT --> IMPORT
    IMPORT --> ANALYZE
    ANALYZE --> CORRELATE
    CORRELATE --> GENERATE
    
    GENERATE --> VISUAL
    GENERATE --> META
    GENERATE --> STATS
    GENERATE --> FUNCTIONS
```

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:5-57]()

## Mac Sample: libcorecrypto Analysis

The macOS `libcorecrypto.dylib` diff between versions 14.2.1 and 14.3 demonstrates a typical cryptographic library update analysis:

### Command Line Execution

The sample uses the `VersionTrackingDiff` engine with BSIM correlation enabled:

```bash
ghidriff --project-location ghidra_projects --project-name ghidriff --symbols-path symbols --threaded --log-level INFO --file-log-level INFO --log-path ghidriff.log --min-func-len 10 --bsim --max-ram-percent 60.0 --max-section-funcs 200 libcorecrypto.dylib-14.2.1 libcorecrypto.dylib-14.3
```

### Analysis Results

The diff analysis reveals high function matching accuracy:

| Metric | Value | Percentage |
|--------|-------|------------|
| Total Functions | 4,049 | 100% |
| Matched Functions | 4,042 | 99.8271% |
| Functions with Code Changes | 13 | 0.3211% |
| Functions with Non-Code Changes | 25 | 0.6185% |
| Unchanged Functions | 4,004 | 98.8899% |

### Function Correlation Methods

The analysis employed multiple correlation algorithms with varying success rates:

```mermaid
pie title "Correlation Method Usage"
    "SymbolsHash" : 1978
    "ExternalsName" : 34
    "ExactInstructionsFunctionHasher" : 20
    "StructuralGraphHash" : 18
    "ExactBytesFunctionHasher" : 11
    "BSIM" : 3
```

### Key Changes Identified

The diff identified several categories of changes:

1. **Added Functions**: 7 new functions including `_PQCLEAN_KYBER_CLEAN_crypto_kem_keypair_coins` and `_cc_xor_safe`
2. **Modified Functions**: 13 functions with code changes, primarily in RSA and Kyber cryptographic implementations
3. **String Changes**: 6 new strings added, 1 deleted, indicating API or error message updates

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:149-154](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:558-580](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:584-606]()

## Windows Sample: Kernel Analysis

The Windows kernel diff analysis demonstrates `ghidriff`'s capability to analyze large, complex system binaries:

### Binary Acquisition

Windows kernel binaries are obtained from Microsoft's symbol server:

```bash
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/F7E31BA91047000/ntoskrnl.exe -O ntoskrnl.exe.10.0.22621.1344
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/17B6B7221047000/ntoskrnl.exe -O ntoskrnl.exe.10.0.22621.1413
```

### Analysis Performance

The kernel analysis requires significant computational resources:

```mermaid
graph LR
    subgraph "Analysis Timeline"
        IMPORT["Binary Import<br/>~1 minute"]
        SYMBOLS["PDB Processing<br/>~3 minutes"] 
        ANALYSIS["Auto Analysis<br/>~45 minutes"]
        CORRELATION["Function Matching<br/>~5 minutes"]
        OUTPUT["Report Generation<br/>~1 minute"]
    end
    
    IMPORT --> SYMBOLS
    SYMBOLS --> ANALYSIS
    ANALYSIS --> CORRELATION
    CORRELATION --> OUTPUT
```

### CVE Analysis Capability

The sample demonstrates how `ghidriff` can identify security-relevant changes:

| Analysis Component | CVE-2023-23420 Detection |
|-------------------|---------------------------|
| Function Changes | 5 functions with code modifications |
| Symbol Analysis | 12 new symbols, 8 deleted |
| String Analysis | 39 new strings, 6 deleted |
| Overall Match Rate | 99.9967% function matching |

Sources: [www/docs/guides/Diffing the Windows Kernel.md:9-12](), [www/docs/guides/Diffing the Windows Kernel.md:341-374](), [www/docs/guides/Diffing the Windows Kernel.md:388-390]()

## Function Analysis Patterns

The samples reveal common patterns in how `ghidriff` categorizes and analyzes function changes:

```mermaid
flowchart TD
    subgraph "Function Categories"
        ADDED["Added Functions<br/>New Functionality"]
        DELETED["Deleted Functions<br/>Removed Features"]
        MODIFIED["Modified Functions<br/>Code Changes"]
        UNCHANGED["Unchanged Functions<br/>Stable Code"]
    end
    
    subgraph "Modification Types"
        CODE["Code Changes<br/>Logic Modifications"]
        METADATA["Metadata Changes<br/>Address, Size, References"]
        STRUCTURE["Structural Changes<br/>Control Flow"]
    end
    
    subgraph "Analysis Metrics"
        SIMILARITY["Match Similarity<br/>Percentage"]
        CORRELATION["Correlation Method<br/>Algorithm Used"]
        CONFIDENCE["Match Confidence<br/>Quality Score"]
    end
    
    MODIFIED --> CODE
    MODIFIED --> METADATA
    MODIFIED --> STRUCTURE
    
    CODE --> SIMILARITY
    METADATA --> CORRELATION
    STRUCTURE --> CONFIDENCE
```

### Correlation Algorithm Performance

Different correlation algorithms show varying effectiveness depending on the type of changes:

| Algorithm | Mac Sample Matches | Windows Sample Matches | Best Use Case |
|-----------|-------------------|------------------------|---------------|
| `SymbolsHash` | 1,978 | 27,893 | Symbol-rich binaries |
| `StructuralGraphHash` | 18 | 693 | Logic-preserving changes |
| `ExactInstructionsFunctionHasher` | 20 | 123 | Identical implementations |
| `ExactBytesFunctionHasher` | 11 | 100 | Unchanged functions |
| `BSIM` | 3 | N/A | Semantic similarity |

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:569-570](), [www/docs/guides/Diffing the Windows Kernel.md:350-356]()

## Output Format Integration

The samples demonstrate `ghidriff`'s multi-format output capability:

```mermaid
graph TB
    subgraph "Data Pipeline"
        PDIFF["pdiff Object<br/>Structured Analysis"]
        MARKDOWN["GhidriffMarkdown<br/>Human Report"]
        JSON_OUT["JSON Export<br/>Machine Data"]
        HTML_OUT["HTML Viewer<br/>Interactive UI"]
    end
    
    subgraph "Consumption Patterns"
        GITHUB["GitHub Gists<br/>Social Sharing"]
        AUTOMATION["CI/CD Integration<br/>Automated Analysis"]
        RESEARCH["Security Research<br/>Manual Analysis"]
    end
    
    PDIFF --> MARKDOWN
    PDIFF --> JSON_OUT
    MARKDOWN --> HTML_OUT
    
    MARKDOWN --> GITHUB
    JSON_OUT --> AUTOMATION
    HTML_OUT --> RESEARCH
```

The samples show how each format serves different use cases:

- **Markdown**: Human-readable reports suitable for documentation and sharing
- **JSON**: Machine-processable data for automation and further analysis  
- **HTML**: Interactive side-by-side comparison for detailed code review

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:1-5](), [www/docs/guides/Diffing the Windows Kernel.md:394-394](), [www/docs/guides/Diffing the Windows Kernel.md:399-419]()

---

# Page: Social Diffing

# Social Diffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/docs/Social Diffing/Social Diffing.md](www/docs/Social Diffing/Social Diffing.md)
- [www/src/pages/index.js](www/src/pages/index.js)

</details>



This document explains how to share and publish ghidriff binary diff results across various platforms, leveraging the markdown output format to enable collaborative analysis and community sharing of reverse engineering findings.

For information about the underlying report generation system that enables social diffing, see [Report Generation](#2.2). For sample binary diffs and analysis examples, see [Sample Binary Diffs](#8.1).

## Overview

Social diffing transforms binary analysis from an isolated activity into a shareable, collaborative process. Since ghidriff outputs results in markdown format, diff reports can be published on any platform that supports markdown rendering, including GitHub Gists, GitLab snippets, blogs, and documentation sites. Each section within the markdown report includes deep links, enabling precise referencing of specific functions, changes, or analysis sections.

## Markdown Output Foundation

The social diffing capability is built on ghidriff's structured markdown output format. The report generation system produces markdown with specific features designed for sharing:

```mermaid
graph TB
    subgraph "GhidriffMarkdown Output"
        HEADER["Report Header<br/>Command Line & Summary"]
        TOC["Table of Contents<br/>Deep Link Anchors"] 
        FUNCS["Function Analysis<br/>Individual Function Sections"]
        CHARTS["Visual Charts<br/>Statistics & Metrics"]
        META["Metadata<br/>Timestamps & Configuration"]
    end
    
    subgraph "Markdown Features"
        ANCHORS["Deep Link Anchors<br/>#function-name"]
        TABLES["Formatted Tables<br/>Function Lists & Stats"]
        CODE["Code Blocks<br/>Decompiled C Code"]
        IMAGES["Embedded Images<br/>Charts & Graphs"]
    end
    
    subgraph "Publishing Platforms"
        GIST["GitHub Gists<br/>gist.github.com"]
        GITLAB["GitLab Snippets<br/>gitlab.com"]
        BLOG["Blog Posts<br/>Static Site Generators"]
        DOCS["Documentation<br/>Wiki Systems"]
    end
    
    HEADER --> ANCHORS
    TOC --> ANCHORS
    FUNCS --> CODE
    CHARTS --> IMAGES
    
    ANCHORS --> GIST
    TABLES --> GITLAB
    CODE --> BLOG
    IMAGES --> DOCS
```

Sources: [www/docs/Social Diffing/Social Diffing.md:1-62]()

## GitHub Integration

### Gist Publishing Workflow

GitHub Gists provide the primary platform for sharing ghidriff results, offering markdown rendering with full feature support including tables, code blocks, and anchor links.

```mermaid
flowchart LR
    subgraph "Local Environment"
        DIFF["ghidriff Output<br/>diff.md File"]
        GH_CLI["gh Command Line<br/>GitHub CLI Tool"]
    end
    
    subgraph "Publishing Methods"
        STDIN["cat diff.md |<br/>gh gist create"]
        COPY["Copy/Paste<br/>Manual Upload"]
    end
    
    subgraph "GitHub Gist"
        GIST_FILE["ghidriff.gist.filename.md<br/>Rendered Markdown"]
        ANCHORS["Deep Link URLs<br/>#function-names"]
        SHARING["Public URL<br/>gist.github.com/user/id"]
    end
    
    DIFF --> STDIN
    DIFF --> COPY
    STDIN --> GIST_FILE
    COPY --> GIST_FILE
    GIST_FILE --> ANCHORS
    ANCHORS --> SHARING
```

The two primary methods for publishing to GitHub Gists are:

**Method 1: GitHub CLI Integration**
```bash
cat ghidriff.md | gh gist create -f ghidriff.gist.filename.md -
```

**Method 2: Manual Copy/Paste**
Copy the markdown content directly to a new gist, ensuring the file extension is set to `.md` for proper rendering.

Sources: [www/docs/Social Diffing/Social Diffing.md:33-47]()

### Deep Linking Architecture

Each function analysis section in the markdown output includes anchor links that enable direct navigation to specific analysis results:

| Link Type | Format | Example |
|-----------|---------|---------|
| Function Analysis | `#function-name` | `#cmrenamekey` |
| Command Line | `#command-line` | `#ghidriff-command-line` |
| Visual Charts | `#visual-chart-diff` | `#visual-chart-diff` |
| Statistics | `#statistics` | `#binary-statistics` |

Sources: [www/docs/Social Diffing/Social Diffing.md:24-28]()

## Publishing Workflows

### Blog Integration

The markdown format enables seamless integration with static site generators and blog platforms that support markdown rendering:

```mermaid
graph TD
    subgraph "Markdown Compatibility"
        JEKYLL["Jekyll<br/>GitHub Pages"]
        HUGO["Hugo<br/>Static Site Generator"] 
        GATSBY["Gatsby<br/>React-based SSG"]
        DOCUSAURUS["Docusaurus<br/>Documentation Platform"]
    end
    
    subgraph "Content Processing"
        FRONTMATTER["YAML Frontmatter<br/>Metadata & Configuration"]
        BODY["Markdown Body<br/>Full ghidriff Report"]
        ASSETS["Static Assets<br/>Charts & Images"]
    end
    
    subgraph "Published Output"
        HTML["Rendered HTML<br/>Full Feature Support"]
        SEO["SEO Optimization<br/>Meta Tags & Structure"]
        RESPONSIVE["Responsive Design<br/>Mobile Compatible"]
    end
    
    JEKYLL --> FRONTMATTER
    HUGO --> FRONTMATTER  
    GATSBY --> FRONTMATTER
    DOCUSAURUS --> FRONTMATTER
    
    FRONTMATTER --> HTML
    BODY --> HTML
    ASSETS --> HTML
    
    HTML --> SEO
    HTML --> RESPONSIVE
```

The markdown output integrates seamlessly with blog engines that can render markdown, requiring only the addition of appropriate frontmatter for metadata and configuration.

Sources: [www/docs/Social Diffing/Social Diffing.md:49-52]()

## Social Media Integration

### Twitter and Social Platforms

Social diffing extends to social media platforms through deep linking capabilities, enabling researchers to highlight specific functions or changes within binary diffs:

```mermaid
graph LR
    subgraph "Analysis Results"
        CVE["CVE Analysis<br/>Security Research"]
        FUNC["Function Changes<br/>Specific Modifications"]
        STATS["Statistics<br/>Overall Impact"]
    end
    
    subgraph "Deep Link Generation"
        BASE_URL["Gist Base URL<br/>gist.github.com/user/id"]
        ANCHOR["Function Anchor<br/>#function-name"]
        FULL_URL["Complete Deep Link<br/>URL + Anchor"]
    end
    
    subgraph "Social Sharing"
        TWITTER["Twitter Posts<br/>@clearbluejar Example"]
        LINKEDIN["LinkedIn Articles<br/>Professional Sharing"]
        REDDIT["Reddit Posts<br/>Community Discussion"]
    end
    
    CVE --> ANCHOR
    FUNC --> ANCHOR  
    STATS --> ANCHOR
    
    BASE_URL --> FULL_URL
    ANCHOR --> FULL_URL
    
    FULL_URL --> TWITTER
    FULL_URL --> LINKEDIN
    FULL_URL --> REDDIT
```

This approach transforms binary analysis into shareable content that can drive community discussion and collaborative research efforts.

Sources: [www/docs/Social Diffing/Social Diffing.md:54-58]()

## Platform Integration Matrix

| Platform | Markdown Support | Deep Links | Code Highlighting | Charts | Best Use Case |
|----------|------------------|------------|-------------------|---------|---------------|
| GitHub Gists | Full | Yes | Yes | Images | Quick sharing, temporary analysis |
| GitLab Snippets | Full | Yes | Yes | Images | Enterprise environments |
| Blog Platforms | Full | Yes | Yes | Yes | Long-form analysis, tutorials |
| Twitter | Limited | Yes | No | Images | Quick highlights, CVE announcements |
| Reddit | Full | Yes | Yes | Images | Community discussion |
| Documentation Sites | Full | Yes | Yes | Yes | Persistent reference, team knowledge |

## Implementation Benefits

The social diffing approach provides several key advantages for the reverse engineering community:

1. **Collaborative Analysis**: Multiple researchers can reference and build upon shared diff results
2. **Reproducible Research**: Command-line information embedded in reports enables result reproduction  
3. **Educational Value**: Complex binary changes become accessible through structured markdown presentation
4. **Version Control Integration**: Markdown format integrates naturally with Git-based workflows
5. **Search Engine Optimization**: Published diffs become discoverable through search engines

Sources: [www/docs/Social Diffing/Social Diffing.md:8-9]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [www/yarn.lock](www/yarn.lock)

</details>



This document provides a reference for the project configuration files, development settings, and build configurations that control how ghidriff is developed, tested, and deployed. This covers the high-level configuration structure and relationships between different configuration systems.

For detailed information about the repository file structure and layout, see [Repository Structure](#9.1). For specific dependency management and package requirements, see [Dependencies and Package Management](#9.2).

## Configuration File Categories

The ghidriff project uses multiple configuration systems that work together to support development, testing, and deployment workflows. These configurations are organized into several distinct categories:

| Configuration Type | Purpose | Key Files |
|-------------------|---------|-----------|
| Development Environment | VS Code, DevContainer setup | `.devcontainer/`, `.vscode/` |
| Python Package | Package metadata and dependencies | `pyproject.toml`, `setup.py` |
| Version Control | Repository exclusions and LFS | `.gitignore`, `.gitattributes` |
| CI/CD Workflows | Automated testing and deployment | `.github/workflows/` |
| Documentation | Website generation and publishing | `website/`, `docusaurus.config.js` |
| Container Images | Docker build and runtime configuration | `Dockerfile`, Docker Compose files |

## Development Environment Configuration

```mermaid
graph TB
    subgraph "DevContainer_System"
        DEVJSON[".devcontainer/devcontainer.json"]
        DOCKERFILE["Dockerfile"]
        COMPOSE[".devcontainer/docker-compose.yml"]
    end
    
    subgraph "VS_Code_Configuration"
        SETTINGS[".vscode/settings.json"]
        LAUNCH[".vscode/launch.json"]
        TASKS[".vscode/tasks.json"]
        EXTENSIONS[".vscode/extensions.json"]
    end
    
    subgraph "Python_Environment"
        PYPROJECT["pyproject.toml"]
        REQUIREMENTS["requirements files"]
        STUBDIR["ghidra-stubs/"]
    end
    
    DEVJSON --> DOCKERFILE
    DEVJSON --> COMPOSE
    SETTINGS --> PYPROJECT
    LAUNCH --> STUBDIR
    DOCKERFILE --> REQUIREMENTS
```

The development environment configuration creates a consistent setup across different machines using containerization and IDE configuration. The `.devcontainer/devcontainer.json` file defines the development container specification, while VS Code configuration files provide editor settings, debugging configurations, and recommended extensions.

Sources: [.gitignore:132-140]()

## Build and Deployment Configuration

```mermaid
graph LR
    subgraph "Package_Build"
        PYPROJECT["pyproject.toml<br/>Package Metadata"]
        SETUP["setup.py<br/>Build Script"]
        MANIFEST["MANIFEST.in<br/>File Inclusion"]
    end
    
    subgraph "Container_Build"
        DOCKER["Dockerfile<br/>Image Definition"]
        DOCKERIGNORE[".dockerignore<br/>Build Context"]
        COMPOSE_PROD["docker-compose.yml<br/>Production Stack"]
    end
    
    subgraph "CI_CD_Configuration"
        WORKFLOWS[".github/workflows/<br/>GitHub Actions"]
        PYPI_WORKFLOW["pypi-test.yml<br/>Package Testing"]
        DOCKER_WORKFLOW["docker-publish.yml<br/>Image Publishing"]
    end
    
    PYPROJECT --> WORKFLOWS
    DOCKER --> DOCKER_WORKFLOW
    SETUP --> PYPI_WORKFLOW
    WORKFLOWS --> COMPOSE_PROD
```

The build configuration orchestrates multiple packaging and deployment targets. The `pyproject.toml` file serves as the primary package configuration, defining dependencies, build settings, and metadata. Docker configuration handles containerized deployment, while GitHub Actions workflows automate the build and publishing process.

Sources: [.gitignore:9-28](), [.gitignore:131-140]()

## Testing and Quality Configuration

The testing infrastructure relies on several configuration layers that define test environments, data management, and quality gates:

| Configuration Area | Files | Purpose |
|-------------------|-------|---------|
| Test Execution | `pytest.ini`, `conftest.py` | Test discovery and fixtures |
| Coverage Reporting | `.coverage`, `coverage.xml` | Code coverage tracking |
| Quality Checks | `flake8` config, `autopep8` settings | Code linting and formatting |
| Test Data | `tests/data/` exclusion | External test data management |

```mermaid
graph TD
    subgraph "Test_Data_Management"
        GITIGNORE[".gitignore<br/>tests/data exclusion"]
        EXTERNAL_REPO["ghidriff-test-data<br/>External Repository"]
        TEST_FIXTURES["Test Fixtures<br/>Shared Resources"]
    end
    
    subgraph "Quality_Gates"
        COVERAGE[".coverage files<br/>Coverage Reports"]
        LINT_CONFIG["Linting Configuration<br/>Code Quality"]
        PYTEST_CONFIG["pytest Configuration<br/>Test Discovery"]
    end
    
    subgraph "CI_Integration"
        MATRIX_TESTS["Matrix Testing<br/>Multiple Environments"]
        FORKED_TESTS["Forked Process Tests<br/>JVM Isolation"]
        VALIDATION["Output Validation<br/>Schema Checks"]
    end
    
    GITIGNORE --> EXTERNAL_REPO
    EXTERNAL_REPO --> TEST_FIXTURES
    COVERAGE --> MATRIX_TESTS
    PYTEST_CONFIG --> FORKED_TESTS
    LINT_CONFIG --> VALIDATION
```

The testing configuration ensures comprehensive validation across multiple Python and Ghidra versions while managing large binary test data through external repositories.

Sources: [.gitignore:40-52](), [.gitignore:137-138]()

## Project-Specific Exclusions

The `.gitignore` file contains several project-specific exclusions that reflect ghidriff's unique requirements:

```
# project specific ignores
.ghidra_projects*/
.ghidra_bridge*/
.symbols*/
ghidriffs/

# pytest data (pulled from https://github.com/clearbluejar/ghidriff-test-data)
tests/data

.DS_Store
```

These exclusions serve specific purposes:

- `.ghidra_projects*/` - Excludes Ghidra project directories created during analysis
- `.ghidra_bridge*/` - Excludes temporary bridge communication files  
- `.symbols*/` - Excludes symbol file caches and downloads
- `ghidriffs/` - Excludes output directory for generated diff reports
- `tests/data` - Excludes large binary test data managed in external repository

Sources: [.gitignore:131-140]()

## Configuration Dependencies

The relationship between different configuration systems creates a dependency hierarchy that ensures consistent behavior across development, testing, and deployment environments:

```mermaid
graph TB
    subgraph "Base_Configuration"
        PYPROJECT["pyproject.toml<br/>Package Definition"]
        GITIGNORE[".gitignore<br/>Repository Rules"]
    end
    
    subgraph "Environment_Configuration"
        DEVCONTAINER[".devcontainer/<br/>Development Environment"]
        VSCODE[".vscode/<br/>Editor Configuration"]
    end
    
    subgraph "Runtime_Configuration"
        DOCKER["Dockerfile<br/>Container Runtime"]
        WORKFLOWS[".github/workflows/<br/>CI/CD Automation"]
    end
    
    subgraph "Documentation_Configuration"
        DOCUSAURUS["docusaurus.config.js<br/>Website Generation"]
        YARN_LOCK["yarn.lock<br/>Documentation Dependencies"]
    end
    
    PYPROJECT --> DEVCONTAINER
    PYPROJECT --> DOCKER
    GITIGNORE --> WORKFLOWS
    DEVCONTAINER --> VSCODE
    DOCKER --> WORKFLOWS
    DOCUSAURUS --> YARN_LOCK
    WORKFLOWS --> DOCUSAURUS
```

This configuration hierarchy ensures that package definitions drive environment setup, repository rules inform CI/CD behavior, and documentation generation aligns with the overall project structure.

Sources: [.gitignore:1-140]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the organization and layout of the ghidriff repository, including source code structure, build configuration, development infrastructure, and file management policies. It covers the physical organization of files and directories that make up the project.

For information about Python dependencies and package requirements, see [Dependencies and Package Management](#9.2). For details about the development environment setup, see [DevContainer Setup](#5.1).

## Repository Layout Overview

The ghidriff repository follows Python packaging conventions with additional infrastructure for containerized development and comprehensive testing.

### High-Level Directory Structure

```mermaid
graph TD
    ROOT["ghidriff/"]
    
    ROOT --> SRC["ghidriff/<br/>(source package)"]
    ROOT --> TESTS["tests/<br/>(test suite)"]
    ROOT --> DOCS["docs/<br/>(documentation)"]
    ROOT --> DEVCON[".devcontainer/<br/>(dev environment)"]
    ROOT --> VSCODE[".vscode/<br/>(IDE config)"]
    ROOT --> GHA[".github/<br/>(CI/CD workflows)"]
    
    ROOT --> SETUP["setup.py"]
    ROOT --> PYPROJ["pyproject.toml"]
    ROOT --> GITIGNORE[".gitignore"]
    ROOT --> README["README.md"]
    
    SRC --> MAIN["__main__.py"]
    SRC --> ENGINE["engines/"]
    SRC --> MARKDOWN["ghidriff_markdown.py"]
    
    TESTS --> DATA["data/<br/>(ignored - external)"]
    TESTS --> UNIT["test_*.py"]
    
    GHA --> WORKFLOWS["workflows/"]
```

Sources: [.gitignore:1-140](), [setup.py:1-5]()

## Source Code Organization

The main `ghidriff` package contains the core functionality organized into logical modules and subpackages.

### Core Package Structure

```mermaid
graph TB
    GHIDRIFF["ghidriff/"]
    
    GHIDRIFF --> MAIN["__main__.py<br/>(CLI entry point)"]
    GHIDRIFF --> ENGINE_PKG["engines/<br/>(diffing implementations)"]
    GHIDRIFF --> MARKDOWN["ghidriff_markdown.py<br/>(report generation)"]
    GHIDRIFF --> INIT["__init__.py<br/>(package initialization)"]
    
    ENGINE_PKG --> BASE["ghidra_diff_engine.py<br/>(GhidraDiffEngine)"]
    ENGINE_PKG --> VT["version_tracking_diff.py<br/>(VersionTrackingDiff)"]
    ENGINE_PKG --> SIMPLE["simple_diff.py<br/>(SimpleDiff)"]
    ENGINE_PKG --> STRUCT["structural_graph_diff.py<br/>(StructualGraphDiff)"]
    
    ENGINE_PKG --> CORR["correlators/<br/>(function matching)"]
```

Sources: [.gitignore:132-135]()

## Build and Distribution Configuration

The repository uses modern Python packaging standards with minimal setup configuration.

### Packaging Pipeline

```mermaid
graph LR
    SETUP["setup.py<br/>(minimal entry point)"] --> PYPROJ["pyproject.toml<br/>(build configuration)"]
    PYPROJ --> BUILD["build/<br/>(ignored build artifacts)"]
    PYPROJ --> DIST["dist/<br/>(ignored distribution)"]
    
    BUILD --> WHEEL["*.whl files"]
    DIST --> TARBALL["*.tar.gz files"]
    
    WHEEL --> PYPI["PyPI Repository"]
    TARBALL --> PYPI
```

The [setup.py:1-5]() file serves as a minimal entry point that delegates to `pyproject.toml` for actual build configuration, following modern Python packaging practices.

Sources: [setup.py:1-5](), [.gitignore:9-28]()

## Development Infrastructure

The repository includes comprehensive development tooling and environment configuration.

### Development Environment Files

| Directory/File | Purpose | Ignored |
|---|---|---|
| `.devcontainer/` | VS Code devcontainer configuration | No |
| `.vscode/` | VS Code settings and launch configs | No |
| `.github/workflows/` | GitHub Actions CI/CD pipelines | No |
| `tests/` | Test suite and test configuration | No |
| `tests/data/` | External test data repository | Yes |

Sources: [.gitignore:137-138]()

## Ignored Files and Directories

The `.gitignore` configuration manages both standard Python artifacts and project-specific temporary files.

### Standard Python Ignores

The repository ignores standard Python development artifacts:

```mermaid
graph TD
    PYTHON["Python Artifacts"]
    
    PYTHON --> CACHE["__pycache__/<br/>*.py[cod]<br/>*$py.class"]
    PYTHON --> BUILD["build/<br/>dist/<br/>*.egg-info/"]
    PYTHON --> TEST["htmlcov/<br/>.coverage<br/>.pytest_cache/"]
    PYTHON --> ENV[".venv<br/>venv/<br/>ENV/"]
```

Sources: [.gitignore:1-52](), [.gitignore:104-111](), [.gitignore:40-52]()

### Project-Specific Ignores

Ghidriff generates several types of working files that are excluded from version control:

| Pattern | Purpose |
|---|---|
| `.ghidra_projects*/` | Ghidra project directories created during analysis |
| `.ghidra_bridge*/` | Temporary ghidra-bridge communication files |
| `.symbols*/` | Symbol file directories |
| `ghidriffs/` | Output directory for generated diff reports |
| `tests/data/` | External test data pulled from ghidriff-test-data repository |

Sources: [.gitignore:132-138]()

### External Test Data Management

The test data is managed separately to keep the main repository lightweight:

```mermaid
graph LR
    MAIN_REPO["ghidriff repository"] --> EXTERNAL["ghidriff-test-data<br/>(external repository)"]
    EXTERNAL --> |"pulled during CI"| TEST_DATA["tests/data/<br/>(ignored locally)"]
    TEST_DATA --> BINARY_SAMPLES["Binary samples<br/>ntoskrnl.exe, afd.sys"]
```

This approach allows comprehensive testing without bloating the main repository with large binary files.

Sources: [.gitignore:137-138]()

## Platform-Specific Files

The repository handles platform-specific artifacts commonly encountered in cross-platform development:

| File Pattern | Platform/Tool | Status |
|---|---|---|
| `.DS_Store` | macOS Finder | Ignored |
| `*.log` | Various logging outputs | Ignored |
| `.python-version` | pyenv version files | Ignored |

Sources: [.gitignore:140](), [.gitignore:59](), [.gitignore:84]()

---

# Page: Dependencies and Package Management

# Dependencies and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-python-package.yml](.github/workflows/lint-python-package.yml)
- [www/yarn.lock](www/yarn.lock)

</details>



This document covers the dependency management strategy and package distribution mechanisms for the ghidriff project. It details the Python package dependencies, development toolchain requirements, documentation site dependencies, and the automated workflows that manage package installation and validation across different environments.

For information about the repository structure and configuration files, see [Repository Structure](#9.1). For details about CI/CD workflows that utilize these dependencies, see [CI/CD Workflows](#6.2).

## Python Package Dependencies

The ghidriff project maintains a careful balance of core runtime dependencies and optional development dependencies. The primary runtime dependencies center around Ghidra integration and binary analysis capabilities.

### Core Runtime Dependencies

```mermaid
graph TB
    subgraph "ghidriff Package"
        MAIN["ghidriff/__main__.py"]
        ENGINE["ghidriff.GhidraDiffEngine"]
        MARKDOWN["ghidriff.GhidriffMarkdown"]
    end
    
    subgraph "Core Dependencies"
        PYGHIDRA["PyGhidra<br/>Ghidra Python Bridge"]
        GHIDRA_STUBS["ghidra-stubs<br/>Type Hints"]
    end
    
    subgraph "Optional Dependencies"
        RICH["rich<br/>Terminal Output"]
        CLICK["click<br/>CLI Framework"]
        JINJA2["jinja2<br/>Template Engine"]
    end
    
    MAIN --> PYGHIDRA
    ENGINE --> PYGHIDRA
    ENGINE --> GHIDRA_STUBS
    MARKDOWN --> JINJA2
    MAIN --> RICH
    MAIN --> CLICK
```

The package installation follows standard Python packaging conventions with setuptools-based configuration. The core dependencies are managed through `setup.py` or `pyproject.toml` configuration files.

**Sources:** [.github/workflows/lint-python-package.yml:32-35]()

### Development Dependencies

Development dependencies are categorized into testing, linting, and build tools that support the development workflow.

```mermaid
graph LR
    subgraph "Testing Framework"
        PYTEST["pytest<br/>Test Runner"]
        PYTEST_COV["pytest-cov<br/>Coverage Reports"]
    end
    
    subgraph "Code Quality"
        FLAKE8["flake8<br/>Linting"]
        AUTOPEP8["autopep8<br/>Code Formatting"]
    end
    
    subgraph "Build Tools"
        SETUPTOOLS["setuptools<br/>Package Building"]
        WHEEL["wheel<br/>Binary Distribution"]
        TWINE["twine<br/>PyPI Upload"]
    end
    
    PYTEST --> PYTEST_COV
    FLAKE8 --> AUTOPEP8
    SETUPTOOLS --> WHEEL
    WHEEL --> TWINE
```

The development dependencies are installed during CI/CD workflows and local development setup. The linting workflow specifically installs `autopep8`, `flake8`, and `pytest` as core development tools.

**Sources:** [.github/workflows/lint-python-package.yml:30-31]()

## Dependency Installation Patterns

The project follows a standardized dependency installation pattern across different environments, ensuring consistency between local development and CI/CD execution.

### Standard Installation Sequence

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant PIP as "pip"
    participant SETUP as "setup.py"
    participant REQ as "requirements.txt"
    
    ENV->>PIP: python -m pip install --upgrade pip
    ENV->>PIP: python -m pip install autopep8 flake8 pytest
    
    alt requirements.txt exists
        ENV->>REQ: Check for requirements.txt
        REQ->>PIP: pip install -r requirements.txt
    end
    
    ENV->>SETUP: python -m pip install -e .
    SETUP->>PIP: Install package in editable mode
```

The installation process prioritizes upgrading pip, installing core development tools, checking for additional requirements, and finally installing the package in editable mode for development.

**Sources:** [.github/workflows/lint-python-package.yml:28-35]()

## Code Quality Dependencies

The project maintains strict code quality standards through automated linting and formatting tools integrated into the CI/CD pipeline.

### Linting Configuration

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `flake8` | Python linting | `--max-line-length=130`, `--max-complexity=10` |
| `autopep8` | Code formatting | Recursive directory formatting |
| `pytest` | Test execution | Unit and integration tests |

The flake8 configuration includes specific error codes and ignores certain import-related warnings common in Ghidra integration code:

```mermaid
graph TD
    subgraph "flake8 Error Handling"
        SYNTAX["E9,F63,F7,F82<br/>Syntax Errors"]
        COMPLEXITY["--max-complexity=10<br/>Cyclomatic Complexity"]
        LENGTH["--max-line-length=130<br/>Line Length"]
        IGNORED["F405,F401,F403<br/>Import Warnings"]
    end
    
    subgraph "autopep8 Formatting"
        RECURSIVE["-r .<br/>Recursive Processing"]
        DIFF["-d<br/>Diff Output"]
    end
    
    SYNTAX --> |"--count --select"| COMPLEXITY
    COMPLEXITY --> LENGTH
    LENGTH --> |"--ignore"| IGNORED
    
    RECURSIVE --> DIFF
```

**Sources:** [.github/workflows/lint-python-package.yml:36-45]()

## Documentation Dependencies

The documentation site utilizes Node.js-based tooling with Yarn package management for the Docusaurus-based documentation system.

### Documentation Build Chain

```mermaid
graph TB
    subgraph "Node.js Ecosystem"
        YARN["yarn<br/>Package Manager"]
        DOCUSAURUS["@docusaurus/core<br/>Documentation Framework"]
        REACT["react<br/>UI Framework"]
    end
    
    subgraph "Documentation Files"
        MARKDOWN["*.md<br/>Content Files"]
        CONFIG["docusaurus.config.js<br/>Site Configuration"]
        LOCK["yarn.lock<br/>Dependency Lock"]
    end
    
    YARN --> DOCUSAURUS
    DOCUSAURUS --> REACT
    YARN --> LOCK
    MARKDOWN --> DOCUSAURUS
    CONFIG --> DOCUSAURUS
```

The documentation dependencies are managed separately from the Python package to maintain clean separation between runtime and documentation build requirements.

**Sources:** Referenced in table of contents context

## Container Dependencies

The project leverages Docker containers for consistent development and deployment environments, with dependencies managed through container images.

### Container Dependency Stack

```mermaid
graph TB
    subgraph "Base Images"
        GHIDRA_PYTHON["ghcr.io/clearbluejar/ghidra-python<br/>Pre-configured Environment"]
        UBUNTU["ubuntu:latest<br/>Base OS"]
    end
    
    subgraph "Ghidra Versions"
        V11_3["ghidra-python:11.3"]
        V11_3_1["ghidra-python:11.3.1"]
        V11_3_2["ghidra-python:11.3.2"]
    end
    
    subgraph "Development Tools"
        VSCODE["VS Code DevContainer"]
        PYTHON_ENV["Python Virtual Environment"]
        GHIDRA_STUBS["ghidra-stubs Package"]
    end
    
    UBUNTU --> GHIDRA_PYTHON
    GHIDRA_PYTHON --> V11_3
    GHIDRA_PYTHON --> V11_3_1
    GHIDRA_PYTHON --> V11_3_2
    
    V11_3 --> VSCODE
    VSCODE --> PYTHON_ENV
    PYTHON_ENV --> GHIDRA_STUBS
```

The container-based approach ensures consistent Python and Ghidra versions across development and CI/CD environments, eliminating dependency conflicts and environment setup issues.

**Sources:** Referenced in system architecture diagrams

## Package Distribution

The ghidriff package is distributed through multiple channels to support different deployment scenarios.

### Distribution Channels

```mermaid
graph LR
    subgraph "Source Code"
        GITHUB["GitHub Repository<br/>clearbluejar/ghidriff"]
        RELEASES["GitHub Releases<br/>Tagged Versions"]
    end
    
    subgraph "Package Repositories"
        PYPI["PyPI<br/>pip install ghidriff"]
        GHCR["GHCR<br/>Docker Images"]
    end
    
    subgraph "Development Channels"
        EDITABLE["Editable Install<br/>pip install -e ."]
        DEVCONTAINER["DevContainer<br/>Pre-configured Environment"]
    end
    
    GITHUB --> RELEASES
    RELEASES --> PYPI
    RELEASES --> GHCR
    GITHUB --> EDITABLE
    GHCR --> DEVCONTAINER
```

The distribution strategy supports both end-user installation through PyPI and development workflows through editable installations and containerized environments.

**Sources:** [.github/workflows/lint-python-package.yml:34-35](), referenced in system architecture diagrams