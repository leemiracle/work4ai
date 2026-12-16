# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diaphora.py](diaphora.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



Diaphora (διαφορά, Greek for 'difference') is a sophisticated binary diffing tool designed to identify similarities and differences between binary files. It operates primarily as an IDA Pro plugin but can also be used standalone for comparing previously exported databases. This page provides a high-level overview of Diaphora's architecture, core components, and workflow.

For installation instructions, see [Installation Guide](#1.3).

## Purpose and Capabilities

Diaphora enables reverse engineers, security researchers, and malware analysts to:

- Compare two versions of the same binary to identify changes (e.g., for patch analysis).
- Discover patched vulnerabilities in security updates.
- Transfer symbols, comments, and other metadata between similar binaries.
- Identify structurally similar code across different binaries using microcode and pseudo-code.
- Analyze malware variants and families.
- Port types, structures, enums, and definitions between IDA databases.

The tool employs a comprehensive multi-stage diffing process with numerous heuristics, ranging from exact matching to speculative similarity measurement, all organized by reliability.

Sources: [diaphora.py:3-19](), [README.md:14-44]()

## System Architecture

Diaphora employs a modular architecture with a clear separation between the core diffing engine and its disassembler integration.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Core Diffing Engine"
        CBinDiff["CBinDiff class (diaphora.py)"]
        Heuristics["HEURISTICS list (diaphora_heuristics.py)"]
        Config["diaphora_config.py"]
        DB["SQLite Database"]
        ML["ml/basic_engine.py"]
    end

    subgraph "IDA Pro Integration"
        CIDABinDiff["CIDABinDiff class (diaphora_ida.py)"] 
        Plugin["diaphora_plugin.py"]
        LocalDiff["extras/diaphora_local.py"]
    end

    subgraph "Utilities"
        FuzzyHash["CKoretFuzzyHashing (jkutils/kfuzzy.py)"]
        Threading["threads_apply() (jkutils/threads.py)"]
        Factor["jkutils/factor.py"]
    end

    CIDABinDiff -->|"inherits from"| CBinDiff
    Plugin -->|"registers actions"| CIDABinDiff
    CBinDiff -->|"uses"| Heuristics
    CBinDiff -->|"configured by"| Config
    CBinDiff -->|"queries"| DB
    CBinDiff -->|"optionally uses"| ML
    CBinDiff -->|"uses"| FuzzyHash
    CBinDiff -->|"parallelizes with"| Threading
    CBinDiff -->|"calculates ratios with"| Factor
    LocalDiff -->|"provides helper UI"| CIDABinDiff
```

The `CBinDiff` class in `diaphora.py` serves as the core diffing engine [diaphora.py:352-353](), while platform-specific functionality is implemented through extension classes like `CIDABinDiff` in `diaphora_ida.py`.

Sources: [diaphora.py:38-96](), [diaphora_plugin.py:28-29](), [diaphora_plugin.py:40-41]()

## Binary Diffing Workflow

Diaphora follows a systematic workflow, beginning with database export and ending with results presentation.

```mermaid
flowchart TD
    Start([Start]) --> Export["Export Binary Information"]
    Export --> DB1["Primary SQLite DB (current IDB)"]
    Export --> DB2["Secondary SQLite DB (other binary)"]
    DB1 --> Attach["CBinDiff.attach_database()"]
    DB2 --> Attach
    
    Attach --> DiffProcess["Standard Diffing Process"]
    
    subgraph DiffProcess ["Standard Diffing Process"]
        direction TB
        BestMatches["find_equal_matches()"] --> PartialMatches["find_partial_matches()"]
        PartialMatches --> UnreliableMatches["find_unreliable_matches()"]
        UnreliableMatches --> Unmatched["find_unmatched()"]
    end
    
    DiffProcess --> Results["Organize results in Match Categories"]
    Results --> Display["CChooser UI (diaphora.py)"]
    
    Display --> UserActions{User Actions}
    UserActions --> |"View Diffs"| CHtmlViewer["CHtmlViewer (extras/diaphora_local.py)"]
    UserActions --> |"Import Metadata"| CIDABinDiff["CIDABinDiff.import_definitions()"]
```

For details on the pipeline, see [Architecture Overview](#1.2).

Sources: [diaphora.py:213-216](), [diaphora.py:476-477](), [diaphora.py:2370-2515](), [diaphora_plugin.py:44-55]()

## Core Components

### Core Diffing Engine
The heart of Diaphora is the `CBinDiff` class. It manages databases, executes SQL queries for heuristic matching, calculates similarity ratios using tools like `SequenceMatcher` [diaphora.py:42-49](), and organizes the results.

### Heuristic-Based Matching System
Diaphora applies different algorithms depending on the desired reliability level, categorized as:
- **Best Matches**: Highest confidence (e.g., exact bytes or name matches).
- **Partial Matches**: Medium confidence (e.g., structural similarity, CFG matches).
- **Unreliable Matches**: Speculative matches (e.g., similar call signatures).

Heuristics are defined in the `HEURISTICS` registry [diaphora.py:57-66](). For details, see [Features and Capabilities](#1.1).

### Machine Learning Integration
Diaphora can use machine learning to enhance accuracy. It utilizes a trained model (`diaphora-amalgamation-model.pkl`) and feature extraction via `get_model_comparison_data` [diaphora.py:53-54]().

## IDA Pro Integration

Diaphora integrates with IDA Pro via `diaphora_plugin.py`, which registers menu items and actions [diaphora_plugin.py:44-55](). It provides:
- **Custom Choosers**: `CChooser` for displaying results with color-coded ratios [diaphora.py:213-231]().
- **Diff Viewers**: Side-by-side assembly and pseudocode diffing using `CHtmlDiff` [extras/diaphora_local.py:56-115]().
- **Metadata Porting**: Tools to import structures, enums, and function definitions [diaphora_plugin.py:52]().

## Configuration System

Diaphora is highly configurable through `diaphora_config.py`. Key settings include performance thresholds, SQL backend tuning, and heuristic flags (e.g., `HEUR_FLAG_SLOW`, `HEUR_FLAG_UNRELIABLE`) [diaphora.py:57-63]().

## Summary

Diaphora is a powerful binary diffing tool that combines graph theory, assembly analysis, and machine learning to identify similarities between binaries. Its modular architecture allows it to function both as an interactive IDA plugin and an automated backend for batch diffing.

- For installation, see [Installation Guide](#1.3).
- For architecture details, see [Architecture Overview](#1.2).
- For feature lists, see [Features and Capabilities](#1.1).

Sources: [README.md:14-44](), [diaphora.py:100-101]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diaphora_config.py](diaphora_config.py)

</details>



This page documents the key features and capabilities of Diaphora, a sophisticated binary diffing tool that runs as an IDA plugin. It provides an overview of what Diaphora can do, how its various diffing mechanisms work, and what unique capabilities set it apart from other binary diffing solutions.

## Core Diffing Capabilities

Diaphora employs multiple techniques to compare binaries and identify similarities and differences between them:

```mermaid
flowchart TD
    subgraph "Binary Diffing Techniques"
        direction TB
        A["Binary Export to SQLite"] --> B["Matching Process"]
        
        subgraph "Matching Process"
            B1["Best Matches (Exact)"] --> B2["Partial Matches"]
            B2 --> B3["Unreliable Matches"]
            B3["Unreliable Matches"] --> B4["Machine Learning Refinement"]
        end
        
        B --> C["Results Analysis"]
        C --> D["Visualization & Import"]
    end
    
    subgraph "Matching Methods"
        M1["Structural Matching (KOKA Hash)"]
        M2["Instruction Sequence Matching"]
        M3["Call Graph Analysis"]
        M4["Hash-Based Matching (Primes/SPP)"]
        M5["Name-Based Matching"]
        M6["Pseudocode Comparison"]
        M7["Microcode Comparison"]
    end
    
    B --- M1
    B --- M2
    B --- M3
    B --- M4
    B --- M5
    B --- M6
    B --- M7
```

Sources: [README.md:15-31](), [diaphora_config.py:46-52]()

### Hierarchical Matching System

Diaphora uses a hierarchical approach to match functions, categorized by the reliability of the heuristic used:

1.  **Best Matches**: Identifies functions that are identical or nearly identical using strict criteria like exact hashes or highly unique structural features.
2.  **Partial Matches**: Finds functions with significant similarities but some differences, often identified by heuristics with a `DEFAULT_PARTIAL_RATIO` (default 0.5) [diaphora_config.py:137-137]().
3.  **Unreliable Matches**: Detects less reliable similarities using more lenient criteria, controlled by the `DIFFING_ENABLE_UNRELIABLE` setting [diaphora_config.py:46-46]().
4.  **Machine Learning Refinement**: Optionally applies machine learning to improve matching accuracy by analyzing features like basic block counts and instruction complexity.

Sources: [diaphora_config.py:46-52](), [diaphora_config.py:137-142]()

### Matching Methods

Diaphora employs diverse matching methods to identify similarities:

| Method | Description | Use Case |
|--------|-------------|----------|
| **Hash-Based** | Compares cryptographic and fuzzy hashes (MD-Index, SPP) of function contents. | Detecting exact or near-exact matches. |
| **Structural** | Analyzes function control flow graphs using the KOKA (Koret-Karamitas) algorithm. | Finding structurally similar functions across architectures. |
| **Instruction Sequence** | Compares instruction sequences and patterns, often ignoring specific register names. | Identifying similar code logic with minor compiler variations. |
| **Call Graph** | Analyzes function call relationships and "Local Affinity" [diaphora_config.py:123-124](). | Finding similar code by its calling context. |
| **Name-Based** | Matches functions by name, with options to ignore sub-routine prefixes [diaphora_config.py:50-51](). | Quick identification of unchanged functions. |
| **Pseudocode** | Compares decompiled C-like code using cleaning regexes like `CLEANING_CMP_REPS` [diaphora_config.py:152-155](). | Finding logic similarities despite assembly differences. |
| **Microcode** | Compares IDA's internal microcode representation [diaphora_config.py:58-58](). | Detecting similarities at a deeper level of abstraction. |

Sources: [README.md:21-42](), [diaphora_config.py:123-155]()

## Visualization Capabilities

Diaphora provides multiple ways to visualize and understand differences between binaries:

```mermaid
flowchart TB
    subgraph "Visualization Types"
        V1["Assembly Diff View"]
        V2["Pseudocode Diff View"]
        V3["Graph Diff View"]
        V4["Microcode Diff View"]
        V5["Call Graph Context View"]
        V6["Patch Analysis View"]
    end
    
    subgraph "Function Choosers"
        C1["Best Matches (0xffff99)"]
        C2["Partial Matches (0x99ff99)"]
        C3["Unreliable Matches (0x9999ff)"]
        C4["Unmatched Functions"]
    end
    
    C1 --> V1
    C1 --> V2
    C1 --> V3
    
    C2 --> V1
    C2 --> V2
    
    C3 -.-> V1
```

Sources: [diaphora_config.py:34-42](), [README.md:97-123]()

### Diffing Views

1.  **Assembly Diffing**: Highlights differences in assembly code. It uses specific colors like `DIFF_COLOR_ADDED` (#aaffaa) and `DIFF_COLOR_SUBTRACTED` (#ffaaaa) [diaphora_config.py:27-29]().
2.  **Pseudocode Diffing**: Compares decompiled C-like code with syntax highlighting [README.md:41-41]().
3.  **Graph Diffing**: Visualizes control flow differences in graph form, highlighting matched blocks in white (`GRAPH_BBLOCK_MATCH_PERFECT`) and modified ones in yellow (`GRAPH_BBLOCK_MATCH_PARTIAL`) [diaphora_config.py:39-41]().
4.  **Microcode Diffing**: Compares IDA's internal intermediate representation in a graph view [README.md:97-99]().

Sources: [diaphora_config.py:27-41](), [README.md:97-103]()

## Advanced Analysis Features

### Vulnerability and Patch Analysis
Diaphora is specifically designed for security researchers to perform patch diffing. It can identify fixed vulnerabilities by detecting changes in signedness, bounds checks, or size validations [README.md:85-95]().

### Parallel and Batch Diffing
To handle large binaries, Diaphora supports parallel diffing [README.md:38-38](). It also allows for batch automation, enabling the processing of multiple binary versions without manual intervention [README.md:28-28]().

### Compilation Unit Analysis
Diaphora can group functions by their original source file (compilation unit). This is controlled by the `EXPORTING_COMPILATION_UNITS` setting [diaphora_config.py:84-84](). This helps in identifying module boundaries and improves matching accuracy by limiting the search space to relevant units.

## Performance Features

Diaphora includes several optimizations for large-scale analysis:

*   **SQLite Backend**: All exported data is stored in SQLite. Performance is tuned using `SQLITE_JOURNAL_MODE = "WAL"` and `SQLITE_PRAGMA_SYNCHRONOUS = "1"` [diaphora_config.py:95-98]().
*   **Threshold-Based Heuristics**: Slow heuristics are automatically disabled for binaries exceeding `MIN_FUNCTIONS_TO_DISABLE_SLOW` (default 4001) [diaphora_config.py:71-71]().
*   **Stripped Binary Speedup**: When diffing the same binary where only symbols are removed, Diaphora uses an address-based speedup if more than 99% of functions match by address [diaphora_config.py:160-160]().

Sources: [diaphora_config.py:71-98](), [diaphora_config.py:160-164]()

## Unique Differentiators

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Struct/Enum Porting** | Ability to port structs, enums, unions, and typedefs [README.md:34-34](). | Preserves complex type information across binaries. |
| **Microcode Support** | Uses Hex-Rays microcode for diffing [README.md:37-37](). | Bypasses many assembly-level obfuscations or compiler variations. |
| **Pseudo-code Patches** | Generation of patches based on decompiled code [README.md:40-40](). | Simplifies the understanding of logic-level security fixes. |
| **LFA Heuristics** | Local Function Affinity heuristics for gaps [diaphora_config.py:123-124](). | Matches functions in small "gaps" between already matched code. |

Sources: [README.md:32-42](), [diaphora_config.py:123-125]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diaphora.py](diaphora.py)
- [diaphora_ida.py](diaphora_ida.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



This page provides a high-level overview of Diaphora's architecture, component relationships, and the fundamental mechanics of the binary diffing system. It explains the "export-then-diff" pipeline, the relationship between the core engine and disassembler integrations, and the plugin system.

## System Purpose and Scope

Diaphora is a binary diffing tool that identifies similarities and differences between executable files. Its architecture is designed to support both stand-alone operation (via pre-exported databases) and integration with IDA Pro for interactive binary analysis. The system uses a combination of heuristic algorithms, SQL-based matching techniques, and optionally machine learning to match functions between binaries.

## Core Architectural Components

Diaphora follows a decoupled architecture where the logic for extracting data from a binary (Exporting) is separated from the logic used to compare two data sets (Diffing).

**Diagram: Diaphora Core Architecture**
```mermaid
graph TD
    subgraph "Core Binary Diffing Engine"
        CBinDiff["CBinDiff (diaphora.py)"]
        Heuristics["Heuristic System (diaphora_heuristics.py)"]
        Config["Configuration System (diaphora_config.py)"]
        Database["Database Layer (db_support/schema.py)"]
        ML["Machine Learning (ml/basic_engine.py)"]
    end
    
    subgraph "IDA Pro Integration"
        CIDABinDiff["CIDABinDiff (diaphora_ida.py)"]
        UI["UI Components (diaphora_ida.py)"]
        IdaExport["Binary Export (CIDABinDiff.export_database)"]
        IdaImport["Results Import (diaphora_ida.py)"]
    end
    
    subgraph "Utility Systems"
        Threads["Threading Support (jkutils/threads.py)"]
        FuzzyHash["Fuzzy Hashing (jkutils/kfuzzy.py)"]
        GraphHash["Graph Hashing (jkutils/graph_hashes.py)"]
    end
    
    CBinDiff --> Heuristics
    CBinDiff --> Config
    CBinDiff --> Database
    CBinDiff --> ML
    CBinDiff --> Threads
    CBinDiff --> FuzzyHash
    CBinDiff --> GraphHash
    
    CIDABinDiff -- "Inherits from" --> CBinDiff
    CIDABinDiff --> UI
    CIDABinDiff --> IdaExport
    CIDABinDiff --> IdaImport
```
Sources: [diaphora.py:352-480](), [diaphora_ida.py:327-357](), [diaphora_ida.py:1186-1188]()

The architecture is centered around two primary classes:

1.  **`CBinDiff` (Core Engine)**: Defined in `diaphora.py`, this is the central class that performs binary differencing operations. It manages SQLite database connections, executes SQL queries for matching functions, and coordinates all subsystems. [diaphora.py:352-355]()
2.  **`CIDABinDiff` (IDA Integration)**: Defined in `diaphora_ida.py`, this class inherits from `CBinDiff`. It adds IDA-specific logic for exporting binary data (instructions, basic blocks, pseudocode) and implements the PySide/Qt-based UI components. [diaphora_ida.py:327-330]()

## Class Hierarchy and Data Flow

The "Export-then-Diff" pipeline is the fundamental workflow. Data is first extracted into a SQLite schema, and then the diffing engine performs cross-database joins to identify matches.

**Diagram: Key Classes and Inheritance**
```mermaid
classDiagram
    class CBinDiff {
        +sqlite3 db_main
        +sqlite3 db_diff
        +list all_matches
        +open_db(dbname)
        +attach_database(dbname)
        +run_heuristics_for_category(category)
        +add_matches_from_query(query, category)
        +diff()
    }
    
    class CIDABinDiff {
        +export_database(filename)
        +import_definitions()
        +show_asm_diff(ea1, ea2)
        +show_pseudo_diff(ea1, ea2)
    }
    
    class CChooser {
        +list items
        +add_item(item)
    }
    
    class CDiaphoraChooser {
        +OnCommand(id)
    }
    
    class CIDAChooser {
        +OnGetLine(n)
        +OnSelectLine(n)
    }
    
    CBinDiff <|-- CIDABinDiff
    CChooser <|-- CDiaphoraChooser
    CDiaphoraChooser <|-- CIDAChooser
```
Sources: [diaphora.py:213-217](), [diaphora.py:352-360](), [diaphora_ida.py:327-335](), [diaphora_ida.py:706-710]()

### The Export-then-Diff Pipeline
1.  **Export**: `CIDABinDiff.export_database` iterates through all functions in the current IDB. It populates tables such as `functions`, `instructions`, and `basic_blocks`. [diaphora_ida.py:1186-1250]()
2.  **Diff**: Once two databases are available, `CBinDiff.diff()` is called. It uses `attach_database` to join the two SQLite files. [diaphora.py:3825-3850]()
3.  **Heuristics**: The engine iterates through the `HEURISTICS` registry, executing SQL queries that look for similarities (e.g., same MD-Index, same graph hash). [diaphora.py:3517-3530]()

## Binary Diffing Workflow

**Diagram: Binary Diffing Process**
```mermaid
flowchart TD
    Start([Start]) --> Export["Export Binaries to SQLite (CIDABinDiff.export_database)"]
    Export --> DB1[(Primary SQLite DB)]
    Export --> DB2[(Secondary SQLite DB)]
    
    DB1 --> Attach["CBinDiff.attach_database()"]
    DB2 --> Attach
    
    Attach --> RunBest["Run 'Best' Heuristics"]
    
    RunBest --> MatchedFuncs1["Best Matches"]
    MatchedFuncs1 --> RunPartial["Run 'Partial' Heuristics"]
    RunPartial --> MatchedFuncs2["Partial Matches"]
    MatchedFuncs2 --> RunUnreliable["Run 'Unreliable' Heuristics"]
    RunUnreliable --> MatchedFuncs3["Unreliable Matches"]
    
    MatchedFuncs3 --> ML{"Use ML? (config.ML_USE_TRAINED_MODEL)"}
    ML -- Yes --> ApplyML["ml.basic_engine.get_model_comparison_data()"]
    ML -- No --> Display
    ApplyML --> Display
    
    Display["Display Results (CIDAChooser)"] --> UserActions["User Actions"]
    
    UserActions --> DiffAsm["Diff Assembly (extras/diaphora_local.py)"]
    UserActions --> DiffPseudo["Diff Pseudocode (CIDABinDiff.show_pseudo_diff)"]
    UserActions --> Import["Import Matches (CIDABinDiff.import_definitions)"]
```
Sources: [diaphora.py:3517-3865](), [diaphora_ida.py:1186-1188](), [diaphora_ida.py:1452-1595](), [diaphora_config.py:205-210]()

## Heuristics and Plugin System

The matching logic is abstracted into a heuristic system. Each heuristic is a discrete unit of logic (usually a SQL query) that attempts to link a function in the "primary" database to one in the "secondary" database.

*   **Heuristic Registry**: Found in `diaphora_heuristics.py`, the `HEURISTICS` list defines the order and type of matching. [diaphora_heuristics.py:87-100]()
*   **Categories**: Heuristics are categorized as `Best`, `Partial`, or `Unreliable` based on their likelihood of false positives. [diaphora_heuristics.py:57-65]()
*   **SQL-Centric**: Most heuristics are implemented as complex SQL `SELECT` statements that join the `functions` table of both databases. [diaphora_heuristics.py:115-150]()

## Extension and Hooks

Diaphora supports customization through a hooks system, allowing users to intercept the export or diffing process without modifying core files.

*   **Hooks**: Users can define a script containing a `DiaphoraHooks` class. The engine checks for these hooks during key lifecycle events like `before_export_function` or `on_match`. [diaphora.py:503-544]()
*   **Configuration**: `diaphora_config.py` contains global settings that control the behavior of both `diaphora.py` and `diaphora_ida.py`, such as `MAX_MATCHES_PER_ENTITY` or `RELAXED_RATIO`. [diaphora_config.py:1-150]()

## Threading Architecture

To handle large binaries, Diaphora parallelizes both exporting and diffing tasks.

*   **Worker Threads**: The `threads_apply` utility is used to distribute function analysis across multiple cores. [diaphora.py:560-570]()
*   **Database Concurrency**: Each worker thread typically maintains its own SQLite connection to avoid locking issues during heavy write operations (Exporting). [diaphora.py:415-420]()

Sources: [diaphora.py:71-73](), [jkutils/threads.py]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)
- [requirements.txt](requirements.txt)

</details>



This guide provides instructions for installing Diaphora, a binary diffing tool that works with IDA Pro. Diaphora version 3.4 supports IDA versions 7.4 through 9.4 and requires Python 3.x.

## Prerequisites

Before installing Diaphora, ensure you have the following requirements:

- **IDA Pro**: Version 7.4 or higher (supports up to 9.4) [README.md:15-17](), [ida-plugin.json:13-17]()
- **Python**: Version 3.x (tested up to 3.11) [README.md:17-17]()
- **Dependencies**: The following Python packages are required for full functionality, including Machine Learning heuristics:
  - `cdifflib`
  - `scikit-learn`
  - `joblib`
  - `pandas`
  - `numpy`

Sources: [README.md:15-17](), [requirements.txt:1-5](), [ida-plugin.json:13-17]()

## Installation Methods

### Hex-Rays Plugin Manager (Recommended)
The easiest way to install Diaphora is using the Hex-Rays `hcli` tool:

```bash
hcli plugin install https://github.com/joxeankoret/diaphora/archive/refs/tags/3.4.0.zip
```

Sources: [README.md:9-11]()

### Manual Plugin Installation
To integrate Diaphora into the IDA Pro UI manually:

1. Copy `plugins/diaphora_plugin.py` and `plugins/diaphora_plugin.cfg` to your IDA `plugins` directory. [README.md:49-49]()
2. Edit `diaphora_plugin.cfg` and set the `path` value to the directory where you downloaded the full Diaphora source code. [README.md:50-50]()

### Script-Based Usage (No Installation)
Diaphora requires no formal installation to run. You can simply:
- Run `diaphora.py` from within IDA Pro (Alt+F7) to export or diff. [README.md:47-47]()
- Run `diaphora.py` from the command line to diff already exported SQLite databases. [README.md:47-47]()

## Implementation and Data Flow

The installation registers several actions into the IDA UI via the `CDiaphoraPlugin` class.

### Plugin Registration Flow
The following diagram illustrates how the `CDiaphoraPlugin` maps IDA UI actions to the underlying `diaphora_ida` implementation.

**IDA Plugin Integration Architecture**
```mermaid
graph TD
    subgraph "IDA Pro Space"
        Entry["PLUGIN_ENTRY()"] --> Plugin["CDiaphoraPlugin"]
        Plugin --> Init["init()"]
        Plugin --> Run["run()"]
    end

    subgraph "diaphora_plugin.py"
        Init --> Reg["ida_kernwin.register_action()"]
        Reg --> Menu["diaphora_menu"]
        Action["CDiaphoraAction"] --> Activate["activate()"]
    end

    subgraph "diaphora_ida.py"
        Activate --> Export["main()"]
        Activate --> Show["show_choosers()"]
        Activate --> Load["load_results()"]
        Activate --> ImpDefs["import_definitions()"]
    end

    subgraph "extras/diaphora_local.py"
        Activate --> LocalDiff["run_local_diff()"]
    end

    Menu -.-> Action
```
Sources: [diaphora_plugin.py:44-55](), [diaphora_plugin.py:71-116](), [diaphora_plugin.py:36-41]()

### Data Flow: Installation to Execution
When a user triggers an action (e.g., "Diff or export"), the plugin delegates execution to `diaphora_ida`.

| UI Action | Code Entity | Functionality |
| :--- | :--- | :--- |
| `diaphora:export` | `diaphora_ida.main` | Launches the exporter/diffing setup form. |
| `diaphora:show` | `diaphora_ida.show_choosers` | Opens the results choosers (Best, Partial, etc.). |
| `diaphora:imp_defs` | `diaphora_ida.import_definitions` | Imports structs, enums, and types. |
| `diaphora:local_diff` | `extras.diaphora_local.main` | Performs a quick diff of the current function. |

Sources: [diaphora_plugin.py:44-55](), [extras/diaphora_local.py:48-53]()

## Advanced Installation: ML Dependencies
Diaphora uses Machine Learning for advanced function matching. While optional, these require the libraries listed in `requirements.txt`.

**ML Component Integration**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["requirements.txt"]
    end

    subgraph "Code Entity Space"
        SKL["scikit-learn"]
        PD["pandas"]
        NP["numpy"]
        
        CBinDiff["CBinDiff (diaphora.py)"]
        BasicEngine["basic_engine.py"]
        Model["diaphora-amalgamation-model.pkl"]
    end

    Req --> SKL
    Req --> PD
    Req --> NP

    SKL -.-> BasicEngine
    PD -.-> BasicEngine
    NP -.-> BasicEngine
    
    BasicEngine --> CBinDiff
    Model --> CBinDiff
```
Sources: [requirements.txt:1-5](), [README.md:32-42]()

## Troubleshooting
- **Python Version**: Ensure IDA is using Python 3. Diaphora 3.4 will not run on Python 2.7. [README.md:17-17]()
- **Path Configuration**: If using the plugin, verify that `diaphora_plugin.cfg` contains the absolute path to the Diaphora folder, or `import diaphora_ida` will fail. [diaphora_plugin.py:27-28]()
- **Pygments**: For syntax highlighting in pseudocode diffs, the `pygments` library is utilized by `extras/diaphora_local.py`. [extras/diaphora_local.py:37-40]()

Sources: [README.md:15-17](), [diaphora_plugin.py:27-28](), [extras/diaphora_local.py:37-40]()

---

# Page: Core Binary Diffing Engine

# Core Binary Diffing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db_support/__init__.py](db_support/__init__.py)
- [db_support/schema.py](db_support/schema.py)
- [diaphora.py](diaphora.py)

</details>



This document describes the central component of Diaphora responsible for comparing binary files and identifying similarities and differences between functions. The Core Binary Diffing Engine implements a comprehensive system for analyzing, comparing, and matching functions across different binaries using heuristic techniques, SQL queries, and optionally machine learning.

## Architecture Overview

The Core Binary Diffing Engine is built around the `CBinDiff` class, which coordinates the entire diffing process and integrates with various subsystems.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Binary Diffing Engine"
        CBinDiff["CBinDiff Class"]
        DBHandler["Database Handler"]
        HeurRunner["Heuristics Runner"]
        MatchManager["Match Management"]
        DeepComp["Deep Comparison"]
        MLIntegration["Machine Learning"]
    end
    
    CBinDiff --> DBHandler
    CBinDiff --> HeurRunner
    CBinDiff --> MatchManager
    CBinDiff --> DeepComp
    CBinDiff --> MLIntegration
    
    HeurRunner --> Heuristics["HEURISTICS Registry"]
    DBHandler --> SQLite["SQLite Databases"]
    MLIntegration --> Model["diaphora-amalgamation-model.pkl"]
    
    CBinDiff --> Hooks["Extension Hooks"]
    CBinDiff --> Threads["jkutils.threads"]
```

**Sources:** [diaphora.py:352-471](), [diaphora.py:593-640]()

---

## Child Pages

### [CBinDiff Class](#2.1)
The `CBinDiff` class in `diaphora.py` is the central component that implements the binary diffing functionality. It manages state, similarity metrics (such as `check_ratio`, `deep_ratio`, and `MD-Index`), and the match category system.
For details, see [CBinDiff Class](#2.1).

**Sources:** [diaphora.py:352-471]()

### [Diffing Process](#2.2)
The complete binary diffing process follows a multi-stage workflow. It progresses from database attachment through tiered heuristic execution (Best, Partial, Unreliable), ratio calculation, and final result export. It includes specialized logic for "dirty" heuristics like `search_just_stripped_binaries` and `search_patchdiff_with_symbols`.
For details, see [Diffing Process](#2.2).

**Sources:** [diaphora.py:3726-3861](), [diaphora.py:2370-2379]()

### [Database Schema](#2.3)
Diaphora uses a structured SQLite schema to store binary metadata. This includes tables for `functions`, `instructions`, `basic_blocks`, `bb_relations`, `callgraph`, `constants`, and `compilation_units`. The engine relies heavily on indices defined in `db_support/schema.py` for performance.
For details, see [Database Schema](#2.3).

**Sources:** [db_support/schema.py:23-118]()

---

## Key Concepts

### Match Management
Matches are stored in three categories based on confidence, defined by heuristics in `diaphora_heuristics.py`:

| Category | Description | Confidence Level |
|----------|-------------|-----------------|
| **Best** | Perfect or near-perfect matches (e.g., same `bytes_hash` or `pseudocode_hash1`) | High (≈100%) |
| **Partial** | Functions with significant similarities (e.g., similar `md_index` or `pseudocode_primes`) | Medium (≥70%) |
| **Unreliable** | Potential matches with lower confidence or small function sizes | Low (≥50%) |

**Sources:** [diaphora.py:1524-1535](), [diaphora.py:1709-1756](), [diaphora_heuristics.py:56-66]()

### Function Comparison Mechanism
The engine uses a sophisticated comparison algorithm to calculate a similarity ratio between two functions.

```mermaid
flowchart TD
    Start([Compare Functions]) --> BytesHash{"Same bytes_hash?"}
    BytesHash -- Yes --> ReturnPerfect["Return 1.0 (Perfect Match)"]
    BytesHash -- No --> CheckAST["Check ast_ratio"]
    
    CheckAST -- Perfect --> ReturnAST["Return 1.0"]
    CheckAST -- Not Perfect --> CheckPseudo["Check pseudocode similarity"]
    
    CheckPseudo -- Perfect --> ReturnPseudo["Return 1.0"]
    CheckPseudo -- Not Perfect --> CheckAssembly["Check assembly similarity"]
    
    CheckAssembly -- Perfect --> ReturnAsm["Return 1.0"]
    CheckAssembly -- Not Perfect --> CheckMDIndex["Check md_index"]
    
    CheckMDIndex -- Same --> AddScore["Add Score"]
    CheckMDIndex -- Different --> CheckMicrocode["Check microcode_spp"]
    
    CheckMicrocode -- Perfect --> ReturnMicro["Return 1.0"]
    CheckMicrocode -- Not Perfect --> CombineScores["Combine All Scores"]
    
    AddScore --> CombineScores
    CombineScores --> ApplyDeepRatio["Apply deep_ratio"]
    ApplyDeepRatio --> ReturnFinal["Return Final Ratio"]
```

**Sources:** [diaphora.py:1797-1928](), [diaphora.py:1929-2007]()

### Performance Optimization
The Core Binary Diffing Engine employs several techniques to optimize performance:
1.  **Multi-threading**: The engine uses `threads_apply()` from `jkutils.threads` to execute heuristics in parallel. [diaphora.py:73-73](), [diaphora.py:1612-1703]()
2.  **Caching**: Function comparison results are cached in `ratios_cache` to avoid redundant calculations. [diaphora.py:383-464]()
3.  **SQL Optimization**: Uses specific indices for `md_index`, `pseudocode_primes`, and `kgh_hash` to speed up joins between the two databases. [db_support/schema.py:23-65]()

**Sources:** [diaphora.py:383-464](), [db_support/schema.py:23-65]()

---

# Page: CBinDiff Class

# CBinDiff Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora.py](diaphora.py)

</details>



## Purpose and Scope

The `CBinDiff` class is the core engine of the Diaphora binary diffing system, responsible for implementing fundamental binary comparison algorithms and managing the diffing workflow. This class provides the foundation for identifying similarities and differences between binary files independently of any specific disassembler platform. For IDA Pro integration specifically, see [CIDABinDiff Class](#4.1).

Sources: [diaphora.py:352-3861]()

## Overview and Architecture

The `CBinDiff` class serves as the central component in Diaphora's architecture, interacting with the database layer, implementing multiple heuristic algorithms, and coordinating the entire binary diffing process.

### Code Entity Relationship Diagram
This diagram maps the `CBinDiff` class to the primary data entities it manipulates during a diffing session.

```mermaid
classDiagram
    class CBinDiff {
        +dict names
        +dict dbs_dict
        +dict all_matches
        +dict matched_primary
        +dict matched_secondary
        +int timeout
        +bool unreliable
        +bool relaxed_ratio
        +bool experimental
        +__init__(db_name, chooser)
        +diff(db)
        +find_equal_matches()
        +run_heuristics_for_category()
        +check_ratio()
        +save_results()
    }

    CBinDiff --> CChooser : "creates result views"
    CBinDiff --> "sqlite3.Connection" : "manages DB sessions"
    CBinDiff --> "diaphora_heuristics.HEURISTICS" : "iterates and executes"
    CBinDiff --> "ml.basic_engine" : "predicts similarity"

    class CChooser {
        +list items
        +add_item()
        +show()
    }

    class "sqlite3.Connection" {
        "functions table"
        "basic_blocks table"
        "instructions table"
    }

    class "diaphora_heuristics.HEURISTICS" {
        "Best matches"
        "Partial matches"
        "Unreliable matches"
    }
```

Sources: [diaphora.py:352-446](), [diaphora.py:3726-3861](), [diaphora_heuristics.py:56-66]()

## Initialization and Configuration

The `CBinDiff` constructor initializes the diffing engine with various parameters and configurations. It sets up data structures for storing matched functions, database connections, and configures the diffing behavior based on environment variables or default settings.

```mermaid
flowchart TD
    A["CBinDiff.__init__()"] --> B["Initialize data structures"]
    B --> C["Open database connection"]
    C --> D["Load configuration parameters"]
    D --> E["Set diffing behavior flags"]
    E --> F["Create result choosers"]
    
    subgraph "Configuration Parameters (diaphora_config.py)"
        G["timeout"]
        H["unreliable"]
        I["relaxed_ratio"]
        J["experimental"]
        K["slow_heuristics"]
        L["use_trained_model"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
```

Key configuration parameters include:
- `timeout`: Maximum time limit for heuristic execution [diaphora.py:404]().
- `unreliable`: Whether to enable unreliable heuristics [diaphora.py:405]().
- `relaxed_ratio`: Whether to use relaxed comparison ratios [diaphora.py:406]().
- `experimental`: Whether to enable experimental features [diaphora.py:407]().
- `slow_heuristics`: Whether to enable computationally intensive heuristics [diaphora.py:409]().
- `use_trained_model`: Whether to use machine learning for match improvement [diaphora.py:410]().

Sources: [diaphora.py:357-470](), [diaphora.py:534-544]()

## Database Management

The `CBinDiff` class interacts with SQLite databases to store and retrieve binary information during the diffing process.

### Database Schema and Attachment

The class includes methods to create the necessary database schema and indices. It uses the `attach_database` method to link the "secondary" binary database to the "primary" one for cross-database SQL queries.

```mermaid
flowchart TD
    A["create_schema()"] --> B["Create tables (functions, instructions, etc.)"]
    B --> C["Initialize version information"]
    
    D["create_indices()"] --> E["Create indices for optimization"]
    E --> F["Run ANALYZE on database"]
    
    G["attach_database()"] --> H["ATTACH DATABASE 'secondary' AS 'diff'"]
    
    I["equal_db()"] --> J["Compare DB hashes/properties"]
```

Sources: [diaphora.py:594-666](), [diaphora.py:545-562]()

### Function Data Storage

The class provides comprehensive methods to save function data, including:
- Function properties (name, size, complexity, etc.) [diaphora.py:680-720]().
- Basic blocks and their relationships [diaphora.py:840-870]().
- Assembly and pseudocode instructions [diaphora.py:730-760]().
- Microcode (when available) [diaphora.py:780-800]().

Sources: [diaphora.py:1051-1156](), [diaphora.py:680-870]()

## Diffing Workflow

The main diffing process is orchestrated by the `diff()` method, which manages the full diffing workflow from initialization to results generation.

```mermaid
flowchart TD
    A["diff(db)"] --> B["Verify database compatibility"]
    B --> C["Compare call graphs (compare_callgraphs)"]
    C --> D["Find equal matches (find_equal_matches)"]
    
    D --> E{Apply dirty heuristics?}
    E -->|Yes| F["Apply specialized heuristics"]
    E -->|No| G["Run standard heuristics (run_heuristics_for_category)"]
    
    G --> H["Find best matches"]
    H --> I["Find partial matches"]
    I --> J["Apply machine learning (apply_machine_learning)"]
    J --> K["Find unreliable matches"]
    
    F --> L["Find remaining functions"]
    K --> L
    
    L --> M["Final pass processing"]
    M --> N["Find unmatched functions"]
    N --> O["Show results (show_results)"]
```

The diffing process follows these major phases:
1. Basic database compatibility checks [diaphora.py:3726-3740]().
2. Call graph comparison to estimate overall program similarity [diaphora.py:3745-3755]().
3. Finding identical functions (exact matches) [diaphora.py:3757-3765]().
4. Applying best match heuristics for high-confidence matches [diaphora.py:3767-3775]().
5. Finding partial matches for modified functions [diaphora.py:3777-3785]().
6. Applying machine learning to improve match quality [diaphora.py:3795-3805]().
7. Performing a final pass to clean up and finalize matches [diaphora.py:3820-3840]().

Sources: [diaphora.py:3726-3861]()

## Heuristic System

The `CBinDiff` class implements a sophisticated heuristic-based matching system to identify similarities between functions.

### Heuristic Categories

Heuristics are organized into different categories based on their reliability:

| Category | Description | Confidence Level |
|----------|-------------|-----------------|
| Best | High-confidence matching techniques | Very High |
| Partial | Matches with good confidence but not 100% certainty | Medium to High |
| Unreliable | Matches with lower confidence, but still useful | Low to Medium |

```mermaid
flowchart TD
    A["run_heuristics_for_category()"] --> B["Filter HEURISTICS by category"]
    B --> C["Apply hooks (on_heuristic_start)"]
    C --> D["Run selected heuristics"]
    
    subgraph "Matching Logic"
        E["add_matches_from_query()"]
        F["add_matches_from_query_ratio()"]
    end
    
    D --> G["jkutils.threads.threads_apply()"]
    G --> H["Execute SQL queries in parallel"]
    H --> I["add_match() to result sets"]
```

Sources: [diaphora.py:1612-1703](), [diaphora_heuristics.py:56-66]()

## Similarity Calculation

A critical component of the `CBinDiff` class is its ability to calculate similarity ratios between functions. This is primarily implemented through the `check_ratio()` method.

### Similarity Metrics

The class uses multiple metrics to determine similarity:

| Metric | Description | Code Symbol |
|--------|-------------|-------------|
| Bytes hash | MD5/SHA256 of the function's bytes | `hash` [diaphora.py:1805]() |
| Pseudocode | Fuzzy matching of decompiled code | `pseudocode` [diaphora.py:1820]() |
| Assembly | Comparing cleaned assembly listings | `assembly` [diaphora.py:1815]() |
| AST primes | Comparing abstract syntax tree representations | `primes_sum` [diaphora.py:1840]() |
| MD-Index | Comparing metadata indices | `md_index` [diaphora.py:1850]() |

```mermaid
flowchart TD
    A["check_ratio()"] --> B{Bytes hash equal?}
    B -->|Yes| C["Return 1.0"]
    B -->|No| D["Check multiple metrics"]
    
    D --> E["Compare pseudocode (SequenceMatcher)"]
    D --> F["Compare assembly (SequenceMatcher)"]
    D --> G["Compare AST primes (ast_ratio)"]
    D --> H["Compare MD indices (difference_ratio)"]
    
    E --> J["Calculate max ratio"]
    F --> J
    G --> J
    H --> J
    
    J --> K["Apply deep_ratio() for verification"]
    K --> L["Return final ratio"]
```

Sources: [diaphora.py:1797-1928](), [diaphora.py:2907-2995](), [diaphora.py:166-177]()

## Machine Learning Integration

The `CBinDiff` class integrates machine learning capabilities to enhance matching accuracy through the `apply_machine_learning()` method.

```mermaid
flowchart TD
    A["apply_machine_learning()"] --> B{ML_AVAILABLE?}
    B -->|Yes| C["get_model_comparison_data()"]
    C --> D["classifier.predict_proba()"]
    D --> E["Threshold check (0.5)"]
    E --> F["add_match() if high probability"]
```

The ML integration uses features extracted from functions, including graph metrics (nodes, edges, complexity) and semantic representations (primes).

Sources: [diaphora.py:3694-3714](), [ml/basic_engine.py:54-120]()

## Results Management

The `CBinDiff` class organizes diffing results into categories and provides methods to save these results to a SQLite database.

### Result Categories

Results are organized into several `CChooser` instances:
- **Best matches**: High-confidence matches (ratio = 1.0) [diaphora.py:2518]().
- **Partial matches**: Good matches (ratio >= 0.5 but < 1.0) [diaphora.py:2519]().
- **Unreliable matches**: Lower confidence matches [diaphora.py:2520]().
- **Unmatched functions**: Functions with no matches in either binary [diaphora.py:2524-2525]().

Sources: [diaphora.py:2516-2530](), [diaphora.py:2532-2588]()

## Advanced Features

### Hooks System
The class provides a hooks system that allows loading project-specific Python scripts to customize the diffing process via `load_hooks()` [diaphora.py:503-533]().

### Specialized Heuristics
The class includes specialized heuristics for specific diffing scenarios:
- **Patch diffing**: `search_patchdiff_with_symbols()` for analyzing different versions of the same binary [diaphora.py:3473-3519]().
- **Local affinity**: `find_locally_affine_functions()` for finding matches between already matched pairs [diaphora.py:3620-3653]().

Sources: [diaphora.py:503-533](), [diaphora.py:3473-3519](), [diaphora.py:3620-3653]()

---

# Page: Diffing Process

# Diffing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora.py](diaphora.py)
- [diaphora_config.py](diaphora_config.py)

</details>



The Diffing Process is the core operation of Diaphora that compares two binary files to identify matching and unmatched functions. This document explains the complete workflow of how Diaphora performs binary diffing, from database preparation to the presentation of results.

## Overview of the Diffing Workflow

Diaphora's diffing process follows a multi-stage approach that progressively applies various matching techniques with decreasing levels of confidence.

### System Flow: Natural Language to Code Entities
The following diagram bridges the high-level workflow to the specific Python methods and classes responsible for execution.

```mermaid
flowchart TD
    subgraph Preparation["Database Preparation"]
        DB1["Primary DB"]
        DB2["Secondary DB"]
        CBinDiff["CBinDiff.__init__"]
        Attach["CBinDiff.attach_database"]
    end

    subgraph Analysis["Diffing Analysis (CBinDiff.diff)"]
        direction TB
        CallGraph["CBinDiff.check_callgraph"]
        DirtyHeur["CBinDiff.apply_dirty_heuristics"]
        EqualMatches["CBinDiff.find_equal_matches"]
        Heuristics["CBinDiff.run_heuristics_for_category"]
        ML["CBinDiff.get_model_comparison_data"]
        Unmatched["CBinDiff.find_unmatched"]
    end

    subgraph Results["Results Processing"]
        CleanMatches["CBinDiff.cleanup_matches"]
        Save["CBinDiff.save_results"]
        Display["CChooser (UI)"]
    end

    DB1 --> CBinDiff
    DB2 --> Attach
    CBinDiff --> Attach
    Attach --> CallGraph
    CallGraph --> DirtyHeur
    DirtyHeur --> EqualMatches
    EqualMatches --> Heuristics
    Heuristics --> ML
    ML --> Unmatched
    Unmatched --> CleanMatches
    CleanMatches --> Save
    CleanMatches --> Display
```

Sources: [diaphora.py:1186-1204](), [diaphora.py:1489-1502](), [diaphora.py:1555-1592](), [diaphora.py:2370-2481]()

## Database Preparation

Before diffing begins, two SQLite databases must be prepared, each containing the function information extracted from a binary. The primary database is attached to the secondary (diff) database.

The `CBinDiff` class manages the connection. The primary database is opened during `__init__` [diaphora.py:1186-1204](), and the secondary database is attached using `attach_database()` [diaphora.py:1206-1245](). This attachment allows Diaphora to perform cross-database SQL joins, which is fundamental to its heuristic engine.

Sources: [diaphora.py:1186-1204](), [diaphora.py:1206-1245]()

## Call Graph Analysis

The first step in the diffing process is analyzing the call graphs of both binaries to determine structural similarity.

```mermaid
flowchart TB
    Start["CBinDiff.check_callgraph"]
    GetDiff["CBinDiff.get_callgraph_difference"]
    CompFact["Compare call graph factors"]
    CalcDiff["Calculate difference percentage"]
    Equal{"Equal call graphs?"}
    EqualLog["Log: Call graphs are 100% equal"]
    DiffLog["Log: Call graphs differ by X%"]
    End["End"]

    Start --> GetDiff
    GetDiff --> CompFact
    CompFact --> CalcDiff
    CalcDiff --> Equal
    Equal -->|Yes| EqualLog
    Equal -->|No| DiffLog
    EqualLog --> End
    DiffLog --> End
```

Sources: [diaphora.py:1440-1488]()

The call graph difference percentage is calculated by comparing the prime number representations (factors) of both call graphs [diaphora.py:1460-1480](). If the call graphs are identical, the binaries are likely structurally identical, which influences heuristic reliability.

## Optimization with Dirty Heuristics

Before running the comprehensive matching process, Diaphora attempts to use "dirty heuristics" (quick optimizations) via `apply_dirty_heuristics()` [diaphora.py:2787-2795]().

| Heuristic | Condition | Logic |
| :--- | :--- | :--- |
| **Stripped Binaries** | `search_just_stripped_binaries` | Matches functions by exact address if >99% match. [diaphora.py:2698-2742]() |
| **Patch Diffing** | `search_patchdiff_with_symbols` | Matches functions by name if names exist in both. [diaphora.py:2744-2795]() |

These optimizations avoid the overhead of heavy SQL queries when simple metadata matches suffice.

Sources: [diaphora.py:2698-2795]()

## Finding Equal Matches

The first formal matching step is `find_equal_matches()` [diaphora.py:1555-1592](). This uses a SQL `INTERSECT` query to find functions with identical properties:
- Address
- Mangled Name
- Node Count
- Bytes Hash

Functions matching these criteria are assigned a ratio of 1.0 and added to the "best" matches category [diaphora.py:1580-1590]().

Sources: [diaphora.py:1555-1592]()

## Heuristic-Based Matching System

The core of Diaphora is the tiered execution of heuristics defined in `diaphora_heuristics.py`.

### Heuristic Execution Process

Heuristics are executed via `run_heuristics_for_category()` [diaphora.py:1612-1703](). This method:
1. Iterates through the `HEURISTICS` registry [diaphora_heuristics.py:20-139]().
2. Filters based on flags like `HEUR_FLAG_SLOW` or `HEUR_FLAG_SAME_CPU` [diaphora.py:1635-1650]().
3. Prepares SQL queries using `get_query_fields()` [diaphora_heuristics.py:1120-1135]().
4. Dispatches to specific handlers like `add_matches_from_query_ratio_max()` [diaphora.py:2184-2258]().

### Ratio Calculation Logic
For every potential match, `check_ratio()` [diaphora.py:1797-1928]() and `deep_ratio()` [diaphora.py:2038-2108]() calculate the similarity.

```mermaid
flowchart TD
    Check["CBinDiff.check_ratio"]
    CompHash["Compare bytes_hash"]
    CompAST["CBinDiff.ast_ratio"]
    CompPseudo["CBinDiff.calculate_pseudocode_ratio"]
    CompAsm["CBinDiff.calculate_assembly_ratio"]
    CompMD["MD-Index Comparison"]
    MaxRatio["Return Max(All Ratios)"]
    
    Check --> CompHash
    CompHash -->|Equal| Return1["1.0"]
    CompHash -->|Different| CompAST
    CompAST --> CompPseudo
    CompPseudo --> CompAsm
    CompAsm --> CompMD
    CompMD --> MaxRatio
```

Sources: [diaphora.py:1797-1928](), [diaphora.py:2038-2108]()

The ratio calculation includes:
- **Assembly/Pseudocode Cleaning**: Strings like `loc_`, `sub_`, or `qword_` are stripped using regexes defined in `config.CLEANING_CMP_REPS` to improve fuzzy matching [diaphora_config.py:152-154]().
- **AST Ratio**: Uses prime factor difference ratios via `difference_ratio` [diaphora.py:166-176]().
- **MD-Index**: A structural metric based on the CFG complexity [diaphora.py:1921-1925]().

## Conflict Resolution and Cleanup

After heuristics run, `cleanup_matches()` [diaphora.py:1705-1756]() resolves conflicts. If a function in Binary A is matched to multiple functions in Binary B across different heuristics, Diaphora:
1. Sorts matches by ratio [diaphora.py:1710-1715]().
2. Keeps the match with the highest ratio.
3. Removes lower-quality duplicates from the internal state (`self.matched1`, `self.matched2`) [diaphora.py:1725-1740]().

Sources: [diaphora.py:1705-1756]()

## Machine Learning Enhancement

If `ML_AVAILABLE` is true, Diaphora invokes the machine learning engine [diaphora.py:54-55](). It uses `get_model_comparison_data()` to extract features from function pairs and applies a pre-trained model to validate or discover matches that traditional heuristics missed [ml/basic_engine.py:10-50]().

Sources: [diaphora.py:54-55](), [ml/basic_engine.py:10-50]()

## Final Export and Results

The process concludes with `find_unmatched()` [diaphora.py:2481-2514]() and `save_results()` [diaphora.py:2532-2587]().

1. **Unmatched Functions**: Functions present in one database but not the other are identified via SQL `EXCEPT` or `NOT IN` queries [diaphora.py:2485-2500]().
2. **Result Export**: The final state is written to a new SQLite database. This includes tables for `best_matches`, `partial_matches`, `unreliable_matches`, and `unmatched_functions` [diaphora.py:2550-2580]().

Sources: [diaphora.py:2481-2587]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db_support/__init__.py](db_support/__init__.py)
- [db_support/schema.py](db_support/schema.py)
- [diaphora.py](diaphora.py)

</details>



The Diaphora binary diffing system uses a SQLite database structure to store, retrieve, and compare binary information. This document describes the database schema that powers Diaphora's binary analysis capabilities.

For information about how the diffing process works, see [Diffing Process](2.2). For details on exporting data into the database format, see [Import and Export Features](4.3).

## Overview

Diaphora uses a relational database to store disassembled binary data in a structured format that facilitates efficient similarity analysis. Each binary file is exported to a separate SQLite database, and when performing a diff operation, one database is attached to another for cross-comparison.

The schema is optimized for:
1. Function-level matching and comparison
2. Basic block structural analysis
3. Instruction-level similarities
4. Call graph relationship analysis
5. Machine learning feature extraction

### System Mapping: Code Entities to Database Concepts

The following diagram bridges the natural language concepts of binary analysis with the specific SQLite table names and Python classes used in the implementation.

```mermaid
graph TD
    subgraph "Python Logic (diaphora.py / CIDABinDiff)"
        EX["Exporter Setup"]
        SF["save_function()"]
        SIB["save_instructions_to_database()"]
    end

    subgraph "Database Schema (db_support/schema.py)"
        TABLE_FUNC["functions table"]
        TABLE_PROG["program table"]
        TABLE_BB["basic_blocks table"]
        TABLE_INST["instructions table"]
        TABLE_CU["compilation_units table"]
    end

    EX --> |"Creates Metadata"| TABLE_PROG
    SF --> |"Populates"| TABLE_FUNC
    SF --> |"Populates"| TABLE_CU
    SIB --> |"Populates"| TABLE_BB
    SIB --> |"Populates"| TABLE_INST

    style TABLE_FUNC stroke-width:2px
    style TABLE_PROG stroke-width:2px
    style TABLE_BB stroke-width:2px
    style TABLE_INST stroke-width:2px
    style TABLE_CU stroke-width:2px
```

Sources: [db_support/schema.py:68-187](), [diaphora.py:594-611]()

## Main Database Tables

The database schema consists of multiple interconnected tables defined in `db_support/schema.py` that represent different aspects of binary analysis:

| Table | Purpose |
|-------|---------|
| `functions` | Stores detailed information about functions including name, size, assembly, pseudocode, and various hashes (KGH, MD-Index, SPP). |
| `program` | Contains program-level metadata including processor type, MD5 hash, and global callgraph primes. |
| `instructions` | Stores individual assembly instructions with addresses, mnemonics, and comments. |
| `basic_blocks` | Represents basic blocks (sequential code blocks). |
| `bb_relations` | Defines parent-child relationships (edges) between basic blocks. |
| `callgraph` | Stores function caller-callee relationships. |
| `constants` | Stores constants referenced by functions for constant-based matching. |
| `compilation_units` | Groups functions belonging to the same source file/module. |

Sources: [db_support/schema.py:68-186]()

## Schema Creation and Initialization

The database schema is created when Diaphora initializes a new database. This is handled by the `create_schema` method in the `CBinDiff` class, which iterates through the `TABLES` list in `schema.py`.

```mermaid
sequenceDiagram
    participant C as CBinDiff (diaphora.py)
    participant S as schema.py
    participant DB as SQLite Engine
    
    C->>C: open_db()
    C->>C: create_schema()
    C->>S: Access TABLES list
    loop For each table definition
        C->>DB: execute(create table if not exists...)
    end
    C->>DB: execute("insert into version...")
    
    Note over C,DB: During Export/Finalization
    C->>C: create_indices()
    C->>S: Access INDICES list
    loop For each index definition
        C->>DB: execute(CREATE INDEX...)
    end
    C->>DB: execute("ANALYZE")
```

Sources: [diaphora.py:594-628](), [db_support/schema.py:23-65]()

## Table Relationships

The database schema implements relationships between various entities in the binary analysis using foreign keys and mapping tables:

```mermaid
erDiagram
    "functions" ||--o{ "function_bblocks" : "maps to"
    "functions" ||--o{ "callgraph" : "tracks calls"
    "functions" ||--o{ "constants" : "references"
    "functions" ||--o{ "compilation_unit_functions" : "belongs to"
    
    "basic_blocks" ||--o{ "function_bblocks" : "belongs to"
    "basic_blocks" ||--o{ "bb_relations" : "connects"
    "basic_blocks" ||--o{ "bb_instructions" : "contains"
    
    "instructions" ||--o{ "bb_instructions" : "part of"
    
    "compilation_units" ||--o{ "compilation_unit_functions" : "contains"
```

Sources: [db_support/schema.py:152-185]()

## Core Tables in Detail

### Functions Table

The `functions` table is the cornerstone of Diaphora's database schema. It contains over 40 columns to store comprehensive features used by various heuristics.

*   **Structural Features**: `nodes`, `edges`, `indegree`, `outdegree`, `cyclomatic_complexity`. [db_support/schema.py:73-82]()
*   **Hashing/Signatures**: `bytes_hash`, `function_hash`, `kgh_hash` (Koret-Karamitas Graph Hash), `md_index`. [db_support/schema.py:86-112]()
*   **Code Representation**: `assembly`, `pseudocode`, `microcode`, and their "clean" counterparts (e.g., `clean_pseudo`). [db_support/schema.py:87-116]()
*   **Primes & SPP**: `primes_value`, `pseudocode_primes`, `mnemonics_spp`, `microcode_spp`. [db_support/schema.py:83-117]()

### Basic Blocks and Instructions

The relationship between functions and their constituent instructions is handled through intermediate mapping tables to allow for complex structural analysis.

1.  **`instructions`**: Individual lines of disassembly. [db_support/schema.py:133-146]()
2.  **`basic_blocks`**: Metadata for a block (address, type). [db_support/schema.py:147-151]()
3.  **`bb_instructions`**: Links instructions to basic blocks. [db_support/schema.py:156-159]()
4.  **`function_bblocks`**: Links basic blocks to their parent functions. [db_support/schema.py:160-164]()

## Database Performance Optimization

Diaphora employs a heavy indexing strategy to ensure that SQL-based heuristics remain performant even with millions of rows.

### Index Strategy
The `INDICES` list in `schema.py` defines 64 different indices. Key strategies include:
*   **Covering Indices**: Indices like `["functions", "nodes, edges, mnemonics, names, cyclomatic_complexity, ..."]` allow SQLite to satisfy complex heuristic queries without reading the actual table rows. [db_support/schema.py:29-31]()
*   **Hash Indices**: Direct indices on `bytes_hash`, `pseudocode_hash`, and `md_index` for O(1) lookups during "Best" match phases. [db_support/schema.py:24-48]()
*   **Relational Indices**: Indices on `parent_id` and `child_id` in `bb_relations` to speed up CFG traversal. [db_support/schema.py:56]()

Sources: [db_support/schema.py:22-65](), [diaphora.py:613-628]()

## Database Attachment for Binary Comparison

During the diffing process, Diaphora does not merge databases. Instead, it uses SQLite's `ATTACH` functionality. This allows the diffing engine to run JOIN queries across two different files.

```python
# Conceptual logic in CBinDiff.open_db
self.conn = sqlite3.connect(self.db_path)
self.conn.execute("ATTACH DATABASE ? AS diff", (self.diff_db_path,))
```

This architecture enables heuristics to be written as standard SQL queries that compare `main.functions` with `diff.functions`.

Sources: [diaphora.py:630-639](), [diaphora.py:1560-1593]()

## Storing Function Data

The `save_function` method in `diaphora.py` orchestrates the population of these tables.

```mermaid
flowchart TD
    SF["save_function()"] --> P1["Insert row into 'functions'"]
    SF --> P2["Save Callgraph (caller/callee)"]
    SF --> P3["Insert constants into 'constants'"]
    SF --> P4["Save Code Structure"]
    
    P4 --> SIB["save_instructions_to_database()"]
    P4 --> IBB["insert_basic_blocks_to_database()"]
    
    SIB --> INST["Insert into 'instructions'"]
    IBB --> BB["Insert into 'basic_blocks'"]
    IBB --> BBR["Insert into 'bb_relations'"]
    IBB --> FBB["Insert into 'function_bblocks'"]
```

Sources: [diaphora.py:1051-1156](), [diaphora.py:707-800]()

## Database Structure for Machine Learning

The schema includes specific fields to support the ML engine (`ml/basic_engine.py`). The `functions` table stores normalized metrics that are extracted into a feature vector via `get_model_comparison_data`.

*   **Textual Metrics**: `pseudocode_lines`, `size` (in bytes). [db_support/schema.py:77-88]()
*   **Complexity Metrics**: `cyclomatic_complexity`, `nodes`, `edges`. [db_support/schema.py:73-82]()
*   **ML Data Flow**: These columns are queried, converted to a Pandas-compatible format, and passed to the `DecisionTreeClassifier`. [diaphora.py:1805-1929]()

Sources: [db_support/schema.py:69-118](), [ml/basic_engine.py:54]()

---

# Page: Heuristics System

# Heuristics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora.py](diaphora.py)
- [diaphora_heuristics.py](diaphora_heuristics.py)

</details>



The Heuristics System is a core component of Diaphora's binary diffing engine that identifies and matches similar functions between binary files. It provides a structured, extensible framework for defining and executing different matching strategies with varying degrees of reliability. This page explains the architecture, components, and operation of the heuristics system.

For information about the overall binary diffing process, see [Core Binary Diffing Engine](#2) and for specific heuristic types, see [Heuristic Types](#3.1).

## Overview

The Diaphora heuristics system implements a multi-layered approach to function matching, using SQL queries against the binary databases to identify potential matches based on various function attributes. Heuristics are organized by reliability categories and applied in order, with results assigned confidence ratios that determine their classification.

### Heuristic Execution Flow
The system bridges the "Natural Language Space" (heuristic names and categories) to "Code Entity Space" (SQL queries and function attributes) through the `HEURISTICS` registry.

```mermaid
flowchart TD
    subgraph "Heuristics System [diaphora_heuristics.py]"
        direction TB
        HeurList["HEURISTICS List"] --> |contains| BestMatch["Best Match Heuristics"]
        HeurList --> |contains| PartialMatch["Partial Match Heuristics"]
        HeurList --> |contains| UnreliableMatch["Unreliable Match Heuristics"]
        
        BestMatch --> |applied first| Matches["Match Results"]
        PartialMatch --> |applied second| Matches
        UnreliableMatch --> |applied last| Matches
        
        SQL["SQL Query Templates"] --> BestMatch
        SQL --> PartialMatch
        SQL --> UnreliableMatch
        
        Fields["get_query_fields()"] --> SQL
    end
    
    subgraph "Core Diffing Process [diaphora.py]"
        CBinDiff["CBinDiff class"] --> |calls| RunHeur["run_heuristics_for_category()"]
        RunHeur --> |uses| AddMatchesQuery["add_matches_from_query()"]
        RunHeur --> |uses| AddMatchesRatio["add_matches_from_query_ratio()"]
        
        AddMatchesQuery --> |populates| MatchLists["self.best, self.partial, self.unreliable"]
        AddMatchesRatio --> |populates| MatchLists
    end
    
    HeurList -.-> RunHeur
    Matches -.-> MatchLists
```

Sources: [diaphora_heuristics.py:87-1031](), [diaphora.py:1612-1704]()

## Heuristic Types and Configuration

Diaphora defines several types of heuristics with different reliability characteristics and ratio calculation methods. These are defined as constants in [diaphora_heuristics.py:27-48]().

| Type Constant | Value | Description |
|---------------|-------|-------------|
| `HEUR_TYPE_NO_FPS` | 0 | For heuristics generating 1.0 ratios with no false positives |
| `HEUR_TYPE_RATIO` | 1 | Standard type that assigns ratios based on similarity |
| `HEUR_TYPE_RATIO_MAX` | 2 | Only accepts matches above a specified minimum ratio |
| `HEUR_TYPE_RATIO_MAX_TRUSTED` | 3 | Similar to RATIO_MAX but treats lower ratios as partial matches |

Heuristics are further categorized by flags that control when they're executed:

| Flag Constant | Value | Description |
|---------------|-------|-------------|
| `HEUR_FLAG_NONE` | 0 | No special handling |
| `HEUR_FLAG_UNRELIABLE` | 1 | Only run when unreliable matching is enabled |
| `HEUR_FLAG_SLOW` | 2 | Only run when slow heuristics are enabled |
| `HEUR_FLAG_SAME_CPU` | 3 | Only run when diffing binaries for the same architecture |

For more details on flags and reliability, see [Heuristic Types](#3.1).

Sources: [diaphora_heuristics.py:27-48]()

## Heuristic Definition Structure

Each heuristic in the `HEURISTICS` list is defined as a dictionary with specific fields. This registry is iterated by `CBinDiff.run_heuristics_for_category` [diaphora.py:1612-1614]().

```mermaid
classDiagram
    class HeuristicDefinition {
        name: string
        category: string
        ratio: int
        sql: string
        flags: list
        min: float [optional]
    }
    
    note for HeuristicDefinition "Example [diaphora_heuristics.py:417]:\n{\n  \"name\": \"Same KOKA hash and constants\",\n  \"category\": \"Partial\",\n  \"ratio\": HEUR_TYPE_RATIO,\n  \"sql\": \"select ... where f.kgh_hash = df.kgh_hash ...\",\n  \"flags\": []\n}"
```

Key fields include:
- `name`: Descriptive name of the heuristic, used in logs and reports.
- `category`: Classification ("Best", "Partial", or "Unreliable").
- `ratio`: The type of ratio calculation to use (one of the `HEUR_TYPE` constants).
- `sql`: SQL query template that selects potential matches.
- `flags`: List of flags indicating special conditions for the heuristic.
- `min`: For `RATIO_MAX` types, the minimum similarity ratio required (optional).

Sources: [diaphora_heuristics.py:87-140](), [diaphora_heuristics.py:417-434]()

## SQL-Based Matching

Each heuristic uses a standardized SQL query format that selects a consistent set of fields used for match evaluation. The core of this system is the `SELECT_FIELDS` template [diaphora_heuristics.py:51-75]().

The `get_query_fields()` function [diaphora_heuristics.py:76-85]() generates a standardized list of fields including:
- Function addresses (`address`) and names (`name`).
- Control flow metrics: `nodes`, `edges`, `cyclomatic_complexity`.
- Hashing metrics: `bytes_hash`, `kgh_hash` (KOKA), `md_index`.
- Code representations: `pseudocode`, `assembly`, `clean_microcode`.

For detailed information on how SQL queries are optimized and the metrics used, see [SQL-Based Matching](#3.2).

Sources: [diaphora_heuristics.py:51-84](), [diaphora.py:1045-1060]()

## Compilation Units and LFA

Diaphora utilizes source file information to improve matching accuracy. This is primarily handled via the "Same compilation unit" heuristic and Library Function Analysis (LFA).

- **LFA Heuristic**: Groups functions by their source file or compilation unit to narrow down the search space [diaphora_heuristics.py:325-343]().
- **Source File Matching**: Heuristics often include an `order by f.source_file = df.source_file` clause to prioritize matches within the same module [diaphora_heuristics.py:174]().

For more information on module boundaries and source file grouping, see [Compilation Units](#3.3).

Sources: [diaphora_heuristics.py:325-343](), [diaphora_heuristics.py:174]()

## Heuristic Categories

Heuristics are organized into three categories based on their reliability and confidence:

### Best Match Heuristics
These heuristics provide the highest confidence matches, often resulting in a perfect 1.0 similarity ratio.
- **Same RVA and hash**: [diaphora_heuristics.py:89-107]()
- **Function Hash**: [diaphora_heuristics.py:129-143]()
- **Same cleaned assembly**: [diaphora_heuristics.py:178-193]()

### Partial Match Heuristics
These provide good but not perfect confidence, useful when exact matching fails.
- **Same KOKA hash and constants**: [diaphora_heuristics.py:417-434]()
- **Switch structures**: [diaphora_heuristics.py:460-474]()

### Unreliable Match Heuristics
These provide potential matches with lower confidence, used as a last resort.
- **Same graph**: [diaphora_heuristics.py:998-1014]()
- **Same high complexity**: [diaphora_heuristics.py:1016-1031]()

Sources: [diaphora_heuristics.py:89-1031]()

## Heuristic Execution Process

The execution of heuristics follows a specific flow in the main diffing process:

```mermaid
sequenceDiagram
    participant CB as CBinDiff [diaphora.py]
    participant RH as run_heuristics_for_category
    participant AM as add_matches_from_query
    participant AMR as add_matches_from_query_ratio
    participant DB as SQLite [diff.functions]

    CB->>RH: Call with category (Best/Partial/Unreliable)
    RH->>RH: Filter HEURISTICS by category
    loop For each matching heuristic
        RH->>RH: Check if all functions matched
        
        alt ratio == HEUR_TYPE_NO_FPS
            RH->>AM: Call with SQL query
            AM->>DB: Execute query
            DB-->>AM: Return potential matches
            AM->>AM: Add matches with 1.0 ratio
        else ratio == HEUR_TYPE_RATIO
            RH->>AMR: Call with SQL query
            AMR->>DB: Execute query
            DB-->>AMR: Return potential matches
            AMR->>AMR: Calculate check_ratio()
            AMR->>AMR: Add matches to category
        end
    end
```

The process involves filtering heuristics, checking for existing matches, and executing SQL queries. Matches are evaluated through `check_match()` [diaphora.py:1939]() and `check_ratio()` [diaphora.py:1528]().

Sources: [diaphora.py:1612-1704](), [diaphora.py:1939-2026](), [diaphora.py:1528-1587]()

## Integration with Machine Learning

The heuristics system can be enhanced with machine learning. When enabled, the `CBinDiff` engine can use a trained model to refine match confidence by extracting features from function pairs.

- **Feature Extraction**: `ml.basic_engine.get_model_comparison_data` [diaphora.py:54]().
- **Prediction**: The system uses a `DecisionTreeClassifier` to predict if a match is correct [diaphora.py:394-397]().

Sources: [diaphora.py:53-55](), [diaphora.py:394-397]()

---

# Page: Heuristic Types

# Heuristic Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_heuristics.py](diaphora_heuristics.py)

</details>



This page documents the different categories of heuristics used in Diaphora's binary diffing system and their reliability classifications. Heuristics provide the core matching intelligence that enables Diaphora to identify corresponding functions between different binary files.

## Overview of the Heuristic System

Diaphora's heuristic system is designed to categorize function matches based on their confidence level. The system uses different types of heuristics with varying reliability to progressively identify matches, starting with the most reliable and moving to increasingly less reliable methods.

```mermaid
flowchart TD
    subgraph "Heuristic Categories"
        direction TB
        Best["Best Matches"]
        Partial["Partial Matches"]
        Unreliable["Unreliable Matches"]
        
        Best --> |"lower confidence"| Partial
        Partial --> |"lower confidence"| Unreliable
    end
    
    subgraph "Heuristic Processing Order"
        direction LR
        DB1[("First Binary DB")] --> BinDiff["CBinDiff"]
        DB2[("Second Binary DB")] --> BinDiff
        
        BinDiff --> |"1"| RunBest["Run Best Heuristics"]
        RunBest --> |"2"| RunPartial["Run Partial Heuristics"]
        RunPartial --> |"3"| RunUnreliable["Run Unreliable Heuristics"]
        
        RunBest --> BestResults["Best Match Results"]
        RunPartial --> PartialResults["Partial Match Results"]
        RunUnreliable --> UnreliableResults["Unreliable Match Results"]
    end
    
    Best --> RunBest
    Partial --> RunPartial
    Unreliable --> RunUnreliable
```

Sources: [diaphora_heuristics.py:87-1139]()

## Heuristic Type Classifications

Diaphora defines four distinct heuristic types that determine how match results are classified and distributed to different result choosers. These types are defined as constants in `diaphora_heuristics.py`:

| Heuristic Type | Constant | Description | Use Cases |
|----------------|----------|-------------|-----------|
| No False Positives | `HEUR_TYPE_NO_FPS` | For heuristics generating 1.0 ratios, results without false positives. | Function hash, bytes hash matching. |
| Ratio | `HEUR_TYPE_RATIO` | Assigns 1.0 to best chooser, 0.5-1.0 to partial, and <0.5 to unreliable. | Pseudocode matching, graph structure matching. |
| Ratio with Maximum | `HEUR_TYPE_RATIO_MAX` | Similar to Ratio, but partial results are only assigned for matches with a minimum specified ratio. | Switch structures, loops, constants matching. |
| Ratio with Maximum Trusted | `HEUR_TYPE_RATIO_MAX_TRUSTED` | Similar to Ratio with Maximum, but 'unreliable' results go to the 'partial' tab instead. | Named compilation unit function matching. |

```mermaid
classDiagram
    class HeuristicType {
        <<enumeration>>
        HEUR_TYPE_NO_FPS
        HEUR_TYPE_RATIO
        HEUR_TYPE_RATIO_MAX
        HEUR_TYPE_RATIO_MAX_TRUSTED
    }
    
    class HeuristicFlags {
        <<enumeration>>
        HEUR_FLAG_NONE
        HEUR_FLAG_UNRELIABLE
        HEUR_FLAG_SLOW
        HEUR_FLAG_SAME_CPU
    }
    
    class HeuristicDefinition {
        name: string
        category: string
        ratio: HeuristicType
        sql: string
        min: float
        flags: HeuristicFlags[]
    }
    
    HeuristicDefinition --> HeuristicType : "uses"
    HeuristicDefinition --> HeuristicFlags : "has"
```

Sources: [diaphora_heuristics.py:27-41](), [diaphora_heuristics.py:44-48]()

## Heuristic Categories

Diaphora organizes heuristics into three primary categories based on their reliability:

### Best Match Heuristics

These heuristics provide the highest confidence matches, often with no false positives. They are executed first in the diffing process.

| Heuristic Name | Description | Key Matching Attributes |
|----------------|-------------|-------------------------|
| Same RVA and hash | Matches functions with same relative address and identical bytes hash. | `rva`, `bytes_hash` |
| Same order and hash | Matches functions with same ID and bytes hash. | `id`, `bytes_hash`, `instructions` |
| Function Hash | Matches based on `function_hash`, which combines multiple function attributes. | `function_hash` |
| Bytes hash | Matches based on identical bytes hash. | `bytes_hash`, `instructions` |
| Same cleaned assembly | Matches functions with identical normalized assembly code. | `clean_assembly` |
| Same cleaned microcode | Matches functions with identical normalized microcode. | `clean_microcode` |
| Same cleaned pseudo-code | Matches functions with identical normalized pseudocode. | `clean_pseudo` |

```mermaid
graph TD
    subgraph "Best Match Heuristics"
        BH1["Same RVA and hash"]
        BH2["Function Hash"]
        BH3["Bytes hash"]
        BH4["Same cleaned assembly"]
        BH5["Same cleaned pseudo-code"]
        BH6["Same cleaned microcode"]
    end
    
    BH1 --> SQL1["SQL Query (df.rva = f.rva AND df.bytes_hash = f.bytes_hash)"]
    BH2 --> SQL2["SQL Query (f.function_hash = df.function_hash)"]
    BH3 --> SQL3["SQL Query (f.bytes_hash = df.bytes_hash)"]
    BH4 --> SQL4["SQL Query (f.clean_assembly = df.clean_assembly)"]
    BH5 --> SQL5["SQL Query (f.clean_pseudo = df.clean_pseudo)"]
    
    SQL1 --> CBinDiff["CBinDiff.run_heuristics_for_category()"]
    SQL2 --> CBinDiff
    SQL3 --> CBinDiff
    SQL4 --> CBinDiff
    SQL5 --> CBinDiff
```

Sources: [diaphora_heuristics.py:89-227](), [diaphora_heuristics.py:299-317]()

### Partial Match Heuristics

These heuristics provide medium confidence matches. They may generate some false positives but are still considered reliable. They are executed after the Best Match heuristics.

| Heuristic Name | Description | Key Matching Attributes |
|----------------|-------------|-------------------------|
| Same compilation unit | Matches functions from identical compilation units. | `compilation_unit`, `pseudocode_primes` |
| Same KOKA hash and constants | Matches functions with same graph hash and shared constants. | `kgh_hash`, `constants` |
| Same rare KOKA hash | Matches functions with rare (infrequent) graph hash values. | `kgh_hash` |
| Pseudo-code fuzzy hash | Matches functions with similar pseudocode using fuzzy hashing. | `pseudo_primes` |
| Switch structures | Matches functions with identical switch statement structures. | `switches` |
| Same constants | Matches functions with identical constants. | `constants_count` |

Sources: [diaphora_heuristics.py:325-996]()

### Unreliable Match Heuristics

These heuristics provide the lowest confidence matches. They might generate significant false positives but can still be useful when other methods fail. They are executed last in the diffing process.

| Heuristic Name | Description | Key Matching Attributes |
|----------------|-------------|-------------------------|
| Same graph | Matches functions with identical graph structure metrics. | `nodes`, `edges`, `cyclomatic_complexity` |
| Strongly connected components | Matches functions with identical SCC counts. | `strongly_connected` |
| Nodes, edges and complexity | Matches functions with same basic graph structure. | `nodes`, `edges`, `cc` |
| Topological sort hash | Matches functions with same topological sort order. | `topological_sort_hash` |

Sources: [diaphora_heuristics.py:998-1177]()

## Heuristic Flags

Heuristics can be tagged with special flags that indicate specific properties or requirements:

| Flag | Description | Impact |
|------|-------------|--------|
| `HEUR_FLAG_NONE` | No special flags. | Default behavior. |
| `HEUR_FLAG_UNRELIABLE` | Marks a heuristic as potentially unreliable. | May be skipped in faster diffing modes. |
| `HEUR_FLAG_SLOW` | Marks a heuristic as potentially slow to execute. | May be skipped in faster diffing modes. |
| `HEUR_FLAG_SAME_CPU` | For heuristics that only work on same architecture. | Only used when diffing identical CPU architectures. |

```mermaid
graph TD
    subgraph "Heuristic Definition Structure"
        HD["HEURISTICS Registry Entry"]
        
        Name["'name': string"]
        Category["'category': string"]
        Ratio["'ratio': HEUR_TYPE_*"]
        SQL["'sql': string"]
        MinRatio["'min': float"]
        Flags["'flags': array"]
    end
    
    HD --> Name
    HD --> Category
    HD --> Ratio
    HD --> SQL
    HD --> MinRatio
    HD --> Flags
    
    Flags --> F1["HEUR_FLAG_NONE"]
    Flags --> F2["HEUR_FLAG_UNRELIABLE"]
    Flags --> F3["HEUR_FLAG_SLOW"]
    Flags --> F4["HEUR_FLAG_SAME_CPU"]
```

Sources: [diaphora_heuristics.py:44-48](), [diaphora_heuristics.py:87-1177]()

## Heuristic Processing

The Diaphora diffing engine processes heuristics in a specific order, moving from the most reliable to the least reliable. The `CBinDiff` class iterates through the `HEURISTICS` registry, filtering by the current category.

For each heuristic:
1. The SQL query is retrieved and formatted using `get_query_fields(NAME)`.
2. The engine executes the query against the SQLite database.
3. Depending on the heuristic type (`HEUR_TYPE_*`), matches are assigned confidence ratios.
4. Matches are added to the appropriate results tab (Best, Partial, or Unreliable) based on their final calculated ratio and the heuristic's configuration.

```mermaid
sequenceDiagram
    participant CBinDiff as "CBinDiff (diaphora.py)"
    participant Heuristics as "HEURISTICS (diaphora_heuristics.py)"
    participant SQL as "SQLite Engine"
    participant Results as "Result Choosers"
    
    CBinDiff->>CBinDiff: "run_best_heuristics()"
    loop "For each 'Best' heuristic"
        CBinDiff->>Heuristics: "Get entry where category == 'Best'"
        CBinDiff->>SQL: "Execute formatted SQL query"
        SQL-->>CBinDiff: "Return potential match rows"
        CBinDiff->>CBinDiff: "Calculate ratio via check_ratio()"
        CBinDiff->>Results: "Add to Best Results tab"
    end
    
    CBinDiff->>CBinDiff: "run_partial_heuristics()"
    loop "For each 'Partial' heuristic"
        CBinDiff->>Heuristics: "Get entry where category == 'Partial'"
        CBinDiff->>SQL: "Execute formatted SQL query"
        SQL-->>CBinDiff: "Return potential match rows"
        CBinDiff->>CBinDiff: "Calculate ratio via deep_ratio()"
        CBinDiff->>Results: "Add to Partial Results tab"
    end
```

Sources: [diaphora_heuristics.py:76-84](), [diaphora_heuristics.py:87-1177]()

## Internal Heuristic Validation

Diaphora includes internal tests to validate the correctness of heuristic definitions. These are typically used by developers to ensure that SQL templates and fields are consistent:

- `check_categories()`: Verifies all heuristics have valid categories.
- `check_dupes()`: Checks for duplicate heuristic names.
- `check_heuristic_in_sql()`: Ensures heuristic names are properly referenced in SQL via the `{heur}` placeholder.
- `check_heuristics_ratio()`: Verifies correct ratio types are set.
- `check_mandatory_fields()`: Ensures all required fields are present in the dictionary.
- `check_field_names()`: Checks for unknown field names in the `SELECT` statements.

Sources: [diaphora_heuristics.py:1180-1320]()

---

# Page: SQL-Based Matching

# SQL-Based Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_config.py](diaphora_config.py)
- [diaphora_heuristics.py](diaphora_heuristics.py)

</details>



SQL-Based Matching is the core mechanism that powers Diaphora's function similarity detection. This document explains how Diaphora leverages SQL queries to identify matching functions between two binaries with different levels of confidence, including the underlying metrics like KOKA hash and MD-Index.

## Overview

Diaphora uses a database-driven approach to binary diffing. After exporting binary data to SQLite databases, it executes a series of predefined SQL queries (called heuristics) to identify similar or identical functions across binaries. Each query tests for specific properties that indicate function similarity, from exact matches (like identical assembly) to fuzzy matches (like similar control flow).

### Data Flow from Binary to SQL

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        F1["Function Logic"]
        F2["Code Structure"]
    end

    subgraph "Code Entity Space (IDA Pro Export)"
        subgraph "diaphora_ida.py / CIDABinDiff"
            E1["read_function()"]
            E2["get_pseudocode_primes()"]
            E3["get_kgh_hash()"]
        end
    end

    subgraph "SQL-Based Matching Space"
        subgraph "diaphora_heuristics.py"
            S1["SELECT_FIELDS template"]
            S2["HEURISTICS registry"]
        end
        subgraph "diaphora.py / CBinDiff"
            M1["add_matches_from_query()"]
            M2["check_ratio()"]
        end
    end

    F1 --> E1
    F2 --> E3
    E1 --> S1
    E2 --> S1
    E3 --> S1
    S1 --> M1
    M1 --> M2
```

Sources: [diaphora_heuristics.py:51-75](), [diaphora.py:2035-2045]()

## SQL Infrastructure

### The SELECT_FIELDS Template
Every SQL-based heuristic uses a standardized set of fields to ensure the diffing engine has all necessary metrics for ratio calculation. The `get_query_fields` function populates this template with the heuristic name.

| Field | Code Metric | Description |
|-------|-------------|-------------|
| `kgh_hash` | KOKA Hash | Koret-Karamitas Graph Hash for CFG structure. |
| `md_index` | MD-Index | Complexity metric based on instructions and nodes. |
| `pseudo_primes` | Pseudocode Primes | Product of primes representing pseudocode operations. |
| `spp` | SPP | Small Prime Product for instruction sequences. |
| `bytes_hash` | MD5/SHA256 | Hash of the raw function bytes. |

Sources: [diaphora_heuristics.py:51-75](), [diaphora_heuristics.py:76-84]()

### Cross-Database Joins
Diaphora utilizes SQLite's `ATTACH DATABASE` command to perform joins between the "primary" database (`functions` table) and the "diff" database (`diff.functions` table).

```sql
SELECT f.address ea, f.name name1, df.address ea2, df.name name2,
       {heur} description, ...
FROM functions f,
     diff.functions df
WHERE f.bytes_hash = df.bytes_hash
  AND f.instructions > 5
```

Sources: [diaphora_heuristics.py:150-155](), [diaphora.py:615-625]()

## Key Binary Metrics

### KOKA Hash (Koret-Karamitas Hash)
The `kgh_hash` is a graph-based hash that represents the control flow graph (CFG). It is calculated by assigning prime numbers to node types (entry, exit, loops) and edge types, then combining them. This allows for matching functions with identical structure but different register allocation.

Sources: [diaphora_heuristics.py:74-74](), [diaphora_heuristics.py:1001-1005]()

### MD-Index
The MD-Index is a numerical representation of function complexity, calculated during export. It is used in heuristics to find "structurally similar" functions. If `DIFFING_ENABLE_RELAXED_RATIO` is enabled, Diaphora considers functions with the same MD-Index above `MINIMUM_RARE_MD_INDEX` (default 10.0) as potential matches.

Sources: [diaphora_config.py:131-133](), [diaphora_heuristics.py:57-57]()

### Pseudocode Primes
This metric represents the "essence" of a decompiled function. Each type of operation in the pseudocode (assignments, calls, returns) is mapped to a prime number. The product of these primes is invariant to variable renaming.

Sources: [diaphora_heuristics.py:55-55](), [diaphora_heuristics.py:284-295]()

## Performance Optimizations

SQL matching in large binaries can be expensive. Diaphora implements several strategies to maintain performance:

### B-TREE Avoidance and CTEs
Heuristics often include `POSTFIX` clauses to limit the search space. To avoid slow B-TREE scans on massive tables, Diaphora uses `SQL_MAX_PROCESSED_ROWS` (default 1,000,000) to cap query results.

Sources: [diaphora_config.py:89-90](), [diaphora_heuristics.py:105-105]()

### Performance Toggles
The engine automatically adjusts its behavior based on binary size:
- **Small/Medium Binaries**: Enables slow heuristics and microcode comparison.
- **Huge Binaries**: Triggered by `MIN_FUNCTIONS_TO_CONSIDER_HUGE` (100,000+ functions), it recommends disabling expensive SQL joins.

Sources: [diaphora_config.py:71-77]()

### SQLite Pragma Tuning
To speed up the matching of thousands of functions, Diaphora configures the SQLite backend with:
- `SQLITE_JOURNAL_MODE = "WAL"`: Write-Ahead Logging for better concurrency.
- `SQLITE_PRAGMA_SYNCHRONOUS = "1"`: Normal synchronicity to reduce disk I/O overhead.

Sources: [diaphora_config.py:95-98]()

## Heuristics System

Heuristics are organized by reliability. The `CBinDiff` class iterates through these categories in order:

```mermaid
graph LR
    subgraph "diaphora.py / CBinDiff.run_diffing()"
        H1["Best Matches"] --> H2["Partial Matches"]
        H2 --> H3["Unreliable Matches"]
    end
    
    subgraph "Heuristic Categories"
        C1["HEUR_TYPE_NO_FPS (0)"]
        C2["HEUR_TYPE_RATIO (1)"]
        C3["HEUR_TYPE_RATIO_MAX (2)"]
    end

    H1 --- C1
    H2 --- C2
    H3 --- C3
```

Sources: [diaphora_heuristics.py:28-41](), [diaphora.py:1612-1616]()

### Ratio Types and Thresholds

| Ratio Type | Implementation Function | Description |
|------------|-------------------------|-------------|
| `HEUR_TYPE_NO_FPS` | `add_matches_from_query` | Ratios are forced to 1.0; no false positives expected. |
| `HEUR_TYPE_RATIO` | `add_matches_from_query_ratio` | Calculated via `check_ratio`; uses `DEFAULT_PARTIAL_RATIO` (0.5). |
| `HEUR_TYPE_RATIO_MAX` | `add_matches_from_query_ratio_max` | Only accepts matches above a specific threshold defined in the heuristic. |

Sources: [diaphora_heuristics.py:28-41](), [diaphora_config.py:137-138](), [diaphora.py:2047-2100]()

### Example: "Same cleaned assembly" Heuristic
This heuristic compares functions after removing specific architecture-dependent prefixes like `loc_`, `sub_`, or `qword_`.

```sql
-- Defined in diaphora_heuristics.py
SELECT {SELECT_FIELDS}
FROM functions f, diff.functions df
WHERE f.clean_assembly = df.clean_assembly
  AND f.nodes >= 3 AND df.nodes >= 3
  AND f.name NOT LIKE 'nullsub%'
```

Sources: [diaphora_heuristics.py:178-193](), [diaphora_config.py:152-155]()

## Match Processing and Conflicts

When a SQL query returns a potential match, it is processed by `check_match`.

1. **Check Availability**: Ensures neither function is already matched in a higher-priority category.
2. **Ratio Calculation**: If the heuristic is not `NO_FPS`, `check_ratio` performs a deep comparison of assembly, pseudocode, and constants.
3. **Bonus Ratios**: If the function names match, a `MATCHES_BONUS_RATIO` (0.01) is added to the similarity score to break ties.

Sources: [diaphora.py:1938-1950](), [diaphora.py:1797-1820](), [diaphora_config.py:116-116]()

---

# Page: Compilation Units

# Compilation Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [codecut/lfa.py](codecut/lfa.py)
- [diaphora_heuristics.py](diaphora_heuristics.py)
- [doc/articles/compilation_units.md](doc/articles/compilation_units.md)
- [doc/articles/img/codecut-slide.png](doc/articles/img/codecut-slide.png)
- [doc/articles/img/codecut-slide.xcf](doc/articles/img/codecut-slide.xcf)
- [doc/articles/img/compilation-units-matches.png](doc/articles/img/compilation-units-matches.png)

</details>



This page documents how Diaphora utilizes compilation units for binary diffing. Compilation units are a fundamental concept leveraged in Diaphora's heuristic matching system to improve the accuracy and efficiency of binary code comparison by grouping functions into their original logical source file boundaries.

## Overview of Compilation Units

Compilation units are one or more source files which are compiled into one object file and treated as a single logical unit by a compiler [doc/articles/compilation_units.md:3-6](). In the context of Diaphora, they represent groups of functions that were likely compiled from the same source file or set of related source files.

The concept is valuable for binary diffing because compilers and linkers typically process compilation units as cohesive blocks, maintaining relationships between functions from the same source file even in the compiled binary [doc/articles/compilation_units.md:3-6]().

### Natural Language to Code Entity Space: Source to Binary Mapping

The following diagram bridges the conceptual "Source File" to the "Code Entity" (functions and compilation units) stored in the Diaphora database.

```mermaid
graph TD
    subgraph "Natural Language / Source Space"
        SF1["'main.c' (Source File)"]
        SF2["'network.c' (Source File)"]
    end
    
    subgraph "Diaphora Code Entity Space"
        CU1["compilation_units table (name='main.c')"]
        CU2["compilation_units table (name='network.c')"]
        
        F1["functions table (name='sub_401000')"]
        F2["functions table (name='sub_401050')"]
        F3["functions table (name='sub_402000')"]
        
        CUF1["compilation_unit_functions (cu_id=1, func_id=1)"]
        CUF2["compilation_unit_functions (cu_id=1, func_id=2)"]
        CUF3["compilation_unit_functions (cu_id=2, func_id=3)"]
    end
    
    SF1 -.-> CU1
    SF2 -.-> CU2
    
    CU1 --- CUF1
    CU1 --- CUF2
    CU2 --- CUF3
    
    CUF1 --- F1
    CUF2 --- F2
    CUF3 --- F3
```

Sources: [doc/articles/compilation_units.md:1-9](), [diaphora_heuristics.py:325-340]()

## Finding Compilation Unit Boundaries

A fundamental challenge when working with stripped binaries is identifying where one compilation unit ends and another begins. Diaphora addresses this by integrating the **CodeCut** framework and **IDA Magic Strings** [doc/articles/compilation_units.md:41-51]().

### 1. CodeCut Integration (LFA)
Diaphora integrates the **Local Function Affinity (LFA)** algorithm from CodeCut to detect module boundaries without debugging information [doc/articles/compilation_units.md:25-30](). LFA measures the direction a function is "pulled" by the functions it calls and those that call it, based on the log of the distance between them [codecut/lfa.py:23-29]().

| Function | Description |
| :--- | :--- |
| `func_callers_weight` | Calculates LFA score for functions called by the target [codecut/lfa.py:72-96](). |
| `func_callee_weight` | Calculates LFA score for calls where the function is the callee [codecut/lfa.py:101-128](). |
| `analyze` | Main LFA entry point that iterates over functions to detect edges [codecut/lfa.py:35](). |

### 2. IDA Magic Strings
This plugin extracts source file information from debugging strings remaining in the binary to assign names to the units detected by CodeCut [doc/articles/compilation_units.md:44-51]().

### Boundary Detection Data Flow

```mermaid
flowchart TD
    subgraph "Code Entity Space (IDA/Binary)"
        Functions["IDA Functions (ea)"]
        Xrefs["Code Refs / Xrefs"]
    end
    
    subgraph "Analysis Engines"
        LFA["lfa.py: func_call_weight()"]
        Magic["modnaming.py: source_file_strings()"]
    end
    
    subgraph "Diaphora Storage"
        CU["compilation_units table"]
        CUF["compilation_unit_functions table"]
    end
    
    Functions --> LFA
    Xrefs --> LFA
    Functions --> Magic
    
    LFA -->|"Anonymous (compunitN)"| CU
    Magic -->|"Named (file.c)"| CU
    CU --> CUF
```

Sources: [codecut/lfa.py:134-200](), [codecut/cc_base.py:140-165](), [doc/articles/compilation_units.md:41-51]()

## Types of Compilation Units

Diaphora handles two primary categories of units during the matching process:

*   **Named Compilation Units**: Units where the source file name (e.g., `main.obj`, `aes.c`) was recovered via debugging strings or symbol information [doc/articles/compilation_units.md:42-45]().
*   **Anonymous Compilation Units**: Units grouped by LFA/CodeCut that lack a specific name, assigned identifiers like `compunit0` [doc/articles/compilation_units.md:58-60]().

### Coalescing Anonymous Units
Diaphora improves accuracy by combining these sources. If `compunit0` and `compunit1` both contain functions that IDA Magic Strings identifies as belonging to `main.c`, Diaphora coalesces them into a single logical unit for diffing [doc/articles/compilation_units.md:53-81]().

Sources: [doc/articles/compilation_units.md:41-81]()

## Compilation Unit Heuristics

Diaphora leverages this structural information via specialized SQL-based heuristics in `diaphora_heuristics.py`. These heuristics minimize false positives by restricting the search space to functions within related units [doc/articles/compilation_units.md:12-18]().

### 1. Same Named Compilation Unit Match
Matches functions belonging to units with identical names (e.g., both are in `sqlite3.c`) that also share structural features.

*   **SQL Logic**: Joins `functions` with `compilation_units` where `main_cu.name = diff_cu.name` [diaphora_heuristics.py:325-340]().
*   **Criteria**: Same `primes_value` (AST hash), same node count, and at least 5 nodes [diaphora_heuristics.py:335-338]().

### 2. Same Anonymous Compilation Unit Match
Matches functions in unnamed units that share the same `pseudocode_primes` and node counts [diaphora_heuristics.py:353-379]().

### 3. Same Compilation Unit (Generic)
A broader heuristic that looks for functions in compilation units with matching `pseudocode_primes`, often used for functions where the name starts with `sub_` [diaphora_heuristics.py:390-412]().

### Heuristic Comparison Table

| Heuristic Name | Category | Ratio Type | Key SQL Fields |
| :--- | :--- | :--- | :--- |
| "Same named compilation unit function match" | Partial | `HEUR_TYPE_RATIO` | `main_cu.name`, `f.primes_value` [diaphora_heuristics.py:325-335]() |
| "Same anonymous compilation unit function match" | Partial | `HEUR_TYPE_RATIO` | `main_cu.name`, `f.pseudocode_primes` [diaphora_heuristics.py:353-365]() |
| "Same compilation unit" | Partial | `HEUR_TYPE_RATIO` | `mcu.pseudocode_primes` [diaphora_heuristics.py:390-400]() |

Sources: [diaphora_heuristics.py:325-412](), [doc/articles/compilation_units.md:92-98]()

## Implementation and Data Flow

The compilation unit data is exported and stored during the initial Diaphora export phase. During diffing, the `CBinDiff` engine executes the heuristics.

```mermaid
sequenceDiagram
    participant IDA as IDA Pro / diaphora_ida.py
    participant CC as codecut/lfa.py
    participant DB as SQLite (compilation_units)
    participant HEUR as diaphora_heuristics.py
    
    IDA->>CC: analyze()
    CC->>CC: func_call_weight(f_start, f_end)
    CC->>IDA: Return g_module_list
    IDA->>DB: INSERT INTO compilation_units
    
    Note over HEUR, DB: During Diffing Phase
    HEUR->>DB: SELECT from functions f, compilation_units cu...
    DB->>HEUR: Return matches based on CU boundaries
    HEUR->>IDA: Display results in "Partial Matches" tab
```

Sources: [codecut/lfa.py:35](), [codecut/lfa.py:134-196](), [diaphora_heuristics.py:325-340](), [doc/articles/compilation_units.md:99-106]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_ida.py](diaphora_ida.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



This document explains how Diaphora integrates with IDA Pro, allowing binary diffing capabilities to be used directly within the IDA Pro disassembler interface.

## Plugin Architecture

Diaphora integrates with IDA Pro through a plugin system that loads the main diffing functionality and provides access to IDA-specific features.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        Plugin["CDiaphoraPlugin class"]
        Action["CDiaphoraAction class"]
        Menu["MENU_ITEMS list"]
    end

    subgraph "Diaphora IDA Layer"
        IDA_Main["diaphora_ida.main()"]
        CIDABinDiff["CIDABinDiff class"]
    end

    subgraph "Diaphora Core"
        CBinDiff["CBinDiff class"]
    end

    Plugin -->|"1. init() registers"| Action
    Action -->|"2. activate() calls"| IDA_Main
    IDA_Main -->|"3. instantiates"| CIDABinDiff
    CIDABinDiff -- "inherits from" --> CBinDiff
```

The plugin is defined in `diaphora_plugin.py` and implements IDA's plugin interface (`ida_idaapi.plugin_t`). It registers a set of actions and menu items that point to functions in `diaphora_ida.py`.

### Plugin Entry Points

The plugin adds a "Diaphora" menu to the IDA interface with several actions:

| Action Name | Function Called | Description |
|-------------|-----------------|-------------|
| `diaphora:export` | `diaphora_ida.main()` | Main entry point for exporting or starting a diff. |
| `diaphora:show` | `diaphora_ida.show_choosers()` | Shows the results choosers (Hotkey: F3). |
| `diaphora:load` | `diaphora_ida.load_results()` | Loads previously saved `.diaphora` results. |
| `diaphora:save` | `diaphora_ida.save_results()` | Saves current diffing results to a file. |
| `diaphora:local_diff` | `local_diff()` | Runs the helper for quick local function diffing. |

Sources: [diaphora_plugin.py:44-55](), [diaphora_plugin.py:71-100](), [diaphora_plugin.py:115-116]()

## CIDABinDiff Class

The `CIDABinDiff` class is the core of the IDA Pro integration, extending the base `CBinDiff` class with IDA-specific functionality. For deep technical details on this class, see [CIDABinDiff Class](#4.1).

The `CIDABinDiff` class provides:
- **Export pipeline**: Methods like `read_function` and `export_structures` to convert IDB data to SQLite.
- **Import pipeline**: Methods like `import_definitions` and `import_one` to port data back into IDA.
- **UI Interaction**: Management of the various result choosers and diff viewers.

Sources: [diaphora_ida.py:2553-2566](), [diaphora_ida.py:3466-3475]()

## UI Components

Diaphora's IDA integration provides several UI components for displaying and interacting with diffing results. For details, see [UI Components](#4.2).

### Choosers and Viewers

- **CIDAChooser**: A specialized version of IDA's `Choose` class used to display match results (Best, Partial, Unreliable, etc.) with color-coding.
- **CHtmlViewer**: A `PluginForm` used to display side-by-side assembly, pseudocode, or microcode diffs.
- **CDiffGraphViewer**: An `idaapi.GraphViewer` implementation for visualizing control flow graph differences.

```mermaid
flowchart TD
    subgraph "UI Classes"
        CIDAChooser["CIDAChooser (Result Tables)"]
        CHtmlViewer["CHtmlViewer (Code Diffs)"]
        CDiffGraphViewer["CDiffGraphViewer (Graph Diffs)"]
        CSetup["CBinDiffExporterSetup (Form)"]
    end

    CIDABinDiff["CIDABinDiff Instance"] --> CIDAChooser
    CIDAChooser -->|"Right-click -> Diff"| CHtmlViewer
    CIDAChooser -->|"Right-click -> Graph Diff"| CDiffGraphViewer
    CIDABinDiff -->|"Initialization"| CSetup
```

Sources: [diaphora_ida.py:488-510](), [diaphora_ida.py:1515-1543](), [diaphora_ida.py:2098-2125]()

## Import and Export Features

Diaphora facilitates the transfer of knowledge between different versions of a binary. For details, see [Import and Export Features](#4.3).

### Export Process
The export process extracts features from the current IDB, including:
- **Function Features**: Primes, SPP hashes, MD-Index, and KOKA hashes.
- **Decompilation**: Pseudocode extraction via Hex-Rays.
- **Structures**: Enums, structs, and unions via `export_structures`.

### Import Process
Matching results can be imported back into the IDB:
- **`import_definitions`**: Ports structures and enums.
- **`load_and_import_all_results`**: A batch process to load a result database and apply all matches.
- **`diaphora_import.py`**: A standalone script for importing results into an IDA database.

Sources: [diaphora_ida.py:174-184](), [diaphora_ida.py:221-231](), [diaphora_ida.py:4460-4490]()

## External and Local Diffing

Diaphora includes utilities for diffing that do not require a full export/diff cycle:

1. **Local Diff**: The `extras/diaphora_local.py` script allows for a quick side-by-side diff of the current function against another address in the same IDB.
2. **External Tools**: Diaphora can launch external diffing tools (like `vimdiff` or `meld`) to compare exported pseudocode or assembly.

Sources: [extras/diaphora_local.py:164-189](), [diaphora_ida.py:1456-1480]()

## Feature Detection

Diaphora dynamically adjusts its capabilities based on the available IDA environment:

- **Hex-Rays**: If `ida_hexrays` is available, Diaphora enables pseudocode and microcode export.
- **IDAMagicStrings**: If present, it uses `get_source_strings` to assist in function naming and matching.
- **PySide/PyQt**: Diaphora supports both modern (PySide6) and legacy (PyQt5) IDA versions.

Sources: [diaphora_ida.py:40-45](), [diaphora_ida.py:61-67](), [diaphora_ida.py:69-74]()

---

# Page: CIDABinDiff Class

# CIDABinDiff Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_ida.py](diaphora_ida.py)

</details>



## Introduction

The `CIDABinDiff` class is the central component of Diaphora's integration with IDA Pro. It extends the core `CBinDiff` class with IDA-specific functionality, enabling binary diffing operations within the IDA Pro environment. This class handles the export of IDA databases to SQLite format, performs diffing between databases, and provides visualization of differences through IDA's interface.

Sources: [diaphora_ida.py:1051-1058]()

## Class Hierarchy and Architecture

The `CIDABinDiff` class inherits from the `diaphora.CBinDiff` class, adding IDA Pro-specific functionality to the core diffing engine. It serves as the bridge between IDA Pro and Diaphora's diffing capabilities.

### Code Entity Relationship Diagram
This diagram shows the relationship between the IDA-specific implementation and the core diffing engine.

```mermaid
classDiagram
    class CBinDiff {
        <<diaphora.py>>
        +diff()
        +create_choosers()
        +save_results()
        +load_results()
    }
    
    class CIDABinDiff {
        <<diaphora_ida.py>>
        +export()
        +read_function()
        +show_asm_diff()
        +show_pseudo_diff()
        +graph_diff()
        +import_one()
        +import_all()
    }
    
    class CIDAChooser {
        <<diaphora_ida.py>>
        +show()
        +OnCommand()
    }
    
    CBinDiff <|-- CIDABinDiff : Inherits
    CIDABinDiff o-- CIDAChooser : Creates
```

Sources: [diaphora_ida.py:1051-1058](), [diaphora_ida.py:357-387](), [diaphora.py:350-360]()

## Key Properties and Initialization

When initialized via `__init__`, `CIDABinDiff` sets up properties used for extraction and decompiler integration.

```python
def __init__(self, db_name):
    diaphora.CBinDiff.__init__(self, db_name, chooser=CIDAChooser)
    self.decompiler_available = config.EXPORTING_USE_DECOMPILER
    self.names = dict(Names())
    self.min_ea = get_inf_attr(INF_MIN_EA)
    self.max_ea = get_inf_attr(INF_MAX_EA)
    self.microcode_ins_list = self.get_microcode_instructions()
    self.project_script = None
    self.hooks = None
```

| Property | Code Reference | Description |
|----------|----------------|-------------|
| `decompiler_available` | [diaphora_ida.py:1059]() | Whether Hex-Rays decompiler is available and enabled in config. |
| `names` | [diaphora_ida.py:1062]() | Dictionary of all named addresses in the IDA database. |
| `min_ea` / `max_ea` | [diaphora_ida.py:1063-1064]() | Global address range boundaries for the current IDB. |
| `microcode_ins_list` | [diaphora_ida.py:1065]() | List of available microcode instructions for SPP hashing. |

Sources: [diaphora_ida.py:1056-1067]()

## Export Pipeline

The export process converts the current IDA database into a SQLite database. This is managed by the `export()` method.

### Export Flow and Crash Recovery
Diaphora implements a crash recovery mechanism using a `.crash` file to track progress during long exports.

```mermaid
flowchart TD
    Start["CIDABinDiff.export()"] --> CheckCrash["Check for .crash file"]
    CheckCrash --> CreateDB["Create SQLite DB & Tables"]
    CreateDB --> GetFuncs["Iterate idautils.Functions()"]
    
    subgraph FuncProcessing ["Function Export Loop"]
        Read["read_function(ea)"] --> Extract["Feature Extraction"]
        Extract --> Save["save_function() to SQLite"]
        Save --> UpdateCrash["Update .crash offset"]
    end
    
    GetFuncs --> FuncProcessing
    FuncProcessing --> ExportTypes["export_structures_and_enums()"]
    ExportTypes --> CreateIdx["create_indices()"]
    CreateIdx --> Finish["Remove .crash file"]
```

Sources: [diaphora_ida.py:1155-1303](), [diaphora_ida.py:1167-1244]()

### Feature Extraction: `read_function`

The `read_function` method is the core of Diaphora's data collection. It extracts topological, semantic, and decompiler-based features.

1.  **Topological Sorting**: Uses `robust_topological_sort` to order basic blocks. [diaphora_ida.py:1955-1960]()
2.  **Hashing**:
    *   **KOKA Hash**: CFG-based hashing via `CKoretKaramitasHash`. [diaphora_ida.py:1990-2001]()
    *   **Primes Hashing**: Instruction-based prime product hashing for both assembly and pseudocode. [diaphora_ida.py:2024-2035]()
    *   **SPP (Small Prime Product)**: Hashing of microcode or instruction mnemonics. [diaphora_ida.py:2140-2160]()
3.  **Decompilation**: If `HAS_HEXRAYS` is true, it calls `extract_function_pseudocode_features` to get decompiled text and hashes. [diaphora_ida.py:2300-2350]()
4.  **Microcode**: Generates microcode via `ida_hexrays.mba_t` if enabled, calculating SPP hashes for the microcode maturity levels. [diaphora_ida.py:2550-2600]()

Sources: [diaphora_ida.py:1769-3148](), [diaphora_ida.py:2528-2616]()

## Diffing and Transaction Management

The `diff` method in `CIDABinDiff` overrides the base class to handle IDA-specific UI registration and database attachment.

```python
def diff(self, other_db, result_db=None):
    # Attach the secondary database
    self.attach_database(other_db, "diff")
    # Execute core heuristics
    diaphora.CBinDiff.diff(self, other_db, result_db)
    # Register IDA-specific UI handlers
    self.register_menu_items()
```

### Transaction Management
Diaphora uses SQLite transactions extensively to ensure performance during mass exports. It commits the database every 1,000 functions by default or upon reaching specific thresholds defined in `diaphora_config.py`.

Sources: [diaphora_ida.py:1098-1150](), [diaphora_ida.py:1210-1225]()

## UI and Visualization

`CIDABinDiff` manages the visualization of differences through specialized IDA viewers.

### Comparison Pipeline
When a user selects a match in a `CIDAChooser`, `CIDABinDiff` dispatches to specific visualization methods.

```mermaid
graph LR
    UserAction["User Double-Clicks Match"] --> Dispatcher["CIDABinDiff Dispatcher"]
    
    Dispatcher -->|Assembly| AsmDiff["show_asm_diff()"]
    Dispatcher -->|Pseudocode| PseudoDiff["show_pseudo_diff()"]
    Dispatcher -->|Graph| GraphDiff["graph_diff()"]
    
    AsmDiff --> HTML["CHtmlViewer (HTML Diff)"]
    PseudoDiff --> HTML
    GraphDiff --> GView["CDiffGraphViewer (IDA Graph)"]
```

*   **`show_asm_diff`**: Uses `difflib.HtmlDiff` to generate side-by-side assembly comparisons. [diaphora_ida.py:1403-1479]()
*   **`show_pseudo_diff`**: Compares decompiled output, cleaning it via regexes defined in `config.CLEANING_RE`. [diaphora_ida.py:1579-1650]()
*   **`graph_diff`**: Uses `CDiffGraphViewer` to show color-coded nodes (added, deleted, modified) in a control flow graph. [diaphora_ida.py:1778-1800]()

Sources: [diaphora_ida.py:247-272](), [diaphora_ida.py:868-924](), [diaphora_ida.py:1403-1479]()

## Import and Porting

The class provides methods to port symbols and types from the diffed database to the current IDB.

*   **`import_one(ea1, ea2)`**: Ports name, prototype, and comments for a single function. [diaphora_ida.py:2116-2148]()
*   **`import_all()`**: Iterates through all "Best" and "Partial" matches to perform bulk porting. [diaphora_ida.py:2166-2206]()
*   **`import_definitions()`**: Imports structures, unions, and enums using `import_structures_and_enums`. [diaphora_ida.py:221-235]()

Sources: [diaphora_ida.py:2116-2206](), [diaphora_ida.py:221-235]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_ida.py](diaphora_ida.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



This page documents the user interface components of Diaphora, focusing on how the plugin integrates with IDA Pro's interface to present diffing results and provide interactive functionality. These components allow users to visually explore differences between binaries, navigate between matched functions, and import matching information.

## Overview and Architecture

Diaphora's UI system extends IDA Pro's native interface with specialized components that display and manipulate diffing results. The UI components include choosers (tabular result displays), viewers (for showing differences), forms (for configuration), and menu integrations. 

In modern versions of IDA (9.2+), Diaphora utilizes `PySide6` for its interface, while maintaining legacy support for `PyQt5` in older versions [diaphora_ida.py:69-74]().

### UI Component Relationships

The following diagram maps the relationship between IDA Pro's SDK classes and Diaphora's specific implementations:

```mermaid
graph TD
    subgraph "IDA SDK Base Classes"
        Choose["idaapi.Choose"]
        PluginForm["idaapi.PluginForm"]
        GraphViewer["idaapi.GraphViewer"]
        Form["idaapi.Form"]
        ActionHandler["ida_kernwin.action_handler_t"]
    end

    subgraph "Diaphora UI Implementations"
        CIDAChooser["CIDAChooser"] -- "Inherits" --> Choose
        CHtmlViewer["CHtmlViewer"] -- "Inherits" --> PluginForm
        CDiffGraphViewer["CDiffGraphViewer"] -- "Inherits" --> GraphViewer
        CCallGraphViewer["CCallGraphViewer"] -- "Inherits" --> GraphViewer
        CBinDiffExporterSetup["CBinDiffExporterSetup"] -- "Inherits" --> Form
        CDiaphoraAction["CDiaphoraAction"] -- "Inherits" --> ActionHandler
    end

    subgraph "Logic Controllers"
        CIDABinDiff["CIDABinDiff"] --> CIDAChooser
        CIDABinDiff --> CBinDiffExporterSetup
        diaphora_ida["diaphora_ida.py"] --> CDiaphoraAction
    end
```
Sources: [diaphora_ida.py:358-361](), [diaphora_ida.py:868-870](), [diaphora_ida.py:927-930](), [diaphora_ida.py:707-710](), [diaphora_ida.py:58-62]().

## Chooser System

The chooser system is the central UI component that displays diffing results in tabular format. It allows users to navigate, compare, and interact with matched functions.

### Chooser Item Structure
Diaphora defines specific indices for columns within the `CIDAChooser`. These indices align with the data exported by the core `diaphora.py` logic but are offset for the IDA interface.

| Column Constant | Definition | Source |
| :--- | :--- | :--- |
| `CHOOSER_ITEM_MAIN_EA` | Address of the function in the primary (current) IDB. | [diaphora_ida.py:81]() |
| `CHOOSER_ITEM_MAIN_NAME` | Name of the function in the primary IDB. | [diaphora_ida.py:82]() |
| `CHOOSER_ITEM_DIFF_EA` | Address of the function in the diff (secondary) SQLite DB. | [diaphora_ida.py:83]() |
| `CHOOSER_ITEM_DIFF_NAME` | Name of the function in the diff SQLite DB. | [diaphora_ida.py:84]() |
| `CHOOSER_ITEM_RATIO` | The similarity ratio (0.0 to 1.0) between functions. | [diaphora_ida.py:85]() |

### CIDAChooser Behavior
The `CIDAChooser` class [diaphora_ida.py:358-702]() manages the display of match categories (Best, Partial, Unreliable, etc.). Key behaviors include:

- **Color Coding**: Matches are color-coded based on their ratio and match type using `OnGetLineAttr` [diaphora_ida.py:644-686](). For example, functions with a ratio of 1.0 but different names are highlighted to indicate potential symbol changes.
- **Double-Click Action**: `OnSelectLine` [diaphora_ida.py:406-414]() triggers a jump to the address in the IDA disassembly view.
- **Context Menu**: Implemented via `OnPopup` [diaphora_ida.py:427-476](), it provides actions like "Diff assembly", "Diff pseudo-code", and "Import selected".

## Viewers

### HTML Diff Viewer
Diaphora uses a custom `CHtmlViewer` [extras/diaphora_local.py:164-190]() (and a similar implementation in [diaphora_ida.py:247-272]()) to display side-by-side differences.

The `CHtmlDiff` class [extras/diaphora_local.py:56-162]() generates the HTML table. It uses `difflib._mdiff` to calculate line-by-line changes and applies the following color constants:
- `DIFF_COLOR_ADDED`: `#aaffaa` (Green) [extras/diaphora_local.py:42]()
- `DIFF_COLOR_CHANGED`: `#ffff77` (Yellow) [extras/diaphora_local.py:43]()
- `DIFF_COLOR_SUBTRACTED`: `#ffaaaa` (Red) [extras/diaphora_local.py:44]()

### Graph Viewers
1. **CDiffGraphViewer** [diaphora_ida.py:868-924](): This viewer renders the Control Flow Graph (CFG) of two functions. It visualizes differences at the basic block level.
2. **CCallGraphViewer** [diaphora_ida.py:927-973](): Displays the callers and callees of a matched function, helping the researcher understand the context of a change within the larger program flow.

## Forms and External Integration

### CBinDiffExporterSetup
The `CBinDiffExporterSetup` class [diaphora_ida.py:707-829]() is the primary configuration form. It inherits from `idaapi.Form` and handles:
- Selecting the SQLite database to diff against.
- Configuring export settings (e.g., "Do not export basic blocks", "Export microcode").
- Heuristic toggles (e.g., "Relaxed calculations", "Use ML for matching").

### External Tool Integration
Diaphora allows users to delegate the diffing of assembly or pseudocode to external tools (like `meld`, `diff`, or `vimdiff`).
- **CExternalDiffingDialog**: A simple form to collect the command line for the external tool [diaphora_ida.py:1016-1031]().
- **External Invocation**: The plugin writes temporary files and executes the configured command [diaphora_ida.py:554-565]().

## Menu Integration

When installed as a plugin, Diaphora registers itself in the IDA menu structure via `CDiaphoraPlugin` [diaphora_plugin.py:71-113]().

### Menu Structure and Actions
The menu items are defined in a list [diaphora_plugin.py:44-55]() and attached to the "Diaphora/" path:

| Menu Label | Function Called | Description |
| :--- | :--- | :--- |
| `Diff or export` | `diaphora_ida.main` | Opens the initial setup form. |
| `Show results` | `diaphora_ida.show_choosers` | Re-opens the result tabs (Hotkey: F3). |
| `Load results` | `diaphora_ida.load_results` | Loads a `.diaphora` results file. |
| `Save results` | `diaphora_ida.save_results` | Saves current session results. |
| `Import definitions` | `diaphora_ida.import_definitions` | Imports structs/enums only. |
| `Local diff` | `local_diff` | Diffs two functions within the same IDB. |

```mermaid
sequenceDiagram
    participant User
    participant Menu as CDiaphoraPlugin
    participant Action as CDiaphoraAction
    participant Logic as diaphora_ida.py

    User->>Menu: Clicks "Diff or export"
    Menu->>Action: activate()
    Action->>Logic: main()
    Logic->>Logic: CBinDiffExporterSetup.Execute()
```
Sources: [diaphora_plugin.py:44-55](), [diaphora_plugin.py:58-69](), [diaphora_plugin.py:71-113]().

## Data Flow: From Match to Viewer

The following diagram illustrates how a user interaction in a Chooser flows through the system to generate a visual diff:

```mermaid
flowchart TD
    subgraph "UI Interaction Space"
        Chooser["CIDAChooser (Results Table)"]
        Popup["Context Menu (OnPopup)"]
    end

    subgraph "Logic Space (diaphora_ida.py)"
        CmdHandler["command_handler_t"]
        DiffGen["diff_asm / diff_pseudo"]
        HtmlGen["CHtmlDiff.make_file"]
    end

    subgraph "Display Space"
        Viewer["CHtmlViewer"]
    end

    Chooser -- "Right Click" --> Popup
    Popup -- "Select 'Diff pseudo-code'" --> CmdHandler
    CmdHandler -- "Invoke Action" --> DiffGen
    DiffGen -- "Get Pseudocode" --> HtmlGen
    HtmlGen -- "HTML String" --> Viewer
```
Sources: [diaphora_ida.py:301-319](), [diaphora_ida.py:427-476](), [diaphora_ida.py:247-272](), [extras/diaphora_local.py:119-152]().

---

# Page: Import and Export Features

# Import and Export Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_ida.py](diaphora_ida.py)
- [diaphora_import.py](diaphora_import.py)
- [diaphora_load.py](diaphora_load.py)
- [diaphora_load_and_import.py](diaphora_load_and_import.py)

</details>



## Purpose and Scope

This page documents the import and export functionality in Diaphora, which enables users to extract binary information from IDA Pro into SQLite databases and later import specific data back into IDA. These features form the foundation of Diaphora's binary diffing capabilities, allowing the tool to compare binaries by first exporting them to a standardized format.

For information about the IDA Pro integration in general, see [IDA Pro Integration](), and for specific UI components see [UI Components]().

## Overview

Diaphora's import and export system serves two primary purposes:

1.  **Export**: Converting binary analysis data from IDA Pro into SQLite databases for diffing.
2.  **Import**: Bringing diffing results and definitions back into IDA Pro for analysis.

### System Flow: Natural Language to Code Entity Space

The following diagram maps high-level user actions to the specific Python scripts and classes that handle the data flow.

```mermaid
flowchart TD
    subgraph IDA["IDA Pro Environment"]
        direction LR
        Binary["Binary File"]
        ExportDialog["CBinDiffExporterSetup\n(diaphora_ida.py)"]
        ImportMenu["Import Menu Options"]
    end

    subgraph Databases["Database Files"]
        direction LR
        SQLite1["Primary SQLite DB"]
        SQLite2["Secondary SQLite DB"]
        ResultsDB["Results SQLite DB (.diaphora)"]
    end

    subgraph Core["Diaphora Core"]
        direction LR
        Differ["CBinDiff\n(diaphora.py)"]
    end

    subgraph Scripts["Launcher Scripts"]
        LoadScript["diaphora_load.py"]
        ImportScript["diaphora_import.py"]
    end

    Binary --> |"Export"| ExportDialog
    ExportDialog --> |"CIDABinDiff.do_export()"| SQLite1
    SQLite1 --> |"CBinDiff.diff()"| Differ
    SQLite2 --> |"CBinDiff.diff()"| Differ
    Differ --> |"CBinDiff.save_results()"| ResultsDB
    
    LoadScript --> |"calls"| LoadResults["CIDABinDiff.load_results()"]
    ImportScript --> |"calls"| ImportDef["CIDABinDiff.import_definitions()"]
    
    LoadResults --> |"reads"| ResultsDB
    ImportDef --> |"reads"| SQLite1
    
    LoadResults --> |"updates"| Binary
    ImportDef --> |"updates"| Binary
```
Sources: [diaphora_ida.py:164-194](), [diaphora_load.py:22-34](), [diaphora_import.py:22-34](), [diaphora_ida.py:1260-1306]()

## Launcher Scripts and Module Reloading

Diaphora uses a specific pattern for its launcher scripts (`diaphora_load.py`, `diaphora_import.py`) to ensure that any changes made to the core logic are reflected without restarting IDA Pro.

### The Module-Reload Pattern
The scripts use `importlib.reload(diaphora_ida)` before executing their primary functions. This is critical for development and ensuring the latest plugin state is used.

*   **`diaphora_load.py`**: A wrapper that reloads `diaphora_ida` and calls `load_results()`. [diaphora_load.py:22-31]()
*   **`diaphora_import.py`**: A wrapper that reloads `diaphora_ida` and calls `import_definitions()`. [diaphora_import.py:22-31]()
*   **`diaphora_load_and_import.py`**: A specialized script designed for batch processing, taking command-line arguments via `idc.ARGV` to load a results file and import all matches automatically. [diaphora_load_and_import.py:23-31]()

## Export Functionality

The export function extracts binary information from the current IDA database into a SQLite database.

### Export Workflow

```mermaid
flowchart TD
    Start([Start Export]) --> Dialog["CBinDiffExporterSetup.get_options()"]
    Dialog --> |"User configures options"| Options["Export Options"]
    Options --> |"CIDABinDiff.export()"| CheckHooks["Check Project Scripts/Hooks"]
    CheckHooks --> Transaction["CIDABinDiff.commit_and_start_transaction()"]
    Transaction --> ExportLoop["Function Export Process"]
    
    subgraph ExportLoop["Function Export Process"]
        direction TB
        ReadFunction["CIDABinDiff.read_function()"] --> ClearPseudo["CIDABinDiff.clear_pseudo_fields()"]
        ClearPseudo --> SaveFunction["CIDABinDiff.save_function()"]
    end
    
    ExportLoop --> |"Periodically commit"| Transaction
    ExportLoop --> ExportExtra["Additional Data Export"]
    
    subgraph ExportExtra["Additional Data Export"]
        direction TB
        Callgraph["CIDABinDiff.save_callgraph()"] --> Structures["CIDABinDiff.export_structures()"]
        Structures --> TypeLibs["CIDABinDiff.export_til()"]
        TypeLibs --> CompUnits["CIDABinDiff.save_compilation_units()"]
    end
    
    ExportExtra --> CreateIndices["CIDABinDiff.create_indices()"]
    CreateIndices --> Finish([Export Complete])
```
Sources: [diaphora_ida.py:1167-1259](), [diaphora_ida.py:1260-1306]()

### Export Configuration and Data
The `CBinDiffExporterSetup` class manages the UI for export settings [diaphora_ida.py:706-827](). Key data exported includes:
*   **Function Summaries**: Exported by default, but can be limited to summaries only for huge databases (>100k functions) to save space. [diaphora_ida.py:101-108]()
*   **Structures/Enums**: Handled by `export_structures()` and `export_enums()`.
*   **Type Libraries**: Handled by `export_til()`.

## Import Functionality

Importing allows bringing data from a Diaphora SQLite database or a `.diaphora` results file back into the IDA environment.

### Key Import Functions in CIDABinDiff

| Function | Purpose |
| :--- | :--- |
| `load_results()` | Prompts for a `.diaphora` file and populates the results choosers. [diaphora_ida.py:186-194]() |
| `save_results()` | Prompts for a filename to save the current diffing session state. [diaphora_ida.py:164-172]() |
| `import_definitions()` | Imports only structures, unions, and enumerations from a selected database. [diaphora_ida.py:221-228]() |
| `load_and_import_all_results()` | Loads a result file and automatically imports all matches into the IDB. [diaphora_ida.py:174-184]() |

### Data Flow: Results to IDA
The following diagram illustrates how a results file is processed back into the IDA database.

```mermaid
flowchart TD
    File[".diaphora Results File"] --> Load["CIDABinDiff.load_results()"]
    Load --> SQLite["sqlite3.connect()"]
    SQLite --> Query["SELECT main_db, diff_db FROM config"]
    Query --> ImportAll["CIDABinDiff.load_and_import_all_results()"]
    ImportAll --> IDA["IDA Pro IDB Update"]
```
Sources: [diaphora_ida.py:186-219](), [diaphora_load_and_import.py:23-28]()

## Database Structure (Export Schema)

The exported SQLite database uses several tables to represent the binary. The schema is optimized for diffing queries.

| Table | Code Entity Mapping |
| :--- | :--- |
| `functions` | Metadata for functions (name, EA, complexity, etc.) |
| `instructions` | Individual instruction data and comments. |
| `basic_blocks` | CFG nodes and their properties. |
| `callgraph` | Relationships extracted via `save_callgraph()`. |
| `compilation_units` | Groupings of functions by source file (LFA). |

Sources: [diaphora_ida.py:1132-1150](), [diaphora_ida.py:1418-1458]()

## Recovery and Transaction Management

To ensure data integrity during lengthy exports or imports:
*   **Crash Recovery**: `CIDABinDiff.do_export()` checks for a crash indicator and can resume exports. [diaphora_ida.py:1274-1295]()
*   **Transactions**: `commit_and_start_transaction()` is called periodically during export to ensure that progress is saved to the SQLite DB without the overhead of committing every single function. [diaphora_ida.py:1177-1187]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_config.py](diaphora_config.py)

</details>



Diaphora offers a comprehensive configuration system that controls all aspects of the binary diffing tool's behavior. This page documents the configuration options available in Diaphora and explains how to customize them for different binary diffing scenarios.

For information about the overall architecture of Diaphora, see [Architecture Overview](#1.2). For details on the heuristics system that many configuration options affect, see [Heuristics System](#3).

## Configuration System Overview

Diaphora's configuration is centralized in a single Python module, `diaphora_config.py`. This file contains numerous parameters organized into logical categories that control different aspects of the tool's behavior.

Title: Configuration Logic Flow
```mermaid
graph TD
    subgraph "diaphora_config.py"
        [Visual_UI_Settings] --> [UIComponents]
        [Export_Diffing_Options] --> [CoreDiffing]
        [Export_Diffing_Options] --> [IDAIntegration]
        [SQL_SQLite_Options] --> [DatabaseSystem]
        [Heuristics_Config] --> [HeuristicsSystem]
        [ML_Config] --> [MLSystem]
    end
    
    subgraph "Code Entities"
        [UIComponents]:::code
        [CoreDiffing]:::code
        [IDAIntegration]:::code
        [HeuristicsSystem]:::code
        [MLSystem]:::code
        [DatabaseSystem]:::code
    end

    classDef code font-family:monospace,fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [diaphora_config.py:1-223]()

As noted in the file comments, the configuration file is a regular Python script, allowing users to add custom code if needed:

```python
# Behold, Diaphora 3.X configuration options ahead!
# This configuration file is a normal python script...
```

Sources: [diaphora_config.py:1-6]()

## Configuration Categories

For a deep dive into every available setting, see **[Configuration Options](#5.1)**.

### Visual/UI Configuration
These settings control the visual appearance of Diaphora's user interface in IDA Pro, such as `CALLGRAPH_COLOR_TARGET` or `DIFF_COLOR_ADDED`.
Sources: [diaphora_config.py:16-42]()

### Export and Diffing Options
These settings control what gets exported from binary files and how the diffing process works. This includes flags like `EXPORTING_USE_DECOMPILER` and `DIFFING_ENABLE_SLOW_HEURISTICS`.
Sources: [diaphora_config.py:44-77](), [diaphora_config.py:84-84]()

### SQL and SQLite Options
These settings configure database behavior for Diaphora's SQLite databases, including `SQLITE_JOURNAL_MODE` (defaulting to "WAL") and `SQL_MAX_PROCESSED_ROWS`.
Sources: [diaphora_config.py:87-98]()

### Heuristics Configuration
These settings fine-tune the heuristic matching algorithms, such as `MATCHES_BONUS_RATIO` and `DEFAULT_PARTIAL_RATIO`.
Sources: [diaphora_config.py:101-183]()

## Machine Learning Integration

Diaphora can use machine learning to improve function matching accuracy by using a trained `DecisionTreeClassifier`. This functionality is primarily handled by the `ml/basic_engine.py` module.

Title: ML Feature Extraction and Prediction
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        [Config_Enable_ML] --> [Load_Model]
        [Load_Model] --> [Predict_Match]
        [Predict_Match] --> [Boost_Ratio]
    end
    
    subgraph "Code Entity Space"
        [ML_USE_TRAINED_MODEL]:::code --> [diaphora-amalgamation-model.pkl]:::code
        [diaphora-amalgamation-model.pkl]:::code --> [get_model_comparison_data]:::code
        [get_model_comparison_data]:::code --> [ML_TRAINED_MODEL_MATCH_SCORE]:::code
    end

    [Config_Enable_ML] --- [ML_USE_TRAINED_MODEL]
    [Load_Model] --- [diaphora-amalgamation-model.pkl]
    [Predict_Match] --- [get_model_comparison_data]
    [Boost_Ratio] --- [ML_TRAINED_MODEL_MATCH_SCORE]

    classDef code font-family:monospace,fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [diaphora_config.py:204-213](), [ml/basic_engine.py:151-157]()

For details on how the ML engine extracts features and how the `DecisionTreeClassifier` is applied, see **[Machine Learning Integration](#5.2)**.

## Adaptive Performance Thresholds

Diaphora automatically adjusts its behavior based on the size of the binary being analyzed to maintain performance.

| Threshold Variable | Value | Impact |
|--------------------|-------|--------|
| `MIN_FUNCTIONS_TO_DISABLE_SLOW` | 4001 | Automatically disables slow SQL queries |
| `MIN_FUNCTIONS_TO_CONSIDER_MEDIUM` | 8001 | Disables resource-intensive exports like microcode |
| `MIN_FUNCTIONS_TO_CONSIDER_HUGE` | 100000 | Recommends exporting function summaries only |

Sources: [diaphora_config.py:69-77]()

## How to Modify Configuration

1. **Locate**: Find `diaphora_config.py` in the root directory.
2. **Edit**: Modify variables directly. Since it is a Python script, you can use logic (e.g., `if os.environ.get(...)`).
3. **Apply**: Changes take effect upon the next execution of the exporter or the diffing engine.

For advanced customization via code, see the [Hooks System](#6.1).

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_config.py](diaphora_config.py)

</details>



This page documents the available configuration settings in Diaphora, the binary diffing tool. Diaphora offers extensive customization options that control its behavior, performance, and output. All configuration settings are defined in the `diaphora_config.py` file, which serves as a central location for adjusting the system's operation.

For information about machine learning integration specifically, see [Machine Learning Integration](5.2).

## Configuration File Overview

Diaphora uses a Python-based configuration file rather than a simple INI or JSON format, allowing for greater flexibility. The configuration file is a regular Python script that can be edited to customize Diaphora's behavior.

```mermaid
graph TD
    subgraph "Configuration_System"
        Config["diaphora_config.py"]
        ConfigDir["CONFIGURATION_DIRECTORY"]
        ConfigPath["CONFIGURATION_FILE_PATH"]
    end
    
    subgraph "Core_Functionality"
        Core["CBinDiff"]
        Heuristics["Heuristics_System"]
        ML["Machine_Learning"]
    end
    
    subgraph "UI_Components"
        Diff["Diff_Viewers"]
        CallGraph["Call_Graph"]
        HighlightFunc["Function_Highlighting"]
    end
    
    Config --> ConfigDir
    Config --> ConfigPath
    Config --> Core
    Config --> Heuristics
    Config --> ML
    Config --> Diff
    Config --> CallGraph
    Config --> HighlightFunc
```

Sources: [diaphora_config.py:1-14]()

## Visual and UI Configuration Options

Diaphora offers various options to customize the appearance of the interface, including colors for the call graph viewer nodes, diff displays, function highlighting, and control flow graph differences.

### Display Colors

Diaphora uses different color schemes for various parts of the UI:

| Configuration Option | Description | Default Value |
|----------------------|-------------|---------------|
| `CALLGRAPH_COLOR_TARGET` | Color for target nodes in call graph | 0xEEFF00 |
| `CALLGRAPH_COLOR_CALLER` | Color for caller nodes in call graph | 0xFFFFFF |
| `CALLGRAPH_COLOR_CALLEE` | Color for callee nodes in call graph | 0xFFFFFF |
| `DIFF_COLOR_ADDED` | Color for added content in diffs | "#aaffaa" |
| `DIFF_COLOR_CHANGED` | Color for changed content in diffs | "#ffff77" |
| `DIFF_COLOR_SUBTRACTED` | Color for subtracted content in diffs | "#ffaaaa" |
| `DIFF_COLOR_LINE_NO` | Color for line numbers in diffs | "#e0e0e0" |
| `HIGHLIGHT_FUNCTION_BEST` | Color for highlighting best match functions | 0xffff99 |
| `HIGHLIGHT_FUNCTION_PARTIAL` | Color for highlighting partial match functions | 0x99ff99 |
| `HIGHLIGHT_FUNCTION_UNRELIABLE` | Color for highlighting unreliable match functions | 0x9999ff |
| `GRAPH_BBLOCK_MATCH_PARTIAL` | Color for partially matched basic blocks in graphs | 0xCCFFFF |
| `GRAPH_BBLOCK_MATCH_PERFECT` | Color for perfectly matched basic blocks in graphs | 0xFFFFFF |
| `GRAPH_BBLOCK_MATCH_NONE` | Color for unmatched basic blocks in graphs | 0xCCCCFF |

Sources: [diaphora_config.py:16-42]()

## Diffing and Export Configuration

These options control how Diaphora performs diffing and exports binary information to databases.

```mermaid
flowchart TD
    subgraph "Diffing_Configuration"
        direction LR
        DiffUnreliable["DIFFING_ENABLE_UNRELIABLE"]
        DiffRelaxed["DIFFING_ENABLE_RELAXED_RATIO"]
        DiffExperimental["DIFFING_ENABLE_EXPERIMENTAL"]
        DiffSlow["DIFFING_ENABLE_SLOW_HEURISTICS"]
        DiffIgnoreSub["DIFFING_IGNORE_SUB_FUNCTION_NAMES"]
        DiffIgnoreAll["DIFFING_IGNORE_ALL_FUNCTION_NAMES"]
        DiffIgnoreSmall["DIFFING_IGNORE_SMALL_FUNCTIONS"]
    end
    
    subgraph "Export_Configuration"
        direction LR
        ExpDecompiler["EXPORTING_USE_DECOMPILER"]
        ExpExcludeThunk["EXPORTING_EXCLUDE_LIBRARY_THUNK"]
        ExpNonIDA["EXPORTING_ONLY_NON_IDA_SUBS"]
        ExpSummaries["EXPORTING_FUNCTION_SUMMARIES_ONLY"]
        ExpMicrocode["EXPORTING_USE_MICROCODE"]
        ExpCompUnits["EXPORTING_COMPILATION_UNITS"]
    end
    
    subgraph "Performance_Configuration"
        ExpFuncCommit["EXPORTING_FUNCTIONS_TO_COMMIT"]
        CommitGUI["COMMIT_AFTER_EACH_GUI_UPDATE"]
        MinFuncDisableSlow["MIN_FUNCTIONS_TO_DISABLE_SLOW"]
        MinFuncMedium["MIN_FUNCTIONS_TO_CONSIDER_MEDIUM"]
        MinFuncHuge["MIN_FUNCTIONS_TO_CONSIDER_HUGE"]
    end
    
    DiffConfig["Diffing_Process"] --> DiffUnreliable
    DiffConfig --> DiffRelaxed
    DiffConfig --> DiffExperimental
    DiffConfig --> DiffSlow
    DiffConfig --> DiffIgnoreSub
    DiffConfig --> DiffIgnoreAll
    DiffConfig --> DiffIgnoreSmall
    
    ExpConfig["Export_Process"] --> ExpDecompiler
    ExpConfig --> ExpExcludeThunk
    ExpConfig --> ExpNonIDA
    ExpConfig --> ExpSummaries
    ExpConfig --> ExpMicrocode
    ExpConfig --> ExpCompUnits
    
    ExpConfig --> ExpFuncCommit
    ExpConfig --> CommitGUI
    ExpConfig --> MinFuncDisableSlow
    ExpConfig --> MinFuncMedium
    ExpConfig --> MinFuncHuge
```

### Diffing Options

| Option | Description | Default |
|--------|-------------|---------|
| `DIFFING_ENABLE_UNRELIABLE` | Enable unreliable matching heuristics | False |
| `DIFFING_ENABLE_RELAXED_RATIO` | Enable relaxed ratio calculations | False |
| `DIFFING_ENABLE_EXPERIMENTAL` | Enable experimental heuristics | True |
| `DIFFING_ENABLE_SLOW_HEURISTICS` | Enable slow but potentially useful heuristics | True |
| `DIFFING_IGNORE_SUB_FUNCTION_NAMES` | Ignore "sub_" function name prefix in matching | True |
| `DIFFING_IGNORE_ALL_FUNCTION_NAMES` | Completely ignore function names in matching | False |
| `DIFFING_IGNORE_SMALL_FUNCTIONS` | Ignore small functions, which often cause false positives | False |

### Export Options

| Option | Description | Default |
|--------|-------------|---------|
| `EXPORTING_USE_DECOMPILER` | Use decompiler for function analysis | True |
| `EXPORTING_EXCLUDE_LIBRARY_THUNK` | Exclude library thunk functions | True |
| `EXPORTING_ONLY_NON_IDA_SUBS` | Only export non-IDA subroutines | True |
| `EXPORTING_FUNCTION_SUMMARIES_ONLY` | Export only function summaries (smaller DB) | False |
| `EXPORTING_USE_MICROCODE` | Use microcode for analysis (better results) | True |
| `EXPORTING_COMPILATION_UNITS` | Find and use compilation units | True |

### Performance-Related Options

| Option | Description | Default |
|--------|-------------|---------|
| `EXPORTING_FUNCTIONS_TO_COMMIT` | Number of rows to insert before committing transaction | 5000 |
| `COMMIT_AFTER_EACH_GUI_UPDATE` | Commit after each GUI update for recovery from errors | True |
| `MIN_FUNCTIONS_TO_DISABLE_SLOW` | Minimum functions count to disable slow queries | 4001 |
| `MIN_FUNCTIONS_TO_CONSIDER_MEDIUM` | Minimum functions to consider medium size (affects optimizations) | 8001 |
| `MIN_FUNCTIONS_TO_CONSIDER_HUGE` | Minimum functions to consider huge size | 100000 |
| `FUZZY_HASHING_BLOCK_SIZE` | Block size for generating fuzzy hashes | 512 |

Sources: [diaphora_config.py:44-84]()

## Database and SQL Configuration

Diaphora uses SQLite databases to store binary information for diffing. These options control the database behavior and query performance.

```mermaid
graph TD
    subgraph "SQL_Configuration"
        SQLMaxRows["SQL_MAX_PROCESSED_ROWS"]
        SQLTimeout["SQL_TIMEOUT_LIMIT"]
    end
    
    subgraph "SQLite_Configuration"
        SQLiteJournal["SQLITE_JOURNAL_MODE"]
        SQLiteSync["SQLITE_PRAGMA_SYNCHRONOUS"]
    end
    
    Database[("SQLite_Database")] --- SQLMaxRows
    Database --- SQLTimeout
    Database --- SQLiteJournal
    Database --- SQLiteSync
```

| Option | Description | Default |
|--------|-------------|---------|
| `SQL_MAX_PROCESSED_ROWS` | Maximum rows to process per heuristic | 1000000 |
| `SQL_TIMEOUT_LIMIT` | SQL query timeout in seconds | 300 (5 minutes) |
| `SQLITE_JOURNAL_MODE` | SQLite journal mode (DELETE, WAL, MEMORY, etc.) | "WAL" |
| `SQLITE_PRAGMA_SYNCHRONOUS` | SQLite synchronous mode (0/OFF to 3/EXTRA) | "1" (NORMAL) |

Sources: [diaphora_config.py:86-98]()

## Heuristics Configuration

Heuristics are central to Diaphora's function matching capabilities. These options control how heuristics operate and their matching thresholds.

### Matching Ratio Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `MATCHES_BONUS_RATIO` | Bonus ratio added to matches with same name or derived from known good matches | 0.01 |
| `DECIMAL_VALUES` | Decimal digits format for calculations and display | "7f" |
| `DEFAULT_PARTIAL_RATIO` | Minimum ratio for partial matches | 0.5 |
| `DEFAULT_TRUSTED_PARTIAL_RATIO` | Minimum ratio for trusted partial matches | 0.3 |
| `INCREASE_RATIO_PER_CONSTANT_MATCH_SAME_CPU` | Ratio increase per constant match (same CPU) | 0.006 |
| `INCREASE_RATIO_PER_CONSTANT_MATCH` | Ratio increase per constant match (different CPU) | 0.008 |

### Heuristic Behavior Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `MAX_FUNCTIONS_PER_GAP` | Maximum functions in a gap for "Local Affinity" heuristic | 100 |
| `SQL_DEFAULT_POSTFIX` | SQL WHERE clause to filter small functions (usually > 5 instructions) | See config file |
| `MINIMUM_RARE_MD_INDEX` | Minimum MD-Index for structural equality in relaxed mode | 10.0 |
| `DIFFING_MATCHES_MAX_DIFFERENT_BBLOCKS_PERCENT` | Maximum different basic blocks percentage | 25 |
| `DIFFING_MATCHES_MIN_BBLOCKS` | Minimum basic blocks for diffing matches heuristic | 3 |
| `RELATED_MATCHES_MIN_RATIO` | Minimum ratio for related matches in compilation units | 0.8 |

### Text Cleaning for Comparison

Diaphora cleans up pseudo-code and assembly to improve comparison ratios by removing or replacing auto-generated IDA names:

1. `CLEANING_CMP_REPS`: List of string patterns (e.g., `loc_`, `sub_`, `qword_`) to replace in code for comparison.
2. `CLEANING_CMP_REMS`: List of string patterns (e.g., `dword ptr `, `byte ptr `) to remove in code for comparison.

### Speedup Options

| Option | Description | Default |
|--------|-------------|---------|
| `SPEEDUP_STRIPPED_BINARIES_MIN_PERCENT` | Minimum address match percent to enable stripped binary speedup | 99.0 |
| `SPEEDUP_PATCH_DIFF_SYMBOLS_MIN_PERCENT` | Minimum symbol match percent to enable patch diff speedup | 90.0 |
| `SPEEDUP_PATCH_DIFF_RENAMED_FUNCTION_MIN_RATIO` | Minimum ratio for renamed function matching | 0.6 |

Sources: [diaphora_config.py:101-200]()

## Machine Learning Integration Configuration

Diaphora can use machine learning to improve matching accuracy. These options control this integration.

```mermaid
flowchart TD
    subgraph "ML_Configuration"
        UseModel["ML_USE_TRAINED_MODEL"]
        Model["ML_TRAINED_MODEL"]
        MatchScore["ML_TRAINED_MODEL_MATCH_SCORE"]
        DebugShow["ML_DEBUG_SHOW_MATCHES"]
    end
    
    subgraph "ML_Engine"
        MLAvailable["ML_AVAILABLE"]
        ModelData["get_model_comparison_data()"]
    end
    
    Diff["Diffing_Process"] --> UseModel
    UseModel -->|True| Model
    UseModel -->|False| SkipML["Skip_ML"]
    
    Model --> MatchScore
    Model --> DebugShow
    
    UseModel --> MLAvailable
    MLAvailable -->|True| ModelData
    MLAvailable -->|False| SkipML
```

| Option | Description | Default |
|--------|-------------|---------|
| `ML_USE_TRAINED_MODEL` | Enable use of trained machine learning model | True |
| `ML_TRAINED_MODEL` | Path to trained model file | "ml/diaphora-amalgamation-model.pkl" |
| `ML_TRAINED_MODEL_MATCH_SCORE` | Score added to similarity ratio for positive ML match | 0.15 |
| `ML_DEBUG_SHOW_MATCHES` | Show chooser with all ML-matched functions | True |

The machine learning engine (`basic_engine.py`) provides the `get_model_comparison_data()` function that extracts features from functions for classification. The system requires the following Python libraries to be available:
- `joblib`
- `sklearn`
- `pandas`

If these libraries are not available, the `ML_AVAILABLE` flag is set to `False`, and machine learning features are disabled.

Sources: [diaphora_config.py:203-218](), [ml/basic_engine.py:1-158]()

## Miscellaneous Configuration Options

### Script Execution

| Option | Description | Default |
|--------|-------------|---------|
| `RUN_DEFAULT_SCRIPTS` | Enable running default scripts | True |
| `DEFAULT_SCRIPT_PATCH_DIFF` | Path to default patch diffing script | "scripts/patch_diff_vulns.py" |

### Thread Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `THREADS_WAIT_TIME` | Time in seconds to wait for threads to join | 1 |

### Warnings and Workarounds

| Option | Description | Default |
|--------|-------------|---------|
| `SHOW_IMPORT_WARNINGS` | Show warnings about missing optional imports | True |
| `DIAPHORA_WORKAROUND_MAX_TINFO_T` | Enable workaround for IDA bug | False |

Sources: [diaphora_config.py:185-223]()

## Using Configuration Options

To customize Diaphora's behavior, you'll need to edit the `diaphora_config.py` file, which you can find in the main Diaphora directory. Since the configuration file is a Python script, you can directly modify values, add conditionals, or even define functions to customize the behavior.

Example of modifying configuration options:

1. **Performance focus**:
   ```python
   DIFFING_ENABLE_SLOW_HEURISTICS = False
   EXPORTING_USE_MICROCODE = False
   ```

2. **Aggressive matching**:
   ```python
   DIFFING_ENABLE_UNRELIABLE = True
   DIFFING_ENABLE_RELAXED_RATIO = True
   DEFAULT_PARTIAL_RATIO = 0.4
   ```

3. **Large binary handling**:
   ```python
   EXPORTING_FUNCTION_SUMMARIES_ONLY = True
   SQLITE_JOURNAL_MODE = "MEMORY"
   ```

Remember that configuration changes will take effect the next time you start Diaphora.

Sources: [diaphora_config.py:1-223]()

---

# Page: Machine Learning Integration

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_config.py](diaphora_config.py)
- [jkutils/threads.py](jkutils/threads.py)
- [ml/__init__.py](ml/__init__.py)
- [ml/basic_engine.py](ml/basic_engine.py)
- [ml/diaphora-amalgamation-model.pkl](ml/diaphora-amalgamation-model.pkl)

</details>



This document describes the machine learning (ML) integration in Diaphora, explaining how trained models are used to enhance the accuracy of binary diffing results. Machine learning serves as an additional layer in the function matching process, helping to identify matches that traditional heuristics might miss or to validate uncertain matches.

## Overview of Machine Learning in Diaphora

Diaphora uses a trained machine learning model to improve the accuracy of function matching during binary diffing. ML is applied after the standard heuristic-based matching phases to further refine results. The engine responsible for this logic is located in `ml/basic_engine.py`.

### Code Entity to System Mapping

The following diagram bridges the "Natural Language Space" of machine learning concepts to the "Code Entity Space" within Diaphora.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Concept_Feat["Feature Extraction"]
        Concept_Model["Classification Model"]
        Concept_Schema["Data Schema"]
        Concept_Score["Similarity Scoring"]
    end

    subgraph "Code Entity Space"
        Entity_Engine["ml/basic_engine.py"]
        Entity_Fields["DATA_FRAME_FIELDS"]
        Entity_Model["diaphora-amalgamation-model.pkl"]
        Entity_Func["get_model_comparison_data()"]
        Entity_Ratio["int_compare_ratio()"]
    end

    Concept_Feat --- Entity_Func
    Concept_Model --- Entity_Model
    Concept_Schema --- Entity_Fields
    Concept_Score --- Entity_Ratio
    Entity_Engine --- Entity_Func
```
Sources: [ml/basic_engine.py:1-40](), [ml/diaphora-amalgamation-model.pkl:1-12]()

## ML Integration Architecture

The machine learning integration consists of several components that work together to evaluate potential function matches. It utilizes a `DecisionTreeClassifier` [ml/diaphora-amalgamation-model.pkl:1-1]() to make predictions based on extracted features.

### Dependency Management and Graceful Degradation

Diaphora uses a specific pattern to handle missing ML dependencies (like `scikit-learn` or `pandas`). This is managed via the `ML_AVAILABLE` flag.

```mermaid
flowchart TD
    subgraph "ml/basic_engine.py"
        Start["Import Attempt"] --> TryLoad["try: import joblib, sklearn, pandas"]
        TryLoad --> Success["ML_AVAILABLE = True"]
        TryLoad --> Fail["except ImportError"]
        Fail --> CheckConfig{"config.SHOW_IMPORT_WARNINGS?"}
        CheckConfig -->|Yes| Warn["Print missing library warning"]
        CheckConfig -->|No| SetFalse["ML_AVAILABLE = False"]
        Warn --> SetFalse
        SetFalse --> MockPD["class pd: DataFrame = None"]
    end
```
Sources: [ml/basic_engine.py:16-29]()

## Feature Engineering and Data Schema

The machine learning model relies on a set of features that represent characteristics of functions being compared. These are defined in the `DATA_FRAME_FIELDS` schema.

### DATA_FRAME_FIELDS Schema
The model expects a specific set of 19 fields to be present in the input `pandas.DataFrame` [ml/basic_engine.py:35-40]():

| Field Name | Description |
| :--- | :--- |
| `cpu`, `arch` | Boolean indicators for architecture similarity |
| `ratio` | The calculated similarity ratio between function pairs |
| `nodes`, `min_nodes`, `max_nodes` | Basic block count metrics |
| `edges`, `min_edges`, `max_edges` | Control flow edge metrics |
| `pseudocode_primes` | Prime-based hashing of the decompiled code |
| `strongly_connected` | SCC count metrics |
| `loops`, `min_loops`, `max_loops` | Loop detection metrics |
| `constants` | Comparison of numerical/string constants |
| `source_file` | Similarity of source file metadata |

Sources: [ml/basic_engine.py:35-40](), [ml/basic_engine.py:151-157]()

### Comparison Functions
The engine uses specialized functions to convert raw function data into these similarity features:
*   **`int_compare_ratio(v1, v2)`**: Calculates a similarity ratio for integers using `1 - (abs(v1 - v2) / max(v1, v2))` [ml/basic_engine.py:65-73]().
*   **`quick_ratio(buf1, buf2)`**: Uses `difflib.SequenceMatcher` (or `cdifflib` if available) to compare strings like pseudocode [ml/basic_engine.py:76-89]().
*   **`compare_list(val1, val2)`**: Calculates Jaccard-like similarity for JSON-encoded lists (used for constants or source files) [ml/basic_engine.py:92-103]().

## Implementation Details: get_model_comparison_data

The primary entry point for generating ML-ready data is `get_model_comparison_data(d, same_arch)` [ml/basic_engine.py:151-157]().

### Data Flow for Feature Extraction

```mermaid
flowchart TD
    DataDict["Input Dictionary 'd'"] --> CompareRow["compare_row(d, same_binary)"]
    
    subgraph "compare_row Logic"
        direction TB
        Loop["Iterate over FIELDS"]
        IntComp["int_compare_ratio()"]
        ListComp["compare_list()"]
        StrComp["quick_ratio()"]
        Loop --> IntComp
        Loop --> ListComp
        Loop --> StrComp
    end

    CompareRow --> OutputRow["COutputRow Object"]
    OutputRow --> DataFrame["pd.DataFrame([ret.values])"]
    DataFrame --> Final["DataFrame.loc[:, DATA_FRAME_FIELDS]"]
```
Sources: [ml/basic_engine.py:106-148](), [ml/basic_engine.py:151-157]()

## The ML Model: DecisionTreeClassifier

Diaphora bundles a pre-trained `DecisionTreeClassifier` from the `sklearn.tree` module [ml/diaphora-amalgamation-model.pkl:1-1]().

### Model Metadata
*   **Criterion**: `gini` [ml/diaphora-amalgamation-model.pkl:1-1]()
*   **Splitter**: `best` [ml/diaphora-amalgamation-model.pkl:1-1]()
*   **Feature Names**: The model is trained on the exact order of fields specified in `DATA_FRAME_FIELDS`, starting with `cpu` and ending with `source_file` [ml/diaphora-amalgamation-model.pkl:11-11]().
*   **Input Features**: 19 [ml/diaphora-amalgamation-model.pkl:11-11]().

## Integration with the Diffing Process

The ML engine is typically invoked during the final stages of the diffing process to validate potential matches or resolve ambiguities.

### Performance and Speed Options
Configuration settings in `diaphora_config.py` influence how ML and other heuristics are prioritized:
*   **`MIN_FUNCTIONS_TO_DISABLE_SLOW`**: If a binary has more than 4,001 functions, slow heuristics (which can include complex ML feature extraction) might be disabled [diaphora_config.py:71-71]().
*   **`SQL_MAX_PROCESSED_ROWS`**: Limits the number of rows processed per heuristic to 1,000,000 to prevent engine stalls [diaphora_config.py:90-90]().

Sources: [diaphora_config.py:71-90](), [ml/basic_engine.py:1-40]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [doc/examples/hooks/debug_helper.py](doc/examples/hooks/debug_helper.py)
- [doc/examples/hooks/hooks_example1.py](doc/examples/hooks/hooks_example1.py)
- [doc/examples/hooks/hooks_example2.py](doc/examples/hooks/hooks_example2.py)
- [extras/README.md](extras/README.md)
- [jkutils/IDAMagicStrings.py](jkutils/IDAMagicStrings.py)
- [scripts/patch_diff_vulns.py](scripts/patch_diff_vulns.py)

</details>



This document provides a high-level overview of specialized functionality and extension mechanisms in Diaphora. These features allow for deep customization of the export/diffing pipeline, automated vulnerability detection during patch analysis, and the reconstruction of high-level source information from stripped binaries.

## Hooks System

The hooks system allows users to customize Diaphora's behavior without modifying the core codebase. By defining a class and registering it in a `HOOKS` export, users can intercept the lifecycle of both the export and diffing processes.

### Hook Lifecycle and Integration

The following diagram illustrates how custom hooks (e.g., `CMyHooks` or `CDebuggingHelper`) bridge the gap between Diaphora's internal execution and user-defined logic.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        Filter["'Only export syscalls'"]
        Normalize["'Standardize build strings'"]
        Log["'Monitor export progress'"]
    end

    subgraph "Code Entity Space (diaphora_ida.py / diaphora.py)"
        direction TB
        ExportFunc["CIDABinDiff.read_function()"]
        Heuristics["CBinDiff.apply_heuristics()"]
        MatchLoop["CBinDiff.diff()"]
    end

    subgraph "Hook Implementation (scripts/hooks/)"
        HookClass["CMyHooks / CDebuggingHelper"]
        BExport["before_export_function()"]
        AExport["after_export_function()"]
        OMatch["on_match()"]
    end

    Filter -.-> BExport
    Normalize -.-> AExport
    Log -.-> HookClass

    ExportFunc --> BExport
    BExport --> ExportFunc
    ExportFunc --> AExport
    AExport --> ExportFunc
    MatchLoop --> OMatch
    OMatch --> MatchLoop
```
Sources: [doc/examples/hooks/hooks_example1.py:25-70](), [doc/examples/hooks/hooks_example2.py:11-109](), [doc/examples/hooks/debug_helper.py:11-49]()

For details, see [Hooks System](#6.1).

## Patch Analysis

Diaphora includes specialized logic for vulnerability research, specifically targeting the identification of security fixes in patches. This is primarily handled by the `CVulnerabilityPatches` class.

### Detection Mechanisms
The system performs analysis at three levels:
*   **Pseudocode Patterns**: Uses the `PATTERNS` list (containing strings like `cpy`, `alloc`, `ProbeForRead`) to find "unsafe" function usage [scripts/patch_diff_vulns.py:18-28]().
*   **Size Check Detection**: The `search_for_added_size_check` method identifies new `if` statements containing comparison operators from the `COMPARISONS` list [scripts/patch_diff_vulns.py:109-123]().
*   **Assembly Signedness**: Detects changes between signed and unsigned branch instructions (e.g., `jl` to `jb`) using the `SIGNED_UNSIGNED_LIST` [scripts/patch_diff_vulns.py:43-53]().

Results are aggregated into `CVulnSearchResults` and presented in a dedicated UI chooser [scripts/patch_diff_vulns.py:33-41]().

For details, see [Patch Analysis](#6.2).

## CodeCut and Module Boundaries

CodeCut is an integrated toolset designed to identify object file or module boundaries within a single monolithic binary. This is particularly useful for analyzing static libraries or firmware.

### Boundary Identification Workflow

```mermaid
graph LR
    subgraph "Binary Entities"
        Functions["Functions (ea)"]
        Xrefs["Xrefs / Callgraph"]
    end

    subgraph "CodeCut Engine (codecut/)"
        LFA["lfa.analyze()"]
        MaxCut["maxcut.analyze()"]
        Naming["modnaming.guess_module_names()"]
    end

    subgraph "Output Artifacts"
        CSV["_cc_results.csv"]
        GV["_mod_graph.gv"]
        MAP["_map.map"]
    end

    Functions --> LFA
    Xrefs --> MaxCut
    LFA --> MaxCut
    MaxCut --> Naming
    Naming --> CSV
    Naming --> GV
    Naming --> MAP
```
Sources: [codecut/cc_main.py:32-57](), [codecut/cc_base.py:65-165]()

CodeCut utilizes **LFA (Local Function Affinity)** and **MaxCut** algorithms to group functions into logical modules, outputting results in formats suitable for spreadsheet analysis or Graphviz visualization [codecut/cc_main.py:42-55]().

For details, see [CodeCut and Module Boundaries](#6.3).

## Magic Strings (IDA Magic Strings)

The `IDAMagicStrings.py` plugin (also known as IMS) leverages debugging strings and metadata to recover high-level context.

*   **Source Extraction**: Uses `SOURCE_FILES_REGEXP` to find file paths (e.g., `.c`, `.cpp`, `.rs`) within the binary's string table [jkutils/IDAMagicStrings.py:59-69]().
*   **Function Name Guessing**: If `nltk` is available, it uses Natural Language Toolkit to tokenize and tag strings to guess function names [jkutils/IDAMagicStrings.py:39-47](), [jkutils/IDAMagicStrings.py:93-108]().
*   **Language Detection**: Maps file extensions to programming languages (e.g., `.go` to Golang, `.ml` to OCaml) [jkutils/IDAMagicStrings.py:61-68]().

For details, see [Magic Strings](#6.4).

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/examples/hooks/debug_helper.py](doc/examples/hooks/debug_helper.py)
- [doc/examples/hooks/exclude_heuristics.py](doc/examples/hooks/exclude_heuristics.py)
- [doc/examples/hooks/hooks_example1.py](doc/examples/hooks/hooks_example1.py)
- [doc/examples/hooks/hooks_example2.py](doc/examples/hooks/hooks_example2.py)

</details>



The Hooks System in Diaphora provides a mechanism to customize and extend the behavior of the binary diffing engine without modifying the core source code. It allows users to inject custom logic at strategic points in the diffing lifecycle, from initial function export in IDA Pro to the execution of SQL-based matching heuristics.

## Overview of the Hooks System

The Hooks System utilizes a plugin-like architecture where a user-provided Python script defines a class containing specific hook methods. These methods are called by the `CBinDiff` and `CIDABinDiff` classes during execution.

### Data Flow and Lifecycle

The following diagram illustrates the lifecycle of hooks during the export and diffing phases:

**Hook Lifecycle Diagram**
```mermaid
flowchart TD
    subgraph "Export Phase (IDA Pro)"
        E1["CIDABinDiff.read_function()"] --> H1["before_export_function()"]
        H1 -- "Return True" --> E2["Feature Extraction"]
        H1 -- "Return False" --> E3["Skip Function"]
        E2 --> H2["after_export_function()"]
        H2 --> E4["Save to SQLite"]
    end

    subgraph "Diffing Phase (CBinDiff)"
        D1["CBinDiff.diff()"] --> H3["get_heuristics()"]
        H3 --> D2["Heuristic Execution Loop"]
        D2 --> H4["on_launch_heuristic()"]
        H4 -- "Return SQL" --> D3["Execute SQL Query"]
        D3 --> H5["on_match()"]
        H5 -- "Return (True, ratio)" --> D4["Add to matches table"]
    end

    E4 -.-> D1
```
Sources: [doc/examples/hooks/hooks_example2.py:11-109](), [doc/examples/hooks/hooks_example1.py:32-68]()

## Hook Implementation Pattern

To implement hooks, a user must create a Python script that follows the `HOOKS/CATEGORY` export pattern. Diaphora searches for a dictionary named `HOOKS` and retrieves the class associated with the key `"DiaphoraHooks"`.

### Hook Class Structure
The class must accept the Diaphora object (either `CBinDiff` or `CIDABinDiff`) in its constructor.

```python
class CMyHooks:
  def __init__(self, diaphora_obj):
    """
    @diaphora_obj: The instance of CIDABinDiff (export) or CBinDiff (diffing).
    """
    self.diaphora = diaphora_obj

HOOKS = {"DiaphoraHooks": CMyHooks}
```
Sources: [doc/examples/hooks/hooks_example1.py:25-70](), [doc/examples/hooks/hooks_example2.py:109-109]()

## Export Hooks

Export hooks allow for filtering and transforming data as it is extracted from the disassembler.

### `before_export_function(ea, func_name)`
Called before Diaphora processes a function. Returning `False` prevents the function from being added to the export database.
*   **Use Case**: Filtering out specific libraries or only exporting functions with certain prefixes (e.g., `sys_`).

### `after_export_function(d)`
Called after all features (CFG, constants, AST primes, etc.) have been extracted into a dictionary `d`.
*   **Use Case**: Normalizing constants or strings. For example, replacing environment-specific build strings like `BUILD-1000` with a generic `GENERIC-BUILD-ID` to ensure matches across different builds.

Sources: [doc/examples/hooks/hooks_example1.py:32-68](), [doc/examples/hooks/debug_helper.py:20-27]()

## Heuristic and Matching Hooks

These hooks allow for fine-grained control over how Diaphora finds and validates matches between two databases.

### Heuristic Selection and Modification
| Hook Method | Description |
| :--- | :--- |
| `get_heuristics(category, heuristics)` | Receives the list of SQL-based heuristics for a category (Best, Partial, etc.). Allows adding or removing heuristics from the pipeline. |
| `on_launch_heuristic(name, sql)` | Executed immediately before a specific SQL heuristic runs. Allows modifying the SQL string (e.g., adding `WHERE` clauses). |
| `on_special_heuristic(heuristic, iteration)` | Controls non-SQL "special" heuristics. Returning `False` disables the heuristic for that iteration. |

Sources: [doc/examples/hooks/hooks_example2.py:32-54](), [doc/examples/hooks/exclude_heuristics.py:18-40]()

### Match Validation: `on_match`
The `on_match` hook is the final gatekeeper for a heuristic match. It receives the data for both functions and the calculated similarity ratio.

**Code Entity Association: Match Data**
```mermaid
flowchart LR
    subgraph "Natural Language"
        M["Match Validation"]
        F1["Source Function"]
        F2["Target Function"]
    end

    subgraph "Code Entity Space"
        H["on_match(func1, func2, description, ratio)"]
        D1["func1 dict: ea, bb, name, ast, md, pseudo, asm"]
        D2["func2 dict: ea, bb, name, ast, md, pseudo, asm"]
    end

    M --> H
    F1 --> D1
    F2 --> D2
```
Sources: [doc/examples/hooks/hooks_example2.py:67-99]()

## Practical Examples

### Function Filtering and Normalization
In `hooks_example1.py`, hooks are used to implement a complex export policy:
1.  **Selective Export**: If the database name contains "user", export everything. If "kernel", only export functions starting with `sys_` or `syscall_`.
2.  **String Normalization**: The `after_export_function` hook iterates through the exported dictionary and replaces variable build strings with a static identifier to facilitate matching.
Sources: [doc/examples/hooks/hooks_example1.py:32-68]()

### Heuristic Exclusion
The `exclude_heuristics.py` example demonstrates how to disable specific matching strategies. It checks the heuristic name against an `EXCLUDE_HEURISTICS` list within both `get_heuristics` and `on_special_heuristic`.
Sources: [doc/examples/hooks/exclude_heuristics.py:11-40]()

### Debugging Export Crashes
The `debug_helper.py` script provides a way to identify which function causes a crash during long export processes. It tracks the `last_ea` in `before_export_function` and reports it via `on_export_crash`.
Sources: [doc/examples/hooks/debug_helper.py:11-37]()

## Summary of Hook Methods

| Method | Context | Role |
| :--- | :--- | :--- |
| `before_export_function` | Export | Filter functions by address or name. |
| `after_export_function` | Export | Modify/Normalize extracted function features. |
| `on_export_crash` | Export | Handle or log errors during disassembler export. |
| `get_heuristics` | Diffing | Modify the list of heuristics to be executed. |
| `on_launch_heuristic` | Diffing | Modify the SQL query of a heuristic before execution. |
| `on_match` | Diffing | Accept/Reject a match or modify its similarity ratio. |
| `on_special_heuristic` | Diffing | Enable/Disable hardcoded special heuristics. |

Sources: [doc/examples/hooks/hooks_example2.py:11-109](), [doc/examples/hooks/debug_helper.py:11-49]()

---

# Page: Patch Analysis

# Patch Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/patch_diff_vulns.py](scripts/patch_diff_vulns.py)

</details>



## Purpose and Scope

Patch Analysis is a specialized vulnerability detection capability in Diaphora designed to identify potential security fixes between two binary versions. It leverages pattern matching, assembly-level signedness analysis, and pseudocode differencing to highlight changes that typically characterize vulnerability remediations, such as integer overflow fixes or boundary check additions.

The functionality is primarily implemented in `scripts/patch_diff_vulns.py` through the `CVulnerabilityPatches` class, which integrates with the core diffing engine via the hooks system.

Sources: [scripts/patch_diff_vulns.py:4-9](), [scripts/patch_diff_vulns.py:56-63]()

## Technical Architecture

The patch analysis system functions as a post-match processor. When the `CBinDiff` engine identifies a match with a similarity ratio less than 1.0, the `CVulnerabilityPatches` hook is triggered to inspect the specific differences.

### Core Data Structures

- **`CVulnerabilityPatches`**: The primary class managing the analysis state, result collection, and UI integration. It maintains a `self.dones` set to prevent redundant analysis of the same function pair [scripts/patch_diff_vulns.py:56-71]().
- **`CVulnSearchResults`**: A container class used to store findings, including a boolean `found` flag, a text `description` of the vulnerability type, and the specific `line` of code where the pattern was matched [scripts/patch_diff_vulns.py:33-41]().
- **`SIGNED_UNSIGNED_LIST`**: A bidirectional mapping of x86/common assembly mnemonics used to detect changes in comparison signedness (e.g., `jl` vs `jb`) [scripts/patch_diff_vulns.py:43-53]().

### Patch Analysis Logic Flow

The following diagram illustrates how `CVulnerabilityPatches` interacts with the `CIDABinDiff` object and processes matches.

Title: Patch Analysis Code Entity Interaction
```mermaid
graph TD
    subgraph "Diaphora IDA Integration"
        CIDB["CIDABinDiff"]
        CChooser["CChooser"]
    end

    subgraph "Patch Analysis Logic (patch_diff_vulns.py)"
        CVP["CVulnerabilityPatches"]
        VRes["CVulnSearchResults"]
        SUL["SIGNED_UNSIGNED_LIST"]
        Pats["PATTERNS"]
    end

    CIDB -- "triggers" --> CVP_OM["CVulnerabilityPatches.on_match()"]
    CVP_OM -- "1. Assembly Check" --> CVP_FVA["find_vulns_using_assembly()"]
    CVP_OM -- "2. Pseudocode Check" --> CVP_FVP["find_vulns_using_pseudocode()"]
    
    CVP_FVA -- "references" --> SUL
    CVP_FVP -- "calls" --> CVP_SPP["search_pseudo_patterns()"]
    CVP_FVP -- "calls" --> CVP_ASC["search_for_added_size_check()"]
    
    CVP_SPP -- "matches" --> Pats
    
    CVP_FVA -- "returns" --> VRes
    CVP_FVP -- "returns" --> VRes
    
    CVP_OM -- "updates" --> CChooser
    CVP -- "on_finish()" --> CChooser_Show["CChooser.show()"]
```
Sources: [scripts/patch_diff_vulns.py:56-238](), [scripts/patch_diff_vulns.py:43-53]()

## Detection Heuristics

### Assembly Signedness Analysis
The method `find_vulns_using_assembly` performs a `unified_diff` on the assembly listing of two functions [scripts/patch_diff_vulns.py:125-137](). It specifically looks for:
1. **Mnemonic Swaps**: Using `SIGNED_UNSIGNED_LIST`, it detects if a signed jump (like `jge`) was replaced by an unsigned jump (like `jae`) [scripts/patch_diff_vulns.py:155-161]().
2. **Branch Suffix Changes**: For architectures where branches use suffixes (like ARM), it checks if the "s" (signed) status of a branch instruction changed between versions [scripts/patch_diff_vulns.py:162-169]().

### Pseudocode Pattern Matching
The `find_vulns_using_pseudocode` method analyzes the diff of decompiled code [scripts/patch_diff_vulns.py:177-191](). It employs two main sub-routines:

1. **`search_pseudo_patterns`**: Scans added or modified lines for keywords defined in `PATTERNS`. This includes unsafe C functions (`strcpy`, `gets`), Windows APIs (`ShellExecute`, `CreateProcess`), and kernel-specific patterns (`ProbeForRead`) [scripts/patch_diff_vulns.py:93-107]().
2. **`search_for_added_size_check`**: Detects new `if` statements containing comparison operators (`<`, `>`, `<=`, `>=`) where the comparison is not against zero, suggesting a new bounds check was introduced [scripts/patch_diff_vulns.py:109-123]().

Title: Pattern Matching Logic Space
```mermaid
flowchart LR
    subgraph "Logic Entities"
        Match["on_match()"]
        AsmProc["find_vulns_using_assembly()"]
        PseudoProc["find_vulns_using_pseudocode()"]
    end

    subgraph "Code Patterns"
        PATTERNS["PATTERNS (list)"]
        COMPS["COMPARISONS (list)"]
        SUL["SIGNED_UNSIGNED_LIST (dict)"]
    end

    Match --> AsmProc
    Match --> PseudoProc

    AsmProc -- "detects swaps in" --> SUL
    PseudoProc -- "detects additions in" --> PATTERNS
    PseudoProc -- "detects checks in" --> COMPS
```
Sources: [scripts/patch_diff_vulns.py:18-30](), [scripts/patch_diff_vulns.py:43-53](), [scripts/patch_diff_vulns.py:177-204]()

## Data Flow and Reporting

The results are aggregated into a `CChooser` instance titled "Interesting matches" [scripts/patch_diff_vulns.py:70-71]().

1. **Filtering**: The system only processes matches where the ratio is `< 1.0` [scripts/patch_diff_vulns.py:206]().
2. **Deduplication**: Function pairs are tracked in `self.dones` to ensure each pair is only analyzed once, even if multiple heuristics identify them [scripts/patch_diff_vulns.py:211-214]().
3. **Collection**: If `results.found` is true, the match is appended to `self.chooser.items` with a description of the potential vulnerability [scripts/patch_diff_vulns.py:222-228]().
4. **Finalization**: The `on_finish` method is called at the end of the diffing process, which triggers `self.chooser.show(force=True)` if any results were found [scripts/patch_diff_vulns.py:88-91]().

| Field | Source / Logic |
| :--- | :--- |
| **Description** | Set by `search_pseudo_patterns`, `search_for_added_size_check`, or `find_vulns_using_assembly`. |
| **Line** | The specific source or assembly line that triggered the detection. |
| **Ratio** | The similarity ratio calculated by the core engine. |

Sources: [scripts/patch_diff_vulns.py:33-41](), [scripts/patch_diff_vulns.py:204-238]()

---

# Page: CodeCut and Module Boundaries

# CodeCut and Module Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codecut/basicutils_7x.py](codecut/basicutils_7x.py)
- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [codecut/lfa.py](codecut/lfa.py)
- [codecut/map_read.py](codecut/map_read.py)
- [codecut/maxcut.py](codecut/maxcut.py)
- [codecut/modnaming.py](codecut/modnaming.py)
- [codecut/snap_cg.py](codecut/snap_cg.py)

</details>



CodeCut is an advanced component of the Diaphora binary diffing system that specializes in automated detection of module boundaries within binary files. It helps reverse engineers understand the modular structure of compiled binaries by identifying logical divisions between different functional components, even when debugging symbols are not available.

## Purpose and Overview

The primary purpose of CodeCut is to automatically identify and label module boundaries in compiled binaries. This aids in several reverse engineering tasks:

1.  **Understanding Binary Structure**: Identifying how a large monolithic binary is logically organized.
2.  **Mapping Functions**: Grouping functions into their original source files or object files.
3.  **Improving Diffing Accuracy**: Leveraging compilation unit heuristics to match functions within their identified modules.
4.  **Enhancing Comprehension**: Assigning NLP-derived names to clusters of functions to provide context for analysis.

CodeCut works by analyzing call relationships between functions and applying graph-based algorithms to identify boundaries between different components.

Sources: [codecut/cc_main.py:32-56](), [codecut/lfa.py:30-45]()

## Architecture and Components

CodeCut consists of several distinct components that work together to identify module boundaries and assign meaningful names to the detected modules.

### Component Relationship Diagram

The following diagram illustrates how CodeCut bridges the **Natural Language Space** (strings and names) to the **Code Entity Space** (functions and graphs).

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModNaming["modnaming.py<br/>(guess_module_names)"]
        NLTK["NLTK FreqDist"]
        Strings["Binary Strings"]
    end

    subgraph "Code Entity Space"
        Main["cc_main.py<br/>(go)"]
        LFA["lfa.py<br/>(analyze)"]
        MaxCut["maxcut.py<br/>(analyze)"]
        SnapCG["snap_cg.py<br/>(create_snap_cg)"]
        IDA["IDA Pro API<br/>(basicutils_7x.py)"]
        Functions["ida_funcs.func_t"]
    end

    Main --> LFA
    Main --> MaxCut
    Main --> ModNaming
    
    LFA --> SnapCG
    MaxCut --> SnapCG
    SnapCG --> IDA
    IDA --> Functions
    
    ModNaming --> Strings
    ModNaming --> NLTK
    ModNaming -.->|Assigns names to| Functions
```

Sources: [codecut/cc_main.py:19-25](), [codecut/modnaming.py:36-40](), [codecut/snap_cg.py:55-67]()

## Module Boundary Detection Process

CodeCut employs two primary algorithms to detect module boundaries: **Local Function Affinity (LFA)** and **MaxCut**.

### 1. Local Function Affinity (LFA)
LFA measures the direction a function is "pulled" by its callers and callees. It calculates a score based on the log distance to related functions. In a standard binary, functions from the same source file are linked together; LFA detects the "switch" in directionality that occurs at the start of a new object file.

*   **MAX_CALL Threshold**: Defaults to `0x1000`. Calls beyond this distance are considered "external" and excluded from local affinity calculations [codecut/lfa.py:59-60]().
*   **Weighting**: Uses `math.log(dist)` to calculate scores for `func_callers_weight` and `func_callee_weight` [codecut/lfa.py:72-128]().

### 2. MaxCut Algorithm
MaxCut is a graph partitioning algorithm that recursively splits the call graph. It identifies the address (cut) that has the highest average distance call length crossing it.

*   **Recursive Splitting**: The `do_cutting` function splits subgraphs until they fall below a `THRESHOLD` (default `0x1000`) [codecut/maxcut.py:119-136]().
*   **Zero-Edge Handling**: If a region has no crossing edges, MaxCut picks the address closest to the center of the region [codecut/maxcut.py:91-101]().

Sources: [codecut/lfa.py:23-45](), [codecut/maxcut.py:47-52](), [codecut/maxcut.py:119-136]()

## Data Structures

CodeCut uses specific classes defined in `module.py` to manage analysis state.

### Function Information (`func_info`)
Stores LFA scores and identifies if a function represents a boundary (edge).
*   `loc`: Function address.
*   `score1/score2`: LFA metrics for callers/callees.
*   `edge`: A list `[LFA_Edge, MaxCut_Edge]` where `1` indicates a module start.

### Binary Module (`bin_module`)
Represents the identified logical grouping.
*   `start/end`: The address range of the module.
*   `name`: The name assigned via NLP heuristics.

Sources: [codecut/module.py:19-52]()

## Module Naming Techniques

CodeCut uses NLP heuristics in `modnaming.py` to assign names to the identified modules. This process attempts to bridge the gap between anonymous code blocks and logical source units.

```mermaid
flowchart TD
    Start["Module Range Identified"] --> Ext["Extract Strings<br/>(CompileTextFromRange)"]
    Ext --> StopW["Remove Stop Words<br/>(eng_stopw & code_sw)"]
    
    subgraph "Naming Heuristics"
        Brackets["bracket_strings<br/>[MOD_NAME]"]
        Source["source_file_strings<br/>(.c, .cpp, .cc)"]
        Common["common_strings<br/>(N-grams)"]
    end
    
    StopW --> Brackets
    Brackets -->|Found| Assign["Assign Name"]
    Brackets -->|Not Found| Source
    Source -->|Found| Assign
    Source -->|Not Found| Common
    Common --> Assign
```

*   **Stop Words**: Filters out common English words and "code" stop words like `error`, `log`, `return`, and `parameter` [codecut/modnaming.py:76-80]().
*   **Source File Detection**: Searches for strings ending in `.c`, `.cpp`, or `.cc`. If paths are found, it extracts the filename using `rfind("/")` [codecut/modnaming.py:148-158]().
*   **Bracket Heuristic**: Specifically looks for patterns like `[MODULE]` often found in debug logging [codecut/modnaming.py:97-113]().

Sources: [codecut/modnaming.py:49-89](), [codecut/modnaming.py:130-173]()

## Output and Integration

CodeCut produces several artifacts used for further analysis or ground-truth verification.

### Output Files
| File Extension | Function | Source Code Reference |
| :--- | :--- | :--- |
| `.csv` | Full function list with LFA/MaxCut scores and names. | [codecut/cc_base.py:140-165]() |
| `.gv` | GraphViz module-to-module call graph. | [codecut/cc_base.py:59-90]() |
| `.py` | Rename script using `RenameRangeWithAddr`. | [codecut/cc_base.py:92-118]() |
| `.map` | Linker-style map file for accuracy comparison. | [codecut/cc_base.py:122-136]() |

### Ground Truth Comparison
The `map_read.py` utility allows users to compare CodeCut's output against a known ground truth (e.g., a `.map` file from a symbolic build). It calculates:
*   **Overlap**: Correctly identified module areas.
*   **Underlap**: Areas missed or misaligned.
*   **Gaps**: Unaccounted space between modules.

Sources: [codecut/map_read.py:23-25](), [codecut/map_read.py:187-204]()

## Integration with Diaphora Heuristics

Within the broader Diaphora ecosystem, CodeCut's output populates the `compilation_units` table in the export database. This information is utilized by the **LFA (Library Function Analysis)** heuristic. When Diaphora sees functions grouped into the same module in both the "Diff From" and "Diff To" binaries, it increases the confidence of matches within those clusters.

Sources: [codecut/cc_main.py:32-56](), [codecut/lfa.py:134-200]()

---

# Page: Magic Strings

# Magic Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extras/README.md](extras/README.md)
- [jkutils/IDAMagicStrings.py](jkutils/IDAMagicStrings.py)

</details>



The Magic Strings system is a specialized utility within Diaphora, implemented via the `IDA Magic Strings` plugin, that extracts and analyzes embedded string information from binaries to recover source code references, function names, and language metadata. This tool helps reverse engineers gain insights into how the original code was structured, making it particularly valuable when dealing with stripped binaries or those with limited debugging information.

## Purpose and Functionality

Magic Strings serves four primary purposes:

1.  **Source File Detection**: Discover references to source code files in binary strings using regex patterns. [jkutils/IDAMagicStrings.py:59-59]()
2.  **Function Name Guessing**: Extract potential function names from strings and rename functions automatically. [jkutils/IDAMagicStrings.py:71-71]()
3.  **Language Detection**: Identify the programming languages used in the binary based on file extensions found in strings. [jkutils/IDAMagicStrings.py:61-68]()
4.  **Natural Language Processing**: Use NLTK to perform part-of-speech (POS) tagging on strings to filter out non-function tokens. [jkutils/IDAMagicStrings.py:39-46]()

The plugin operates as an IDA Pro extension and provides a set of interactive UI interfaces, accessible via the `Ctrl+Shift+D` shortcut. [jkutils/IDAMagicStrings.py:51-54]()

Sources: [jkutils/IDAMagicStrings.py:1-10](), [jkutils/IDAMagicStrings.py:51-54]()

## System Architecture

Magic Strings is implemented as a standalone plugin (`jkutils/IDAMagicStrings.py`) that integrates with the IDA Pro environment. It bridges the "Natural Language Space" (raw strings in the binary) with the "Code Entity Space" (IDA functions and names).

### Data Flow: Strings to Code Entities

The following diagram illustrates how raw string data is processed and mapped to IDA functions.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        RAW["Raw Binary Strings"]
        TOKENS["NLTK Tokens (pos_tag)"]
        REGEX["Regex Matches"]
    end

    subgraph "Processing Logic"
        GET_STR["get_strings()"]
        NLTK_PROC["nltk_preprocess()"]
        SRC_FIND["find_source_files_in_strings()"]
        FUNC_FIND["find_function_names()"]
    end

    subgraph "Code Entity Space"
        IDA_FUNC["ida_funcs.get_func()"]
        IDA_NAME["ida_name.set_name()"]
        SRC_MAP["Source File Mapping"]
    end

    RAW --> GET_STR
    GET_STR --> REGEX
    REGEX --> NLTK_PROC
    NLTK_PROC --> TOKENS
    
    REGEX --> SRC_FIND
    REGEX --> FUNC_FIND
    
    SRC_FIND --> SRC_MAP
    FUNC_FIND --> IDA_NAME
    IDA_NAME --> IDA_FUNC
```
Sources: [jkutils/IDAMagicStrings.py:93-108](), [jkutils/IDAMagicStrings.py:110-113](), [jkutils/IDAMagicStrings.py:139-151]()

## String Analysis Components

Magic Strings uses regular expressions to identify meaningful patterns within binary strings:

| Component | Regular Expression | Purpose |
|-----------|-------------------|---------|
| Source Files | `SOURCE_FILES_REGEXP` | Matches paths to source code files (c, cpp, rs, go, ml, etc.) |
| Function Names | `FUNCTION_NAMES_REGEXP` | Identifies potential function names, including C++ namespaces |
| Class Names | `CLASS_NAMES_REGEXP` | Specifically targets C++ class hierarchies and constructors/destructors |

Sources: [jkutils/IDAMagicStrings.py:59-72]()

### NLTK Integration and Filtering

The function `nltk_preprocess` uses the Natural Language Toolkit to improve function name identification. When `has_nltk` is true, the plugin tokenizes strings and applies `pos_tag` to identify parts of speech. [jkutils/IDAMagicStrings.py:93-108]()

To reduce false positives, the plugin maintains a `NOT_FUNCTION_NAMES` blacklist containing common English words and programming keywords (e.g., "copyright", "error", "monday", "virtual") that are unlikely to be unique function identifiers. [jkutils/IDAMagicStrings.py:73-88]()

Sources: [jkutils/IDAMagicStrings.py:39-46](), [jkutils/IDAMagicStrings.py:93-108]()

## Source File Identification and Language Detection

The system identifies source files mentioned in strings and extracts information about the programming languages used.

### Implementation Logic

1.  **String Extraction**: `get_strings()` collects all strings from the binary. [jkutils/IDAMagicStrings.py:110-113]()
2.  **Pattern Matching**: `find_source_files_in_strings()` applies `SOURCE_FILES_REGEXP`. [jkutils/IDAMagicStrings.py:139-144]()
3.  **Reference Mapping**: `idautils.DataRefsTo()` is used to find where these strings are referenced in the code. [jkutils/IDAMagicStrings.py:147-147]()
4.  **Language Detection**: `get_lang()` parses the file extension against the `LANGS` dictionary. [jkutils/IDAMagicStrings.py:116-122]()

### Language Support Table
| Language | File Extensions |
|----------|----------------|
| C/C++ | .c, .cc, .cxx, .cpp, .h, .hpp |
| Rust | .rs |
| Golang | .go |
| OCaml | .ml |

Sources: [jkutils/IDAMagicStrings.py:61-68](), [jkutils/IDAMagicStrings.py:116-122](), [jkutils/IDAMagicStrings.py:139-151]()

## User Interface and Shortcuts

The plugin provides several interactive UI components to leverage extracted information. The primary entry point is the `Ctrl-Shift-D` shortcut, which triggers the `IDAMagicStrings:run` action. [jkutils/IDAMagicStrings.py:52-54]()

### UI Mapping to Code Structures

The following diagram maps UI classes to the underlying data they visualize.

```mermaid
flowchart TD
    subgraph "UI Class (jkutils/IDAMagicStrings.py)"
        TC["CBaseTreeViewer"]
        SFC["CSourceFilesChooser"]
        CFN["CCandidateFunctionNames"]
        CG["CClassesGraph"]
    end

    subgraph "Data Source / Code Entity"
        D_DICT["d = {} (Source Map)"]
        S_LIST["strings = get_strings()"]
        F_LIST["idautils.Functions()"]
        L_COUNT["src_langs = Counter()"]
    end

    SFC -- "Displays" --> D_DICT
    CFN -- "Analyzes" --> S_LIST
    TC -- "Hierarchies from" --> F_LIST
    SFC -- "Stats from" --> L_COUNT
```
Sources: [jkutils/IDAMagicStrings.py:193-193](), [jkutils/IDAMagicStrings.py:280-280](), [jkutils/IDAMagicStrings.py:375-375](), [jkutils/IDAMagicStrings.py:615-615]()

### Function Name Extraction Workflow

The function `find_function_names` performs the core recovery logic:
1.  Iterates through all strings matching `FUNCTION_NAMES_REGEXP`. [jkutils/IDAMagicStrings.py:764-771]()
2.  Checks if the string is referenced by a function using `DataRefsTo`. [jkutils/IDAMagicStrings.py:773-776]()
3.  Filters out names in `NOT_FUNCTION_NAMES`. [jkutils/IDAMagicStrings.py:778-779]()
4.  Optionally validates via NLTK `FOUND_TOKENS` to ensure the name contains appropriate parts of speech (e.g., nouns or verbs). [jkutils/IDAMagicStrings.py:781-787]()

Sources: [jkutils/IDAMagicStrings.py:759-835]()

## Local Diffing Integration

While Magic Strings is a standalone plugin, it is often used in conjunction with Diaphora's "local diffing" feature. The `extras/diaphora_local.py` script allows users to diff functions within the *same* binary.

-   **Shortcut**: `Ctrl + Shift + D` (in the context of `diaphora_local.py`) allows choosing a function to diff against the current cursor position. [extras/README.md:11-11]()
-   **Workflow**: Use Magic Strings to recover function names first, then use `diaphora_local` to compare similar functions (e.g., different versions of the same algorithm in a single binary). [extras/README.md:1-4]()

Sources: [extras/diaphora_local.py:1-15](), [extras/README.md:1-14]()

## Technical Implementation Details

### Key Classes

| Class | File:Line | Purpose |
|-------|-----------|---------|
| `CSourceFilesChooser` | [jkutils/IDAMagicStrings.py:280]() | Interactive list of source file paths found in strings. |
| `CCandidateFunctionNames` | [jkutils/IDAMagicStrings.py:375]() | List of guessed function names with renaming capabilities. |
| `CClassesGraph` | [jkutils/IDAMagicStrings.py:615]() | Graph-based visualization of C++ class hierarchies. |
| `magicstrings` | [jkutils/IDAMagicStrings.py:876]() | The main IDA plugin class handling initialization and menu registration. |

### Key Functions

| Function | File:Line | Purpose |
|----------|-----------|---------|
| `nltk_preprocess` | [jkutils/IDAMagicStrings.py:93]() | Pre-processes all strings for POS tagging. |
| `get_source_strings` | [jkutils/IDAMagicStrings.py:169]() | High-level orchestrator for finding source paths and languages. |
| `find_function_names` | [jkutils/IDAMagicStrings.py:759]() | The core logic for mapping strings to function addresses. |

Sources: [jkutils/IDAMagicStrings.py:93-876]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)
- [jkutils/threads.py](jkutils/threads.py)
- [ml/__init__.py](ml/__init__.py)

</details>



The Utility Systems in Diaphora provide essential supporting functionality for the core binary diffing engine. These utilities implement specialized algorithms for graph analysis, hashing, threading, and mathematical operations that enable effective comparison of binary functions. This page documents the key utility components, their implementations, and how they integrate with the rest of the Diaphora system.

For information about the Core Binary Diffing Engine that uses these utilities, see [Core Binary Diffing Engine](#2).

## Overview of Utility Systems

Diaphora's utility systems consist of five main components:

1.  **Graph Hashing (KOKA)**: Implements the Koret-Karamitas algorithm for hashing control flow graphs.
2.  **Fuzzy Hashing**: Provides algorithms for binary similarity detection via triple-hash approaches.
3.  **Prime Number Utilities**: Offers functions for prime number operations and factorization used in feature weighting.
4.  **Strongly Connected Components**: Implements Tarjan's algorithm for graph analysis and loop detection.
5.  **Parallel Execution Utilities**: Manages multi-threaded execution of heuristics and testing probes.

The following diagram illustrates how these utility systems associate with specific code entities and integrate with the core architecture:

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        CBinDiff["class CBinDiff (diaphora.py)"]
        Heuristics["Heuristic Registry"]
        Parallel["threads_apply (jkutils/threads.py)"]
    end

    subgraph "Utility Systems"
        GraphHash["CKoretKaramitasHash (jkutils/graph_hashes.py)"]
        FuzzyHash["CKoretFuzzyHashing (jkutils/kfuzzy.py)"]
        PrimeUtils["factor.py utilities"]
        Tarjan["strongly_connected_components (others/tarjan_sort.py)"]
    end

    CBinDiff --> GraphHash
    CBinDiff --> FuzzyHash
    CBinDiff --> Parallel
    GraphHash --> Tarjan
    Heuristics --> PrimeUtils
    GraphHash --> PrimeUtils
```

Sources: [jkutils/graph_hashes.py:69-71](), [jkutils/kfuzzy.py:57-66](), [jkutils/factor.py:115-116](), [jkutils/threads.py:27-32]()

## Graph Hashing (KOKA)

The Graph Hashing system implements the Koret-Karamitas (KOKA) algorithm for creating unique hash signatures of control flow graphs (CFGs). This is a critical component for function matching in binary diffing, providing resilience against instruction reordering.

For details, see [Graph Hashing](#7.1).

### KOKA Algorithm Implementation

The KOKA algorithm assigns prime numbers to specific graph features and multiplies them together to create a unique product.

| Element Type | Prime Number | Constant Name |
| :--- | :--- | :--- |
| Entry Node | 2 | `NODE_ENTRY` |
| Exit Node | 3 | `NODE_EXIT` |
| Normal Node | 5 | `NODE_NORMAL` |
| Conditional Edge In | 7 | `EDGE_IN_CONDITIONAL` |
| Conditional Edge Out | 11 | `EDGE_OUT_CONDITIONAL` |
| Loop Feature | 19 | `FEATURE_LOOP` |
| Call Feature | 23 | `FEATURE_CALL` |
| Data References | 29 | `FEATURE_DATA_REFS` |
| Call References | 31 | `FEATURE_CALL_REF` |
| Strongly Connected | 37 | `FEATURE_STRONGLY_CONNECTED` |
| No Return Function | 41 | `FEATURE_FUNC_NO_RET` |
| Library Function | 43 | `FEATURE_FUNC_LIB` |
| Thunk Function | 47 | `FEATURE_FUNC_THUNK` |

Sources: [jkutils/graph_hashes.py:33-65]()

## Fuzzy Hashing

The Fuzzy Hashing system provides algorithms for comparing binary similarity even when minor changes are present. This is implemented in the `CKoretFuzzyHashing` class and follows a triple-hash approach (mixed, forward, and reverse bytes).

For details, see [Fuzzy Hashing](#7.2).

### Architecture and Algorithm Variants

The fuzzy hashing system offers multiple algorithm variants:

| Algorithm Class | Description |
| :--- | :--- |
| `kdha` | Koret Default Hashing Algorithm. |
| `kfha` | Koret Fast Hashing Algorithm. |
| `ksha` | Koret Simplified Hashing Algorithm. |

Sources: [jkutils/kfuzzy.py:314-361]()

## Prime Number Utilities

The `factor.py` module provides functions for working with prime numbers and factorization. These are used to calculate similarity ratios between functions based on the differences in their prime-product hashes.

### Key Functions
*   `isprime(n)`: Miller-Rabin primality test [jkutils/factor.py:37-73]().
*   `pollard_brent(n)`: Integer factorization algorithm [jkutils/factor.py:76-111]().
*   `difference_ratio(num1, num2)`: Calculates a similarity ratio (0.0 to 1.0) by comparing the prime factors of two numbers [jkutils/factor.py:245-249]().

Sources: [jkutils/factor.py:1-252]()

## Threading and Parallel Execution

Diaphora utilizes a custom threading utility to execute heuristics and tests in parallel, improving performance on multi-core systems.

```mermaid
flowchart LR
    subgraph "Natural Language: Thread Management"
        Manager["Parallel Manager"]
        Queue["Target Queue"]
        Worker["Worker Threads"]
    end

    subgraph "Code Entity: jkutils/threads.py"
        Apply["threads_apply()"]
        Targets["targets list"]
        ThreadObj["threading.Thread"]
    end

    Manager --- Apply
    Queue --- Targets
    Worker --- ThreadObj
```

The `threads_apply` function manages a pool of threads, starting new ones as slots become available and monitoring for timeouts [jkutils/threads.py:27-65]().

Sources: [jkutils/threads.py:21-72]()

## Strongly Connected Components

The `tarjan_sort.py` module (referenced in `graph_hashes.py`) implements Tarjan's algorithm for finding cycles in directed graphs. This is used by `CKoretKaramitasHash.calculate` to identify loops and strongly connected components within a function's CFG [jkutils/graph_hashes.py:156-168]().

Sources: [jkutils/graph_hashes.py:22-25](), [jkutils/graph_hashes.py:156-168]()

## Licensing

Utility components are released under various open-source licenses:
*   **Graph Hashing / Threads**: GNU Affero General Public License v3 [jkutils/graph_hashes.py:10](), [jkutils/threads.py:7-10]().
*   **Fuzzy Hashing**: GNU Lesser General Public License [jkutils/kfuzzy.py:5-10]().

Sources: [LICENSE:1-12]()

---

# Page: Graph Hashing

# Graph Hashing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)
- [tester/tester.py](tester/tester.py)

</details>



Graph Hashing is a crucial component in Diaphora's binary diffing engine, specifically focused on creating mathematical representations of control flow graphs (CFGs) for precise function similarity analysis. This page documents the implementation of the Koret-Karamitas (KOKA) graph hashing algorithm, which enables Diaphora to effectively compare functions across different binaries regardless of compiler optimizations or minor code changes.

For information about other hashing techniques used in Diaphora, such as fuzzy hashing for binary similarity analysis, see [Fuzzy Hashing](7.2).

## 1. KOKA Algorithm Overview

The KOKA (Koret-Karamitas) algorithm is a Control Flow Graph hashing technique that uses the small-primes-product approach to represent structural properties of function graphs. It was designed to be resilient to common compiler transformations while still being sensitive enough to detect meaningful differences between functions.

```mermaid
flowchart TD
    subgraph "KOKA Algorithm Flow"
        direction LR
        A["Function to Hash"] --> B["Extract CFG via FlowChart"]
        B --> C["Assign Prime Numbers to Features"]
        C --> D["Calculate Product (hash *= feature)"]
        D --> E["Generate Hash String"]
    end

    subgraph "Feature Types"
        direction TB
        F1["Node Features (Basic Block Types)"]
        F2["Edge Features (Control Flow)"]
        F3["Instruction Features (Calls, Data Refs)"]
        F4["Structural Features (Loops, SCCs)"]
        F5["Function Attributes (NORET, THUNK, etc.)"]
    end

    C --- F1
    C --- F2
    C --- F3
    C --- F4
    C --- F5
```

Sources: [jkutils/graph_hashes.py:3-11](), [jkutils/graph_hashes.py:68-69](), [jkutils/graph_hashes.py:105-109]()

## 2. Node and Edge Feature Encoding

The KOKA algorithm assigns specific prime numbers to different graph elements. Using prime numbers for encoding ensures that the final product is unique for each combination of features (due to the fundamental theorem of arithmetic).

### 2.1 Basic Block Node Types

Each basic block (node) in the control flow graph is classified and assigned prime numbers by the `get_node_value` method:

| Node Type | Prime Number | Description |
|-----------|--------------|-------------|
| `NODE_ENTRY` | 2 | Entry blocks (no predecessors) |
| `NODE_EXIT` | 3 | Exit blocks (no successors) |
| `NODE_NORMAL` | 5 | Regular blocks (applied to all blocks) |

Sources: [jkutils/graph_hashes.py:34-36](), [jkutils/graph_hashes.py:73-83]()

### 2.2 Edge Types

Edges in the control flow graph represent control flow transfers between basic blocks, processed in `get_edges_value`:

| Edge Type | Prime Number | Description |
|-----------|--------------|-------------|
| `EDGE_IN_CONDITIONAL` | 7 | Incoming edges to a basic block |
| `EDGE_OUT_CONDITIONAL` | 11 | Outgoing edges from a basic block |

```mermaid
flowchart LR
    subgraph "CFG Feature Encoding [jkutils/graph_hashes.py]"
        Entry["NODE_ENTRY (2)"] --> Normal1["NODE_NORMAL (5)"]
        Entry --->|"EDGE_OUT_CONDITIONAL (11)"| Normal1
        Normal1 --->|"EDGE_OUT_CONDITIONAL (11)"| Normal2["NODE_NORMAL (5)"]
        Normal2 --->|"EDGE_IN_CONDITIONAL (7)"| Normal1
        Normal2 --->|"EDGE_OUT_CONDITIONAL (11)"| Exit["NODE_EXIT (3)"]
        
        subgraph "Legend"
            L1["Node Type (Prime)"]
            L2["Edge Type (Prime)"]
        end
    end
```

Sources: [jkutils/graph_hashes.py:42-43](), [jkutils/graph_hashes.py:85-93]()

## 3. Function-Level Features

In addition to node and edge features, the KOKA algorithm considers high-level function characteristics, making it resilient to code reordering by identifying semantic features:

| Feature Type | Prime Number | Description |
|--------------|--------------|-------------|
| `FEATURE_LOOP` | 19 | Loop structures in the function |
| `FEATURE_CALL` | 23 | Function calls (detected via `is_call_insn`) |
| `FEATURE_DATA_REFS` | 29 | References to data sections (via `DataRefsFrom`) |
| `FEATURE_CALL_REF` | 31 | External function call references (via `CodeRefsFrom`) |
| `FEATURE_STRONGLY_CONNECTED` | 37 | Strongly connected components (complex structures) |
| `FEATURE_FUNC_NO_RET` | 41 | Non-returning function flag (`FUNC_NORET`) |
| `FEATURE_FUNC_LIB` | 43 | Library function flag (`FUNC_LIB`) |
| `FEATURE_FUNC_THUNK` | 47 | Thunk function flag (`FUNC_THUNK`) |

Sources: [jkutils/graph_hashes.py:58-65](), [jkutils/graph_hashes.py:129-140](), [jkutils/graph_hashes.py:172-178]()

## 4. Hashing Algorithm Implementation

The main implementation of the KOKA hashing algorithm is in the `CKoretKaramitasHash` class. Here's a detailed look at how the algorithm calculates a hash for a function:

```mermaid
flowchart TD
    start["CKoretKaramitasHash.calculate(f)"] --> get_flow["FlowChart(func)"]
    get_flow --> iterate_blocks["Iterate through each basic block"]
    
    subgraph "Basic Block Processing [jkutils/graph_hashes.py:115-154]"
        get_succs_preds["Get successors and predecessors"]
        get_node_value["get_node_value()"]
        get_edges_value["get_edges_value()"]
        iterate_instructions["Iterate through instructions (Heads)"]
        
        get_succs_preds --> get_node_value
        get_succs_preds --> get_edges_value
        get_node_value --> multiply["hash *= node_prime"]
        get_edges_value --> multiply
        
        subgraph "Instruction Features"
            check_call["is_call_insn(ea)"]
            check_data_refs["DataRefsFrom(ea)"]
            check_code_refs["CodeRefsFrom(ea)"]
            
            check_call --> |"True"| add_call["hash *= FEATURE_CALL"]
            check_data_refs --> |"len > 0"| add_data_refs["hash *= FEATURE_DATA_REFS"]
            check_code_refs --> |"External"| add_code_refs["hash *= FEATURE_CALL_REF"]
        end
        
        iterate_instructions --> check_call
        iterate_instructions --> check_data_refs
        iterate_instructions --> check_code_refs
        
        build_relations["Update bb_relations map"]
    end
    
    iterate_blocks --> get_succs_preds
    iterate_blocks --> iterate_instructions
    iterate_blocks --> build_relations
    
    build_relations --> find_scc["strongly_connected_components(bb_relations)"]
    find_scc --> count_loops["Detect loops from SCC size or self-loops"]
    count_loops --> add_scc["hash *= (FEATURE_STRONGLY_CONNECTED ** len(SCCs))"]
    
    check_func_flags["get_func_attr(f, FUNCATTR_FLAGS)"]
    check_func_flags --> |"FUNC_NORET"| add_noret["hash *= FEATURE_FUNC_NO_RET"]
    check_func_flags --> |"FUNC_LIB"| add_lib["hash *= FEATURE_FUNC_LIB"]
    check_func_flags --> |"FUNC_THUNK"| add_thunk["hash *= FEATURE_FUNC_THUNK"]
    
    add_scc --> check_func_flags
    add_noret --> return_hash["return str(hash)"]
    add_lib --> return_hash
    add_thunk --> return_hash
```

Sources: [jkutils/graph_hashes.py:100-180]()

### 4.1 Strongly Connected Components and Topological Sorting

A key part of the algorithm is identifying loops and complex structures by finding strongly connected components (SCCs) in the control flow graph. This is done using Tarjan's algorithm from the `tarjan_sort.py` module. Additionally, Diaphora provides utilities for sorting these components.

*   `strongly_connected_components(graph)`: Implements Tarjan's algorithm to find clusters of mutually reachable nodes [others/tarjan_sort.py:17-61]().
*   `topological_sort(graph)`: Performs a standard topological sort on a directed acyclic graph [others/tarjan_sort.py:64-84]().
*   `robust_topological_sort(graph)`: First identifies SCCs, then performs a topological sort on the resulting component graph [others/tarjan_sort.py:87-109]().

```mermaid
flowchart LR
    build_relations["Build bb_relations"] --> tarjan["strongly_connected_components()"]
    tarjan --> analyze["Analyze SCCs [jkutils/graph_hashes.py:159-164]"]
    analyze --> |"len(sc) > 1"| loop["hash *= FEATURE_LOOP"]
    analyze --> |"Self-looping node"| loop
    analyze --> count["Count total SCCs"]
    count --> feature["hash *= FEATURE_STRONGLY_CONNECTED ^ count"]
```

Sources: [jkutils/graph_hashes.py:156-168](), [others/tarjan_sort.py:17-61]()

## 5. Usage in Binary Diffing

The graph hashing functionality plays a central role in Diaphora's binary diffing process. During export, the `calculate` method is called for every function, and the resulting string is stored in the `functions` table.

```mermaid
flowchart TD
    subgraph "Binary Diffing Pipeline"
        ExportPhase["Export Phase (diaphora_ida.py)"] --> |"Calculate KOKA Hash"| DB["SQLite Export DB"]
        DB --> |"SQL Join on koka_hash"| DiffPhase["Diffing Phase (CBinDiff)"]
        DiffPhase --> |"Match Found"| Results["Results Table"]
    end
    
    subgraph "Graph Hashing Role [jkutils/graph_hashes.py]"
        direction TB
        F["Function"] --> K["CKoretKaramitasHash.calculate()"]
        K --> |"Prime Product"| S["Hash String"]
    end
    
    ExportPhase --- F
    S --- DB
```

Sources: [jkutils/graph_hashes.py:183-208](), [tester/tester.py:37-71]()

## 6. Performance and Integrity

### 6.1 Advantages

1.  **Resilience to Code Reordering**: By using a product of primes, the hash is commutative for features that aren't structurally dependent on order, making it resilient to basic block reordering [jkutils/graph_hashes.py:52-56]().
2.  **Sensitivity to Structural Changes**: The prime-based encoding ensures that even small changes in the number of edges or nodes result in a completely different product.
3.  **Unique Fingerprinting**: The inclusion of specific function flags (Library, Thunk, No-Return) ensures that semantically different functions with similar CFGs are distinguished [jkutils/graph_hashes.py:172-178]().

### 6.2 Testing and Verification

The Diaphora testing suite (`tester.py`) verifies the integrity of the export process, including the generation of these structural metrics, by comparing counts of basic blocks, relations, and call graph primes against expected values in testcase configurations [tester/tester.py:37-71](), [tester/tester.py:103-154]().

## 7. Comparison with Fuzzy Hashing

While KOKA graph hashing provides a structural fingerprint of the control flow, Diaphora also utilizes fuzzy hashing via `CKoretFuzzyHashing` in `kfuzzy.py`. Unlike KOKA, which is based on prime products of graph features, fuzzy hashing uses a sliding block approach and `modsum` calculations to create similarity-preserving hashes of the underlying bytes or instruction streams [jkutils/kfuzzy.py:57-112]().

Sources: [jkutils/graph_hashes.py:4-11](), [jkutils/kfuzzy.py:57-66]()

## Summary

The Graph Hashing system in Diaphora, specifically the KOKA algorithm, provides a powerful way to fingerprint control flow graphs for binary diffing. By encoding structural and semantic properties of functions using prime numbers, it creates identifiers that can be compared efficiently to find matching functions across different binaries, even in the presence of compiler variations and code modifications.

---

# Page: Fuzzy Hashing

# Fuzzy Hashing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)

</details>



This page documents the fuzzy hashing subsystem in Diaphora, which provides similarity-based hashing capabilities for binary comparison. Unlike cryptographic hashing algorithms which produce completely different outputs for even slightly different inputs, fuzzy hashing generates hashes that remain similar when the input data is similar. This property makes it particularly valuable for binary diffing to identify code similarities even when functions have been slightly modified.

For information about graph-based hashing techniques used in Diaphora, see [Graph Hashing](7.1).

## Overview of Fuzzy Hashing

Fuzzy hashing in Diaphora is implemented through the `CKoretFuzzyHashing` class, which provides multiple hashing algorithms with different performance and accuracy characteristics. The system generates a composite hash consisting of three parts that capture different aspects of the input data, enabling robust similarity detection.

### Natural Language to Code Space: Hashing Workflow
The following diagram maps the logical steps of the fuzzy hashing process to the specific Python methods and classes responsible for the transformation.

```mermaid
graph TD
    subgraph "Logic Space"
        Input["Input Data (Bytes)"]
        Preprocess["Data Normalization"]
        TripleHash["Triple-Hash Strategy"]
        Result["Similarity Hash"]
    end

    subgraph "Code Space (jkutils/kfuzzy.py)"
        Input --> |"Passed to"| hash_bytes["CKoretFuzzyHashing.hash_bytes()"]
        hash_bytes --> |"Calls if remove_spaces=True"| clean_spaces["CKoretFuzzyHashing.clean_spaces()"]
        
        clean_spaces --> |"1. Original"| alg["Selected Algorithm (_hash, _fast_hash, etc.)"]
        clean_spaces --> |"2. Mixed"| mix_blocks["CKoretFuzzyHashing.mix_blocks()"]
        clean_spaces --> |"3. Reversed"| reversed["[::-1] slicing"]
        
        mix_blocks --> alg
        reversed --> alg
        
        alg --> |"Join with ';'"| Result
    end
```

Sources: [jkutils/kfuzzy.py:57-61](), [jkutils/kfuzzy.py:236-260](), [jkutils/kfuzzy.py:270-290]()

## Implementation Details

The `CKoretFuzzyHashing` class is the core of Diaphora's fuzzy hashing system. It provides configurable parameters and multiple hashing algorithms to accommodate different use cases.

### Core Class Structure

```mermaid
classDiagram
    class CKoretFuzzyHashing {
        +bsize: int
        +output_size: int
        +ignore_range: int
        +big_file_size: int
        +algorithm: function
        +reduce_errors: bool
        +remove_spaces: bool
        +hash_bytes(strbytes, aggressive)
        +hash_file(filename, aggressive)
        -_hash(strbytes, aggressive)
        -_fast_hash(strbytes, _)
        -simplified(strbytes, _)
        -_experimental_hash(strbytes, _)
        +mix_blocks(strbytes)
        +clean_spaces(strbytes)
        +edit_distance(sign1, sign2)
    }
    
    class kdha {
        +block_size: int
        +digest_size: int
        -_bytes: bytes
        -_kfd: CKoretFuzzyHashing
        +update(strbytes)
        +hexdigest()
        +digest()
    }
    
    class kfha {
        "Koret Fast Hashing Algorithm"
    }
    
    class ksha {
        "Koret Simplified Hashing Algorithm"
    }
    
    kdha --> CKoretFuzzyHashing: uses
    kfha --|> kdha: inherits
    ksha --|> kdha: inherits
```

Sources: [jkutils/kfuzzy.py:57-312](), [jkutils/kfuzzy.py:314-360]()

### Configuration Options

The `CKoretFuzzyHashing` class provides several configuration options that affect the hashing process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bsize` | 512 | Block size for processing data. [jkutils/kfuzzy.py:59]() |
| `output_size` | 32 | Size of the generated hash. [jkutils/kfuzzy.py:60]() |
| `ignore_range` | 2 | Parameter controlling which bytes to ignore during output adjustment. [jkutils/kfuzzy.py:61]() |
| `big_file_size` | 10MB | Threshold for large file handling. [jkutils/kfuzzy.py:62]() |
| `reduce_errors` | True | If True, filters out null (0) and 0xFF (255) bytes to avoid common padding issues. [jkutils/kfuzzy.py:64]() |
| `remove_spaces` | False | Whether to strip whitespace (tabs, newlines, spaces) before hashing. [jkutils/kfuzzy.py:65]() |

Sources: [jkutils/kfuzzy.py:57-65]()

## Hashing Algorithms

Diaphora's fuzzy hashing system implements multiple algorithms with different characteristics:

### Standard Algorithm (`_hash`)
The primary algorithm calculates `sum(block) % 255` for every `bsize` chunk [jkutils/kfuzzy.py:127-138](). It then performs an output adjustment to fit `output_size`, using `ignore_range` to skip specific indices within the intermediate sum-buffer [jkutils/kfuzzy.py:148-164]().

### Fast Algorithm (`_fast_hash`)
This version processes only up to `output_size` blocks total, significantly reducing the computation time for large inputs [jkutils/kfuzzy.py:179-188]().

### Simplified Algorithm (`simplified`)
Adjusts the sampling window based on the total size of the input data relative to the desired output size, performing a simple modular sum on the sampled windows [jkutils/kfuzzy.py:90-111]().

### Triple-Hash Strategy
The `hash_bytes` method generates a composite hash by concatenating the results of three separate passes:
1.  **Forward**: The original byte sequence.
2.  **Mixed**: Bytes processed via `mix_blocks`, which interleaves chunks from the start and end of the buffer [jkutils/kfuzzy.py:236-260]().
3.  **Reverse**: The byte sequence in reverse order.

The final output is formatted as `hash1;hash2;hash3` [jkutils/kfuzzy.py:288-290]().

Sources: [jkutils/kfuzzy.py:90-290]()

## Similarity Analysis Utilities

### Prime Factorization (factor.py)
Diaphora uses prime factorization to compare numerical representations of code (such as instruction primes or SPP hashes).

*   **Primality Testing**: Uses a Miller-Rabin primality test [jkutils/factor.py:37-73]().
*   **Factorization**: Implements the Pollard-Brent algorithm for integer factorization [jkutils/factor.py:76-111]().
*   **Similarity Metrics**:
    *   `difference(num1, num2)`: Sums the differences in the counts of prime factors between two numbers [jkutils/factor.py:236-243]().
    *   `difference_ratio(num1, num2)`: Returns a ratio from 0.0 to 1.0 representing similarity based on shared prime factors [jkutils/factor.py:245-250]().

### Edit Distance
The `CKoretFuzzyHashing.edit_distance` method provides a basic character-by-character comparison to measure the distance between two fuzzy signatures [jkutils/kfuzzy.py:74-88]().

Sources: [jkutils/factor.py:37-250](), [jkutils/kfuzzy.py:74-88]()

## Hashlib-compatible Interfaces

To facilitate integration with standard Python tools, the library provides wrappers that mimic the `hashlib` API.

| Class | Internal Algorithm | File Reference |
|-------|--------------------|----------------|
| `kdha` | `_hash` (Default) | [jkutils/kfuzzy.py:314]() |
| `kfha` | `_fast_hash` | [jkutils/kfuzzy.py:348]() |
| `ksha` | `simplified` | [jkutils/kfuzzy.py:355]() |

These classes support `update(data)`, `digest()`, and `hexdigest()` methods [jkutils/kfuzzy.py:326-346]().

Sources: [jkutils/kfuzzy.py:314-360]()

## Code Entity Relationship Diagram
This diagram shows how the utility modules `factor.py` and `kfuzzy.py` relate to the core hashing logic.

```mermaid
graph LR
    subgraph "jkutils/kfuzzy.py"
        CKoretFuzzyHashing["class CKoretFuzzyHashing"]
        kdha["class kdha (hashlib wrapper)"]
    end

    subgraph "jkutils/factor.py"
        isprime["isprime()"]
        pollard_brent["pollard_brent()"]
        diff_ratio["difference_ratio()"]
    end

    kdha --> CKoretFuzzyHashing
    CKoretFuzzyHashing -.->|"Uses for similarity comparison"| diff_ratio
    diff_ratio --> pollard_brent
    pollard_brent --> isprime
```

Sources: [jkutils/kfuzzy.py:57](), [jkutils/kfuzzy.py:314](), [jkutils/factor.py:37](), [jkutils/factor.py:76](), [jkutils/factor.py:245]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [HACKING.md](HACKING.md)
- [others/tarjan_sort.py](others/tarjan_sort.py)
- [tester/tester.py](tester/tester.py)

</details>



This page provides a high-level overview for developers working on or extending Diaphora. It covers the testing infrastructure used to prevent regressions and the coding standards required for contributions.

## Testing Framework

Diaphora includes a robust testing suite designed to validate the "export-then-diff" pipeline. The framework automates the execution of IDA Pro to export binaries into SQLite databases and subsequently runs the diffing engine to verify heuristic accuracy.

### Core Testing Components

The testing system is built around several specialized classes in `tester/tester.py`:

*   **`CDiaphoraTester`**: The main orchestrator that reads `tester.cfg`, manages the thread pool, and launches IDA or Python processes for testing [tester/tester.py:166-173]().
*   **`CDiaphoraExportChecker`**: Validates the integrity of exported databases by running `EXPORT_QUERY` and comparing counts (e.g., total functions, basic blocks, constants) against expected values [tester/tester.py:156-159]().
*   **`CDiaphoraDiffChecker`**: Validates diffing results by running `DIFF_QUERY` and checking the distribution of "Best", "Partial", and "Unreliable" matches [tester/tester.py:161-164]().

### Testing Workflow

The following diagram illustrates how the testing framework bridges the gap between high-level test configurations and the underlying database entities.

**Testing Pipeline and Entity Validation**
```mermaid
flowchart TD
    subgraph "Test Configuration Space"
        CFG[".cfg file"]
        TC["[Testcase] section"]
        EXP_VALS["[Export] expected values"]
        DIFF_VALS["[Diff] expected values"]
    end

    subgraph "Code Entity Space"
        Tester["CDiaphoraTester"]
        ExportChecker["CDiaphoraExportChecker"]
        DiffChecker["CDiaphoraDiffChecker"]
        TM["thread_manager"]
        
        DB[("SQLite DB")]
        Table_F["functions"]
        Table_BB["basic_blocks"]
        Table_R["results"]
    end

    CFG --> Tester
    Tester --> TM
    TM --> |"launches"| ExportChecker
    TM --> |"launches"| DiffChecker

    ExportChecker --> |"SQL: EXPORT_QUERY"| DB
    DiffChecker --> |"SQL: DIFF_QUERY"| DB

    DB --> Table_F
    DB --> Table_BB
    DB --> Table_R

    Table_F -.-> |"count matches"| EXP_VALS
    Table_R -.-> |"match type distribution"| DIFF_VALS
```
Sources: [tester/tester.py:37-81](), [tester/tester.py:96-101](), [tester/tester.py:103-110]()

For a deep dive into adding new test cases and configuring the parallel execution environment, see **[Testing Framework](#8.1)**.

## Coding Conventions and Contributing

To maintain a consistent codebase over its long history, Diaphora follows strict style guidelines documented in `HACKING.md`. Contributors are expected to adhere to these patterns to ensure maintainability and prevent database locking issues.

### Key Conventions

*   **Indentation**: Exactly 2 spaces [HACKING.md:11-11]().
*   **Naming**: 
    *   Classes: PascalCase with `C` prefix (e.g., `CBinDiff`) [HACKING.md:43-44]().
    *   Functions/Variables: `snake_case` [HACKING.md:45-48]().
*   **SQL Safety**: Never use concatenated strings for queries; use triple-quoted strings with `?` placeholders [HACKING.md:125-137]().
*   **Resource Management**: Always use `try/finally` blocks when handling database cursors to prevent SQLite locking [HACKING.md:91-102]().

### Development Architecture

The following diagram maps the logical contribution areas to the specific code structures used for extending Diaphora.

**Contribution Extension Points**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        H["Heuristic Logic"]
        C["Code Style"]
        E["Error Handling"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "diaphora_heuristics.py"
            HEUR["HEURISTICS list"]
            SQL["SQL SELECT_FIELDS"]
        end
        
        subgraph "Style Enforcement"
            FSTR["f-strings"]
            TRY["try/finally cur.close()"]
        end
    end

    H --> HEUR
    H --> SQL
    C --> FSTR
    E --> TRY
```
Sources: [HACKING.md:51-54](), [HACKING.md:96-102](), [HACKING.md:206-216]()

For more details on the module structure, preferred Python idioms, and the `HEURISTICS` registry, see **[Coding Conventions and Contributing](#8.2)**.

## Supporting Utilities

Developers also have access to specialized utilities for analyzing performance and accuracy:
*   **`check_indices.py`**: Analyzes heuristic SQL queries using `EXPLAIN QUERY PLAN` to ensure they are backed by proper B-Tree indices [tester/check_indices.py:1-62]().
*   **`false_positives_checker.py`**: Automates the identification of incorrect matches by comparing results against a "ground truth" (typically a database with full symbols) [tester/false_positives_checker.py:1-104]().
*   **`tarjan_sort.py`**: Provides robust topological sorting for handling cyclic dependencies in call graphs or control flow [others/tarjan_sort.py:87-109]().

Sources: [tester/tester.py:1-35](), [HACKING.md:1-10]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [others/tarjan_sort.py](others/tarjan_sort.py)
- [tester/README.md](tester/README.md)
- [tester/check_indices.py](tester/check_indices.py)
- [tester/false_positives_checker.py](tester/false_positives_checker.py)
- [tester/samples/add_sample.py](tester/samples/add_sample.py)
- [tester/tester.cfg](tester/tester.cfg)
- [tester/tester.py](tester/tester.py)

</details>



The Diaphora Testing Framework provides a structured environment for automated validation of the tool's core capabilities: binary export and binary diffing. It ensures that changes to the codebase do not regress heuristic accuracy or database integrity.

## Architecture Overview

The testing framework is centered around `tester.py`, which orchestrates the execution of test cases defined in `.cfg` files. It leverages IDA Pro in headless mode to perform exports and the Diaphora core script to perform diffs, validating results against baseline metrics.

### Testing Framework Components

The following diagram bridges the system components to their respective code entities.

```mermaid
graph TD
    subgraph "Testing Orchestration"
        tester["tester.py: CDiaphoraTester"]
        tm["tester.py: thread_manager"]
        pool["multiprocessing.pool.ThreadPool"]
    end
    
    subgraph "Validation Engine"
        base["tester.py: CDiaphoraBaseChecker"]
        exp_chk["tester.py: CDiaphoraExportChecker"]
        diff_chk["tester.py: CDiaphoraDiffChecker"]
    end
    
    subgraph "Configuration & Data"
        tcfg["tester.cfg"]
        scfg["samples/*.cfg"]
        sql_exp["tester.py: EXPORT_QUERY"]
        sql_diff["tester.py: DIFF_QUERY"]
    end
    
    tester --> |reads| tcfg
    tester --> |maps tests| tm
    tm --> pool
    pool --> |executes| exp_chk
    pool --> |executes| diff_chk
    exp_chk --|> base
    diff_chk --|> base
    exp_chk --> |runs| sql_exp
    diff_chk --> |runs| sql_diff
    scfg --> |defines baselines| exp_chk
    scfg --> |defines baselines| diff_chk
```

Sources: [tester/tester.py:103-107](), [tester/tester.py:156-164](), [tester/tester.py:166-173](), [tester/tester.py:96-100](), [tester/tester.py:37-81]()

## Test Workflow

The framework follows a pipeline where binaries are first exported to SQLite databases and then optionally diffed against a reference database.

```mermaid
flowchart TD
    subgraph "Phase 1: Export"
        E1["CDiaphoraTester.launch_export()"]
        E2["subprocess: IDA Pro + diaphora.py"]
        E3["CDiaphoraExportChecker.check()"]
        E1 --> E2 --> E3
    end
    
    subgraph "Phase 2: Diff"
        D1["CDiaphoraTester.launch_diff()"]
        D2["subprocess: python3 diaphora.py"]
        D3["CDiaphoraDiffChecker.check()"]
        D1 --> D2 --> D3
    end
    
    E3 --> D1
```

Sources: [tester/tester.py:198-245](), [tester/tester.py:247-283](), [tester/tester.py:111-153]()

## Configuration Formats

### Tester Configuration (`tester.cfg`)
This file defines the environment-specific paths for the tester execution.
- `[General]`: Sets the `samples-directory`, `diaphora-script` path, and `cpus` for parallel execution [tester/tester.cfg:1-4]().
- `[IDA]`: Path to the IDA Pro installation directory [tester/tester.cfg:6-7]().
- `[Python]`: Path to the Python interpreter [tester/tester.cfg:9-10]().

### Sample Configuration (`.cfg`)
Each test case (e.g., `ls.cfg`) defines its own baseline.
- `[Testcase]`: Metadata including `filename`, `export` (SQLite target), and `ida-binary` (e.g., `idat64`) [tester/samples/add_sample.py:32-38]().
- `[Export]`: Baseline counts for functions, basic blocks, instructions, and compilation units [tester/samples/add_sample.py:40-56]().
- `[Diff]`: Baseline counts for match types: `best`, `partial`, `unreliable`, and `multimatches` [tester/README.md:72-79]().

## Validation Logic

### SQL-Based Validation
The `CDiaphoraBaseChecker` executes specific SQL queries to extract current metrics from the generated SQLite databases.

- **Export Validation**: Uses `EXPORT_QUERY` to count rows in `functions`, `basic_blocks`, `instructions`, `callgraph`, and `compilation_units` [tester/tester.py:37-71]().
- **Diff Validation**: Uses `DIFF_QUERY` to count entries in the `results` table grouped by match type (`best`, `partial`, `unreliable`, `multimatch`) [tester/tester.py:73-81]().

The `check()` method compares these results against the values stored in the sample's `.cfg` file. If a value differs, it logs a `WARNING`; if a key is missing or all values are zero, it logs an `ERROR` [tester/tester.py:127-140]().

### Parallel Execution
The `thread_manager` function uses a `ThreadPool` to run tests in parallel, significantly reducing the time required for large test suites [tester/tester.py:96-100](). The number of concurrent processes is determined by the `cpus` setting in `tester.cfg` [tester/tester.py:191-193]().

## Supplementary Tools

### False Positives Checker
The `CFPSChecker` class in `false_positives_checker.py` is used to quantify the accuracy of heuristics. It compares a diffing result where symbols were available against one where they were stripped (anonymous).

- It identifies matches where the addresses are the same but the destination addresses differ between the two databases [tester/false_positives_checker.py:48-57]().
- It calculates a False Positive percentage based on these discrepancies [tester/false_positives_checker.py:71-72]().

### Indices Checker
`CIndicesChecker` in `check_indices.py` iterates through the `HEURISTICS` registry and runs `EXPLAIN QUERY PLAN` on each heuristic's SQL query [tester/check_indices.py:36-46](). This ensures that the SQLite backend is correctly utilizing indices for performance.

### Sample Generator
`add_sample.py` automates the creation of test case skeletons. It scans the current directory for binaries and generates a `.cfg` file with default `[Export]` values set to 0, which the developer then populates after a successful manual run [tester/samples/add_sample.py:59-79]().

## Adding a New Test Case

1. **Copy Binaries**: Place the target binaries in the directory defined by `samples-directory` [tester/README.md:134-135]().
2. **Generate Skeleton**: Run `add_sample.py` to create the `.cfg` file [tester/README.md:136-138]().
3. **Baseline Export**: Run `tester.py -e <sample>.cfg`. The tool will output the current data. Copy these values into the `[Export]` section of the `.cfg` [tester/README.md:139-140]().
4. **Baseline Diff**: Run `tester.py -d <sample>.cfg` after defining the `against` target in the `[Diff]` section. Copy the resulting match counts into the `.cfg` [tester/README.md:141-143]().

Sources: [tester/tester.py:103-165](), [tester/tester.cfg:1-10](), [tester/samples/add_sample.py:31-56](), [tester/false_positives_checker.py:14-89](), [tester/check_indices.py:14-53](), [tester/README.md:132-145]()

---

# Page: Coding Conventions and Contributing

# Coding Conventions and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [HACKING.md](HACKING.md)
- [requirements.txt](requirements.txt)

</details>



This page documents the coding standards, style guidelines, and contribution workflows for Diaphora. Maintaining a consistent codebase is critical for a project that integrates with multiple disassemblers (IDA Pro, Binary Ninja, Ghidra) and utilizes complex SQL-based heuristics.

## 1. General Coding Style

Diaphora follows a strict set of conventions that have remained consistent for over a decade [HACKING.md:5-7](). Contributors must adhere to these rules to ensure code maintainability and readability.

### 1.1. Indentation and Formatting
*   **Indentation**: Exactly 2 spaces. Do not use tabs or 4 spaces [HACKING.md:9-11]().
*   **Quotes**: Use double quotes (`"`) for strings and docstrings [HACKING.md:13-15]().
*   **Line Length**: A soft limit of 100-120 characters is preferred. SQL strings are allowed to exceed this limit to maintain readability [HACKING.md:82-86]().
*   **Blank Lines**: Use one blank line between methods within a class, and two blank lines between top-level definitions [HACKING.md:176-179]().

### 1.2. Naming Conventions
Diaphora uses specific prefixes and casing to distinguish between entity types [HACKING.md:41-48]():

| Entity | Convention | Example |
| :--- | :--- | :--- |
| **Classes** | PascalCase with `C` prefix | `CBinDiff`, `CKoretFuzzyHashing` |
| **Functions/Methods** | `snake_case` | `get_function_names()`, `save_callgraph()` |
| **Variables** | `snake_case` | `bytes_hash`, `bb_relations` |
| **Constants** | `UPPER_CASE` | `VERSION_VALUE`, `SQL_MAX_PROCESSED_ROWS` |

### 1.3. String Formatting and Comparisons
*   **f-strings**: Preferred for all new code [HACKING.md:50-53]().
*   **Legacy Formatting**: `%` is acceptable only in existing legacy code; `.format()` should be avoided except for SQL templates [HACKING.md:52-53]().
*   **Booleans/None**: Never use `== True`, `== False`, or `== None`. Use `if not results:`, `if value is None:`, or `if name is not None:` [HACKING.md:148-162]().

**Sources:** [HACKING.md:5-189]()

---

## 2. Database and Error Handling

Diaphora relies heavily on SQLite for storing exported binary data and performing diffing operations. Proper resource management is mandatory to prevent database locking.

### 2.1. Cursor Management
Always use `try/finally` blocks when working with database cursors to ensure they are closed, even if an exception occurs [HACKING.md:91-94]().

```python
cur = self.db_cursor()
try:
  cur.execute(sql)
finally:
  cur.close()
```
[HACKING.md:95-101]()

### 2.2. SQL String Patterns
*   **Parameterized Queries**: Use triple-quoted strings with `?` placeholders. Never use string concatenation to build SQL commands [HACKING.md:125-138]().
*   **Joins**: Heuristic queries typically join the main database (`functions f`) with the diff database (`diff.functions df`) [HACKING.md:241-243]().

### 2.3. Error Handling
*   **Bare Excepts**: Acceptable only for non-critical paths like `__del__` or optional feature checks [HACKING.md:89-91]().
*   **KeyError**: Prefer `try/except KeyError` over `.get()` when it improves logic flow [HACKING.md:103-111]().

**Sources:** [HACKING.md:89-138]()

---

## 3. Contributing Heuristics

New heuristics can be implemented as pure Python code or, preferably, as SQL queries added to `diaphora_heuristics.py` [HACKING.md:196-202]().

### 3.1. The HEURISTICS Registry
SQL heuristics are defined as dictionaries within the global `HEURISTICS` list [HACKING.md:205-207]().

| Key | Description |
| :--- | :--- |
| `name` | Human-friendly name for UI/logs [HACKING.md:211](). |
| `category` | `"Best"`, `"Partial"`, or `"Unreliable"` [HACKING.md:212](). |
| `ratio` | The `HEUR_TYPE` constant determining how matches are scored [HACKING.md:213](). |
| `sql` | The SQL query performing the match [HACKING.md:214](). |
| `flags` | Behavior modifiers like `HEUR_FLAG_SLOW` or `HEUR_FLAG_SAME_CPU` [HACKING.md:215, 233-238](). |

### 3.2. Heuristic Data Flow
The following diagram illustrates how a heuristic definition in `diaphora_heuristics.py` is processed by the core engine.

**Diagram: Heuristic Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Requirement: Match functions by exact bytes"]
    end

    subgraph "Code Entity Space"
        B["diaphora_heuristics.py: HEURISTICS list"]
        C["CBinDiff.run_heuristics()"]
        D["HEUR_TYPE_NO_FPS"]
        E["SQL Query: JOIN f and df ON f.hash = df.hash"]
    end

    A --> B
    B -->|Contains| E
    B -->|Uses Ratio Type| D
    E --> C
    D --> C
    C -->|Results to| F["Best Matches Chooser"]
```
**Sources:** [HACKING.md:196-232](), [HACKING.md:241-243]()

---

## 4. Module Structure and Architecture

Contributors should understand the relationship between the disassembler-specific exporters and the core diffing engine.

### 4.1. Class Implementation
Classes must use explicit inheritance and initialize all attributes in `__init__` [HACKING.md:113-123]().

```python
class CMyClass(CBaseClass):
  def __init__(self):
    self.some_attr = None
    self.items = []
```
[HACKING.md:119-123]()

### 4.2. Component Interaction
The system separates the extraction of features (Export) from the comparison of those features (Diffing).

**Diagram: System Component Interaction**
```mermaid
graph LR
    subgraph "Export Phase"
        IDA["diaphora_ida.py"]
        CIDA["CIDABinDiff"]
        SQLITE[".sqlite database"]
    end

    subgraph "Diffing Phase"
        CBD["CBinDiff"]
        HEUR["diaphora_heuristics.py"]
    end

    IDA --> CIDA
    CIDA -->|Export Data| SQLITE
    SQLITE --> CBD
    HEUR -->|Register Heuristics| CBD
    CBD -->|Compare| SQLITE
```
**Sources:** [HACKING.md:196-215](), [HACKING.md:241-243]()

### 4.3. Dependencies
Standard libraries are imported first, followed by third-party modules, and finally local Diaphora modules [HACKING.md:59-61](). Key dependencies include:
*   `cdifflib`: For sequence matching [requirements.txt:1]().
*   `scikit-learn` / `pandas` / `numpy`: For ML-based matching [requirements.txt:2-5]().

**Sources:** [HACKING.md:59-69](), [requirements.txt:1-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [diaphora.py](diaphora.py)
- [diaphora_heuristics.py](diaphora_heuristics.py)
- [diaphora_ida.py](diaphora_ida.py)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)
- [ml/basic_engine.py](ml/basic_engine.py)
- [ml/diaphora-amalgamation-model.pkl](ml/diaphora-amalgamation-model.pkl)
- [scripts/patch_diff_vulns.py](scripts/patch_diff_vulns.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Diaphora project. It provides a bridge between the high-level binary diffing domain and the specific implementation details in the Python source code.

## Core Concepts

### Export-then-Diff Pipeline
The fundamental workflow of Diaphora. It involves two distinct stages:
1.  **Exporting**: Extracting features from a binary (using IDA Pro) into a SQLite database.
2.  **Diffing**: Comparing two exported SQLite databases to find matches and differences.
*   **Key Files**: `diaphora_ida.py` (Exporting logic), `diaphora.py` (Diffing engine).

### Heuristics System
Diaphora uses a tiered system of heuristics to match functions. These are categorized by their reliability and performance impact.
*   **Best**: Heuristics with 0% false positives, typically based on exact hashes.
*   **Partial**: Heuristics that find similarities but may require manual verification.
*   **Unreliable**: Heuristics with a higher probability of false positives, often using loose metrics.
*   **Sources**: [diaphora_heuristics.py:28-42](), [diaphora_heuristics.py:87-183]().

### Small Primes Product (SPP)
A technique used to generate unique identifiers for complex structures (like Control Flow Graphs or Pseudocode) by assigning prime numbers to specific features and multiplying them. The resulting large integer is resilient to reordering.
*   **Sources**: [jkutils/graph_hashes.py:4-11](), [jkutils/factor.py:115-147]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **KOKA Hash** | Koret-Karamitas hashing algorithm for CFGs using SPP. | [jkutils/graph_hashes.py:69-181]() |
| **MD-Index** | A metric representing the "Metadata Index" or structural complexity of a function. | [diaphora_heuristics.py:57-57]() |
| **LFA** | Local Function Affinity. An algorithm to group functions by their logical "closeness" to identify module boundaries. | [codecut/cc_main.py:35-35]() |
| **MaxCut** | A graph partitioning algorithm used in conjunction with LFA to detect object file boundaries. | [codecut/cc_main.py:36-36]() |
| **RVA** | Relative Virtual Address. Used in heuristics to match functions at the same relative location. | [diaphora_heuristics.py:97-98]() |
| **KGH** | Koret Graph Hash. Another term for the CFG hashing implementation. | [diaphora_heuristics.py:74-74]() |

---

## Data Flow & Entity Mapping

The following diagram illustrates how natural language concepts map to specific classes and database tables within the system.

### Concept to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Features"]
        B["CFG Structure"]
        C["Similarity Score"]
        D["Module Boundary"]
    end

    subgraph "Code Entity Space"
        A --> E["functions table"]
        B --> F["CKoretKaramitasHash"]
        C --> G["CBinDiff.check_ratio()"]
        D --> H["lfa.analyze()"]
    end

    subgraph "Implementation Detail"
        E --- [db_support/schema.py:1-50]
        F --- [jkutils/graph_hashes.py:69-71]
        G --- [diaphora.py:4410-4420]
        H --- [codecut/cc_main.py:35-35]
    end
```
**Sources**: [db_support/schema.py:1-50](), [jkutils/graph_hashes.py:69-71](), [diaphora.py:4410-4420](), [codecut/cc_main.py:35-35]().

---

## Domain Logic: Vulnerability Patch Analysis

Diaphora includes specialized logic for "Patch Diffing," which specifically looks for security-relevant changes between two versions of a binary.

### Vulnerability Detection Components
*   **`CVulnerabilityPatches`**: The primary class orchestrating the search for security fixes. [scripts/patch_diff_vulns.py:56-60]()
*   **`SIGNED_UNSIGNED_LIST`**: A mapping of assembly mnemonics (e.g., `jl` to `jb`) used to detect signedness bug fixes. [scripts/patch_diff_vulns.py:43-53]()
*   **`PATTERNS`**: A list of "unsafe" C/C++ function fragments (e.g., `strcpy`, `alloc`) used for string matching in pseudocode. [scripts/patch_diff_vulns.py:18-28]()

### Patch Analysis Logic Flow
```mermaid
flowchart TD
    subgraph "Analysis Engine"
        START["on_match()"] --> RATIO{"Ratio < 1.0?"}
        RATIO -- "Yes" --> ASM["find_vulns_using_assembly()"]
        RATIO -- "No" --> SKIP["Ignore (No Change)"]
        
        ASM --> SIGNED{"Check SIGNED_UNSIGNED_LIST"}
        SIGNED -- "Match" --> REPORT["Report Interesting Patch"]
        SIGNED -- "No Match" --> PSEUDO["find_vulns_using_pseudocode()"]
        
        PSEUDO --> PAT{"Search PATTERNS"}
        PSEUDO --> SIZE{"search_for_added_size_check()"}
        
        PAT -- "Found" --> REPORT
        SIZE -- "Found" --> REPORT
    end

    subgraph "Code Reference"
        START --- [scripts/patch_diff_vulns.py:204-206]
        ASM --- [scripts/patch_diff_vulns.py:125-130]
        PSEUDO --- [scripts/patch_diff_vulns.py:177-180]
        PAT --- [scripts/patch_diff_vulns.py:93-100]
    end
```
**Sources**: [scripts/patch_diff_vulns.py:18-28](), [scripts/patch_diff_vulns.py:43-53](), [scripts/patch_diff_vulns.py:125-224]().

---

## Mathematical & Hashing Utilities

Diaphora relies on a suite of mathematical utilities to handle large-scale comparisons.

*   **`factorization(n)`**: Breaks down an SPP product into its constituent prime factors to compare structural components. [jkutils/factor.py:150-160]()
*   **`difference_ratio(num1, num2)`**: Calculates a similarity ratio (0.0 to 1.0) based on the set of prime factors present in two SPP hashes. [jkutils/factor.py:245-250]()
*   **`CKoretFuzzyHashing`**: Implements a triple-hash approach (forward, reverse, and mixed) to generate "fuzzy" fingerprints of byte sequences. [jkutils/kfuzzy.py:57-66]()
*   **`robust_topological_sort`**: A utility used to order basic blocks in a way that is resilient to minor compiler-generated variations. [diaphora_ida.py:56-56]()

**Sources**: [jkutils/factor.py:150-250](), [jkutils/kfuzzy.py:57-66](), [diaphora_ida.py:56-56]().