<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 2 Core Architecture · fetched 2026-11-16 -->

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

