# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_core.py](sourceimp_core.py)

</details>



## Purpose and Scope

This document provides an overview of Pigaios, a source-to-binary matching system that enables reverse engineers to identify and import function symbols, structures, and enumerations from C/C++/Objective-C source code into IDA Pro databases. Pigaios is designed to work with partial, non-compilable, or cross-platform source code, making it particularly useful when full source compilation is not feasible.

For installation instructions and basic usage examples, see [Getting Started](#2). For detailed architectural explanations, see [Architecture Overview](#3).

**Sources**: [README.md:1-16]()

## What Pigaios Does

Pigaios addresses a common reverse engineering challenge: recovering symbols and type information from binaries that statically link open-source libraries or use proprietary code with available source. Rather than requiring compilable source code or matching between compiled binaries, Pigaios directly matches source code Abstract Syntax Trees (ASTs) against binary features extracted from IDA Pro databases.

The system performs the following operations:

1. **Source Feature Extraction**: Parses C/C++/Objective-C source code using Python Clang bindings to extract function signatures, control flow structures (conditions, loops, switches), constants, callgraphs, and type definitions
2. **Binary Feature Extraction**: Exports equivalent features from IDA Pro databases, including function metadata, control flow analysis, and guessed function names
3. **Multi-Stage Matching**: Identifies correspondences between source and binary functions using SQL queries, callgraph traversal, and heuristic scoring
4. **Machine Learning Enhancement**: Optionally applies a multi-classifier ensemble to improve matching accuracy
5. **Symbol Import**: Imports matched function names, structures, and enumerations back into IDA Pro databases

**Sources**: [README.md:5-12](), [sourceimp_core.py:1-19]()

## Key Components and Data Flow

The following diagram shows the major components of Pigaios and how data flows through the system:

```mermaid
graph TB
    subgraph "Phase 1: Data Preparation"
        SRC["Source Files<br/>.c/.cpp/.m"]
        SRCBINDIFF["srcbindiff.py<br/>CLI Tool"]
        CLANGEXP["CClangExporter<br/>clang_exporter.py"]
        SRCDB[("source.sqlite<br/>src.functions<br/>src.callgraph<br/>src.constants<br/>src.definitions")]
        
        IDABIN["IDA Database<br/>.idb/.i64"]
        BINEXP["CBinaryToSourceExporter<br/>sourcexp_ida.py"]
        BINDB[("binary.sqlite<br/>main.functions<br/>main.callgraph<br/>main.constants")]
    end
    
    subgraph "Phase 2: Matching and Import"
        CORE["CBinaryToSourceImporter<br/>sourceimp_core.py"]
        MLMODEL["CPigaiosMultiClassifier<br/>pigaios_ml.py"]
        IDAIMP["CIDABinaryToSourceImporter<br/>sourceimp_ida.py"]
        CHOOSER["CDiffChooser<br/>Interactive UI"]
    end
    
    SRC --> SRCBINDIFF
    SRCBINDIFF --> CLANGEXP
    CLANGEXP --> SRCDB
    
    IDABIN --> BINEXP
    BINEXP --> BINDB
    
    SRCDB --> CORE
    BINDB --> CORE
    CORE --> MLMODEL
    MLMODEL --> CORE
    CORE --> IDAIMP
    IDAIMP --> CHOOSER
    CHOOSER --> IDABIN
```

**Diagram: Core Components and Data Flow**

This architecture separates data preparation (offline processing) from matching and import (interactive analysis), allowing source databases to be created once and reused across multiple binary analyses.

**Sources**: [sourceimp_core.py:157-186](), [README.md:42-137](), Diagram 1 from provided analysis

## Core Classes and Their Responsibilities

The following table maps the major classes to their responsibilities:

| Class Name | File | Primary Responsibility |
|------------|------|------------------------|
| `CClangExporter` | exporters/clang_exporter.py | Parses C/C++/Objective-C source using Clang AST, extracts features to SQLite |
| `CBinaryToSourceExporter` | sourcexp_ida.py | Extracts features from IDA databases (functions, callgraphs, constants) |
| `CBinaryToSourceImporter` | sourceimp_core.py | Core matching engine implementing three-stage algorithm (SQL queries, callgraph expansion, refinement) |
| `CIDABinaryToSourceImporter` | sourceimp_ida.py | IDA-specific subclass adding decompiler integration and UI |
| `CPigaiosMultiClassifier` | ml/pigaios_ml.py | Ensemble ML model combining 4 classifiers for match scoring |
| `CDiffChooser` | sourceimp_ida.py | Interactive IDA chooser UI for viewing/importing matches |

**Sources**: [sourceimp_core.py:157](), exporters/clang_exporter.py, sourcexp_ida.py, ml/pigaios_ml.py

## Matching Algorithm Overview

The core matching algorithm in `CBinaryToSourceImporter` operates in three progressive stages:

```mermaid
graph LR
    subgraph "Stage 1: Initial Seed Matches"
        S1A["SQL: ATTRIBUTES_MATCHING<br/>find_initial_rows()"]
        S1B["SQL: SAME_RARE_CONSTANT<br/>constants table join"]
        S1C["SQL: SAME_GUESSED_FUNCTION<br/>guessed_name match"]
        S1D["SQL: SAME_SOURCE_FILE<br/>source_files table"]
    end
    
    subgraph "Stage 2: Callgraph Expansion"
        S2A["find_nearby_functions()<br/>ID-based proximity"]
        S2B["find_one_callgraph_match()<br/>Callers/Callees traversal"]
    end
    
    subgraph "Stage 3: Conflict Resolution"
        S3A["choose_best_matches()<br/>Remove duplicates and<br/>false positives"]
    end
    
    S1A --> S2A
    S1B --> S2A
    S1C --> S2A
    S1D --> S2A
    
    S2A --> S2B
    S2B --> S3A
    S3A --> |"Iterate until<br/>convergence"| S2A
```

**Diagram: Three-Stage Matching Pipeline**

Each function pair comparison is scored by the `compare_functions()` method [sourceimp_core.py:266-484](), which:
- Compares fields defined in `COMPARE_FIELDS` [sourceimp_core.py:73-75]()
- Applies heuristic weights from the `HEURISTICS` dictionary [sourceimp_core.py:98-106]()
- Optionally integrates ML probability scores
- Calculates decompiled pseudo-code similarity using `quick_ratio()` [sourceimp_core.py:119-127]()

**Sources**: [sourceimp_core.py:493-624](), [sourceimp_core.py:839-878](), [sourceimp_core.py:266-484]()

## Feature Comparison System

Pigaios compares functions based on both numeric and structural features. The comparison fields are defined in the `COMPARE_FIELDS` constant:

```python
COMPARE_FIELDS = ["name", "conditions", "constants_json", "loops", "switchs",
                  "switchs_json", "calls", "externals", "recursive", "globals",
                  "callees_json"]
```

These fields are extracted identically from both source code (via Clang AST) and binaries (via IDA API), enabling direct comparison despite the semantic gap between source and binary representations.

**Field Categories:**

| Category | Fields | Description |
|----------|--------|-------------|
| **Naming** | `name`, `guessed_name` | Function identifiers and heuristically-guessed names from strings |
| **Control Flow** | `conditions`, `loops`, `switchs`, `switchs_json` | Counts and structures of conditional statements, loops, and switch cases |
| **Data References** | `constants_json`, `externals`, `globals` | Literal values, external references, global variable usage |
| **Call Graph** | `calls`, `callees_json`, `recursive` | Function call counts, callee names, recursion detection |

**Sources**: [sourceimp_core.py:73-75](), [sourceimp_core.py:266-484]()

## Heuristics and Scoring

The matching system employs seven distinct heuristics, each with an associated weight factor:

```mermaid
graph TB
    subgraph "Heuristic Types"
        H0["ATTRIBUTES_MATCHING<br/>Weight: 1.0<br/>Multiple fields exact match"]
        H1["SAME_RARE_CONSTANT<br/>Weight: 1.0<br/>Shared uncommon constant"]
        H2["NEARBY_FUNCTION<br/>Weight: 0.8<br/>Adjacent function IDs"]
        H3["CALLGRAPH_MATCH<br/>Weight: 0.7<br/>Caller/callee relationship"]
        H4["SPECIFIC_CALLEE_SEARCH<br/>Weight: 0.7<br/>Recursive callee matching"]
        H5["SAME_SOURCE_FILE<br/>Weight: 1.0<br/>Matching source basename"]
        H6["SAME_GUESSED_FUNCTION<br/>Weight: 1.0<br/>Name from string refs"]
    end
    
    COMPARE["compare_functions()<br/>Applies heuristic weight<br/>from HEURISTICS dict"]
    
    H0 --> COMPARE
    H1 --> COMPARE
    H2 --> COMPARE
    H3 --> COMPARE
    H4 --> COMPARE
    H5 --> COMPARE
    H6 --> COMPARE
    
    COMPARE --> FINAL["Final Score<br/>Normalized [0.0, 1.0]<br/>+ ML adjustment<br/>+ quick_ratio bonus"]
```

**Diagram: Heuristic-Based Scoring System**

The `HEURISTICS` dictionary [sourceimp_core.py:98-106]() defines multiplicative weights applied to raw comparison scores. High-confidence heuristics like `SAME_RARE_CONSTANT` receive weight 1.0, while contextual heuristics like `CALLGRAPH_MATCH` receive lower weights (0.7).

**Sources**: [sourceimp_core.py:88-116](), [sourceimp_core.py:460-461]()

## Database Schema

Both source and binary databases use parallel SQLite schemas. The binary database uses the `main` schema while the source database is attached as the `src` schema:

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `functions` | `id`, `ea`, `name`, `conditions`, `loops`, `switchs`, `calls`, `constants_json`, `callees_json` | Function metadata and control flow features |
| `callgraph` | `caller`, `callee` | Caller-callee relationships for graph traversal |
| `constants` | `func_id`, `constant` | Individual constant values for rare constant matching |
| `definitions` | `name`, `type`, `definition` | Structure, enum, and typedef definitions for import |
| `source_files` | `ea`, `basename` | Source file associations for binary functions |

The dual-schema approach enables SQL joins between source and binary features, such as in the `find_initial_rows()` query [sourceimp_core.py:493-507]().

**Sources**: [sourceimp_core.py:162-165](), Database schema reference in provided documentation

## Machine Learning Enhancement

When available, Pigaios enhances matching using a multi-classifier ensemble trained on known good/bad matches. The ML system is optional but provides significant accuracy improvements.

**ML Integration Points:**

1. **Feature Vector Generation**: `get_compare_functions_data()` [sourceimp_core.py:190-264]() extracts 33 features defined in `ML_FIELDS_ORDER` [sourceimp_core.py:77-86]()
2. **Prediction**: `CPigaiosMultiClassifier` combines predictions from 4 sklearn classifiers (Decision Tree, Bernoulli Naive Bayes, Gradient Boosting, Random Forest)
3. **Score Adjustment**: ML probability scores supplement heuristic scores via the `ML_HEURISTICS` weight table [sourceimp_core.py:108-116]()

The ML model is loaded lazily on first use [sourceimp_core.py:283-285]() and predictions are cached to avoid redundant computation.

**Sources**: [sourceimp_core.py:280-289](), [sourceimp_core.py:471-474](), ml/pigaios_ml.py, Diagram 4 from provided analysis

## Two-Phase Workflow

Pigaios operates in two distinct phases that can be executed at different times and on different machines:

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff as srcbindiff.py
    participant CClangExporter
    participant SourceDB as source.sqlite
    participant IDA as IDA Pro
    participant sourcexp as sourcexp_ida.py
    participant BinaryDB as binary.sqlite
    participant sourceimp as sourceimp_ida.py
    participant CBinaryToSourceImporter
    
    Note over User,SourceDB: Phase 1: Offline Preparation
    User->>srcbindiff: srcbindiff.py -create
    srcbindiff-->>User: sbd.project created
    User->>srcbindiff: Edit project file
    User->>srcbindiff: srcbindiff.py -export
    srcbindiff->>CClangExporter: Parse source files
    CClangExporter->>SourceDB: Store features
    
    User->>IDA: Open binary
    User->>sourcexp: Run sourcexp_ida.py
    sourcexp->>BinaryDB: Export binary features
    
    Note over User,CBinaryToSourceImporter: Phase 2: Interactive Matching
    User->>sourceimp: Run sourceimp_ida.py
    sourceimp->>User: Select source DB
    sourceimp->>CBinaryToSourceImporter: Load databases
    CBinaryToSourceImporter->>CBinaryToSourceImporter: find_initial_rows()
    CBinaryToSourceImporter->>CBinaryToSourceImporter: find_callgraph_matches()
    CBinaryToSourceImporter->>sourceimp: Return matches
    sourceimp->>User: Display CDiffChooser
    User->>sourceimp: Select matches to import
    sourceimp->>IDA: Import symbols/types
```

**Diagram: Two-Phase Workflow Sequence**

**Phase 1** can be performed once per source codebase and the resulting SQLite database reused across multiple binary analyses. **Phase 2** is performed interactively within IDA Pro for each binary being analyzed.

**Sources**: [README.md:42-137](), [srcbindiff.py]() cluster, [sourceimp_ida.py]() cluster, Diagram 2 from provided analysis

## Use Cases

Pigaios is designed for several common reverse engineering scenarios:

**1. Statically-Linked Library Identification**
When open-source libraries (e.g., zlib, libxml2, OpenSSL) are compiled directly into a binary, Pigaios can match library functions even when binary versions don't exactly match source versions.

**2. Partial Source Code Recovery**
When only portions of source code are available (e.g., leaked source, decompiled headers), Pigaios can still extract and match available functions.

**3. Cross-Platform Analysis**
Source code for embedded systems or specialized platforms can be matched against binaries compiled for different architectures, as feature extraction is architecture-agnostic.

**4. Firmware Analysis**
IoT and embedded firmware often contains open-source components. Pigaios can identify these components without requiring buildable toolchains.

**5. Type Information Recovery**
Beyond function symbols, Pigaios imports structure definitions, enumerations, and typedefs, significantly improving IDA's type analysis.

**Sources**: [README.md:1-16](), [README.md:139-155]()

## Performance Characteristics

The matching process is progressive and iterative. Key performance considerations:

- **Initial Matching**: Fast SQL queries identify high-confidence seed matches (typically seconds)
- **Callgraph Expansion**: Iterative traversal continues until convergence; configurable timeout prevents excessive runtime [sourceimp_core.py:870-873]()
- **Cartesian Product Limits**: Large callgraph comparisons are skipped when the product exceeds `max_cartesian_product` [sourceimp_core.py:774-776]()
- **Caching**: Database query results are cached in dictionaries [sourceimp_core.py:174-180]() to avoid redundant lookups
- **ML Overhead**: Optional ML predictions add ~10-20% overhead but improve accuracy by several percentage points

**Sources**: [sourceimp_core.py:169](), [sourceimp_core.py:774-776](), [sourceimp_core.py:870-873]()

## System Requirements

- **IDA Pro**: Version 6.x or later with Python plugin support
- **Python**: 2.7 or 3.x (compatibility layer included)
- **Clang Python Bindings**: Version 3.9 or higher (5.0 recommended)
- **Optional Dependencies**:
  - `scikit-learn` for machine learning features
  - `colorama` for colored terminal output
  - `numpy` for ML feature vectors

The system works across Windows, Linux, and macOS with appropriate dependency installation.

**Sources**: [README.md:22-41](), [sourceimp_core.py:32-59]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_ida.py](sourceimp_ida.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This page provides an overview of how to set up and use Pigaios for matching source code to binaries. For detailed installation instructions, see [Installation and Dependencies](#2.1). For a complete walkthrough of the workflow, see [Quick Start Tutorial](#2.2).

## Purpose and Scope

Pigaios operates in two distinct phases: **source code processing** (offline) and **binary matching** (in IDA Pro). This page introduces both phases and shows you how to get started with the basic workflow. For architectural details, see [Architecture Overview](#3).

## Prerequisites

Before using Pigaios, you need:

| Component | Required | Purpose |
|-----------|----------|---------|
| Python CLang bindings | Yes | Parse C/C++ source code AST |
| IDA Pro | Yes | Binary analysis and feature extraction |
| Colorama | No | Terminal color output |
| SciKit-Learn | No | Machine learning enhancement |

See [Installation and Dependencies](#2.1) for detailed installation steps.

**Sources:** [README.md:22-40]()

## Two-Phase Workflow

Pigaios separates source processing from binary analysis, allowing you to process source code once and match it against multiple binaries:

```mermaid
graph LR
    subgraph Phase1["Phase 1: Source Processing (Command Line)"]
        SRC["Source Code<br/>Directory"]
        CREATE["srcbindiff.py -create<br/>CSBDProject"]
        PROJ["sbd.project<br/>Configuration File"]
        EXPORT["srcbindiff.py -export<br/>CSBDExporter"]
        SRCDB["source.sqlite<br/>Features Database"]
        
        SRC --> CREATE
        CREATE --> PROJ
        PROJ --> EXPORT
        EXPORT --> SRCDB
    end
    
    subgraph Phase2["Phase 2: Binary Matching (IDA Pro)"]
        BIN["Binary in IDA<br/>.idb/.i64"]
        BINEXP["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
        BINDB["binary.sqlite<br/>Features Database"]
        IMPORT["sourceimp_ida.py<br/>CIDABinaryToSourceImporter"]
        CHOOSER["CDiffChooser<br/>Interactive Results"]
        
        BIN --> BINEXP
        BINEXP --> BINDB
        SRCDB -.->|"User selects"| IMPORT
        BINDB --> IMPORT
        IMPORT --> CHOOSER
    end
```

**Sources:** [README.md:42-137](), [srcbindiff.py:1-205](), [sourceimp_ida.py:420-616]()

## Core Tools and Components

### Command-Line Tools

**srcbindiff.py** - Source code project manager and exporter

| Command | Class | Purpose |
|---------|-------|---------|
| `-create` | `CSBDProject` | Scan directory and create `sbd.project` configuration |
| `-export` | `CSBDExporter` | Parse source files and export to SQLite |
| `-project <file>` | - | Specify custom project file (default: `sbd.project`) |

Key implementation: [srcbindiff.py:50-132]()

**Sources:** [srcbindiff.py:134-156](), [srcbindiff.py:50-105]()

### IDA Pro Plugins

**sourcexp_ida.py** - Binary feature extraction (optional, auto-created if needed)

- Class: `CBinaryToSourceExporter`
- Extracts functions, callgraphs, constants from IDA database
- Creates `<idb_name>-src.sqlite` in same directory as IDB

**sourceimp_ida.py** - Main matching and import plugin

| Component | Class | Purpose |
|-----------|-------|---------|
| Configuration Dialog | `CSrcDiffDialog` | Select source DB, set thresholds, configure options |
| Matching Engine | `CIDABinaryToSourceImporter` | Find and score matches between source and binary |
| Results Viewer | `CDiffChooser` | Interactive chooser for reviewing/importing matches |

Key implementation: [sourceimp_ida.py:99-120](), [sourceimp_ida.py:420-616](), [sourceimp_ida.py:262-418]()

**Sources:** [sourceimp_ida.py:1-668]()

## Basic Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff
    participant sbd.project
    participant CClangExporter
    participant source.sqlite
    participant IDA
    participant sourceimp_ida
    participant CDiffChooser

    Note over User,CDiffChooser: Phase 1: Source Processing
    User->>srcbindiff: Run with -create flag
    srcbindiff->>sbd.project: Create configuration
    User->>sbd.project: Edit CFLAGS, file list
    User->>srcbindiff: Run with -export flag
    srcbindiff->>CClangExporter: Parse source files
    CClangExporter->>source.sqlite: Export features

    Note over User,CDiffChooser: Phase 2: Binary Matching
    User->>IDA: Open binary
    User->>sourceimp_ida: Run plugin
    sourceimp_ida->>User: Show CSrcDiffDialog
    User->>sourceimp_ida: Select source.sqlite
    sourceimp_ida->>CDiffChooser: Display matches
    User->>CDiffChooser: Review, diff, import symbols
```

**Sources:** [README.md:42-137](), [srcbindiff.py:158-204](), [sourceimp_ida.py:618-667]()

## Configuration Files

### Project File (sbd.project)

Generated by `srcbindiff.py -create` and structured using Python's `ConfigParser`:

| Section | Key Fields | Purpose |
|---------|------------|---------|
| `[GENERAL]` | `includes` | Clang system headers path |
| | `inlines` | Whether to analyze inline functions |
| `[PROJECT]` | `cflags`, `cxxflags` | Compiler flags for parsing |
| | `export-file` | Output SQLite database name |
| | `export-header` | Generated header file for definitions |
| `[FILES]` | `path/to/file.c` | Source files to process (1=enabled, 0=disabled) |

Implementation: [srcbindiff.py:59-105]()

**Sources:** [README.md:54-87](), [srcbindiff.py:50-105]()

### IDA Configuration Dialog (CSrcDiffDialog)

The `sourceimp_ida.py` plugin presents a configuration dialog with these options:

| Field | Type | Purpose |
|-------|------|---------|
| Database | File path | Source SQLite database to match against |
| Indent command | String | Command for formatting code (e.g., `indent -kr`) |
| Calculations ratio | Float | Minimum score to consider match valid (0=auto) |
| Display ratio | Float | Minimum score to display match (0=auto) |
| Use decompiler | Checkbox | Enable Hex-Rays for enhanced matching |
| Python script | File path | Project-specific customization hooks |

Implementation: [sourceimp_ida.py:99-120](), [sourceimp_ida.py:621-639]()

**Sources:** [sourceimp_ida.py:99-120](), [sourceimp_ida.py:618-649]()

## File Outputs and Artifacts

```mermaid
graph TB
    subgraph Inputs["Input Files"]
        SRCS["Source files<br/>.c, .cpp, .h"]
        IDB["IDA database<br/>.idb, .i64"]
    end
    
    subgraph Intermediates["Intermediate Artifacts"]
        PROJ["sbd.project<br/>ConfigParser format"]
        SRCDB["source.sqlite<br/>Source features DB"]
        BINDB["binary-src.sqlite<br/>Binary features DB"]
    end
    
    subgraph Outputs["Final Outputs"]
        EXPORTH["source-exported.h<br/>Type definitions"]
        MATCHES["Match results<br/>in CDiffChooser"]
        SYMBOLS["Imported symbols<br/>in IDA database"]
    end
    
    SRCS -->|"srcbindiff.py -create"| PROJ
    PROJ -->|"srcbindiff.py -export"| SRCDB
    SRCDB --> EXPORTH
    
    IDB -->|"sourcexp_ida.py<br/>(auto or manual)"| BINDB
    
    SRCDB -->|"sourceimp_ida.py"| MATCHES
    BINDB -->|"sourceimp_ida.py"| MATCHES
    
    MATCHES -->|"Import selected"| SYMBOLS
    SYMBOLS --> IDB
```

**Sources:** [srcbindiff.py:77-86](), [sourceimp_ida.py:488-500](), [sourceimp_ida.py:598-616]()

## Database Schema Overview

Both source and binary SQLite databases share a common schema with parallel tables:

| Table | Purpose | Populated By |
|-------|---------|--------------|
| `functions` | Function metadata (name, prototype, conditions, loops, etc.) | `CClangExporter` / `CBinaryToSourceExporter` |
| `callgraph` | Caller-callee relationships | Both exporters |
| `constants` | Literal values and external references | Both exporters |
| `definitions` | Structs, enums, typedefs | `CClangExporter` only |
| `version` | Schema version tracking | Both exporters |

The matching engine (`CIDABinaryToSourceImporter`) attaches the source database with `ATTACH` and queries across both using `src.` and `main.` prefixes.

For detailed schema documentation, see [Database Schema Reference](#10.3).

**Sources:** [sourceimp_ida.py:577-578](), Architecture diagrams

## Quick Start Checklist

1. **Install dependencies** - See [Installation and Dependencies](#2.1)
   - Python CLang bindings (required)
   - IDA Pro (required)
   - Optional: Colorama, SciKit-Learn

2. **Process source code**
   ```bash
   cd /path/to/source/code
   srcbindiff.py -create          # Generate sbd.project
   # Edit sbd.project as needed
   srcbindiff.py -export          # Create source.sqlite
   ```

3. **Match in IDA Pro**
   - Open target binary in IDA
   - Run `sourceimp_ida.py` via File → Script File
   - Select the generated `source.sqlite`
   - Review matches in `CDiffChooser`
   - Import symbols as needed

For a detailed walkthrough with example output, see [Quick Start Tutorial](#2.2).

**Sources:** [README.md:42-137](), [srcbindiff.py:134-156](), [sourceimp_ida.py:618-667]()

## Common First-Time Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Python CLang bindings aren't installed!" | Missing Clang library | Install `python-clang` or `pip install clang-5` |
| Compilation errors in export | Missing headers or wrong CFLAGS | Edit `cflags`/`cxxflags` in `sbd.project` |
| No matches found | Different versions or architectures | Check that source version matches binary |
| Empty database after export | All files disabled in `[FILES]` | Set files to `1` in `sbd.project` |
| "Cannot find source database" | Wrong file selected | Ensure you select `.sqlite` file, not `.idb` |

**Sources:** [README.md:89-119](), [srcbindiff.py:109-132]()

## Next Steps

- **For installation details:** See [Installation and Dependencies](#2.1) for platform-specific setup instructions
- **For complete workflow:** See [Quick Start Tutorial](#2.2) for a step-by-step example with Zlib
- **For architecture understanding:** See [Architecture Overview](#3) to understand the system design
- **For advanced usage:** See [Customization Hooks](#8.4) to learn about project-specific customizations

**Sources:** [README.md:1-159]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [srcbindiff.py](srcbindiff.py)

</details>



This page documents the required and optional dependencies for Pigaios, along with platform-specific installation instructions. For a complete walkthrough of using these components, see the Quick Start Tutorial ([2.2](#2.2)). For details on the source code processing tools that depend on these libraries, see [4](#4).

## Dependency Overview

Pigaios has both mandatory and optional dependencies that enable different capabilities:

```mermaid
graph TB
    subgraph "Core Dependencies"
        PYTHON["Python 2.7 or 3.x"]
        CLANG["Clang Python Bindings<br/>libclang >= 3.9"]
        IDA["IDA Pro 6.x/7.x/8.x"]
    end
    
    subgraph "Optional Dependencies"
        COLORAMA["colorama<br/>Terminal colors"]
        SKLEARN["scikit-learn<br/>Machine Learning"]
        HEXRAYS["Hex-Rays Decompiler<br/>Enhanced matching"]
    end
    
    subgraph "Core Functionality"
        SRC["Source Code Export<br/>srcbindiff.py"]
        BIN["Binary Export<br/>sourcexp_ida.py"]
        MATCH["Basic Matching<br/>sourceimp_ida.py"]
    end
    
    subgraph "Enhanced Features"
        COLOR["Colored Output"]
        ML["ML-Enhanced Matching<br/>pigaios_ml.py"]
        DECOMP["Pseudo-code Diffing"]
    end
    
    PYTHON --> SRC
    PYTHON --> BIN
    PYTHON --> MATCH
    
    CLANG --> SRC
    IDA --> BIN
    IDA --> MATCH
    
    COLORAMA -.-> COLOR
    COLOR -.-> SRC
    
    SKLEARN -.-> ML
    ML -.-> MATCH
    
    HEXRAYS -.-> DECOMP
    DECOMP -.-> MATCH
    
    SRC --> MATCH
    BIN --> MATCH
```

**Sources:** [README.md:22-40](), [srcbindiff.py:30-41]()

## Dependency Matrix

| Component | Version | Required | Purpose | Used By |
|-----------|---------|----------|---------|---------|
| Python | 2.7 or 3.x | Yes | Runtime environment | All modules |
| Clang Python Bindings | >= 3.9 (tested with 5.0) | Yes | AST parsing | `CClangExporter` |
| libclang | >= 3.9 (tested with 5.0) | Yes | C/C++ parser backend | Clang bindings |
| IDA Pro | 6.x/7.x/8.x | Yes | Binary analysis | `sourcexp_ida.py`, `sourceimp_ida.py` |
| colorama | Any | No | Terminal color output | `srcbindiff.py` display |
| scikit-learn | Any | No | ML classification | `CPigaiosMultiClassifier` |
| Hex-Rays Decompiler | Any | No | Pseudo-code generation | `compare_functions_pseudo` |

**Sources:** [README.md:22-40](), [README.md:135-137]()

## Core Dependencies

### Python Runtime

Pigaios supports both Python 2.7 and Python 3.x through a compatibility layer. The shebang in [srcbindiff.py:1]() specifies Python 2.7, but the code uses `from __future__ import print_function` at [srcbindiff.py:21]() to maintain forward compatibility.

### Clang Python Bindings

The Clang bindings are essential for source code analysis. They are checked at import time:

```python
try:
  from exporters import clang_exporter
  has_clang = True
except ImportError:
  has_clang = False
```

As shown in [srcbindiff.py:37-41](), if the bindings are unavailable, the export functionality will fail with the message "Python CLang bindings aren't installed!" at [srcbindiff.py:116]().

**Version Requirements:**
- Minimum: Clang 3.9
- Recommended: Clang 5.0 (most tested version)
- The README states at [README.md:40](): "There is no strong requirement on the specific 5.0 version... it should work with any CLang version higher or equal to 3.9"

### IDA Pro

IDA Pro is required for binary feature extraction and symbol import. While not checked in `srcbindiff.py`, it is essential for the `sourcexp_ida.py` and `sourceimp_ida.py` plugins. Compatible with IDA Pro versions 6.x, 7.x, and 8.x.

**Sources:** [srcbindiff.py:30-41](), [srcbindiff.py:113-116](), [README.md:40]()

## Optional Dependencies

### Colorama

Colorama provides colored terminal output for better readability. The import is wrapped in a try-except block:

```python
try:
  from colorama import colorama_text, Style, init
  init()
  has_colorama = True
except:
  has_colorama = False
```

When available, it is used in the `usage()` function at [srcbindiff.py:135-137]() to display the banner with styling. The tool functions normally without it.

### Scikit-Learn

The scikit-learn library powers the machine learning enhancement system. When available, it enables the `CPigaiosMultiClassifier` ensemble that combines Decision Tree, Bernoulli Naive Bayes, Gradient Boosting, and Random Forest classifiers. For details on ML integration, see [7](#7).

### Hex-Rays Decompiler

The Hex-Rays decompiler plugin for IDA Pro enables pseudo-code comparison between binary functions and source code, providing more accurate matching through the `compare_functions_pseudo` method. This is entirely optional but significantly improves match quality.

**Sources:** [srcbindiff.py:30-35](), [README.md:24]()

## Platform-Specific Installation

### Linux (Debian/Ubuntu)

For Debian-based distributions, install all dependencies with a single command:

```bash
sudo apt-get install clang python-clang-5.0 libclang-5.0-dev python-colorama python-sklearn
```

This command, shown at [README.md:27](), installs:
- `clang` - The Clang compiler frontend
- `python-clang-5.0` - Python bindings for Clang
- `libclang-5.0-dev` - Development headers for libclang
- `python-colorama` - Terminal color support (optional)
- `python-sklearn` - Machine learning library (optional)

**For Python 3:**
```bash
sudo apt-get install clang python3-clang-5.0 libclang-5.0-dev python3-colorama python3-sklearn
```

**Sources:** [README.md:24-28]()

### Windows

Windows installation requires multiple steps:

```mermaid
flowchart TD
    START["Windows Installation"]
    
    PYTHON["Install Python 2.7/3.x"]
    PIP1["pip install clang-5"]
    PIP2["pip install colorama"]
    PIP3["pip install scikit-learn"]
    
    LLVM["Download LLVM<br/>from releases.llvm.org"]
    INSTALL["Install LLVM"]
    PATH["Add LLVM to System PATH"]
    
    VERIFY["Verify Installation<br/>srcbindiff.py -test"]
    
    START --> PYTHON
    PYTHON --> PIP1
    PIP1 --> PIP2
    PIP2 --> PIP3
    PIP3 --> LLVM
    LLVM --> INSTALL
    INSTALL --> PATH
    PATH --> VERIFY
```

**Step 1: Install Python packages**

```bash
pip install clang-5
pip install colorama
pip install scikit-learn
```

As shown at [README.md:32-36](), these commands install the Python bindings and optional dependencies.

**Step 2: Install LLVM**

Download pre-built LLVM binaries from http://releases.llvm.org/download.html

**Step 3: Configure PATH**

The README emphasizes at [README.md:38](): "In Windows, it's also required to install LLVM *and* to add LLVM to the system PATH for all users or at least the current user."

The Clang bindings need to locate the `libclang` shared library, which is distributed with LLVM.

**Sources:** [README.md:30-38]()

### macOS

For macOS, use Homebrew or pip:

```bash
brew install llvm
pip install clang-5
pip install colorama
pip install scikit-learn
```

Ensure the LLVM installation path is in your `PATH` or `DYLD_LIBRARY_PATH`.

## Verifying Installation

Pigaios includes a self-test command to verify dependency availability:

```bash
srcbindiff.py -test
```

This command, documented at [srcbindiff.py:154](), checks and reports the status of installed exporters:

```python
elif arg in ["-test", "-t"]:
  print("Has Clang Python Bindings: %s" % has_clang)
```

As shown at [srcbindiff.py:189-190](), the test output will confirm whether the Clang bindings are available. Expected output:

```
Has Clang Python Bindings: True
```

### Manual Verification

You can also verify dependencies manually in Python:

```python
# Test Clang bindings
try:
    from clang.cindex import Index
    print("Clang bindings: OK")
except ImportError as e:
    print("Clang bindings: FAILED -", e)

# Test Colorama
try:
    import colorama
    print("Colorama: OK")
except ImportError:
    print("Colorama: NOT INSTALLED (optional)")

# Test SciKit-Learn
try:
    import sklearn
    print("SciKit-Learn: OK")
except ImportError:
    print("SciKit-Learn: NOT INSTALLED (optional)")
```

**Sources:** [srcbindiff.py:189-190](), [srcbindiff.py:37-41](), [srcbindiff.py:30-35]()

## Dependency Detection Flow

```mermaid
flowchart TD
    IMPORT["Import Dependencies"]
    
    CHECK_CLANG{"Try import<br/>clang_exporter"}
    CHECK_COLOR{"Try import<br/>colorama"}
    CHECK_SKLEARN{"Try import<br/>sklearn"}
    
    CLANG_OK["has_clang = True"]
    CLANG_FAIL["has_clang = False"]
    
    COLOR_OK["has_colorama = True"]
    COLOR_FAIL["has_colorama = False"]
    
    SKLEARN_OK["ML features enabled"]
    SKLEARN_FAIL["ML features disabled"]
    
    EXPORT{"User runs<br/>-export?"}
    EXPORT_OK["CClangExporter initialized"]
    EXPORT_FAIL["Raise Exception:<br/>CLang bindings not installed"]
    
    USAGE{"Display usage?"}
    STYLED["Display with Style.BRIGHT"]
    PLAIN["Display plain text"]
    
    IMPORT --> CHECK_CLANG
    IMPORT --> CHECK_COLOR
    IMPORT --> CHECK_SKLEARN
    
    CHECK_CLANG -->|Success| CLANG_OK
    CHECK_CLANG -->|ImportError| CLANG_FAIL
    
    CHECK_COLOR -->|Success| COLOR_OK
    CHECK_COLOR -->|Exception| COLOR_FAIL
    
    CHECK_SKLEARN -->|Success| SKLEARN_OK
    CHECK_SKLEARN -->|ImportError| SKLEARN_FAIL
    
    CLANG_OK --> EXPORT
    CLANG_FAIL --> EXPORT
    
    EXPORT -->|Yes + has_clang| EXPORT_OK
    EXPORT -->|Yes + not has_clang| EXPORT_FAIL
    
    COLOR_OK --> USAGE
    COLOR_FAIL --> USAGE
    
    USAGE -->|has_colorama| STYLED
    USAGE -->|not has_colorama| PLAIN
```

**Sources:** [srcbindiff.py:30-41](), [srcbindiff.py:113-117](), [srcbindiff.py:135-139]()

## Clang Include Path Resolution

The `CSBDProject` class automatically resolves the Clang include path during project creation:

```python
def resolve_clang_includes(self):
  cmd = "clang -print-file-name=include"
  rfd, wfd = popen2.popen2(cmd)
  return rfd.read().strip("\n")
```

This method at [srcbindiff.py:54-57]() executes `clang -print-file-name=include` to locate the Clang system headers, which are then stored in the `sbd.project` file under the `[GENERAL]` section at [srcbindiff.py:68-73](). The resolved path is typically something like `/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include`.

**Sources:** [srcbindiff.py:54-73]()

## Troubleshooting Common Issues

### "Python CLang bindings aren't installed!"

This error from [srcbindiff.py:116]() indicates the Clang bindings are not importable. Solutions:

1. Verify package installation: `pip list | grep clang`
2. On Linux, ensure both `python-clang-X.Y` and `libclang-X.Y-dev` are installed
3. On Windows, verify LLVM is in the system PATH
4. Test import manually: `python -c "from clang.cindex import Index; print('OK')"`

### libclang Shared Library Not Found

If Clang bindings import but fail to initialize:

**Linux:**
```bash
export LD_LIBRARY_PATH=/usr/lib/llvm-5.0/lib:$LD_LIBRARY_PATH
```

**Windows:**
Add the LLVM bin directory (e.g., `C:\Program Files\LLVM\bin`) to the system PATH.

**macOS:**
```bash
export DYLD_LIBRARY_PATH=/usr/local/opt/llvm/lib:$DYLD_LIBRARY_PATH
```

### Version Mismatches

If you encounter AST parsing errors, verify the Clang version compatibility:

```bash
clang --version
python -c "import clang.cindex; print(clang.cindex.conf.lib.clang_getClangVersion())"
```

Both should report compatible versions (>= 3.9).

### IDA Pro Plugin Issues

Ensure IDA Pro's Python environment can access the same dependencies. IDA bundles its own Python interpreter, so you may need to install dependencies in IDA's Python:

```bash
# Linux/macOS
/path/to/ida/python pip install package_name

# Windows
C:\Program Files\IDA Pro X.X\python\python.exe -m pip install package_name
```

**Sources:** [README.md:38](), [srcbindiff.py:113-117]()

## Next Steps

After installing dependencies:

1. **Test Installation:** Run `srcbindiff.py -test` to verify core dependencies
2. **Quick Start:** Follow the Quick Start Tutorial ([2.2](#2.2)) for a complete workflow example
3. **Source Processing:** Learn about the Clang exporter ([4.2](#4.2)) and source code processing pipeline
4. **Binary Analysis:** Configure IDA Pro plugins ([5](#5)) for binary feature extraction

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_ida.py](sourceimp_ida.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This tutorial provides a hands-on walkthrough of the complete Pigaios workflow, from exporting source code features to importing symbols into IDA Pro. By the end of this tutorial, you will have exported features from a C source code project, matched them against a compiled binary, and imported function symbols and type definitions into IDA.

For detailed information about installation requirements and dependencies, see [Installation and Dependencies](#2.1). For architectural details about how the system works internally, see [Architecture Overview](#3).

## Prerequisites

Before starting this tutorial, ensure you have:

- Python CLang bindings installed (version 3.9 or higher)
- IDA Pro with the Pigaios scripts available
- A source code tarball to analyze (this tutorial uses Zlib 1.2.11)
- A compiled binary that uses the same library

**Sources:** [README.md:22-41]()

## Tutorial Overview

The Pigaios workflow consists of two distinct phases:

```mermaid
flowchart LR
    subgraph Phase1["Phase 1: Data Preparation"]
        A["Download<br/>Source Code"]
        B["srcbindiff.py<br/>-create"]
        C["Edit<br/>sbd.project"]
        D["srcbindiff.py<br/>-export"]
        E["source.sqlite<br/>Database"]
        
        F["Binary in<br/>IDA Pro"]
        G["sourcexp_ida.py<br/>Export Plugin"]
        H["binary-src.sqlite<br/>Database"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        
        F --> G
        G --> H
    end
    
    subgraph Phase2["Phase 2: Matching & Import"]
        I["sourceimp_ida.py<br/>Import Plugin"]
        J["CSrcDiffDialog<br/>Configuration"]
        K["CIDABinaryToSourceImporter<br/>Matching Engine"]
        L["CDiffChooser<br/>Interactive UI"]
        M["Import Symbols<br/>to IDA"]
        
        I --> J
        J --> K
        K --> L
        L --> M
    end
    
    E -.->|"Select in dialog"| J
    H -.->|"Attached as main DB"| K
```

**Sources:** [README.md:42-138](), High-level diagrams

## Phase 1: Source Code Export

### Step 1: Create a Project File

Download and extract the Zlib 1.2.11 source code, then navigate to the directory and create a project file:

```bash
$ wget https://zlib.net/zlib-1.2.11.tar.gz
$ tar -xzf zlib-1.2.11.tar.gz
$ cd zlib-1.2.11
$ srcbindiff.py -create
Project file 'sbd.project' created.
```

The `srcbindiff.py -create` command invokes [srcbindiff.py:172-175](), which creates a `sbd.project` configuration file using the `CSBDProject` class defined in [srcbindiff.py:50-105](). This file contains:

- Clang include paths resolved by [srcbindiff.py:54-57]()
- Default CFLAGS and CXXFLAGS
- A list of all discovered source files
- Export configuration parameters

**Sources:** [README.md:44-52](), [srcbindiff.py:50-105]()

### Step 2: Configure the Project

Open the generated `sbd.project` file in a text editor. The file structure follows the ConfigParser format:

```ini
####################################################
# Default Source-Binary-Differ project configuration
####################################################
[GENERAL]
includes = /usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include

[PROJECT]
cflags = -Izlib_dir -Izlib_dir/include
cxxflags = -Izlib_dir -Izlib_dir/include
export-file = zlib-1.2.11.sqlite

[FILES]
examples/gzjoin.c = 1
examples/fitblk.c = 1
# ... more files ...
```

For this tutorial, disable example and test files by either:
- Removing those lines entirely, or
- Setting their value to `0` to disable compilation

The `[FILES]` section controls which files the `CClangExporter` will process. Files with value `1` are enabled, `0` are disabled.

**Sources:** [README.md:54-87](), [srcbindiff.py:88-97]()

### Step 3: Export Source Code Features

Run the export command to parse the source code:

```bash
$ srcbindiff.py -export
Using a total of 8 thread(s)
[+] CC examples/gzjoin.c -I/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include -I. -I./include
[+] CC examples/fitblk.c -I/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include -I. -I./include
# ... compilation output ...
[+] Building definitions...
[i] Creating headers definition file zlib-1.2.11-exported.h...
[+] Building the callgraphs...
[+] Building the constants table...
[+] Creating indexes...
```

The export process is handled by [srcbindiff.py:180-182](), which instantiates the `CSBDExporter` class. Internally, this creates a `CClangExporter` instance [srcbindiff.py:117]() that:

1. Parses each source file using Clang's AST parser
2. Extracts functions, constants, callgraphs, and type definitions
3. Stores features in the SQLite database specified by the `export-file` directive

The resulting database (`zlib-1.2.11.sqlite`) contains tables for functions, callgraph relationships, constants, and definitions.

**Sources:** [README.md:89-117](), [srcbindiff.py:108-132]()

### Step 4: Verify the Export

You can inspect the exported database using SQLite tools:

```bash
$ sqlite3 zlib-1.2.11.sqlite
sqlite> .tables
callgraph    constants    definitions  functions    version
sqlite> SELECT name FROM functions LIMIT 5;
deflateInit_
deflate
deflateEnd
inflateInit_
inflate
```

The database schema is defined by the base exporter classes and populated by the Clang exporter during the AST traversal process.

**Sources:** [README.md:119-131]()

## Phase 2: Binary Analysis and Matching

```mermaid
flowchart TB
    subgraph IDA["IDA Pro Environment"]
        BIN["Binary<br/>Database"]
    end
    
    subgraph Export["Binary Export"]
        EXP["sourcexp_ida.py<br/>File > Produce file > Pigaios"]
        CEXP["CBinaryToSourceExporter<br/>Feature Extraction"]
        BINDB[("binary-src.sqlite<br/>Functions Table<br/>Callgraph Table<br/>Constants Table")]
        
        EXP --> CEXP
        CEXP --> BINDB
    end
    
    subgraph Import["Symbol Import"]
        IMP["sourceimp_ida.py<br/>File > Script file"]
        DLG["CSrcDiffDialog<br/>Select source.sqlite<br/>Set thresholds<br/>Configure decompiler"]
        MATCH["CIDABinaryToSourceImporter<br/>find_initial_rows<br/>find_callgraph_matches<br/>choose_best_matches"]
        UI["CDiffChooser<br/>Interactive Results"]
        APPLY["Import Actions<br/>MakeName()<br/>SetType()<br/>ParseTypes()"]
    end
    
    BIN --> EXP
    BINDB -.->|"Attached in memory"| MATCH
    
    IMP --> DLG
    DLG --> MATCH
    MATCH --> UI
    UI --> APPLY
    APPLY --> BIN
```

### Step 5: Export Binary Features in IDA Pro

Open your target binary in IDA Pro. Run the binary export plugin:

1. In IDA, execute: `File > Script file...` and select `sourcexp_ida.py`
2. Or run directly: `Alt+F7` (Run script) → `sourcexp_ida.py`

The plugin is defined in [sourcexp_ida.py:1-20]() and uses the `CBinaryToSourceExporter` class to extract features from the IDA database. This creates a SQLite database named `<binary-name>-src.sqlite` in the same directory as your IDB file.

The exporter extracts parallel features to those from the source code:
- Function metadata (address, name, basic block count, etc.)
- Control flow structures (conditions, loops, switches)
- Callgraph relationships
- Constants and immediate values

**Sources:** [sourceimp_ida.py:488-500](), [sourcexp_ida.py]()

### Step 6: Launch the Import Plugin

In IDA Pro, run the import plugin:

```python
File > Script file... > sourceimp_ida.py
```

This displays the `CSrcDiffDialog` configuration dialog defined in [sourceimp_ida.py:99-120]():

| Field | Description | Default |
|-------|-------------|---------|
| Database | Path to exported source code SQLite database | (empty) |
| Indent command | Command for indenting code in diffs | `indent -kr -ci2 -cli2 -i2 -l80 -nut` |
| Calculations ratio | Minimum match score for high-confidence matches | `0.0` (auto-calculate) |
| Display ratio | Minimum match score to display in results | `0.0` (auto-calculate) |
| Use decompiler | Enable Hex-Rays decompiler for enhanced matching | Unchecked |
| Python script | Optional project-specific customization hooks | (empty) |

**Dialog Configuration Steps:**

1. Click `Database` browse button and select `zlib-1.2.11.sqlite`
2. Leave thresholds at `0.0` for automatic calculation
3. Enable decompiler if available (provides better matching accuracy but slower)
4. Click OK to start matching

**Sources:** [sourceimp_ida.py:99-120](), [sourceimp_ida.py:618-649]()

### Step 7: Understanding the Matching Process

When you click OK, the `CIDABinaryToSourceImporter` class [sourceimp_ida.py:420-616]() executes the matching pipeline:

```mermaid
flowchart LR
    subgraph Stage1["Stage 1: Initial Matches"]
        SQL1["SQL Query:<br/>Attribute Matching"]
        SQL2["SQL Query:<br/>Rare Constants"]
        SQL3["SQL Query:<br/>Guessed Function Names"]
        SQL4["SQL Query:<br/>Source File Hints"]
    end
    
    subgraph Stage2["Stage 2: Graph Expansion"]
        NEAR["find_nearby_functions<br/>Spatial proximity"]
        CALL["find_callgraph_match<br/>Caller/Callee analysis"]
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        BEST["choose_best_matches<br/>Conflict resolution"]
        FILTER["Filter by min_level<br/>Remove low scores"]
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    
    CMP["compare_functions<br/>Feature comparison<br/>ML scoring<br/>Quick ratio"]
    
    SQL1 -.->|"Uses"| CMP
    SQL2 -.->|"Uses"| CMP
    SQL3 -.->|"Uses"| CMP
    SQL4 -.->|"Uses"| CMP
    NEAR -.->|"Uses"| CMP
    CALL -.->|"Uses"| CMP
```

The matching process is implemented in [sourceimp_ida.py:572-596]() which calls methods from the parent `CBinaryToSourceImporter` class:

1. **Initial Matches** - [sourceimp_ida.py:581]() calls `find_initial_rows()` which executes SQL queries to find high-confidence seed matches
2. **Callgraph Expansion** - [sourceimp_ida.py:582]() calls `find_callgraph_matches()` to expand from seed matches using call relationships
3. **Final Selection** - [sourceimp_ida.py:583]() calls `choose_best_matches(is_final=True)` to resolve conflicts and filter results

**Sources:** [sourceimp_ida.py:572-596](), Architecture Diagrams

### Step 8: Review Results in the Interactive Chooser

After matching completes, the `CDiffChooser` interface displays results [sourceimp_ida.py:262-418]():

| Column | Description |
|--------|-------------|
| Line | Sequential result number |
| Id | Source function database ID |
| Source Function | Function name from source code |
| Local Address | Binary function address in hex |
| Local Name | Current function name in IDA |
| Ratio | Heuristic match score (0.0-1.0) |
| ML | Machine learning probability score |
| AVG | Average of Ratio and ML |
| SR | String ratio (quick ratio of decompiled code) |
| Heuristic | The heuristic that produced this match |

Results are color-coded by match quality - higher scores appear greener, lower scores appear more red/orange. The color calculation is performed in [sourceimp_ida.py:308-321]().

**Sources:** [sourceimp_ida.py:262-289](), [sourceimp_ida.py:308-321]()

### Step 9: Use Interactive Commands

Right-click on any match to access commands defined in [sourceimp_ida.py:296-307]():

**Available Commands:**

| Command | Function | Implementation |
|---------|----------|----------------|
| Diff pseudo-code | Compare decompiled binary against source code | [sourceimp_ida.py:388-417]() |
| Show match reasons | Display why this match was selected | [sourceimp_ida.py:348-352]() |
| Show source code of function | View original C source with syntax highlighting | [sourceimp_ida.py:353-369]() |
| Import all functions | Import all matches plus type definitions | [sourceimp_ida.py:370-377]() |
| Import selected functions | Import only selected matches | [sourceimp_ida.py:378-387]() |

**Example: Diffing Pseudo-code**

The diff command [sourceimp_ida.py:388-417]():
1. Retrieves source code from database [sourceimp_ida.py:395-397]()
2. Decompiles the binary function using `decompile_and_get()` [sourceimp_ida.py:404]()
3. Indents both sides for readability [sourceimp_ida.py:409-412]()
4. Displays side-by-side diff using `CHtmlDiff` [sourceimp_ida.py:413]()

**Sources:** [sourceimp_ida.py:296-417]()

### Step 10: Import Symbols

To import symbols into IDA:

**Import Selected Functions:**
1. Select one or more matches (use Ctrl+Click for multi-select)
2. Right-click → `Import selected functions`
3. Choose whether to import type definitions

**Import All Functions:**
1. Right-click → `Import all functions`
2. Confirm the action

The import process is handled by `import_items()` [sourceimp_ida.py:598-616]():

```mermaid
flowchart LR
    ITEMS["Import Items List<br/>[src_id, src_name, bin_ea]"]
    
    subgraph ImportDefs["Import Type Definitions"]
        DEFS["Parse definitions table<br/>structs, enums, typedefs"]
        PARSE["ParseTypes()<br/>Add to IDA local types"]
    end
    
    subgraph ImportSymbols["Import Function Symbols"]
        NAME["MakeName(ea, name)<br/>Rename function"]
        TYPE["SetType(ea, prototype)<br/>Set function signature"]
    end
    
    ITEMS --> ImportDefs
    ImportDefs --> DEFS
    DEFS --> PARSE
    
    ITEMS --> ImportSymbols
    ImportSymbols --> NAME
    ImportSymbols --> TYPE
```

The import applies changes to IDA using:
- `MakeName()` - Renames functions [sourceimp_ida.py:612]()
- `SetType()` - Sets function prototypes [sourceimp_ida.py:615]()
- `ParseTypes()` - Imports struct/enum definitions [sourceimp_ida.py:606]()

**Sources:** [sourceimp_ida.py:598-616]()

## Verification and Next Steps

After importing, verify the results:

1. **Check Functions Window** (View → Open subviews → Functions)
   - IDA function names should now match source function names
   - Function signatures should include proper types

2. **Check Local Types** (View → Open subviews → Local Types)
   - Structures, enumerations, and typedefs from source should be present

3. **Decompile Functions** (F5)
   - Decompiled code should use imported type names
   - Function calls should reference correct function names

For advanced usage including:
- Machine learning model training to improve accuracy, see [Training Process and Dataset](#7.2)
- Project-specific customization hooks, see [Customization Hooks](#8.4)
- Database schema details, see [Database Schema Reference](#10.3)
- Complete command-line reference, see [Command-Line Reference](#10.2)

**Sources:** [README.md:139-155]()

## Common Issues and Tips

**Partial Source Code**: Pigaios can work with incomplete or non-compilable source code. Compilation errors during export don't prevent feature extraction from successfully parsed files.

**Version Mismatches**: The tool works best when source and binary versions are close. However, even with version differences (e.g., Busybox 1.26.2 binary vs 1.28 source), many matches can still be found.

**Thresholds**: Setting both ratio values to `0.0` enables automatic threshold calculation. For manual control, `0.5-0.6` is typically a good starting point for the calculations ratio.

**Decompiler Usage**: Enabling the decompiler significantly improves match quality but slows down the process. Use it for critical binaries where accuracy is paramount.

**Sources:** [README.md:1-16](), [sourceimp_ida.py:634-646]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [exporters/base_support.py](exporters/base_support.py)
- [sourceimp_core.py](sourceimp_core.py)

</details>



This document describes the high-level architecture of Pigaios, explaining how the major subsystems work together to enable binary-to-source code matching. For detailed information about individual components, see their dedicated pages: [Source Code Processing](#4), [Binary Analysis with IDA Pro](#5), [Matching Engine](#6), and [Machine Learning Enhancement](#7).

## Purpose and Scope

Pigaios operates as a two-phase system that first extracts features from source code and binaries into SQLite databases, then matches these features using a combination of heuristic algorithms and optional machine learning. This document explains:

- The overall system structure and component relationships
- The two-phase workflow: data preparation and matching/import
- How data flows between subsystems
- The database schema that serves as the integration point
- The role of each major component and its key classes

For installation and usage workflows, see [Getting Started](#2). For API-level details, see [API Reference](#10.4).

## System Architecture

Pigaios consists of five major subsystems that communicate through SQLite databases. The following diagram shows the core components with their actual file and class names:

```mermaid
graph TB
    subgraph SourceProcessing["Source Code Processing"]
        SRCBINDIFF["srcbindiff.py<br/>CLI Tool"]
        CLANGEXP["CClangExporter<br/>exporters/clang_exporter.py"]
        CLANGPARSER["CLangParser<br/>exporters/base_support.py"]
        MACROPARSER["CMacroExtractor<br/>exporters/simple_macro_parser.py"]
    end
    
    subgraph BinaryProcessing["Binary Analysis"]
        BINEXP["CBinaryToSourceExporter<br/>sourcexp_ida.py"]
        IDAAPI["IDA Pro API"]
    end
    
    subgraph Storage["SQLite Databases"]
        SRCDB[("source.sqlite<br/>functions, callgraph,<br/>constants, definitions")]
        BINDB[("binary.sqlite<br/>functions, callgraph,<br/>constants")]
    end
    
    subgraph MatchingEngine["Matching Engine"]
        CORE["CBinaryToSourceImporter<br/>sourceimp_core.py"]
        MLMODEL["CPigaiosMultiClassifier<br/>ml/pigaios_ml.py"]
    end
    
    subgraph IDAIntegration["IDA Integration"]
        IDAIMP["CIDABinaryToSourceImporter<br/>sourceimp_ida.py"]
        CHOOSER["CDiffChooser<br/>Interactive UI"]
    end
    
    SRCBINDIFF --> CLANGEXP
    CLANGEXP --> CLANGPARSER
    CLANGEXP --> MACROPARSER
    CLANGPARSER --> SRCDB
    MACROPARSER --> SRCDB
    
    IDAAPI --> BINEXP
    BINEXP --> BINDB
    
    SRCDB --> CORE
    BINDB --> CORE
    MLMODEL -.->|"Optional"| CORE
    
    CORE --> IDAIMP
    IDAIMP --> CHOOSER
    CHOOSER --> IDAAPI
    
    style CORE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SRCDB fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BINDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [sourceimp_core.py:1-928](), [exporters/base_support.py:1-699](), [sourcexp_ida.py](), [ml/pigaios_ml.py]()

## Major Components

### Source Processing Pipeline

The source processing pipeline parses C/C++/Objective-C code using Clang's Python bindings and extracts structural features into a SQLite database.

**Key Components:**

| Component | File/Class | Responsibility |
|-----------|------------|----------------|
| CLI Tool | `srcbindiff.py` | Project creation and export orchestration |
| Base Exporter | `CBaseExporter` in [exporters/base_support.py:211-699]() | Database schema, parallel processing, common infrastructure |
| Clang Exporter | `CClangExporter` in [exporters/clang_exporter.py]() | AST traversal and feature extraction |
| Macro Parser | `CMacroExtractor` in [exporters/simple_macro_parser.py]() | Macro processing and fuzzy hashing |

The pipeline creates a SQLite database with the schema defined in [exporters/base_support.py:250-309](), containing tables for `functions`, `callgraph`, `constants`, and `definitions`.

**Sources:** [exporters/base_support.py:211-699](), [README.md:42-117]()

### Binary Analysis Pipeline

The binary analysis pipeline extracts equivalent features from compiled binaries using IDA Pro's API.

**Key Components:**

| Component | File/Class | Responsibility |
|-----------|------------|----------------|
| Binary Exporter | `CBinaryToSourceExporter` in `sourcexp_ida.py` | Feature extraction from IDA databases |
| IDA API Integration | Various IDA Python APIs | Function analysis, control flow, decompilation |

The exporter creates a database with the same schema as source databases, enabling direct feature comparison. It extracts:
- Function metadata (conditions, loops, switches, calls)
- Callgraph relationships
- Constants and immediate values
- Heuristically guessed function names from strings

**Sources:** [sourcexp_ida.py](), [README.md:133-137]()

### Matching Engine Core

The matching engine is the heart of Pigaios, implemented in the `CBinaryToSourceImporter` class. It compares features from source and binary databases using a progressive refinement strategy.

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        LOADDB["Load Databases<br/>sourceimp_core.py:158-186"]
        INITCACHE["Initialize Caches<br/>compare_ratios, callees_cache, etc."]
        LOADML["Load ML Model<br/>Optional: CPigaiosClassifier"]
    end
    
    subgraph Stage1["Stage 1: Initial Seed Matches"]
        ATTR["Attribute Matching<br/>SQL: conditions, constants, loops<br/>HEUR: ATTRIBUTES_MATCHING"]
        RARE["Rare Constants<br/>SQL: Constants appearing ≤3 times<br/>HEUR: SAME_RARE_CONSTANT"]
        GUESS["Guessed Names<br/>SQL: bin.guessed_name = src.name<br/>HEUR: SAME_GUESSED_FUNCTION"]
        SOURCE["Source Files<br/>SQL: Same basename<br/>HEUR: SAME_SOURCE_FILE"]
    end
    
    subgraph Stage2["Stage 2: Callgraph Expansion"]
        NEARBY["find_nearby_functions<br/>sourceimp_core.py:794-837<br/>HEUR: NEARBY_FUNCTION"]
        CALLGRAPH["find_callgraph_matches<br/>sourceimp_core.py:839-878<br/>HEUR: CALLGRAPH_MATCH"]
        CALLEE["Specific Callee Search<br/>sourceimp_core.py:402-446<br/>HEUR: SPECIFIC_CALLEE_SEARCH"]
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        CHOOSE["choose_best_matches<br/>sourceimp_core.py:879-928<br/>Resolve conflicts"]
        FILTER["Filter by min_level<br/>Remove false positives"]
    end
    
    COMPARE["compare_functions<br/>sourceimp_core.py:266-484<br/>Feature comparison, ML scoring"]
    
    LOADDB --> INITCACHE
    INITCACHE --> LOADML
    LOADML --> Stage1
    
    ATTR --> COMPARE
    RARE --> COMPARE
    GUESS --> COMPARE
    SOURCE --> COMPARE
    
    Stage1 --> Stage2
    Stage2 --> COMPARE
    
    NEARBY --> COMPARE
    CALLGRAPH --> COMPARE
    CALLEE --> COMPARE
    
    Stage2 --> Stage3
    Stage3 --> CHOOSE
    CHOOSE --> FILTER
```

**Heuristic Weights:** The system uses different weight values for each heuristic type, defined in [sourceimp_core.py:98-106]():

```python
HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.0,
  SAME_RARE_CONSTANT      : 1.0,
  SAME_SOURCE_FILE        : 1.0,
  SAME_GUESSED_FUNCTION   : 1.0,
  NEARBY_FUNCTION         : 0.8,
  CALLGRAPH_MATCH         : 0.7,
  SPECIFIC_CALLEE_SEARCH  : 0.7,
}
```

**Sources:** [sourceimp_core.py:157-928](), [sourceimp_core.py:88-106]()

### Machine Learning Enhancement

An optional ML subsystem enhances matching accuracy using an ensemble of four classifiers.

```mermaid
graph LR
    subgraph Ensemble["CPigaiosMultiClassifier"]
        DT["DecisionTreeClassifier"]
        NB["BernoulliNB"]
        GB["GradientBoostingClassifier"]
        RF["RandomForestClassifier"]
    end
    
    FEATURES["Feature Vector<br/>ML_FIELDS_ORDER<br/>31 features"]
    PREDICT["predict_proba<br/>Returns probability"]
    SCORE["Adjust match score<br/>sourceimp_core.py:470-474"]
    
    FEATURES --> DT
    FEATURES --> NB
    FEATURES --> GB
    FEATURES --> RF
    
    DT --> PREDICT
    NB --> PREDICT
    GB --> PREDICT
    RF --> PREDICT
    
    PREDICT --> SCORE
```

The ML model is loaded on-demand in [sourceimp_core.py:283-286]() and uses the feature fields defined in [sourceimp_core.py:77-86]().

**Sources:** [sourceimp_core.py:280-288](), [sourceimp_core.py:77-86](), [ml/pigaios_ml.py]()

### IDA Pro Integration

The IDA integration provides an interactive interface for viewing matches and importing symbols.

**Key Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `CIDABinaryToSourceImporter` | `sourceimp_ida.py` | Extends `CBinaryToSourceImporter` with IDA-specific functionality |
| `CDiffChooser` | `sourceimp_ida.py` | Interactive chooser UI for browsing matches |
| `PigaiosHooks` | `hooks/example1.py` | Optional project-specific customization |

**Sources:** [sourceimp_ida.py](), [README.md:133-137]()

## Two-Phase Workflow

Pigaios operates in two distinct phases that can be executed separately:

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff as srcbindiff.py
    participant Clang as Clang Parser
    participant SrcDB as source.sqlite
    participant IDA as IDA Pro
    participant BinExp as sourcexp_ida.py
    participant BinDB as binary.sqlite
    participant Matcher as sourceimp_ida.py
    participant UI as CDiffChooser
    
    Note over User,SrcDB: Phase 1: Data Preparation
    User->>srcbindiff: -create (create project)
    srcbindiff-->>User: sbd.project
    User->>User: Edit sbd.project
    User->>srcbindiff: -export
    srcbindiff->>Clang: Parse source files
    Clang->>SrcDB: Store features
    
    User->>IDA: Open binary
    User->>BinExp: Run export plugin
    BinExp->>IDA: Extract features
    BinExp->>BinDB: Store features
    
    Note over User,UI: Phase 2: Matching and Import
    User->>Matcher: Load plugin in IDA
    Matcher->>User: Configuration dialog
    User->>Matcher: Select source.sqlite
    Matcher->>SrcDB: Attach database
    Matcher->>BinDB: Query binary features
    Matcher->>Matcher: find_initial_rows
    Matcher->>Matcher: find_callgraph_matches
    Matcher->>Matcher: choose_best_matches
    Matcher->>UI: Display results
    UI->>User: Interactive chooser
    User->>UI: Select matches to import
    UI->>IDA: MakeName, SetType, ParseTypes
```

**Phase 1** can be performed offline without access to binaries. **Phase 2** requires IDA Pro and the binary being analyzed.

**Sources:** [README.md:42-137](), [sourceimp_core.py:493-624]()

## Database Schema

The SQLite database schema serves as the integration point between all components. Both source and binary databases use identical schemas, enabling direct feature comparison.

### Core Tables

```mermaid
erDiagram
    functions {
        integer id PK
        text ea
        text name
        text prototype
        integer conditions
        text conditions_json
        integer constants
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        text source
        integer recursive
        integer globals
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    definitions {
        integer id PK
        text type
        text name
        text source
    }
    
    functions ||--o{ callgraph : "caller"
    functions ||--o{ callgraph : "callee"
    functions ||--o{ constants : "has"
```

**Table Purposes:**

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `functions` | Stores all extracted function features | `name`, `conditions`, `constants_json`, `loops`, `switchs`, `callees_json` |
| `callgraph` | Stores caller-callee relationships | `caller`, `callee` (both reference `functions.id`) |
| `constants` | Denormalized constants for efficient searching | `func_id`, `constant` |
| `definitions` | Type definitions (structs, enums, typedefs) | `type`, `name`, `source` |

The schema is defined in [exporters/base_support.py:250-309](). The `COMPARE_FIELDS` constant in [sourceimp_core.py:73-75]() lists which fields are used for feature comparison.

**Sources:** [exporters/base_support.py:250-309](), [sourceimp_core.py:73-75]()

## Feature Comparison Fields

The matching engine compares functions using a specific set of fields defined in `COMPARE_FIELDS`:

```mermaid
graph LR
    subgraph NumericFields["Numeric Fields (Integer Comparison)"]
        COND["conditions<br/>Number of conditional statements"]
        LOOPS["loops<br/>Number of loop structures"]
        SWITCHS["switchs<br/>Number of switch statements"]
        CALLS["calls<br/>Number of function calls"]
        EXTERN["externals<br/>Number of external references"]
        RECUR["recursive<br/>Boolean: is recursive"]
        GLOB["globals<br/>Number of global variables"]
    end
    
    subgraph StringFields["String Fields (Exact Match)"]
        NAME["name<br/>Function name"]
    end
    
    subgraph JSONFields["JSON Fields (Set Comparison)"]
        CONSTJ["constants_json<br/>Array of constants"]
        SWITCHJ["switchs_json<br/>Switch case values"]
        CALLEEJ["callees_json<br/>Array of called functions"]
    end
    
    SCORE["compare_functions<br/>sourceimp_core.py:266-484<br/>Computes weighted score"]
    
    NumericFields --> SCORE
    StringFields --> SCORE
    JSONFields --> SCORE
```

For JSON fields, the comparison logic in [sourceimp_core.py:356-446]() computes set intersections and differences to determine similarity. Numeric fields use proportional scoring in [sourceimp_core.py:334-349]().

**Sources:** [sourceimp_core.py:73-75](), [sourceimp_core.py:266-484]()

## Component Communication

Components communicate through well-defined interfaces:

```mermaid
graph TB
    subgraph APIs["Public APIs"]
        BASEEXP["CBaseExporter API<br/>create_schema, export_one, final_steps"]
        COREAPI["CBinaryToSourceImporter API<br/>find_initial_rows, find_callgraph_matches"]
        MLAPI["CPigaiosMultiClassifier API<br/>load_model, predict_proba"]
    end
    
    subgraph DataFlow["Data Flow"]
        CONFIG["sbd.project<br/>ConfigParser format"]
        SQLITE["SQLite databases<br/>Shared schema"]
        CACHE["In-memory caches<br/>source_names_cache, callees_cache"]
    end
    
    SRCBINDIFF["srcbindiff.py"] --> CONFIG
    CONFIG --> BASEEXP
    BASEEXP --> SQLITE
    
    SQLITE --> COREAPI
    COREAPI --> CACHE
    
    MLAPI -.->|"Optional"| COREAPI
```

**Configuration:** The `sbd.project` file uses ConfigParser format, documented in [Configuration File Format](#10.1).

**Caching:** The matching engine maintains multiple caches defined in [sourceimp_core.py:174-180]() to avoid redundant database queries:
- `source_names_cache`: Maps source function IDs to names
- `source_callees_cache`, `binary_callees_cache`: Cache callgraph queries
- `compare_ratios`: Memoizes comparison results

**Sources:** [sourceimp_core.py:174-186](), [exporters/base_support.py:212-220]()

## Extension Points

Pigaios provides several extension mechanisms:

| Extension Point | Location | Purpose |
|----------------|----------|---------|
| `PigaiosHooks` class | `hooks/example1.py` | Project-specific customization of export/import |
| Heuristic weights | [sourceimp_core.py:98-116]() | Adjust scoring for different heuristics |
| ML model | `ml/clf.pkl` | Replace or retrain the classifier |
| Database schema | [exporters/base_support.py:250-309]() | Extend with custom tables (requires code changes) |

The hooks system is documented in [Customization Hooks](#8.4).

**Sources:** [sourceimp_core.py:98-116](), [hooks/example1.py](), [exporters/base_support.py:250-309]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)
- [sourceimp_core.py](sourceimp_core.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This page describes the major subsystems within Pigaios, explaining their purpose, core classes, and how they interact. Each component is presented with its primary responsibilities and key code entities.

For detailed information about the data flow and workflow phases, see [Data Flow and Pipeline](#3.2). For database structure details, see [Database Schema](#3.3).

---

## Overview of Major Subsystems

Pigaios consists of five primary subsystems that work together to enable binary-to-source code matching:

| Subsystem | Primary Class | Location | Purpose |
|-----------|--------------|----------|---------|
| Source Processing | `CClangExporter` | `exporters/clang_exporter.py` | Parse C/C++ source code using Clang AST |
| Binary Analysis | `CBinaryToSourceExporter` | `sourcexp_ida.py` | Extract features from IDA Pro databases |
| Matching Engine | `CBinaryToSourceImporter` | `sourceimp_core.py` | Compare source and binary features |
| ML Enhancement | `CPigaiosMultiClassifier` | `ml/pigaios_ml.py` | Improve match accuracy using ML |
| IDA Integration | `CIDABinaryToSourceImporter` | `sourceimp_ida.py` | Import symbols into IDA Pro |

**Component Relationships with Code Entities:**

```mermaid
graph TB
    subgraph SourceProcessing["Source Processing Layer"]
        srcbindiff["srcbindiff.py<br/>CLI Tool"]
        CBaseExporter["CBaseExporter<br/>base_support.py"]
        CClangExporter["CClangExporter<br/>clang_exporter.py"]
        CLangParser["CLangParser<br/>Uses clang.cindex"]
    end
    
    subgraph BinaryProcessing["Binary Processing Layer"]
        sourcexp["sourcexp_ida.py<br/>IDA Plugin"]
        CBinaryToSourceExporter["CBinaryToSourceExporter<br/>Class in sourcexp_ida.py"]
    end
    
    subgraph MatchingCore["Core Matching Engine"]
        CBinaryToSourceImporter["CBinaryToSourceImporter<br/>sourceimp_core.py"]
        compare_functions["compare_functions()<br/>method"]
        find_initial_rows["find_initial_rows()<br/>method"]
        find_callgraph_matches["find_callgraph_matches()<br/>method"]
    end
    
    subgraph MLSystem["Machine Learning System"]
        CPigaiosClassifier["CPigaiosClassifier<br/>pigaios_ml.py"]
        CPigaiosMultiClassifier["CPigaiosMultiClassifier<br/>pigaios_ml.py"]
        clf_pkl["clf.pkl<br/>Trained Model"]
    end
    
    subgraph Databases["SQLite Databases"]
        source_sqlite["source.sqlite<br/>functions, callgraph,<br/>constants, definitions"]
        binary_sqlite["binary.sqlite<br/>functions, callgraph,<br/>constants, source_files"]
    end
    
    srcbindiff --> CBaseExporter
    CBaseExporter --> CClangExporter
    CClangExporter --> CLangParser
    CLangParser --> source_sqlite
    
    sourcexp --> CBinaryToSourceExporter
    CBinaryToSourceExporter --> binary_sqlite
    
    source_sqlite --> CBinaryToSourceImporter
    binary_sqlite --> CBinaryToSourceImporter
    
    CBinaryToSourceImporter --> find_initial_rows
    CBinaryToSourceImporter --> find_callgraph_matches
    CBinaryToSourceImporter --> compare_functions
    
    compare_functions --> CPigaiosClassifier
    CPigaiosClassifier --> clf_pkl
    CPigaiosMultiClassifier --> clf_pkl
```

**Sources:** [sourceimp_core.py:157-928](), [exporters/base_support.py:211-699](), [sourcexp_ida.py:317-698](), [ml/pigaios_ml.py:111-160]()

---

## Source Code Processing Subsystem

The source processing subsystem parses C/C++ source files and extracts features into a SQLite database. This is a completely offline process independent of binary analysis.

### Core Classes and Hierarchy

```mermaid
graph TB
    CBaseExporter["CBaseExporter<br/>base_support.py:211-699"]
    CClangExporter["CClangExporter<br/>Inherits from CBaseExporter"]
    CClangVisitor["CClangVisitor<br/>AST Traversal Visitor"]
    CMacroExtractor["CMacroExtractor<br/>simple_macro_parser.py"]
    CKoretFuzzyHashing["CKoretFuzzyHashing<br/>kfuzzy.py"]
    
    CBaseExporter -->|"extends"| CClangExporter
    CClangExporter -->|"uses"| CClangVisitor
    CClangExporter -->|"uses"| CMacroExtractor
    CMacroExtractor -->|"uses"| CKoretFuzzyHashing
    
    CBaseExporter -->|"creates"| DBSchema["Database Schema<br/>functions table<br/>callgraph table<br/>constants table<br/>definitions table"]
    
    CBaseExporter -->|"provides"| Methods["Key Methods:<br/>create_schema()<br/>export()<br/>export_parallel()<br/>build_callgraphs()<br/>build_inlines()"]
```

### Key Responsibilities

The `CBaseExporter` class [exporters/base_support.py:211-699]() provides the foundational infrastructure:

- **Database Management**: Creates SQLite schema with tables `functions`, `callgraph`, `constants`, and `definitions` [exporters/base_support.py:234-310]()
- **Parallel Processing**: Supports multi-threaded export using `Pool` from multiprocessing [exporters/base_support.py:338-398]()
- **Callgraph Construction**: Builds the `callgraph` table by resolving function calls [exporters/base_support.py:401-431]()
- **Inline Function Expansion**: Creates synthetic function variants with inlined callees [exporters/base_support.py:523-581]()

### Database Tables Created

The source processing subsystem populates four core tables:

| Table | Key Columns | Purpose |
|-------|------------|---------|
| `functions` | `id`, `name`, `conditions`, `constants_json`, `loops`, `switchs`, `calls`, `source` | Stores function metadata and feature vectors |
| `callgraph` | `caller`, `callee` | Records function call relationships |
| `constants` | `func_id`, `constant` | Indexes string constants for fast lookup |
| `definitions` | `type`, `name`, `source` | Stores struct, enum, typedef definitions |

**Sources:** [exporters/base_support.py:211-310](), [exporters/base_support.py:338-660]()

---

## Binary Analysis Subsystem

The binary analysis subsystem extracts equivalent features from compiled binaries using IDA Pro's API.

### Core Architecture

```mermaid
graph TB
    CBinaryToSourceExporter["CBinaryToSourceExporter<br/>sourcexp_ida.py:317"]
    
    IDA_API["IDA Pro API:<br/>get_func()<br/>FlowChart()<br/>decode_insn()<br/>DataRefsFrom()"]
    
    Tarjan["strongly_connected_components()<br/>others/tarjan_sort.py"]
    
    StringAnalysis["String Analysis:<br/>get_source_strings()<br/>guess_function_names()"]
    
    CBinaryToSourceExporter -->|"calls"| IDA_API
    CBinaryToSourceExporter -->|"uses"| Tarjan
    CBinaryToSourceExporter -->|"uses"| StringAnalysis
    
    CBinaryToSourceExporter -->|"creates"| BinDB["Binary SQLite DB<br/>functions table<br/>callgraph table<br/>constants table<br/>source_files table"]
    
    do_export["do_export(f)<br/>Main export method"]
    parse_operands["parse_operands()<br/>Extract constants"]
    parse_switches["parse_switches()<br/>Extract switch data"]
    
    CBinaryToSourceExporter -->|"method"| do_export
    do_export -->|"calls"| parse_operands
    do_export -->|"calls"| parse_switches
```

### Feature Extraction Process

The `do_export()` method [sourcexp_ida.py:494-649]() extracts the following features from each function:

**Control Flow Features:**
- `conditions`: Count of conditional branches using `is_conditional_branch_or_jump()` [sourcexp_ida.py:557-559]()
- `loops`: Strongly connected components detected via Tarjan's algorithm [sourcexp_ida.py:589-601]()
- `switchs`: Switch statement cases extracted via `parse_switches()` [sourcexp_ida.py:467-492]()

**Data Flow Features:**
- `constants`: Immediate values and string constants via `parse_operands()` [sourcexp_ida.py:431-465]()
- `externals`: External function references and global variables [sourcexp_ida.py:444-457]()
- `calls`: Function calls tracked via `CodeRefsFrom()` [sourcexp_ida.py:571-586]()

**Heuristic Features:**
- `guessed_name`: Best candidate function name from string analysis [sourcexp_ida.py:690-697]()
- `all_guessed_names`: All candidate names as JSON array [sourcexp_ida.py:690-697]()

### Source File Discovery

The binary exporter includes sophisticated heuristics to identify source files:

```mermaid
graph LR
    Strings["String Literals<br/>in Binary"]
    
    SOURCE_FILES_REGEXP["Regex Pattern:<br/>SOURCE_FILES_REGEXP"]
    
    get_source_strings["get_source_strings()<br/>sourcexp_ida.py:164-192"]
    
    source_files_table["source_files table<br/>full_path, basename, ea"]
    
    FUNCTION_NAMES_REGEXP["Regex Pattern:<br/>FUNCTION_NAMES_REGEXP"]
    
    guess_function_names["guess_function_names()<br/>sourcexp_ida.py:202-247"]
    
    Strings --> get_source_strings
    get_source_strings --> SOURCE_FILES_REGEXP
    SOURCE_FILES_REGEXP --> source_files_table
    
    Strings --> guess_function_names
    guess_function_names --> FUNCTION_NAMES_REGEXP
    FUNCTION_NAMES_REGEXP --> guessed_names["guessed_name field<br/>in functions table"]
```

The regex `SOURCE_FILES_REGEXP` [sourcexp_ida.py:118]() matches common source file patterns like `path/to/file.c:123`. The function `guess_function_names()` [sourcexp_ida.py:202-247]() identifies potential function names in string literals and assigns them to functions based on reference rarity.

**Sources:** [sourcexp_ida.py:317-698](), [sourcexp_ida.py:164-247](), [others/tarjan_sort.py]()

---

## Core Matching Engine

The matching engine is the heart of Pigaios, implemented in the `CBinaryToSourceImporter` class [sourceimp_core.py:157-928](). It performs a three-stage progressive matching algorithm.

### Class Structure and State

```mermaid
graph TB
    CBinaryToSourceImporter["CBinaryToSourceImporter<br/>sourceimp_core.py:157"]
    
    subgraph Configuration["Configuration State"]
        min_level["min_level<br/>Minimum score threshold"]
        min_display_level["min_display_level<br/>UI display threshold"]
        max_cartesian_product["max_cartesian_product<br/>Default: 10000"]
    end
    
    subgraph Caches["Internal Caches"]
        source_names_cache["source_names_cache"]
        source_callees_cache["source_callees_cache"]
        binary_callees_cache["binary_callees_cache"]
        source_callers_cache["source_callers_cache"]
        binary_callers_cache["binary_callers_cache"]
        compare_ratios["compare_ratios<br/>Memoization cache"]
    end
    
    subgraph Results["Match Results"]
        best_matches["best_matches<br/>Dict: src_id -> tuple"]
        dubious_matches["dubious_matches<br/>Debug data"]
    end
    
    subgraph MLIntegration["ML Integration"]
        ml_classifier["ml_classifier<br/>CPigaiosClassifier instance"]
        ml_model["ml_model<br/>Loaded from clf.pkl"]
    end
    
    CBinaryToSourceImporter --> Configuration
    CBinaryToSourceImporter --> Caches
    CBinaryToSourceImporter --> Results
    CBinaryToSourceImporter --> MLIntegration
```

### Three-Stage Matching Pipeline

**Stage 1: Initial SQL-Based Matches**

The `find_initial_rows()` method [sourceimp_core.py:493-624]() executes multiple SQL queries with different heuristics:

| Heuristic | SQL Query Target | Constant |
|-----------|------------------|----------|
| `ATTRIBUTES_MATCHING` | Functions with matching conditions, constants, loops | `0` |
| `SAME_RARE_CONSTANT` | Functions sharing rare constants (≤3 occurrences) | `1` |
| `SAME_GUESSED_FUNCTION` | Binary `guessed_name` matches source `name` | `6` |
| `SAME_SOURCE_FILE` | Functions in same source file (from debug info) | `5` |

```mermaid
graph TB
    find_initial_rows["find_initial_rows()<br/>sourceimp_core.py:493-624"]
    
    SQL1["SQL Query 1:<br/>Attributes Matching<br/>conditions, constants,<br/>loops match"]
    
    SQL2["SQL Query 2:<br/>Rare Constants<br/>≤3 occurrences"]
    
    SQL3["SQL Query 3:<br/>Guessed Names<br/>guessed_name = name"]
    
    SQL4["SQL Query 4:<br/>Source Files<br/>same basename"]
    
    compare_functions["compare_functions()<br/>Detailed scoring"]
    
    add_match["add_match()<br/>Store if score ≥ min_level"]
    
    find_initial_rows --> SQL1
    find_initial_rows --> SQL2
    find_initial_rows --> SQL3
    find_initial_rows --> SQL4
    
    SQL1 --> compare_functions
    SQL2 --> compare_functions
    SQL3 --> compare_functions
    SQL4 --> compare_functions
    
    compare_functions --> add_match
```

**Stage 2: Callgraph Expansion**

The `find_callgraph_matches()` method [sourceimp_core.py:839-877]() iteratively expands matches:

```mermaid
graph TB
    find_callgraph_matches["find_callgraph_matches()<br/>sourceimp_core.py:839-877"]
    
    Iterate["Iterate over<br/>best_matches"]
    
    find_nearby["find_nearby_functions()<br/>Check adjacent function IDs<br/>NEARBY_FUNCTION = 2"]
    
    find_callee["find_one_callgraph_match()<br/>call_type='callee'<br/>CALLGRAPH_MATCH = 3"]
    
    find_caller["find_one_callgraph_match()<br/>call_type='caller'<br/>CALLGRAPH_MATCH = 3"]
    
    choose_best["choose_best_matches()<br/>Resolve conflicts"]
    
    Converged{"Converged?<br/>No new matches"}
    
    find_callgraph_matches --> Iterate
    Iterate --> find_nearby
    Iterate --> find_callee
    Iterate --> find_caller
    
    find_nearby --> choose_best
    find_callee --> choose_best
    find_caller --> choose_best
    
    choose_best --> Converged
    Converged -->|No| Iterate
    Converged -->|Yes| Done["Complete"]
```

**Stage 3: Conflict Resolution**

The `choose_best_matches()` method [sourceimp_core.py:879-927]() ensures one-to-one mappings:
- Removes matches below `min_display_level` threshold
- Filters false positives via `seems_false_positive()` [sourceimp_core.py:130-136]()
- Resolves conflicts where multiple source functions match one binary address
- Resolves conflicts where one source function matches multiple binary addresses

**Sources:** [sourceimp_core.py:157-928](), [sourceimp_core.py:493-624](), [sourceimp_core.py:839-877]()

---

## Comparison Scoring System

The `compare_functions()` method [sourceimp_core.py:266-484]() is the core scoring algorithm that computes similarity between function pairs.

### Feature Comparison Fields

```mermaid
graph LR
    COMPARE_FIELDS["COMPARE_FIELDS<br/>sourceimp_core.py:73-75"]
    
    Integer["Integer Fields:<br/>conditions, loops,<br/>switchs, calls,<br/>externals, recursive,<br/>globals"]
    
    JSON["JSON Fields:<br/>constants_json,<br/>switchs_json,<br/>callees_json"]
    
    String["String Fields:<br/>name"]
    
    COMPARE_FIELDS --> Integer
    COMPARE_FIELDS --> JSON
    COMPARE_FIELDS --> String
    
    Integer -->|"Exact match: +1.1<br/>Partial: min/max ratio"| Score
    JSON -->|"Set intersection<br/>per_match_score - per_miss_score"| Score
    String -->|"Name matching:<br/>+4 to +5"| Score
    
    Score["Final Score<br/>Weighted by HEURISTICS"]
```

### Scoring Components

The final score is computed from multiple components:

**1. Field Matching** [sourceimp_core.py:304-401]():
- **Name match**: Exact name +5×`len(fields)`, guessed name +4×`len(fields)` [sourceimp_core.py:311-333]()
- **Integer fields**: Exact match +1.1, similar values weighted by ratio [sourceimp_core.py:334-349]()
- **JSON fields**: Set intersection scoring with configurable penalties [sourceimp_core.py:356-401]()

**2. Heuristic Weight** [sourceimp_core.py:461]():
```python
score *= HEURISTICS[heuristic]
```

The `HEURISTICS` dictionary [sourceimp_core.py:98-106]() weights scores based on discovery method:
- `ATTRIBUTES_MATCHING`: 1.0 (full weight)
- `SAME_RARE_CONSTANT`: 1.0
- `SAME_SOURCE_FILE`: 1.0
- `NEARBY_FUNCTION`: 0.8
- `CALLGRAPH_MATCH`: 0.7

**3. ML Enhancement** [sourceimp_core.py:279-288](), [sourceimp_core.py:471-474]():
```python
if has_ml:
    ml = self.ml_model.predict_proba(np.array(line).reshape(1, -1))
if ml > score and score < self.min_display_level:
    score += ml / ML_HEURISTICS[heuristic]
```

**4. Decompiler Quick Ratio** [sourceimp_core.py:463-478]():
If the Hex-Rays decompiler is available, pseudo-code similarity is computed using `quick_ratio()` [sourceimp_core.py:119-127](), which uses `difflib.SequenceMatcher`.

**Sources:** [sourceimp_core.py:266-484](), [sourceimp_core.py:73-106](), [sourceimp_core.py:119-127]()

---

## Machine Learning Enhancement

The ML subsystem provides optional accuracy improvement through ensemble classification.

### Multi-Classifier Architecture

```mermaid
graph TB
    CPigaiosMultiClassifier["CPigaiosMultiClassifier<br/>pigaios_ml.py:111-160"]
    
    subgraph Ensemble["Ensemble Classifiers"]
        DT["DecisionTreeClassifier"]
        BNB["BernoulliNB"]
        GBC["GradientBoostingClassifier"]
        RFC["RandomForestClassifier"]
    end
    
    ML_CLASSIFIERS["ML_CLASSIFIERS list<br/>pigaios_ml.py:68-70"]
    
    fit["fit(X, y)<br/>Parallel training"]
    
    predict_proba["predict_proba(input_val)<br/>Average predictions"]
    
    CPigaiosMultiClassifier -->|"contains"| Ensemble
    ML_CLASSIFIERS -->|"defines"| Ensemble
    
    CPigaiosMultiClassifier -->|"method"| fit
    CPigaiosMultiClassifier -->|"method"| predict_proba
    
    fit -->|"trains"| DT
    fit -->|"trains"| BNB
    fit -->|"trains"| GBC
    fit -->|"trains"| RFC
    
    DT --> predict_proba
    BNB --> predict_proba
    GBC --> predict_proba
    RFC --> predict_proba
    
    predict_proba --> average["Weighted Average<br/>sum(predictions) / len(clfs)"]
```

### Feature Vector Generation

The `get_compare_functions_data()` method [sourceimp_core.py:190-264]() generates feature vectors for ML training:

**Feature Vector Fields** (defined in `ML_FIELDS_ORDER` [sourceimp_core.py:77-86]()):
- Binary function metrics: `bin_calls`, `bin_conditions`, `bin_loops`, etc.
- Source function metrics: `src_calls`, `src_conditions`, `src_loops`, etc.
- Difference metrics: `calls_diff`, `conditions_diff`, `loops_diff`, etc.
- JSON field comparisons: `constants_json_matched`, `constants_json_non_matched`, etc.
- Name-based features: `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses`
- Heuristic identifier: `heuristic` (integer 0-6)

### Training and Inference

**Training Phase** (offline):
```mermaid
graph LR
    dataset_csv["dataset.csv<br/>Training data"]
    
    CPigaiosClassifier["CPigaiosClassifier<br/>pigaios_ml.py:162-245"]
    
    load_data["load_data()<br/>Load CSV"]
    
    train["train()<br/>Fit model"]
    
    clf_pkl["clf.pkl<br/>Serialized model"]
    
    dataset_csv --> load_data
    load_data --> train
    train --> clf_pkl
```

**Inference Phase** (runtime):
The model is loaded in `compare_functions()` [sourceimp_core.py:283-285]():
```python
if self.ml_model is None:
    self.ml_classifier = CPigaiosClassifier()
    self.ml_model = self.ml_classifier.load_model()
```

**Sources:** [ml/pigaios_ml.py:111-160](), [ml/pigaios_ml.py:162-245](), [sourceimp_core.py:190-288]()

---

## Database Integration

Both subsystems write to parallel SQLite database schemas with identical structures.

### Schema Comparison

```mermaid
graph TB
    subgraph SourceDB["source.sqlite<br/>Attached as 'src'"]
        src_functions["src.functions table"]
        src_callgraph["src.callgraph table"]
        src_constants["src.constants table"]
        src_definitions["src.definitions table"]
    end
    
    subgraph BinaryDB["binary.sqlite<br/>Attached as 'main'"]
        bin_functions["main.functions table"]
        bin_callgraph["main.callgraph table"]
        bin_constants["main.constants table"]
        bin_source_files["main.source_files table"]
    end
    
    subgraph Matcher["CBinaryToSourceImporter"]
        ATTACH["ATTACH DATABASE<br/>source.sqlite as 'src'"]
        JOIN_QUERIES["Cross-database<br/>JOIN queries"]
    end
    
    BinaryDB --> ATTACH
    ATTACH --> SourceDB
    SourceDB --> JOIN_QUERIES
    BinaryDB --> JOIN_QUERIES
```

### Key Schema Differences

| Feature | Source DB | Binary DB |
|---------|-----------|-----------|
| `functions.ea` | Integer sequence | Actual address (hex string) |
| `functions.source` | Full function source code | Not present |
| `definitions` table | Struct/enum definitions | Not present |
| `source_files` table | Not present | Source file references |
| `guessed_name` field | Not present | Heuristically guessed name |

The matching engine attaches the source database and performs cross-database queries like:
```sql
select bin.ea, src.name, src.id, bin.id
  from functions bin,
       src.functions src
 where bin.conditions between src.conditions and src.conditions + 3
   and bin.constants_json = src.constants_json
```

**Sources:** [sourceimp_core.py:158-166](), [exporters/base_support.py:234-310](), [sourcexp_ida.py:374-428]()

---

## Hooks and Customization

Pigaios provides a hooks system for project-specific customization.

### Hook Points

```mermaid
graph TB
    PigaiosHooks["PigaiosHooks class<br/>Project-specific script"]
    
    get_export_range["get_export_range()<br/>Define EA range"]
    
    before_export_function["before_export_function()<br/>Filter functions"]
    
    after_export_function["after_export_function()<br/>Modify features"]
    
    CBinaryToSourceExporter["CBinaryToSourceExporter<br/>sourcexp_ida.py:318"]
    
    PigaiosHooks --> get_export_range
    PigaiosHooks --> before_export_function
    PigaiosHooks --> after_export_function
    
    CBinaryToSourceExporter -->|"calls"| get_export_range
    CBinaryToSourceExporter -->|"calls"| before_export_function
    CBinaryToSourceExporter -->|"calls"| after_export_function
    
    get_export_range -->|"returns"| range["start_ea, end_ea"]
    before_export_function -->|"returns"| continue["True/False"]
    after_export_function -->|"returns"| modified["Modified dict"]
```

The exporter loads hooks from a Python script [sourcexp_ida.py:330-356]():
```python
module = imp.load_source("pigaios_hooks", self.project_script)
hook_class = module.HOOKS["PigaiosHooks"]
self.hooks = hook_class(self)
```

Hook methods are invoked at key points:
- `get_export_range()`: Called to determine the address range [sourcexp_ida.py:712-713]()
- `before_export_function()`: Called before exporting each function [sourcexp_ida.py:505-508]()
- `after_export_function()`: Called to modify extracted features [sourcexp_ida.py:624-627]()

**Sources:** [sourcexp_ida.py:318-356](), [sourcexp_ida.py:505-508](), [sourcexp_ida.py:624-627]()

---

# Page: Data Flow and Pipeline

# Data Flow and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_core.py](sourceimp_core.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This document describes the data flow and pipeline architecture of Pigaios, explaining how data moves through the system from source code and binaries to matched symbols in IDA Pro. This page focuses on the overall workflow and data transformations, while specific implementation details of individual components are covered in their respective sections (see [Source Code Processing](#4), [Binary Analysis with IDA Pro](#5), and [Matching Engine](#6)).

## Overview of the Two-Phase Workflow

Pigaios operates in two distinct phases, each with its own data pipeline:

**Phase 1 - Data Preparation**: Extract features from source code and binaries into SQLite databases. These operations are independent and can be performed separately.

**Phase 2 - Matching and Import**: Compare features between databases to identify function matches, then import symbols back into IDA Pro.

The separation between phases allows offline source code analysis independent of binary analysis, enabling flexibility in when and where each step is performed.

```mermaid
graph LR
    subgraph "Phase 1: Data Preparation"
        SRC["Source Code<br/>Files"]
        SRCPROC["srcbindiff.py<br/>-create / -export"]
        SRCDB[("source.sqlite<br/>Database")]
        
        BIN["IDA Database<br/>.idb / .i64"]
        BINPROC["sourcexp_ida.py<br/>Export Plugin"]
        BINDB[("binary.sqlite<br/>Database")]
        
        SRC --> SRCPROC
        SRCPROC --> SRCDB
        
        BIN --> BINPROC
        BINPROC --> BINDB
    end
    
    subgraph "Phase 2: Matching & Import"
        MATCH["sourceimp_ida.py<br/>Import Plugin"]
        RESULTS["CDiffChooser<br/>Interactive UI"]
        IDA["IDA Pro<br/>Updated Database"]
        
        SRCDB -.->|"User selects"| MATCH
        BINDB -.->|"Attached"| MATCH
        MATCH --> RESULTS
        RESULTS --> IDA
    end
```

**Sources:** [README.md:5-12](), [srcbindiff.py:1-205](), [sourceimp_core.py:157-167]()

## Phase 1: Data Preparation Pipeline

### Source Code Processing Flow

The source code processing pipeline transforms C/C++/Objective-C source files into structured feature data stored in a SQLite database.

```mermaid
flowchart TD
    START["Source Code<br/>Directory"]
    
    CREATE["srcbindiff.py -create<br/>CSBDProject.create_project"]
    PROJECT["sbd.project<br/>Configuration File"]
    
    EXPORT["srcbindiff.py -export<br/>CSBDExporter.export"]
    CLANG["CClangExporter<br/>exporters/clang_exporter.py"]
    
    subgraph "Per-File Processing"
        PARSE["CClangVisitor<br/>Parse AST"]
        EXTRACT["Extract Features:<br/>- Functions<br/>- Constants<br/>- Callgraph<br/>- Definitions"]
    end
    
    BUILD["Build Tables:<br/>- functions<br/>- callgraph<br/>- constants<br/>- definitions"]
    
    DB[("source.sqlite<br/>SQLite Database")]
    
    START --> CREATE
    CREATE --> PROJECT
    PROJECT --> EXPORT
    EXPORT --> CLANG
    CLANG --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> BUILD
    BUILD --> DB
```

**Workflow Steps:**

1. **Project Creation** [srcbindiff.py:59-105](): The `CSBDProject.create_project` method scans the source directory, discovers C/C++ files, and generates a `sbd.project` configuration file containing:
   - Compiler flags (`cflags`, `cxxflags`)
   - Include paths (`includes`)
   - List of source files to process
   - Export database filename

2. **Parallel Export** [srcbindiff.py:108-132](): The `CSBDExporter.export` method invokes `CClangExporter`, which processes files in parallel (configurable via `--no-parallel`).

3. **AST Parsing**: Each source file is parsed using Clang Python bindings to generate an Abstract Syntax Tree.

4. **Feature Extraction**: The exporter extracts:
   - Function metadata (name, prototype, conditions, loops, switches)
   - Constants and literals
   - Callgraph relationships
   - Type definitions (structs, enums, typedefs)

5. **Database Population**: Extracted features are stored in the SQLite database with the schema documented in [Database Schema](#3.3).

**Sources:** [srcbindiff.py:1-205](), [README.md:42-117]()

### Binary Feature Extraction Flow

The binary processing pipeline extracts equivalent features from compiled binaries using IDA Pro.

```mermaid
flowchart TD
    IDA["IDA Pro Database<br/>.idb or .i64"]
    
    PLUGIN["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
    
    subgraph "Feature Extraction"
        ITERATE["Iterate Functions<br/>get_func"]
        ANALYZE["Analyze Each Function:<br/>- Count conditions<br/>- Detect loops (Tarjan)<br/>- Extract constants<br/>- Build callgraph"]
        GUESS["Guess Function Names<br/>from strings"]
    end
    
    BINDB[("binary.sqlite<br/>SQLite Database")]
    
    IDA --> PLUGIN
    PLUGIN --> ITERATE
    ITERATE --> ANALYZE
    ANALYZE --> GUESS
    GUESS --> BINDB
```

**Key Components:**

1. **CBinaryToSourceExporter** [sourcexp_ida.py](): IDA plugin that exports binary features using the same database schema as source exports.

2. **Feature Extraction Methods**:
   - Basic blocks analyzed via `FlowChart`
   - Loop detection using Tarjan's strongly connected components algorithm
   - Constants extracted from immediate operands
   - Callgraph built from code references

3. **Heuristic Name Guessing** [sourceimp_core.py:640-650](): The exporter attempts to guess function names by analyzing string references and debug information, storing results in `guessed_name` and `all_guessed_names` fields.

**Sources:** High-level diagram references to `sourcexp_ida.py` cluster

## Phase 2: Matching and Import Pipeline

### Progressive Matching Stages

The matching pipeline in `CBinaryToSourceImporter` operates in three progressive stages, each building upon the previous one.

```mermaid
flowchart TB
    INIT["Initialize Importer<br/>CBinaryToSourceImporter.__init__<br/>Load databases and caches"]
    
    subgraph Stage1["Stage 1: Initial Seed Matches"]
        S1A["find_initial_rows<br/>SQL: Attributes Matching"]
        S1B["SQL: Rare Constants<br/>SAME_RARE_CONSTANT"]
        S1C["SQL: Guessed Names<br/>SAME_GUESSED_FUNCTION"]
        S1D["SQL: Source Files<br/>SAME_SOURCE_FILE"]
    end
    
    subgraph Stage2["Stage 2: Callgraph Expansion"]
        S2A["find_callgraph_matches<br/>Iterative expansion"]
        S2B["find_nearby_functions<br/>Spatial proximity"]
        S2C["find_one_callgraph_match<br/>Caller/callee analysis"]
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        S3A["choose_best_matches<br/>Resolve conflicts"]
        S3B["Filter by min_level<br/>Remove false positives"]
        S3C["CDiffChooser<br/>Present results to user"]
    end
    
    SRCDB[("source.sqlite")] --> INIT
    BINDB[("binary.sqlite")] --> INIT
    
    INIT --> Stage1
    Stage1 -->|"best_matches dict"| Stage2
    Stage2 -->|"Converge when<br/>no new matches"| Stage3
    Stage3 --> RESULTS["User imports<br/>selected symbols"]
    
    COMPARE["compare_functions<br/>Used throughout all stages<br/>for scoring matches"]
    
    Stage1 -.-> COMPARE
    Stage2 -.-> COMPARE
```

**Sources:** [sourceimp_core.py:493-624](), [sourceimp_core.py:839-878](), [sourceimp_core.py:879-928]()

### Stage 1: Initial Seed Discovery

The initial matching stage uses SQL queries to find high-confidence matches based on feature similarity.

**find_initial_rows Method** [sourceimp_core.py:493-624]():

```mermaid
graph TB
    QUERY1["SQL Query 1:<br/>Attributes Matching<br/>conditions, constants_json,<br/>loops match"]
    QUERY2["SQL Query 2:<br/>Rare Constants<br/>constants appearing<br/>≤3 times in source"]
    QUERY3["SQL Query 3:<br/>Guessed Function Names<br/>bin.guessed_name = src.name"]
    QUERY4["SQL Query 4:<br/>Same Source File<br/>src.basename = bin.basename"]
    
    SCORE["compare_functions<br/>Compute similarity score"]
    
    BEST["best_matches dict<br/>Key: src.id<br/>Value: (ea, name, heur,<br/>score, reasons, ml, qr)"]
    
    QUERY1 --> SCORE
    QUERY2 --> SCORE
    QUERY3 --> SCORE
    QUERY4 --> SCORE
    
    SCORE --> FILTER["Filter score >= min_level"]
    FILTER --> BEST
```

Each heuristic has an associated weight defined in [sourceimp_core.py:98-106]():
- `ATTRIBUTES_MATCHING = 1.0`
- `SAME_RARE_CONSTANT = 1.0`
- `SAME_GUESSED_FUNCTION = 1.0`
- `SAME_SOURCE_FILE = 1.0`

**Sources:** [sourceimp_core.py:493-624]()

### Stage 2: Callgraph Expansion

The callgraph expansion stage iteratively finds new matches by analyzing the relationships between already-matched functions.

**find_callgraph_matches Method** [sourceimp_core.py:839-878]():

| Iteration | Action | Heuristic |
|-----------|--------|-----------|
| 1-N | For each matched function in `best_matches` | Multiple |
| | Call `find_nearby_functions` | `NEARBY_FUNCTION` (0.8 weight) |
| | Call `find_one_callgraph_match` for callees | `CALLGRAPH_MATCH` (0.7 weight) |
| | Call `find_one_callgraph_match` for callers | `CALLGRAPH_MATCH` (0.7 weight) |
| | After each iteration, call `choose_best_matches` | Conflict resolution |
| | Continue until no new matches found | Convergence |

**Nearby Functions Analysis** [sourceimp_core.py:794-837]():

The `find_nearby_functions` method searches for matches in functions with adjacent IDs (±1, ±2, etc.) in both databases, based on the assumption that related functions are often compiled sequentially.

**Callgraph Matching** [sourceimp_core.py:764-792]():

The `find_one_callgraph_match` method compares callers and callees of matched functions:
- Retrieves caller/callee lists from `callgraph` table
- Computes Cartesian product (limited to `max_cartesian_product = 10000`)
- Scores each pair using `compare_functions`
- Adds matches above threshold to `best_matches`

**Sources:** [sourceimp_core.py:764-878]()

### Stage 3: Conflict Resolution and Refinement

The final stage resolves conflicts and filters low-quality matches.

**choose_best_matches Method** [sourceimp_core.py:879-928]():

```mermaid
flowchart TD
    INPUT["best_matches dictionary<br/>(src_id → match data)"]
    
    CHECK1{"score ≤ min_level"}
    CHECK2{"seems_false_positive?"}
    
    SRCDICT["src_d dictionary<br/>Ensure 1:1 mapping<br/>src_id → best ea"]
    BINDICT["bin_d dictionary<br/>Ensure 1:1 mapping<br/>ea → best src_id"]
    
    RESOLVE["Resolve conflicts:<br/>Keep highest score<br/>for each src_id and ea"]
    
    DUBIOUS["dubious_matches<br/>(debug data)"]
    FINAL["best_matches<br/>(filtered results)"]
    
    INPUT --> CHECK1
    CHECK1 -->|Yes| DUBIOUS
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| DUBIOUS
    CHECK2 -->|No| SRCDICT
    
    SRCDICT --> BINDICT
    BINDICT --> RESOLVE
    RESOLVE --> FINAL
```

The method ensures:
- Each source function matches at most one binary function
- Each binary function matches at most one source function
- False positives are filtered using `seems_false_positive` [sourceimp_core.py:130-136]()
- Matches below `min_display_level` are removed

**Sources:** [sourceimp_core.py:879-928](), [sourceimp_core.py:130-136]()

## Data Flow Between Components

### Function Comparison Pipeline

The `compare_functions` method is the core scoring engine used throughout all matching stages.

```mermaid
flowchart LR
    INPUT["Function Pair<br/>(src_id, bin_id)"]
    
    CACHE{"Already<br/>compared?"}
    CACHED["Return cached<br/>score from<br/>compare_ratios"]
    
    FETCH["Fetch rows from:<br/>src.functions<br/>main.functions"]
    
    COMPARE["Compare COMPARE_FIELDS:<br/>name, conditions,<br/>constants_json, loops,<br/>switchs, calls, etc."]
    
    ML["Optional ML Scoring:<br/>ml_model.predict_proba"]
    
    DECOMP["Optional Decompiler:<br/>quick_ratio comparison"]
    
    HEUR["Apply heuristic weight:<br/>score *= HEURISTICS[h]"]
    
    ADJUST["Adjust with ML:<br/>score += ml / ML_HEURISTICS[h]"]
    
    OUTPUT["Return:<br/>(score, reasons, ml, qr)"]
    
    INPUT --> CACHE
    CACHE -->|Yes| CACHED
    CACHE -->|No| FETCH
    FETCH --> COMPARE
    COMPARE --> ML
    ML --> DECOMP
    DECOMP --> HEUR
    HEUR --> ADJUST
    ADJUST --> OUTPUT
    OUTPUT --> STORE["Store in<br/>compare_ratios cache"]
```

**Comparison Fields** [sourceimp_core.py:73-75]():
- `name`: Function name matching
- `conditions`: Number of conditional statements
- `constants_json`: JSON array of constants
- `loops`: Number of loop structures
- `switchs`: Number of switch statements
- `switchs_json`: Detailed switch information
- `calls`: Number of function calls
- `externals`: Number of external references
- `recursive`: Boolean recursion flag
- `globals`: Number of global variable references
- `callees_json`: JSON array of called function names

**Sources:** [sourceimp_core.py:266-484](), [sourceimp_core.py:73-75]()

### Database Attachment and Query Flow

Pigaios uses SQLite's ATTACH DATABASE feature to query both databases simultaneously.

```mermaid
graph TB
    BINDB[("binary.sqlite<br/>Attached as 'main'")]
    SRCDB[("source.sqlite<br/>Attached as 'src'")]
    
    IMPORTER["CBinaryToSourceImporter<br/>self.db connection"]
    
    QUERY["SQL Queries:<br/>SELECT ... FROM functions f,<br/>src.functions s<br/>WHERE f.x = s.x"]
    
    CACHE["Caches:<br/>source_names_cache<br/>source_callees_cache<br/>binary_callees_cache<br/>source_callers_cache<br/>binary_callers_cache<br/>compare_ratios"]
    
    BINDB --> IMPORTER
    SRCDB -.->|"ATTACH"| IMPORTER
    IMPORTER --> QUERY
    QUERY --> CACHE
    CACHE --> RESULTS["Matching results"]
```

**Database Initialization** [sourceimp_core.py:157-165]():
1. Binary database opened as main connection
2. Source database attached with alias `src`
3. Multiple caches initialized to avoid repeated queries
4. Row factory set to `sqlite3.Row` for column name access

**Sources:** [sourceimp_core.py:157-186]()

## Pipeline Control Flow

The complete end-to-end control flow from user invocation to symbol import:

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff
    participant CClangExporter
    participant sourcexp_ida
    participant sourceimp_ida
    participant CBinaryToSourceImporter
    participant IDA

    Note over User,IDA: Phase 1: Data Preparation
    
    User->>srcbindiff: srcbindiff.py -create
    srcbindiff->>srcbindiff: Create sbd.project
    
    User->>srcbindiff: srcbindiff.py -export
    srcbindiff->>CClangExporter: export_parallel()
    CClangExporter->>CClangExporter: Parse source files
    CClangExporter->>CClangExporter: Build functions table
    CClangExporter->>CClangExporter: Build callgraph
    CClangExporter-->>srcbindiff: source.sqlite created
    
    User->>IDA: Open binary in IDA
    User->>sourcexp_ida: Run export plugin
    sourcexp_ida->>sourcexp_ida: Extract binary features
    sourcexp_ida-->>IDA: binary.sqlite created
    
    Note over User,IDA: Phase 2: Matching & Import
    
    User->>sourceimp_ida: Run import plugin
    sourceimp_ida->>sourceimp_ida: Load configuration dialog
    User->>sourceimp_ida: Select source.sqlite
    
    sourceimp_ida->>CBinaryToSourceImporter: __init__(binary.sqlite)
    CBinaryToSourceImporter->>CBinaryToSourceImporter: ATTACH source.sqlite
    
    CBinaryToSourceImporter->>CBinaryToSourceImporter: find_initial_rows()
    CBinaryToSourceImporter->>CBinaryToSourceImporter: find_callgraph_matches()
    CBinaryToSourceImporter->>CBinaryToSourceImporter: choose_best_matches(final=True)
    
    CBinaryToSourceImporter-->>sourceimp_ida: best_matches dict
    sourceimp_ida->>sourceimp_ida: CDiffChooser display
    
    User->>sourceimp_ida: Select matches to import
    sourceimp_ida->>IDA: MakeName(), SetType(), ParseTypes()
    IDA-->>User: Symbols imported
```

**Sources:** [README.md:133-137](), [srcbindiff.py:158-204](), [sourceimp_core.py:157-928]()

## Data Transformations Summary

| Stage | Input | Process | Output | Storage |
|-------|-------|---------|--------|---------|
| Project Creation | Source directory | Scan files, generate config | `sbd.project` | Filesystem |
| Source Export | C/C++ files + `sbd.project` | Parse AST, extract features | `source.sqlite` | SQLite DB |
| Binary Export | IDA database | Analyze functions, extract features | `binary.sqlite` | SQLite DB |
| Initial Matching | `source.sqlite` + `binary.sqlite` | SQL queries with heuristics | `best_matches` dict | Memory |
| Callgraph Expansion | `best_matches` | Iterative graph traversal | Expanded `best_matches` | Memory |
| Conflict Resolution | `best_matches` | Filter and deduplicate | Final `best_matches` | Memory |
| Symbol Import | `best_matches` | User selection + IDA API | Updated symbols | IDA database |

**Sources:** [srcbindiff.py:1-205](), [sourceimp_core.py:157-928](), [README.md:5-137]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This page documents the SQLite database schema used by Pigaios to store extracted features from both source code and binary files. Understanding this schema is essential for working with Pigaios data, extending the matching engine, or analyzing results programmatically.

Pigaios uses two parallel database schemas: one for source code exports (created by the Clang exporter) and one for binary exports (created by the IDA Pro plugin). While similar in structure, they contain schema differences reflecting the different information available from each analysis type.

For details on how these databases are populated, see [Source Code Processing](#4) and [Binary Analysis with IDA Pro](#5). For how they are used in matching, see [Matching Engine](#6).

---

## Schema Overview

Both database types share a common core structure consisting of four primary tables:

| Table | Purpose |
|-------|---------|
| `functions` | Stores metadata and features for each function |
| `callgraph` | Stores caller-callee relationships between functions |
| `constants` | Stores individual constants extracted from functions |
| `version` | Stores database version and status information |

Additional tables exist depending on the database type:
- Source databases include a `definitions` table for type definitions (structs, enums, typedefs)
- Binary databases include a `source_files` table for source file paths discovered in the binary

**Sources:** [exporters/base_support.py:234-310](), [sourcexp_ida.py:374-429]()

---

## Database Schema Relationship Diagram

```mermaid
erDiagram
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ constants : "has"
    functions }o--o| definitions : "references (source only)"
    functions }o--o| source_files : "references (binary only)"
    
    functions {
        integer id PK
        text ea
        text name
        text prototype
        integer conditions
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        integer recursive
        integer indirect_or_indirects
        integer globals
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    definitions {
        integer id PK
        text type
        text name
        text source
    }
    
    source_files {
        integer id PK
        text full_path
        text basename
        text ea FK
    }
    
    version {
        text value
        text status
    }
```

**Sources:** [exporters/base_support.py:251-310](), [sourcexp_ida.py:376-428]()

---

## Functions Table

The `functions` table is the primary data structure storing extracted features for each analyzed function. Both source and binary databases share most columns, with some schema variations.

### Source Database Functions Schema

```sql
CREATE TABLE functions(
    id integer NOT NULL PRIMARY KEY,
    ea text,
    name text,
    filename text,
    basename text,
    prototype text,
    prototype2 text,
    conditions integer,
    conditions_json text,
    constants integer,
    constants_json text,
    loops number,
    switchs integer,
    switchs_json text,
    calls integer,
    externals integer,
    callees_json text,
    source text,
    recursive integer,
    indirect integer,
    globals integer,
    inlined integer,
    static integer
)
```

### Binary Database Functions Schema

```sql
CREATE TABLE functions(
    id integer NOT NULL PRIMARY KEY,
    project_id integer,
    ea text,
    name text,
    prototype text,
    prototype2 text,
    conditions integer,
    conditions_json text,
    constants integer,
    constants_json text,
    loops number,
    switchs integer,
    switchs_json text,
    calls integer,
    externals integer,
    callees_json text,
    recursive integer,
    indirects integer,
    globals integer,
    guessed_name text,
    all_guessed_names text
)
```

### Functions Table Field Reference

| Field | Type | Source | Binary | Description |
|-------|------|--------|--------|-------------|
| `id` | integer | ✓ | ✓ | Auto-incrementing primary key |
| `project_id` | integer | ✗ | ✓ | Optional project identifier for multi-project databases |
| `ea` | text | ✓ | ✓ | Effective address (hex string for binary, auto-increment for source) |
| `name` | text | ✓ | ✓ | Function name as appears in code/binary |
| `filename` | text | ✓ | ✗ | Full path to source file containing function |
| `basename` | text | ✓ | ✗ | Base filename (without path) in lowercase |
| `prototype` | text | ✓ | ✓ | Function signature/prototype |
| `prototype2` | text | ✓ | ✓ | Alternative prototype representation |
| `conditions` | integer | ✓ | ✓ | Count of conditional branches (if, ternary, loop conditions) |
| `conditions_json` | text | ✓ | ✓ | Reserved for future use |
| `constants` | integer | ✓ | ✓ | Count of unique constants in function |
| `constants_json` | text | ✓ | ✓ | JSON array of constant values |
| `loops` | integer | ✓ | ✓ | Count of loop structures (for, while, do-while) |
| `switchs` | integer | ✓ | ✓ | Count of switch statements |
| `switchs_json` | text | ✓ | ✓ | JSON array of `[case_count, case_values]` per switch |
| `calls` | integer | ✓ | ✓ | Count of function calls made |
| `externals` | integer | ✓ | ✓ | Count of external references (global variables, strings) |
| `callees_json` | text | ✓ | ✓ | JSON dictionary mapping callee names to call counts |
| `source` | text | ✓ | ✗ | Complete source code of the function |
| `recursive` | integer | ✓ | ✓ | Boolean flag: 1 if function calls itself |
| `indirect` | integer | ✓ | ✗ | Count of indirect calls (source) |
| `indirects` | integer | ✗ | ✓ | Count of indirect calls (binary) |
| `globals` | integer | ✓ | ✓ | Count of global variable references |
| `inlined` | integer | ✓ | ✗ | Boolean flag: 1 if function is marked inline |
| `static` | integer | ✓ | ✗ | Boolean flag: 1 if function has static linkage |
| `guessed_name` | text | ✗ | ✓ | Best-guess function name from string analysis |
| `all_guessed_names` | text | ✗ | ✓ | JSON array of all candidate function names |

**Sources:** [exporters/base_support.py:251-274](), [sourcexp_ida.py:376-398](), [exporters/clang_exporter.py:644-661](), [sourcexp_ida.py:630-648]()

---

## Callgraph Table

The `callgraph` table stores caller-callee relationships, enabling graph-based matching algorithms to traverse function call relationships.

### Schema

```sql
CREATE TABLE callgraph(
    id integer NOT NULL PRIMARY KEY,
    caller text,
    callee text
)

CREATE UNIQUE INDEX idx_callgraph ON callgraph (caller, callee)
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-incrementing primary key |
| `caller` | text | Function ID (or `ea`) of the calling function |
| `callee` | text | Function ID (or `ea`) of the called function |

The unique index on `(caller, callee)` prevents duplicate edges and enables efficient queries during callgraph traversal. Note that in source databases, the index is on `(callee, caller)` order for optimization of specific query patterns.

**Population Process:**
1. Source: Extracted from AST analysis of function call expressions ([exporters/clang_exporter.py:218-235]())
2. Binary: Extracted from IDA Pro code cross-references ([sourcexp_ida.py:640-642]())
3. Post-processing: Built by matching function names between `functions.callees_json` and `functions.name` ([exporters/base_support.py:401-431]())

**Sources:** [exporters/base_support.py:277-283](), [exporters/base_support.py:401-431](), [sourcexp_ida.py:400-405](), [sourcexp_ida.py:640-642]()

---

## Constants Table

The `constants` table provides an indexed view of individual constants, enabling efficient queries for rare constant matching (one of the primary matching heuristics).

### Schema

```sql
CREATE TABLE constants(
    id integer NOT NULL PRIMARY KEY,
    func_id integer NOT NULL REFERENCES functions(id) ON DELETE CASCADE,
    constant text NOT NULL
)
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-incrementing primary key |
| `func_id` | integer | Foreign key to `functions.id` |
| `constant` | text | Individual constant value (numeric or string) |

### Constant Filtering

Not all constants are stored. The system applies filters to exclude:
- Small values (< `0x10000` for binary, < `0x1000` for source)
- Single-bit masks (powers of 2)
- Common bit patterns (`0xFFFFFF00`, etc.)
- String constants less than 5 characters

This filtering is implemented in:
- Source: [exporters/base_support.py:88-111]()
- Binary: [sourcexp_ida.py:278-301]()

**Population:** This table is built as a post-processing step after all functions are exported, by parsing `functions.constants_json` and inserting qualifying constants ([exporters/base_support.py:583-598](), [sourcexp_ida.py:644-647]()).

**Sources:** [exporters/base_support.py:284-288](), [exporters/base_support.py:583-598](), [sourcexp_ida.py:407-411](), [sourcexp_ida.py:644-647]()

---

## Definitions Table (Source Databases Only)

The `definitions` table stores type definitions (structs, enums, typedefs) extracted from source code, enabling accurate type information import into IDA Pro.

### Schema

```sql
CREATE TABLE definitions(
    id integer NOT NULL PRIMARY KEY,
    type text,
    name text,
    source text
)
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-incrementing primary key |
| `type` | text | Definition type: `"struct"`, `"enum"`, or `"typedef"` |
| `name` | text | Name of the type (may be empty for anonymous types) |
| `source` | text | Complete C source code of the definition |

### Definition Extraction

Type definitions are extracted from:
1. **Macro-derived enums**: Fuzzy hash grouping of `#define` constants ([exporters/clang_exporter.py:584-589]())
2. **Struct declarations**: Parsed from AST with field reconstruction ([exporters/clang_exporter.py:603-607]())
3. **Enum declarations**: Parsed from AST preserving member values ([exporters/clang_exporter.py:608-611]())
4. **Typedef declarations**: Function pointer and type alias parsing ([exporters/clang_exporter.py:612-615]())

The system also generates a header file consolidating all definitions for easy inspection ([exporters/base_support.py:600-646]()).

**Sources:** [exporters/base_support.py:290-295](), [exporters/base_support.py:600-646](), [exporters/clang_exporter.py:584-615]()

---

## Source Files Table (Binary Databases Only)

The `source_files` table stores source file paths discovered in the binary through debug information or string references, enabling file-based matching heuristics.

### Schema

```sql
CREATE TABLE source_files(
    id integer NOT NULL PRIMARY KEY,
    full_path text,
    basename text,
    ea text
)

CREATE INDEX idx_source_file ON source_files (basename)
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-incrementing primary key |
| `full_path` | text | Complete source file path as found in binary |
| `basename` | text | Base filename (lowercase) for case-insensitive matching |
| `ea` | text | Function address (as text) referencing this source file |

### Source File Discovery

Source file paths are extracted by:
1. Scanning all strings in the binary for paths matching `SOURCE_FILES_REGEXP` pattern ([sourcexp_ida.py:118-192]())
2. Following data references to find which functions reference each path ([sourcexp_ida.py:175-190]())
3. Cataloging by programming language based on file extension ([sourcexp_ida.py:120-127](), [sourcexp_ida.py:182-187]())

**Sources:** [sourcexp_ida.py:413-418](), [sourcexp_ida.py:678-688](), [sourcexp_ida.py:164-192](), [sourcexp_ida.py:759]()

---

## Version Table

The `version` table tracks database format version and export completion status.

### Schema

```sql
CREATE TABLE version(
    value text,
    status text
)
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `value` | text | Version string (e.g., `"Pigaios Source Exporter 1.1"`) |
| `status` | text | Export status: `"done"` when complete, `NULL` during export |

The `status` field is updated to `"done"` only after all export operations complete successfully, allowing the import plugin to detect incomplete or corrupted databases.

**Version Constants:**
- Source exporter: `"Pigaios Source Exporter 1.1"` ([exporters/base_support.py:44]())
- Binary exporter: `"Pigaios IDA Exporter 1.4"` ([sourcexp_ida.py:45]())

**Sources:** [exporters/base_support.py:300-307](), [sourcexp_ida.py:423-427](), [sourcexp_ida.py:762]()

---

## Database Indexes

Both database types create indexes to optimize the most common query patterns used by the matching engine.

### Source Database Indexes

```sql
CREATE INDEX idx_functions_01 ON functions (name, conditions, constants_json)
CREATE INDEX idx_functions_02 ON functions (conditions, constants_json)
CREATE INDEX idx_functions_03 ON functions (basename)
CREATE UNIQUE INDEX idx_callgraph ON callgraph (callee, caller)
```

These indexes optimize:
- Function name lookups with feature filtering
- Feature-based similarity searches
- Source file basename queries
- Callgraph traversal from callee to caller

**Sources:** [exporters/base_support.py:433-441](), [exporters/base_support.py:297-298]()

### Binary Database Indexes

```sql
CREATE INDEX idx_functions_01 ON functions (name, conditions, constants_json)
CREATE INDEX idx_functions_02 ON functions (conditions, constants_json)
CREATE INDEX idx_functions_03 ON functions (guessed_name, all_guessed_names)
CREATE INDEX idx_source_file ON source_files (basename)
CREATE UNIQUE INDEX idx_callgraph ON callgraph (caller, callee)
```

These indexes optimize:
- Function name lookups with feature filtering
- Feature-based similarity searches
- Guessed name matching queries
- Source filename matching
- Callgraph traversal from caller to callee

**Sources:** [sourcexp_ida.py:750-760](), [sourcexp_ida.py:420-421]()

---

## Schema Differences: Source vs Binary

The following table summarizes the key schema differences between source and binary databases:

| Aspect | Source Database | Binary Database |
|--------|----------------|-----------------|
| **Primary identifier** | Auto-increment `ea` | Hex address string `ea` |
| **Function origin** | `filename`, `basename` fields | `source_files` table |
| **Type information** | `definitions` table (structs, enums, typedefs) | Not available |
| **Source code** | Complete function source in `source` field | Not available |
| **Function attributes** | `inlined`, `static` boolean flags | Not available |
| **Name guessing** | Not applicable | `guessed_name`, `all_guessed_names` |
| **Indirect calls** | `indirect` (singular) | `indirects` (plural) |
| **Callgraph index** | `(callee, caller)` order | `(caller, callee)` order |

**Sources:** [exporters/base_support.py:251-274](), [sourcexp_ida.py:376-398]()

---

## Database File Naming Conventions

| Database Type | Default Filename | Created By |
|---------------|------------------|------------|
| Source | `[project-name]-exported.sqlite` | `srcbindiff.py` via config |
| Binary | `[idb-name]-src.sqlite` | `sourcexp_ida.py` |

The filename for source databases is specified in the `sbd.project` configuration file under `[PROJECT]` section's `export-file` key. Binary database names are automatically derived from the IDA database path.

**Sources:** [exporters/base_support.py:218](), [sourcexp_ida.py:360]()

---

## Database Parallel Schema Diagram

```mermaid
graph TB
    subgraph SourceDB["Source Database (source.sqlite)"]
        SF["functions<br/>• filename<br/>• basename<br/>• source<br/>• inlined<br/>• static"]
        SCG["callgraph<br/>index: (callee, caller)"]
        SC["constants"]
        SD["definitions<br/>• struct<br/>• enum<br/>• typedef"]
        SV["version"]
        
        SF --> SCG
        SF --> SC
        SF -.-> SD
    end
    
    subgraph BinaryDB["Binary Database (binary.sqlite)"]
        BF["functions<br/>• project_id<br/>• guessed_name<br/>• all_guessed_names"]
        BCG["callgraph<br/>index: (caller, callee)"]
        BC["constants"]
        BSF["source_files<br/>• full_path<br/>• basename<br/>• ea"]
        BV["version"]
        
        BF --> BCG
        BF --> BC
        BF -.-> BSF
    end
    
    MATCH["Matching Engine<br/>CBinaryToSourceImporter"]
    
    SourceDB -.->|"Attached as 'src'"| MATCH
    BinaryDB -.->|"Main database"| MATCH
```

This diagram illustrates how the matching engine operates with both databases simultaneously, attaching the source database with alias `"src"` while the binary database serves as the main database connection.

**Sources:** [exporters/base_support.py:234-310](), [sourcexp_ida.py:374-429]()

---

# Page: Source Code Processing

# Source Code Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)
- [srcbindiff.py](srcbindiff.py)

</details>



## Purpose and Scope

This document describes the source code processing subsystem of Pigaios, which parses C/C++ source files and extracts function-level features into a SQLite database. This database serves as the "source" side of the matching process, containing structural and semantic metadata about functions that can be compared against binary features.

The source processing workflow consists of two phases: (1) project creation, which discovers source files and generates a configuration file, and (2) source export, which parses files using Clang and populates the database. For information about the matching process that consumes this database, see [Core Matching Algorithm](#6.1). For the binary-side feature extraction, see [Binary Analysis with IDA Pro](#5).

Individual subsystems covered here are documented in detail in the following pages:
- For the CLI tool and project configuration: see [srcbindiff.py Command-Line Tool](#4.1)
- For Clang-based AST parsing: see [Clang Exporter](#4.2)
- For the common exporter infrastructure: see [Base Exporter Framework](#4.3)
- For macro processing: see [Macro Parser and Fuzzy Hashing](#4.4)
- For expression evaluation: see [Expression Evaluator](#4.5)

---

## Source Processing Architecture

The source processing system follows a pipeline architecture where source files flow through discovery, parsing, feature extraction, and database storage stages.

```mermaid
graph TB
    subgraph Discovery["Phase 1: Project Discovery"]
        SRCFILES["Source Files<br/>.c/.cpp/.m"]
        CREATE["CSBDProject.create_project()"]
        CONFIG["sbd.project<br/>ConfigParser format"]
    end
    
    subgraph Export["Phase 2: Source Export"]
        SBDEXP["CSBDExporter"]
        CLANGEXP["CClangExporter<br/>extends CBaseExporter"]
        PARSER["CLangParser<br/>Clang Python bindings"]
        VISITOR["CCLangVisitor<br/>AST traversal"]
        MACRO["CMacroExtractor<br/>Macro processing"]
    end
    
    subgraph Storage["Database Storage"]
        SCHEMA["CBaseExporter.create_schema()"]
        FUNCTIONS["functions table"]
        CALLGRAPH["callgraph table"]
        CONSTANTS["constants table"]
        DEFINITIONS["definitions table"]
    end
    
    subgraph PostProcess["Post-Processing"]
        BUILDCG["build_callgraphs()"]
        BUILDCONST["build_constants_list()"]
        BUILDINLINE["build_inlines()"]
        INDEXES["create_indexes()"]
    end
    
    SRCFILES --> CREATE
    CREATE --> CONFIG
    CONFIG --> SBDEXP
    SBDEXP --> CLANGEXP
    CLANGEXP --> PARSER
    PARSER --> VISITOR
    CLANGEXP --> MACRO
    
    CLANGEXP --> SCHEMA
    SCHEMA --> FUNCTIONS
    SCHEMA --> CALLGRAPH
    SCHEMA --> CONSTANTS
    SCHEMA --> DEFINITIONS
    
    FUNCTIONS --> BUILDCG
    BUILDCG --> CALLGRAPH
    FUNCTIONS --> BUILDCONST
    BUILDCONST --> CONSTANTS
    FUNCTIONS --> BUILDINLINE
    BUILDINLINE --> FUNCTIONS
    DEFINITIONS --> INDEXES
```

**Sources**: [srcbindiff.py:50-105](), [exporters/base_support.py:211-310](), [exporters/clang_exporter.py:373-666]()

---

## Core Components

The source processing system consists of several key classes that work together to transform source code into database records.

### Project Management Classes

| Class | File | Purpose |
|-------|------|---------|
| `CSBDProject` | [srcbindiff.py:50-105]() | Creates project configuration files by discovering source files |
| `CSBDExporter` | [srcbindiff.py:108-132]() | Orchestrates the export process, manages Clang exporter instance |

### Exporter Classes

| Class | File | Purpose |
|-------|------|---------|
| `CBaseExporter` | [exporters/base_support.py:211-699]() | Base class providing database schema, parallel processing, post-processing |
| `CClangExporter` | [exporters/clang_exporter.py:373-666]() | Clang-based implementation that parses C/C++ source files |

### Parser Classes

| Class | File | Purpose |
|-------|------|---------|
| `CLangParser` | [exporters/clang_exporter.py:301-371]() | Wraps Clang Python bindings, manages translation units and diagnostics |
| `CCLangVisitor` | [exporters/clang_exporter.py:105-299]() | AST visitor that extracts features from function definitions |
| `CMacroExtractor` | exporters/simple_macro_parser.py | Extracts and groups macros into logical enumerations |

**Sources**: [srcbindiff.py:50-132](), [exporters/base_support.py:211-699](), [exporters/clang_exporter.py:105-666]()

---

## Database Schema

The source processing system creates a SQLite database with four main tables that store extracted features. The schema is defined in `CBaseExporter.create_schema()`.

```mermaid
erDiagram
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ constants : "contains"
    
    functions {
        integer id PK
        text ea
        text name
        text filename
        text basename
        text prototype
        text prototype2
        integer conditions
        text conditions_json
        integer constants
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        text source
        integer recursive
        integer indirect
        integer globals
        integer inlined
        integer static
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    definitions {
        integer id PK
        text type
        text name
        text source
    }
```

### Functions Table

Stores comprehensive metadata about each function discovered in the source code. Key fields include:

- **Structural features**: `conditions`, `loops`, `switchs` - counts of control flow constructs
- **Constants**: `constants_json` - JSON array of literal values found in the function
- **Call information**: `calls`, `callees_json`, `externals` - function call metadata
- **Source metadata**: `filename`, `basename`, `source` - file location and full source text
- **Function properties**: `recursive`, `indirect`, `inlined`, `static` - behavioral flags

### Callgraph Table

Records caller-callee relationships between functions. Built during post-processing by `build_callgraphs()` after all functions are discovered. Has a unique index on `(callee, caller)` to prevent duplicates.

### Constants Table

Stores individual constant values extracted from functions. Built by `build_constants_list()` from the `constants_json` field. Only constants longer than 4 characters are stored to reduce noise.

### Definitions Table

Stores type definitions (structs, enums, unions, typedefs) discovered in the source code. Populated by parsing AST nodes of type `STRUCT_DECL`, `ENUM_DECL`, `UNION_DECL`, and `TYPEDEF_DECL`.

**Sources**: [exporters/base_support.py:234-310](), [exporters/base_support.py:401-432](), [exporters/base_support.py:583-598](), [exporters/base_support.py:600-646]()

---

## Feature Extraction Pipeline

The feature extraction process uses Clang's AST (Abstract Syntax Tree) to analyze source code and extract function-level features. This process is implemented in `CClangExporter` and `CCLangVisitor`.

```mermaid
graph TB
    SRCFILE["Source File<br/>example.c"]
    PARSE["CLangParser.parse()<br/>Clang Python bindings"]
    TU["Translation Unit<br/>tu.cursor"]
    
    TRAVERSE["CLangParser.visitor()<br/>Recursive AST traversal"]
    
    subgraph Visitors["CCLangVisitor Feature Extractors"]
        IF["visit_IF_STMT<br/>Count conditions"]
        LOOP["visit_FOR_STMT<br/>visit_WHILE_STMT<br/>visit_DO_STMT"]
        SWITCH["visit_SWITCH_STMT<br/>Extract case values"]
        CALL["visit_CALL_EXPR<br/>Record function calls"]
        LITERAL["visit_LITERAL<br/>Extract constants"]
        BINOP["visit_BINARY_OPERATOR<br/>Detect conditions"]
        ENUM["visit_ENUM_DECL<br/>Parse enumerations"]
        VAR["visit_VAR_DECL<br/>visit_PARM_DECL<br/>Track local variables"]
        REF["visit_DECL_REF_EXPR<br/>Detect global usage"]
    end
    
    FEATURES["CCLangVisitor State<br/>conditions, loops,<br/>switches, calls,<br/>constants, externals"]
    
    INSERT["insert_row()<br/>SQL INSERT"]
    FUNCDB[("functions table")]
    
    SRCFILE --> PARSE
    PARSE --> TU
    TU --> TRAVERSE
    
    TRAVERSE --> IF
    TRAVERSE --> LOOP
    TRAVERSE --> SWITCH
    TRAVERSE --> CALL
    TRAVERSE --> LITERAL
    TRAVERSE --> BINOP
    TRAVERSE --> ENUM
    TRAVERSE --> VAR
    TRAVERSE --> REF
    
    IF --> FEATURES
    LOOP --> FEATURES
    SWITCH --> FEATURES
    CALL --> FEATURES
    LITERAL --> FEATURES
    BINOP --> FEATURES
    ENUM --> FEATURES
    VAR --> FEATURES
    REF --> FEATURES
    
    FEATURES --> INSERT
    INSERT --> FUNCDB
```

### AST Traversal Process

The `CLangParser.visitor()` method implements a recursive AST traversal pattern:

1. **Node Dispatch**: For each AST node, constructs a method name `visit_<NODE_TYPE>` and checks if it exists in the visitor object
2. **Visitor Invocation**: If the method exists, calls it with the current cursor position
3. **Early Termination**: If the visitor method returns `True`, stops descending into child nodes
4. **Literal Handling**: Special case for literal expressions (`INTEGER_LITERAL`, `FLOATING_LITERAL`, `STRING_LITERAL`) which all invoke `visit_LITERAL()`
5. **Recursive Descent**: If no visitor handles the node, recursively processes all children

**Sources**: [exporters/clang_exporter.py:344-371]()

### Feature Extraction Details

The `CCLangVisitor` class maintains state during traversal and extracts specific features:

#### Conditional Logic
- **IF statements**: Counts conditions by parsing tokens for `(`, `)`, `&&`, `||` operators - [exporters/clang_exporter.py:188-216]()
- **Binary operators**: Detects comparison operators (`==`, `!=`, `<`, `>`, `>=`, `<=`, `?`) - [exporters/clang_exporter.py:278-287]()

#### Loops
- Counts `for`, `while`, and `do-while` loops via dedicated visitors - [exporters/clang_exporter.py:236-248]()

#### Switch Statements
- Extracts case values and default case presence by parsing tokens - [exporters/clang_exporter.py:249-277]()
- Stores results as `[num_cases, [case_values]]` tuples

#### Function Calls
- Records called function names and maintains call counts - [exporters/clang_exporter.py:218-235]()
- Detects recursive calls by comparing with current function name
- Identifies indirect calls when token spelling differs from cursor spelling

#### Constants and Literals
- Extracts integer, floating-point, and string literals - [exporters/clang_exporter.py:133-162]()
- Evaluates constant expressions using `simple_eval()` from SimpleEval module
- String literals are added to both `constants` and `externals` sets

#### Global Variables
- Tracks parameter declarations and local variable declarations - [exporters/clang_exporter.py:288-292]()
- Detects global variable usage when referenced names aren't in local scope - [exporters/clang_exporter.py:294-299]()

**Sources**: [exporters/clang_exporter.py:105-299]()

---

## Parallel Processing

The source processing system supports parallel compilation to improve performance on multi-core systems. This is managed by `CBaseExporter.export_parallel()`.

```mermaid
graph TB
    CONFIG["sbd.project<br/>ConfigParser"]
    ARGS["Build argument lists<br/>c_args, cpp_args"]
    
    POOL["multiprocessing.Pool<br/>cpu_count() workers"]
    
    subgraph Workers["Worker Processes"]
        W1["do_export_one()<br/>Thread 1"]
        W2["do_export_one()<br/>Thread 2"]
        WN["do_export_one()<br/>Thread N"]
    end
    
    subgraph PerWorker["Per-Worker Database"]
        DB1["SQLite connection<br/>pid-tid identifier"]
        DB2["SQLite connection<br/>pid-tid identifier"]
        DBN["SQLite connection<br/>pid-tid identifier"]
    end
    
    MANAGER["Manager.list()<br/>Shared lists:<br/>to_insert_rows<br/>header_files<br/>src_definitions"]
    
    BATCH["executemany()<br/>Batch insert"]
    MAINDB[("Main SQLite DB")]
    
    CONFIG --> ARGS
    ARGS --> POOL
    
    POOL --> W1
    POOL --> W2
    POOL --> WN
    
    W1 --> DB1
    W2 --> DB2
    WN --> DBN
    
    DB1 --> MANAGER
    DB2 --> MANAGER
    DBN --> MANAGER
    
    MANAGER --> BATCH
    BATCH --> MAINDB
```

### Thread-Safe Database Access

Each worker thread gets its own SQLite connection identified by `pid-tid`:

- `CBaseExporter.get_db()` creates connections on-demand using `os.getpid()` and `current_thread().ident` - [exporters/base_support.py:225-232]()
- Connections stored in `self.db` dictionary keyed by `"<pid>-<tid>"` string
- Configured with `isolation_level=None` for autocommit and `check_same_thread=False` for multi-threaded access

### Shared Memory Collections

Three `Manager.list()` objects are shared across workers:

1. `to_insert_rows` - Accumulated SQL INSERT statements and their arguments
2. `header_files` - Discovered header file paths
3. `src_definitions` - Type definitions (structs, enums, typedefs)

After all workers complete, the main thread performs a single `executemany()` batch insert - [exporters/base_support.py:385-393]()

### Performance Optimizations

- **PRAGMA settings**: `synchronous = OFF`, `journal_mode = MEMORY`, `threads = cpu_count()` - [exporters/base_support.py:371-374]()
- **Batch inserts**: Accumulate rows in shared list, insert all at once
- **Connection pooling**: Reuse connections within each thread
- **Minimal locking**: Only lock during shared list append operations

**Sources**: [exporters/base_support.py:338-400]()

---

## Post-Processing Phase

After all source files are parsed, `CBaseExporter.final_steps()` performs several post-processing operations to enrich the database.

### Callgraph Construction

The `build_callgraphs()` method builds the callgraph table from JSON data:

1. Query all functions with `calls > 0`
2. For each function, parse `callees_json` to get called function names
3. Look up callee IDs by name in the functions table
4. Insert `(caller_id, callee_id)` pairs into callgraph table
5. Ignore unique constraint violations for duplicate edges

**Sources**: [exporters/base_support.py:401-432]()

### Constants List Population

The `build_constants_list()` method extracts individual constants:

1. Query all functions and their `constants_json` field
2. Parse JSON array of constants for each function
3. Insert each constant longer than 4 characters into constants table with `func_id` reference
4. Filters out short constants to reduce noise

**Sources**: [exporters/base_support.py:583-598]()

### Inline Function Synthesis

The `build_inlines()` method creates synthetic function entries representing inlined combinations:

1. Find all static or explicitly inlined functions
2. For each caller of these functions, generate all combinations of callee sets
3. Create new function entries with names like `function_with_inlines`
4. Merge feature counts (conditions, loops, constants, etc.) from callee into synthetic function
5. Limit to 10 callees and 10 combinations per function to prevent combinatorial explosion

This enables matching against binaries where static/inline functions have been inlined into their callers.

**Sources**: [exporters/base_support.py:523-582]()

### Index Creation

The `create_indexes()` method builds indexes for query optimization:

- `idx_functions_01`: `(name, conditions, constants_json)` - for attribute matching
- `idx_functions_02`: `(conditions, constants_json)` - for rare constant searches
- `idx_functions_03`: `(basename)` - for source file matching

**Sources**: [exporters/base_support.py:433-442]()

### Type Definitions Export

The `build_definitions()` method generates a C header file containing all discovered type definitions:

1. Iterate through `src_definitions` list (populated during parsing)
2. Insert each definition into definitions table
3. Optionally write to export header file (configured in `export-header` setting)
4. Format with `clang-format` if configured in `export-indent` setting
5. Mark redefined structs with `/** Redefined ... */` comments

**Sources**: [exporters/base_support.py:600-646]()

---

## Configuration File Format

The `sbd.project` file uses INI format with three main sections:

### GENERAL Section

- `includes`: Path to Clang system includes (auto-detected via `clang -print-file-name=include`)
- `inlines`: Boolean flag (0/1) to enable inline function synthesis

### PROJECT Section

- `cflags`: C compiler flags (include paths, defines, etc.)
- `cxxflags`: C++ compiler flags
- `export-file`: Output SQLite database filename
- `export-header`: Output header file for type definitions
- `export-indent`: Command to format the output header (e.g., `clang-format -i`)

### FILES Section

- Key-value pairs where key is source file path and value is "1" (enabled) or "0" (disabled)
- Paths can be quoted if they contain spaces
- Auto-discovered by walking the source tree for `.c`, `.cpp`, `.cc`, `.cxx`, `.m` files

**Example**:
```ini
[GENERAL]
includes = /usr/lib/clang/10.0.0/include
inlines = 0

[PROJECT]
cflags = -I. -Iinclude
cxxflags = -I. -Iinclude
export-file = myproject.sqlite
export-header = myproject-exported.h
export-indent = clang-format -i

[FILES]
src/main.c = 1
src/util.c = 1
"src/path with spaces.c" = 1
```

**Sources**: [srcbindiff.py:59-105]()

---

## Error Handling and Diagnostics

The source processing system captures and reports compilation diagnostics from Clang.

### Diagnostic Severity Levels

The `CLangParser` class tracks four severity levels:

- **Warnings**: Non-fatal issues (e.g., unused variables)
- **Errors**: Compilation errors that prevent code generation
- **Fatals**: Catastrophic failures (e.g., cannot open file)
- **Notes**: Informational messages

Each level is counted separately in `parser.warnings`, `parser.errors`, `parser.fatals` - [exporters/clang_exporter.py:307-327]()

### Macro Stripping Fallback

When fatal errors or errors occur and no AST nodes are discovered, `CClangExporter` attempts a fallback strategy:

1. Strip all preprocessor directives (except `#include`) from the source
2. Re-parse the stripped source code
3. This can recover from macro-related parsing failures

Implemented in `strip_macros()` and invoked in `export_one()` - [exporters/clang_exporter.py:406-414](), [exporters/clang_exporter.py:559-576]()

### Colored Output

When the `colorama` library is available, diagnostic messages are color-coded:

- `CC`, `CXX`, `OBJC`: Green (successful compilation)
- `warning`, `error`, `fatal`: Red (problems detected)

Implemented in `export_log()` using `COLOR_SUBSTRS` dictionary - [exporters/base_support.py:50-172]()

**Sources**: [exporters/base_support.py:150-172](), [exporters/clang_exporter.py:52-65](), [exporters/clang_exporter.py:317-327](), [exporters/clang_exporter.py:406-414]()

---

## File Type Detection

The system uses file extension-based detection to determine language and appropriate compiler flags:

| Function | Extensions | Purpose |
|----------|-----------|---------|
| `is_source_file()` | `.c`, `.cc`, `.cpp`, `.cxx`, `.c++`, `.cp`, `.m` | Identifies source files for export |
| `is_header_file()` | `.h`, `.hpp` | Identifies headers (normally excluded unless `--analyze-headers`) |
| `is_c_source()` | `.c`, `.i` | Determines if C flags should be used |
| `is_objc_source()` | `.m` | Identifies Objective-C sources |

C sources use `cflags`, C++/Objective-C++ use `cxxflags`, and Objective-C uses C flags with special handling.

**Sources**: [exporters/base_support.py:47-85](), [exporters/base_support.py:354-367]()

---

## Constant Filtering

The `constant_filter()` function implements heuristics to exclude uninteresting constants:

- Values less than `0x1000` (4096) - too common
- Values with high byte set to `0xFF` - likely error codes or -1
- Single-bit values (powers of 2) - likely flags or defines

Only constants passing these filters are considered "rare" and useful for matching.

**Sources**: [exporters/base_support.py:87-112]()

---

# Page: srcbindiff.py Command-Line Tool

# srcbindiff.py Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [srcbindiff.py](srcbindiff.py)

</details>



## Purpose and Scope

The `srcbindiff.py` command-line tool is the primary interface for the source code processing phase of Pigaios. It provides functionality to create project configuration files and export C/C++/Objective-C source code into SQLite databases for later matching against binary code. This page documents the CLI tool's operation, command-line options, and internal architecture.

For details on the Clang-based AST parsing that `srcbindiff.py` invokes, see [Clang Exporter](#4.2). For the underlying exporter framework, see [Base Exporter Framework](#4.3).

**Sources**: [README.md:3-159](), [srcbindiff.py:1-205]()

## Overview

The `srcbindiff.py` tool operates in two primary modes corresponding to the two-phase source processing workflow:

1. **Project Creation Mode** (`-create`): Discovers source files in a directory tree and generates a `sbd.project` configuration file
2. **Export Mode** (`-export`): Parses source files according to the project configuration and exports extracted features to a SQLite database

The tool serves as a wrapper around the Clang-based exporter infrastructure, managing project configuration and orchestrating the export process. It is designed to work with partial or non-compilable source code, making it suitable for analyzing incomplete code bases or code for platforms not available to the analyst.

**Sources**: [README.md:42-119](), [srcbindiff.py:44-132]()

## Command-Line Interface

### Usage Syntax

```
srcbindiff.py <options>
```

### Available Options

| Option | Description |
|--------|-------------|
| `-create` / `-c` | Create a new project file in the current directory and automatically discover source files |
| `-export` / `-e` | Export the current project to a SQLite database using the Clang parser |
| `-project <file>` | Specify an alternative project filename (default: `sbd.project`) |
| `-clang` | Use Clang Python bindings to parse source files (default and only supported option) |
| `--no-parallel` | Disable parallel processing (useful for small code bases or debugging) |
| `--profile-export` / `-p` | Execute export with profiling instrumentation and display timing data |
| `--analyze-headers` | Include header files (`.h`, `.hpp`) in the analysis in addition to source files |
| `-test` / `-t` | Test for availability of the Clang Python bindings |
| `-help` / `-h` | Display usage information |

**Sources**: [srcbindiff.py:134-155]()

## Two-Mode Operation Workflow

```mermaid
flowchart TD
    Start["User invokes srcbindiff.py"]
    
    subgraph CreateMode["Create Mode (-create)"]
        C1["CSBDProject.__init__()"]
        C2["create_project(path, project_file)"]
        C3["os.walk() - Discover source files"]
        C4["resolve_clang_includes() - Find Clang headers"]
        C5["ConfigParser - Generate sbd.project"]
        C6["Write default sections:<br/>GENERAL, PROJECT, FILES"]
    end
    
    subgraph ExportMode["Export Mode (-export)"]
        E1["CSBDExporter.__init__(cfg_file, parallel)"]
        E2["CSBDExporter.export(use_clang)"]
        E3["CClangExporter(cfg_file)"]
        E4["exporter.export() or<br/>exporter.export_parallel()"]
        E5["SQLite database created"]
    end
    
    Start -->|"-create"| C1
    C1 --> C2
    C2 --> C3
    C2 --> C4
    C3 --> C5
    C4 --> C5
    C5 --> C6
    C6 --> ProjectFile["sbd.project file written"]
    
    Start -->|"-export"| E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> E5
    E5 --> Output["project-name.sqlite"]
    
    ProjectFile -.->|"User edits/reviews"| E1
    
    style C2 fill:#f9f9f9
    style E2 fill:#f9f9f9
    style ProjectFile fill:#e1f5ff
    style Output fill:#e1f5ff
```

**Diagram: Two-Mode Operation Flow**

This diagram illustrates the two distinct operational modes of `srcbindiff.py`. The create mode walks the directory tree and generates configuration, while the export mode consumes that configuration to produce the SQLite database.

**Sources**: [srcbindiff.py:50-105](), [srcbindiff.py:108-132](), [README.md:44-117]()

## CSBDProject Class - Project Creation

The `CSBDProject` class implements the project creation functionality, responsible for discovering source files and generating the `sbd.project` configuration file.

### Class Structure

```mermaid
classDiagram
    class CSBDProject {
        +bool analyze_headers
        +__init__()
        +resolve_clang_includes() str
        +create_project(path, project_file) bool
    }
    
    class ConfigParser {
        <<stdlib>>
        +add_section(name)
        +set(section, option, value)
        +write(fileobj)
    }
    
    class os_walk {
        <<stdlib>>
        +walk(path, topdown)
    }
    
    CSBDProject --> ConfigParser : "uses"
    CSBDProject --> os_walk : "uses for file discovery"
    
    note for CSBDProject "Located in srcbindiff.py:50-105"
```

**Diagram: CSBDProject Class Architecture**

**Sources**: [srcbindiff.py:50-105]()

### Project Creation Process

The `create_project()` method implements the following workflow:

1. **Validation**: Checks if project file already exists to prevent overwriting [srcbindiff.py:60-62]()
2. **Clang Configuration**: Resolves Clang include paths by executing `clang -print-file-name=include` [srcbindiff.py:54-57]()
3. **Section Generation**: Creates three configuration sections using `ConfigParser`:
   - **GENERAL**: Clang-specific settings (include paths, inline handling)
   - **PROJECT**: Build flags, output filenames, formatting commands
   - **FILES**: Discovered source files with enable/disable flags
4. **File Discovery**: Recursively walks directory tree using `os.walk()` [srcbindiff.py:91-97]()
5. **File Filtering**: Applies `is_source_file()` and optionally `is_header_file()` predicates [srcbindiff.py:93]()

### Generated Project File Structure

The project file uses the INI format with three sections:

```ini
[GENERAL]
includes = /path/to/clang/include
inlines = 0

[PROJECT]
cflags = -Iproject_dir -Iproject_dir/include
cxxflags = -Iproject_dir -Iproject_dir/include
export-file = project-name.sqlite
export-header = project-name-exported.h
export-indent = clang-format -i

[FILES]
src/file1.c = 1
src/file2.cpp = 1
include/header.h = 1
```

The numeric values in the `[FILES]` section control whether each file is enabled (`1`) or disabled (`0`) for export. Users typically edit this section to exclude test files, examples, or platform-specific code.

**Sources**: [srcbindiff.py:64-103](), [README.md:54-81]()

## CSBDExporter Class - Database Export

The `CSBDExporter` class orchestrates the export process, delegating to `CClangExporter` for actual parsing and feature extraction.

### Class Structure and Delegation

```mermaid
flowchart LR
    subgraph srcbindiff["srcbindiff.py"]
        CSBDExporter["CSBDExporter"]
        Init["__init__(cfg_file, parallel)"]
        Export["export(use_clang)"]
    end
    
    subgraph clang_exporter["exporters/clang_exporter.py"]
        CClangExporter["CClangExporter"]
        ExportMethod["export() / export_parallel()"]
    end
    
    subgraph output["Output"]
        SQLite["project.sqlite database"]
        Stats["warnings/errors/fatals count"]
    end
    
    CSBDExporter --> Init
    CSBDExporter --> Export
    
    Export -->|"if has_clang"| CClangExporter
    Export -->|"raises Exception if no clang"| Error["Exception: Python CLang<br/>bindings aren't installed"]
    
    CClangExporter --> ExportMethod
    ExportMethod -->|"parallel=False"| SQLite
    ExportMethod -->|"parallel=True"| SQLite
    ExportMethod --> Stats
    
    style CSBDExporter fill:#f9f9f9
    style CClangExporter fill:#f9f9f9
```

**Diagram: CSBDExporter Delegation Pattern**

The `CSBDExporter` acts as a thin wrapper that validates Clang availability and configures the `CClangExporter` instance with parallel processing settings.

**Sources**: [srcbindiff.py:108-132]()

### Export Process Flow

1. **Initialization**: Create `CSBDExporter` with configuration file path and parallel flag [srcbindiff.py:109-111]()
2. **Dependency Check**: Verify `has_clang` flag; raise exception if Clang bindings unavailable [srcbindiff.py:115-116]()
3. **Exporter Instantiation**: Create `CClangExporter` instance with project configuration [srcbindiff.py:117]()
4. **Parallel Configuration**: Set parallel processing mode on exporter [srcbindiff.py:118]()
5. **Execution**: Call either `export()` or `export_parallel()` based on configuration [srcbindiff.py:121-124]()
6. **Error Reporting**: Display warning/error/fatal counts after completion [srcbindiff.py:129-131]()

### Parallel vs Sequential Processing

The tool supports two processing modes controlled by the `--no-parallel` flag:

| Mode | Method | Characteristics |
|------|--------|----------------|
| Parallel (default) | `export_parallel()` | Uses thread pool for concurrent file processing; faster for large code bases |
| Sequential | `export()` | Processes files one at a time; simpler debugging; faster for small projects |

The parallel mode is implemented in the `CClangExporter` class (see [Clang Exporter](#4.2) for details).

**Sources**: [srcbindiff.py:121-124](), [srcbindiff.py:192]()

## Main Entry Point and Argument Processing

The `main()` function processes command-line arguments sequentially, allowing multiple operations in a single invocation:

```mermaid
flowchart TD
    Start["main() entry"]
    Init["Initialize defaults:<br/>use_clang=True<br/>project_file='sbd.project'<br/>parallel=True<br/>analyze_headers=False"]
    
    Loop["for arg in sys.argv"]
    
    CheckCreate{"-create or -c?"}
    CheckExport{"-export or -e?"}
    CheckProject{"-project?"}
    CheckProfile{"-p or --profile-export?"}
    CheckNoParallel{"--no-parallel?"}
    CheckHeaders{"--analyze-headers?"}
    CheckTest{"-test or -t?"}
    CheckHelp{"-help or -h?"}
    
    DoCreate["CSBDProject()<br/>.create_project()"]
    DoExport["CSBDExporter()<br/>.export()"]
    DoProfile["cProfile.Profile()<br/>profiler.runcall()"]
    SetProject["next_project_name=True"]
    SetParallel["parallel=False"]
    SetHeaders["analyze_headers=True"]
    ShowTest["print has_clang status"]
    ShowHelp["usage()"]
    
    Start --> Init
    Init --> Loop
    
    Loop --> CheckCreate
    CheckCreate -->|Yes| DoCreate
    CheckCreate -->|No| CheckExport
    
    CheckExport -->|Yes| DoExport
    CheckExport -->|No| CheckProject
    
    CheckProject -->|Yes| SetProject
    CheckProject -->|No| CheckProfile
    
    CheckProfile -->|Yes| DoProfile
    CheckProfile -->|No| CheckNoParallel
    
    CheckNoParallel -->|Yes| SetParallel
    CheckNoParallel -->|No| CheckHeaders
    
    CheckHeaders -->|Yes| SetHeaders
    CheckHeaders -->|No| CheckTest
    
    CheckTest -->|Yes| ShowTest
    CheckTest -->|No| CheckHelp
    
    CheckHelp -->|Yes| ShowHelp
    CheckHelp -->|No| NextArg["Next argument"]
    
    DoCreate --> NextArg
    DoExport --> NextArg
    DoProfile --> NextArg
    SetProject --> NextArg
    SetParallel --> NextArg
    SetHeaders --> NextArg
    ShowTest --> NextArg
    ShowHelp --> NextArg
    
    NextArg --> Loop
    
    style DoCreate fill:#e1f5ff
    style DoExport fill:#e1f5ff
    style DoProfile fill:#e1f5ff
```

**Diagram: Command-Line Argument Processing Flow**

**Sources**: [srcbindiff.py:158-199]()

### Special Features

#### Profiling Support

The `--profile-export` option uses Python's `cProfile` module to instrument the export process:

```python
# From srcbindiff.py:183-188
import cProfile
profiler = cProfile.Profile()
exporter = CSBDExporter(project_file, parallel)
profiler.runcall(exporter.export, (use_clang,))
profiler.print_stats(sort="time")
```

This displays timing statistics for performance analysis, useful for optimizing large exports.

#### Colorized Output

The tool optionally uses the `colorama` library for colored terminal output if available [srcbindiff.py:30-35]():

- Banner text displayed in bright style
- Graceful degradation if colorama not installed
- Cross-platform color support (Windows, Linux, macOS)

**Sources**: [srcbindiff.py:30-35](), [srcbindiff.py:136-138](), [srcbindiff.py:183-188]()

## File Discovery and Filtering

### Source File Detection

The project creation process uses utility functions from `exporters.base_support` to identify eligible source files:

```mermaid
graph TB
    Walk["os.walk(path, topdown=False)"]
    
    subgraph Filtering["File Filtering Logic"]
        IsSource["is_source_file(name)"]
        IsHeader["is_header_file(name)"]
        HeaderFlag{"analyze_headers<br/>enabled?"}
    end
    
    subgraph Results["Classification"]
        Include["Add to [FILES] section<br/>with enabled=1"]
        Skip["Ignore file"]
    end
    
    Walk --> ForEachFile["For each file in tree"]
    ForEachFile --> IsSource
    
    IsSource -->|True| Include
    IsSource -->|False| HeaderFlag
    
    HeaderFlag -->|Yes| IsHeader
    HeaderFlag -->|No| Skip
    
    IsHeader -->|True| Include
    IsHeader -->|False| Skip
    
    style Include fill:#e1f5ff
    style Skip fill:#ffe1e1
```

**Diagram: File Discovery and Filtering Algorithm**

By default, only source files (`.c`, `.cpp`, `.cc`, `.m`, etc.) are included. The `--analyze-headers` flag extends this to include header files (`.h`, `.hpp`), which is useful for macro extraction.

**Sources**: [srcbindiff.py:28](), [srcbindiff.py:91-97](), [srcbindiff.py:193-194]()

### Path Normalization

File paths are normalized for cross-platform compatibility:

1. **Relative Paths**: All paths stored relative to project directory [srcbindiff.py:94]()
2. **Forward Slashes**: Windows backslashes converted to forward slashes [srcbindiff.py:81]()
3. **Space Handling**: Paths with spaces wrapped in quotes [srcbindiff.py:71-72](), [srcbindiff.py:95-96]()

This ensures project files are portable across different operating systems.

**Sources**: [srcbindiff.py:71-72](), [srcbindiff.py:79-81](), [srcbindiff.py:94-96]()

## Integration with Clang Exporter

The `srcbindiff.py` tool acts as the user-facing interface that delegates to the `CClangExporter` class:

```mermaid
flowchart LR
    subgraph User["User Interaction"]
        CLI["Command Line:<br/>srcbindiff.py -export"]
    end
    
    subgraph Wrapper["srcbindiff.py"]
        Main["main()"]
        CSBDExporter["CSBDExporter"]
        CheckClang{"has_clang<br/>available?"}
    end
    
    subgraph Exporter["exporters/clang_exporter.py"]
        CClangExporter["CClangExporter"]
        ParseConfig["Parse sbd.project"]
        ProcessFiles["Process each enabled file:<br/>- Parse with Clang<br/>- Extract AST features<br/>- Build callgraph<br/>- Extract constants"]
    end
    
    subgraph Output["Output Products"]
        DB["SQLite database:<br/>- functions table<br/>- callgraph table<br/>- constants table<br/>- definitions table"]
        Header["Exported header file:<br/>project-exported.h"]
    end
    
    CLI --> Main
    Main --> CSBDExporter
    CSBDExporter --> CheckClang
    CheckClang -->|Yes| CClangExporter
    CheckClang -->|No| Error["Raise Exception"]
    
    CClangExporter --> ParseConfig
    ParseConfig --> ProcessFiles
    ProcessFiles --> DB
    ProcessFiles --> Header
    
    style CSBDExporter fill:#f9f9f9
    style CClangExporter fill:#f9f9f9
    style DB fill:#e1f5ff
    style Header fill:#e1f5ff
```

**Diagram: Integration with CClangExporter**

The separation of concerns allows `srcbindiff.py` to focus on CLI parsing and project management while `CClangExporter` handles the complex AST parsing and feature extraction.

**Sources**: [srcbindiff.py:113-127](), [README.md:89-117]()

## Error Handling and Diagnostics

### Warning and Error Tracking

The `CSBDExporter.export()` method tracks compilation diagnostics from the Clang parser:

- **Warnings**: Non-fatal issues (e.g., type mismatches, unused variables)
- **Errors**: Compilation failures that don't prevent AST generation
- **Fatal Errors**: Complete parsing failures (e.g., missing headers)

After export completion, a summary is displayed [srcbindiff.py:129-131]():

```
7 warning(s), 2 error(s), 1 fatal error(s)
```

These counts come from the `exporter.warnings`, `exporter.errors`, and `exporter.fatals` attributes maintained by `CClangExporter`.

### Keyboard Interrupt Handling

The export process can be interrupted gracefully [srcbindiff.py:125-127]():

```python
try:
    if not self.parallel:
        exporter.export()
    else:
        exporter.export_parallel()
except KeyboardInterrupt:
    print("Aborted.")
    return
```

This allows users to cancel long-running exports (Ctrl+C) without corrupting the output database.

**Sources**: [srcbindiff.py:125-131]()

## Typical Usage Workflow

### Step 1: Create Project

```bash
$ cd /path/to/source/code
$ srcbindiff.py -create
Project file 'sbd.project' created.
```

This discovers all source files and generates `sbd.project` configuration.

### Step 2: Edit Project File

Open `sbd.project` in a text editor and:
- Remove test files and examples from `[FILES]` section by changing `1` to `0`
- Adjust `cflags` and `cxxflags` for platform-specific includes
- Modify `export-file` name if desired

### Step 3: Export to Database

```bash
$ srcbindiff.py -export
Using a total of 8 thread(s)
[+] CC src/file1.c -I...
[+] CC src/file2.c -I...
...
[+] Building definitions...
[+] Building the callgraphs...
[+] Building the constants table...
[+] Creating indexes...
```

This produces `project-name.sqlite` ready for matching in IDA Pro.

### Step 4: Use in IDA Pro

Load the generated SQLite database in IDA using the `sourceimp_ida.py` plugin (see [Import Plugin Overview](#8.1)).

**Sources**: [README.md:44-132]()

## Dependencies and Requirements

The `srcbindiff.py` tool requires the following dependencies:

| Dependency | Purpose | Required |
|------------|---------|----------|
| Python CLang bindings | AST parsing via libclang | Yes |
| libclang | C/C++ parsing engine | Yes |
| colorama | Colored terminal output | No (optional) |
| ConfigParser | INI file parsing | Yes (stdlib) |
| popen2 | Execute clang command | Yes (stdlib) |

The tool checks for Clang availability using the `has_clang` flag [srcbindiff.py:37-41]():

```python
try:
    from exporters import clang_exporter
    has_clang = True
except ImportError:
    has_clang = False
```

The `-test` option displays dependency availability:

```bash
$ srcbindiff.py -test
Has Clang Python Bindings: True
```

**Sources**: [srcbindiff.py:30-41](), [srcbindiff.py:189-190](), [README.md:22-40]()

## Constants and Configuration

### Default Values

| Constant | Value | Purpose |
|----------|-------|---------|
| `SBD_BANNER` | "Source To Binary Differ command line tool version 0.0.1" | Tool identification |
| `SBD_PROJECT_COMMENT` | "# Default Source-Binary-Differ project configuration" | Project file header comment |
| `DEFAULT_PROJECT_FILE` | "sbd.project" | Default project filename |

### Project File Defaults

The `create_project()` method generates these default settings:

- **includes**: Resolved from `clang -print-file-name=include`
- **inlines**: `0` (inline function handling)
- **cflags**: `-Iproject_dir -Iproject_dir/include`
- **cxxflags**: `-Iproject_dir -Iproject_dir/include`
- **export-file**: `<directory-name>.sqlite`
- **export-header**: `<directory-name>-exported.h`
- **export-indent**: `clang-format -i`

**Sources**: [srcbindiff.py:44-47](), [srcbindiff.py:64-86]()

## Summary

The `srcbindiff.py` command-line tool provides a straightforward interface for converting C/C++/Objective-C source code into feature-rich SQLite databases. Its two-mode operation (create and export) separates project configuration from the computationally intensive parsing process, allowing users to review and adjust settings before export. The tool's ability to handle partial and non-compilable code makes it particularly valuable for analyzing legacy codebases or cross-platform source code when target compilers are unavailable.

**Sources**: [srcbindiff.py:1-205](), [README.md:42-119]()

---

# Page: Clang Exporter

# Clang Exporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)

</details>



The Clang Exporter is the source code parsing subsystem that extracts features from C, C++, and Objective-C files using Clang's Abstract Syntax Tree (AST) API. It traverses parsed source code to identify functions, extract their characteristics (conditions, loops, switches, constants, callgraphs), and collect type definitions (structs, enums, typedefs). The extracted data is stored in the SQLite database schema defined by the base exporter framework.

This page focuses on the Clang-based implementation. For the base exporter framework and database operations, see [Base Exporter Framework](#4.3). For the command-line tool that invokes this exporter, see [srcbindiff.py Command-Line Tool](#4.1). For macro processing that enhances the extracted data, see [Macro Parser and Fuzzy Hashing](#4.4).

## Architecture Overview

The Clang Exporter consists of three primary classes that work together to parse source code and extract features:

```mermaid
graph TB
    subgraph "Clang Exporter Architecture"
        CClangExporter["CClangExporter<br/>(clang_exporter.py)"]
        CBaseExporter["CBaseExporter<br/>(base_support.py)"]
        CLangParser["CLangParser<br/>(clang_exporter.py)"]
        CCLangVisitor["CCLangVisitor<br/>(clang_exporter.py)"]
        CMacroExtractor["CMacroExtractor<br/>(simple_macro_parser.py)"]
        
        ClangIndex["clang.cindex.Index"]
        TranslationUnit["clang.cindex.TranslationUnit"]
        Cursor["clang.cindex.Cursor"]
        
        SQLiteDB[("SQLite Database<br/>functions table<br/>callgraph table<br/>constants table<br/>definitions table")]
    end
    
    CBaseExporter -->|"inherits"| CClangExporter
    CClangExporter -->|"creates"| CLangParser
    CClangExporter -->|"creates"| CCLangVisitor
    CClangExporter -->|"uses"| CMacroExtractor
    
    CLangParser -->|"creates"| ClangIndex
    ClangIndex -->|"parses to"| TranslationUnit
    TranslationUnit -->|"provides"| Cursor
    
    CLangParser -->|"visitor() traverses"| Cursor
    Cursor -->|"passed to"| CCLangVisitor
    
    CCLangVisitor -->|"extracts features"| Features["Function Features<br/>conditions, loops, switches<br/>constants, calls, globals"]
    
    CClangExporter -->|"writes to"| SQLiteDB
    CMacroExtractor -->|"enum definitions"| SQLiteDB
    Features -->|"via export_one()"| SQLiteDB
    
    ConfigFile["sbd.project<br/>Configuration"]
    ConfigFile -->|"read by"| CBaseExporter
```

**Diagram: Clang Exporter Class Architecture**

The architecture follows a visitor pattern where `CLangParser` traverses the Clang AST and `CCLangVisitor` extracts features from each node. `CClangExporter` orchestrates the process and persists results to the database.

**Sources:** [exporters/clang_exporter.py:1-666](), [exporters/base_support.py:211-310]()

## Main Components

### CClangExporter

`CClangExporter` is the main class that inherits from `CBaseExporter` and implements the source code export workflow. It is instantiated with a configuration file and manages the end-to-end export process.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `source_cache` | dict | Caches file contents to avoid repeated disk reads |
| `global_variables` | set | Tracks global variable names for reference analysis |
| `header_files` | list | Records processed header files |
| `src_definitions` | list | Accumulates type definitions for database storage |

Key methods:

- **`export_one(filename, args, is_c)`** [exporters/clang_exporter.py:552-666]() - Main entry point that parses a single source file and extracts all features
- **`get_function_source(cursor)`** [exporters/clang_exporter.py:382-392]() - Extracts source code text for a function using extent information
- **`get_prototype(cursor)`** [exporters/clang_exporter.py:394-404]() - Constructs function prototype string from Clang cursor
- **`strip_macros(filename)`** [exporters/clang_exporter.py:406-414]() - Fallback mechanism that strips problematic macros when parsing fails
- **`parse_struct(element)`** [exporters/clang_exporter.py:474-497]() - Extracts struct definitions including anonymous structures
- **`parse_typedef(element)`** [exporters/clang_exporter.py:499-513]() - Extracts typedef declarations including function pointers
- **`parse_enum(element)`** [exporters/clang_exporter.py:515-550]() - Extracts enum definitions with member values

**Sources:** [exporters/clang_exporter.py:373-666]()

### CLangParser

`CLangParser` wraps Clang's Python bindings to parse source files and provide AST traversal capabilities. It handles both file and buffer-based parsing.

```mermaid
graph LR
    SourceFile["Source File<br/>.c/.cpp/.m"]
    CLangParser["CLangParser"]
    ClangIndex["clang.cindex.Index"]
    TU["TranslationUnit<br/>(self.tu)"]
    Diagnostics["Diagnostics<br/>warnings/errors/fatals"]
    Cursor["AST Cursor<br/>(self.tu.cursor)"]
    
    SourceFile -->|"parse(src, args)"| CLangParser
    CLangParser -->|"Index.create()"| ClangIndex
    ClangIndex -->|"parse()"| TU
    TU -->|"diagnostics"| Diagnostics
    TU -->|"cursor"| Cursor
    
    Diagnostics -->|"counts"| Stats["self.warnings<br/>self.errors<br/>self.fatals"]
    
    Cursor -->|"visitor(obj, cursor)"| Traversal["Recursive Traversal<br/>calls obj.visit_* methods"]
```

**Diagram: CLangParser Parsing Flow**

The parser maintains diagnostic counters and provides a generic `visitor()` method [exporters/clang_exporter.py:344-370]() that recursively traverses the AST and invokes visitor object methods based on cursor kind.

**Key attributes:**
- `index` - Clang index object
- `tu` - Translation unit (parsed AST)
- `diags` - Diagnostic messages from parsing
- `warnings`, `errors`, `fatals` - Counters for diagnostic severity

**Sources:** [exporters/clang_exporter.py:301-370]()

### CCLangVisitor

`CCLangVisitor` implements the visitor pattern to extract features from AST nodes. It contains multiple `visit_*` methods that are called automatically by `CLangParser.visitor()` based on the cursor kind.

```mermaid
graph TB
    Visitor["CCLangVisitor instance<br/>for function 'foo'"]
    
    subgraph "Extracted Features"
        Conditions["conditions: int<br/>Count of conditional expressions"]
        Loops["loops: int<br/>Count of loop constructs"]
        Switches["switches: list<br/>Switch cases and values"]
        Calls["calls: dict<br/>Function calls with counts"]
        Constants["constants: set<br/>Literal values"]
        Externals["externals: set<br/>String literals"]
        Indirects["indirects: list<br/>Indirect function calls"]
        Globals["globals_uses: set<br/>Global variable references"]
        Recursive["recursive: bool<br/>Self-referencing"]
    end
    
    Visitor --> Conditions
    Visitor --> Loops
    Visitor --> Switches
    Visitor --> Calls
    Visitor --> Constants
    Visitor --> Externals
    Visitor --> Indirects
    Visitor --> Globals
    Visitor --> Recursive
    
    VisitMethods["visit_IF_STMT()<br/>visit_FOR_STMT()<br/>visit_WHILE_STMT()<br/>visit_DO_STMT()<br/>visit_SWITCH_STMT()<br/>visit_CALL_EXPR()<br/>visit_LITERAL()<br/>visit_BINARY_OPERATOR()<br/>visit_ENUM_DECL()<br/>visit_VAR_DECL()<br/>visit_DECL_REF_EXPR()"]
    
    VisitMethods -->|"update"| Visitor
```

**Diagram: CCLangVisitor Feature Extraction**

The visitor pattern allows flexible feature extraction by defining visit methods for specific AST node types. The `CLangParser.visitor()` method [exporters/clang_exporter.py:344-370]() automatically dispatches to the appropriate `visit_*` method based on the cursor kind.

**Key visitor methods:**

| Method | Node Type | Action |
|--------|-----------|--------|
| `visit_IF_STMT` | `CursorKind.IF_STMT` | Counts conditions by parsing parentheses and logical operators |
| `visit_FOR_STMT`, `visit_WHILE_STMT`, `visit_DO_STMT` | Loop statements | Increments loop counter |
| `visit_SWITCH_STMT` | `CursorKind.SWITCH_STMT` | Extracts case values and counts by parsing tokens |
| `visit_CALL_EXPR` | `CursorKind.CALL_EXPR` | Records function calls, detects recursion and indirect calls |
| `visit_LITERAL` | Literal expressions | Extracts constants and string externals |
| `visit_BINARY_OPERATOR` | `CursorKind.BINARY_OPERATOR` | Counts conditional operators |
| `visit_ENUM_DECL` | `CursorKind.ENUM_DECL` | Builds enum value mappings |
| `visit_VAR_DECL`, `visit_PARM_DECL` | Variable declarations | Tracks local variables |
| `visit_DECL_REF_EXPR` | Variable references | Identifies global variable usage |

**Sources:** [exporters/clang_exporter.py:105-299]()

## Export Workflow

The export process follows a multi-stage workflow:

```mermaid
flowchart TD
    Start["export_one(filename, args, is_c)"]
    
    Parse["CLangParser.parse(filename, args)"]
    CheckErrors{"Errors or<br/>Fatals?"}
    CountThings["Count discovered elements"]
    CheckCount{"things == 0?"}
    StripRetry["strip_macros(filename)<br/>parser.parse_buffer()"]
    
    ExtractMacros["CMacroExtractor.extract()<br/>Convert macros to enums"]
    
    IterateElements["for element in tu.cursor.get_children()"]
    CheckFile{"element.location.file<br/>in current dir?"}
    CheckKind{"element.kind"}
    
    TypeDef["Extract Type Definition<br/>parse_struct()<br/>parse_enum()<br/>parse_typedef()"]
    GlobalVar["Record Global Variable"]
    Function["Process Function"]
    
    CreateVisitor["CCLangVisitor(element.spelling)"]
    TraverseAST["parser.visitor(obj, element)"]
    GetSource["get_function_source()<br/>get_prototype()"]
    
    InsertDB["INSERT INTO functions<br/>with all extracted features"]
    
    Start --> Parse
    Parse --> CheckErrors
    CheckErrors -->|"Yes"| CountThings
    CheckErrors -->|"No"| ExtractMacros
    CountThings --> CheckCount
    CheckCount -->|"Yes"| StripRetry
    CheckCount -->|"No"| ExtractMacros
    StripRetry --> ExtractMacros
    
    ExtractMacros --> IterateElements
    IterateElements --> CheckFile
    CheckFile -->|"No (header)"| TypeDef
    CheckFile -->|"Yes (source)"| CheckKind
    
    CheckKind -->|"STRUCT/ENUM/TYPEDEF"| TypeDef
    CheckKind -->|"VAR_DECL"| GlobalVar
    CheckKind -->|"FUNCTION_DECL etc"| Function
    
    TypeDef --> IterateElements
    GlobalVar --> IterateElements
    
    Function --> CreateVisitor
    CreateVisitor --> TraverseAST
    TraverseAST --> GetSource
    GetSource --> InsertDB
    InsertDB --> IterateElements
    
    IterateElements -->|"Done"| End["Return"]
```

**Diagram: export_one() Workflow**

The workflow includes error recovery: if parsing fails and no elements are discovered, the exporter strips macros and retries [exporters/clang_exporter.py:567-575](). This fallback mechanism handles source files with problematic macro definitions.

**Sources:** [exporters/clang_exporter.py:552-666]()

## Feature Extraction Details

### Conditional Counting

The `visit_IF_STMT` method [exporters/clang_exporter.py:188-216]() counts conditions by parsing tokens within the IF statement's condition expression:

```mermaid
graph LR
    IFStmt["IF_STMT node"]
    ParseTokens["Parse tokens<br/>track parentheses"]
    CountConds["Count conditions"]
    
    IFStmt --> ParseTokens
    ParseTokens -->|"first '('"| InitCond["tmp_conds = 1"]
    ParseTokens -->|"'||' or '&&'"| IncCond["tmp_conds += 1"]
    ParseTokens -->|"closing ')' at level 0"| CountConds
    CountConds -->|"self.conditions += tmp_conds"| Result
```

**Diagram: Condition Counting Logic**

The algorithm handles nested parentheses and correctly counts compound conditions separated by logical operators. Binary operators in `visit_BINARY_OPERATOR` [exporters/clang_exporter.py:278-286]() also increment the condition count when they are comparison operators.

**Sources:** [exporters/clang_exporter.py:188-216](), [exporters/clang_exporter.py:278-286]()

### Switch Statement Analysis

The `visit_SWITCH_STMT` method [exporters/clang_exporter.py:249-276]() extracts switch cases by parsing tokens:

```mermaid
flowchart TD
    SwitchStmt["SWITCH_STMT node"]
    InitVars["cases = set()<br/>default = 0<br/>next_case = False"]
    
    IterateTokens["for token in cursor.get_tokens()"]
    CheckKeyword{"token.kind ==<br/>KEYWORD?"}
    
    CaseKeyword{"token.spelling<br/>== 'case'?"}
    DefaultKeyword{"token.spelling<br/>== 'default'?"}
    
    SetFlag["next_case = True"]
    SetDefault["default = 1"]
    
    CheckLiteral{"token.kind ==<br/>LITERAL and<br/>next_case?"}
    AddCase["cases.add(token.spelling)<br/>next_case = False"]
    
    Finish["self.switches.append(<br/>[len(cases) + default, list(cases)]<br/>)"]
    
    SwitchStmt --> InitVars
    InitVars --> IterateTokens
    IterateTokens --> CheckKeyword
    
    CheckKeyword -->|"Yes"| CaseKeyword
    CheckKeyword -->|"No"| CheckLiteral
    
    CaseKeyword -->|"Yes"| SetFlag
    CaseKeyword -->|"No"| DefaultKeyword
    
    DefaultKeyword -->|"Yes"| SetDefault
    DefaultKeyword -->|"No"| IterateTokens
    
    SetFlag --> IterateTokens
    SetDefault --> IterateTokens
    
    CheckLiteral -->|"Yes"| AddCase
    CheckLiteral -->|"No"| IterateTokens
    
    AddCase --> IterateTokens
    
    IterateTokens -->|"Done"| Finish
```

**Diagram: Switch Statement Parsing**

The method stores both the total case count (including default) and the specific case values as a list. Case values are stored in a set to automatically handle duplicate cases [exporters/clang_exporter.py:273-274]().

**Sources:** [exporters/clang_exporter.py:249-276]()

### Function Call Detection

The `visit_CALL_EXPR` method [exporters/clang_exporter.py:218-234]() detects function calls and identifies special cases:

| Feature | Detection Method | Storage |
|---------|------------------|---------|
| **Regular call** | `cursor.spelling` | Incremented in `self.calls` dict |
| **Recursive call** | `cursor.spelling == self.name` | `self.recursive = True` |
| **Indirect call** | First token spelling differs from cursor spelling | Added to `self.indirects` list |

The indirect call detection [exporters/clang_exporter.py:223-228]() catches function pointer calls where the actual token differs from the resolved function name.

**Sources:** [exporters/clang_exporter.py:218-234]()

### Constant and Literal Extraction

The `visit_LITERAL` method [exporters/clang_exporter.py:133-161]() processes different literal types:

- **Floating point**: Strips 'f' suffix before storing
- **String literals**: Extracts printable value and adds to `externals` set
- **Integer literals**: Evaluates using `SimpleEval` to resolve macro-based constants

The method calls `simple_eval()` from the SimpleEval module [exporters/clang_exporter.py:157]() to safely evaluate constant expressions. This handles cases where integer literals reference macros that have been preprocessed.

**Sources:** [exporters/clang_exporter.py:133-161](), [exporters/base_support.py:114-126]()

### Global Variable Tracking

Global variable usage is tracked through two visitor methods:

1. **`visit_VAR_DECL`** and **`visit_PARM_DECL`** [exporters/clang_exporter.py:288-292]() - Record local variable names
2. **`visit_DECL_REF_EXPR`** [exporters/clang_exporter.py:294-298]() - Check if referenced variable is not local, then mark as global usage

The visitor maintains a `local_vars` set and compares against it when encountering variable references. If a reference is not in `local_vars` but is in the `global_variables` set (populated by `CClangExporter`), it's recorded as a global variable usage [exporters/clang_exporter.py:295-298]().

**Sources:** [exporters/clang_exporter.py:288-298](), [exporters/clang_exporter.py:620-622]()

## Type Definition Extraction

Type definitions (structs, enums, typedefs) are extracted during the main element iteration and stored in the `definitions` table. The exporter also generates a C header file containing all definitions.

### Struct Processing

The `parse_struct` method [exporters/clang_exporter.py:474-497]() handles struct declarations:

- **Forward declarations**: Detected when children count is zero, generates `struct name;`
- **Full definitions**: Reconstructs struct source from tokens, handling anonymous structs
- **Anonymous structs**: Detected by checking if type spelling contains "(anonymous"

Alternatively, `get_field` [exporters/clang_exporter.py:433-472]() provides recursive struct parsing that handles nested anonymous unions and structs within structs.

**Sources:** [exporters/clang_exporter.py:474-497](), [exporters/clang_exporter.py:433-472]()

### Enum Processing

The `parse_enum` method [exporters/clang_exporter.py:515-550]() extracts enum definitions including member values:

```mermaid
graph TD
    EnumNode["ENUM_DECL node"]
    CheckAnon{"Anonymous enum?"}
    SetName["enum_name = type.spelling"]
    EmptyName["enum_name = ''"]
    
    BuildHeader["Build 'enum name {'"]
    
    IterKids["for kid in enum.get_children()"]
    CheckValue{"Has explicit<br/>value?"}
    
    WithValue["Append 'name = value,'"]
    WithoutValue["Append 'name,'"]
    
    StripComma["Strip trailing comma<br/>from last member"]
    CloseEnum["Append '};'"]
    
    EnumNode --> CheckAnon
    CheckAnon -->|"No"| SetName
    CheckAnon -->|"Yes"| EmptyName
    
    SetName --> BuildHeader
    EmptyName --> BuildHeader
    
    BuildHeader --> IterKids
    IterKids --> CheckValue
    
    CheckValue -->|"Yes"| WithValue
    CheckValue -->|"No"| WithoutValue
    
    WithValue --> IterKids
    WithoutValue --> IterKids
    
    IterKids -->|"Done"| StripComma
    StripComma --> CloseEnum
```

**Diagram: Enum Extraction Process**

The method iterates through enum children and extracts both the member name and value (if explicitly specified) by examining tokens [exporters/clang_exporter.py:527-544]().

**Sources:** [exporters/clang_exporter.py:515-550]()

### Typedef Handling

The `parse_typedef` method [exporters/clang_exporter.py:499-513]() processes typedef declarations:

- **Simple typedefs**: Generated as `typedef typename name;`
- **Function pointer typedefs**: Detects " (*)(" pattern and reconstructs proper syntax

Function pointer typedef reconstruction [exporters/clang_exporter.py:505-511]() handles the complex syntax by splitting the underlying type string and reformatting it with the typedef name.

**Sources:** [exporters/clang_exporter.py:499-513]()

### Header File Generation

The `build_definitions` method in the base class [exporters/base_support.py:600-645]() generates a C header file from collected definitions:

1. Writes header comment with timestamp
2. Iterates through `src_definitions` list
3. Writes each definition to the file
4. Marks struct redefinitions with comments
5. Optionally runs an indent tool on the result

The generated header file path is specified in the configuration as `export-header` [exporters/base_support.py:604]().

**Sources:** [exporters/base_support.py:600-645](), [exporters/clang_exporter.py:586-615]()

## Database Storage

The exporter writes extracted data to the SQLite database schema. The main insertion occurs in `export_one` [exporters/clang_exporter.py:644-661]():

```mermaid
graph TD
    FunctionData["Extracted Function Data<br/>from CCLangVisitor"]
    
    InsertSQL["INSERT INTO functions"]
    
    Fields["Fields:<br/>ea (auto-increment)<br/>name<br/>prototype<br/>conditions<br/>constants, constants_json<br/>loops<br/>switchs, switchs_json<br/>calls<br/>externals<br/>filename, basename<br/>callees_json<br/>source<br/>recursive<br/>indirect<br/>globals<br/>inlined<br/>static"]
    
    JsonDump["json_dump() converts<br/>lists to JSON strings"]
    
    InsertRow["self.insert_row()<br/>via base class"]
    
    Parallel{"self.parallel?"}
    DirectInsert["cur.execute(sql, args)"]
    BufferInsert["Append to<br/>self.to_insert_rows"]
    
    FunctionData --> JsonDump
    JsonDump --> Fields
    Fields --> InsertSQL
    InsertSQL --> InsertRow
    
    InsertRow --> Parallel
    Parallel -->|"No"| DirectInsert
    Parallel -->|"Yes"| BufferInsert
```

**Diagram: Database Insertion Flow**

Key aspects of database storage:

| Field | Source | Format |
|-------|--------|--------|
| `name` | `obj.name` | String |
| `prototype` | `get_prototype(element)` | String (may be None) |
| `conditions` | `obj.conditions` | Integer count |
| `constants_json` | `json_dump(list(obj.constants))` | JSON array |
| `loops` | `obj.loops` | Integer count |
| `switchs_json` | `json_dump(list(obj.switches))` | JSON array of [count, values] |
| `callees_json` | `json_dump(obj.calls)` | JSON object mapping names to counts |
| `source` | `get_function_source(element)` | Full function source code text |
| `inlined` | `is_inline(element)` | Boolean (0/1) |
| `static` | `is_static(element)` | Boolean (0/1) |
| `basename` | `basename(filename).lower()` | Lowercase source filename |

The `json_dump` helper function [exporters/clang_exporter.py:101-102]() ensures consistent JSON serialization with `ensure_ascii=False` to preserve Unicode characters.

**Sources:** [exporters/clang_exporter.py:644-661](), [exporters/base_support.py:312-316]()

## Inline and Static Function Detection

Two helper functions detect function attributes that affect matching:

**`is_inline(cursor)`** [exporters/clang_exporter.py:67-79]() - Checks if function has inline specifiers by examining tokens before the opening brace:

```
INLINE_NAMES = ["inline", "__inline", "__inline__", "__forceinforce", "always_inline"]
```

**`is_static(cursor)`** [exporters/clang_exporter.py:82-88]() - Checks if the first token is "static"

These attributes are stored in the database [exporters/clang_exporter.py:659-660]() and used by the base class to generate inlined function variants [exporters/base_support.py:523-581]() for more accurate matching.

**Sources:** [exporters/clang_exporter.py:67-88](), [exporters/clang_exporter.py:659-660]()

## Macro Extraction Integration

The exporter integrates macro extraction by calling `CMacroExtractor` [exporters/clang_exporter.py:585-589]():

```python
extractor = CMacroExtractor()
enums = extractor.extract(filename)
for name in enums:
    if name != "" and len(enums[name]) > 0:
        self.src_definitions.append(["enum", name, enums[name]])
```

This extracts `#define` macros from the source file and uses fuzzy hashing to group related macros into logical enum definitions. See [Macro Parser and Fuzzy Hashing](#4.4) for details on this process.

**Sources:** [exporters/clang_exporter.py:585-589]()

## Error Handling and Recovery

The exporter implements several error handling strategies:

### Diagnostic Processing

All Clang diagnostics are processed and counted [exporters/clang_exporter.py:317-326](), [exporters/clang_exporter.py:333-342]():

- Warnings, errors, and fatals are accumulated in counters
- Each diagnostic is logged with file location and severity
- Counters are aggregated back to the parent `CClangExporter` instance

### Macro Stripping Fallback

When parsing fails and no elements are discovered, the exporter attempts recovery [exporters/clang_exporter.py:567-575]():

1. Checks if any elements were found (`things` counter)
2. If zero elements and errors occurred, calls `strip_macros(filename)`
3. Retries parsing with preprocessor directives stripped (except `#include`)
4. This handles cases where problematic macros prevent Clang parsing

The `strip_macros` method [exporters/clang_exporter.py:406-414]() comments out lines starting with `#` (except includes), allowing basic parsing of files with non-standard macro syntax.

### Parallel Execution Error Isolation

When running in parallel mode [exporters/base_support.py:318-336](), exceptions in individual files are caught and logged without stopping the overall export. Fatal errors are counted and reported at the end.

**Sources:** [exporters/clang_exporter.py:317-326](), [exporters/clang_exporter.py:567-575](), [exporters/clang_exporter.py:406-414]()

## Configuration and Arguments

The exporter receives compilation arguments from the base class [exporters/base_support.py:339-347]():

- **C files**: Use `cflags` from configuration
- **C++ files**: Use `cxxflags` from configuration  
- **Objective-C files**: Use `cflags` (same as C)
- **Include paths**: `-I` flag added from `includes` configuration

Arguments are parsed using `shlex.split()` to properly handle quoted strings and spaces in paths.

**Sources:** [exporters/base_support.py:339-367]()

---

# Page: Base Exporter Framework

# Base Exporter Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)

</details>



This document describes the common infrastructure used by all source code exporters in Pigaios. The Base Exporter Framework provides database management, parallel processing, utility functions, and post-processing logic that is shared across different exporter implementations. For information about the specific Clang-based source code exporter that uses this framework, see [Clang Exporter](#4.2).

## Overview

The Base Exporter Framework is implemented in [exporters/base_support.py]() and provides the foundational infrastructure for extracting features from source code and storing them in a SQLite database. The framework handles:

- SQLite database schema creation and management
- Multi-threaded database access for parallel processing
- Parallel file processing using Python multiprocessing
- Post-processing operations (callgraph construction, inline function variants, index creation)
- Utility functions for file type detection, constant filtering, and logging

The main class `CBaseExporter` is designed to be extended by specific exporter implementations (such as `CClangExporter`), which implement the actual feature extraction logic in the `export_one()` method.

**Sources:** [exporters/base_support.py:1-50](), [exporters/clang_exporter.py:373-376]()

## CBaseExporter Class Architecture

```mermaid
classDiagram
    class CBaseExporter {
        +cfg_file: str
        +config: ConfigParser
        +db: dict
        +filename: str
        +parallel: bool
        +warnings: int
        +errors: int
        +fatals: int
        +header_files: list
        +src_definitions: list
        +to_insert_rows: list
        +__init__(cfg_file)
        +get_db() sqlite3.Connection
        +create_schema(filename, remove) sqlite3.Connection
        +insert_row(sql, args, cur)
        +export()
        +export_parallel()
        +do_export_one(args_list)
        +export_one(filename, args, is_c)*
        +final_steps()
        +build_callgraphs(cur)
        +build_inlines(cur)
        +build_constants_list(cur)
        +build_definitions(cur)
        +create_indexes(cur)
        +get_function_data(func, cur)
        +mix_json(j1, j2)
        +create_inline(cur, func, per)
    }
    
    class CClangExporter {
        +source_cache: dict
        +global_variables: set
        +export_one(filename, args, is_c)
        +get_function_source(cursor)
        +get_prototype(cursor)
        +parse_struct(element)
        +parse_typedef(element)
        +parse_enum(element)
    }
    
    class ConfigParser {
        <<stdlib>>
    }
    
    class sqlite3 {
        <<stdlib>>
    }
    
    CBaseExporter --> ConfigParser : reads config from
    CBaseExporter --> sqlite3 : manages database
    CClangExporter --|> CBaseExporter : extends
```

The `CBaseExporter` class serves as an abstract base class that defines the export workflow. Concrete exporters like `CClangExporter` inherit from it and implement the `export_one()` method to perform language-specific feature extraction.

**Sources:** [exporters/base_support.py:211-224](), [exporters/clang_exporter.py:373-381]()

## Database Management

### Schema Structure

The base exporter creates a SQLite database with four main tables that store extracted features:

| Table Name | Purpose | Key Columns |
|------------|---------|-------------|
| `functions` | Stores function metadata and features | `id`, `name`, `filename`, `prototype`, `conditions`, `loops`, `switchs`, `calls`, `constants_json`, `callees_json` |
| `callgraph` | Stores caller-callee relationships | `caller`, `callee` (function IDs) |
| `constants` | Stores individual constants per function | `func_id`, `constant` |
| `definitions` | Stores type definitions (structs, enums, typedefs) | `type`, `name`, `source` |

**Sources:** [exporters/base_support.py:250-295]()

### Multi-Threaded Database Access

The framework uses a per-thread database connection pattern to support parallel processing:

```mermaid
graph TB
    subgraph "Database Connection Management"
        A["get_db()"] --> B{"Check thread ID"}
        B --> C["pid-tid key:<br/>'%d-%d' % (pid, tid)"]
        C --> D{"Connection exists<br/>in self.db[ident]?"}
        D -->|No| E["create_schema(filename)<br/>Create new connection"]
        D -->|Yes| F["Return existing<br/>connection"]
        E --> F
    end
    
    subgraph "Connection Dictionary"
        G["self.db = {}<br/>Key: 'pid-tid'<br/>Value: sqlite3.Connection"]
    end
    
    F --> G
```

Each thread or process gets its own database connection identified by a combination of process ID and thread ID. This prevents SQLite threading issues during parallel export.

**Sources:** [exporters/base_support.py:225-232](), [exporters/base_support.py:234-246]()

### Schema Creation Details

The `create_schema()` method initializes the database structure:

```mermaid
sequenceDiagram
    participant Caller
    participant create_schema
    participant SQLite
    
    Caller->>create_schema: create_schema(filename, remove=True)
    
    alt remove=True
        create_schema->>SQLite: Remove existing file
    end
    
    create_schema->>SQLite: Connect to database
    Note over create_schema,SQLite: isolation_level=None (autocommit)<br/>check_same_thread=False
    
    create_schema->>SQLite: CREATE TABLE functions
    create_schema->>SQLite: CREATE TABLE callgraph
    create_schema->>SQLite: CREATE TABLE constants
    create_schema->>SQLite: CREATE TABLE definitions
    create_schema->>SQLite: CREATE UNIQUE INDEX idx_callgraph
    create_schema->>SQLite: CREATE TABLE version
    create_schema->>SQLite: INSERT version 'Pigaios Source Exporter 1.1'
    
    create_schema-->>Caller: Return connection
```

**Sources:** [exporters/base_support.py:234-310]()

## Parallel Processing Architecture

### Export Modes

The framework supports two export modes:

1. **Sequential Export** (`export()`) - Processes files one by one in the main thread
2. **Parallel Export** (`export_parallel()`) - Uses multiprocessing to process files concurrently

**Parallel Processing Flow:**

```mermaid
graph TB
    subgraph "Main Process"
        A["export_parallel()"] --> B["Read config files<br/>from [FILES] section"]
        B --> C["Build pool_args list:<br/>(filename, args, is_c)"]
        C --> D["Manager.list()<br/>to_insert_rows<br/>header_files<br/>src_definitions"]
        D --> E["Pool(cpu_count())"]
        E --> F["pool.map(do_export_one)"]
    end
    
    subgraph "Worker Processes"
        W1["Worker 1<br/>do_export_one()"]
        W2["Worker 2<br/>do_export_one()"]
        W3["Worker N<br/>do_export_one()"]
    end
    
    F --> W1
    F --> W2
    F --> W3
    
    W1 --> G["export_one()<br/>Parse & extract features"]
    W2 --> G
    W3 --> G
    
    G --> H["insert_row()<br/>Append to shared list"]
    
    H --> I["Collect all rows"]
    I --> J["executemany()<br/>Batch insert"]
    J --> K["final_steps()"]
```

The parallel mode uses Python's `multiprocessing.Pool` to distribute file processing across CPU cores, collecting all database insertions in a shared `Manager.list()` and performing a bulk insert at the end.

**Sources:** [exporters/base_support.py:338-399]()

### Row Insertion Strategy

The `insert_row()` method adapts based on execution mode:

| Mode | Strategy | Implementation |
|------|----------|----------------|
| Sequential (`self.parallel=False`) | Direct execution | `cur.execute(sql, args)` immediately |
| Parallel (`self.parallel=True`) | Deferred batch insert | Append to `self.to_insert_rows` for later `executemany()` |

**Sources:** [exporters/base_support.py:312-316](), [exporters/base_support.py:386-392]()

## Export Pipeline

### File Processing Workflow

```mermaid
flowchart TD
    START["Start Export"] --> MODE{"Export Mode?"}
    
    MODE -->|Sequential| SEQ["export()"]
    MODE -->|Parallel| PAR["export_parallel()"]
    
    SEQ --> LOOP1["For each enabled file<br/>in config [FILES]"]
    LOOP1 --> DET1["Detect file type:<br/>is_c_source()<br/>is_objc_source()"]
    DET1 --> ARG1["Build args:<br/>c_args or cpp_args"]
    ARG1 --> EXP1["export_one(filename, args, is_c)"]
    EXP1 --> LOOP1
    
    PAR --> LOOP2["Build pool_args<br/>for all files"]
    LOOP2 --> POOL["Pool.map(do_export_one)"]
    POOL --> DET2["Each worker:<br/>Detect file type"]
    DET2 --> EXP2["export_one(filename, args, is_c)"]
    EXP2 --> COLLECT["Collect to_insert_rows"]
    COLLECT --> BATCH["executemany() bulk insert"]
    
    EXP1 --> FINAL["final_steps()"]
    BATCH --> FINAL
    
    FINAL --> BUILD_DEF["build_definitions()"]
    BUILD_DEF --> BUILD_CG["build_callgraphs()"]
    BUILD_CG --> BUILD_CONST["build_constants_list()"]
    BUILD_CONST --> BUILD_INL["build_inlines()"]
    BUILD_INL --> CREATE_IDX["create_indexes()"]
    CREATE_IDX --> END["Export Complete"]
```

**Sources:** [exporters/base_support.py:661-695](), [exporters/base_support.py:338-399](), [exporters/base_support.py:647-659]()

## Post-Processing Operations

After all source files are processed, the framework performs five post-processing operations in `final_steps()`:

### 1. Build Definitions

Creates the `definitions` table from collected type definitions and optionally generates a header file:

```mermaid
graph LR
    A["self.src_definitions<br/>list of tuples:<br/>(type, name, source)"] --> B["INSERT INTO definitions"]
    B --> C{"export-header<br/>configured?"}
    C -->|Yes| D["Write header file<br/>with all definitions"]
    C -->|No| E["Skip header generation"]
    D --> F["Optional: Run indent<br/>formatter on header"]
```

**Sources:** [exporters/base_support.py:600-645]()

### 2. Build Callgraphs

Constructs caller-callee relationships by parsing the `callees_json` field:

```mermaid
sequenceDiagram
    participant BCG as build_callgraphs()
    participant DB as SQLite
    
    BCG->>DB: SELECT id, name, callees_json<br/>FROM functions WHERE calls > 0
    
    loop For each function with calls
        BCG->>BCG: Parse callees_json
        loop For each callee name
            BCG->>DB: SELECT id FROM functions<br/>WHERE name = callee
            alt Callee found
                BCG->>DB: INSERT INTO callgraph<br/>(caller, callee)
            else Callee not found
                BCG->>BCG: Skip (external function)
            end
        end
    end
```

The method ignores unique constraint violations, which can occur when the same call relationship is discovered multiple times.

**Sources:** [exporters/base_support.py:401-431]()

### 3. Build Constants List

Populates the `constants` table by extracting individual constants from `constants_json`:

```mermaid
graph TB
    A["SELECT id, constants_json<br/>FROM functions"] --> B["For each function"]
    B --> C["json_loads(constants_json)"]
    C --> D["For each constant in list"]
    D --> E{"len(constant) > 4?"}
    E -->|Yes| F["INSERT INTO constants<br/>(func_id, constant)"]
    E -->|No| G["Skip short constant"]
    F --> D
    G --> D
```

Only constants longer than 4 characters are stored in the separate table, presumably to filter out trivial constants.

**Sources:** [exporters/base_support.py:583-598]()

### 4. Build Inlines

Creates synthetic function variants that combine a function with its inline/static callees:

```mermaid
graph TB
    subgraph "Inline Function Generation"
        A["Query static/inlined<br/>functions from callgraph"] --> B["Group by caller:<br/>inlines[caller] = [callees]"]
        B --> C["all_combinations()<br/>Generate permutations"]
        C --> D{"Too many<br/>combinations?<br/>(> 10)"}
        D -->|No| E["For each combination"]
        D -->|Yes| F["Skip to prevent explosion"]
        E --> G["create_inline()<br/>Clone function + merge features"]
        G --> H["Name: original_with_inlines"]
        H --> I["Merge: conditions, constants,<br/>loops, switches, etc."]
    end
```

This operation creates variant functions that represent what the compiled code might look like if static or inline functions are actually inlined at the call site. The framework limits combinations to avoid combinatorial explosion.

**Sources:** [exporters/base_support.py:523-581](), [exporters/base_support.py:468-521]()

### 5. Create Indexes

Creates database indexes to optimize matching queries:

| Index Name | Table | Columns | Purpose |
|------------|-------|---------|---------|
| `idx_functions_01` | `functions` | `name`, `conditions`, `constants_json` | Attribute-based matching |
| `idx_functions_02` | `functions` | `conditions`, `constants_json` | Feature-based matching |
| `idx_functions_03` | `functions` | `basename` | Source file-based matching |

**Sources:** [exporters/base_support.py:433-441]()

## Utility Functions

### File Type Detection

The framework provides functions to classify source files:

| Function | Purpose | Extensions |
|----------|---------|------------|
| `is_source_file(arg)` | Check if C/C++/Objective-C source | `.c`, `.cc`, `.cpp`, `.cxx`, `.c++`, `.cp`, `.m` |
| `is_header_file(arg)` | Check if header file | `.h`, `.hpp` |
| `is_c_source(arg)` | Check if C source (or preprocessed) | `.c`, `.i` |
| `is_objc_source(arg)` | Check if Objective-C source | `.m` |

**Sources:** [exporters/base_support.py:47-84]()

### Constant Filtering

The `constant_filter()` function implements heuristics to exclude uninteresting constants:

```python
# Excludes:
# - Small values (< 0x1000)
# - -1 variations (0xFFFFFF00, etc.)
# - Single-bit flags (1 << i)
```

This filtering, borrowed from the REgoogle project, focuses matching on meaningful constants rather than common programming idioms.

**Sources:** [exporters/base_support.py:88-111]()

### Logging with Color Support

The `export_log()` function provides thread-safe logging with optional colorama color highlighting:

```mermaid
graph LR
    A["export_log(msg)"] --> B["truncate_str()<br/>Fit to terminal width"]
    B --> C{"has_colorama?"}
    C -->|Yes| D["Apply color highlighting<br/>for CC, CXX, warnings, errors"]
    C -->|No| E["Plain text output"]
    D --> F["print_lock.acquire()"]
    E --> F
    F --> G["print(msg)"]
    G --> H["print_lock.release()"]
```

Color substrs are defined in `COLOR_SUBSTRS` dictionary for keywords like "CC", "CXX", "warning", "error", "fatal".

**Sources:** [exporters/base_support.py:50-56](), [exporters/base_support.py:149-172]()

### JSON Utilities

Helper functions for handling JSON data:

- `json_loads(line)` - Decodes UTF-8 JSON with error handling
- `json_dump(x)` - Serializes to JSON with `ensure_ascii=False`
- `mix_json(j1, j2)` - Merges two JSON arrays by combining unique elements

**Sources:** [exporters/base_support.py:185-186](), [exporters/clang_exporter.py:101-102](), [exporters/base_support.py:460-466]()

### Pickling Support for Multiprocessing

The framework includes custom pickling support for instance methods, required for multiprocessing:

```python
# Enables Pool.map() to serialize bound methods
copy_reg.pickle(types.MethodType, _pickle_method, _unpickle_method)
```

**Sources:** [exporters/base_support.py:189-208]()

## Configuration Integration

The `CBaseExporter` reads configuration from a `.project` file using `ConfigParser`:

| Section | Key | Purpose |
|---------|-----|---------|
| `PROJECT` | `export-file` | Output SQLite database path |
| `PROJECT` | `cflags` | C compiler flags |
| `PROJECT` | `cxxflags` | C++ compiler flags |
| `PROJECT` | `export-header` | Optional header file output path |
| `PROJECT` | `export-indent` | Optional formatter command |
| `GENERAL` | `includes` | Include directory path |
| `GENERAL` | `inlines` | Enable inline function generation (0/1) |
| `FILES` | Various | Source files to process (filename=enabled) |

**Sources:** [exporters/base_support.py:212-218](), [exporters/base_support.py:338-347](), [exporters/base_support.py:661-670]()

---

# Page: Macro Parser and Fuzzy Hashing

# Macro Parser and Fuzzy Hashing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/clang_exporter.py](exporters/clang_exporter.py)
- [exporters/kfuzzy.py](exporters/kfuzzy.py)
- [exporters/simple_macro_parser.py](exporters/simple_macro_parser.py)

</details>



This document describes the macro extraction and fuzzy hashing subsystem used to automatically identify and group C preprocessor macros into logical enumeration definitions. This subsystem is part of the source code processing pipeline and operates before Clang AST parsing. For information about the overall source code processing workflow, see [Source Code Processing](#4). For details on the Clang-based feature extraction, see [Clang Exporter](#4.2).

## Purpose and Scope

The macro parser extracts `#define` statements from C/C++ source files and uses fuzzy hashing to group related macros into enumeration definitions. This is necessary because:

1. C preprocessor macros are not part of the AST that Clang processes
2. Many constants are defined as macros rather than enums in C code
3. Grouping related macros improves matching accuracy by identifying logical constant groups
4. Fuzzy hashing enables automatic detection of macro naming patterns without manual specification

The system consists of two main components:
- `CMacroExtractor` ([exporters/simple_macro_parser.py:40-128]()): Regex-based macro parser and enum generator
- `CKoretFuzzyHashing` ([exporters/kfuzzy.py:66-293]()): Custom fuzzy hashing algorithm for similarity detection

## Macro Extraction Workflow

The following diagram shows the complete macro extraction process from source file to database storage:

```mermaid
flowchart TB
    SRC["Source File<br/>(C/C++ code)"]
    EXTRACT["CMacroExtractor.extract()"]
    REGEX["Regex Matching<br/>MACROS_REGEXP"]
    EVAL["SimpleEval.eval()<br/>Evaluate macro values"]
    DICT["Dictionary<br/>{macro_name: value}"]
    FUZZY["create_enums()<br/>Fuzzy hash grouping"]
    HASH["CKoretFuzzyHashing<br/>hash_bytes()"]
    GROUP["Group by hash<br/>fuzzy_hashes dict"]
    ENUMNAME["get_enum_name()<br/>Derive name from prefix"]
    ENUMSRC["Generate enum<br/>source code"]
    RESULT["Dictionary<br/>{enum_name: enum_source}"]
    DB["src_definitions list<br/>in CClangExporter"]
    
    SRC --> EXTRACT
    EXTRACT --> REGEX
    REGEX --> EVAL
    EVAL --> DICT
    DICT --> FUZZY
    FUZZY --> HASH
    HASH --> GROUP
    GROUP --> ENUMNAME
    ENUMNAME --> ENUMSRC
    ENUMSRC --> RESULT
    RESULT --> DB
```

**Sources:** [exporters/simple_macro_parser.py:40-128](), [exporters/clang_exporter.py:584-589]()

### Regex Pattern Matching

The macro extractor uses a case-insensitive regex pattern to identify simple `#define` statements:

```
\W*#\W*define\W+([a-z0-9_]+)\W+([a-z0-9_]+)
```

This pattern matches:
- Optional whitespace before `#`
- The `define` keyword
- Macro name (capture group 1): alphanumeric and underscore
- Macro value (capture group 2): alphanumeric and underscore

The pattern intentionally matches only simple numeric or identifier-based macros, excluding function-like macros and complex expressions.

**Sources:** [exporters/simple_macro_parser.py:36]()

### Macro Value Evaluation

Each matched macro value is evaluated using the `SimpleEval` class (see [Expression Evaluator](#4.5)) to resolve the actual numeric value:

| Input Macro | Evaluated Result |
|-------------|------------------|
| `#define MAX_SIZE 1024` | `1024` (int) |
| `#define FLAGS 0x80` | `128` (int) |
| `#define TIMEOUT 30` | `30` (int) |

Macros that cannot be evaluated (e.g., string values, undefined references) are silently skipped.

**Sources:** [exporters/simple_macro_parser.py:113-123]()

## Fuzzy Hashing Algorithm

The `CKoretFuzzyHashing` class implements a custom locality-sensitive hashing algorithm designed to group strings with similar prefixes. The algorithm operates on byte sequences and produces three hash perspectives for robustness.

```mermaid
flowchart LR
    INPUT["Input Bytes<br/>(macro name)"]
    MIX["mix_blocks()<br/>Interleave blocks"]
    FORWARD["Original bytes"]
    REVERSE["Reversed bytes"]
    
    HASH1["_hash(mixed)"]
    HASH2["_hash(forward)"]
    HASH3["_hash(reverse)"]
    
    B64_1["Base64 encode<br/>truncate to output_size"]
    B64_2["Base64 encode<br/>truncate to output_size"]
    B64_3["Base64 encode<br/>truncate to output_size"]
    
    RESULT["hash1;hash2;hash3"]
    
    INPUT --> MIX
    INPUT --> FORWARD
    INPUT --> REVERSE
    
    MIX --> HASH1
    FORWARD --> HASH2
    REVERSE --> HASH3
    
    HASH1 --> B64_1
    HASH2 --> B64_2
    HASH3 --> B64_3
    
    B64_1 --> RESULT
    B64_2 --> RESULT
    B64_3 --> RESULT
```

**Sources:** [exporters/kfuzzy.py:262-276]()

### Hash Parameters

The fuzzy hashing algorithm is configured with the following parameters for macro grouping:

| Parameter | Default | Macro Use | Description |
|-----------|---------|-----------|-------------|
| `bsize` | 512 | 1 | Block size for chunking input |
| `output_size` | 32 | 8 | Length of output hash string |
| `ignore_range` | 2 | 2 | Range parameter for sampling |
| `reduce_errors` | True | True | Filter 0x00 and 0xFF values |

For macro name hashing, the block size is set to `1` and output size to `8` to create compact hashes suitable for short identifier strings.

**Sources:** [exporters/simple_macro_parser.py:66-68](), [exporters/kfuzzy.py:68-74]()

### Core Hashing Algorithm

The `_hash()` method implements the primary hashing logic:

```mermaid
flowchart TB
    START["Input: byte sequence"]
    CHUNK["Split into blocks<br/>of size bsize"]
    SUM["Calculate modsum()<br/>per block"]
    FILTER["Filter values<br/>if reduce_errors"]
    CONCAT["Concatenate chars"]
    SAMPLE["Sample at<br/>output_size intervals"]
    ENCODE["Base64 encode"]
    TRUNC["Truncate to<br/>output_size"]
    END["Return hash string"]
    
    START --> CHUNK
    CHUNK --> SUM
    SUM --> FILTER
    FILTER --> CONCAT
    CONCAT --> SAMPLE
    SAMPLE --> ENCODE
    ENCODE --> TRUNC
    TRUNC --> END
```

The `modsum()` function computes `sum(ord(byte) for byte in block) % 255` for each block, creating a single character digest per block. The sampling step selects representative characters at regular intervals to produce the final hash.

**Sources:** [exporters/kfuzzy.py:114-167]()

### Hash-Based Grouping

The `create_enums()` method uses fuzzy hashing to group macros:

```python
# Pseudo-code representation of the grouping logic
for macro_name in macros:
    hash1, hash2, _ = fuzzy_hash(macro_name).split(";")
    key = f"{hash1}-{hash2}"
    groups[key].append(macro_name)
```

Only the first two hash perspectives (mixed and forward) are used as the grouping key. Macros with identical hash keys are grouped together. Groups with only one member are discarded as they represent unique patterns.

**Sources:** [exporters/simple_macro_parser.py:70-77]()

## Enum Generation

### Name Derivation

The `get_enum_name()` method derives enum names from macro prefixes by identifying the common prefix length where grouping diverges:

```mermaid
flowchart LR
    MACROS["Macro list<br/>['IO_READ', 'IO_WRITE', 'IO_SEEK']"]
    PREFIX["Find common prefix<br/>length where set() diverges"]
    EXTRACT["Extract prefix<br/>'IO'"]
    UPPER["Convert to uppercase<br/>'IO'"]
    SUFFIX["Append file suffix<br/>'_FILENAME_H'"]
    RESULT["Enum name<br/>'IO_FILENAME_H'"]
    
    MACROS --> PREFIX
    PREFIX --> EXTRACT
    EXTRACT --> UPPER
    UPPER --> SUFFIX
    SUFFIX --> RESULT
```

The algorithm iterates through prefix lengths (1-16 characters) and tracks when the set of unique prefixes expands. The length before expansion represents the common prefix shared by the group.

**Sources:** [exporters/simple_macro_parser.py:49-63]()

### Source Code Generation

For each macro group, the system generates C enum source code:

```c
// Example output from create_enums()
enum IO_EXAMPLE_H {
  IO_READ = 0x00000001,
  IO_WRITE = 0x00000002,
  IO_SEEK = 0x00000003,
};
```

The generation process:
1. Sort macros alphabetically
2. Format each as `name = value,`
3. Wrap in `enum name { ... };` structure
4. Store in dictionary keyed by enum name

Decimal values are converted to hexadecimal format (`0x%08x`) if they are integers. The trailing comma is removed from the last member.

**Sources:** [exporters/simple_macro_parser.py:88-103]()

## Integration with Source Processing

The macro extraction integrates into the Clang export pipeline as follows:

```mermaid
flowchart TB
    subgraph "CClangExporter.export_one()"
        PARSE["CLangParser.parse()<br/>Parse source file"]
        MACRO["CMacroExtractor.extract()<br/>Extract and group macros"]
        STORE["Append to<br/>self.src_definitions"]
        AST["Parse AST for<br/>structs/enums/typedefs"]
        FUNCS["Extract functions"]
        DB["Insert into<br/>SQLite database"]
    end
    
    PARSE --> MACRO
    MACRO --> STORE
    STORE --> AST
    AST --> FUNCS
    FUNCS --> DB
```

The macro extraction occurs early in the export process ([exporters/clang_exporter.py:584-589]()):

1. `CMacroExtractor` is instantiated
2. `extract(filename)` is called on the source file
3. Results are appended to `self.src_definitions` with type `"enum"`
4. Later stages process AST-based definitions (structs, enums, typedefs)
5. All definitions are stored in the `definitions` database table

This ordering ensures macros are processed before AST analysis, as Clang's preprocessor removes macro definitions from the AST.

**Sources:** [exporters/clang_exporter.py:584-589](), [exporters/clang_exporter.py:603-615]()

## Configuration and Usage

### Standalone Usage

The macro parser can be used independently:

```bash
python exporters/simple_macro_parser.py source_file.h
```

This outputs all extracted enum definitions to stdout.

**Sources:** [exporters/simple_macro_parser.py:130-146]()

### Fuzzy Hash Configuration

The fuzzy hashing parameters can be tuned by modifying the `CKoretFuzzyHashing` instance:

| Use Case | `bsize` | `output_size` | Purpose |
|----------|---------|---------------|---------|
| Macro names | 1 | 8 | Short identifier grouping |
| File hashing | 512 | 32 | Binary file similarity |
| Aggressive matching | 1024 | 64 | Higher precision |

The macro extractor uses minimal block size (`bsize=1`) to ensure character-level sensitivity for short identifier strings.

**Sources:** [exporters/simple_macro_parser.py:66-68](), [exporters/kfuzzy.py:68-69]()

## Data Flow Summary

```mermaid
flowchart TB
    SRC["Source File<br/>example.c"]
    ME["CMacroExtractor"]
    KFH["CKoretFuzzyHashing"]
    DEFS["src_definitions<br/>[(type, name, source)]"]
    TBL["definitions table<br/>SQLite database"]
    
    SRC -->|"read"| ME
    ME -->|"hash macro names"| KFH
    KFH -->|"grouped macros"| ME
    ME -->|"enum definitions"| DEFS
    DEFS -->|"stored later"| TBL
    
    note1["Type: 'enum'<br/>Name: 'PREFIX_FILE_H'<br/>Source: 'enum PREFIX_FILE_H {...}'"]
    DEFS -.-> note1
```

The extracted macro enumerations are stored alongside other type definitions (structs, enums, typedefs) in the source database, making them available for matching against binary constants during the import phase.

**Sources:** [exporters/simple_macro_parser.py:1-147](), [exporters/clang_exporter.py:584-615](), [exporters/kfuzzy.py:1-368]()

---

# Page: Expression Evaluator

# Expression Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/SimpleEval.py](exporters/SimpleEval.py)
- [exporters/kfuzzy.py](exporters/kfuzzy.py)
- [exporters/simple_macro_parser.py](exporters/simple_macro_parser.py)

</details>



## Purpose and Scope

The Expression Evaluator is a safe C expression evaluation utility implemented in [exporters/SimpleEval.py](). It provides a secure alternative to Python's built-in `eval()` function for evaluating basic C expressions encountered during source code analysis. The evaluator is used primarily by the Macro Parser (see [4.4](#4.4)) to compute constant values from C macro definitions.

This document covers the `SimpleEval` class and its supporting utilities. For information about how macros are extracted and grouped into enumerations, see [4.4](#4.4). For the broader source code processing pipeline, see [4](#4).

**Sources:** [exporters/SimpleEval.py:1-35]()

## Overview

The `SimpleEval` class is a purpose-built expression evaluator designed to safely calculate values from C-style expressions without the security risks of Python's `eval()`. It tokenizes input expressions and performs arithmetic operations step-by-step using a controlled set of operators.

### Design Rationale

Python's `eval()` function can execute arbitrary code, making it unsuitable for processing untrusted input like C macro definitions. `SimpleEval` restricts evaluation to a safe subset of operations while supporting the numeric literals and operators commonly found in C macros.

```mermaid
graph TB
    subgraph "Security Comparison"
        UNSAFE["Python eval()<br/>• Arbitrary code execution<br/>• Security risk<br/>• Unrestricted access"]
        SAFE["SimpleEval<br/>• Restricted operators<br/>• Controlled execution<br/>• Safe for untrusted input"]
    end
    
    UNSAFE -.->|"Replaced by"| SAFE
    
    subgraph "Supported Features"
        NUMS["Number Formats:<br/>• Decimal: 42<br/>• Hex: 0x2A<br/>• Octal: 052<br/>• Float: 3.14"]
        OPS["Operators:<br/>• Arithmetic: + - * /<br/>• Bitwise: << >> | &<br/>• Power: **"]
        VARS["Named Constants:<br/>• pi, e<br/>• Custom variables"]
    end
    
    SAFE --> NUMS
    SAFE --> OPS
    SAFE --> VARS
```

**Sources:** [exporters/SimpleEval.py:3-34](), [exporters/SimpleEval.py:100-105]()

## Integration with Macro Processing

The `SimpleEval` class is instantiated and used by `CMacroExtractor` to evaluate macro definitions extracted from C source files. This integration enables the conversion of textual macro values into numeric constants for database storage.

```mermaid
graph LR
    subgraph "CMacroExtractor Workflow"
        FILE["Source File"]
        REGEX["MACROS_REGEXP<br/>Pattern Match"]
        EXTRACT["extract_from_buffer()"]
        EVAL["SimpleEval.eval()"]
        STORE["Store in dict"]
        ENUM["create_enums()"]
    end
    
    FILE -->|"Read buffer"| EXTRACT
    EXTRACT -->|"Apply regex"| REGEX
    REGEX -->|"name, value pairs"| EVAL
    EVAL -->|"Computed value"| STORE
    STORE -->|"Group by similarity"| ENUM
    
    subgraph "SimpleEval Instance"
        EVALOBJ["evaluator = SimpleEval()"]
        EVALMETHOD["evaluator.eval(value)"]
    end
    
    EVAL -->|"Delegates to"| EVALOBJ
    EVALOBJ -->|"Calls"| EVALMETHOD
```

**Integration Example from Code:**

[exporters/simple_macro_parser.py:111-127]() shows the usage pattern:

```
def extract_from_buffer(self, buf):
    ret = {}
    evaluator = SimpleEval()              # Create evaluator instance
    matches = re.findall(MACROS_REGEXP, buf, re.IGNORECASE)
    for match in matches:
        name, value = match
        try:
            value = evaluator.eval(value)  # Evaluate macro value
            ret[name] = value
        except:
            pass                           # Skip invalid expressions
```

**Sources:** [exporters/simple_macro_parser.py:111-127](), [exporters/SimpleEval.py:196-252]()

## Supported Operations and Number Formats

The evaluator supports a comprehensive set of C-style numeric literals and operators while maintaining security through a restricted execution model.

### Number Formats

| Format | Example | Description | Processing |
|--------|---------|-------------|------------|
| Decimal | `42`, `123` | Standard base-10 integers | Direct conversion to `Decimal` |
| Hexadecimal | `0x2A`, `0xFF` | Base-16 with `0x` prefix | Converted via `long(token, 16)` |
| Octal | `052`, `0777` | Base-8 with leading `0` | Converted via `long(token, 8)` |
| Float | `3.14`, `2.5` | Decimal point notation | Stored as `Decimal` |
| Suffixes | `123L`, `0xFFu` | C-style type suffixes (`L`, `U`, `l`, `u`, `p`) | Stripped before parsing |

**Sources:** [exporters/SimpleEval.py:176-194]()

### Operators

The following operators are supported with their standard C semantics:

| Operator | Type | Example | Implementation |
|----------|------|---------|----------------|
| `+` | Addition | `1 + 2` | `result += val2` |
| `-` | Subtraction | `5 - 3` | `result -= val2` |
| `*` | Multiplication | `2 * 4` | `result *= val2` |
| `/` | Division | `10 / 2` | `result /= val2` |
| `<<` | Left shift | `1 << 8` | `long(val1) <<= long(val2)` |
| `>>` | Right shift | `256 >> 4` | `long(val1) >>= long(val2)` |
| `\|` | Bitwise OR | `4 \| 2` | `long(val1) \|= long(val2)` |
| `&` | Bitwise AND | `15 & 7` | `long(val1) &= long(val2)` |
| `**` | Exponentiation | `2 ** 8` | `result **= val2` |

**Sources:** [exporters/SimpleEval.py:68](), [exporters/SimpleEval.py:128-164]()

### Named Constants

The evaluator provides mathematical constants `pi` and `e` by default, and supports custom variable names through the `names` parameter:

```mermaid
graph TB
    subgraph "add_basic_names()"
        INPUT["names dict<br/>(user-provided)"]
        BUILTIN["Built-in constants:<br/>pi = 3.14159...<br/>e = 2.71828..."]
        OUTPUT["Combined names dict"]
    end
    
    INPUT --> OUTPUT
    BUILTIN --> OUTPUT
    
    subgraph "Usage in eval()"
        EXPR["Expression string"]
        NAMES["names parameter"]
        LOOKUP["Token lookup"]
        REPLACE["Replace with Decimal value"]
    end
    
    OUTPUT -.->|"Available to"| NAMES
    EXPR --> LOOKUP
    NAMES --> LOOKUP
    LOOKUP --> REPLACE
```

**Sources:** [exporters/SimpleEval.py:166-174](), [exporters/SimpleEval.py:196-202]()

## Evaluation Algorithm

The `eval()` method implements a left-to-right evaluation algorithm using tokenization and state tracking. The algorithm processes expressions as a sequence of number-operator pairs.

```mermaid
graph TB
    START["eval(expr, names)"]
    ADDCONST["add_basic_names(names)"]
    TOKENIZE["Tokenize with shlex"]
    
    START --> ADDCONST
    ADDCONST --> TOKENIZE
    
    subgraph "Token Processing Loop"
        NEXTTOKEN["Get next token"]
        CLASSIFY["Classify token type"]
        
        ISNUM{"is_number()?"}
        ISOP{"in OPERATORS?"}
        ISVAR{"in names?"}
        
        CLASSIFY --> ISNUM
        CLASSIFY --> ISOP
        CLASSIFY --> ISVAR
        
        NUMPROC["TOKEN_TYPE_NUM<br/>Convert via get_number()"]
        OPPROC["TOKEN_TYPE_OP<br/>Store as operator"]
        VARPROC["Lookup in names<br/>Convert to Decimal"]
        INVALID["invalid_token()<br/>UnsupportedToken"]
        
        ISNUM -->|"Yes"| NUMPROC
        ISOP -->|"Yes"| OPPROC
        ISVAR -->|"Yes"| VARPROC
        ISNUM -->|"No"| ISOP
        ISOP -->|"No"| ISVAR
        ISVAR -->|"No"| INVALID
    end
    
    TOKENIZE --> NEXTTOKEN
    NEXTTOKEN --> CLASSIFY
    
    subgraph "State Machine"
        FIRST{"First token?"}
        HASOP{"Has operator?"}
        
        SETRESULT["result = token"]
        CALC["calculate(result, op, token)"]
        STOREOP["op = token"]
        MULTIOP["op += token<br/>(for <<, >>, **)"]
        
        NUMPROC --> FIRST
        FIRST -->|"Yes"| SETRESULT
        FIRST -->|"No"| HASOP
        HASOP -->|"Yes"| CALC
        HASOP -->|"No"| SYNTAX["invalid_syntax()"]
        
        OPPROC --> HASOP
        HASOP -->|"op is None"| STOREOP
        HASOP -->|"op exists"| MULTIOP
    end
    
    SETRESULT --> NEXTTOKEN
    CALC --> NEXTTOKEN
    STOREOP --> NEXTTOKEN
    MULTIOP --> NEXTTOKEN
    
    NEXTTOKEN -.->|"All tokens processed"| VALIDATE["Validate no trailing op"]
    VALIDATE --> RETURN["Return result"]
```

### Algorithm Steps

1. **Initialization** [exporters/SimpleEval.py:196-207]()
   - Add built-in constants (`pi`, `e`) to the names dictionary
   - Create a `shlex` tokenizer configured for C-style expressions
   - Initialize state variables: `result = None`, `op = None`

2. **Tokenization** [exporters/SimpleEval.py:204-207]()
   - Configure `shlex` to treat `.` and `-` as word characters (for floats and negative numbers)
   - Treat parentheses and hyphens as whitespace (stripped from tokens)
   - Generate token list

3. **Token Classification** [exporters/SimpleEval.py:212-225]()
   - Numbers: Identified by regex pattern `\d*\.\d+|\d+`
   - Operators: Matched against `OPERATORS` list
   - Variables: Looked up in `names` dictionary

4. **State Machine Execution** [exporters/SimpleEval.py:227-248]()
   - First number token initializes `result`
   - Subsequent number tokens trigger calculation with pending operator
   - Operator tokens are stored or concatenated for multi-character operators (`<<`, `>>`, `**`)

5. **Calculation** [exporters/SimpleEval.py:128-164]()
   - The `calculate()` method performs the actual arithmetic
   - Bitwise operations convert to `long`, perform operation, convert back to `Decimal`
   - All results stored as `Decimal` for precision

**Sources:** [exporters/SimpleEval.py:196-252](), [exporters/SimpleEval.py:128-164]()

## API Reference

### SimpleEval Class

The main evaluator class with methods for expression evaluation and number parsing.

#### `SimpleEval.eval(expr, names={})`

Evaluates a C expression string and returns the calculated value.

**Parameters:**
- `expr` (str): The C expression to evaluate
- `names` (dict): Optional dictionary mapping variable names to values

**Returns:**
- `Decimal`: The calculated result

**Raises:**
- `UnsupportedToken`: Invalid token encountered
- `UnsupportedOperation`: Invalid operator encountered  
- `InvalidSyntax`: Malformed expression

**Example usage:**
```python
evaluator = SimpleEval()
result = evaluator.eval("0x10 + (2 << 3)")  # Returns Decimal('32')
result = evaluator.eval("pi * 2")            # Returns Decimal('6.28...')
```

**Sources:** [exporters/SimpleEval.py:196-252]()

#### `SimpleEval.calculate(val1, op, val2)`

Performs a single atomic C operation on two values.

**Parameters:**
- `val1` (Decimal): Left operand
- `op` (str): Operator string (`+`, `-`, `*`, `/`, `<<`, `>>`, `|`, `&`, `**`)
- `val2` (Decimal): Right operand

**Returns:**
- `Decimal`: Result of the operation

**Sources:** [exporters/SimpleEval.py:128-164]()

#### `SimpleEval.get_number(token)`

Converts a string token to a `Decimal` number, handling different C number formats.

**Parameters:**
- `token` (str): The token to convert (may include C suffixes like `L`, `U`)

**Returns:**
- `Decimal`: The numeric value

**Processing:**
- Strips C-style type suffixes (`L`, `l`, `U`, `u`, `p`)
- Handles hexadecimal (`0x` prefix)
- Handles octal (leading `0`)
- Converts to `Decimal` for precision

**Sources:** [exporters/SimpleEval.py:176-194]()

#### `SimpleEval.add_basic_names(names)`

Adds mathematical constants to the names dictionary.

**Parameters:**
- `names` (dict): Existing names dictionary

**Returns:**
- `dict`: Names dictionary with `pi` and `e` added

**Sources:** [exporters/SimpleEval.py:166-174]()

### Module-Level Function

#### `simple_eval(expr, names={})`

Convenience function that creates a `SimpleEval` instance and evaluates an expression in a single call.

**Parameters:**
- `expr` (str): The C expression to evaluate
- `names` (dict): Optional variable names

**Returns:**
- `Decimal`: The calculated result

**Example:**
```python
from SimpleEval import simple_eval
result = simple_eval("(1 << 8) | 0xFF")
```

**Sources:** [exporters/SimpleEval.py:255-262]()

## Error Handling

The evaluator defines three custom exception classes for different error conditions:

```mermaid
graph TB
    BASE["Exception<br/>(Python built-in)"]
    
    UNSUPP_TOKEN["UnsupportedToken<br/>'Unknown or unsupported token'"]
    UNSUPP_OP["UnsupportedOperation<br/>'Unknown or unsupported operation'"]
    INVALID_SYN["InvalidSyntax<br/>'The syntax is invalid'"]
    
    BASE --> UNSUPP_TOKEN
    BASE --> UNSUPP_OP
    BASE --> INVALID_SYN
    
    subgraph "Error Conditions"
        ERR1["Invalid token:<br/>• Not a number<br/>• Not an operator<br/>• Not in names dict"]
        ERR2["Invalid operation:<br/>• Unsupported operator<br/>• Malformed multi-char op"]
        ERR3["Syntax errors:<br/>• Operator at start/end<br/>• Two numbers in sequence<br/>• Missing operands"]
    end
    
    ERR1 -.->|"Raises"| UNSUPP_TOKEN
    ERR2 -.->|"Raises"| UNSUPP_OP
    ERR3 -.->|"Raises"| INVALID_SYN
```

### Exception Classes

#### `UnsupportedToken`

Raised when an unrecognized token is encountered [exporters/SimpleEval.py:88-89]().

**Trigger conditions:**
- Token is not a number, operator, or defined variable
- Token contains unsupported characters

**Handler method:** `invalid_token()` [exporters/SimpleEval.py:107-112]()

#### `UnsupportedOperation`

Raised when an unsupported operation is attempted [exporters/SimpleEval.py:92-93]().

**Trigger conditions:**
- Operator not in the supported set
- Invalid multi-character operator combination

**Handler method:** `invalid_operation()` [exporters/SimpleEval.py:114-119]()

#### `InvalidSyntax`

Raised when the expression has syntactic errors [exporters/SimpleEval.py:96-97]().

**Trigger conditions:**
- Operator appears as the first token (no left operand)
- Operator appears as the last token (no right operand)
- Two consecutive numbers without an operator
- Expression ends with a pending operator

**Handler method:** `invalid_syntax()` [exporters/SimpleEval.py:121-126]()

### Error Handling in Macro Processing

The macro parser catches all exceptions from `SimpleEval` and silently skips macros that cannot be evaluated:

```python
try:
    value = evaluator.eval(value)
    ret[name] = value
except:
    pass  # Skip macros with invalid expressions
```

This defensive approach ensures that the macro extraction process continues even when encountering malformed or unsupported macro definitions.

**Sources:** [exporters/SimpleEval.py:88-97](), [exporters/SimpleEval.py:107-126](), [exporters/simple_macro_parser.py:118-123]()

## Token Types and Constants

The evaluator uses internal constants to classify tokens during parsing:

| Constant | Value | Purpose |
|----------|-------|---------|
| `TOKEN_TYPE_NUM` | 0 | Identifies numeric tokens |
| `TOKEN_TYPE_OP` | 1 | Identifies operator tokens |
| `TOKEN_TYPE_VAR` | 2 | Identifies variable name tokens (unused in current implementation) |

The `OPERATORS` list [exporters/SimpleEval.py:68]() defines the complete set of supported operators:
```python
OPERATORS = ["-", "+", "/", "*", "<", ">", "|", "&"]
```

Note that multi-character operators (`<<`, `>>`, `**`) are constructed by concatenating single-character tokens during parsing.

**Sources:** [exporters/SimpleEval.py:68-72](), [exporters/SimpleEval.py:237-246]()

---

# Page: Binary Analysis with IDA Pro

# Binary Analysis with IDA Pro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This section covers the binary feature extraction subsystem of Pigaios, which analyzes compiled binaries using IDA Pro to extract structural features for matching against source code. The `sourcexp_ida.py` plugin iterates through all functions in an IDA database and extracts control flow, data flow, and heuristic features into a SQLite database. This extracted binary database is then used by the matching engine (see [Matching Engine](#6)) to identify correspondences with source code features.

For details on the actual export plugin implementation, see [Binary Export Plugin](#5.1). For information on how individual features are extracted from binary code, see [Feature Extraction Process](#5.2).

## Purpose and Workflow

The binary analysis phase is the first step in using Pigaios with an already-compiled binary. After opening a binary in IDA Pro, the `sourcexp_ida.py` plugin extracts features from each function and stores them in a SQLite database with a schema parallel to the source code database created by the Clang exporter (see [Source Code Processing](#4)).

```mermaid
graph TB
    IDB["IDA Database<br/>.idb/.i64"]
    PLUGIN["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
    EXPORT["do_export()"]
    FEATURES["Feature Extraction"]
    DB[("Binary SQLite DB<br/>functions table<br/>callgraph table<br/>constants table<br/>source_files table")]
    
    IDB --> PLUGIN
    PLUGIN --> EXPORT
    EXPORT --> FEATURES
    FEATURES --> DB
    
    FEATURES --> PARSE_OPS["parse_operands()<br/>Constants, externals, globals"]
    FEATURES --> PARSE_SW["parse_switches()<br/>Switch statements"]
    FEATURES --> TARJAN["Tarjan SCC<br/>Loop detection"]
    FEATURES --> GUESS["guess_function_names()<br/>Heuristic name recovery"]
    FEATURES --> SRCFILES["get_source_strings()<br/>Debug string analysis"]
```

**Sources:** [sourcexp_ida.py:1-782](), [Diagram 2]()

## Core Exporter Class

The `CBinaryToSourceExporter` class is the main component responsible for binary feature extraction. It manages the database connection, iterates through functions, and coordinates feature extraction.

```mermaid
classDiagram
    class CBinaryToSourceExporter {
        +sqlite3.Connection db
        +dict names
        +hooks
        +bool use_decompiler
        +str project_script
        
        +create_database(sqlite_db)
        +create_schema()
        +export(filename)
        +do_export(f)
        +parse_operands(ea, constants, externals)
        +parse_switches(ea, switches)
        +save_source_files(d)
        +save_guessed_function_names(strings)
        +load_hooks()
    }
    
    class PigaiosHooks {
        <<interface>>
        +get_export_range()
        +before_export_function(f, func_name)
        +after_export_function(d)
    }
    
    CBinaryToSourceExporter --> PigaiosHooks : "optional customization"
```

The class can be instantiated with optional project-specific hooks for customization. The main entry point is the `export()` method, which orchestrates the entire extraction process.

**Sources:** [sourcexp_ida.py:317-781]()

## Database Schema

The binary export creates a SQLite database with four main tables that mirror the source code database schema. This parallel structure enables the matching engine to compare equivalent features between source and binary.

```mermaid
erDiagram
    functions ||--o{ constants : "func_id"
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ source_files : "ea"
    
    functions {
        integer id PK
        text ea
        text name
        text prototype
        text prototype2
        integer conditions
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        integer recursive
        integer indirects
        integer globals
        text guessed_name
        text all_guessed_names
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    source_files {
        integer id PK
        text full_path
        text basename
        text ea FK
    }
```

The `functions` table stores per-function features including control flow metrics (conditions, loops, switches), data flow information (constants, externals, globals), and call relationships. The `constants` table provides a normalized view of constant values for efficient searching. The `callgraph` table records caller-callee relationships. The `source_files` table stores debug information extracted from strings.

**Sources:** [sourcexp_ida.py:374-428](), [exporters/base_support.py:234-310]()

## Export Process Flow

The `export()` method orchestrates the extraction process with several phases:

```mermaid
flowchart TD
    START["export(filename)"]
    CREATE_DB["create_database()<br/>Initialize SQLite schema"]
    GET_RANGE["hooks.get_export_range()<br/>or use inf_get_min_ea/max_ea"]
    ITERATE["Iterate Functions()"]
    DO_EXPORT["do_export(f)<br/>Extract features per function"]
    SAVE_CG["Save to callgraph table<br/>Save to constants table"]
    GET_SRC["get_source_strings()<br/>Extract debug strings"]
    SAVE_SRC["save_source_files()<br/>Save source file references"]
    GUESS["guess_function_names()<br/>Heuristic name recovery"]
    SAVE_GUESS["save_guessed_function_names()"]
    INDEX["Create indexes on tables"]
    END["Mark version status = 'done'"]
    
    START --> CREATE_DB
    CREATE_DB --> GET_RANGE
    GET_RANGE --> ITERATE
    ITERATE --> DO_EXPORT
    DO_EXPORT --> SAVE_CG
    SAVE_CG --> |"Next function"| ITERATE
    ITERATE --> |"All done"| GET_SRC
    GET_SRC --> SAVE_SRC
    SAVE_SRC --> GUESS
    GUESS --> SAVE_GUESS
    SAVE_GUESS --> INDEX
    INDEX --> END
```

The process begins by creating the database schema [sourcexp_ida.py:699-703](), then iterates through all functions in the specified range [sourcexp_ida.py:715-733](). For each function, `do_export()` extracts features and saves them to the database. After all functions are processed, debug strings are analyzed to extract source file references and guess function names through heuristics.

**Sources:** [sourcexp_ida.py:699-766]()

## Feature Extraction Per Function

The `do_export()` method is the core feature extraction routine, analyzing each function to extract multiple feature categories:

| Feature Category | Extraction Method | Storage Location |
|-----------------|-------------------|------------------|
| Control Flow | Conditional branches, loops (Tarjan SCC) | `functions.conditions`, `functions.loops` |
| Constants | Immediate operands from `parse_operands()` | `functions.constants_json`, `constants` table |
| Switches | `parse_switches()` with `get_switch_info()` | `functions.switchs_json` |
| Calls | Direct calls via `CodeRefsFrom()` | `functions.callees_json`, `callgraph` table |
| Externals | Global references from data refs | `functions.externals` |
| Prototypes | `get_type()` and `GuessType()` | `functions.prototype`, `functions.prototype2` |
| Recursion | Self-references in call graph | `functions.recursive` |
| Indirect Calls | Calls without code refs | `functions.indirects` |
| Global Uses | Cross-segment data references | `functions.globals` |

**Sources:** [sourcexp_ida.py:494-649]()

## Loop Detection via Tarjan's Algorithm

Pigaios detects loops by building a basic block relationship graph and applying Tarjan's strongly connected components algorithm. This approach reliably identifies both simple loops (self-referencing blocks) and complex multi-block loops.

```mermaid
graph TB
    FLOW["FlowChart(func)<br/>Get basic blocks"]
    BUILD["Build bb_relations dict<br/>block.succs() and block.preds()"]
    TARJAN["strongly_connected_components()<br/>Tarjan SCC algorithm"]
    COUNT["Count SCCs with size > 1<br/>or self-referencing"]
    
    FLOW --> BUILD
    BUILD --> TARJAN
    TARJAN --> COUNT
    
    EXAMPLE["Example bb_relations:<br/>{0x1000: [0x1010, 0x1020],<br/> 0x1010: [0x1020],<br/> 0x1020: [0x1010]}"]
    BUILD -.-> EXAMPLE
    
    RESULT["loops = 1<br/>(0x1010 <-> 0x1020 cycle)"]
    COUNT --> RESULT
```

The algorithm builds the graph by iterating through each basic block and recording successor/predecessor relationships [sourcexp_ida.py:542-554](). It then applies the strongly connected components algorithm from `others/tarjan_sort.py` [sourcexp_ida.py:589-601](). Each strongly connected component with more than one block, or a single block that references itself, represents a loop.

**Sources:** [sourcexp_ida.py:534-601](), [others/tarjan_sort.py:1-90]()

## Constant Filtering

Not all immediate values are meaningful for matching. Pigaios applies the `constant_filter()` heuristic to exclude common patterns:

```mermaid
graph LR
    VALUE["Immediate Value"]
    CHECK1{"value >= 0x10000?"}
    CHECK2{"Single bit set?"}
    CHECK3{"0xFF... pattern?"}
    INCLUDE["Include constant"]
    EXCLUDE["Exclude constant"]
    
    VALUE --> CHECK1
    CHECK1 -->|"No"| EXCLUDE
    CHECK1 -->|"Yes"| CHECK2
    CHECK2 -->|"Yes (2^n)"| EXCLUDE
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes (masks)"| EXCLUDE
    CHECK3 -->|"No"| INCLUDE
```

The filter excludes:
- Small values below 0x10000 (likely stack frame sizes) [sourcexp_ida.py:288-289]()
- Single-bit flags (powers of 2) [sourcexp_ida.py:297-299]()
- Mask patterns like 0xFFFFFF00 [sourcexp_ida.py:291-294]()

This heuristic is identical to the one used in source code export, ensuring comparability [exporters/base_support.py:88-111]().

**Sources:** [sourcexp_ida.py:278-301](), [exporters/base_support.py:88-111]()

## Heuristic Function Name Recovery

When binaries contain debug information or descriptive strings, Pigaios attempts to guess function names through two complementary methods:

### Source File String Extraction

The `get_source_strings()` function scans string literals for file paths matching the pattern defined in `SOURCE_FILES_REGEXP`:

```
r"([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )"
```

When a source file string is found, data references to it are analyzed to identify which functions reference it [sourcexp_ida.py:164-192](). This creates associations between binary functions and their likely source files, stored in the `source_files` table.

### Function Name Guessing from Strings

The `guess_function_names()` function searches for identifier-like strings using `FUNCTION_NAMES_REGEXP`:

```
r"([a-z_][a-z0-9_]+((::)+[a-z_][a-z0-9_]+)*)"
```

For each candidate string, the function checks if it appears to be a function name using `seems_function_name()` [sourcexp_ida.py:195-199](), which filters out common words in `NOT_FUNCTION_NAMES` and requires at least 6 characters. If the candidate is referenced by exactly one function (rarity check), it becomes a high-confidence guess [sourcexp_ida.py:234-235]().

**Sources:** [sourcexp_ida.py:164-247](), [sourcexp_ida.py:690-697]()

## Integration with IDA API

Pigaios uses several key IDA Python APIs to extract features:

| API Function | Purpose | Used In |
|--------------|---------|---------|
| `Functions()` | Iterate all functions | [sourcexp_ida.py:715-733]() |
| `get_func()` | Get function object | [sourcexp_ida.py:495]() |
| `FlowChart()` | Get basic block flow graph | [sourcexp_ida.py:534]() |
| `decode_insn()` | Decode instruction operands | [sourcexp_ida.py:253-263]() |
| `is_conditional_branch_or_jump()` | Detect conditional branches | [sourcexp_ida.py:266-274]() |
| `is_call_insn()` | Detect call instructions | [sourcexp_ida.py:561]() |
| `CodeRefsFrom()` | Get code references (calls) | [sourcexp_ida.py:571]() |
| `DataRefsFrom()` | Get data references (globals) | [sourcexp_ida.py:444]() |
| `get_switch_info()` | Extract switch statement info | [sourcexp_ida.py:468]() |
| `get_type()` / `GuessType()` | Get function prototype | [sourcexp_ida.py:501-503]() |
| `Strings()` | Get string literals | [sourcexp_ida.py:165-166]() |

The plugin maintains compatibility with both IDA 6.x and 7.x through the `diaphora_decode()` wrapper [sourcexp_ida.py:253-263]().

**Sources:** [sourcexp_ida.py:1-781]()

## Hooks for Project-Specific Customization

The exporter supports optional project-specific customization through a hooks interface. If a Python script path is specified, it's loaded dynamically and must export a `PigaiosHooks` class [sourcexp_ida.py:330-356]().

The hooks interface provides three customization points:

```mermaid
graph TB
    HOOK1["get_export_range()"]
    DESC1["Returns (start_ea, end_ea)<br/>to limit export range"]
    
    HOOK2["before_export_function(f, func_name)"]
    DESC2["Called before exporting each function<br/>Return False to skip function"]
    
    HOOK3["after_export_function(d)"]
    DESC3["Called after feature extraction<br/>Modify feature dictionary<br/>Return modified dict"]
    
    HOOK1 -.-> DESC1
    HOOK2 -.-> DESC2
    HOOK3 -.-> DESC3
    
    EXPORT["do_export(f)"]
    EXPORT --> |"Before extraction"| HOOK2
    EXPORT --> |"After extraction"| HOOK3
    
    MAIN["export()"]
    MAIN --> |"Get range"| HOOK1
```

The feature dictionary passed to `after_export_function()` contains keys matching the database columns: `ea`, `name`, `prototype`, `prototype2`, `conditions`, `constants`, `constants_json`, `loops`, `switchs`, `switchs_json`, `calls`, `externals`, `recursive`, `indirects`, `globals`, `callees_json` [sourcexp_ida.py:651-676]().

For hook implementation examples, see [Customization Hooks](#8.4).

**Sources:** [sourcexp_ida.py:330-356](), [sourcexp_ida.py:505-627]()

## Export Performance Characteristics

The export process is designed for interactive use within IDA Pro. Key performance considerations:

- **Transaction mode**: Uses `PRAGMA synchronous = OFF` and wraps export in single transaction for speed [sourcexp_ida.py:702-703]()
- **Progress display**: Shows wait box with progress percentage and time estimates [sourcexp_ida.py:706-732]()
- **Index creation**: Defers index creation until after all data is inserted [sourcexp_ida.py:750-760]()
- **No parallelization**: Runs in single thread due to IDA API constraints (unlike source export which uses multiprocessing)

Typical export times range from seconds for small binaries to several minutes for large binaries with thousands of functions.

**Sources:** [sourcexp_ida.py:699-766]()

---

# Page: Binary Export Plugin

# Binary Export Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



## Purpose and Scope

This page documents the `sourcexp_ida.py` plugin, which extracts features from IDA Pro databases and stores them in a SQLite database for subsequent matching against source code. The plugin is the binary-side counterpart to the Clang-based source code exporter (see [Clang Exporter](#4.2)). 

For details on the specific feature extraction algorithms and heuristics used by this plugin, see [Feature Extraction Process](#5.2). For information on how the exported database is consumed by the matching engine, see [Core Matching Algorithm](#6.1).

**Sources:** [README.md:1-159](), [sourcexp_ida.py:1-19]()

## Overview

The binary export plugin is implemented as an IDA Python script that can be executed within IDA Pro to analyze a loaded binary. It extracts function-level features including control flow characteristics, constants, callgraph relationships, and heuristically-guessed function names. All extracted data is stored in a SQLite database with a schema parallel to the source code database, enabling feature comparison during the matching phase.

The plugin supports customization through a project-specific hooks system, allowing users to control which functions are exported and modify feature data before it is written to the database.

**Sources:** [sourcexp_ida.py:1-782](), [README.md:42-137]()

## Core Architecture

### CBinaryToSourceExporter Class

The `CBinaryToSourceExporter` class is the primary orchestrator for the binary export process. It manages database creation, schema definition, function iteration, and feature extraction.

```mermaid
graph TB
    subgraph "CBinaryToSourceExporter Class"
        INIT["__init__(hooks=None)<br/>Initialize exporter"]
        CREATE_DB["create_database(sqlite_db)<br/>Create SQLite file"]
        SCHEMA["create_schema()<br/>Define tables and indexes"]
        EXPORT["export(filename)<br/>Main entry point"]
        DO_EXPORT["do_export(f)<br/>Export single function"]
        
        INIT --> EXPORT
        EXPORT --> CREATE_DB
        CREATE_DB --> SCHEMA
        EXPORT --> DO_EXPORT
    end
    
    subgraph "Feature Extraction Methods"
        PARSE_OPS["parse_operands(ea, ...)<br/>Extract constants/externals"]
        PARSE_SWITCH["parse_switches(ea, switches)<br/>Extract switch cases"]
    end
    
    subgraph "Helper Methods"
        SAVE_SRC["save_source_files(d)<br/>Store source file hints"]
        SAVE_GUESS["save_guessed_function_names(strings)<br/>Store guessed names"]
        LOAD_HOOKS["load_hooks()<br/>Load project hooks"]
    end
    
    DO_EXPORT --> PARSE_OPS
    DO_EXPORT --> PARSE_SWITCH
    EXPORT --> SAVE_SRC
    EXPORT --> SAVE_GUESS
    INIT --> LOAD_HOOKS
    
    IDA_API["IDA Pro API<br/>Functions, FlowChart,<br/>CodeRefsFrom, etc."]
    IDA_API --> DO_EXPORT
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `db` | `sqlite3.Connection` | Database connection for storing features |
| `hooks` | `PigaiosHooks` or `None` | Optional project-specific customization hooks |
| `use_decompiler` | `bool` | Whether to use Hex-Rays decompiler (unused in export) |
| `project_script` | `str` or `None` | Path to project-specific Python script |
| `names` | `dict` | Cached mapping of addresses to symbol names |
| `debug` | `bool` | Enable debug output during export |

**Sources:** [sourcexp_ida.py:317-356](), [sourcexp_ida.py:699-766]()

### Database Schema

The plugin creates a SQLite database with four primary tables that mirror the source code database schema:

```mermaid
erDiagram
    functions ||--o{ constants : "has"
    functions ||--o{ callgraph : "calls"
    functions ||--o{ source_files : "hints"
    
    functions {
        integer id PK
        text ea
        text name
        text prototype
        text prototype2
        integer conditions
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        integer recursive
        integer indirects
        integer globals
        text guessed_name
        text all_guessed_names
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    source_files {
        integer id PK
        text full_path
        text basename
        text ea FK
    }
    
    version {
        text value
        text status
    }
```

**Table Descriptions:**

- **functions**: One row per exported function containing all extracted features
- **callgraph**: Caller-callee relationships for building the callgraph
- **constants**: Individual constants (strings and large numeric values) extracted from functions
- **source_files**: Hints about source files found in strings, associated with function addresses
- **version**: Schema version and export completion status

**Sources:** [sourcexp_ida.py:374-429]()

## Export Workflow

### Main Export Process

The export process follows a three-phase workflow:

```mermaid
flowchart TB
    START["main() or export()"]
    
    subgraph "Phase 1: Initialization"
        CREATE["create_database()<br/>Create SQLite file"]
        SCHEMA["create_schema()<br/>Create tables"]
        PRAGMA["Execute PRAGMA synchronous = OFF<br/>BEGIN transaction"]
        HOOKS["load_hooks()<br/>Load project hooks if configured"]
    end
    
    subgraph "Phase 2: Function Export"
        GET_RANGE["Get export range<br/>hooks.get_export_range() or<br/>inf_get_min_ea/max_ea()"]
        ITERATE["Iterate Functions(start_ea, end_ea)"]
        LOOP["For each function"]
        DO_EXPORT["do_export(f)<br/>Extract and store features"]
        PROGRESS["Update wait box<br/>Show progress/time"]
        
        ITERATE --> LOOP
        LOOP --> DO_EXPORT
        DO_EXPORT --> PROGRESS
        PROGRESS --> LOOP
    end
    
    subgraph "Phase 3: Post-processing"
        STRINGS["get_source_strings()<br/>Find source file references"]
        SAVE_SRC["save_source_files(d)<br/>Store source hints"]
        GUESS["guess_function_names(strings)<br/>Heuristically guess names"]
        SAVE_GUESS["save_guessed_function_names()<br/>Store guessed names"]
        INDEXES["Create database indexes"]
        COMMIT["COMMIT transaction<br/>Update version status"]
    end
    
    START --> CREATE
    CREATE --> SCHEMA
    SCHEMA --> PRAGMA
    PRAGMA --> HOOKS
    HOOKS --> GET_RANGE
    GET_RANGE --> ITERATE
    LOOP --> STRINGS
    STRINGS --> SAVE_SRC
    SAVE_SRC --> GUESS
    GUESS --> SAVE_GUESS
    SAVE_GUESS --> INDEXES
    INDEXES --> COMMIT
```

**Sources:** [sourcexp_ida.py:699-766]()

### Single Function Export

The `do_export()` method extracts features from a single function:

```mermaid
flowchart TB
    START["do_export(f)"]
    
    subgraph "Initialization"
        GET_FUNC["get_func(f)<br/>Get function object"]
        GET_NAME["get_func_name(f)"]
        GET_TYPE["get_type(f) or GuessType(f)"]
        BEFORE_HOOK["hooks.before_export_function()<br/>Return False to skip"]
    end
    
    subgraph "Variables"
        INIT_VARS["Initialize:<br/>conditions=0, constants=set(),<br/>externals=set(), switches=[],<br/>calls=set(), loops=0, etc."]
    end
    
    subgraph "Basic Block Iteration"
        FLOWCHART["FlowChart(func)<br/>Get all basic blocks"]
        BB_LOOP["For each block in flow"]
        HEAD_LOOP["For each ea in Heads(block)"]
        
        BB_REL["Track bb_relations[block_ea]<br/>Successors and predecessors"]
        CHECK_COND["is_conditional_branch_or_jump(ea)<br/>conditions += 1"]
        CHECK_INDIRECT["is_call_insn(ea) and<br/>no CodeRefsFrom<br/>indirects += 1"]
        PARSE_OPS["parse_operands(ea, ...)<br/>Extract constants/externals/globals"]
        PARSE_SWITCH["parse_switches(ea, switches)<br/>Extract switch info"]
        PARSE_CALLS["CodeRefsFrom(ea, 0)<br/>Extract function calls"]
        CHECK_RECURSIVE["Check if calls self<br/>recursive = True"]
    end
    
    subgraph "Loop Detection"
        TARJAN["strongly_connected_components(bb_relations)<br/>Tarjan's algorithm"]
        COUNT_LOOPS["Count SCCs with size > 1<br/>or self-loops"]
    end
    
    subgraph "Database Storage"
        AFTER_HOOK["hooks.after_export_function(d)<br/>Modify feature dict"]
        INSERT_FUNC["INSERT INTO functions"]
        INSERT_CG["INSERT INTO callgraph<br/>For each callee"]
        INSERT_CONST["INSERT INTO constants<br/>For string constants"]
    end
    
    START --> GET_FUNC
    GET_FUNC --> GET_NAME
    GET_NAME --> GET_TYPE
    GET_TYPE --> BEFORE_HOOK
    BEFORE_HOOK --> INIT_VARS
    INIT_VARS --> FLOWCHART
    FLOWCHART --> BB_LOOP
    BB_LOOP --> HEAD_LOOP
    HEAD_LOOP --> BB_REL
    BB_REL --> CHECK_COND
    CHECK_COND --> CHECK_INDIRECT
    CHECK_INDIRECT --> PARSE_OPS
    PARSE_OPS --> PARSE_SWITCH
    PARSE_SWITCH --> PARSE_CALLS
    PARSE_CALLS --> CHECK_RECURSIVE
    CHECK_RECURSIVE --> HEAD_LOOP
    BB_LOOP --> TARJAN
    TARJAN --> COUNT_LOOPS
    COUNT_LOOPS --> AFTER_HOOK
    AFTER_HOOK --> INSERT_FUNC
    INSERT_FUNC --> INSERT_CG
    INSERT_CG --> INSERT_CONST
```

**Sources:** [sourcexp_ida.py:494-649]()

## Hook System for Customization

The plugin supports project-specific customization through a hooks system. Users can provide a Python script that implements a `PigaiosHooks` class to control the export process.

### Hook Interface

The hooks class can implement the following methods:

| Method | Parameters | Return Value | Purpose |
|--------|-----------|--------------|---------|
| `get_export_range()` | None | `(start_ea, end_ea)` | Define which address range to export |
| `before_export_function()` | `f` (address), `func_name` (str) | `bool` | Return `False` to skip exporting this function |
| `after_export_function()` | `d` (dict) | Modified `dict` | Modify function feature dictionary before database insertion |

### Loading Hooks

The `load_hooks()` method loads the project-specific script:

```mermaid
flowchart LR
    START["load_hooks()"]
    CHECK["project_script<br/>is not None?"]
    LOAD["imp.load_source('pigaios_hooks',<br/>project_script)"]
    VALIDATE["Check for HOOKS dict<br/>and PigaiosHooks class"]
    INSTANTIATE["self.hooks = hook_class(self)"]
    
    START --> CHECK
    CHECK -->|Yes| LOAD
    CHECK -->|No| RETURN_TRUE["return True"]
    LOAD --> VALIDATE
    VALIDATE --> INSTANTIATE
    INSTANTIATE --> RETURN_TRUE
    VALIDATE -->|Error| RETURN_FALSE["log error<br/>return False"]
```

**Sources:** [sourcexp_ida.py:330-356]()

## Helper Functions and Utilities

### Source File Detection

The `get_source_strings()` function scans the binary for strings that match source file path patterns:

**Key Steps:**
1. Iterate all strings in the binary using `Strings()`
2. Apply regex pattern `SOURCE_FILES_REGEXP` to find file paths
3. Identify programming language based on file extension
4. Track data references to these strings
5. Associate source files with functions that reference them

**Regex Pattern:** `r"([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )"`

**Supported Languages:** C, C++, Objective-C, Rust, Golang, OCaml

**Sources:** [sourcexp_ida.py:117-192]()

### Function Name Guessing

The `guess_function_names()` function heuristically identifies likely function names from strings:

```mermaid
flowchart TB
    START["guess_function_names(strings_list)"]
    
    subgraph "Pattern Matching"
        SCAN["For each string s"]
        REGEX["Apply FUNCTION_NAMES_REGEXP"]
        CHECK["seems_function_name(candidate)<br/>Length >= 6<br/>Not in NOT_FUNCTION_NAMES<br/>Not all uppercase"]
    end
    
    subgraph "Reference Tracking"
        REFS["DataRefsTo(s.ea)"]
        FUNC["get_func(ref)"]
        TRACK["Track rarity[candidate]<br/>and func_names[func_ea]"]
    end
    
    subgraph "Uniqueness Filtering"
        FILTER["For each function:<br/>Keep only candidates where<br/>rarity[candidate] == 1"]
        DECIDE["If 1 unique candidate:<br/>best guess = candidate<br/>Else: best guess = None"]
    end
    
    START --> SCAN
    SCAN --> REGEX
    REGEX --> CHECK
    CHECK --> REFS
    REFS --> FUNC
    FUNC --> TRACK
    TRACK --> SCAN
    SCAN --> FILTER
    FILTER --> DECIDE
```

**Heuristic Rules:**
- Function name must be at least 6 characters
- Must not be in `NOT_FUNCTION_NAMES` list (common English words)
- Must not be all uppercase (likely a constant/macro)
- Must have exactly one function reference (uniqueness test)

**Sources:** [sourcexp_ida.py:195-247]()

### Constant Filtering

The `constant_filter()` function determines which immediate values should be considered significant constants:

**Exclusion Criteria:**
- Values less than `0x10000` (65536)
- Values with patterns like `0xFFFFFF00` (small negative numbers)
- Powers of 2 (likely flags or bit masks)

**Sources:** [sourcexp_ida.py:278-301]()

### IDA Version Compatibility

The `diaphora_decode()` function provides compatibility between IDA 6.x and 7.x APIs for instruction decoding:

```mermaid
flowchart LR
    DECODE["diaphora_decode(ea)"]
    CHECK["KERNEL_VERSION<br/>starts with?"]
    IDA7["IDA 7.x:<br/>ins = insn_t()<br/>decode_insn(ins, ea)"]
    IDA6["IDA 6.x:<br/>decode_insn(ea)<br/>use global cmd"]
    ERROR["Unsupported version<br/>raise Exception"]
    
    DECODE --> CHECK
    CHECK -->|"7."| IDA7
    CHECK -->|"6."| IDA6
    CHECK -->|Other| ERROR
    IDA7 --> RETURN["return (decoded_size, ins)"]
    IDA6 --> RETURN
```

**Sources:** [sourcexp_ida.py:250-263]()

## Usage

### Standalone Execution

To export a binary database, run the plugin from within IDA Pro:

1. Open the target binary in IDA Pro
2. Wait for auto-analysis to complete
3. Run the script via **File → Script file** or press `Alt+F7`
4. Select `sourcexp_ida.py`

The plugin will create a SQLite database named `<idb_basename>-src.sqlite` in the same directory as the IDB file.

**Sources:** [sourcexp_ida.py:768-781](), [README.md:133-137]()

### Programmatic Use

The class can also be instantiated and used programmatically:

```python
# Example usage from other plugins
from sourcexp_ida import CBinaryToSourceExporter

exporter = CBinaryToSourceExporter()
exporter.export(filename="custom_export.sqlite")
```

**Custom Hook Example:**

```python
# my_hooks.py
class MyHooks:
    def __init__(self, exporter):
        self.exporter = exporter
    
    def get_export_range(self):
        # Only export .text section
        return (0x401000, 0x450000)
    
    def before_export_function(self, f, func_name):
        # Skip functions starting with "sub_"
        if func_name.startswith("sub_"):
            return False
        return True
    
    def after_export_function(self, d):
        # Modify exported data
        d["custom_field"] = "custom_value"
        return d

HOOKS = {"PigaiosHooks": MyHooks}
```

**Sources:** [sourcexp_ida.py:330-356]()

### Global Constants

The plugin defines several important global constants:

| Constant | Purpose |
|----------|---------|
| `VERSION_VALUE` | Plugin version string stored in database |
| `BANNED_FUNCTIONS` | List of compiler-inserted functions to ignore (e.g., `__stack_chk_fail`) |
| `SOURCE_FILES_REGEXP` | Regex pattern for detecting source file paths in strings |
| `FUNCTION_NAMES_REGEXP` | Regex pattern for extracting potential function names |
| `NOT_FUNCTION_NAMES` | List of common English words to exclude from function name guessing |
| `LANGS` | Mapping of language names to file extensions |

**Sources:** [sourcexp_ida.py:45-146]()

## Output Database Structure

After export completes, the SQLite database contains:

- **Indexed tables** for fast querying during matching
- **JSON-encoded arrays** for complex data (constants, switches, callees)
- **Version metadata** indicating export completion
- **Source file hints** extracted from debug strings
- **Guessed function names** from string analysis

The database can be inspected using any SQLite client:

```bash
$ sqlite3 binary-src.sqlite
sqlite> .schema functions
sqlite> SELECT name, conditions, loops FROM functions LIMIT 5;
```

**Sources:** [sourcexp_ida.py:750-765](), [README.md:119-131]()

---

# Page: Feature Extraction Process

# Feature Extraction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This page details the methods and algorithms used to extract features from compiled binary functions within IDA Pro databases. These features form the basis for matching binary functions to their source code counterparts. For the overall binary export plugin architecture and database schema, see [Binary Export Plugin](#5.1). For how these extracted features are used during matching, see [Function Comparison Logic](#6.3).

## Extracted Feature Set

The feature extraction process collects the following attributes from each function in the binary:

| Feature | Type | Description | Database Column |
|---------|------|-------------|-----------------|
| Function Name | String | IDA-assigned or user-defined function name | `name` |
| Prototype | String | Function type signature from IDA | `prototype`, `prototype2` |
| Conditional Branches | Integer | Count of conditional jumps/branches | `conditions` |
| Constants | Set | Numeric and string constants used | `constants`, `constants_json` |
| Loops | Integer | Count of loop structures (via SCC) | `loops` |
| Switch Statements | List | Switch case counts and values | `switchs`, `switchs_json` |
| Calls | Integer | Count of function calls made | `calls` |
| Callees | Dictionary | Called function names and frequencies | `callees_json` |
| External References | Integer | Count of external symbols referenced | `externals` |
| Recursive | Boolean | Whether function calls itself | `recursive` |
| Indirect Calls | Integer | Count of indirect/computed calls | `indirects` |
| Global Variables | Integer | Count of global variable accesses | `globals` |
| Guessed Name | String | Heuristically inferred function name | `guessed_name` |
| Source File | String | Associated source file path (if found) | `source_files` table |

Sources: [sourcexp_ida.py:376-418](), [sourcexp_ida.py:494-649]()

## Feature Extraction Pipeline

The feature extraction process follows this sequence for each function:

```mermaid
flowchart TB
    Start["do_export(f)"]
    GetFunc["get_func(f)<br/>Get IDA func_t object"]
    Init["Initialize feature variables:<br/>- conditions = 0<br/>- constants = set()<br/>- switches = []<br/>- calls = set()<br/>- callees = {}<br/>- loops = 0<br/>- externals = set()<br/>- globals_uses = set()<br/>- bb_relations = {}"]
    
    FlowChart["FlowChart(func)<br/>Get CFG basic blocks"]
    
    IterBB["For each block in flow"]
    IterInstr["For each ea in Heads(block.start_ea, block.end_ea)"]
    
    BBRel["Record bb_relations[block_ea]<br/>successors and predecessors"]
    
    CheckCond["is_conditional_branch_or_jump(ea)?"]
    IncCond["conditions += 1"]
    
    CheckCall["is_call_insn(ea)?<br/>CodeRefsFrom(ea) == 0?"]
    IncIndirect["indirects += 1"]
    
    ParseOper["parse_operands(ea)<br/>Extract constants,<br/>externals, globals"]
    
    ParseSwitch["parse_switches(ea)<br/>Extract switch info"]
    
    ParseCalls["CodeRefsFrom(ea, 0)<br/>Extract call targets"]
    AddCallee["Add to calls set<br/>Update callees dict"]
    CheckRecur["target == func.start_ea?"]
    SetRecur["recursive = True"]
    
    BBRelDone["bb_relations complete"]
    Tarjan["strongly_connected_components<br/>(bb_relations)"]
    CountLoops["Count SCCs with len > 1<br/>or self-loops"]
    
    SaveDB["INSERT INTO functions(...)<br/>INSERT INTO callgraph(...)<br/>INSERT INTO constants(...)"]
    
    Start --> GetFunc
    GetFunc --> Init
    Init --> FlowChart
    FlowChart --> IterBB
    IterBB --> IterInstr
    
    IterInstr --> BBRel
    BBRel --> CheckCond
    CheckCond -->|Yes| IncCond
    CheckCond -->|No| CheckCall
    IncCond --> CheckCall
    
    CheckCall -->|Yes| IncIndirect
    CheckCall -->|No| ParseOper
    IncIndirect --> ParseOper
    
    ParseOper --> ParseSwitch
    ParseSwitch --> ParseCalls
    ParseCalls -->|Has call| AddCallee
    ParseCalls -->|No call| IterInstr
    AddCallee --> CheckRecur
    CheckRecur -->|Yes| SetRecur
    CheckRecur -->|No| IterInstr
    SetRecur --> IterInstr
    
    IterInstr -->|Next instruction| IterInstr
    IterInstr -->|Block done| IterBB
    IterBB -->|Next block| IterBB
    IterBB -->|All blocks done| BBRelDone
    
    BBRelDone --> Tarjan
    Tarjan --> CountLoops
    CountLoops --> SaveDB
```

Sources: [sourcexp_ida.py:494-649]()

## Conditional Branch Extraction

Conditional branches are identified by examining the instruction mnemonic at each address. The `is_conditional_branch_or_jump()` function detects instructions that begin with `j` or `b` but are not unconditional jumps (`jmp`, `b`).

```mermaid
flowchart LR
    EA["Instruction Address"]
    Mnem["print_insn_mnem(ea)"]
    Check["First char in ['j', 'b']<br/>AND<br/>mnem not in ['jmp', 'b']"]
    Result["Is Conditional"]
    
    EA --> Mnem
    Mnem --> Check
    Check -->|Yes| Result
```

**Implementation Details:**
- ARM conditionals: `beq`, `bne`, `bgt`, etc.
- x86 conditionals: `je`, `jne`, `jz`, `jl`, `jg`, etc.
- Counter incremented once per conditional instruction

Sources: [sourcexp_ida.py:266-274](), [sourcexp_ida.py:556-559]()

## Constant Extraction

Constants are extracted from instruction operands and filtered to exclude noise values. The extraction distinguishes between numeric constants and string constants.

### Numeric Constants

The `parse_operands()` method iterates through operands using `decode_insn()` to get the instruction structure:

```mermaid
flowchart TB
    Decode["diaphora_decode(ea)<br/>Get insn_t structure"]
    IterOps["For oper in ins.ops"]
    CheckType["oper.type == o_imm?"]
    CheckConst["is_constant(oper, ea)<br/>Not a data reference?"]
    Filter["constant_filter(oper.value)<br/>Filter noise values"]
    Add["constants.add(oper.value)"]
    
    Decode --> IterOps
    IterOps --> CheckType
    CheckType -->|Yes| CheckConst
    CheckType -->|No| IterOps
    CheckConst -->|Yes| Filter
    CheckConst -->|No| IterOps
    Filter -->|Pass| Add
    Filter -->|Fail| IterOps
    Add --> IterOps
```

**Constant Filtering Rules** (`constant_filter()` at [sourcexp_ida.py:278-301]()):
- Reject values < 0x10000 (small values, likely stack offsets)
- Reject sign-extended bytes: `0xFFFFFF00`, `0xFFFF00`, etc.
- Reject single-bit flags: `1 << i` for any i from 0 to 63

Sources: [sourcexp_ida.py:431-465](), [sourcexp_ida.py:278-301](), [sourcexp_ida.py:304-310]()

### String Constants

String constants are extracted by following data references from instructions:

```mermaid
flowchart TB
    DataRefs["DataRefsFrom(ea)"]
    CheckFunc["get_func(dref) == None?"]
    CheckSeg["dref outside segment?"]
    GetStr["get_strlit_contents(dref)"]
    CheckLen["len(str_constant) > 1?"]
    AddStr["constants.add(str_constant)"]
    
    DataRefs --> CheckFunc
    CheckFunc -->|Yes| CheckSeg
    CheckFunc -->|No| DataRefs
    CheckSeg --> GetStr
    GetStr --> CheckLen
    CheckLen -->|Yes| AddStr
    CheckLen -->|No| DataRefs
    AddStr --> DataRefs
```

Sources: [sourcexp_ida.py:444-463]()

## Switch Statement Extraction

Switch statements are extracted using IDA's `get_switch_info()` API, which identifies compiler-generated jump tables:

```mermaid
flowchart LR
    EA["Instruction ea"]
    GetSwitch["get_switch_info(ea)"]
    CheckSwitch["switch != None?"]
    GetSize["switch.get_jtable_size()"]
    CalcCases["calc_switch_cases(ea, switch)"]
    ExtractVals["Extract case values<br/>from results.cases"]
    Append["switches.append([<br/>  switch_cases,<br/>  case_values<br/>])"]
    
    EA --> GetSwitch
    GetSwitch --> CheckSwitch
    CheckSwitch -->|Yes| GetSize
    CheckSwitch -->|No| Skip["Skip"]
    GetSize --> CalcCases
    CalcCases --> ExtractVals
    ExtractVals --> Append
```

**Switch Data Structure:**
Each switch is stored as a list: `[number_of_cases, [case_value_1, case_value_2, ...]]`

**IDAPython Version Handling:**
The code includes a workaround for IDA64 bugs where `results.cases[idx]` may not be iterable. The `can_iter` flag checks for `__iter__` before accessing case values.

Sources: [sourcexp_ida.py:467-492]()

## Call Graph Extraction

The call graph is constructed by examining code cross-references from each instruction:

```mermaid
flowchart TB
    Instr["For each instruction ea"]
    GetXrefs["CodeRefsFrom(ea, 0)"]
    CheckCount["len(xrefs) == 1?"]
    GetName["get_func_name(xrefs[0])"]
    CheckBanned["name in BANNED_FUNCTIONS?"]
    GetFunc["get_func(xrefs[0])"]
    CheckDiff["func_obj.start_ea != func.start_ea?"]
    AddCall["calls.add(tmp_ea)<br/>callees[name] += 1"]
    SetRecursive["recursive = True"]
    
    InsertCG["INSERT INTO callgraph<br/>(caller, callee)<br/>VALUES (f, callee)"]
    
    Instr --> GetXrefs
    GetXrefs --> CheckCount
    CheckCount -->|Yes| GetName
    CheckCount -->|No| Instr
    GetName --> CheckBanned
    CheckBanned -->|Not banned| GetFunc
    CheckBanned -->|Banned| Instr
    GetFunc --> CheckDiff
    CheckDiff -->|Different| AddCall
    CheckDiff -->|Same| SetRecursive
    AddCall --> Instr
    SetRecursive --> Instr
    
    Instr -->|All done| InsertCG
```

**Banned Functions:**
The `BANNED_FUNCTIONS` list at [sourcexp_ida.py:48-115]() excludes security wrapper functions like `__stack_chk_fail`, `__printf_chk`, etc., which are not meaningful for matching purposes.

**Callees Dictionary:**
Stores call frequency: `{"function_name": call_count, ...}`. This helps identify which functions are called more frequently, useful for matching.

Sources: [sourcexp_ida.py:570-586](), [sourcexp_ida.py:640-642](), [sourcexp_ida.py:48-115]()

## Loop Detection Using Tarjan's Algorithm

Loop detection is performed by identifying strongly connected components (SCCs) in the basic block control flow graph.

### Basic Block Relation Graph Construction

```mermaid
flowchart TB
    BBFlow["FlowChart(func)"]
    IterBB["For each block"]
    InitRel["bb_relations[block_ea] = []"]
    IterSucc["For succ_block in block.succs()"]
    AddSucc["bb_relations[block_ea].append(<br/>  succ_block.start_ea<br/>)"]
    IterPred["For pred_block in block.preds()"]
    AddPred["bb_relations[pred_block.start_ea]<br/>.append(block.start_ea)"]
    
    BBFlow --> IterBB
    IterBB --> InitRel
    InitRel --> IterSucc
    IterSucc --> AddSucc
    AddSucc --> IterSucc
    IterSucc -->|Done| IterPred
    IterPred --> AddPred
    AddPred --> IterPred
    IterPred -->|Done| IterBB
```

The `bb_relations` dictionary maps each basic block address to a list of its successor block addresses, forming a directed graph representation.

Sources: [sourcexp_ida.py:532-554]()

### Tarjan SCC Algorithm Application

```mermaid
flowchart TB
    BBRel["bb_relations<br/>Dictionary: {block_ea: [succ1, succ2, ...]}"]
    Tarjan["strongly_connected_components<br/>(bb_relations)"]
    
    subgraph "Tarjan Algorithm (tarjan_sort.py)"
        Init["low = {}<br/>stack = []<br/>result = []"]
        Visit["visit(node):<br/>DFS traversal"]
        CheckLow["num == low[node]?"]
        CreateSCC["Extract SCC from stack<br/>component = tuple(stack[stack_pos:])"]
        UpdateLow["Set low[item] = len(graph)<br/>for all in component"]
    end
    
    IterSCC["For sc in strongly_connected"]
    CheckSize["len(sc) > 1?"]
    CheckSelf["sc[0] in bb_relations[sc[0]]?"]
    IncLoop["loops += 1"]
    
    BBRel --> Tarjan
    Tarjan --> Init
    Init --> Visit
    Visit --> CheckLow
    CheckLow -->|Yes| CreateSCC
    CreateSCC --> UpdateLow
    UpdateLow --> IterSCC
    
    IterSCC --> CheckSize
    CheckSize -->|Yes| IncLoop
    CheckSize -->|No| CheckSelf
    CheckSelf -->|Yes| IncLoop
    CheckSelf -->|No| IterSCC
    IncLoop --> IterSCC
```

**Loop Identification Logic:**
1. **Multi-block SCCs**: Any SCC with more than one basic block is a loop
2. **Self-loops**: Single-block SCCs where the block has an edge to itself

The `strongly_connected_components()` function from [others/tarjan_sort.py:8-41]() implements Tarjan's algorithm with O(V+E) complexity.

Sources: [sourcexp_ida.py:588-601](), [others/tarjan_sort.py:8-41]()

## External Reference Extraction

External references include both named symbols and global variable accesses:

```mermaid
flowchart TB
    DataRefs["DataRefsFrom(ea)"]
    CheckFunc["get_func(dref) == None?"]
    CheckInNames["dref in self.names?"]
    AddName["externals.add(<br/>  self.names[dref]<br/>)"]
    GetFuncName["tmp = get_func_name(dref)<br/>or '0x%x' % dref"]
    AddTmp["externals.add(tmp)"]
    
    CheckSeg["dref outside segment?"]
    AddGlobal["globals_uses.add(ea)"]
    
    DataRefs --> CheckFunc
    CheckFunc -->|Yes| CheckInNames
    CheckFunc -->|No| DataRefs
    CheckInNames -->|Yes| AddName
    CheckInNames -->|No| GetFuncName
    GetFuncName --> AddTmp
    AddName --> CheckSeg
    AddTmp --> CheckSeg
    CheckSeg -->|Yes| AddGlobal
    CheckSeg -->|No| DataRefs
    AddGlobal --> DataRefs
```

**Global Variable Detection:**
An instruction accesses a global variable if it references data outside the current segment boundaries (`seg_start_ea` to `seg_end_ea`).

Sources: [sourcexp_ida.py:440-458]()

## Indirect Call Detection

Indirect calls are identified when an instruction is a call but has no static code references:

```mermaid
flowchart LR
    Instr["is_call_insn(ea)?"]
    CheckRefs["len(CodeRefsFrom(ea, 0)) == 0?"]
    Inc["indirects += 1"]
    
    Instr -->|Yes| CheckRefs
    CheckRefs -->|Yes| Inc
```

This detects function pointer calls, virtual method calls, and other dynamically computed call targets.

Sources: [sourcexp_ida.py:561-562]()

## Source File Discovery

Source file paths are discovered by scanning string data in the binary:

```mermaid
flowchart TB
    Strings["Strings()<br/>Get all strings in binary"]
    Setup["strings.setup(strtypes=[0,1])"]
    Iterate["For s in strings"]
    Regex["re.findall(<br/>  SOURCE_FILES_REGEXP,<br/>  str(s)<br/>)"]
    CheckMatch["Match found?"]
    GetRefs["DataRefsTo(s.ea)"]
    HasRefs["len(refs) > 0?"]
    GetFunc["get_func(ref)"]
    Store["d[full_path].append([<br/>  ref, func_name, str(s)<br/>])"]
    
    DetectLang["Detect language from<br/>file extension"]
    
    SaveDB["INSERT INTO source_files<br/>(full_path, basename, ea)"]
    
    Strings --> Setup
    Setup --> Iterate
    Iterate --> Regex
    Regex --> CheckMatch
    CheckMatch -->|Yes| GetRefs
    CheckMatch -->|No| Iterate
    GetRefs --> HasRefs
    HasRefs -->|Yes| GetFunc
    HasRefs -->|No| Iterate
    GetFunc --> Store
    Store --> DetectLang
    DetectLang --> Iterate
    Iterate -->|All done| SaveDB
```

**Source File Regex Pattern** ([sourcexp_ida.py:118]()):
```
([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )
```

This matches file paths ending in C/C++, Objective-C, Rust, Go, or OCaml extensions.

**Language Detection:**
The `LANGS` dictionary at [sourcexp_ida.py:120-127]() maps file extensions to programming languages. Statistics are logged showing the percentage of each language found.

Sources: [sourcexp_ida.py:164-192](), [sourcexp_ida.py:739-745](), [sourcexp_ida.py:118-127]()

## Function Name Guessing

Function names are heuristically guessed by analyzing string references:

```mermaid
flowchart TB
    Strings["strings_list"]
    Regex["re.findall(<br/>  FUNCTION_NAMES_REGEXP,<br/>  str(s)<br/>)"]
    CheckSeems["seems_function_name(candidate)?"]
    GetRefs["DataRefsTo(s.ea)"]
    GetFunc["get_func(ref)"]
    
    BuildRarity["rarity[candidate].add(func.start_ea)"]
    BuildNames["func_names[func.start_ea].add(candidate)"]
    
    FilterRare["Filter candidates where<br/>rarity[candidate] == 1"]
    CheckCount["len(filtered_candidates) == 1?"]
    SetBest["best = filtered_candidates[0]"]
    SetNone["best = None"]
    
    UpdateDB["UPDATE functions<br/>SET guessed_name = ?,<br/>    all_guessed_names = ?<br/>WHERE ea = ?"]
    
    Strings --> Regex
    Regex --> CheckSeems
    CheckSeems -->|Yes| GetRefs
    CheckSeems -->|No| Strings
    GetRefs --> GetFunc
    GetFunc --> BuildRarity
    BuildRarity --> BuildNames
    BuildNames --> Strings
    
    Strings -->|All done| FilterRare
    FilterRare --> CheckCount
    CheckCount -->|Yes| SetBest
    CheckCount -->|No| SetNone
    SetBest --> UpdateDB
    SetNone --> UpdateDB
```

**Function Name Pattern** ([sourcexp_ida.py:130]()):
```
([a-z_][a-z0-9_]+((::)+[a-z_][a-z0-9_]+)*)
```

This matches C/C++ identifiers including namespaced names like `class::method`.

**Filtering Logic:**
- `seems_function_name()`: Rejects names shorter than 6 characters, all-uppercase names, and common words from `NOT_FUNCTION_NAMES` list
- **Rarity Analysis**: Only names that appear in exactly one function are considered unique enough to be the best guess
- If multiple rare candidates exist, all are stored in `all_guessed_names` but `guessed_name` is set to NULL

Sources: [sourcexp_ida.py:195-247](), [sourcexp_ida.py:690-697](), [sourcexp_ida.py:130-146]()

## Prototype Extraction

Function prototypes are extracted using IDA's type system:

```mermaid
flowchart TB
    GetType["get_type(f, tinfo_t(), 0)"]
    CheckNull["prototype == None?"]
    GuessType["GuessType(f)"]
    
    GetLocal["get_local_tinfo(f)"]
    CheckLocal["rv != None?"]
    ExtractFields["(typei, fields) = rv"]
    PrintType["idc_print_type(typei, fields,<br/>  func_name, PRTYPE_1LINE)"]
    
    Store["Store prototype<br/>and prototype2"]
    
    GetType --> CheckNull
    CheckNull -->|Yes| GuessType
    CheckNull -->|No| GetLocal
    GuessType --> GetLocal
    
    GetLocal --> CheckLocal
    CheckLocal -->|Yes| ExtractFields
    CheckLocal -->|No| Store
    ExtractFields --> PrintType
    PrintType --> Store
```

Two prototype fields are stored:
- `prototype`: From `get_type()` or `GuessType()`
- `prototype2`: From `get_local_tinfo()` with full type information

Sources: [sourcexp_ida.py:500-516]()

## Feature Storage and Indexing

After extraction, features are stored in the SQLite database with indexes for efficient querying:

**Database Insertion:**
```sql
INSERT INTO functions(
  ea, name, prototype, prototype2, conditions,
  constants, constants_json, loops, switchs,
  switchs_json, calls, externals, recursive,
  indirects, globals, callees_json
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
```

**Index Creation** (for matching queries):
- `idx_functions_01`: `(name, conditions, constants_json)` - for name-based matching
- `idx_functions_02`: `(conditions, constants_json)` - for attribute-based matching
- `idx_functions_03`: `(guessed_name, all_guessed_names)` - for guessed name lookup
- `idx_source_file`: `(basename)` - for source file association

Sources: [sourcexp_ida.py:629-648](), [sourcexp_ida.py:750-760]()

---

# Page: Matching Engine

# Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_core.py](sourceimp_core.py)

</details>



The Matching Engine is the core component of Pigaios that identifies correspondences between functions in source code and compiled binaries. It implements a sophisticated multi-stage algorithm combining SQL-based queries, callgraph analysis, heuristic scoring, and optional machine learning to progressively discover and verify function matches with high accuracy.

For details on how features are extracted from source code, see [Source Code Processing](#4). For binary feature extraction, see [Binary Analysis with IDA Pro](#5). For ML enhancement of the matching process, see [Machine Learning Enhancement](#7).

---

## Core Architecture

The matching engine is implemented in the `CBinaryToSourceImporter` class, which serves as the central orchestrator for the entire matching process.

### CBinaryToSourceImporter Class Structure

```mermaid
graph TB
    subgraph Initialization["Initialization"]
        INIT["__init__(db_path)"]
        DB[(SQLite Database<br/>Binary: main schema<br/>Source: src schema)]
        CACHES["Initialize Caches:<br/>source_names_cache<br/>source_callees_cache<br/>binary_callees_cache<br/>source_callers_cache<br/>binary_callers_cache<br/>compare_ratios<br/>binary_funcs_cache"]
        ML["ML Model<br/>ml_classifier<br/>ml_model"]
    end
    
    subgraph State["Matching State"]
        BEST["best_matches<br/>dict[src_id] = (ea, name, heur, score, reasons, ml, qr)"]
        DUBIOUS["dubious_matches<br/>dict[src_id] = match_data"]
        COMPARED["being_compared<br/>list[src_id]"]
    end
    
    subgraph Config["Configuration"]
        MINLVL["min_level<br/>Minimum score for calculations"]
        MINDIS["min_display_level<br/>Minimum score to show results"]
        MAXCART["max_cartesian_product<br/>= 10000"]
        PSEUDO["pseudo<br/>Decompiled code cache"]
    end
    
    INIT --> DB
    INIT --> CACHES
    INIT --> ML
    INIT --> State
    INIT --> Config
```

**Sources:** [sourceimp_core.py:157-186]()

The class maintains several critical data structures:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `best_matches` | `dict[int, tuple]` | Maps source function IDs to their best binary match (ea, name, heuristic, score, reasons, ml_score, quick_ratio) |
| `dubious_matches` | `dict[int, tuple]` | Debug information for matches that were discarded during refinement |
| `being_compared` | `list[int]` | Prevents infinite recursion during function comparison |
| `compare_ratios` | `dict[str, tuple]` | Cache of comparison results indexed by "src_id-bin_id" |
| `source_names_cache` | `dict[int, str]` | Cache mapping source function IDs to names |
| `source_callees_cache` | `dict[int, list]` | Cache of callees for each source function |
| `binary_callees_cache` | `dict[int, list]` | Cache of callees for each binary function |
| `source_callers_cache` | `dict[int, list]` | Cache of callers for each source function |
| `binary_callers_cache` | `dict[int, list]` | Cache of callers for each binary function |
| `binary_funcs_cache` | `dict[int, int]` | Cache mapping binary EAs to function IDs |

**Sources:** [sourceimp_core.py:171-182]()

---

## Three-Stage Matching Process

The matching algorithm operates in three distinct stages that progressively discover and refine function matches.

### Process Flow Diagram

```mermaid
flowchart TD
    START["Start Matching"]
    
    subgraph Stage1["Stage 1: Initial SQL-Based Matches"]
        S1A["Attributes Matching<br/>HEUR: ATTRIBUTES_MATCHING"]
        S1B["Rare Constants<br/>HEUR: SAME_RARE_CONSTANT"]
        S1C["Guessed Function Names<br/>HEUR: SAME_GUESSED_FUNCTION"]
        S1D["Source File Hints<br/>HEUR: SAME_SOURCE_FILE"]
        
        S1A --> COMPARE1["compare_functions()"]
        S1B --> COMPARE1
        S1C --> COMPARE1
        S1D --> COMPARE1
    end
    
    subgraph Stage2["Stage 2: Callgraph Expansion"]
        ITER["Iteration Loop<br/>while new_matches > 0"]
        NEARBY["find_nearby_functions()<br/>HEUR: NEARBY_FUNCTION"]
        CALLGRAPH["find_one_callgraph_match()<br/>HEUR: CALLGRAPH_MATCH"]
        CALLEE["Specific Callee Search<br/>HEUR: SPECIFIC_CALLEE_SEARCH"]
        
        ITER --> NEARBY
        ITER --> CALLGRAPH
        NEARBY --> COMPARE2["compare_functions()"]
        CALLGRAPH --> COMPARE2
        COMPARE2 --> CALLEE
        CALLEE --> COMPARE2
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        CHOOSE["choose_best_matches()<br/>Resolve conflicts"]
        FILTER["Filter by min_level<br/>Remove false positives"]
    end
    
    START --> Stage1
    Stage1 --> CALCMIN["Calculate min_level<br/>and min_display_level"]
    CALCMIN --> Stage2
    Stage2 --> Stage3
    Stage3 --> CONVERGE{"Converged?<br/>No new matches"}
    CONVERGE -->|No| ITER
    CONVERGE -->|Yes| FINAL["choose_best_matches(is_final=True)"]
    FINAL --> END["Return best_matches"]
```

**Sources:** [sourceimp_core.py:493-624](), [sourceimp_core.py:839-878](), [sourceimp_core.py:879-927]()

---

## Stage 1: Initial SQL-Based Matches

Stage 1 uses carefully crafted SQL queries to find high-confidence seed matches with minimal false positives. The method `find_initial_rows()` implements this stage.

### Attributes Matching Query

The primary query looks for functions with matching structural attributes:

```sql
select bin.ea, src.name, src.id, bin.id
  from functions bin,
       src.functions src
 where (bin.conditions between src.conditions and src.conditions + 3
    or bin.name = src.name)
   and bin.constants = src.constants
   and bin.constants_json = src.constants_json
   and (select count(*) from src.functions x where x.constants_json = src.constants_json) < THRESHOLD
   and src.constants_json != '[]'
   and src.constants > 0
   and src.conditions > 1
   and bin.loops = src.loops
```

This query finds functions where:
- Conditions count is within 3 of the source (allowing for minor compiler variations) OR names match exactly
- Constants count and JSON arrays match exactly
- The constant pattern is rare (appears in < threshold% of functions)
- Both have non-trivial complexity (conditions > 1, constants > 0)
- Loop count matches exactly

**Sources:** [sourceimp_core.py:495-520]()

### Additional Heuristic Queries

```mermaid
graph TB
    subgraph Heuristics["Initial Match Heuristics"]
        H1["SAME_RARE_CONSTANT<br/>Functions sharing rare constants<br/>Weight: 1.0"]
        H2["SAME_GUESSED_FUNCTION<br/>bin.guessed_name = src.name<br/>Weight: 1.0"]
        H3["SAME_SOURCE_FILE<br/>Same source file basename<br/>Weight: 1.0"]
        
        Q1["SELECT from functions/constants<br/>WHERE constant appears <= 3 times"]
        Q2["SELECT from functions<br/>WHERE guessed_name matches"]
        Q3["SELECT from functions/source_files<br/>WHERE basename matches"]
        
        H1 --> Q1
        H2 --> Q2
        H3 --> Q3
        
        Q1 --> ADD["add_match() if score >= 0.3"]
        Q2 --> ADD
        Q3 --> ADD
    end
```

**Sources:** [sourceimp_core.py:552-603]()

The rare constant heuristic is particularly powerful - it joins functions through shared constants that appear in 3 or fewer functions:

```sql
select distinct bin_func.ea, src_func.name, src_func.id, bin_func.id
  from functions bin_func,
       constants bin_const,
       src.functions src_func,
       src.constants src_const
 where bin_const.constant = src_const.constant
   and bin_func.id = bin_const.func_id
   and src_func.id = src_const.func_id
   and (select count(*) from src.constants sc where sc.constant = src_const.constant) <= 3
```

**Sources:** [sourceimp_core.py:553-565]()

After Stage 1 completes, the system calculates adaptive thresholds based on the minimum and maximum scores observed:

**Sources:** [sourceimp_core.py:604-622]()

---

## Stage 2: Callgraph Expansion

Stage 2 iteratively expands matches by analyzing the callgraph relationships around known matches. This is implemented in `find_callgraph_matches()`.

### Callgraph Expansion Algorithm

```mermaid
flowchart TD
    START["For each match in best_matches"]
    
    NEARBY["find_nearby_functions()<br/>Compare id+1, id+2, ... and id-1, id-2, ..."]
    CALLEES["find_one_callgraph_match(call_type='callee')<br/>Match called functions"]
    CALLERS["find_one_callgraph_match(call_type='caller')<br/>Match calling functions"]
    
    START --> CHECK{"score >= min_level<br/>or ml == 1.0?"}
    CHECK -->|Yes| NEARBY
    CHECK -->|No| SKIP["Skip this match"]
    
    NEARBY --> CALLEES
    CALLEES --> CALLERS
    CALLERS --> REFINE["choose_best_matches()<br/>Remove conflicts"]
    
    REFINE --> CONVERGE{"New matches<br/>found?"}
    CONVERGE -->|Yes| NEXTITER["Next iteration<br/>min_level += 0.1"]
    CONVERGE -->|No| END["Convergence reached"]
    NEXTITER --> START
```

**Sources:** [sourceimp_core.py:839-878]()

### Nearby Function Matching

The `find_nearby_functions()` method exploits spatial locality - functions defined near each other in source code are often compiled near each other in the binary:

**Sources:** [sourceimp_core.py:794-837]()

The algorithm:
1. For a matched source function ID `src_id` and binary function ID `bin_id`
2. Compares `src_id+1` with `bin_id+1`, `src_id+2` with `bin_id+2`, etc.
3. Also compares `src_id-1` with `bin_id-1`, `src_id-2` with `bin_id-2`, etc.
4. Stops when the score falls below `min_level`

### Callgraph Matching

The `find_one_callgraph_match()` method performs callgraph-based matching:

**Sources:** [sourceimp_core.py:764-792]()

For a matched pair (source function, binary function):
1. Retrieves all callees (or callers) from both
2. Computes Cartesian product (limited to `max_cartesian_product = 10000` to avoid performance issues)
3. Compares each pair using `compare_functions()`
4. Adds matches that score above `min_level`

This creates a cascading effect where matching a single function can lead to discovering many related functions through their call relationships.

---

## Function Comparison Logic

The `compare_functions()` method is the heart of the scoring system, computing similarity between a source and binary function pair.

### Comparison Flow

```mermaid
flowchart TD
    START["compare_functions(src_id, bin_id, heuristic)"]
    
    CACHE{"Check cache<br/>compare_ratios"}
    CACHE -->|Hit| RETURN1["Return cached result"]
    CACHE -->|Miss| RECUR{"src_id in<br/>being_compared?"}
    
    RECUR -->|Yes| RETURN2["Return 0.0<br/>Prevent recursion"]
    RECUR -->|No| MARK["Add to being_compared"]
    
    MARK --> ML{"ML model<br/>available?"}
    ML -->|Yes| MLCALC["get_compare_functions_data()<br/>ml_model.predict_proba()"]
    ML -->|No| MLSKIP["ml = 0.0"]
    
    MLCALC --> FETCH["Fetch rows from DB<br/>Binary: ea, guessed_name, all_guessed_names, COMPARE_FIELDS<br/>Source: source, COMPARE_FIELDS"]
    MLSKIP --> FETCH
    
    FETCH --> SCORE["Initialize score = 0<br/>Initialize reasons = []"]
    
    SCORE --> LOOP["For each field in COMPARE_FIELDS"]
    
    LOOP --> NAME{"field == 'name'?"}
    NAME -->|Yes| NAMELOGIC["Check name matching<br/>+5*len(fields) if exact match<br/>+4*len(fields) if guessed match<br/>+2 if similar"]
    NAME -->|No| INTEGER{"field is INTEGER_TYPE?"}
    
    INTEGER -->|Yes| INTLOGIC["If equal: +1.1, increment non_zero_num_matches<br/>If different but both > 0: +min/max/2"]
    INTEGER -->|No| JSON{"field.endswith('_json')?"}
    
    JSON -->|Yes| JSONLOGIC["Compare JSON arrays<br/>Calculate intersection/difference<br/>Apply field-specific scoring"]
    JSON -->|No| SIMPLE["If equal: +1.5"]
    
    NAMELOGIC --> NEXT
    INTLOGIC --> NEXT
    JSONLOGIC --> NEXT
    SIMPLE --> NEXT
    
    NEXT --> MORE{"More fields?"}
    MORE -->|Yes| LOOP
    MORE -->|No| ADJUST["Adjust score:<br/>score = score / len(fields)<br/>score *= HEURISTICS[heuristic]"]
    
    ADJUST --> DECOMP{"Decompiler<br/>available?"}
    DECOMP -->|Yes| QR["qr = quick_ratio(decomp, source_code)"]
    DECOMP -->|No| NOQR["qr = 0.0"]
    
    QR --> MLADJUST["Adjust with ML:<br/>if ml > score: score += ml/ML_HEURISTICS[heuristic]<br/>if qr available: score += qr"]
    NOQR --> MLADJUST
    
    MLADJUST --> CLAMP["score = min(score, 1.0)"]
    CLAMP --> CACHE2["Store in compare_ratios"]
    CACHE2 --> UNMARK["Remove from being_compared"]
    UNMARK --> RETURN3["Return (score, reasons, ml, qr)"]
```

**Sources:** [sourceimp_core.py:266-484]()

### Comparison Fields

The comparison operates on these fields defined in `COMPARE_FIELDS`:

```python
COMPARE_FIELDS = ["name", "conditions", "constants_json", "loops", "switchs",
                  "switchs_json", "calls", "externals", "recursive", "globals",
                  "callees_json"]
```

**Sources:** [sourceimp_core.py:73-75]()

### Field-Specific Scoring Logic

| Field Type | Scoring Logic | Example |
|------------|---------------|---------|
| `name` | Exact match: +5×|fields|<br/>Guessed match: +4×|fields|<br/>Partial match in guesses: +2 | If `src.name == "inflate"` and `bin.guessed_name == "inflate"` → +44 points |
| Integer fields | Exact match: +1.1<br/>Partial match: +min/(max×2) if ≥ 0.25<br/>Otherwise: -min/(max×2) | If src.loops=3, bin.loops=3 → +1.1<br/>If src.loops=4, bin.loops=6 → +0.33 |
| `constants_json` | Per match: +20 points<br/>Per miss: -3 points | If 2 constants match and 5 total → 2×20 - (5+2)×3 = 19 |
| `callees_json` | Per match: +8 points<br/>Per miss: -2 points<br/>Also triggers recursive callee matching | If 3 callees match and 7 total → 3×8 - (7+3)×2 = 4 |
| Other strings | Exact match: +1.5 | If switchs match → +1.5 |
| `switchs_json` | Exact match: +|fields| | If switch case lists identical → +11 |

**Sources:** [sourceimp_core.py:310-401]()

### Special Logic: Recursive Callee Matching

When comparing `callees_json`, the engine performs recursive matching for unidentified callees:

**Sources:** [sourceimp_core.py:402-445]()

This creates a tree of comparisons where matching a parent function triggers attempts to match its unidentified callees, potentially discovering perfect matches that boost the parent's score.

### Quick Ratio Integration

If decompiled pseudo-code is available (in IDA with Hex-Rays), the engine computes a text similarity ratio:

**Sources:** [sourceimp_core.py:463-468]()

The `quick_ratio()` function uses Python's `difflib.SequenceMatcher`:

**Sources:** [sourceimp_core.py:119-127]()

---

## Heuristics and Scoring System

Each match is associated with a heuristic that determines its weight in the final score calculation.

### Heuristic Definitions and Weights

```mermaid
graph TB
    subgraph Heuristics["Heuristic Weights"]
        H0["ATTRIBUTES_MATCHING = 0<br/>Weight: 1.0<br/>ML Weight: 1.0"]
        H1["SAME_RARE_CONSTANT = 1<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H2["NEARBY_FUNCTION = 2<br/>Weight: 0.8<br/>ML Weight: 4.0"]
        H3["CALLGRAPH_MATCH = 3<br/>Weight: 0.7<br/>ML Weight: 9.0"]
        H4["SPECIFIC_CALLEE_SEARCH = 4<br/>Weight: 0.7<br/>ML Weight: 5.0"]
        H5["SAME_SOURCE_FILE = 5<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H6["SAME_GUESSED_FUNCTION = 6<br/>Weight: 1.0<br/>ML Weight: 2.0"]
    end
    
    subgraph Scoring["Score Adjustment"]
        BASE["Base score from field comparison"]
        HEUR["score *= HEURISTICS[heuristic]"]
        ML["if ml > score:<br/>score += ml / ML_HEURISTICS[heuristic]"]
        QR["if decompiler available:<br/>score += quick_ratio"]
        FINAL["score = min(score, 1.0)"]
    end
    
    BASE --> HEUR
    HEUR --> ML
    ML --> QR
    QR --> FINAL
```

**Sources:** [sourceimp_core.py:88-116]()

The heuristic weights are defined in two dictionaries:

```python
HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.0,
  SAME_RARE_CONSTANT      : 1.0,
  SAME_SOURCE_FILE        : 1.0,
  SAME_GUESSED_FUNCTION   : 1.0,
  NEARBY_FUNCTION         : 0.8,
  CALLGRAPH_MATCH         : 0.7,
  SPECIFIC_CALLEE_SEARCH  : 0.7,
}

ML_HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.,
  SAME_RARE_CONSTANT      : 2.,
  SAME_SOURCE_FILE        : 2.,
  SAME_GUESSED_FUNCTION   : 2.,
  NEARBY_FUNCTION         : 4.,
  CALLGRAPH_MATCH         : 9,
  SPECIFIC_CALLEE_SEARCH  : 5.
}
```

**Sources:** [sourceimp_core.py:98-116]()

The regular `HEURISTICS` weights are multiplied into the base score. The `ML_HEURISTICS` weights control how much ML predictions boost the score - higher weights mean ML has less influence (the score is divided by the ML weight).

### Score Adjustment Formula

The final score is computed as:

1. **Base Score**: Sum of points from field comparisons, divided by number of fields
2. **Non-zero Penalty**: If fewer than 4 numeric fields matched with non-zero values, subtract 0.2
3. **Heuristic Weight**: Multiply by `HEURISTICS[heuristic]`
4. **ML Boost**: If `ml > score` and `score < min_display_level`, add `ml / ML_HEURISTICS[heuristic]`
5. **Quick Ratio Boost**: If decompiled code available, add `quick_ratio(decomp, source)`
6. **Clamp**: Final score capped at 1.0

**Sources:** [sourceimp_core.py:456-480]()

---

## Stage 3: Refinement and Conflict Resolution

The `choose_best_matches()` method resolves conflicts where multiple source functions match the same binary function or vice versa.

### Conflict Resolution Algorithm

```mermaid
flowchart TD
    START["choose_best_matches(is_final)"]
    
    LEVEL{"is_final?"}
    LEVEL -->|Yes| USEDISP["Use min_display_level"]
    LEVEL -->|No| USEMIN["Use min_level"]
    
    USEDISP --> LOOP["For each src_id in best_matches"]
    USEMIN --> LOOP
    
    LOOP --> GET["Get (ea, func, heur, score, reasons, ml, qr)"]
    GET --> FILTER{"score <= level<br/>OR seems_false_positive()?"}
    
    FILTER -->|Yes| DELETE1["Delete from best_matches<br/>Move to dubious_matches"]
    FILTER -->|No| SRCCHECK{"src_id already<br/>in src_d?"}
    
    SRCCHECK -->|No| ADDSRC["src_d[src_id] = (ea, score)"]
    SRCCHECK -->|Yes| CMPSRC{"score >=<br/>old_score?"}
    
    CMPSRC -->|Yes| UPDATESRC["Update src_d[src_id]"]
    CMPSRC -->|No| DELETE2["Delete from best_matches<br/>Move to dubious_matches"]
    
    ADDSRC --> BINCHECK{"ea already<br/>in bin_d?"}
    UPDATESRC --> BINCHECK
    
    BINCHECK -->|No| ADDBIN["bin_d[ea] = (src_id, score)"]
    BINCHECK -->|Yes| CMPBIN{"score >=<br/>old_score?"}
    
    CMPBIN -->|Yes| UPDATEBIN["Update bin_d[ea]"]
    CMPBIN -->|No| DELETE3["Delete from best_matches<br/>Move to dubious_matches"]
    
    ADDBIN --> NEXT
    UPDATEBIN --> NEXT
    DELETE1 --> NEXT
    DELETE2 --> NEXT
    DELETE3 --> NEXT
    
    NEXT --> MORE{"More matches?"}
    MORE -->|Yes| LOOP
    MORE -->|No| VERIFY["Verify consistency:<br/>For each match, check bin_d[ea][0] == src_id"]
    
    VERIFY --> INCONSIST{"Inconsistent?"}
    INCONSIST -->|Yes| DELETE4["Delete from best_matches"]
    INCONSIST -->|No| KEEP["Keep match"]
    
    DELETE4 --> END
    KEEP --> END["Return"]
```

**Sources:** [sourceimp_core.py:879-927]()

The algorithm maintains two dictionaries:
- `src_d`: Maps each source function ID to its best (ea, score)
- `bin_d`: Maps each binary function EA to its best (src_id, score)

A match is kept only if:
1. Its score exceeds the threshold (`min_level` or `min_display_level`)
2. It's not detected as a false positive by `seems_false_positive()`
3. It has the highest score for that source function ID among all candidates
4. It has the highest score for that binary EA among all candidates
5. The final `src_id` in `bin_d[ea]` matches the current `src_id` (consistency check)

### False Positive Detection

The `seems_false_positive()` function performs basic sanity checking:

**Sources:** [sourceimp_core.py:130-136]()

It returns `False` (not a false positive) if the binary name starts with auto-generated prefixes like `sub_`, `j_`, `unknown`, or `nullsub_`. Otherwise, it checks if the source name appears anywhere in the binary name.

---

## Machine Learning Integration

When ML support is available, the engine loads a pre-trained classifier to enhance match scoring.

### ML Model Loading and Inference

```mermaid
flowchart LR
    COMPARE["compare_functions()"]
    
    CHECK{"has_ml == True?"}
    COMPARE --> CHECK
    
    CHECK -->|Yes| LOADCHECK{"ml_model<br/>loaded?"}
    CHECK -->|No| SKIP["ml = 0.0"]
    
    LOADCHECK -->|No| LOAD["ml_classifier = CPigaiosClassifier()<br/>ml_model = load_model()"]
    LOADCHECK -->|Yes| USEMODEL
    
    LOAD --> EXTRACT["get_compare_functions_data()<br/>Extract ML_FIELDS_ORDER features"]
    EXTRACT --> PREDICT["ml_model.predict_proba(features)"]
    PREDICT --> USEMODEL["Use ml score in adjustment"]
    
    SKIP --> RETURN["Return (score, reasons, 0.0, qr)"]
    USEMODEL --> RETURN
```

**Sources:** [sourceimp_core.py:280-289]()

### Feature Vector Extraction

The `get_compare_functions_data()` method extracts a feature vector for ML classification:

**Sources:** [sourceimp_core.py:190-264]()

It generates features in `ML_FIELDS_ORDER`:

```python
ML_FIELDS_ORDER = ['bin_calls', 'bin_conditions', 'bin_externals',
  'bin_globals', 'bin_loops', 'bin_recursive', 'bin_switchs',
  'callees_json_bin_total', 'callees_json_matched', 'callees_json_non_matched',
  'callees_json_src_total', 'calls_diff', 'conditions_diff',
  'constants_json_bin_total', 'constants_json_matched',
  'constants_json_non_matched', 'constants_json_src_total', 'externals_diff',
  'globals_diff', 'heuristic', 'loops_diff', 'recursive_diff', 'src_calls',
  'src_conditions', 'src_externals', 'src_globals', 'src_loops',
  'src_recursive', 'src_switchs', 'switchs_diff', 'switchs_json',
  'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses']
```

**Sources:** [sourceimp_core.py:77-86]()

For each comparison field:
- **Integer fields**: Extract `src_<field>`, `bin_<field>`, and `<field>_diff = abs(src - bin)`
- **JSON fields**: Extract `<field>_src_total`, `<field>_bin_total`, `<field>_matched`, `<field>_non_matched`
- **Name field**: Extract boolean features `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses`

This creates a comprehensive feature vector that the ML model uses to predict match probability.

---

## Configuration and Thresholds

The matching engine uses two key threshold parameters:

### Adaptive Threshold Calculation

```mermaid
graph TB
    STAGE1["Stage 1 completes<br/>Track min_score and max_score"]
    
    CHECK{"min_level == 0.0?"}
    STAGE1 --> CHECK
    
    CHECK -->|Yes| CALC1["min_level = min(abs(min_score - 0.2), 0.01)"]
    CHECK -->|No| KEEP1["Keep configured min_level"]
    
    CALC1 --> DISPCHECK{"min_display_level == 0.0?"}
    KEEP1 --> DISPCHECK
    
    DISPCHECK -->|Yes| CALC2["min_display_level = max(abs(min_score - 0.2), 0.2)"]
    DISPCHECK -->|No| KEEP2["Keep configured min_display_level"]
    
    CALC2 --> LOG["Log thresholds<br/>Log 'Minimum score for calculations'<br/>Log 'Minimum score to show results'"]
    KEEP2 --> LOG
    
    LOG --> STAGE2["Proceed to Stage 2"]
```

**Sources:** [sourceimp_core.py:614-622]()

| Threshold | Purpose | Default Calculation |
|-----------|---------|---------------------|
| `min_level` | Minimum score for internal calculations and match propagation | `min(abs(min_score - 0.2), 0.01)` where `min_score` is from Stage 1 |
| `min_display_level` | Minimum score to display results to the user | `max(abs(min_score - 0.2), 0.2)` |
| `max_cartesian_product` | Maximum size of Cartesian product in callgraph matching | `10000` (hard-coded) |

**Sources:** [sourceimp_core.py:167-169](), [sourceimp_core.py:614-621]()

---

## Caching and Performance Optimization

The matching engine implements extensive caching to avoid redundant database queries and comparisons.

### Cache Architecture

```mermaid
graph TB
    subgraph Caches["Performance Caches"]
        C1["compare_ratios<br/>dict[src_id-bin_id] = (score, reasons, ml, qr)"]
        C2["source_names_cache<br/>dict[src_id] = name"]
        C3["source_callees_cache<br/>dict[src_id] = [callee_ids]"]
        C4["binary_callees_cache<br/>dict[bin_ea] = [callee_eas]"]
        C5["source_callers_cache<br/>dict[src_id] = [caller_ids]"]
        C6["binary_callers_cache<br/>dict[bin_ea] = [caller_eas]"]
        C7["binary_funcs_cache<br/>dict[bin_ea] = bin_id"]
    end
    
    subgraph Access["Cache Access Patterns"]
        CMP["compare_functions()"]
        CG["find_one_callgraph_match()"]
        NEARBY["find_nearby_functions()"]
    end
    
    CMP -.-> C1
    CMP -.-> C2
    
    CG -.-> C3
    CG -.-> C4
    CG -.-> C5
    CG -.-> C6
    CG -.-> C7
    
    NEARBY -.-> C2
```

**Sources:** [sourceimp_core.py:174-180]()

Each cache method follows this pattern:

1. Check if the key exists in the cache dictionary
2. If hit, return cached value
3. If miss, execute SQL query
4. Store result in cache
5. Return result

Example for `get_source_func_name()`:

**Sources:** [sourceimp_core.py:670-683]()

The most critical cache is `compare_ratios`, which prevents re-comparing the same function pair:

**Sources:** [sourceimp_core.py:269-273]()

This is essential because function comparison is expensive (requires database queries, field comparisons, potential ML inference, and decompilation).

---

## Match Storage and Retrieval

### Match Data Structure

Each match is stored as a tuple in `best_matches`:

```python
best_matches[src_id] = (ea, name, heuristic, score, reasons, ml, qr)
```

Where:
- `src_id` (int): Source function ID (key)
- `ea` (long): Binary function effective address
- `name` (str): Source function name
- `heuristic` (str): Human-readable heuristic name (e.g., "Attributes matching", "Callgraph match")
- `score` (float): Final computed score (0.0 to 1.0)
- `reasons` (list[str]): Human-readable reasons for the match
- `ml` (float): ML probability score
- `qr` (float): Quick ratio (decompiler similarity)

**Sources:** [sourceimp_core.py:637]()

### Adding Matches

The `add_match()` method controls match insertion:

**Sources:** [sourceimp_core.py:626-637]()

A match is added only if:
1. Either `score >= min_level` OR `ml >= min_level`
2. If the source ID already has a match, the new score must be higher

This ensures that each source function maps to at most one binary function (the best match), though multiple source functions might initially map to the same binary function (conflicts resolved in Stage 3).

---

## Summary

The Matching Engine implements a sophisticated three-stage algorithm:

1. **Stage 1** uses SQL queries with multiple heuristics to find high-confidence seed matches
2. **Stage 2** iteratively expands these matches using callgraph analysis and spatial proximity
3. **Stage 3** resolves conflicts to ensure one-to-one mappings

The core `compare_functions()` method computes similarity scores by:
- Comparing structural features (conditions, loops, switches, calls)
- Matching constants and function names
- Analyzing callgraph relationships recursively
- Optionally using ML predictions to boost scores
- Optionally using decompiler pseudo-code similarity

The system adapts its thresholds based on observed score distributions and uses extensive caching to maintain performance. The result is a robust matching system capable of identifying function correspondences between source code and compiled binaries with high accuracy.

**Sources:** [sourceimp_core.py:1-927]()

---

# Page: Core Matching Algorithm

# Core Matching Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents the three-stage matching algorithm implemented in the `CBinaryToSourceImporter` class that identifies correspondences between source code functions and binary functions. For details on the specific heuristics and scoring weights used, see [Heuristics and Scoring](#6.2). For the detailed comparison logic between individual function pairs, see [Function Comparison Logic](#6.3).

## Overview

The core matching algorithm operates in three progressive stages to identify function matches between source and binary databases:

1. **Initial Matches**: SQL-based queries find high-confidence seed matches using various heuristics
2. **Callgraph Expansion**: Iteratively expand matches by analyzing caller/callee relationships and spatial proximity
3. **Conflict Resolution**: Filter low-quality matches and resolve conflicts when multiple candidates exist

The algorithm is implemented in the `CBinaryToSourceImporter` class and balances accuracy with performance by starting with high-confidence matches and progressively expanding the search space.

**Sources:** [sourceimp_core.py:157-928]()

## Three-Stage Matching Pipeline

```mermaid
flowchart TB
    subgraph Initialization["Initialization Phase"]
        INIT["CBinaryToSourceImporter.__init__()"]
        LOAD_DB["Load SQLite databases<br/>main: binary DB<br/>src: source DB"]
        LOAD_CACHE["Initialize caches:<br/>source_names_cache<br/>source_callees_cache<br/>binary_callees_cache<br/>etc."]
        LOAD_ML["Load ML model<br/>(if available)"]
        
        INIT --> LOAD_DB
        LOAD_DB --> LOAD_CACHE
        LOAD_CACHE --> LOAD_ML
    end
    
    subgraph Stage1["Stage 1: Initial Matches<br/>find_initial_rows()"]
        SQL1["SQL: Attributes Matching<br/>conditions, constants, loops<br/>HEUR: ATTRIBUTES_MATCHING"]
        SQL2["SQL: Same Rare Constant<br/>constants appearing ≤3 times<br/>HEUR: SAME_RARE_CONSTANT"]
        SQL3["SQL: Same Guessed Function<br/>bin.guessed_name = src.name<br/>HEUR: SAME_GUESSED_FUNCTION"]
        SQL4["SQL: Same Source File<br/>basename matching<br/>HEUR: SAME_SOURCE_FILE"]
        
        SQL1 --> COMP1["compare_functions()"]
        SQL2 --> COMP1
        SQL3 --> COMP1
        SQL4 --> COMP1
        COMP1 --> ADD1["add_match()<br/>Store in best_matches"]
    end
    
    subgraph Stage2["Stage 2: Callgraph Expansion<br/>find_callgraph_matches()"]
        ITERATE["Iterate through<br/>best_matches"]
        NEARBY["find_nearby_functions()<br/>Check functions +/- N IDs<br/>HEUR: NEARBY_FUNCTION"]
        CALLEE["find_one_callgraph_match()<br/>Match callees<br/>HEUR: CALLGRAPH_MATCH"]
        CALLER["find_one_callgraph_match()<br/>Match callers<br/>HEUR: CALLGRAPH_MATCH"]
        
        ITERATE --> NEARBY
        ITERATE --> CALLEE
        ITERATE --> CALLER
        NEARBY --> COMP2["compare_functions()"]
        CALLEE --> COMP2
        CALLER --> COMP2
        COMP2 --> ADD2["add_match()<br/>Expand best_matches"]
        ADD2 --> CHECK["More matches found?"]
        CHECK -->|Yes| ITERATE
        CHECK -->|No| DONE2["Expansion complete"]
    end
    
    subgraph Stage3["Stage 3: Conflict Resolution<br/>choose_best_matches()"]
        FILTER1["Filter by min_level<br/>or min_display_level"]
        FILTER2["Check seems_false_positive()<br/>Remove obvious FPs"]
        RESOLVE_SRC["Resolve src_id conflicts<br/>Keep highest score"]
        RESOLVE_BIN["Resolve bin_ea conflicts<br/>Keep highest score"]
        FINAL["Final best_matches"]
        
        FILTER1 --> FILTER2
        FILTER2 --> RESOLVE_SRC
        RESOLVE_SRC --> RESOLVE_BIN
        RESOLVE_BIN --> FINAL
    end
    
    LOAD_ML --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    
    Stage2 -.->|"Called after each iteration"| Stage3
```

**Sources:** [sourceimp_core.py:157-928]()

## Stage 1: Initial Matches

The `find_initial_rows()` method executes multiple SQL queries to establish seed matches using different heuristic strategies. Each query targets functions with specific matching characteristics and different confidence levels.

### Attributes Matching Query

The first query matches functions based on a combination of structural attributes:

| Attribute | Matching Criteria |
|-----------|------------------|
| `conditions` | Binary value within ±3 of source value |
| `constants` | Exact match |
| `constants_json` | Exact JSON match |
| `loops` | Exact match |
| Rarity | Constants appear in <1-5% of source functions |

```sql
select bin.ea, src.name, src.id, bin.id
  from functions bin,
       src.functions src
 where (bin.conditions between src.conditions and src.conditions + 3
     or bin.name = src.name)
   and bin.constants = src.constants
   and bin.constants_json = src.constants_json
   and (select count(*) from src.functions x 
        where x.constants_json = src.constants_json) < threshold
   and src.constants_json != '[]'
   and src.constants > 0
   and src.conditions > 1
   and bin.loops = src.loops
```

The threshold is dynamically adjusted from 1% to 5% of total source functions until matches are found.

**Sources:** [sourceimp_core.py:493-525]()

### Additional Heuristic Queries

Three additional SQL queries provide alternative matching strategies:

**Same Rare Constant:**
```sql
select distinct bin_func.ea, src_func.name, src_func.id, bin_func.id
  from functions bin_func,
       constants bin_const,
       src.functions src_func,
       src.constants src_const
 where bin_const.constant = src_const.constant
   and bin_func.id = bin_const.func_id
   and src_func.id = src_const.func_id
   and (select count(*) from src.constants sc
        where sc.constant = src_const.constant) <= 3
```

**Same Guessed Function Name:**
```sql
select bin.ea, src.name, src.id, bin.id, bin.name
  from functions bin,
       src.functions src
 where bin.guessed_name = src.name
```

**Same Source File:**
```sql
select bin.ea, src.name, src.id, bin.id, bin.name
  from (select f.id, f.ea, s.basename, f.name
          from functions f,
               source_files s
         where f.ea = s.ea) bin,
       src.functions src
 where src.basename = bin.basename
```

**Sources:** [sourceimp_core.py:552-603]()

### Minimum Score Calculation

After Stage 1 completes, the algorithm calculates adaptive thresholds based on the minimum and maximum scores observed:

- `min_level`: Threshold for internal calculations (default: `min(|min_score - 0.2|, 0.01)`)
- `min_display_level`: Threshold for displaying results (default: `max(|min_score - 0.2|, 0.2)`)

These thresholds are used in subsequent stages to filter low-quality matches.

**Sources:** [sourceimp_core.py:604-621]()

## Stage 2: Callgraph Expansion

The `find_callgraph_matches()` method iteratively expands the initial seed matches by analyzing callgraph relationships and spatial proximity in the binary.

### Iteration Process

```mermaid
flowchart TB
    START["Start iteration i"]
    LOOP["For each match_id in best_matches"]
    CHECK_DONE["match_id in dones?"]
    MARK_DONE["Add to dones set"]
    CHECK_EA["ea in ea_dones?"]
    MARK_EA["Add to ea_dones set"]
    CHECK_SCORE["score >= min_level<br/>or ml == 1.0?"]
    
    NEARBY["find_nearby_functions()<br/>min_level + (i-1)*0.1"]
    CALLEE["find_one_callgraph_match()<br/>call_type='callee'"]
    CALLER["find_one_callgraph_match()<br/>call_type='caller'"]
    
    CHOOSE["choose_best_matches()<br/>Resolve conflicts"]
    CHECK_NEW["New matches found?"]
    NEXT_ITER["i++"]
    END["Complete"]
    
    START --> LOOP
    LOOP --> CHECK_DONE
    CHECK_DONE -->|Yes| LOOP
    CHECK_DONE -->|No| MARK_DONE
    MARK_DONE --> CHECK_EA
    CHECK_EA -->|Yes| LOOP
    CHECK_EA -->|No| MARK_EA
    MARK_EA --> CHECK_SCORE
    CHECK_SCORE -->|Yes| NEARBY
    CHECK_SCORE -->|No| LOOP
    NEARBY --> CALLEE
    CALLEE --> CALLER
    CALLER --> LOOP
    LOOP -->|Done| CHOOSE
    CHOOSE --> CHECK_NEW
    CHECK_NEW -->|Yes| NEXT_ITER
    NEXT_ITER --> START
    CHECK_NEW -->|No| END
```

**Sources:** [sourceimp_core.py:839-877]()

### Nearby Functions Discovery

The `find_nearby_functions()` method exploits the observation that functions appearing sequentially in the source code often appear sequentially in the compiled binary:

```mermaid
flowchart LR
    MATCH["Known match:<br/>src.id=N, bin.id=M"]
    
    UP1["Check src.id=N+1<br/>vs bin.id=M+1"]
    UP2["Check src.id=N+2<br/>vs bin.id=M+2"]
    UP3["Check src.id=N+i<br/>vs bin.id=M+i"]
    
    DOWN1["Check src.id=N-1<br/>vs bin.id=M-1"]
    DOWN2["Check src.id=N-2<br/>vs bin.id=M-2"]
    DOWN3["Check src.id=N-i<br/>vs bin.id=M-i"]
    
    MATCH --> UP1
    UP1 --> UP2
    UP2 --> UP3
    UP3 -.->|"Stop when score < threshold"| STOP_UP["Stop upward"]
    
    MATCH --> DOWN1
    DOWN1 --> DOWN2
    DOWN2 --> DOWN3
    DOWN3 -.->|"Stop when score < threshold"| STOP_DOWN["Stop downward"]
```

The method continues in both directions until the comparison score falls below `min_level + ((i-1)*0.1)`, where `i` is the current iteration number. The threshold increases with each iteration to avoid excessive false positives.

**Sources:** [sourceimp_core.py:794-837]()

### Callgraph Matching

The `find_one_callgraph_match()` method performs a Cartesian product comparison between the callees (or callers) of a matched source function and the corresponding binary function:

| Parameter | Description |
|-----------|-------------|
| `src_id` | Source function ID |
| `bin_ea` | Binary function address |
| `min_level` | Minimum score threshold |
| `call_type` | "callee" or "caller" |
| `iteration` | Current iteration number |

The method retrieves all callees/callers for both functions and compares each pair:

1. Query source callees: `SELECT callee FROM src.callgraph WHERE caller = ?`
2. Query binary callees: `SELECT callee FROM callgraph WHERE caller = ?`
3. For each (src_callee, bin_callee) pair, call `compare_functions()`
4. If score ≥ `min_level`, add to `best_matches`

The method includes a safety check to avoid excessive computation when the Cartesian product exceeds `max_cartesian_product` (default: 10,000).

**Sources:** [sourceimp_core.py:764-792]()

## Stage 3: Conflict Resolution

The `choose_best_matches()` method resolves conflicts that arise when multiple source functions match the same binary address, or when a single source function matches multiple binary addresses.

### Conflict Resolution Algorithm

```mermaid
flowchart TB
    INPUT["best_matches dictionary"]
    
    FILTER_LEVEL["Filter entries where<br/>score <= min_level"]
    FILTER_FP["Filter false positives<br/>seems_false_positive()"]
    
    BUILD_SRC["Build src_d dictionary<br/>src_id -> (ea, score)"]
    BUILD_BIN["Build bin_d dictionary<br/>ea -> (src_id, score)"]
    
    RESOLVE_SRC["For each src_id conflict:<br/>Keep entry with highest score"]
    RESOLVE_BIN["For each ea conflict:<br/>Keep entry with highest score"]
    
    CROSS_CHECK["Cross-check:<br/>Ensure bin_d[ea] == src_id<br/>and src_d[src_id] == ea"]
    
    REMOVE_CONFLICT["Remove conflicting entries<br/>Move to dubious_matches"]
    
    OUTPUT["Final best_matches"]
    
    INPUT --> FILTER_LEVEL
    FILTER_LEVEL --> FILTER_FP
    FILTER_FP --> BUILD_SRC
    BUILD_SRC --> BUILD_BIN
    BUILD_BIN --> RESOLVE_SRC
    RESOLVE_SRC --> RESOLVE_BIN
    RESOLVE_BIN --> CROSS_CHECK
    CROSS_CHECK --> REMOVE_CONFLICT
    REMOVE_CONFLICT --> OUTPUT
```

**Sources:** [sourceimp_core.py:879-927]()

### False Positive Detection

The `seems_false_positive()` helper function performs a simple heuristic check to identify obvious mismatches:

- Returns `False` if binary name starts with `sub_`, `j_`, `unknown`, or `nullsub_` (these are auto-generated names)
- Returns `True` if the source function name is not found anywhere in the binary function name
- This helps filter cases where a function is matched despite having completely different names

**Sources:** [sourceimp_core.py:130-136]()

## Data Structures and Caching

The `CBinaryToSourceImporter` class maintains several data structures and caches to optimize performance:

### Primary Data Structures

| Structure | Type | Purpose |
|-----------|------|---------|
| `best_matches` | `dict[int, tuple]` | Maps source function ID to (ea, name, heuristic, score, reasons, ml, qr) |
| `dubious_matches` | `dict[int, tuple]` | Stores low-quality matches for debugging (when `_DEBUG=True`) |
| `compare_ratios` | `dict[str, tuple]` | Caches comparison results indexed by "src_id-bin_id" |
| `being_compared` | `list[int]` | Prevents infinite recursion during comparison |

### Performance Caches

| Cache | Type | Purpose |
|-------|------|---------|
| `source_names_cache` | `dict[int, str]` | Maps source function ID to name |
| `source_callees_cache` | `dict[int, list]` | Maps source function ID to list of callees |
| `binary_callees_cache` | `dict[int, list]` | Maps binary function ID to list of callees |
| `source_callers_cache` | `dict[int, list]` | Maps source function ID to list of callers |
| `binary_callers_cache` | `dict[int, list]` | Maps binary function ID to list of callers |
| `binary_funcs_cache` | `dict[int, int]` | Maps binary address to function ID |

**Sources:** [sourceimp_core.py:157-183]()

### Match Storage Format

Each entry in `best_matches` is a tuple containing:

```python
(
    func_ea,      # Binary function address (long)
    match_name,   # Source function name (str)
    heur,         # Heuristic name (str)
    score,        # Match score 0.0-1.0 (float)
    reasons,      # List of match reasons (list[str])
    ml,           # ML probability 0.0-1.0 (float)
    qr            # Quick ratio for decompiled code (float)
)
```

The `add_match()` method enforces a rule that only the highest-scoring match for each source function ID is retained during the matching process.

**Sources:** [sourceimp_core.py:626-637]()

## Heuristic Types and Values

The algorithm uses seven distinct heuristics, each with associated weights:

```python
ATTRIBUTES_MATCHING     = 0  # Weight: 1.0
SAME_RARE_CONSTANT      = 1  # Weight: 1.0
NEARBY_FUNCTION         = 2  # Weight: 0.8
CALLGRAPH_MATCH         = 3  # Weight: 0.7
SPECIFIC_CALLEE_SEARCH  = 4  # Weight: 0.7
SAME_SOURCE_FILE        = 5  # Weight: 1.0
SAME_GUESSED_FUNCTION   = 6  # Weight: 1.0
```

When ML is enabled, different heuristic weights are used to adjust the ML contribution:

```python
ML_HEURISTICS = {
    ATTRIBUTES_MATCHING:    1.0,
    SAME_RARE_CONSTANT:     2.0,
    SAME_SOURCE_FILE:       2.0,
    SAME_GUESSED_FUNCTION:  2.0,
    NEARBY_FUNCTION:        4.0,
    CALLGRAPH_MATCH:        9.0,
    SPECIFIC_CALLEE_SEARCH: 5.0
}
```

**Sources:** [sourceimp_core.py:88-116]()

## Integration Points

The core matching algorithm integrates with other Pigaios components:

- **Database Layer**: Queries source (`src.*`) and binary (`main.*`) databases via SQLite
- **ML Enhancement**: Optionally loads and uses `CPigaiosClassifier` or `CPigaiosMultiClassifier` for probability scoring (see [Machine Learning Enhancement](#7))
- **Comparison Logic**: Delegates to `compare_functions()` for detailed feature comparison (see [Function Comparison Logic](#6.3))
- **IDA Integration**: Called by `CIDABinaryToSourceImporter` which extends this class (see [Import Plugin Overview](#8.1))
- **Decompiler**: Can optionally use `decompile()` method (overridden by subclasses) to compare pseudo-code

**Sources:** [sourceimp_core.py:1-928]()

---

# Page: Heuristics and Scoring

# Heuristics and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents the heuristics and scoring mechanisms used by Pigaios to determine the similarity between source and binary functions. The system uses multiple heuristics to identify function matches, assigns weights to each heuristic type, and computes composite scores that combine field comparisons, machine learning probabilities, and decompiled code similarity.

For information about the overall matching algorithm that uses these heuristics, see [Core Matching Algorithm](#6.1). For details on the field-by-field comparison logic, see [Function Comparison Logic](#6.3).

## Heuristic Types

Pigaios employs seven distinct heuristic types to identify potential matches between source and binary functions. Each heuristic represents a different matching strategy with varying reliability levels.

### Heuristic Type Constants

The heuristic types are defined as integer constants in [sourceimp_core.py:88-96]():

| Constant | Value | Description | Primary Use Case |
|----------|-------|-------------|------------------|
| `ATTRIBUTES_MATCHING` | 0 | Functions match on multiple structural attributes | Initial high-confidence seed matches |
| `SAME_RARE_CONSTANT` | 1 | Functions share rare constant values | Finding functions with unique constants |
| `NEARBY_FUNCTION` | 2 | Functions are adjacent in both databases | Expanding known matches spatially |
| `CALLGRAPH_MATCH` | 3 | Functions identified through callgraph relationships | Expanding matches via callers/callees |
| `SPECIFIC_CALLEE_SEARCH` | 4 | Callee function identified during comparison | Recursive callee matching |
| `SAME_SOURCE_FILE` | 5 | Functions belong to the same source file | Using debug info or guessed filenames |
| `SAME_GUESSED_FUNCTION` | 6 | Binary name matches guessed function name | Using string-based name heuristics |

**Sources:** [sourceimp_core.py:88-96]()

### Heuristic Application Points

```mermaid
graph TB
    subgraph InitialMatches["find_initial_rows()"]
        A1["ATTRIBUTES_MATCHING<br/>SQL query on conditions,<br/>constants, loops"]
        A2["SAME_RARE_CONSTANT<br/>SQL query on rare constants<br/>(appearing ≤3 times)"]
        A3["SAME_GUESSED_FUNCTION<br/>SQL query matching<br/>guessed_name to src.name"]
        A4["SAME_SOURCE_FILE<br/>SQL query matching<br/>source file basenames"]
    end
    
    subgraph GraphExpansion["find_callgraph_matches()"]
        B1["NEARBY_FUNCTION<br/>find_nearby_functions()<br/>Compare adjacent IDs"]
        B2["CALLGRAPH_MATCH<br/>find_one_callgraph_match()<br/>Compare callers/callees"]
    end
    
    subgraph RecursiveMatching["compare_functions()"]
        C1["SPECIFIC_CALLEE_SEARCH<br/>Recursive comparison<br/>of unmatched callees"]
    end
    
    A1 --> GraphExpansion
    A2 --> GraphExpansion
    A3 --> GraphExpansion
    A4 --> GraphExpansion
    
    GraphExpansion --> RecursiveMatching
    RecursiveMatching -.->|Recursive| RecursiveMatching
```

**Sources:** [sourceimp_core.py:493-624](), [sourceimp_core.py:839-878](), [sourceimp_core.py:402-445]()

## Heuristic Weight Systems

Pigaios maintains two separate weight systems for heuristics: standard weights and ML-enhanced weights. These weights are multipliers applied to the base comparison score.

### Standard Heuristic Weights

The `HEURISTICS` dictionary defines standard weights applied during score calculation [sourceimp_core.py:98-106]():

```python
HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.0,   # Full confidence
  SAME_RARE_CONSTANT      : 1.0,   # Full confidence
  SAME_SOURCE_FILE        : 1.0,   # Full confidence
  SAME_GUESSED_FUNCTION   : 1.0,   # Full confidence
  NEARBY_FUNCTION         : 0.8,   # 80% confidence
  CALLGRAPH_MATCH         : 0.7,   # 70% confidence
  SPECIFIC_CALLEE_SEARCH  : 0.7,   # 70% confidence
}
```

Heuristics with weight 1.0 indicate high-confidence matches based on direct evidence. Lower weights (0.7-0.8) indicate matches based on indirect relationships that may have higher false positive rates.

### ML Enhancement Weights

The `ML_HEURISTICS` dictionary defines divisors used when incorporating ML scores [sourceimp_core.py:108-116]():

```python
ML_HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.,    # Minimal ML adjustment
  SAME_RARE_CONSTANT      : 2.,    # Moderate ML adjustment
  SAME_SOURCE_FILE        : 2.,    # Moderate ML adjustment
  SAME_GUESSED_FUNCTION   : 2.,    # Moderate ML adjustment
  NEARBY_FUNCTION         : 4.,    # Larger ML adjustment
  CALLGRAPH_MATCH         : 9,     # Largest ML adjustment
  SPECIFIC_CALLEE_SEARCH  : 5.     # Large ML adjustment
}
```

Higher values mean the ML score is divided by a larger number before being added, resulting in smaller ML contributions. This reflects that high-confidence heuristics need less ML enhancement, while lower-confidence heuristics benefit more from ML validation.

**Sources:** [sourceimp_core.py:98-116]()

## Score Computation Process

The `compare_functions` method computes a composite similarity score between a source function and binary function. The score is built from multiple components and adjusted by various factors.

### Scoring Flow Diagram

```mermaid
flowchart TD
    Start["compare_functions(src_id, bin_id, heuristic)"]
    
    CheckCache{"idx in<br/>compare_ratios?"}
    Start --> CheckCache
    CheckCache -->|Yes| ReturnCached["Return cached score"]
    
    CheckRecursion{"src_id in<br/>being_compared?"}
    CheckCache -->|No| CheckRecursion
    CheckRecursion -->|Yes| ReturnZero["Return (0.0, None, 0.0, 0.0)"]
    
    AddRecursion["being_compared.append(src_id)"]
    CheckRecursion -->|No| AddRecursion
    
    ComputeML["Get ML probability<br/>if has_ml==True<br/>ml_model.predict_proba()"]
    AddRecursion --> ComputeML
    
    FetchData["Fetch src_row and bin_row<br/>from databases"]
    ComputeML --> FetchData
    
    CompareFields["Iterate COMPARE_FIELDS<br/>Accumulate score<br/>Build reasons list"]
    FetchData --> CompareFields
    
    NormalizeScore["score = score / len(fields)<br/>Apply heuristic weight:<br/>score *= HEURISTICS[heuristic]"]
    CompareFields --> NormalizeScore
    
    QuickRatio["Compute quick_ratio()<br/>between decompiled and source"]
    NormalizeScore --> QuickRatio
    
    MLAdjust{"ml > score and<br/>score < min_display_level?"}
    QuickRatio --> MLAdjust
    MLAdjust -->|Yes| AddML1["score += ml / ML_HEURISTICS[heuristic]"]
    MLAdjust -->|No| CheckMLHigh{"ml > score?"}
    CheckMLHigh -->|Yes| AddML2["score += 0.3"]
    
    AddQR["If pseudo code available:<br/>score += qr"]
    AddML1 --> AddQR
    AddML2 --> AddQR
    CheckMLHigh -->|No| AddQR
    
    CapScore["score = min(score, 1.0)"]
    AddQR --> CapScore
    
    CacheResult["Cache result in compare_ratios"]
    CapScore --> CacheResult
    
    RemoveRecursion["being_compared.remove(src_id)"]
    CacheResult --> RemoveRecursion
    
    Return["Return (score, reasons, ml, qr)"]
    RemoveRecursion --> Return
```

**Sources:** [sourceimp_core.py:266-484]()

### Score Components

The final score is a combination of five main components:

```mermaid
graph LR
    subgraph Components["Score Components"]
        C1["Field Comparison<br/>Score"]
        C2["Heuristic<br/>Weight"]
        C3["ML Probability<br/>Adjustment"]
        C4["Quick Ratio<br/>Decompiler Similarity"]
        C5["Final Capping<br/>min(score, 1.0)"]
    end
    
    C1 --> Normalize["Normalize by<br/>field count"]
    Normalize --> ApplyHeur["Multiply by<br/>HEURISTICS[h]"]
    C2 -.->|Weight| ApplyHeur
    
    ApplyHeur --> AddML["Add ML adjustment<br/>if applicable"]
    C3 -.->|ML score| AddML
    
    AddML --> AddQR["Add quick_ratio<br/>if pseudo available"]
    C4 -.->|QR score| AddQR
    
    AddQR --> Cap["Cap at 1.0"]
    C5 -.->|Max bound| Cap
    
    Cap --> FinalScore["Final Score"]
```

**Sources:** [sourceimp_core.py:456-480]()

### Field Comparison Scoring

The base score is accumulated by comparing fields defined in `COMPARE_FIELDS` [sourceimp_core.py:73-75]():

```python
COMPARE_FIELDS = ["name", "conditions", "constants_json", "loops", "switchs",
                  "switchs_json", "calls", "externals", "recursive", "globals",
                  "callees_json"]
```

Each field type contributes differently to the score:

| Field Type | Scoring Method | Points |
|------------|----------------|--------|
| `name` (exact match) | Same function name | `5 * len(fields)` (~55 points) |
| `name` (guessed match) | Guessed name matches | `4 * len(fields)` (~44 points) |
| `name` (partial guess) | Name in guess candidates | `2` points |
| Integer fields (exact) | Same numeric value | `1.1` points |
| Integer fields (close) | Proportional similarity | `(min/max) / 2` if ≥ 0.25 |
| Non-JSON exact match | Exact string/value match | `1.5` points |
| JSON exact match | Identical JSON arrays | `1.0 * len(fields)` points |
| `constants_json` subset | Matching constants | `len(subset) * 20 - (max_size + len(subset)) * 3` |
| `callees_json` subset | Matching callees | `len(subset) * 8 - (max_size + len(subset)) * 2` |

**Sources:** [sourceimp_core.py:310-401]()

### ML Probability Integration

When machine learning is available (`has_ml == True`), the system computes an ML probability score using the trained classifier [sourceimp_core.py:279-288]():

```python
if has_ml:
  line = self.get_compare_functions_data(src_id, bin_id, 0)
  if line is not None:
    if self.ml_model is None:
      self.ml_classifier = CPigaiosClassifier()
      self.ml_model = self.ml_classifier.load_model()
    
    line = list(map(float, line))
    ml = self.ml_model.predict_proba(np.array(line).reshape(1, -1))
```

The ML score is then conditionally added to the base score [sourceimp_core.py:471-474]():

- If `ml > score` and `score < min_display_level`: Add `ml / ML_HEURISTICS[heuristic]`
- Else if `ml > score`: Add `0.3`

This allows ML to boost low scores for low-confidence heuristics while providing smaller boosts for already-confident matches.

**Sources:** [sourceimp_core.py:279-288](), [sourceimp_core.py:471-474]()

### Quick Ratio Decompilation Similarity

If decompiled pseudo-code is available for the binary function, the system computes a text similarity ratio using `difflib.SequenceMatcher` [sourceimp_core.py:119-127](), [sourceimp_core.py:463-468]():

```python
def quick_ratio(buf1, buf2):
  try:
    if buf1 is None or buf2 is None:
      return 0
    s = difflib.SequenceMatcher(None, buf1, buf2)
    return s.ratio()
  except:
    return 0
```

This ratio (ranging 0.0 to 1.0) is added directly to the score if pseudo-code exists [sourceimp_core.py:476-478]():

```python
if ea in self.pseudo and len(self.pseudo[ea]) >= 4:
  reasons.append("Source codes similarity ratio %f" % qr)
  score += qr
```

**Sources:** [sourceimp_core.py:119-127](), [sourceimp_core.py:463-468](), [sourceimp_core.py:476-478]()

## Score Thresholds and Filtering

The matching engine uses two critical thresholds to filter matches: `min_level` for internal calculations and `min_display_level` for user display.

### Threshold Determination

Both thresholds are automatically calculated during the initial matching phase in `find_initial_rows()` [sourceimp_core.py:604-621]():

```python
# Track minimum and maximum scores from initial matches
if score < min_score and score > 0.0:
  min_score = score
if score > max_score:
  max_score = score

# After all initial matches
log("Minimum score %f, maximum score %f" % (min_score, max_score))

# Adjust if scores are too high or too low
if min_score > 0.5:
  min_score = 0.5
elif min_score < 0:
  min_score = 0

# Calculate thresholds if set to 0
if self.min_level == 0.0:
  self.min_level = min(abs(min_score - 0.2), 0.01)

if self.min_display_level == 0.0:
  self.min_display_level = max(abs(min_score - 0.2), 0.2)
```

### Threshold Usage

```mermaid
graph TB
    subgraph Thresholds["Threshold Applications"]
        T1["min_level<br/>(Internal filtering)"]
        T2["min_display_level<br/>(User display filtering)"]
    end
    
    subgraph Uses["Usage Points"]
        U1["add_match()<br/>Reject if score < min_level<br/>and ml < min_level"]
        
        U2["find_callgraph_matches()<br/>Only expand matches if<br/>score >= min_level"]
        
        U3["choose_best_matches(is_final=False)<br/>Use min_level<br/>for intermediate filtering"]
        
        U4["choose_best_matches(is_final=True)<br/>Use min_display_level<br/>for final results"]
        
        U5["ML adjustment logic<br/>If score < min_display_level,<br/>use larger ML boost"]
    end
    
    T1 -.->|Controls| U1
    T1 -.->|Controls| U2
    T1 -.->|Controls| U3
    
    T2 -.->|Controls| U4
    T2 -.->|Controls| U5
```

**Sources:** [sourceimp_core.py:604-621](), [sourceimp_core.py:626-637](), [sourceimp_core.py:879-927]()

### False Positive Detection

The system includes heuristics to detect potential false positives using the `seems_false_positive()` function [sourceimp_core.py:130-136]():

```python
def seems_false_positive(src_name, bin_name):
  bin_name = bin_name.strip("_").strip(".")
  if bin_name.startswith("sub_") or bin_name.startswith("j_") or \
     bin_name.startswith("unknown") or bin_name.startswith("nullsub_"):
    return False
  
  return bin_name.find(src_name) == -1
```

This function returns `True` if the binary function has a real name that doesn't contain the source function name, indicating a likely mismatch. It's used in `choose_best_matches()` to filter suspicious results [sourceimp_core.py:894]().

Additionally, the system detects empty function matches [sourceimp_core.py:449-452]():

```python
# If every numeric field matched equals to zero, it's most likely a false
# positive due to a bug in an exporter that is exporting empty functions.
if len(vals) == 1 and vals.pop() == 0 and not same_name:
  score = 0.0
```

**Sources:** [sourceimp_core.py:130-136](), [sourceimp_core.py:449-452](), [sourceimp_core.py:894]()

## Match Reason Tracking

Throughout the scoring process, the system builds a list of textual reasons explaining why functions match. These reasons are stored alongside the score and presented to users in the interactive interface.

### Reason Categories

Reasons fall into several categories based on the comparison logic:

| Category | Example Reason | Code Location |
|----------|----------------|---------------|
| Name matching | `"Same function name"` | [sourceimp_core.py:314]() |
| Name matching | `"Same guessed function name"` | [sourceimp_core.py:319]() |
| Name matching | `"Function name in guessed candidates (name1/name2)"` | [sourceimp_core.py:327]() |
| Numeric fields | `"Same number of loops (5)"` | [sourceimp_core.py:338]() |
| Numeric fields | `"Similar number of conditions (3, 4) -> 0.375"` | [sourceimp_core.py:347]() |
| Field matching | `"Same field recursive (True)"` | [sourceimp_core.py:352]() |
| JSON matching | `"Same JSON switchs_json ([...])"` | [sourceimp_core.py:355]() |
| Constants | `"Function name found in string constants ('...')"` | [sourceimp_core.py:372]() |
| Constants | `"Similar JSON constants_json ({'const1', 'const2'})"` | [sourceimp_core.py:399]() |
| Callees | `"Found a perfect callee match (func_name)"` | [sourceimp_core.py:442]() |
| Decompilation | `"Source codes similarity ratio 0.85"` | [sourceimp_core.py:477]() |

These reasons provide transparency into the matching process and help users understand why specific matches were proposed.

**Sources:** [sourceimp_core.py:305-478]()

---

# Page: Function Comparison Logic

# Function Comparison Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents the core function comparison logic in Pigaios, specifically the `compare_functions` method that computes similarity scores between source and binary functions. This method is the workhorse of the matching engine, called repeatedly during all stages of the matching process to evaluate potential matches.

For information about the overall matching pipeline and how `compare_functions` fits into the three-stage algorithm, see [Core Matching Algorithm](#6.1). For details about heuristic types and their weights, see [Heuristics and Scoring](#6.2).

## Overview

The `compare_functions` method is the central scoring function in `CBinaryToSourceImporter` that determines how similar a source function is to a binary function. It compares multiple feature fields, applies heuristic weights, integrates optional ML probabilities, and computes decompiler similarity ratios to produce a final match score between 0.0 and 1.0.

```mermaid
graph TB
    Start["compare_functions(src_id, bin_id, heuristic)"]
    
    CheckCache{"Check compare_ratios cache"}
    ReturnCached["Return cached (score, reasons, ml, qr)"]
    
    CheckRecursion{"src_id in being_compared?"}
    ReturnZero["Return (0.0, None, 0.0, 0.0)"]
    
    AddToCompared["Add src_id to being_compared"]
    
    MLPredict["ML Model Prediction<br/>get_compare_functions_data()<br/>ml_model.predict_proba()"]
    
    FetchRows["Fetch bin_row and src_row<br/>from databases"]
    
    CompareFields["Compare COMPARE_FIELDS<br/>- name matching<br/>- integer fields<br/>- JSON fields"]
    
    CalcScore["Calculate base score:<br/>score / len(fields)"]
    
    ApplyHeuristic["Apply heuristic weight:<br/>score *= HEURISTICS[heuristic]"]
    
    Decompile["Optional: Decompile binary function<br/>quick_ratio(decomp, source_code)"]
    
    AdjustML["Adjust score with ML:<br/>score += ml / ML_HEURISTICS"]
    
    AdjustQR["Add decompiler ratio:<br/>score += qr"]
    
    CacheResult["Cache result in compare_ratios"]
    
    RemoveFromCompared["Remove src_id from being_compared"]
    
    Return["Return (score, reasons, ml, qr)"]
    
    Start --> CheckCache
    CheckCache -->|"Hit"| ReturnCached
    CheckCache -->|"Miss"| CheckRecursion
    CheckRecursion -->|"Yes (recursive)"| ReturnZero
    CheckRecursion -->|"No"| AddToCompared
    AddToCompared --> MLPredict
    MLPredict --> FetchRows
    FetchRows --> CompareFields
    CompareFields --> CalcScore
    CalcScore --> ApplyHeuristic
    ApplyHeuristic --> Decompile
    Decompile --> AdjustML
    AdjustML --> AdjustQR
    AdjustQR --> CacheResult
    CacheResult --> RemoveFromCompared
    RemoveFromCompared --> Return
```

**Sources:** [sourceimp_core.py:266-484]()

## Comparison Fields

The comparison process evaluates a predefined set of fields stored in the `COMPARE_FIELDS` constant. These fields capture the structural and semantic properties of functions.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Function name |
| `conditions` | integer | Number of conditional branches |
| `constants_json` | JSON | List of constant values |
| `loops` | integer | Number of loops |
| `switchs` | integer | Number of switch statements |
| `switchs_json` | JSON | Switch case details |
| `calls` | integer | Number of function calls |
| `externals` | integer | Number of external references |
| `recursive` | integer | Whether function is recursive (0 or 1) |
| `globals` | integer | Number of global variable references |
| `callees_json` | JSON | List of called function names |

**Sources:** [sourceimp_core.py:73-75]()

## Field Comparison Logic

The `compare_functions` method uses different comparison strategies based on field types:

```mermaid
graph TB
    subgraph NameComparison["Name Field Comparison"]
        N1["Compare bin_row['name'] == src_row['name']"]
        N2["Check guessed_name match"]
        N3["Check all_guessed_names list"]
        N4["Partial name matching"]
        
        N1 -->|"Exact match"| NS1["score += 5 * len(fields)<br/>Same function name"]
        N2 -->|"Match"| NS2["score += 4 * len(fields)<br/>Same guessed function name"]
        N3 -->|"Match"| NS3["score += 4 * len(fields)<br/>Name in guessed candidates"]
        N4 -->|"Partial"| NS4["score += 2<br/>Similar name in candidates"]
    end
    
    subgraph IntegerComparison["Integer Field Comparison"]
        I1["Compare src_row[field] == bin_row[field]"]
        I2["Calculate min/max ratio"]
        
        I1 -->|"Equal"| IS1["score += 1.1<br/>Same number of X"]
        I2 -->|"ratio >= 0.25"| IS2["score += ratio<br/>Similar number of X"]
        I2 -->|"ratio < 0.25"| IS3["score -= ratio<br/>Penalty"]
    end
    
    subgraph JSONComparison["JSON Field Comparison"]
        J1["Parse JSON arrays"]
        J2["Calculate set intersection"]
        J3["Calculate set difference"]
        
        J1 --> J2
        J2 --> JS1["Score based on:<br/>matches * per_match_score -<br/>misses * per_miss_score"]
        
        J3 --> JS2["Track non-matched elements"]
    end
```

**Sources:** [sourceimp_core.py:310-401]()

### Name Matching Strategy

Name matching uses a hierarchical approach with decreasing confidence levels:

1. **Exact binary name match** (score += 5 × field count): Direct name comparison
2. **Guessed name match** (score += 4 × field count): Binary's heuristically-guessed name matches source
3. **Name in guessed candidates** (score += 4 × field count): Source name appears in binary's guess list
4. **Partial name match** (score += 2): Substring matching between source and guessed names

**Sources:** [sourceimp_core.py:310-333]()

### Integer Field Comparison

Integer fields (conditions, loops, switchs, calls, externals, recursive, globals) are compared using exact matching with a tolerance for similar values:

```python
if src_row[field] == bin_row[field]:
    score += 1.1
    # Track non-zero matches
else:
    max_val = max(src_row[field], bin_row[field])
    min_val = min(src_row[field], bin_row[field])
    if max_val > 0 and min_val > 0:
        tmp = (min_val * 1.0) / (max_val * 2.0)
        if tmp >= 0.25:
            score += tmp  # Bonus for similarity
        else:
            score -= tmp  # Penalty for dissimilarity
```

**Sources:** [sourceimp_core.py:334-349]()

### JSON Field Comparison

JSON fields (`constants_json`, `callees_json`, `switchs_json`) contain arrays of values. The comparison computes set operations to measure similarity:

```mermaid
graph LR
    ParseJSON["Parse JSON to sets<br/>src_json, bin_json"]
    Intersection["s1.intersection(s2)<br/>matched elements"]
    Difference["s1.difference(s2)<br/>non-matched elements"]
    
    CalcScore["sub_score = <br/>(matches * per_match_score) -<br/>(max_size + matches) * per_miss_score"]
    
    ParseJSON --> Intersection
    ParseJSON --> Difference
    Intersection --> CalcScore
    Difference --> CalcScore
```

The scoring parameters vary by field:
- **constants_json**: per_match_score = 20.0, per_miss_score = 3.0
- **callees_json**: per_match_score = 8.0, per_miss_score = 2.0

Constants are weighted more heavily as they are more discriminative features.

**Sources:** [sourceimp_core.py:356-401]()

## Callee Matching Recursion

A unique feature of the comparison logic is recursive callee matching. When comparing `callees_json` fields, if both functions have the same number of callees but some callees haven't been identified yet, the system attempts to match them recursively:

```mermaid
graph TB
    CompareCallees["Compare callees_json fields"]
    SameLength{"len(src_json) == len(bin_json)?"}
    
    GetUnmatched["Get unmatched callees:<br/>src_funcs = src - matched<br/>bin_funcs = bin - matched"]
    
    IterateSrc["For each src_key in src_funcs"]
    IterateBin["For each bin_key in bin_funcs"]
    
    CheckSubPrefix{"bin_key starts with 'sub_'?"}
    
    RecursiveCompare["Recursive call:<br/>compare_functions(sub_src_id, sub_bin_id,<br/>SPECIFIC_CALLEE_SEARCH)"]
    
    AddMatch["add_match() for callee pair"]
    
    PerfectMatch{"sub_ratio == 1.0 or<br/>sub_ml == 1.0?"}
    
    BonusScore["score += 1.0<br/>Found perfect callee match"]
    
    CompareCallees --> SameLength
    SameLength -->|"Yes"| GetUnmatched
    SameLength -->|"No"| End
    GetUnmatched --> IterateSrc
    IterateSrc --> IterateBin
    IterateBin --> CheckSubPrefix
    CheckSubPrefix -->|"Yes"| RecursiveCompare
    CheckSubPrefix -->|"No"| IterateBin
    RecursiveCompare --> AddMatch
    AddMatch --> PerfectMatch
    PerfectMatch -->|"Yes"| BonusScore
    PerfectMatch -->|"No"| IterateBin
    BonusScore --> End["Continue"]
```

This recursive matching helps identify callees that haven't been matched yet, potentially discovering new matches through the callgraph relationships.

**Sources:** [sourceimp_core.py:402-445]()

## Machine Learning Integration

If the ML module is available, the comparison process integrates machine learning predictions to enhance scoring accuracy. The ML model predicts the probability that a function pair is a true match.

### Feature Vector Generation

The `get_compare_functions_data` method generates a feature vector for the ML model:

```mermaid
graph TB
    Start["get_compare_functions_data(src_id, bin_id, heur)"]
    
    FetchRows["Fetch bin_row and src_row<br/>with COMPARE_FIELDS"]
    
    subgraph FeatureExtraction["Feature Extraction"]
        F1["heuristic: int(heur)"]
        F2["For integer fields:<br/>src_X, bin_X, X_diff"]
        F3["For JSON fields:<br/>X_src_total, X_bin_total<br/>X_matched, X_non_matched"]
        F4["Name features:<br/>guessed_name, name_in_guesses<br/>name_maybe_in_guesses"]
    end
    
    Order["Order features by ML_FIELDS_ORDER"]
    
    Return["Return ordered feature list"]
    
    Start --> FetchRows
    FetchRows --> FeatureExtraction
    FeatureExtraction --> Order
    Order --> Return
```

The feature vector follows `ML_FIELDS_ORDER` and contains 32 features including:
- Raw field values for both source and binary (e.g., `src_calls`, `bin_calls`)
- Difference values (e.g., `calls_diff`)
- JSON field statistics (total, matched, non-matched counts)
- Name matching indicators
- The heuristic type being used

**Sources:** [sourceimp_core.py:190-264](), [sourceimp_core.py:77-86]()

### ML Prediction and Score Adjustment

The ML model (`CPigaiosClassifier` or `CPigaiosMultiClassifier`) produces a probability score:

```python
if has_ml:
    line = self.get_compare_functions_data(src_id, bin_id, 0)
    if line is not None:
        if self.ml_model is None:
            self.ml_classifier = CPigaiosClassifier()
            self.ml_model = self.ml_classifier.load_model()
        
        line = list(map(float, line))
        ml = self.ml_model.predict_proba(np.array(line).reshape(1, -1))
```

The ML score is then integrated into the final score using heuristic-dependent weights:

```python
if ml > score and score < self.min_display_level:
    score += ml / ML_HEURISTICS[heuristic]
elif ml > score:
    score += 0.3
```

The `ML_HEURISTICS` dictionary provides different weight divisors for each heuristic type, with higher values for less reliable heuristics (e.g., CALLGRAPH_MATCH = 9) to moderate their ML boost.

**Sources:** [sourceimp_core.py:279-289](), [sourceimp_core.py:471-474](), [sourceimp_core.py:108-116]()

## Decompiler Quick Ratio

When a decompiler (Hex-Rays) is available, the comparison can include a direct source code similarity check using the `quick_ratio` function:

```mermaid
graph LR
    GetEA["Extract ea from bin_row"]
    Decompile["self.decompile(ea)<br/>Get pseudo-code"]
    
    GetSource["Extract source from src_row"]
    
    QuickRatio["quick_ratio(decomp, source_code)<br/>difflib.SequenceMatcher.ratio()"]
    
    AddToScore["if ea in self.pseudo:<br/>score += qr"]
    
    GetEA --> Decompile
    Decompile --> QuickRatio
    GetSource --> QuickRatio
    QuickRatio --> AddToScore
```

The `quick_ratio` function uses Python's `difflib.SequenceMatcher` to compute textual similarity:

```python
def quick_ratio(buf1, buf2):
    if buf1 is None or buf2 is None:
        return 0
    s = difflib.SequenceMatcher(None, buf1, buf2)
    return s.ratio()
```

This ratio (0.0 to 1.0) is added directly to the score if decompiled pseudo-code is available and meets a minimum length requirement (`len(self.pseudo[ea]) >= 4`).

**Sources:** [sourceimp_core.py:463-478](), [sourceimp_core.py:119-127]()

## Score Normalization and Heuristic Weighting

After computing the raw comparison score, several normalization steps are applied:

```mermaid
graph TB
    RawScore["Raw score from field comparisons"]
    
    Normalize["score = score / len(fields)<br/>Normalize by field count"]
    
    CheckZeros{"non_zero_num_matches < 4?"}
    Penalty["score -= 0.2"]
    
    ApplyHeur["score *= HEURISTICS[heuristic]<br/>Apply heuristic weight"]
    
    AddML["Adjust with ML score"]
    AddQR["Add quick_ratio if available"]
    
    Cap["score = min(score, 1.0)<br/>Cap at 1.0"]
    
    RawScore --> Normalize
    Normalize --> CheckZeros
    CheckZeros -->|"Yes"| Penalty
    CheckZeros -->|"No"| ApplyHeur
    Penalty --> ApplyHeur
    ApplyHeur --> AddML
    AddML --> AddQR
    AddQR --> Cap
```

Key normalization steps:

1. **Field count normalization**: Divide by the number of fields to get average per-field score
2. **Zero-match penalty**: If fewer than 4 non-zero integer fields matched, subtract 0.2
3. **Heuristic weighting**: Multiply by the heuristic weight from `HEURISTICS` dictionary
4. **ML adjustment**: Add ML probability scaled by heuristic-specific divisor
5. **Quick ratio addition**: Add decompiler similarity if available
6. **Capping**: Ensure final score doesn't exceed 1.0

**Sources:** [sourceimp_core.py:456-480]()

## Heuristic Weight Table

The `HEURISTICS` dictionary defines multipliers for each heuristic type:

| Heuristic | Weight | Description |
|-----------|--------|-------------|
| `ATTRIBUTES_MATCHING` | 1.0 | Initial matches based on multiple attributes |
| `SAME_RARE_CONSTANT` | 1.0 | Functions sharing rare constants |
| `SAME_SOURCE_FILE` | 1.0 | Functions from same source file |
| `SAME_GUESSED_FUNCTION` | 1.0 | Guessed name matches |
| `NEARBY_FUNCTION` | 0.8 | Spatially adjacent functions |
| `CALLGRAPH_MATCH` | 0.7 | Matched through callgraph |
| `SPECIFIC_CALLEE_SEARCH` | 0.7 | Recursive callee matching |

Lower weights (0.7, 0.8) reflect less reliable heuristics that require more evidence from the comparison fields.

**Sources:** [sourceimp_core.py:88-106]()

## Caching and Recursion Prevention

The comparison logic implements two important mechanisms for efficiency and correctness:

### Result Caching

The `compare_ratios` dictionary caches comparison results indexed by `"src_id-bin_id"`:

```python
idx = "%s-%s" % (src_id, bin_id)
if idx in self.compare_ratios:
    score, reasons, ml, qr = self.compare_ratios[idx]
    if reasons is not None:
        return score, reasons, ml, qr
```

This prevents redundant computations when the same function pair is compared multiple times during different stages of matching.

### Recursion Prevention

The `being_compared` list tracks functions currently being compared to prevent infinite recursion during callee matching:

```python
if src_id in self.being_compared:
    return 0.0, None, 0.0, 0.0
self.being_compared.append(src_id)

# ... comparison logic ...

self.being_compared.remove(src_id)
```

Without this check, recursive callee matching could loop infinitely if two functions call each other.

**Sources:** [sourceimp_core.py:269-277](), [sourceimp_core.py:447](), [sourceimp_core.py:179](), [sourceimp_core.py:182]()

## False Positive Detection

The comparison logic includes several false positive detection mechanisms:

### Zero-Only Matches

If all matching integer fields have zero values and names don't match, the match is considered a false positive:

```python
if len(vals) == 1 and vals.pop() == 0 and not same_name:
    score = 0.0
```

This prevents empty or stub functions from matching incorrectly.

**Sources:** [sourceimp_core.py:449-452]()

### Name-Based False Positive Filtering

The `seems_false_positive` function checks whether a matched name appears suspicious:

```python
def seems_false_positive(src_name, bin_name):
    bin_name = bin_name.strip("_").strip(".")
    if bin_name.startswith("sub_") or bin_name.startswith("j_") or \
       bin_name.startswith("unknown") or bin_name.startswith("nullsub_"):
        return False
    
    return bin_name.find(src_name) == -1
```

If the binary function has a meaningful name that doesn't contain the source function name, it's likely a false positive.

**Sources:** [sourceimp_core.py:130-136]()

## Return Value Format

The `compare_functions` method returns a 4-tuple:

```python
return (score, reasons, ml, qr)
```

| Component | Type | Description |
|-----------|------|-------------|
| `score` | float | Final similarity score (0.0 to 1.0) |
| `reasons` | list | Human-readable reasons for the score (e.g., "Same number of loops (5)") |
| `ml` | float | ML model probability |
| `qr` | float | Decompiler quick ratio |

The `reasons` list provides explanatory strings for debugging and user interface display, documenting which fields matched and contributed to the score.

**Sources:** [sourceimp_core.py:482-484]()

---

# Page: Machine Learning Enhancement

# Machine Learning Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)
- [datasets/dataset.csv.bz2](datasets/dataset.csv.bz2)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)
- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents the machine learning (ML) system used in Pigaios to enhance the accuracy of function matching between source code and binaries. The ML component is an optional enhancement layer that improves match quality by learning patterns from known good and bad matches.

For information about the core matching algorithm without ML, see [Core Matching Algorithm](#6.1). For details on training dataset creation, see [Dataset Creation Tool](#7.3).

## Purpose and Integration

The ML enhancement layer provides probability-based scoring to supplement heuristic-based matching. When available, ML models analyze feature vectors extracted from function pairs to predict match likelihood. This reduces false positives while increasing true positive rates.

**Key Characteristics:**
- **Optional**: System functions without ML, falling back to heuristics alone
- **Non-invasive**: Enhances existing scores rather than replacing them
- **Ensemble-based**: Uses multiple classifiers for robust predictions
- **Pre-trained**: Model loaded from `clf.pkl` file, no runtime training needed

The ML system is initialized conditionally in [sourceimp_core.py:44-54]():

```python
try:
  import numpy as np
  from ml.pigaios_ml import CPigaiosClassifier, CPigaiosMultiClassifier
  has_ml = True
except ImportError as ie:
  has_ml = False
```

**Sources:** [sourceimp_core.py:44-54](), [sourceimp_core.py:280-288]()

---

## ML Feature Extraction

### Feature Vector Generation

The system extracts 33 features from each function pair for ML analysis. The `get_compare_functions_data` method in [sourceimp_core.py:190-264]() generates these features by comparing attributes from both source and binary functions.

#### Feature Categories

| Category | Features | Description |
|----------|----------|-------------|
| **Numeric Counts** | `src_calls`, `bin_calls`, `src_conditions`, `bin_conditions`, etc. | Raw counts from both functions |
| **Numeric Differences** | `calls_diff`, `conditions_diff`, `loops_diff`, etc. | Absolute differences between counts |
| **JSON Field Statistics** | `constants_json_matched`, `constants_json_non_matched`, etc. | Set intersection/difference sizes |
| **Name Matching** | `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Boolean name similarity flags |
| **Heuristic Context** | `heuristic` | Which heuristic discovered this pair |

The complete feature order is defined in [sourceimp_core.py:77-86]():

```python
ML_FIELDS_ORDER = ['bin_calls', 'bin_conditions', 'bin_externals',
  'bin_globals', 'bin_loops', 'bin_recursive', 'bin_switchs',
  'callees_json_bin_total', 'callees_json_matched', 'callees_json_non_matched',
  'callees_json_src_total', 'calls_diff', 'conditions_diff',
  'constants_json_bin_total', 'constants_json_matched',
  'constants_json_non_matched', 'constants_json_src_total', 'externals_diff',
  'globals_diff', 'heuristic', 'loops_diff', 'recursive_diff', 'src_calls',
  'src_conditions', 'src_externals', 'src_globals', 'src_loops',
  'src_recursive', 'src_switchs', 'switchs_diff', 'switchs_json',
  'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses']
```

### Feature Extraction Process

```mermaid
graph TB
    subgraph FeatureExtraction["Feature Extraction in compare_functions"]
        CF["compare_functions(src_id, bin_id, heuristic)"]
        GCFD["get_compare_functions_data()"]
        
        CF --> GCFD
        
        GCFD --> Q1["Query bin.functions<br/>for bin_id"]
        GCFD --> Q2["Query src.functions<br/>for src_id"]
        
        Q1 --> COMP["Compare COMPARE_FIELDS"]
        Q2 --> COMP
        
        COMP --> NUM["Numeric Fields<br/>src_X, bin_X, X_diff"]
        COMP --> JSON["JSON Fields<br/>X_matched, X_non_matched"]
        COMP --> NAME["Name Fields<br/>guessed_name, name_in_guesses"]
        
        NUM --> FV["Feature Vector<br/>33 elements"]
        JSON --> FV
        NAME --> FV
        FV --> HEUR["Add heuristic ID"]
        HEUR --> ORDER["Reorder by<br/>ML_FIELDS_ORDER"]
    end
    
    ORDER --> ML["ML Model<br/>predict_proba()"]
```

**Diagram: Feature vector generation from function pairs**

**Sources:** [sourceimp_core.py:190-264](), [sourceimp_core.py:77-86]()

---

## Multi-Classifier Architecture

### CPigaiosMultiClassifier Design

The `CPigaiosMultiClassifier` class implements an ensemble approach that combines predictions from four different scikit-learn classifiers. This design reduces overfitting and improves generalization compared to single-classifier approaches.

```mermaid
graph TB
    subgraph Ensemble["CPigaiosMultiClassifier Architecture"]
        direction TB
        
        INPUT["Feature Vector<br/>(33 features)"]
        
        DT["DecisionTreeClassifier<br/>criterion='gini'"]
        BNB["BernoulliNB<br/>binarize=0.0"]
        GBC["GradientBoostingClassifier<br/>n_estimators=100"]
        RFC["RandomForestClassifier<br/>n_estimators=10"]
        
        INPUT --> DT
        INPUT --> BNB
        INPUT --> GBC
        INPUT --> RFC
        
        DT --> P1["predict_proba()[0][1]"]
        BNB --> P2["predict_proba()[0][1]"]
        GBC --> P3["predict_proba()[0][1]"]
        RFC --> P4["predict_proba()[0][1]"]
        
        P1 --> AVG["Average of<br/>4 probabilities"]
        P2 --> AVG
        P3 --> AVG
        P4 --> AVG
        
        AVG --> PROB["Final Probability<br/>(0.0 to 1.0)"]
    end
```

**Diagram: Multi-classifier ensemble prediction flow**

### Classifier Components

The ensemble defined in [datasets/README.md:19-24]() consists of:

1. **Decision Tree Classifier**: Fast, interpretable, handles non-linear relationships
2. **Bernoulli Naive Bayes**: Probabilistic, effective for binary features
3. **Gradient Boosting Classifier**: Powerful ensemble method, reduces bias
4. **Random Forest Classifier**: Ensemble of decision trees, reduces variance

### Prediction Logic

The `predict_proba` method in [ml/pigaios_ml.py:155-159]() computes the average probability across all four classifiers:

```python
def predict_proba(self, input_val):
    ret = []
    for clf in self.clfs.values():
        ret.append(clf.predict_proba(input_val)[0][1])
    return sum(ret) / len(ret)
```

This averaging strategy provides robust predictions by mitigating individual classifier weaknesses.

**Sources:** [ml/pigaios_ml.py:111-159](), [datasets/README.md:19-24]()

---

## ML Integration in Matching Pipeline

### Runtime Model Loading

The ML model is loaded lazily on first use within the `compare_functions` method. This deferred loading strategy allows Pigaios to operate without ML dependencies if the model file is unavailable.

```mermaid
graph LR
    subgraph LoadingFlow["Lazy Model Loading"]
        CHECK{"has_ml == True?"}
        LOADED{"self.ml_model<br/>!= None?"}
        CREATE["self.ml_classifier =<br/>CPigaiosClassifier()"]
        LOAD["self.ml_model =<br/>ml_classifier.load_model()"]
        EXTRACT["Extract features via<br/>get_compare_functions_data()"]
        PREDICT["ml = ml_model.predict_proba()"]
        
        CHECK -->|Yes| EXTRACT
        CHECK -->|No| SKIP["ml = 0.0<br/>Skip ML"]
        EXTRACT --> LOADED
        LOADED -->|No| CREATE
        LOADED -->|Yes| PREDICT
        CREATE --> LOAD
        LOAD --> PREDICT
    end
```

**Diagram: Lazy ML model initialization in compare_functions**

The model loading implementation in [sourceimp_core.py:280-288]():

```python
ml = 0.0
if has_ml:
    line = self.get_compare_functions_data(src_id, bin_id, 0)
    if line is not None:
        if self.ml_model is None:
            self.ml_classifier = CPigaiosClassifier()
            self.ml_model = self.ml_classifier.load_model()
        line = list(map(float, line))
        ml = self.ml_model.predict_proba(np.array(line).reshape(1, -1))
```

### Score Adjustment Strategy

ML probabilities enhance heuristic scores through a conditional adjustment mechanism in [sourceimp_core.py:471-478]():

```python
if ml > score and score < self.min_display_level:
    score += ml / ML_HEURISTICS[heuristic]
elif ml > score:
    score += 0.3
```

This adjustment follows two rules:
1. **Low-confidence matches**: Add `ml / ML_HEURISTICS[heuristic]` when score is below display threshold
2. **Medium-confidence matches**: Add fixed `0.3` boost when ML probability exceeds heuristic score

### Heuristic-Specific ML Weights

Different heuristics receive different ML weight adjustments defined in [sourceimp_core.py:108-116]():

| Heuristic | Base Weight | ML Weight | Ratio |
|-----------|-------------|-----------|-------|
| `ATTRIBUTES_MATCHING` | 1.0 | 1.0 | 1.0x |
| `SAME_RARE_CONSTANT` | 1.0 | 2.0 | 2.0x |
| `SAME_SOURCE_FILE` | 1.0 | 2.0 | 2.0x |
| `SAME_GUESSED_FUNCTION` | 1.0 | 2.0 | 2.0x |
| `NEARBY_FUNCTION` | 0.8 | 4.0 | 5.0x |
| `CALLGRAPH_MATCH` | 0.7 | 9.0 | 12.9x |
| `SPECIFIC_CALLEE_SEARCH` | 0.7 | 5.0 | 7.1x |

The higher ML weights for callgraph-based heuristics reflect that ML is particularly effective at validating structural matches.

**Sources:** [sourceimp_core.py:280-288](), [sourceimp_core.py:471-478](), [sourceimp_core.py:108-116]()

---

## Model Training Process

### Training Workflow

```mermaid
graph TB
    subgraph Training["Model Training Pipeline"]
        direction TB
        
        SRC["Source Code +<br/>Binary Exports"]
        MATCHES["Known Good/Bad Matches<br/>(from manual verification)"]
        
        SRC --> DATASET_PY["pigaios_create_dataset.py"]
        MATCHES --> DATASET_PY
        
        DATASET_PY --> CSV["dataset.csv<br/>~1M samples"]
        
        CSV --> LOAD["CPigaiosClassifier.load_data()"]
        
        LOAD --> X["X: Feature matrix<br/>(n_samples, 33)"]
        LOAD --> y["y: Labels<br/>(n_samples, 1)"]
        
        X --> FIT["CPigaiosMultiClassifier.fit(X, y)"]
        y --> FIT
        
        FIT --> T1["Thread: DecisionTreeClassifier.fit()"]
        FIT --> T2["Thread: BernoulliNB.fit()"]
        FIT --> T3["Thread: GradientBoostingClassifier.fit()"]
        FIT --> T4["Thread: RandomForestClassifier.fit()"]
        
        T1 --> SAVE["joblib.dump(clf, 'clf.pkl')"]
        T2 --> SAVE
        T3 --> SAVE
        T4 --> SAVE
    end
```

**Diagram: Complete training pipeline from source/binary pairs to saved model**

### Dataset Structure

The training dataset is a CSV file with the following structure as described in [datasets/README.md:1-15]():

- **Header row**: Field names corresponding to `ML_FIELDS_ORDER`
- **Column 1-2**: Source and binary function IDs
- **Column 3**: Label (1 = match, 0 = non-match)
- **Columns 4-36**: The 33 feature values

Sample generation query from [datasets/README.md:7-14]():

```sql
SELECT * FROM matches WHERE accurate = 1;  -- All positive matches
SELECT * FROM matches WHERE accurate = 0 
  ORDER BY random() LIMIT 1000000;  -- Random negative samples
```

### Training Execution

The multi-classifier uses parallel training via threading in [ml/pigaios_ml.py:125-134]():

```python
def fit(self, X, y):
    threads = []
    for clf in self.clfs.values():
        print("Fitting", clf)
        t = threading.Thread(target=clf.fit, args=(X, y))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
```

This parallelization significantly reduces training time for the ensemble.

**Sources:** [ml/pigaios_ml.py:125-134](), [datasets/README.md:1-15](), [datasets/README.md:39-72]()

---

## Performance Metrics

### Observed Results

The refined multi-classifier achieves the following performance on the test dataset according to [datasets/README.md:39-72]():

| Metric | Value |
|--------|-------|
| **True Positives** | 13,813 / 19,075 (72.4%) |
| **False Negatives** | 5,262 / 19,075 (27.6%) |
| **False Positives** | 832 / 1,000,000 (0.083%) |
| **Overall Accuracy** | 99.4% |

**Key Observations:**
- Very low false positive rate (0.083%) critical for avoiding incorrect symbol naming
- High overall accuracy (99.4%) enables confident automatic matching
- False negative rate acceptable because heuristics provide fallback detection

### Model Persistence

Trained models are serialized using `joblib` to `clf.pkl` in [ml/pigaios_ml.py:222-223]():

```python
dirname = os.path.dirname(os.path.realpath(__file__))
filename = os.path.join(dirname, "clf.pkl")
return joblib.load(filename)
```

The model file is stored in the `ml/` directory and loaded relative to the `pigaios_ml.py` module location.

**Sources:** [datasets/README.md:39-72](), [ml/pigaios_ml.py:220-223](), [ml/pigaios_ml.py:237-238]()

---

## CPigaiosClassifier Base Implementation

### Single Classifier Interface

The `CPigaiosClassifier` class in [ml/pigaios_ml.py:162-245]() provides the base interface for training and testing single classifiers. While production systems use the multi-classifier, this class supports:

1. **Experimentation**: Testing different classifier types via command-line flags
2. **Model Loading**: Shared `load_model()` method used by multi-classifier
3. **Evaluation**: `predict()` method computes accuracy metrics

### Command-Line Training Interface

The script supports multiple classifier types via command-line arguments:

```bash
# Train multi-classifier (production)
python ml/pigaios_ml.py --multi-classifier --train

# Test trained model
python ml/pigaios_ml.py --multi-classifier --verify

# Experiment with single classifiers
python ml/pigaios_ml.py --dt-classifier --train
python ml/pigaios_ml.py --random-forest --train
python ml/pigaios_ml.py --gaussian-naive-bayes --train
```

The full list of supported classifiers is in [ml/pigaios_ml.py:285-385]().

### Data Loading

The `load_data` method in [ml/pigaios_ml.py:170-184]() reads the CSV dataset:

```python
def load_data(self, dataset="dataset.csv"):
    x_values = []
    y_values = []
    with open(dataset, "r") as f:
        reader = csv.reader(f)
        next(reader, None)  # Skip header
        for row in reader:
            is_match = row[2]
            x_values.append(list(map(float, row[3:])))
            y_values.append([float(is_match)])
    return np.array(x_values), np.array(y_values)
```

This method caches loaded data in `self.X` and `self.y` for efficiency.

**Sources:** [ml/pigaios_ml.py:162-245](), [ml/pigaios_ml.py:170-184](), [ml/pigaios_ml.py:285-385]()

---

## Integration Example

### Complete Flow in compare_functions

The following diagram shows how ML integrates into the complete function comparison workflow:

```mermaid
graph TB
    subgraph CompareFlow["compare_functions Complete Flow"]
        START["compare_functions(src_id, bin_id, heuristic)"]
        
        CACHE{"Result in<br/>compare_ratios?"}
        CACHED["Return cached<br/>(score, reasons, ml, qr)"]
        
        ML_BRANCH{"has_ml?"}
        ML_EXTRACT["get_compare_functions_data()"]
        ML_LAZY{"ml_model<br/>loaded?"}
        ML_LOAD["Load clf.pkl"]
        ML_PREDICT["ml_model.predict_proba()"]
        ML_SKIP["ml = 0.0"]
        
        HEUR["Heuristic Comparison<br/>Loop through COMPARE_FIELDS"]
        HEUR_SCORE["Calculate base score"]
        
        ADJUST{"ml > score?"}
        ADJUST_LOW["score += ml / ML_HEURISTICS"]
        ADJUST_MED["score += 0.3"]
        NO_ADJUST["Keep score"]
        
        DECOMP["Decompile binary function<br/>qr = quick_ratio()"]
        
        FINAL["score = min(score + qr, 1.0)"]
        CACHE_STORE["Cache result"]
        RETURN["Return (score, reasons, ml, qr)"]
        
        START --> CACHE
        CACHE -->|Yes| CACHED
        CACHE -->|No| ML_BRANCH
        
        ML_BRANCH -->|Yes| ML_EXTRACT
        ML_BRANCH -->|No| ML_SKIP
        
        ML_EXTRACT --> ML_LAZY
        ML_LAZY -->|No| ML_LOAD
        ML_LAZY -->|Yes| ML_PREDICT
        ML_LOAD --> ML_PREDICT
        
        ML_PREDICT --> HEUR
        ML_SKIP --> HEUR
        
        HEUR --> HEUR_SCORE
        HEUR_SCORE --> ADJUST
        
        ADJUST -->|score < min_display| ADJUST_LOW
        ADJUST -->|score >= min_display| ADJUST_MED
        ADJUST -->|ml <= score| NO_ADJUST
        
        ADJUST_LOW --> DECOMP
        ADJUST_MED --> DECOMP
        NO_ADJUST --> DECOMP
        
        DECOMP --> FINAL
        FINAL --> CACHE_STORE
        CACHE_STORE --> RETURN
    end
```

**Diagram: Complete compare_functions workflow showing ML integration points**

This demonstrates that ML acts as an enhancement layer, providing additional signal to improve the final matching decision without replacing the core heuristic logic.

**Sources:** [sourceimp_core.py:266-484]()

---

# Page: Multi-Classifier Architecture

# Multi-Classifier Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)
- [datasets/dataset.csv.bz2](datasets/dataset.csv.bz2)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)

</details>



## Purpose and Scope

This page documents the ensemble machine learning classifier architecture used in Pigaios to enhance match scoring. The multi-classifier combines predictions from multiple individual classifiers to improve accuracy and reduce false positives when identifying matches between binary and source code functions.

For information about how the model is trained and the dataset format, see [Training Process and Dataset](#7.2). For details on how the trained model is integrated into the matching pipeline, see [Model Integration](#7.4).

**Sources:** [ml/pigaios_ml.py:1-390](), [datasets/README.md:1-81]()

## Architecture Overview

The Pigaios multi-classifier implements an ensemble learning approach that combines four distinct machine learning algorithms. Rather than relying on a single classifier, the system aggregates predictions from multiple models to achieve higher accuracy and robustness. The ensemble produces a weighted average probability that a given function pair represents a true match.

The multi-classifier architecture achieves >98% accuracy on the training dataset with approximately 0.5% false positive rate, significantly improving upon individual classifier performance.

```mermaid
graph TB
    Input["Input Feature Vector<br/>(ML_FIELDS_ORDER)"]
    
    subgraph MultiClassifier["CPigaiosMultiClassifier"]
        DT["DecisionTreeClassifier<br/>sklearn.tree"]
        BNB["BernoulliNB<br/>sklearn.naive_bayes"]
        GBC["GradientBoostingClassifier<br/>sklearn.ensemble"]
        RFC["RandomForestClassifier<br/>sklearn.ensemble"]
    end
    
    subgraph Aggregation["Prediction Aggregation"]
        DTProb["DT Probability"]
        BNBProb["BNB Probability"]
        GBCProb["GBC Probability"]
        RFCProb["RFC Probability"]
        
        Avg["Weighted Average<br/>sum(ret) / len(ret)"]
        MinMax["Min/Max Logic<br/>Confidence Thresholding"]
    end
    
    Output["Final Probability<br/>(0.0 - 1.0)"]
    
    Input --> DT
    Input --> BNB
    Input --> GBC
    Input --> RFC
    
    DT --> DTProb
    BNB --> BNBProb
    GBC --> GBCProb
    RFC --> RFCProb
    
    DTProb --> Avg
    BNBProb --> Avg
    GBCProb --> Avg
    RFCProb --> Avg
    
    Avg --> MinMax
    MinMax --> Output
```

**Sources:** [ml/pigaios_ml.py:111-159](), [datasets/README.md:19-25]()

## Ensemble Components

The multi-classifier ensemble consists of four complementary machine learning algorithms, each selected for its distinct approach to classification:

| Classifier | Type | Key Characteristics |
|------------|------|---------------------|
| **DecisionTreeClassifier** | Tree-based | Fast training, interpretable rules, handles non-linear relationships |
| **BernoulliNB** | Probabilistic | Naive Bayes for binary/boolean features, computationally efficient |
| **GradientBoostingClassifier** | Ensemble boosting | Sequential tree building, strong predictive power, resistant to overfitting |
| **RandomForestClassifier** | Ensemble bagging | Multiple decision trees, reduces variance, handles feature interactions |

These classifiers are defined in the `ML_CLASSIFIERS` list [ml/pigaios_ml.py:68-70](), although the actual multi-classifier implementation in `CPigaiosMultiClassifier` instantiates the four classifiers directly rather than iterating through this list.

**Sources:** [ml/pigaios_ml.py:68-70](), [datasets/README.md:19-25]()

## CPigaiosMultiClassifier Class

The `CPigaiosMultiClassifier` class [ml/pigaios_ml.py:111-159]() serves as the primary ensemble implementation. It manages the four sub-classifiers and provides unified interfaces for training and prediction.

### Class Structure

```mermaid
classDiagram
    class CPigaiosMultiClassifier {
        +dict clfs
        +__init__(random_state)
        +fit(X, y)
        +predict(input_val)
        +predict_proba(input_val)
    }
    
    class DecisionTreeClassifier {
        +fit()
        +predict()
        +predict_proba()
    }
    
    class BernoulliNB {
        +fit()
        +predict()
        +predict_proba()
    }
    
    class GradientBoostingClassifier {
        +fit()
        +predict()
        +predict_proba()
    }
    
    class RandomForestClassifier {
        +fit()
        +predict()
        +predict_proba()
    }
    
    CPigaiosMultiClassifier --> DecisionTreeClassifier
    CPigaiosMultiClassifier --> BernoulliNB
    CPigaiosMultiClassifier --> GradientBoostingClassifier
    CPigaiosMultiClassifier --> RandomForestClassifier
```

**Sources:** [ml/pigaios_ml.py:111-159]()

### Initialization

The constructor [ml/pigaios_ml.py:112-123]() instantiates all four classifiers and stores them in the `self.clfs` dictionary. The `ML_CLASSIFIERS` list is iterated to create each classifier instance, with support for passing a `random_state` parameter to classifiers that support it for reproducible results.

```python
# Initialization pattern from ml/pigaios_ml.py:112-123
self.clfs = {}
for classifier, name, args in ML_CLASSIFIERS:
    has_seed = 'random_state' in dir(classifier.__class__)
    if has_seed:
        self.clfs[name] = classifier(random_state=random_state)
```

**Sources:** [ml/pigaios_ml.py:112-123]()

### Parallel Training

The `fit()` method [ml/pigaios_ml.py:125-134]() trains all four classifiers in parallel using threads to reduce overall training time. Each classifier is trained on the same training data (X, y) simultaneously:

```mermaid
sequenceDiagram
    participant Caller
    participant CPigaiosMultiClassifier
    participant Thread1 as "Thread: DT"
    participant Thread2 as "Thread: BNB"
    participant Thread3 as "Thread: GBC"
    participant Thread4 as "Thread: RFC"
    
    Caller->>CPigaiosMultiClassifier: fit(X, y)
    
    CPigaiosMultiClassifier->>Thread1: start clf.fit(X, y)
    CPigaiosMultiClassifier->>Thread2: start clf.fit(X, y)
    CPigaiosMultiClassifier->>Thread3: start clf.fit(X, y)
    CPigaiosMultiClassifier->>Thread4: start clf.fit(X, y)
    
    Thread1-->>CPigaiosMultiClassifier: training...
    Thread2-->>CPigaiosMultiClassifier: training...
    Thread3-->>CPigaiosMultiClassifier: training...
    Thread4-->>CPigaiosMultiClassifier: training...
    
    CPigaiosMultiClassifier->>Thread1: join()
    CPigaiosMultiClassifier->>Thread2: join()
    CPigaiosMultiClassifier->>Thread3: join()
    CPigaiosMultiClassifier->>Thread4: join()
    
    CPigaiosMultiClassifier-->>Caller: training complete
```

**Sources:** [ml/pigaios_ml.py:125-134]()

## Prediction Aggregation

The multi-classifier provides two prediction methods with different aggregation strategies.

### Binary Prediction (predict)

The `predict()` method [ml/pigaios_ml.py:136-153]() returns a single probability value by aggregating predictions from all classifiers:

**Aggregation Algorithm:**

1. Each classifier's `predict()` method returns a value (rounded to 2 decimal places, capped at 1.0)
2. Values are collected into a list `ret`
3. A minimum confidence threshold is computed:
   - If `max(ret)` rounds to 1.0 AND `sum(ret) >= 2.0`, then `min_val = max_val`
   - Otherwise `min_val = 0.0`
4. Final value is the average: `sum(ret) / len(ret)`
5. If the average is below `min_val`, it is raised to `min_val`

This logic implements a confidence threshold: if at least 2 classifiers strongly agree (sum >= 2.0) and at least one predicts a match (max ~= 1.0), the minimum acceptable prediction is the maximum value.

**Sources:** [ml/pigaios_ml.py:136-153]()

### Probability Prediction (predict_proba)

The `predict_proba()` method [ml/pigaios_ml.py:155-159]() returns a probability by averaging the probability outputs from each classifier:

```python
# From ml/pigaios_ml.py:155-159
def predict_proba(self, input_val):
    ret = []
    for clf in self.clfs.values():
        ret.append(clf.predict_proba(input_val)[0][1])
    return sum(ret) / len(ret)
```

This method extracts the probability of the positive class (`[0][1]`) from each classifier's `predict_proba()` output and returns the arithmetic mean. This is the method used during runtime in the matching engine (see [Model Integration](#7.4)).

**Sources:** [ml/pigaios_ml.py:155-159]()

## CPigaiosClassifier Wrapper

The `CPigaiosClassifier` class [ml/pigaios_ml.py:162-283]() serves as a wrapper for training, testing, and managing different classifier types. While `CPigaiosMultiClassifier` is the actual ensemble, `CPigaiosClassifier` provides the command-line interface and workflow management.

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `X` | np.array | Training feature vectors |
| `y` | np.array | Training labels (match/no match) |
| `clf` | object | Current classifier instance |
| `criterion` | str | Criterion for tree-based classifiers |
| `dt_type` | class | Classifier class to instantiate |

**Sources:** [ml/pigaios_ml.py:162-169]()

### Training Workflow

The `train()` method [ml/pigaios_ml.py:225-238]() implements the complete training pipeline:

```mermaid
graph LR
    Load["load_data()<br/>Read dataset.csv"]
    Fit["fit(X, y)<br/>Train classifier"]
    Predict["predict()<br/>Evaluate accuracy"]
    Save["joblib.dump()<br/>Save to clf.pkl"]
    
    Load --> Fit
    Fit --> Predict
    Predict --> Save
```

**Sources:** [ml/pigaios_ml.py:225-238]()

### Model Persistence

Trained models are persisted using scikit-learn's `joblib` library:

- **Saving:** [ml/pigaios_ml.py:238]() - `joblib.dump(self.clf, "clf.pkl")`
- **Loading:** [ml/pigaios_ml.py:220-223]() - `joblib.load(filename)` where filename is `clf.pkl` in the script directory

The model file `clf.pkl` contains the fully trained multi-classifier ensemble and is loaded at runtime by the matching engine when ML enhancement is enabled.

**Sources:** [ml/pigaios_ml.py:220-223](), [ml/pigaios_ml.py:238]()

## CPigaiosVotingClassifier

The `CPigaiosVotingClassifier` class [ml/pigaios_ml.py:80-108]() extends scikit-learn's `VotingClassifier` to fix a type casting issue. The standard `VotingClassifier` uses `np.bincount()` which fails with float arrays. This custom implementation converts the array to a list before passing it to `bincount()`:

```python
# From ml/pigaios_ml.py:102-104
maj = np.apply_along_axis(
    lambda x: np.argmax(
        np.bincount(list(x), weights=self._weights_not_none, )),
    axis=1, arr=predictions)
```

This class is available for use with the `--voting-classifier` option but is not the default multi-classifier implementation.

**Sources:** [ml/pigaios_ml.py:80-108]()

## Performance Characteristics

Based on training results documented in the dataset README [datasets/README.md:37-72](), the multi-classifier achieves:

| Metric | Value |
|--------|-------|
| **Total Accuracy** | 99.40% |
| **True Positive Rate** | ~72.4% (13,813 of 19,075 positive samples) |
| **False Negative Rate** | ~27.6% |
| **False Positive Rate** | 0.083% (832 false positives out of ~1M negatives) |

The false negative rate is relatively high (27.6%) but this is acceptable because the matching engine uses multiple stages. The ML classifier enhances scoring but is not the sole decision maker - other heuristics compensate for missed ML matches.

The critically low false positive rate (0.083%) ensures that when the ML classifier predicts a match, it is highly reliable. This prevents the introduction of incorrect matches into the results.

**Sources:** [datasets/README.md:67-72]()

## Command-Line Interface

The `pigaios_ml.py` script provides several options for working with different classifier types:

```bash
# Train the multi-classifier (default recommended approach)
./pigaios_ml.py --multi-classifier --train

# Test/verify a trained model
./pigaios_ml.py --multi-classifier --verify

# Train with a single Decision Tree
./pigaios_ml.py --dt-classifier --train

# Train with Random Forest
./pigaios_ml.py --random-forest --train

# Visualize decision tree with GraphViz
./pigaios_ml.py --graphviz
```

The `--multi-classifier` option [ml/pigaios_ml.py:359-362]() sets `dt_type` to `CPigaiosMultiClassifier`, which is the recommended configuration for production use.

**Sources:** [ml/pigaios_ml.py:285-390](), [datasets/README.md:74-81]()

---

# Page: Training Process and Dataset

# Training Process and Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)
- [datasets/dataset.csv.bz2](datasets/dataset.csv.bz2)
- [datasets/sqlite.script](datasets/sqlite.script)
- [ml/pigaios_create_dataset.py](ml/pigaios_create_dataset.py)

</details>



This document explains how machine learning training datasets are created and how the Pigaios ML model is trained. For information about the multi-classifier architecture itself, see [Multi-Classifier Architecture](#7.1). For details on how the trained model is integrated into the matching pipeline, see [Model Integration](#7.4).

## Purpose and Scope

The training process transforms pairs of matched source and binary databases into labeled feature vectors suitable for supervised learning. The `pigaios_create_dataset.py` tool extracts comparison features from every possible function pair, labeling them as accurate (positive) or inaccurate (negative) matches based on function names. The resulting CSV dataset is then used to train the multi-classifier ensemble.

## Dataset Creation Workflow

The dataset creation process compares all functions from a source database against all functions from a binary database, extracting features that characterize the similarity between each pair.

```mermaid
flowchart TD
    SRC[(Source Database<br/>functions table)]
    BIN[(Binary Database<br/>functions table)]
    
    CREATE[pigaios_create_dataset.py]
    TRAINER[CPigaiosTrainer]
    
    ATTACH[Attach source DB<br/>as 'src']
    CROSS[Cross-join query<br/>all function pairs]
    EXTRACT[get_compare_functions_data<br/>Extract features]
    FILTER[Filter BANNED_FUNCTIONS]
    
    CSV[(dataset.csv<br/>Labeled feature vectors)]
    
    SRC --> CREATE
    BIN --> CREATE
    CREATE --> TRAINER
    TRAINER --> ATTACH
    ATTACH --> CROSS
    CROSS --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> CSV
    
    COMPARE_FIELDS["COMPARE_FIELDS<br/>name, conditions, constants_json,<br/>loops, switchs, switchs_json,<br/>calls, externals, recursive,<br/>globals, callees_json"]
    
    COMPARE_FIELDS -.->|"Defines features"| EXTRACT
```

**Dataset Creation Data Flow**

Sources: [ml/pigaios_create_dataset.py:1-254]()

The `CPigaiosTrainer` class [ml/pigaios_create_dataset.py:120-181]() orchestrates the dataset creation process through its `train_databases()` method.

## Feature Extraction Process

For each function pair, the system extracts features that measure similarity across multiple dimensions. The features are derived from the `COMPARE_FIELDS` constant [ml/pigaios_create_dataset.py:28-30]().

```mermaid
flowchart LR
    subgraph Input["Function Pair"]
        SRC_FUNC["Source function row"]
        BIN_FUNC["Binary function row"]
    end
    
    subgraph FeatureExtraction["get_compare_functions_data"]
        NAME_CHECK["Name comparison<br/>accurate, guessed_name,<br/>name_in_guesses"]
        INT_FIELDS["Integer fields<br/>src_X, bin_X, X_diff"]
        JSON_FIELDS["JSON fields<br/>X_src_total, X_bin_total,<br/>X_matched, X_non_matched"]
        SWITCH_CHECK["Switch comparison<br/>switchs_json equality"]
    end
    
    subgraph Output["Feature Vector"]
        HEURISTIC["heuristic: int"]
        ACCURATE["accurate: 0 or 1"]
        NAME_FEATURES["Name-based features"]
        NUMERIC_FEATURES["Numeric comparison features"]
        SET_FEATURES["Set comparison features"]
    end
    
    SRC_FUNC --> FeatureExtraction
    BIN_FUNC --> FeatureExtraction
    
    NAME_CHECK --> NAME_FEATURES
    INT_FIELDS --> NUMERIC_FEATURES
    JSON_FIELDS --> SET_FEATURES
    SWITCH_CHECK --> SET_FEATURES
    
    NAME_FEATURES --> Output
    NUMERIC_FEATURES --> Output
    SET_FEATURES --> Output
```

**Feature Extraction from Function Pairs**

Sources: [ml/pigaios_create_dataset.py:124-181]()

### Field Processing Rules

The `get_compare_functions_data()` method [ml/pigaios_create_dataset.py:124-181]() processes each field in `COMPARE_FIELDS` according to its data type:

| Field Type | Example Fields | Generated Features | Description |
|------------|---------------|-------------------|-------------|
| Name | `name` | `accurate`, `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Binary function name matches source function name |
| Integer | `conditions`, `loops`, `switchs`, `calls`, `externals`, `recursive`, `globals` | `src_{field}`, `bin_{field}`, `{field}_diff` | Absolute difference between counts |
| JSON | `constants_json`, `callees_json` | `{field}_src_total`, `{field}_bin_total`, `{field}_matched`, `{field}_non_matched` | Set intersection and difference metrics |
| JSON (special) | `switchs_json` | `switchs_json` (boolean) | Exact equality check |

Sources: [ml/pigaios_create_dataset.py:140-176]()

### Name-Based Features

Name comparison generates multiple binary features [ml/pigaios_create_dataset.py:141-152]():

- **accurate**: 1 if the binary function name (stripped of leading dots) exactly matches the source function name
- **guessed_name**: 1 if the IDA-guessed name matches the source name
- **name_in_guesses**: 1 if the source name appears in the `all_guessed_names` JSON array
- **name_maybe_in_guesses**: 1 if the source name is a substring of any guessed name

### JSON Field Processing

For JSON fields like `constants_json` and `callees_json`, the system converts them to sets and computes [ml/pigaios_create_dataset.py:159-174]():

```
s1 = set(source_json)
s2 = set(binary_json)
matched = len(s1.intersection(s2))
non_matched = len(s2.difference(s1).union(s1.difference(s2)))
```

This produces four features per JSON field: source total, binary total, matched elements, and non-matched elements.

Sources: [ml/pigaios_create_dataset.py:159-174]()

## Dataset Composition

The Pigaios reference dataset combines positive and negative samples from multiple open-source projects.

```mermaid
flowchart TB
    subgraph Projects["Source Projects"]
        ZLIB["ZLib 1.2.11"]
        LIBXML["Libxml2"]
        CURL["Curl"]
        BUSYBOX["Busybox"]
        GMP["GMP"]
        COREUTILS["coreutils"]
        SQLITE["SQLite"]
    end
    
    subgraph Processing["Dataset Assembly"]
        EXPORT["Export source + binary DBs<br/>for each project"]
        CREATE["pigaios_create_dataset.py<br/>Generate all function pairs"]
        POSITIVES["Extract accurate = 1<br/>All positive matches"]
        NEGATIVES["Extract accurate = 0<br/>Random sample 1M"]
    end
    
    subgraph Dataset["dataset.csv"]
        POS_COUNT["~19,075 positive samples<br/>Actual function matches"]
        NEG_COUNT["1,000,000 negative samples<br/>Random non-matches"]
    end
    
    Projects --> EXPORT
    EXPORT --> CREATE
    CREATE --> POSITIVES
    CREATE --> NEGATIVES
    POSITIVES --> POS_COUNT
    NEGATIVES --> NEG_COUNT
```

**Dataset Assembly from Multiple Projects**

Sources: [datasets/README.md:1-14]()

### Positive Samples

All function pairs where the binary function name (after stripping leading dots) exactly matches the source function name are included as positive samples. This represents confirmed correct matches.

### Negative Samples

To balance the dataset, 1,000,000 negative samples are randomly selected from all function pairs where names do not match. The SQLite script [datasets/sqlite.script:1-7]() demonstrates the extraction process:

```sql
select * from matches where accurate = 1;  -- All positives
select * from matches where accurate = 0 order by random() limit 1000000;  -- Random negatives
```

Sources: [datasets/README.md:3-15](), [datasets/sqlite.script:1-7]()

### Banned Functions

The dataset creation process filters out common runtime functions that lack distinctive features [ml/pigaios_create_dataset.py:32-104](). The `BANNED_FUNCTIONS` list includes:

- Stack protection functions (`__stack_chk_fail`)
- Fortified library functions (`__memcpy_chk`, `__sprintf_chk`, etc.)
- Entry points (`main`, `DllMain`, `WinMain`, `wmain`, `pmain`)

These functions are excluded because they appear in nearly all binaries and provide minimal discriminative value [ml/pigaios_create_dataset.py:137-138]().

Sources: [ml/pigaios_create_dataset.py:32-104](), [ml/pigaios_create_dataset.py:136-138]()

## Training Execution

The training process consumes the CSV dataset and fits the multi-classifier ensemble using `pigaios_ml.py` with the `-t` flag. See [Multi-Classifier Architecture](#7.1) for details on the ensemble composition.

### Command-Line Usage

```bash
# Create dataset from source and binary databases
python ml/pigaios_create_dataset.py source.sqlite binary.sqlite dataset.csv

# Train the multi-classifier model
python ml/pigaios_ml.py -multi -t
```

Sources: [ml/pigaios_create_dataset.py:242-254](), [datasets/README.md:76-80]()

### SQL Query for Dataset Generation

The `train_databases()` method executes a cross-join query to compare all function pairs [ml/pigaios_create_dataset.py:196-202]():

```sql
SELECT bin.id bin_id, bin.guessed_name, bin.all_guessed_names,
       src.id src_id,
       src.name src_name, bin.name bin_name,
       src.conditions src_conditions, bin.conditions bin_conditions,
       -- ... (all COMPARE_FIELDS with src/bin prefixes)
  FROM functions bin,
       src.functions src
```

The query attaches the source database with `ATTACH` [ml/pigaios_create_dataset.py:188]() and iterates through all rows, extracting features for each pair.

Sources: [ml/pigaios_create_dataset.py:183-239]()

## Dataset Output Format

The CSV dataset contains the following structure:

| Column Type | Columns | Description |
|-------------|---------|-------------|
| Identifiers | `name1`, `name2` | Source and binary function names (for debugging) |
| Label | `accurate` | 1 for positive matches, 0 for negative matches |
| Name features | `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Binary flags for name matching |
| Heuristic | `heuristic` | Always 0 in dataset creation (reserved for future use) |
| Integer diffs | `{field}_diff` | Absolute differences for: `conditions`, `loops`, `switchs`, `calls`, `externals`, `recursive`, `globals` |
| Integer values | `src_{field}`, `bin_{field}` | Raw counts from source and binary |
| JSON metrics | `{field}_src_total`, `{field}_bin_total`, `{field}_matched`, `{field}_non_matched` | Set comparison metrics for: `constants_json`, `callees_json` |
| Switch equality | `switchs_json` | Boolean indicating exact match of switch structures |

The header row is written only if the CSV file does not already exist [ml/pigaios_create_dataset.py:230-238](), allowing incremental dataset building from multiple database pairs.

Sources: [ml/pigaios_create_dataset.py:215-239]()

## Performance Metrics

The trained multi-classifier achieves the following performance on the reference dataset:

```mermaid
flowchart LR
    subgraph Input["Dataset: 1,019,075 samples"]
        POS["19,075 positives"]
        NEG["1,000,000 negatives"]
    end
    
    subgraph Prediction["Prediction Results"]
        TP["True Positives: 13,813<br/>72.4% of positives"]
        FN["False Negatives: 5,262<br/>27.6% of positives"]
        TN["True Negatives: 999,168<br/>99.9% of negatives"]
        FP["False Positives: 832<br/>0.08% of negatives"]
    end
    
    subgraph Metrics["Performance Metrics"]
        ACC["Overall Accuracy<br/>99.4%"]
        FPR["False Positive Rate<br/>0.08%"]
        FNR["False Negative Rate<br/>27.6%"]
    end
    
    Input --> Prediction
    Prediction --> Metrics
```

**Model Performance on Reference Dataset**

Sources: [datasets/README.md:37-72]()

### Detailed Results

From the December 2018 training run [datasets/README.md:40-70]():

- **Total accuracy**: 99.4% (1,012,981 correct predictions out of 1,019,075 samples)
- **True positives**: 13,813 out of 19,075 actual matches (72.4% recall)
- **False positives**: 832 out of 1,000,000 negatives (0.08% false positive rate)
- **False negatives**: 5,262 (27.6% of positive samples missed)

The model prioritizes minimizing false positives (incorrect matches) over maximizing recall, which is appropriate for a binary analysis tool where false symbol assignments can be misleading. The 0.08% false positive rate means that when the model predicts a match, it is correct 98%+ of the time.

Sources: [datasets/README.md:37-72]()

### Training Time

The training process on the reference dataset requires approximately 15 minutes for data loading and fitting all four sub-classifiers [datasets/README.md:40-69]():

1. Data loading: ~8 seconds
2. Decision Tree fitting: ~30 seconds
3. Bernoulli Naive Bayes fitting: <1 second
4. Gradient Boosting fitting: ~3 minutes
5. Random Forest fitting: ~30 seconds
6. Prediction on test set: ~10 minutes

Sources: [datasets/README.md:40-70]()

## Incremental Dataset Building

The `train_databases()` method supports incremental dataset building by appending to existing CSV files [ml/pigaios_create_dataset.py:230-239]():

```python
write_header = not os.path.exists(dataset)
# ...
with open(dataset, 'ab') as f:  # Append mode
    w = csv.writer(f)
    if write_header:
        f.write(",".join(header) + "\n")
    w.writerows(l)
```

This allows building larger datasets by running the tool multiple times with different source/binary database pairs, accumulating samples in the same CSV file.

Sources: [ml/pigaios_create_dataset.py:230-239]()

---

# Page: Dataset Creation Tool

# Dataset Creation Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)
- [datasets/dataset.csv.bz2](datasets/dataset.csv.bz2)
- [ml/pigaios_create_dataset.py](ml/pigaios_create_dataset.py)

</details>



The Dataset Creation Tool is a Python script that generates training datasets for the machine learning classifier by comparing all function pairs between source and binary databases. It extracts feature vectors from matched and unmatched function pairs to create labeled training data that the ML model uses to learn function similarity patterns.

For information about training the ML model with generated datasets, see [Training Process and Dataset](#7.2). For details on how the trained model is used during matching, see [Model Integration](#7.4).

## Purpose and Functionality

The `pigaios_create_dataset.py` tool generates CSV datasets containing feature vectors extracted from all possible combinations of source and binary functions. The script:

- Connects to both source and binary SQLite databases
- Compares every source function with every binary function
- Extracts numeric features from field comparisons
- Labels each pair as accurate (matching names) or inaccurate
- Outputs a CSV file suitable for training classification models

This exhaustive comparison approach generates millions of training samples that represent both positive matches (functions that truly correspond) and negative matches (unrelated function pairs).

**Sources:** [ml/pigaios_create_dataset.py:1-255]()

## Architecture Overview

The tool is structured around a single main class that orchestrates database queries and feature extraction:

```mermaid
graph TB
    subgraph Input["Input Databases"]
        SRCDB["Source Database<br/>functions table"]
        BINDB["Binary Database<br/>functions table"]
    end
    
    subgraph CoreLogic["CPigaiosTrainer Class"]
        INIT["__init__()<br/>Initialize trainer"]
        TRAIN["train_databases()<br/>Main orchestration"]
        COMPARE["get_compare_functions_data()<br/>Feature extraction"]
    end
    
    subgraph Processing["Feature Extraction"]
        FIELDS["COMPARE_FIELDS<br/>name, conditions, loops,<br/>switches, calls, etc."]
        BANNED["BANNED_FUNCTIONS<br/>Filter common functions"]
        JSONPROC["JSON Field Processing<br/>Analyze sets & differences"]
    end
    
    subgraph Output["Output Generation"]
        HEADER["CSV Header<br/>Feature names"]
        ROWS["CSV Rows<br/>Feature vectors"]
        DATASET["dataset.csv<br/>Training data"]
    end
    
    SRCDB --> TRAIN
    BINDB --> TRAIN
    TRAIN --> COMPARE
    
    FIELDS --> COMPARE
    BANNED --> COMPARE
    COMPARE --> JSONPROC
    
    COMPARE --> ROWS
    ROWS --> HEADER
    HEADER --> DATASET
    
    style CoreLogic fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Processing fill:#f0f0f0,stroke:#333,stroke-width:1px
```

**Diagram: Dataset Creation Tool Architecture**

The `CPigaiosTrainer` class coordinates the entire dataset generation process, using `get_compare_functions_data()` to extract features for each function pair and `train_databases()` to manage the database queries and CSV output.

**Sources:** [ml/pigaios_create_dataset.py:120-240]()

## Feature Extraction Process

The core of dataset generation is the `get_compare_functions_data()` method, which transforms raw function data into a feature vector suitable for machine learning. The method processes each field in `COMPARE_FIELDS` according to its data type:

```mermaid
graph TB
    subgraph InputData["Input: Function Pair Row"]
        ROW["Database row with<br/>src_* and bin_* fields"]
        HEUR["Heuristic type"]
    end
    
    subgraph FieldProcessing["Field-by-Field Processing"]
        NAME["name field:<br/>- accurate flag<br/>- guessed_name match<br/>- name_in_guesses"]
        INTFIELDS["Integer fields:<br/>conditions, loops, switches,<br/>calls, externals, recursive,<br/>globals"]
        JSONFIELDS["JSON fields:<br/>constants_json, switchs_json,<br/>callees_json"]
        
        INTCALC["For each int field:<br/>- src_field value<br/>- bin_field value<br/>- field_diff = abs difference"]
        
        JSONCALC["For each JSON field:<br/>- field_src_total<br/>- field_bin_total<br/>- field_matched<br/>- field_non_matched"]
    end
    
    subgraph OutputVector["Output: Feature Dictionary"]
        DICT["Dictionary with ~30 features"]
        ACCURATE["accurate flag<br/>1 if names match, 0 otherwise"]
    end
    
    ROW --> NAME
    ROW --> INTFIELDS
    ROW --> JSONFIELDS
    
    INTFIELDS --> INTCALC
    JSONFIELDS --> JSONCALC
    
    NAME --> DICT
    INTCALC --> DICT
    JSONCALC --> DICT
    HEUR --> DICT
    
    DICT --> ACCURATE
    
    style FieldProcessing fill:#f0f0f0,stroke:#333,stroke-width:1px
    style OutputVector fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Diagram: Feature Extraction Pipeline**

**Sources:** [ml/pigaios_create_dataset.py:124-181]()

### Field Types and Processing

The tool processes three types of fields, defined in `COMPARE_FIELDS`:

| Field Type | Fields | Processing Logic |
|------------|--------|------------------|
| **Name** | `name` | Special handling: generates `accurate`, `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` flags |
| **Integer** | `conditions`, `loops`, `switchs`, `calls`, `externals`, `recursive`, `globals` | Extracts `src_field`, `bin_field`, and `field_diff` (absolute difference) |
| **JSON** | `constants_json`, `switchs_json`, `callees_json` | Parses JSON arrays, generates `field_src_total`, `field_bin_total`, `field_matched`, `field_non_matched` |

**Sources:** [ml/pigaios_create_dataset.py:28-30](), [ml/pigaios_create_dataset.py:140-176]()

### Name Field Processing

The name field receives special treatment because it determines the ground truth label (`accurate`). The processing logic:

```python
# Simplified from ml/pigaios_create_dataset.py:142-152
func_name = row["bin_name"].strip(".")
ret["accurate"] = int(row["src_name"] == func_name)
ret["guessed_name"] = row["guessed_name"] == row["src_name"]

# Check if source name appears in all guessed names
if row["all_guessed_names"] is not None:
    for guess in json_loads(row["all_guessed_names"]):
        if guess == row["src_name"]:
            ret["function_name_in_guesses"] = 1
        elif guess.find(row["src_name"]) > -1:
            ret["function_name_maybe_in_guesses"] = 1
```

This generates four boolean features related to name matching, which are particularly predictive for the ML model.

**Sources:** [ml/pigaios_create_dataset.py:141-152]()

### JSON Field Processing

JSON fields contain arrays of items (constants, callees, etc.) and are processed using set operations to determine overlap:

```python
# Simplified from ml/pigaios_create_dataset.py:159-174
src_json = json_loads(row["src_%s" % field])
bin_json = json_loads(row["bin_%s" % field])

s1 = set(src_json)
s2 = set(bin_json)
non_matched = len(s2.difference(s1).union(s1.difference(s2)))
matched = len(s1.intersection(s2))

ret["%s_src_total" % field] = len(src_json)
ret["%s_bin_total" % field] = len(bin_json)
ret["%s_matched" % field] = matched
ret["%s_non_matched" % field] = non_matched
```

This transforms each JSON array field into four numeric features capturing the size and overlap of the arrays.

**Sources:** [ml/pigaios_create_dataset.py:159-174]()

## Database Query Strategy

The `train_databases()` method constructs a Cartesian join between source and binary function tables to generate all possible function pairs:

```mermaid
graph LR
    subgraph DatabaseSetup["Database Setup"]
        CONNECT["Connect to binary.sqlite<br/>Set row_factory & text_factory"]
        ATTACH["ATTACH source.sqlite as src"]
    end
    
    subgraph QueryConstruction["SQL Query Construction"]
        PREFIXES["Iterate prefixes:<br/>src, bin"]
        FIELDS["Iterate COMPARE_FIELDS:<br/>Build SELECT list"]
        SQL["SELECT bin.id, src.id, guessed_name,<br/>src.field1, bin.field1, ...<br/>FROM functions bin, src.functions src"]
    end
    
    subgraph RowProcessing["Row Processing"]
        FETCH["Fetch each row"]
        EXTRACT["get_compare_functions_data()<br/>Extract features"]
        FILTER["Filter BANNED_FUNCTIONS"]
        BUFFER["Buffer rows in memory"]
    end
    
    subgraph OutputGeneration["CSV Output"]
        HEADER["Generate header from keys"]
        WRITE["Write CSV with header + rows"]
        APPEND["Append to dataset.csv"]
    end
    
    CONNECT --> ATTACH
    ATTACH --> PREFIXES
    PREFIXES --> FIELDS
    FIELDS --> SQL
    
    SQL --> FETCH
    FETCH --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> BUFFER
    
    BUFFER --> HEADER
    HEADER --> WRITE
    WRITE --> APPEND
    
    style QueryConstruction fill:#e3f2fd,stroke:#333,stroke-width:1px
    style RowProcessing fill:#fff3e0,stroke:#333,stroke-width:1px
```

**Diagram: Database Query and Processing Flow**

The query creates a full Cartesian product between the source and binary function tables, meaning if there are N source functions and M binary functions, the query generates N × M rows. For large codebases, this can produce millions of comparison pairs.

**Sources:** [ml/pigaios_create_dataset.py:183-228]()

### Performance Optimizations

The tool includes several optimizations to handle large datasets:

1. **Row Factory Configuration**: Uses `sqlite3.Row` for dict-like access [ml/pigaios_create_dataset.py:186]()
2. **Isolation Level**: Sets `isolation_level=None` for autocommit mode [ml/pigaios_create_dataset.py:184]()
3. **Batch Processing**: Logs progress every 100,000 rows [ml/pigaios_create_dataset.py:225-228]()
4. **Append Mode**: Opens CSV in append mode (`'ab'`) to allow incremental dataset building [ml/pigaios_create_dataset.py:235]()
5. **Conditional Headers**: Only writes CSV headers if file doesn't exist [ml/pigaios_create_dataset.py:230-233]()

**Sources:** [ml/pigaios_create_dataset.py:184-239]()

## Function Filtering

The tool filters out common system functions that would add noise to the training data:

```mermaid
graph TB
    subgraph BannedFunctions["BANNED_FUNCTIONS List"]
        STACK["Stack protection:<br/>__stack_chk_fail"]
        BUILTIN["GCC builtins:<br/>__builtin___*_chk"]
        ENTRY["Entry points:<br/>main, WinMain, DllMain"]
    end
    
    subgraph FilterLogic["Filter Logic"]
        CHECK["Check if bin_name or<br/>.bin_name in BANNED_FUNCTIONS"]
        SKIP["Return None to skip"]
        PROCESS["Continue processing"]
    end
    
    STACK --> CHECK
    BUILTIN --> CHECK
    ENTRY --> CHECK
    
    CHECK -->|Match| SKIP
    CHECK -->|No match| PROCESS
    
    style BannedFunctions fill:#ffebee,stroke:#333,stroke-width:1px
```

**Diagram: Function Filtering Process**

The `BANNED_FUNCTIONS` list contains 104 function names that are excluded from dataset generation:

- **Stack protection functions**: `__stack_chk_fail` and related functions
- **GCC builtin wrappers**: `__builtin___memcpy_chk`, `__builtin___sprintf_chk`, etc.
- **Standard entry points**: `main`, `WinMain`, `DllMain`, `pmain`, `wmain`

These functions are filtered because they either:
1. Appear in every binary (entry points)
2. Are compiler-generated with standard implementations (builtins)
3. Don't provide useful discriminative features

**Sources:** [ml/pigaios_create_dataset.py:32-104](), [ml/pigaios_create_dataset.py:136-138]()

## Command-Line Usage

The tool is invoked from the command line with three required arguments:

```bash
pigaios_create_dataset.py <source_database> <binary_database> <dataset>
```

**Arguments:**

| Argument | Description | Example |
|----------|-------------|---------|
| `source_database` | Path to source SQLite database exported with `srcbindiff.py` | `zlib_source.sqlite` |
| `binary_database` | Path to binary SQLite database exported with `sourcexp_ida.py` | `zlib_binary.sqlite` |
| `dataset` | Output CSV file path (will be created or appended to) | `dataset.csv` |

**Example Usage:**

```bash
# Generate dataset from a single binary-source pair
python ml/pigaios_create_dataset.py \
    zlib_src.sqlite \
    zlib_bin.sqlite \
    zlib_dataset.csv

# Append multiple binaries to same dataset
python ml/pigaios_create_dataset.py \
    libxml2_src.sqlite \
    libxml2_bin.sqlite \
    combined_dataset.csv

python ml/pigaios_create_dataset.py \
    curl_src.sqlite \
    curl_bin.sqlite \
    combined_dataset.csv
```

The append mode allows building large datasets incrementally from multiple projects, as demonstrated in the included dataset which combines ZLib, Libxml2, Curl, Busybox, GMP, coreutils, and SQLite.

**Sources:** [ml/pigaios_create_dataset.py:242-254](), [datasets/README.md:1-15]()

## Output Format

The generated CSV file contains one row per function pair with approximately 30-40 feature columns. The exact number depends on the fields in `COMPARE_FIELDS` and how many JSON fields are present.

### CSV Structure

```mermaid
graph LR
    subgraph HeaderRow["CSV Header Row"]
        H1["name1"]
        H2["name2"]
        H3["accurate"]
        H4["heuristic"]
        H5["guessed_name"]
        H6["src_conditions"]
        H7["bin_conditions"]
        H8["conditions_diff"]
        HMORE["... more features ..."]
    end
    
    subgraph DataRows["CSV Data Rows"]
        R1["Source function name"]
        R2["Binary function name"]
        R3["1 or 0"]
        R4["0 (always)"]
        R5["true/false"]
        R6["Integer"]
        R7["Integer"]
        R8["Integer"]
        RMORE["... feature values ..."]
    end
    
    H1 --> R1
    H2 --> R2
    H3 --> R3
    H4 --> R4
    H5 --> R5
    H6 --> R6
    H7 --> R7
    H8 --> R8
    HMORE --> RMORE
    
    style HeaderRow fill:#e8f5e9,stroke:#333,stroke-width:1px
    style DataRows fill:#fff3e0,stroke:#333,stroke-width:1px
```

**Diagram: CSV Output Structure**

**Sources:** [ml/pigaios_create_dataset.py:216-239]()

### Key Output Fields

The CSV includes these categories of features:

**Identity Fields:**
- `name1`: Source function name
- `name2`: Binary function name

**Label Field:**
- `accurate`: 1 if names match (positive example), 0 otherwise (negative example)

**Heuristic Field:**
- `heuristic`: Always 0 in dataset generation (used during active matching)

**Name Matching Features:**
- `guessed_name`: Boolean indicating if guessed name matches source name
- `name_in_guesses`: Boolean indicating if source name appears in all guessed names
- `name_maybe_in_guesses`: Boolean for partial name matches

**Numeric Comparison Features** (for each integer field):
- `src_<field>`: Value from source function
- `bin_<field>`: Value from binary function
- `<field>_diff`: Absolute difference

**JSON Comparison Features** (for each JSON field):
- `<field>_src_total`: Number of elements in source array
- `<field>_bin_total`: Number of elements in binary array
- `<field>_matched`: Number of common elements
- `<field>_non_matched`: Number of elements only in one array

**Sources:** [ml/pigaios_create_dataset.py:140-176](), [ml/pigaios_create_dataset.py:230-239]()

## Dataset Balancing Strategy

The tool generates all possible function pairs, resulting in an imbalanced dataset where negative examples vastly outnumber positive examples. The typical workflow involves:

1. **Full Dataset Generation**: Run `pigaios_create_dataset.py` to create complete dataset with all pairs
2. **Export Positives**: Extract all rows where `accurate = 1`
3. **Sample Negatives**: Randomly select a subset of rows where `accurate = 0`
4. **Combine**: Merge the positives and sampled negatives

The included dataset used this SQL-based balancing approach:

```sql
-- Export all positive matches
.headers on
.mode csv
.output dataset.csv
SELECT * FROM matches WHERE accurate = 1;

-- Append 1,000,000 random negative matches
.headers off
SELECT * FROM matches WHERE accurate = 0 ORDER BY random() LIMIT 1000000;
```

This creates a more balanced dataset suitable for training without overwhelming the model with negative examples.

**Sources:** [datasets/README.md:4-15]()

## Integration with Training Pipeline

The dataset creation tool fits into the broader ML training workflow:

```mermaid
graph TB
    subgraph DataPrep["Data Preparation"]
        SRC1["Multiple source DBs<br/>from srcbindiff.py"]
        BIN1["Multiple binary DBs<br/>from sourcexp_ida.py"]
        CREATE["pigaios_create_dataset.py"]
    end
    
    subgraph DatasetProc["Dataset Processing"]
        RAW["Raw dataset.csv<br/>All function pairs"]
        BALANCE["Manual balancing<br/>via SQL queries"]
        FINAL["Balanced dataset.csv<br/>~1M samples"]
    end
    
    subgraph Training["Model Training"]
        TRAIN["pigaios_ml.py -multi -t"]
        CLF["CPigaiosMultiClassifier"]
        MODEL["clf.pkl<br/>Trained model"]
    end
    
    subgraph Inference["Production Use"]
        MATCH["sourceimp_core.py<br/>compare_functions()"]
        PREDICT["ML probability scoring"]
    end
    
    SRC1 --> CREATE
    BIN1 --> CREATE
    CREATE --> RAW
    
    RAW --> BALANCE
    BALANCE --> FINAL
    
    FINAL --> TRAIN
    TRAIN --> CLF
    CLF --> MODEL
    
    MODEL --> MATCH
    MATCH --> PREDICT
    
    style DataPrep fill:#e3f2fd,stroke:#333,stroke-width:2px
    style DatasetProc fill:#fff3e0,stroke:#333,stroke-width:2px
    style Training fill:#e8f5e9,stroke:#333,stroke-width:2px
    style Inference fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**Diagram: Dataset Creation in ML Pipeline Context**

The dataset creation tool is the first step in the offline training pipeline. It generates the raw feature data that is then balanced and used to train the multi-classifier model, which is subsequently deployed in the matching engine.

**Sources:** [datasets/README.md:74-81](), [ml/pigaios_create_dataset.py:1-255]()

## Performance Characteristics

Dataset generation performance depends on database sizes:

| Database Size | Function Pairs | Approximate Time | Memory Usage |
|---------------|----------------|------------------|--------------|
| Small (100 functions each) | 10,000 pairs | Seconds | Low |
| Medium (1,000 functions each) | 1,000,000 pairs | Minutes | Moderate |
| Large (10,000 functions each) | 100,000,000 pairs | Hours | High |

The tool uses buffering and batch processing to handle large datasets, logging progress every 100,000 rows processed. The debug flag `_DEBUG` can be enabled to see detailed match information for accurate pairs.

**Sources:** [ml/pigaios_create_dataset.py:20](), [ml/pigaios_create_dataset.py:225-228]()

## Debugging and Logging

The tool provides logging facilities to track progress and debug feature extraction:

```python
# Enable debug mode (line 20)
_DEBUG = True

# Log messages appear for accurate matches (line 179)
debug("Accurate match %s - %s" % (row["src_name"], row["bin_name"]))

# Progress logging every 100k rows (lines 225-228)
log("Getting training data for %s, %s (%d rows processed)" % 
    (row["src_name"], row["bin_name"], len(l)))
```

The `log()` function prefixes messages with timestamps for tracking long-running operations. Debug messages specifically highlight accurate matches, which are the minority class in the dataset.

**Sources:** [ml/pigaios_create_dataset.py:107-113](), [ml/pigaios_create_dataset.py:179](), [ml/pigaios_create_dataset.py:225-228]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ml/clf.pkl](ml/clf.pkl)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)
- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents how the trained machine learning model is integrated into the core matching pipeline at runtime. The ML model enhances the accuracy of function matching by providing probability scores that supplement heuristic-based scoring.

For information about the ML classifier architecture itself, see [Multi-Classifier Architecture](#7.1). For details on how the training dataset is created, see [Dataset Creation Tool](#7.3).

## Overview

The ML model integration in Pigaios is designed to be:
- **Optional**: The system gracefully degrades if ML libraries are unavailable
- **Lazy-loaded**: The model file is loaded on-demand during the first comparison
- **Non-invasive**: ML scores supplement rather than replace heuristic scores
- **Cached**: The model is loaded once and reused across all function comparisons

The integration point is the `compare_functions` method in `CBinaryToSourceImporter`, which generates feature vectors from function pairs and uses ML predictions to adjust match scores.

## ML Import and Availability Detection

The system detects ML availability at module load time with graceful fallback:

```mermaid
flowchart TD
    IMPORT["Module Import<br/>sourceimp_core.py:44-54"]
    CHECK{"ML libraries<br/>available?"}
    HASNP{"NumPy<br/>available?"}
    HASML{"pigaios_ml<br/>module available?"}
    SUCCESS["has_ml = True<br/>Import CPigaiosClassifier<br/>Import CPigaiosMultiClassifier"]
    FAILURE["has_ml = False<br/>Log warning"]
    
    IMPORT --> HASNP
    HASNP -->|Yes| HASML
    HASNP -->|No| FAILURE
    HASML -->|Yes| SUCCESS
    HASML -->|No| FAILURE
    
    SUCCESS --> RUNTIME["Runtime:<br/>ML features enabled"]
    FAILURE --> RUNTIME2["Runtime:<br/>Heuristics only"]
```

**Sources**: [sourceimp_core.py:44-54]()

The `has_ml` global variable controls whether ML features are enabled throughout the matching process:

| Variable | Type | Purpose |
|----------|------|---------|
| `has_ml` | bool | Global flag indicating ML availability |
| `ml_classifier` | CPigaiosClassifier | Instance attribute for classifier object |
| `ml_model` | object | Instance attribute for loaded model |

**Sources**: [sourceimp_core.py:44-54](), [sourceimp_core.py:184-185]()

## Feature Vector Generation

When ML is available, the `get_compare_functions_data` method extracts features from function pairs to create input vectors for the ML model.

### Feature Extraction Process

```mermaid
flowchart TB
    START["compare_functions<br/>called with src_id, bin_id"]
    CHECK{"has_ml == True?"}
    GETDATA["get_compare_functions_data<br/>sourceimp_core.py:190-264"]
    QUERY1["Query binary function:<br/>ea, guessed_name, all_guessed_names,<br/>COMPARE_FIELDS"]
    QUERY2["Query source function:<br/>COMPARE_FIELDS"]
    
    PROCESS["Process each field:<br/>- Name matching fields<br/>- Integer differences<br/>- JSON set operations<br/>- Heuristic type"]
    
    ORDER["Order features by<br/>ML_FIELDS_ORDER<br/>sourceimp_core.py:77-86"]
    
    VECTOR["Feature vector<br/>(33 numeric values)"]
    
    START --> CHECK
    CHECK -->|Yes| GETDATA
    CHECK -->|No| HEUR["Use heuristics only"]
    GETDATA --> QUERY1
    QUERY1 --> QUERY2
    QUERY2 --> PROCESS
    PROCESS --> ORDER
    ORDER --> VECTOR
```

**Sources**: [sourceimp_core.py:190-264](), [sourceimp_core.py:77-86]()

### Feature Types

The feature vector contains 33 fields defined in `ML_FIELDS_ORDER`:

| Field Category | Fields | Description |
|----------------|--------|-------------|
| Binary attributes | `bin_calls`, `bin_conditions`, `bin_externals`, `bin_globals`, `bin_loops`, `bin_recursive`, `bin_switchs` | Raw counts from binary function |
| Source attributes | `src_calls`, `src_conditions`, `src_externals`, `src_globals`, `src_loops`, `src_recursive`, `src_switchs` | Raw counts from source function |
| Differences | `calls_diff`, `conditions_diff`, `externals_diff`, `globals_diff`, `loops_diff`, `recursive_diff`, `switchs_diff` | Absolute differences between binary and source |
| JSON fields | `constants_json_*`, `callees_json_*` | Set intersection/difference statistics |
| Name matching | `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Boolean indicators for name similarity |
| Switch matching | `switchs_json` | Exact switch structure match |
| Context | `heuristic` | Which heuristic triggered this comparison |

**Sources**: [sourceimp_core.py:77-86](), [sourceimp_core.py:216-253]()

### JSON Field Processing

For fields ending in `_json`, the system computes set operations:

```mermaid
flowchart LR
    SRC["Source JSON:<br/>['func1', 'func2', 'func3']"]
    BIN["Binary JSON:<br/>['func1', 'func2', 'func4']"]
    
    SETS["Convert to sets<br/>and compare"]
    
    MATCHED["Matched: {'func1', 'func2'}<br/>field_matched = 2"]
    NONMATCH["Non-matched: {'func3', 'func4'}<br/>field_non_matched = 2"]
    TOTALS["Totals:<br/>field_src_total = 3<br/>field_bin_total = 3"]
    
    SRC --> SETS
    BIN --> SETS
    SETS --> MATCHED
    SETS --> NONMATCH
    SETS --> TOTALS
```

**Sources**: [sourceimp_core.py:233-251]()

## Model Loading and Prediction

The ML model is loaded lazily on the first function comparison that requires it:

```mermaid
flowchart TD
    COMPARE["compare_functions method<br/>sourceimp_core.py:266"]
    
    CHECKML{"has_ml == True?"}
    GETFEATURES["line = get_compare_functions_data<br/>sourceimp_core.py:281"]
    
    CHECKMODEL{"self.ml_model<br/>is None?"}
    
    LOADCLF["self.ml_classifier = CPigaiosClassifier()<br/>sourceimp_core.py:284"]
    LOADMODEL["self.ml_model = self.ml_classifier.load_model()<br/>sourceimp_core.py:285"]
    
    LOADFILE["joblib.load('ml/clf.pkl')<br/>pigaios_ml.py:220-223"]
    
    CONVERT["Convert features to float array<br/>sourceimp_core.py:287"]
    PREDICT["ml = ml_model.predict_proba<br/>sourceimp_core.py:288"]
    
    USECACHED["Use cached<br/>self.ml_model"]
    
    COMPARE --> CHECKML
    CHECKML -->|Yes| GETFEATURES
    CHECKML -->|No| NOML["ml = 0.0"]
    GETFEATURES --> CHECKMODEL
    CHECKMODEL -->|Yes| LOADCLF
    CHECKMODEL -->|No| USECACHED
    LOADCLF --> LOADMODEL
    LOADMODEL --> LOADFILE
    LOADFILE --> CONVERT
    USECACHED --> CONVERT
    CONVERT --> PREDICT
```

**Sources**: [sourceimp_core.py:279-288](), [ml/pigaios_ml.py:220-223]()

The model file location is hardcoded relative to the `pigaios_ml.py` module:

```python
# From ml/pigaios_ml.py:220-223
dirname = os.path.dirname(os.path.realpath(__file__))
filename = os.path.join(dirname, "clf.pkl")
return joblib.load(filename)
```

**Sources**: [ml/pigaios_ml.py:220-223]()

## Score Adjustment with ML

After obtaining the ML probability, the system adjusts the heuristic-based score using different weighting strategies:

### ML Heuristic Weights

The system uses separate weight multipliers for ML-enhanced scoring defined in `ML_HEURISTICS`:

| Heuristic | Standard Weight | ML Weight | Ratio |
|-----------|----------------|-----------|-------|
| `ATTRIBUTES_MATCHING` | 1.0 | 1.0 | 1.0x |
| `SAME_RARE_CONSTANT` | 1.0 | 2.0 | 2.0x |
| `SAME_SOURCE_FILE` | 1.0 | 2.0 | 2.0x |
| `SAME_GUESSED_FUNCTION` | 1.0 | 2.0 | 2.0x |
| `NEARBY_FUNCTION` | 0.8 | 4.0 | 5.0x |
| `CALLGRAPH_MATCH` | 0.7 | 9.0 | 12.9x |
| `SPECIFIC_CALLEE_SEARCH` | 0.7 | 5.0 | 7.1x |

**Sources**: [sourceimp_core.py:98-116]()

### Score Adjustment Logic

```mermaid
flowchart TD
    BASESCORE["Base score calculated from<br/>field comparisons and heuristics"]
    
    MLPROB["ML probability (ml)<br/>from predict_proba"]
    
    COMPARE{"ml > score?"}
    
    CHECKLOW{"score <<br/>min_display_level?"}
    
    ADDWEIGHTED["score += ml / ML_HEURISTICS[heuristic]<br/>sourceimp_core.py:472"]
    
    ADDSMALL["score += 0.3<br/>sourceimp_core.py:474"]
    
    FINAL["Final adjusted score"]
    
    BASESCORE --> COMPARE
    MLPROB --> COMPARE
    
    COMPARE -->|Yes| CHECKLOW
    COMPARE -->|No| FINAL
    
    CHECKLOW -->|Yes| ADDWEIGHTED
    CHECKLOW -->|No| ADDSMALL
    
    ADDWEIGHTED --> FINAL
    ADDSMALL --> FINAL
```

**Sources**: [sourceimp_core.py:471-474]()

The adjustment strategy:
1. If ML probability is higher than the heuristic score AND the score is below minimum display level, add a heavily weighted ML contribution
2. If ML probability is higher but score is already decent, add a smaller boost (0.3)
3. The ML contribution is divided by the heuristic's ML weight to normalize across different heuristic types

**Sources**: [sourceimp_core.py:471-474]()

## Integration in Matching Pipeline

The ML integration occurs within the core matching algorithm:

```mermaid
flowchart TB
    subgraph INIT["Initialization"]
        START["CBinaryToSourceImporter.__init__<br/>sourceimp_core.py:158"]
        ATTRS["self.ml_classifier = None<br/>self.ml_model = None<br/>sourceimp_core.py:184-185"]
    end
    
    subgraph STAGE1["Stage 1: Initial Matches"]
        ATTR["find_initial_rows<br/>Attributes matching"]
        RARE["Same rare constant"]
        GUESS["Same guessed function"]
        FILE["Same source file"]
    end
    
    subgraph STAGE2["Stage 2: Callgraph Expansion"]
        NEARBY["find_nearby_functions"]
        CALLGRAPH["find_one_callgraph_match"]
    end
    
    subgraph COMPARE["Function Comparison (All Stages)"]
        CFUNC["compare_functions<br/>sourceimp_core.py:266"]
        
        MLGEN{"has_ml?"}
        FEATURE["Generate ML features<br/>get_compare_functions_data"]
        MLPRED["ML predict_proba"]
        
        HEUR["Calculate heuristic score<br/>from field comparisons"]
        
        ADJUST["Adjust score with ML<br/>if ml > score"]
        
        QR["Add quick_ratio bonus<br/>if decompiler available"]
        
        RESULT["Return (score, reasons, ml, qr)"]
    end
    
    START --> ATTRS
    ATTRS --> STAGE1
    
    STAGE1 --> COMPARE
    STAGE2 --> COMPARE
    
    CFUNC --> MLGEN
    MLGEN -->|Yes| FEATURE
    MLGEN -->|No| HEUR
    FEATURE --> MLPRED
    MLPRED --> HEUR
    HEUR --> ADJUST
    ADJUST --> QR
    QR --> RESULT
```

**Sources**: [sourceimp_core.py:158-185](), [sourceimp_core.py:266-484]()

## ML Probability Return Values

The ML probability is returned alongside the heuristic score and made available to callers:

```python
# From compare_functions return signature
# sourceimp_core.py:482-484
ret = score, reasons, ml, qr
self.compare_ratios[idx] = ret
return ret
```

**Sources**: [sourceimp_core.py:482-484]()

This tuple is used in:
- `add_match` calls throughout the matching pipeline
- Final match storage in `best_matches` dictionary
- Display in the interactive chooser UI
- Conflict resolution in `choose_best_matches`

**Sources**: [sourceimp_core.py:626-637](), [sourceimp_core.py:879-920]()

## Performance Considerations

### Caching Strategy

The system caches both the ML model and comparison results:

| Cache | Attribute | Purpose |
|-------|-----------|---------|
| Model cache | `self.ml_model` | Avoid reloading pickle file on every comparison |
| Classifier cache | `self.ml_classifier` | Reuse classifier instance |
| Comparison cache | `self.compare_ratios[idx]` | Skip recomputation for same function pairs |

**Sources**: [sourceimp_core.py:184-185](), [sourceimp_core.py:179](), [sourceimp_core.py:269-273]()

### Lazy Loading Benefits

The lazy loading approach provides several benefits:
1. Faster startup when ML isn't needed
2. Reduced memory footprint for non-ML workflows
3. Graceful degradation if model file is missing
4. Lower import overhead for command-line tools

**Sources**: [sourceimp_core.py:283-285]()

## Error Handling

The ML integration includes error handling at multiple levels:

```mermaid
flowchart TD
    IMPORT["Import Phase<br/>sourceimp_core.py:44-54"]
    
    TRYIMPORT{"Try import<br/>NumPy, pigaios_ml"}
    
    IMPORTFAIL["ImportError caught<br/>has_ml = False<br/>Log error message"]
    
    RUNTIME["Runtime Phase<br/>compare_functions"]
    
    CHECKHASML{"has_ml<br/>== True?"}
    
    SKIPML["Skip ML processing<br/>ml = 0.0"]
    
    GETDATA["get_compare_functions_data"]
    
    CHECKNONE{"line is None?"}
    
    SKIPML2["Skip ML prediction<br/>continue with ml = 0.0"]
    
    PREDICT["ML predict_proba"]
    
    IMPORT --> TRYIMPORT
    TRYIMPORT -->|Success| RUNTIME
    TRYIMPORT -->|Exception| IMPORTFAIL
    IMPORTFAIL --> RUNTIME
    
    RUNTIME --> CHECKHASML
    CHECKHASML -->|No| SKIPML
    CHECKHASML -->|Yes| GETDATA
    
    GETDATA --> CHECKNONE
    CHECKNONE -->|Yes| SKIPML2
    CHECKNONE -->|No| PREDICT
```

**Sources**: [sourceimp_core.py:44-54](), [sourceimp_core.py:279-288]()

The `get_compare_functions_data` method returns `None` if either the binary or source row is not found, preventing ML prediction on incomplete data:

**Sources**: [sourceimp_core.py:213-214]()

## Example Integration Flow

Here's a complete example of how ML integrates into a single function comparison:

```mermaid
sequenceDiagram
    participant FM as find_initial_rows
    participant CF as compare_functions
    participant GD as get_compare_functions_data
    participant ML as ml_model
    participant AM as add_match
    
    FM->>CF: compare_functions(src_id=123, bin_id=456, ATTRIBUTES_MATCHING)
    
    CF->>CF: Check compare_ratios cache
    Note over CF: Cache miss
    
    CF->>GD: get_compare_functions_data(123, 456, 0)
    GD->>GD: Query binary function (id=456)
    GD->>GD: Query source function (id=123)
    GD->>GD: Process name fields
    GD->>GD: Process integer fields
    GD->>GD: Process JSON fields
    GD->>GD: Order by ML_FIELDS_ORDER
    GD-->>CF: [0.0, 5.0, 3.0, ..., 1.0] (33 values)
    
    CF->>CF: Check if ml_model loaded
    Note over CF: ml_model is None
    
    CF->>CF: ml_classifier = CPigaiosClassifier()
    CF->>ML: load_model()
    ML-->>CF: Loaded model from clf.pkl
    
    CF->>ML: predict_proba(feature_vector)
    ML-->>CF: 0.87
    
    CF->>CF: Calculate heuristic score
    Note over CF: score = 0.65
    
    CF->>CF: Adjust score with ML
    Note over CF: ml > score, add weighted ML
    Note over CF: score = 0.65 + (0.87 / 1.0) = 1.0 (capped)
    
    CF-->>FM: (1.0, ["reasons"], 0.87, 0.0)
    
    FM->>AM: add_match(123, 0x401000, "func_name", ...)
```

**Sources**: [sourceimp_core.py:266-484](), [sourceimp_core.py:190-264](), [sourceimp_core.py:626-637]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_ida.py](sourceimp_ida.py)

</details>



This document covers how Pigaios integrates with IDA Pro to enable interactive matching and symbol import. IDA Pro integration consists of two plugins that bookend the Pigaios workflow: an export plugin that extracts features from binaries, and an import plugin that presents matches and allows selective symbol import.

For details on the binary feature extraction process, see [Binary Analysis with IDA Pro](#5). This page focuses on the overall integration architecture and the import workflow. Specific subsystems are covered in:
- [Import Plugin Overview](#8.1) - Plugin architecture and matching workflow
- [Interactive User Interface](#8.2) - The chooser interface and user commands
- [Decompiler Integration](#8.3) - Hex-Rays decompiler usage
- [Customization Hooks](#8.4) - Project-specific customization system

## IDA Integration Components

Pigaios provides two IDA Python plugins that integrate with IDA Pro's plugin architecture:

| Component | File | Purpose |
|-----------|------|---------|
| Export Plugin | `sourcexp_ida.py` | Extracts features from the binary being analyzed in IDA and creates a SQLite database |
| Import Plugin | `sourceimp_ida.py` | Loads source databases, performs matching, and imports symbols back into IDA |

Both plugins leverage IDA's Python API (`idaapi`, `idc`, `idautils`) to interact with the IDA database and optionally the Hex-Rays decompiler for enhanced analysis.

```mermaid
graph LR
    subgraph "IDA Pro Environment"
        IDB["IDA Database<br/>.idb/.i64"]
        IDAAPI["IDA Python API"]
        HEXRAYS["Hex-Rays Decompiler<br/>(Optional)"]
    end
    
    subgraph "Pigaios Plugins"
        EXPORT["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
        IMPORT["sourceimp_ida.py<br/>CIDABinaryToSourceImporter"]
    end
    
    subgraph "Databases"
        BINDB["Binary SQLite DB<br/>project-src.sqlite"]
        SRCDB["Source SQLite DB<br/>zlib.sqlite"]
    end
    
    IDB --> IDAAPI
    IDAAPI --> EXPORT
    IDAAPI --> IMPORT
    HEXRAYS -.-> IMPORT
    
    EXPORT --> BINDB
    SRCDB --> IMPORT
    BINDB --> IMPORT
    
    IMPORT --> IDAAPI
    IDAAPI --> IDB
```

**Sources:** [sourceimp_ida.py:1-68](), [sourcexp_ida.py:1-100](), Diagram 6 from high-level architecture

## Two-Plugin Architecture

### Export Plugin: Feature Extraction

The export plugin (`sourcexp_ida.py`) extracts features from the binary currently loaded in IDA. It is automatically invoked by the import plugin when needed, but can also be run standalone.

**Key class:** `CBinaryToSourceExporter` defined in [sourcexp_ida.py]()

The export plugin:
1. Iterates through all functions in the IDA database
2. Extracts features: conditions, loops, switches, callgraph relationships
3. Attempts to guess function names from string references
4. Stores debug information about source files if available
5. Saves all data to a SQLite database named `<idb_name>-src.sqlite`

### Import Plugin: Matching and Symbol Import

The import plugin (`sourceimp_ida.py`) performs the matching process and provides an interactive interface for reviewing and importing results.

**Key class:** `CIDABinaryToSourceImporter` extending `CBinaryToSourceImporter` defined in [sourceimp_ida.py:420-616]()

The import plugin:
1. Opens or creates a binary features database (automatically running export if needed)
2. Attaches the user-selected source database
3. Performs the three-stage matching algorithm
4. Presents results in an interactive chooser
5. Imports selected symbols, types, and definitions into IDA

**Sources:** [sourceimp_ida.py:420-500](), [sourcexp_ida.py:1-50](), Diagram 6 from high-level architecture

## Complete Workflow

The following diagram shows the complete workflow from IDA's perspective:

```mermaid
flowchart TB
    START["User runs sourceimp_ida.py in IDA"]
    
    DIALOG["CSrcDiffDialog<br/>Configuration Dialog"]
    
    BINCHECK{"Binary DB exists<br/>and up to date?"}
    
    EXPORT["Auto-run Export:<br/>CBinaryToSourceExporter"]
    
    BINDB["Binary Database<br/>project-src.sqlite"]
    
    ATTACH["Attach source database:<br/>db.execute('attach ... as src')"]
    
    MATCH["Run Matching Pipeline:<br/>find_initial_rows()<br/>find_callgraph_matches()<br/>choose_best_matches()"]
    
    RESULTS{"Matches found?"}
    
    CHOOSER["CDiffChooser<br/>Interactive Results View"]
    
    ACTIONS["User Actions:<br/>- View source code<br/>- Diff pseudo-code<br/>- Show match reasons<br/>- Import symbols"]
    
    IMPORT["Import to IDA:<br/>MakeName()<br/>SetType()<br/>ParseTypes()"]
    
    DONE["Complete"]
    
    START --> DIALOG
    DIALOG --> BINCHECK
    
    BINCHECK -->|No| EXPORT
    BINCHECK -->|Yes| ATTACH
    EXPORT --> BINDB
    BINDB --> ATTACH
    
    ATTACH --> MATCH
    
    MATCH --> RESULTS
    
    RESULTS -->|Yes| CHOOSER
    RESULTS -->|No| DONE
    
    CHOOSER --> ACTIONS
    ACTIONS --> IMPORT
    IMPORT --> DONE
```

**Sources:** [sourceimp_ida.py:618-650](), [sourceimp_ida.py:421-500](), [sourceimp_ida.py:572-596](), Diagram 2 from high-level architecture

## Key Classes

### CSrcDiffDialog

Configuration dialog presented to the user when launching the import plugin.

**Location:** [sourceimp_ida.py:99-121]()

**Configuration options:**
- `iFileOpen`: Path to source SQLite database to match against
- `iIndentCommand`: Command for indenting source code in diffs (e.g., `indent -kr`)
- `iMinLevel`: Minimum ratio for a match to be considered valid (0.0 = auto-calculate)
- `iMinDisplayLevel`: Minimum ratio for displaying a match in results
- `rUseDecompiler`: Whether to use Hex-Rays decompiler for enhanced matching
- `iProjectSpecificRules`: Optional Python script for project-specific hooks

```mermaid
classDiagram
    class CSrcDiffDialog {
        +Form.FileInput iFileOpen
        +Form.FileInput iProjectSpecificRules
        +Form.StringInput iIndentCommand
        +Form.StringInput iMinLevel
        +Form.StringInput iMinDisplayLevel
        +Form.ChkGroupControl rUseDecompiler
        +__init__()
    }
    
    class CIDABinaryToSourceImporter {
        +str db_filename
        +str src_db
        +bool use_decompiler
        +dict pseudo
        +hooks PigaiosHooks
        +__init__(project_script)
        +load_hooks()
        +open_or_create_database(force)
        +decompile(ea)
        +decompile_and_get(ea)
        +import_src(src_db)
        +import_items(import_items, import_definitions)
    }
    
    class CDiffChooser {
        +CIDABinaryToSourceImporter importer
        +list items
        +list selected_items
        +int cmd_diff_c
        +int cmd_show_reasons
        +int cmd_show_source
        +int cmd_import_all
        +int cmd_import_selected
        +__init__(differ, title, matches, importer_obj)
        +show()
        +OnCommand(n, cmd_id)
        +OnGetLineAttr(n)
    }
    
    class CHtmlViewer {
        +str text
        +browser QTextBrowser
        +PopulateForm()
        +Show(text, title)
    }
    
    CSrcDiffDialog ..> CIDABinaryToSourceImporter : configures
    CIDABinaryToSourceImporter --> CDiffChooser : creates
    CDiffChooser --> CHtmlViewer : creates for diffs
```

**Sources:** [sourceimp_ida.py:99-121](), [sourceimp_ida.py:420-424](), [sourceimp_ida.py:262-417](), [sourceimp_ida.py:123-145]()

### CIDABinaryToSourceImporter

Main importer class that extends `CBinaryToSourceImporter` from `sourceimp_core.py` with IDA-specific functionality.

**Location:** [sourceimp_ida.py:420-616]()

**Key methods:**

| Method | Purpose |
|--------|---------|
| `load_hooks()` | Loads project-specific customization hooks from Python script |
| `open_or_create_database(force)` | Opens or auto-creates the binary features database |
| `different_versions()` | Checks if binary DB version matches current Pigaios version |
| `decompile(ea)` | Decompiles a function at address `ea` using Hex-Rays |
| `decompile_and_get(ea)` | Decompiles and returns the function prototype |
| `import_src(src_db)` | Main entry point: attaches source DB and runs matching |
| `import_items(import_items, import_definitions)` | Applies selected matches to IDA database |

The class maintains:
- `self.pseudo`: Dictionary mapping addresses to decompiled pseudo-code lines
- `self.hooks`: Optional `PigaiosHooks` instance for customization
- `self.use_decompiler`: Flag indicating whether to use decompiler for matching

**Sources:** [sourceimp_ida.py:420-616]()

### CDiffChooser

Interactive chooser that displays match results and provides commands for user interaction.

**Location:** [sourceimp_ida.py:262-418]()

**Display columns:**
- Line number
- Source function ID
- Source function name
- Binary address
- Binary function name
- Match ratio (heuristic score)
- ML score (if ML model available)
- Average of heuristic and ML scores
- Quick ratio from decompiler comparison

**Available commands (registered via `AddCommand`):**
- `cmd_diff_c`: Display side-by-side diff of pseudo-code vs source
- `cmd_show_reasons`: Show detailed reasons for the match
- `cmd_show_source`: Display original source code with syntax highlighting
- `cmd_import_all`: Import all matched functions and definitions
- `cmd_import_selected`: Import only selected functions

**Color coding:** The chooser uses color gradients based on match confidence, with additional highlighting for functions where the binary name doesn't contain the source name (indicating a likely unnamed function).

**Sources:** [sourceimp_ida.py:262-418]()

## Database Version Management

The import plugin automatically manages database versions to ensure compatibility:

```mermaid
flowchart TD
    START["open_or_create_database()"]
    
    EXISTS{"Binary DB<br/>exists?"}
    
    VCHECK["different_versions():<br/>Query version table"]
    
    VERSIONOK{"Version matches<br/>VERSION_VALUE?"}
    
    STATUSOK{"Status = 'done'?"}
    
    ASK["Ask user:<br/>'Re-create database?'"]
    
    EXPORT["Run CBinaryToSourceExporter<br/>to create new DB"]
    
    DONE["Continue with<br/>existing DB"]
    
    START --> EXISTS
    EXISTS -->|No| EXPORT
    EXISTS -->|Yes| VCHECK
    
    VCHECK --> VERSIONOK
    VERSIONOK -->|No| ASK
    VERSIONOK -->|Yes| STATUSOK
    
    STATUSOK -->|No| ASK
    STATUSOK -->|Yes| DONE
    
    ASK -->|Yes| EXPORT
    ASK -->|No| DONE
    
    EXPORT --> DONE
```

The version check compares the `VERSION_VALUE` constant from [sourcexp_ida.py:58]() against the value stored in the database's `version` table. If they differ or if the export status is not "done", the user is prompted to re-create the database.

**Sources:** [sourceimp_ida.py:461-500](), [sourcexp_ida.py:58]()

## Symbol Import Process

When the user chooses to import symbols, the `import_items()` method applies changes to the IDA database:

```mermaid
flowchart LR
    subgraph "Input Data"
        ITEMS["import_items list:<br/>[src_id, src_name, bin_ea]"]
        DEFS["definitions table:<br/>structs, enums, typedefs"]
    end
    
    subgraph "Import Process"
        CHECKDEFS{"import_definitions<br/>= True?"}
        
        PARSEDEFS["ParseTypes():<br/>Import all definitions"]
        
        LOOP["For each function"]
        
        CHECKNAME{"is_ida_func(bin_name)?"}
        
        RENAME["MakeName(bin_ea, src_name)"]
        
        GETPROTO["Get prototype from<br/>src.functions table"]
        
        SETTYPE["SetType(bin_ea, prototype)"]
    end
    
    subgraph "IDA Database Changes"
        NAMES["Function names updated"]
        TYPES["Function prototypes set"]
        STRUCTS["Structures defined"]
        ENUMS["Enumerations defined"]
    end
    
    ITEMS --> LOOP
    DEFS --> CHECKDEFS
    
    CHECKDEFS -->|Yes| PARSEDEFS
    CHECKDEFS -->|No| LOOP
    PARSEDEFS --> LOOP
    
    LOOP --> CHECKNAME
    CHECKNAME -->|Yes| RENAME
    CHECKNAME -->|No| SETTYPE
    
    RENAME --> GETPROTO
    GETPROTO --> SETTYPE
    
    SETTYPE --> NAMES
    SETTYPE --> TYPES
    PARSEDEFS --> STRUCTS
    PARSEDEFS --> ENUMS
```

**Key IDA API functions used:**
- `MakeName(ea, name)`: Renames a function at the given address [sourceimp_ida.py:612]()
- `SetType(ea, type_str)`: Applies a function prototype [sourceimp_ida.py:615]()
- `ParseTypes(type_decl)`: Parses and imports type definitions (structs, enums, typedefs) [sourceimp_ida.py:606]()

The `is_ida_func()` helper checks if a binary function name is IDA-generated (starts with `sub_`, `j_`, `unknown`, or `nullsub_`), in which case it should be renamed. [sourceimp_ida.py:85-89]()

**Sources:** [sourceimp_ida.py:598-616](), [sourceimp_ida.py:85-89]()

## Decompiler Integration Points

The import plugin integrates with Hex-Rays at multiple points:

### 1. Match Enhancement During Comparison

When `use_decompiler` is enabled, the plugin decompiles functions to compute a "quick ratio" similarity score between pseudo-code and source code. This is handled in the `decompile()` method.

**Location:** [sourceimp_ida.py:535-567]()

### 2. Interactive Pseudo-Code Diffing

The `cmd_diff_c` command allows users to view a side-by-side HTML diff between decompiled pseudo-code and source code using the `CHtmlDiff` class.

**Location:** [sourceimp_ida.py:388-417]()

```mermaid
sequenceDiagram
    participant User
    participant CDiffChooser
    participant Decompiler as "Hex-Rays Decompiler"
    participant CHtmlDiff
    participant CHtmlViewer
    
    User->>CDiffChooser: Select function, click "Diff pseudo-code"
    CDiffChooser->>CDiffChooser: Get src_id from item
    CDiffChooser->>CDiffChooser: Query source from src.functions
    CDiffChooser->>Decompiler: decompile_and_get(ea)
    Decompiler-->>CDiffChooser: Return prototype + pseudo lines
    CDiffChooser->>CDiffChooser: indent_source() on both
    CDiffChooser->>CHtmlDiff: make_file(pseudo, source)
    CHtmlDiff-->>CDiffChooser: HTML diff content
    CDiffChooser->>CHtmlViewer: Show(html, title)
    CHtmlViewer-->>User: Display diff in Qt widget
```

**Sources:** [sourceimp_ida.py:388-417](), [sourceimp_ida.py:502-533](), [sourceimp_ida.py:147-259]()

## Configuration Persistence

The plugin uses IDA's registry API to persist configuration across sessions:

```python
# Reading saved indent command
indent_cmd = reg_read_string("PIGAIOS", "indent-cmd", "indent -kr -ci2 -cli2 -i2 -l80 -nut")

# Writing user's choice
reg_write_string("PIGAIOS", x.iIndentCommand.value, "indent-cmd")
```

**Location:** [sourceimp_ida.py:625](), [sourceimp_ida.py:636]()

This allows the indent command and other preferences to be remembered between IDA sessions.

**Sources:** [sourceimp_ida.py:618-650]()

## Error Handling and User Feedback

The plugin provides extensive user feedback through IDA's UI:

| Function | Purpose |
|----------|---------|
| `show_wait_box(msg)` | Display progress message during long operations |
| `replace_wait_box(msg)` | Update wait box message |
| `hide_wait_box()` | Close wait box |
| `info(msg)` | Display informational dialog |
| `Warning(msg)` | Display warning dialog |
| `ask_yn(default, msg)` | Ask yes/no question |

The custom `log()` function combines IDA's wait box updates with timestamped messages:

```python
def log(msg_raw):
  msg("[%s] %s\n" % (time.asctime(), msg_raw))
  replace_wait_box(msg_raw)
```

**Location:** [sourceimp_ida.py:65-67]()

This provides both console output and GUI feedback during the matching process.

**Sources:** [sourceimp_ida.py:39-42](), [sourceimp_ida.py:65-67](), [sourceimp_ida.py:426](), [sourceimp_ida.py:631]()

---

# Page: Import Plugin Overview

# Import Plugin Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sourceimp_core.py](sourceimp_core.py)
- [sourceimp_ida.py](sourceimp_ida.py)

</details>



This page documents the `sourceimp_ida.py` plugin, which provides the IDA Pro user interface for importing source code symbols into a binary database. The plugin presents an interactive chooser that displays matched functions and allows users to view match details, compare pseudo-code with source code, and selectively import symbols.

For information about the underlying matching algorithms, see [Core Matching Algorithm](#6.1). For details on binary feature extraction, see [Binary Export Plugin](#5.1). For documentation on the interactive UI components, see [Interactive User Interface](#8.2).

## Plugin Architecture

The import plugin extends the core matching engine with IDA-specific functionality. The main class `CIDABinaryToSourceImporter` inherits from `CBinaryToSourceImporter` and adds decompiler integration, database management, and user interface components.

```mermaid
graph TB
    subgraph "IDA Plugin Layer"
        MAIN[main function<br/>sourceimp_ida.py:618]
        DIALOG[CSrcDiffDialog<br/>Configuration Form<br/>sourceimp_ida.py:99]
        IMPORTER[CIDABinaryToSourceImporter<br/>sourceimp_ida.py:420]
        CHOOSER[CDiffChooser<br/>Results Display<br/>sourceimp_ida.py:262]
        HTMLVIEW[CHtmlViewer<br/>sourceimp_ida.py:123]
        HTMLDIFF[CHtmlDiff<br/>sourceimp_ida.py:147]
    end
    
    subgraph "Core Engine Layer"
        CORE[CBinaryToSourceImporter<br/>sourceimp_core.py:157]
        COMPARE[compare_functions<br/>sourceimp_core.py:266]
        INITIAL[find_initial_rows<br/>sourceimp_core.py:493]
        CALLGRAPH[find_callgraph_matches<br/>sourceimp_core.py:839]
    end
    
    subgraph "IDA Pro APIs"
        HEXRAYS[Hex-Rays Decompiler]
        IDAAPI[IDA API<br/>MakeName, SetType, ParseTypes]
    end
    
    subgraph "Data Storage"
        BINDB[(Binary DB<br/>*.idb-src.sqlite)]
        SRCDB[(Source DB<br/>*.sqlite)]
    end
    
    MAIN --> DIALOG
    DIALOG --> IMPORTER
    IMPORTER --> CORE
    IMPORTER --> BINDB
    IMPORTER --> SRCDB
    CORE --> COMPARE
    CORE --> INITIAL
    CORE --> CALLGRAPH
    IMPORTER --> CHOOSER
    CHOOSER --> HTMLVIEW
    CHOOSER --> HTMLDIFF
    IMPORTER --> HEXRAYS
    IMPORTER --> IDAAPI
```

**Sources:** [sourceimp_ida.py:1-668](), [sourceimp_core.py:157-928]()

## Plugin Entry Point and Configuration

The plugin execution begins with the `main()` function, which displays a configuration dialog and initializes the import process.

### Configuration Dialog

The `CSrcDiffDialog` class provides a form for configuring the import process:

| Field | Type | Purpose |
|-------|------|---------|
| Database | FileInput | Path to exported source code SQLite database |
| Indent command | StringInput | Command for formatting source/pseudo-code (e.g., `indent -kr`) |
| Calculations ratio | StringInput | Minimum score threshold for internal calculations (0 = auto) |
| Display ratio | StringInput | Minimum score threshold for displaying results (0 = auto) |
| Use decompiler | Checkbox | Enable Hex-Rays decompiler for enhanced matching |
| Python script | FileInput | Optional project-specific hooks script |

```mermaid
graph LR
    USER[User] --> DIALOG[CSrcDiffDialog<br/>Form Display]
    DIALOG --> VALIDATE{User clicks<br/>OK?}
    VALIDATE -->|No| END[Exit]
    VALIDATE -->|Yes| CREATE[Create CIDABinaryToSourceImporter]
    CREATE --> CONFIG[Configure Parameters<br/>min_level, use_decompiler]
    CONFIG --> IMPORT[Call import_src]
```

**Sources:** [sourceimp_ida.py:99-120](), [sourceimp_ida.py:618-649]()

## Database Initialization Workflow

The `CIDABinaryToSourceImporter` class manages database creation and attachment. If the binary database does not exist or is outdated, it automatically exports the current IDA database.

```mermaid
graph TB
    INIT[CIDABinaryToSourceImporter<br/>__init__]
    CHECK[open_or_create_database<br/>sourceimp_ida.py:488]
    EXISTS{Binary DB<br/>exists?}
    VERSION{Version<br/>matches?}
    EXPORT[CBinaryToSourceExporter<br/>Export current IDB]
    ATTACH[Attach source DB<br/>ATTACH 'src.sqlite' as src]
    MATCH[Begin matching process]
    
    INIT --> CHECK
    CHECK --> EXISTS
    EXISTS -->|No| EXPORT
    EXISTS -->|Yes| VERSION
    VERSION -->|No| EXPORT
    VERSION -->|Yes| ATTACH
    EXPORT --> ATTACH
    ATTACH --> MATCH
```

The binary database is stored as `<idb_name>-src.sqlite` and contains the exported features from the current IDA database. The source database is attached with the alias `src`, allowing SQL queries to join tables across both databases.

**Sources:** [sourceimp_ida.py:420-500](), [sourceimp_ida.py:461-486]()

## Matching Process Integration

The `CIDABinaryToSourceImporter.import_src()` method orchestrates the complete matching workflow by calling methods inherited from the core engine:

```mermaid
sequenceDiagram
    participant USER as User
    participant IMP as CIDABinaryToSourceImporter
    participant CORE as CBinaryToSourceImporter
    participant DB as SQLite Databases
    
    USER->>IMP: import_src(src_db)
    IMP->>IMP: load_hooks()
    IMP->>DB: ATTACH 'src.sqlite' as src
    IMP->>CORE: find_initial_rows()
    CORE->>DB: Query seed matches
    DB-->>CORE: Initial match rows
    CORE->>CORE: compare_functions() for each
    IMP->>CORE: find_callgraph_matches()
    CORE->>CORE: Iterative expansion
    IMP->>CORE: choose_best_matches(is_final=True)
    CORE-->>IMP: best_matches dictionary
    IMP->>IMP: Create CDiffChooser
    IMP->>USER: Display results
```

**Sources:** [sourceimp_ida.py:572-596](), [sourceimp_core.py:493-624](), [sourceimp_core.py:839-877]()

## Decompiler Integration

The plugin integrates with the Hex-Rays decompiler to enhance matching accuracy and provide pseudo-code comparison. Two key methods handle decompilation:

### Decompilation for Matching

The `decompile()` method retrieves pseudo-code for use in the matching algorithm's `compare_functions()`:

```mermaid
graph TB
    COMPARE[compare_functions<br/>requests pseudo-code]
    DECOMPILE[decompile ea<br/>sourceimp_ida.py:535]
    CACHE{EA in<br/>pseudo cache?}
    HEXRAYS[Call Hex-Rays API<br/>decompile function]
    EXTRACT[Extract pseudo-code lines<br/>Remove comments]
    STORE[Store in self.pseudo]
    RETURN[Return joined lines]
    
    COMPARE --> DECOMPILE
    DECOMPILE --> CACHE
    CACHE -->|Yes| RETURN
    CACHE -->|No| HEXRAYS
    HEXRAYS --> EXTRACT
    EXTRACT --> STORE
    STORE --> RETURN
```

The decompiled pseudo-code is compared against source code using `quick_ratio()` from the difflib module, contributing to the overall match score.

### Decompilation for Display

The `decompile_and_get()` method retrieves pseudo-code for user display, returning only the function prototype while storing the body in `self.pseudo`:

**Sources:** [sourceimp_ida.py:502-567](), [sourceimp_core.py:463-478]()

## Project-Specific Hooks

The plugin supports customization through project-specific Python scripts that implement the hooks interface:

```mermaid
graph TB
    CONFIG[User specifies<br/>project script]
    LOAD[load_hooks<br/>sourceimp_ida.py:433]
    IMPORT[imp.load_source<br/>'pigaios_hooks']
    CHECK{HOOKS dict<br/>exists?}
    CLASS{PigaiosHooks<br/>class exists?}
    INSTANTIATE[Create hooks instance<br/>self.hooks = hook_class]
    PASS[Pass to exporter/importer]
    
    CONFIG --> LOAD
    LOAD --> IMPORT
    IMPORT --> CHECK
    CHECK -->|No| ERROR[Log error]
    CHECK -->|Yes| CLASS
    CLASS -->|No| ERROR
    CLASS -->|Yes| INSTANTIATE
    INSTANTIATE --> PASS
```

The hooks object is passed to `CBinaryToSourceExporter` during database creation and can customize export behavior. See [Customization Hooks](#8.4) for detailed hook interface documentation.

**Sources:** [sourceimp_ida.py:433-459](), [sourceimp_ida.py:494-500]()

## Symbol Import Functionality

The `import_items()` method applies matched symbols back to the IDA database:

```mermaid
graph TB
    START[import_items<br/>sourceimp_ida.py:598]
    DEFS{import_definitions<br/>= True?}
    PARSEDEFS[Parse type definitions<br/>ParseTypes for each row]
    ITERATE[Iterate import_items list]
    CHECK{Is IDA<br/>function name?}
    RENAME[MakeName src_name]
    PROTO[Get prototype from source]
    SETTYPE[SetType prototype]
    
    START --> DEFS
    DEFS -->|Yes| PARSEDEFS
    DEFS -->|No| ITERATE
    PARSEDEFS --> ITERATE
    ITERATE --> CHECK
    CHECK -->|Yes| RENAME
    CHECK -->|No| ITERATE
    RENAME --> PROTO
    PROTO --> SETTYPE
    SETTYPE --> ITERATE
```

### Import Process Details

1. **Type Definitions** (if `import_definitions=True`):
   - Query `definitions` table for struct/union/enum/typedef definitions
   - Call `ParseTypes()` for each definition to add to IDA's type system

2. **Function Symbols**:
   - Check if current name is IDA-generated (starts with `sub_`, `j_`, etc.)
   - If yes, rename using `MakeName(ea, src_name)`
   - Retrieve function prototype from source database
   - Apply prototype using `SetType(ea, prototype)`

**Sources:** [sourceimp_ida.py:598-616](), [sourceimp_ida.py:370-387]()

## UI Command Handlers

The `CDiffChooser.OnCommand()` method implements various commands available in the interactive chooser. The command system is described in detail in [Interactive User Interface](#8.2), but the implementation shows how each command integrates with the importer:

| Command | ID Variable | Implementation |
|---------|-------------|----------------|
| Show match reasons | `cmd_show_reasons` | Display reasons list in info dialog |
| Show source code | `cmd_show_source` | Query source from DB, highlight with Pygments, display in `CHtmlViewer` |
| Import all functions | `cmd_import_all` | Confirm, then call `import_items()` with all items |
| Import selected | `cmd_import_selected` | Confirm, then call `import_items()` with selected items |
| Diff pseudo-code | `cmd_diff_c` | Decompile binary function, retrieve source, create HTML diff |

**Sources:** [sourceimp_ida.py:347-417](), [sourceimp_ida.py:262-290]()

## Version Management

The plugin checks database version compatibility to ensure the binary database schema matches the current plugin version:

```mermaid
graph TB
    CHECK[different_versions<br/>sourceimp_ida.py:461]
    QUERY[SELECT value, status<br/>FROM version]
    COMPARE{version =<br/>VERSION_VALUE?}
    STATUS{status =<br/>'done'?}
    ASK[Ask user to<br/>re-create DB]
    RECREATE[Return True]
    OK[Return False]
    
    CHECK --> QUERY
    QUERY --> COMPARE
    COMPARE -->|No| ASK
    COMPARE -->|Yes| STATUS
    ASK --> RECREATE
    STATUS -->|No| RECREATE
    STATUS -->|Yes| OK
```

If the database version is outdated or the export status is not "done", the plugin prompts the user to re-create the database or proceeds with the outdated version at the user's discretion.

**Sources:** [sourceimp_ida.py:461-486](), [sourcexp_ida.py:58-59]()

## Utility Functions

The plugin includes several utility functions for formatting and validation:

- **`indent_source(src)`** [sourceimp_ida.py:70-82](): Formats source code using an external indenter (e.g., GNU indent) via subprocess
- **`is_ida_func(bin_name)`** [sourceimp_ida.py:85-89](): Checks if a function name is IDA-generated
- **`get_decompiler_plugin()`** [sourceimp_ida.py:92-96](): Retrieves decompiler plugin name from environment variable (defaults to "hexrays")
- **`log(msg_raw)`** [sourceimp_ida.py:65-67](): Logs messages with timestamp and updates wait box

**Sources:** [sourceimp_ida.py:65-96]()

---

# Page: Interactive User Interface

# Interactive User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sourceimp_ida.py](sourceimp_ida.py)

</details>



This document describes the interactive user interface components of the Pigaios IDA Pro import plugin. The interface allows users to view, filter, and selectively import function matches discovered by the matching engine. For information about the overall import plugin architecture and matching process, see [Import Plugin Overview](#8.1). For details on decompiler-enhanced features, see [Decompiler Integration](#8.3).

## Purpose and Components

The interactive interface is implemented through several classes in [sourceimp_ida.py]() that present matching results to users and enable inspection and import of discovered matches. The main components are:

- **`CDiffChooser`**: The primary interactive results table displaying matched functions
- **`CHtmlViewer`**: A Qt-based HTML viewer for displaying formatted source code and diffs
- **`CHtmlDiff`**: A custom HTML diff generator optimized for IDA's Qt widget limitations
- **`CSrcDiffDialog`**: The initial configuration dialog for selecting source databases and options

**Sources:** [sourceimp_ida.py:99-121](), [sourceimp_ida.py:123-144](), [sourceimp_ida.py:147-259](), [sourceimp_ida.py:262-418]()

## Main Results Display: CDiffChooser

### Architecture and Initialization

The `CDiffChooser` class extends IDA's `Choose` class to display matching results in an interactive table. The chooser is instantiated after the matching process completes and is populated with match data.

```mermaid
graph TB
    subgraph "Match Discovery Phase"
        IMP["CIDABinaryToSourceImporter"]
        MATCH["find_initial_rows()<br/>find_callgraph_matches()"]
        BEST["best_matches dict"]
    end
    
    subgraph "UI Instantiation"
        CREATE["CDiffChooser constructor"]
        ITEMS["Build items list<br/>from best_matches"]
        SORT["Sort by match score"]
    end
    
    subgraph "Display"
        SHOW["show() method"]
        ADDCMD["AddCommand()<br/>Register actions"]
        TABLE["Interactive table<br/>with color coding"]
    end
    
    IMP --> MATCH
    MATCH --> BEST
    BEST --> CREATE
    CREATE --> ITEMS
    ITEMS --> SORT
    SORT --> SHOW
    SHOW --> ADDCMD
    ADDCMD --> TABLE
    
    style CREATE fill:#f9f9f9
    style TABLE fill:#f9f9f9
```

**Diagram: CDiffChooser Initialization Flow**

The constructor receives the `best_matches` dictionary from the importer and transforms it into display items:

[sourceimp_ida.py:279-288]()

**Sources:** [sourceimp_ida.py:262-289]()

### Table Columns and Data Structure

The chooser displays the following columns for each match:

| Column | Width | Description |
|--------|-------|-------------|
| Line | 4 | Sequential line number |
| Id | 4 | Source function ID from database |
| Source Function | 20 | Function name from source code |
| Local Address | 14 | Binary function address (hex) |
| Local Name | 14 | Current function name in IDA |
| Ratio | 4 | Heuristic match score (0-1) |
| ML | 4 | Machine learning probability score |
| AVG | 4 | Average of Ratio and ML scores |
| SR | 4 | String ratio from quick decompiler comparison |
| Heuristic | 25 | Name of matching heuristic used |

In debug mode (`_DEBUG = True`), two additional columns are displayed:
- **FP?**: False positive indicator
- **Reasons**: Detailed match reasoning

**Sources:** [sourceimp_ida.py:266-287]()

### Color-Coded Visual Indicators

The interface uses color coding to visually indicate match quality and name consistency. The `OnGetLineAttr` method implements two types of highlighting:

```mermaid
graph LR
    subgraph "Name Consistency Check"
        BIN["Binary name"]
        SRC["Source name"]
        COMP["Strip prefixes<br/>Check containment"]
        ORANGE["LITTLE_ORANGE<br/>0x026AFD"]
    end
    
    subgraph "Score-Based Gradient"
        SCORE["max(Ratio, AVG)"]
        RGB["Calculate RGB<br/>Green increases with score<br/>Red/Blue decrease"]
        COLOR["Dynamic color"]
    end
    
    BIN --> COMP
    SRC --> COMP
    COMP -->|"Name mismatch"| ORANGE
    COMP -->|"Name matches"| SCORE
    SCORE --> RGB
    RGB --> COLOR
    
    style ORANGE fill:#f9f9f9
    style COLOR fill:#f9f9f9
```

**Diagram: Color Coding Logic**

The scoring gradient formula [sourceimp_ida.py:316-320]():
- **Red component**: `164 * (1 - ratio)` (high for poor matches)
- **Green component**: `128 * ratio` (high for good matches)  
- **Blue component**: `255 * (1 - ratio)` (high for poor matches)

This creates a visual spectrum where high-quality matches appear greener and low-quality matches appear more reddish-blue.

**Sources:** [sourceimp_ida.py:308-321](), [sourceimp_ida.py:62]()

## Interactive Commands

### Command Registration

The chooser registers several commands when displayed, with availability depending on decompiler presence:

```mermaid
graph TB
    SHOW["show() method"]
    DECOMP{"Decompiler<br/>available?"}
    
    SHOW --> DECOMP
    
    DECOMP -->|"Yes"| CMD1["cmd_diff_c<br/>Diff pseudo-code"]
    DECOMP -->|"Always"| CMD2["cmd_show_reasons<br/>Show match reasons"]
    DECOMP -->|"Always"| CMD3["cmd_show_source<br/>Show source code"]
    DECOMP -->|"Always"| CMD4["cmd_import_all<br/>Import all functions"]
    DECOMP -->|"Always"| CMD5["cmd_import_selected<br/>Import selected functions"]
    
    style CMD1 fill:#f9f9f9
    style CMD2 fill:#f9f9f9
    style CMD3 fill:#f9f9f9
    style CMD4 fill:#f9f9f9
    style CMD5 fill:#f9f9f9
```

**Diagram: Command Registration Based on Decompiler Availability**

**Sources:** [sourceimp_ida.py:291-306]()

### Command Implementations

#### Show Match Reasons

Displays the detailed reasoning behind a match. The reasons are stored as the last element in each item row and are displayed in an IDA info dialog.

[sourceimp_ida.py:348-352]()

#### Show Source Code

Retrieves and displays the original source code of the matched function using syntax highlighting:

```mermaid
flowchart LR
    SELECT["User selects<br/>table row"]
    GETID["Extract src_id<br/>from item[1]"]
    QUERY["SQL: SELECT source<br/>FROM src.functions"]
    HIGHLIGHT["Pygments highlight<br/>CppLexer + HtmlFormatter"]
    VIEWER["CHtmlViewer.Show()"]
    
    SELECT --> GETID
    GETID --> QUERY
    QUERY --> HIGHLIGHT
    HIGHLIGHT --> VIEWER
    
    style VIEWER fill:#f9f9f9
```

**Diagram: Show Source Code Workflow**

The implementation [sourceimp_ida.py:353-369]():
1. Extracts the source function ID from the selected item
2. Queries the attached source database for the function's source code
3. Uses Pygments to apply C++ syntax highlighting with HTML formatting
4. Displays the result in a `CHtmlViewer` window

**Sources:** [sourceimp_ida.py:353-369]()

#### Import Functions

Two import commands are available:

**Import All Functions** [sourceimp_ida.py:370-377]():
- Prompts for confirmation before importing all displayed matches
- Automatically imports all struct, union, enum, and typedef definitions
- Calls `importer.import_items()` with the complete items list

**Import Selected Functions** [sourceimp_ida.py:378-387]():
- Imports only user-selected rows from the table
- Asks separately whether to import type definitions
- Supports single or multiple selections

The import process [sourceimp_ida.py:598-616]():
1. If definitions import is enabled, parses all type definitions using IDA's `ParseTypes()`
2. For each function:
   - Checks if the binary name is IDA-generated (e.g., `sub_*`)
   - If so, applies the source name using `MakeName()`
   - Retrieves and applies the function prototype using `SetType()`

**Sources:** [sourceimp_ida.py:370-387](), [sourceimp_ida.py:598-616]()

#### Diff Pseudo-Code

When a decompiler is available, users can view a side-by-side diff of the decompiled binary code and original source code:

```mermaid
flowchart TB
    USER["User selects<br/>Diff pseudo-code"]
    SRCQ["Query source code<br/>from src.functions"]
    DECOMP["decompile_and_get(ea)<br/>Get binary pseudo-code"]
    INDENT1["indent_source()<br/>Format source"]
    INDENT2["indent_source()<br/>Format pseudo-code"]
    DIFF["CHtmlDiff.make_file()<br/>Generate HTML diff"]
    SHOW["CHtmlViewer.Show()"]
    
    USER --> SRCQ
    USER --> DECOMP
    SRCQ --> INDENT1
    DECOMP --> INDENT2
    INDENT1 --> DIFF
    INDENT2 --> DIFF
    DIFF --> SHOW
    
    style DIFF fill:#f9f9f9
    style SHOW fill:#f9f9f9
```

**Diagram: Pseudo-Code Diff Workflow**

The implementation [sourceimp_ida.py:388-417]():
1. Retrieves source code from the database
2. Decompiles the binary function using `decompile_and_get()`
3. Formats both using the configured `indent` command
4. Generates an HTML diff using `CHtmlDiff`
5. Displays in an `CHtmlViewer` window

**Sources:** [sourceimp_ida.py:388-417]()

## HTML Viewing Components

### CHtmlViewer

The `CHtmlViewer` class is a PyQt5-based plugin form that displays HTML content in IDA. It provides a read-only browser widget for viewing formatted source code and diffs.

Key features [sourceimp_ida.py:123-144]():
- Uses `QtWidgets.QTextBrowser` for HTML rendering
- Disables line wrapping for code display
- Fixed-width font (weight 12)
- Read-only mode

**Sources:** [sourceimp_ida.py:123-144]()

### CHtmlDiff: Custom Diff Generator

The `CHtmlDiff` class provides a specialized HTML diff implementation optimized for IDA's Qt widget limitations. Unlike Python's standard `difflib.HtmlDiff`, it enforces column width constraints and simplifies CSS usage.

```mermaid
graph TB
    subgraph "Input Processing"
        LHS["Left source<br/>lines"]
        RHS["Right source<br/>lines"]
        MDIFF["difflib._mdiff()<br/>Character-level diff"]
    end
    
    subgraph "Formatting"
        SPACE["_stop_wasting_space()<br/>Remove excess spacing"]
        TRUNC["_trunc()<br/>Truncate at max_col=120"]
        ENTITIES["Replace HTML entities<br/>spaces to &amp;nbsp;"]
    end
    
    subgraph "HTML Generation"
        ROWS["Build table rows"]
        SPANS["Insert diff spans<br/>add/sub/chg classes"]
        TEMPLATE["Apply HTML template<br/>with CSS"]
    end
    
    LHS --> MDIFF
    RHS --> MDIFF
    MDIFF --> SPACE
    SPACE --> TRUNC
    TRUNC --> ENTITIES
    ENTITIES --> ROWS
    ROWS --> SPANS
    SPANS --> TEMPLATE
    
    style TEMPLATE fill:#f9f9f9
```

**Diagram: CHtmlDiff Processing Pipeline**

#### CSS Styling

The class defines a fixed-width table layout with color-coded diff regions [sourceimp_ida.py:167-191]():

```
table.diff_tab:
  - font-family: Courier, monospace
  - table-layout: fixed
  - width: 100%

Diff classes:
  - .diff_add: background #aaffaa (light green)
  - .diff_chg: background #ffff77 (yellow)
  - .diff_sub: background #ffaaaa (light red)
  - .diff_lineno: background #e0e0e0 (gray)
```

#### Space Optimization

The `_stop_wasting_space()` method [sourceimp_ida.py:227-235]() removes excessive spacing in disassembly output where instructions and operands are separated by many spaces. It detects patterns like `\t[.\w]+ {8}` and reduces the gap to 4 spaces.

#### Column Truncation

The `_trunc()` method [sourceimp_ida.py:237-259]() truncates lines at 120 characters while accounting for diff markup characters (`\x00`, `\x01`) that shouldn't count toward the visible length. This ensures the diff remains readable within IDA's UI constraints.

**Sources:** [sourceimp_ida.py:147-259]()

## User Interaction Workflow

### Selection and Navigation

The chooser supports single and multiple row selection:

```mermaid
flowchart LR
    SELECT["OnSelectLine(n)<br/>User clicks row"]
    INC["Increment selcount"]
    EA["Extract address<br/>from row[3]"]
    CHECK{"isEnabled(ea)"}
    JUMP["jumpto(ea)<br/>Navigate in IDA"]
    
    SELECT --> INC
    INC --> EA
    EA --> CHECK
    CHECK -->|"Valid"| JUMP
    
    CHANGE["OnSelectionChange()<br/>Selection modified"]
    STORE["Store selected_items<br/>list of indices"]
    
    CHANGE --> STORE
    
    style JUMP fill:#f9f9f9
```

**Diagram: Selection and Navigation Handlers**

When a single row is selected [sourceimp_ida.py:337-342]():
- The selection counter increments
- The binary function address is extracted
- If the address is valid, IDA navigates to that function

When the selection changes [sourceimp_ida.py:344-345]():
- The `selected_items` list is updated with all selected indices
- This list is used by the "Import selected functions" command

**Sources:** [sourceimp_ida.py:337-345]()

### Source Code Indentation

The interface supports configurable source code formatting through the `indent_source()` function [sourceimp_ida.py:70-82](). This function:

1. Uses a user-specified indent command (default: `indent -kr -ci2 -cli2 -i2 -l80 -nut`)
2. Pipes source code through the command via subprocess
3. Escapes HTML entities in the output
4. Falls back to simple escaping if the indent command fails

The indent command is:
- Configured in the initial `CSrcDiffDialog` [sourceimp_ida.py:106]()
- Stored in IDA's registry using `reg_write_string()` [sourceimp_ida.py:636]()
- Retrieved on subsequent runs using `reg_read_string()` [sourceimp_ida.py:625]()

**Sources:** [sourceimp_ida.py:70-82](), [sourceimp_ida.py:625-639]()

## Configuration Dialog

### CSrcDiffDialog Structure

Before displaying matches, users configure the import process through the `CSrcDiffDialog` form [sourceimp_ida.py:99-121]():

**Form Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| Database | FileInput | Path to source SQLite database |
| Indent command | StringInput | Command for formatting source code |
| Calculations ratio | StringInput | Minimum ratio for accepting matches |
| Display ratio | StringInput | Minimum ratio for displaying matches |
| Use decompiler | Checkbox | Enable Hex-Rays decompiler integration |
| Python script | FileInput | Optional project-specific hooks script |

The dialog uses IDA's `Form` API with field definitions and their widget types specified in the `args` dictionary.

**Sources:** [sourceimp_ida.py:99-121]()

### Main Entry Point

The `main()` function [sourceimp_ida.py:618-649]() orchestrates the complete user workflow:

```mermaid
flowchart TB
    START["main() entry"]
    DIALOG["CSrcDiffDialog<br/>Show configuration"]
    VALIDATE{"User clicked OK?"}
    
    WAIT["show_wait_box()<br/>Finding matches..."]
    IMPORT["CIDABinaryToSourceImporter<br/>Initialize"]
    CONFIG["Set min_level<br/>Set use_decompiler"]
    MATCH["import_src(database)<br/>Run matching"]
    HIDE["hide_wait_box()"]
    
    START --> DIALOG
    DIALOG --> VALIDATE
    VALIDATE -->|"No"| RETURN["Return"]
    VALIDATE -->|"Yes"| WAIT
    WAIT --> IMPORT
    IMPORT --> CONFIG
    CONFIG --> MATCH
    MATCH --> HIDE
    
    style MATCH fill:#f9f9f9
```

**Diagram: Main Entry Point Workflow**

The function:
1. Creates and displays the configuration dialog
2. Initializes default values from IDA's registry
3. If the user confirms, creates a `CIDABinaryToSourceImporter` instance
4. Configures minimum match thresholds and decompiler usage
5. Calls `import_src()` which performs matching and displays the `CDiffChooser`

**Sources:** [sourceimp_ida.py:618-649]()

## Debug Mode Features

When `_DEBUG` is set to `True` [sourceimp_ida.py:61](), the interface provides additional debugging capabilities:

1. **Extended Columns**: Adds "FP?" (false positive indicator) and "Reasons" columns to the chooser [sourceimp_ida.py:267-269]()
2. **Dubious Matches**: Displays a second chooser window with `dubious_matches` [sourceimp_ida.py:591-593]()
3. **False Positive Detection**: Uses `seems_false_positive()` to flag potentially incorrect matches [sourceimp_ida.py:284-286]()

This mode is intended for development and quality assurance purposes.

**Sources:** [sourceimp_ida.py:61](), [sourceimp_ida.py:267-269](), [sourceimp_ida.py:284-286](), [sourceimp_ida.py:591-593]()

---

# Page: Decompiler Integration

# Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sourceimp_core.py](sourceimp_core.py)
- [sourceimp_ida.py](sourceimp_ida.py)

</details>



The decompiler integration subsystem enhances matching accuracy by comparing decompiled pseudo-code from binary functions with original source code. This optional feature uses IDA Pro's Hex-Rays decompiler (or compatible decompilers) to generate pseudo-code representations of binary functions, which are then compared against source code using similarity metrics.

For information about the overall matching algorithm, see [6. Matching Engine](#6). For details about the IDA Pro plugin architecture, see [8.1. Import Plugin Overview](#8.1).

## Overview

The decompiler integration operates at two levels within Pigaios:

1. **Matching Enhancement**: During the matching process, decompiled pseudo-code is compared with source code to calculate a quick ratio (QR) score that augments the primary matching heuristics
2. **Interactive Diffing**: Users can view side-by-side diffs of pseudo-code and source code through the interactive chooser interface

The decompiler is **optional** and can be enabled or disabled via the user interface. When disabled, matching relies solely on structural features extracted from binaries and source code.

```mermaid
graph TB
    subgraph "Core Matching Flow"
        COMPARE["compare_functions()<br/>sourceimp_core.py:266"]
        STRUCT["Structural Feature<br/>Comparison"]
        ML["ML Probability<br/>Scoring"]
    end
    
    subgraph "Optional Decompiler Path"
        DECOMP["decompile(ea)<br/>Method"]
        HEXRAYS["Hex-Rays<br/>Decompiler API"]
        PSEUDO["Pseudo-code<br/>Text"]
        QR["quick_ratio()<br/>sourceimp_core.py:119"]
    end
    
    subgraph "Input Data"
        BIN_EA["Binary Function<br/>EA Address"]
        SRC_CODE["Source Code<br/>from DB"]
    end
    
    COMPARE --> STRUCT
    COMPARE --> ML
    
    BIN_EA --> DECOMP
    DECOMP --> HEXRAYS
    HEXRAYS --> PSEUDO
    PSEUDO --> QR
    SRC_CODE --> QR
    
    QR --> SCORE["Final Score<br/>Adjustment"]
    STRUCT --> SCORE
    ML --> SCORE
    
    COMPARE -.->|if use_decompiler| DECOMP
```

**Sources**: [sourceimp_core.py:266-484](), [sourceimp_ida.py:535-567]()

## Configuration and Initialization

### Decompiler Plugin Selection

The system supports different decompiler plugins through the `DIAPHORA_DECOMPILER_PLUGIN` environment variable. The default is `hexrays`, but alternative decompilers can be specified.

```mermaid
graph LR
    ENV["DIAPHORA_DECOMPILER_PLUGIN<br/>Environment Variable"]
    GET["get_decompiler_plugin()<br/>sourceimp_ida.py:92"]
    DEFAULT["Default: 'hexrays'"]
    INIT["init_hexrays_plugin()"]
    LOAD["load_plugin()"]
    
    ENV --> GET
    GET --> DEFAULT
    DEFAULT --> INIT
    GET --> LOAD
```

**Sources**: [sourceimp_ida.py:92-96]()

### User Configuration

The `CSrcDiffDialog` form allows users to enable or disable decompiler usage during the import process:

| Configuration Field | Type | Purpose |
|---------------------|------|---------|
| `rUseDecompiler` | Checkbox | Enable/disable decompiler for heuristic comparisons |
| Effect | Boolean flag | Stored in `CIDABinaryToSourceImporter.use_decompiler` |

The checkbox is labeled: *"Use the decompiler if available for heuristical comparisons (slow)"*

**Sources**: [sourceimp_ida.py:109](), [sourceimp_ida.py:646]()

## Decompiler Method Architecture

### Base Method in Core

The `CBinaryToSourceImporter` class defines a base `decompile()` method that returns `None` by default:

```mermaid
classDiagram
    class CBinaryToSourceImporter {
        +decompile(ea) None
        +compare_functions(src_id, bin_id, heuristic)
        +pseudo dict
        +use_decompiler bool
    }
    
    class CIDABinaryToSourceImporter {
        +decompile(ea) str
        +decompile_and_get(ea) str
        +use_decompiler bool
    }
    
    CBinaryToSourceImporter <|-- CIDABinaryToSourceImporter
    
    note for CBinaryToSourceImporter "Base class returns None\nsourceimp_core.py:187-188"
    note for CIDABinaryToSourceImporter "IDA-specific implementation\nsourceimp_ida.py:535-567"
```

**Sources**: [sourceimp_core.py:187-188](), [sourceimp_ida.py:420-567]()

### IDA Implementation

The `CIDABinaryToSourceImporter.decompile()` method implements the actual decompilation logic:

```mermaid
flowchart TD
    START["decompile(ea)"]
    CHECK_FLAG{"use_decompiler<br/>enabled?"}
    CHECK_CACHE{"ea in<br/>self.pseudo?"}
    RETURN_CACHED["Return cached<br/>pseudo-code"]
    
    INIT_PLUGIN["init_hexrays_plugin()"]
    CHECK_FUNC{"get_func(ea)<br/>valid?"}
    DECOMPILE["decompile(f)<br/>IDA API"]
    CHECK_RESULT{"cfunc<br/>not None?"}
    
    EXTRACT["Extract pseudocode<br/>cfunc.get_pseudocode()"]
    PARSE["Parse lines<br/>tag_remove()"]
    CACHE["Store in<br/>self.pseudo[ea]"]
    RETURN["Return joined<br/>pseudo-code"]
    
    FAIL["Return False"]
    
    START --> CHECK_FLAG
    CHECK_FLAG -->|No| FAIL
    CHECK_FLAG -->|Yes| CHECK_CACHE
    CHECK_CACHE -->|Yes| RETURN_CACHED
    CHECK_CACHE -->|No| INIT_PLUGIN
    
    INIT_PLUGIN --> CHECK_FUNC
    CHECK_FUNC -->|No| FAIL
    CHECK_FUNC -->|Yes| DECOMPILE
    DECOMPILE --> CHECK_RESULT
    CHECK_RESULT -->|No| FAIL
    CHECK_RESULT -->|Yes| EXTRACT
    
    EXTRACT --> PARSE
    PARSE --> CACHE
    CACHE --> RETURN
```

**Sources**: [sourceimp_ida.py:535-567]()

### Pseudo-code Extraction Details

The method performs these steps:

1. **Cache Check**: Returns cached pseudo-code if already decompiled for this address
2. **Plugin Initialization**: Ensures Hex-Rays plugin is loaded
3. **Function Validation**: Verifies a valid function exists at the given address
4. **Decompilation**: Calls IDA's `decompile()` API
5. **Pseudo-code Parsing**: Extracts lines using `cfunc.get_pseudocode()`
6. **Tag Removal**: Strips IDA color tags using `tag_remove()`
7. **Comment Filtering**: Skips lines starting with `//`
8. **Caching**: Stores result in `self.pseudo[ea]` dictionary

**Sources**: [sourceimp_ida.py:535-567]()

## Integration in Matching Process

The decompiler is invoked within the `compare_functions()` method to calculate a quick ratio score:

```mermaid
sequenceDiagram
    participant CF as compare_functions()
    participant Features as Feature Comparison
    participant Decompile as decompile(ea)
    participant QR as quick_ratio()
    participant Score as Score Calculation
    
    CF->>Features: Compare structural features
    Features-->>CF: base_score, reasons
    
    CF->>Decompile: decompile(bin_ea)
    Note over Decompile: Only if decompiler enabled
    
    alt Decompilation succeeds
        Decompile-->>CF: pseudo_code
        CF->>QR: quick_ratio(pseudo_code, source_code)
        QR-->>CF: qr_ratio (0.0-1.0)
    else Decompilation fails
        Decompile-->>CF: None or False
        Note over CF: qr_ratio = 0.0
    end
    
    CF->>Score: Adjust score with qr_ratio
    Note over Score: if ea in self.pseudo<br/>and len >= 4:<br/>score += qr
    
    Score-->>CF: final_score, reasons, ml, qr
```

**Sources**: [sourceimp_core.py:463-479]()

### Quick Ratio Calculation

The `quick_ratio()` function uses Python's `difflib.SequenceMatcher` to compute similarity:

```python
# Conceptual representation of sourceimp_core.py:119-127
def quick_ratio(buf1, buf2):
    if buf1 is None or buf2 is None:
        return 0
    s = difflib.SequenceMatcher(None, buf1, buf2)
    return s.ratio()  # Returns 0.0 to 1.0
```

The ratio represents the similarity between two text buffers:
- `1.0`: Identical texts
- `0.0`: Completely different texts
- `0.5-0.9`: Partially similar with structural overlap

**Sources**: [sourceimp_core.py:119-127]()

### Score Adjustment Logic

The quick ratio is added to the match score under specific conditions:

```mermaid
flowchart TD
    START["Quick Ratio<br/>Calculated"]
    CHECK_PSEUDO{"ea in self.pseudo<br/>AND<br/>len >= 4?"}
    ADD_REASON["reasons.append()<br/>'Source codes similarity ratio'"]
    ADD_SCORE["score += qr"]
    CLAMP["score = min(score, 1.0)"]
    END["Return final score"]
    
    SKIP["Skip QR adjustment"]
    
    START --> CHECK_PSEUDO
    CHECK_PSEUDO -->|Yes| ADD_REASON
    CHECK_PSEUDO -->|No| SKIP
    ADD_REASON --> ADD_SCORE
    ADD_SCORE --> CLAMP
    CLAMP --> END
    SKIP --> END
```

The condition `len(self.pseudo[ea]) >= 4` ensures that only functions with sufficient pseudo-code (at least 4 lines) receive the QR bonus, avoiding false positives from trivial functions.

**Sources**: [sourceimp_core.py:476-479]()

## Interactive Pseudo-code Diffing

### Diff Command Registration

The `CDiffChooser` class registers a diff command when the decompiler is available:

```mermaid
graph TB
    SHOW["CDiffChooser.show()"]
    INIT["init_hexrays_plugin()"]
    CHECK{"Plugin<br/>available?"}
    LOAD["load_plugin(decompiler_plugin)"]
    REGISTER["self.cmd_diff_c =<br/>AddCommand('Diff pseudo-code')"]
    SKIP["No diff command"]
    
    SHOW --> INIT
    INIT --> CHECK
    CHECK -->|No| LOAD
    LOAD --> CHECK
    CHECK -->|Yes| REGISTER
    CHECK -->|Failed| SKIP
```

**Sources**: [sourceimp_ida.py:296-301]()

### Diff Command Execution

When the user selects "Diff pseudo-code" from the chooser, the following sequence executes:

```mermaid
sequenceDiagram
    participant User
    participant Chooser as CDiffChooser
    participant Importer as CIDABinaryToSourceImporter
    participant DB as SQLite Database
    participant Decomp as decompile_and_get()
    participant Indent as indent_source()
    participant HTMLDiff as CHtmlDiff
    participant Viewer as CHtmlViewer
    
    User->>Chooser: Right-click -> Diff pseudo-code
    Chooser->>Chooser: OnCommand(n, cmd_diff_c)
    
    Chooser->>DB: SELECT source FROM src.functions
    DB-->>Chooser: source_code
    
    Chooser->>Decomp: decompile_and_get(bin_ea)
    Decomp-->>Chooser: prototype + pseudo_lines
    
    Chooser->>Indent: indent_source(source_code)
    Indent-->>Chooser: formatted_source
    
    Chooser->>Indent: indent_source(pseudo_code)
    Indent-->>Chooser: formatted_pseudo
    
    Chooser->>HTMLDiff: make_file(pseudo, source)
    HTMLDiff-->>Chooser: html_diff
    
    Chooser->>Viewer: Show(html_diff, title)
    Viewer-->>User: Display side-by-side diff
```

**Sources**: [sourceimp_ida.py:388-417]()

### decompile_and_get() Method

This method is specifically designed for interactive diffing and returns the function prototype separately from the pseudo-code body:

| Step | Action | Return Value |
|------|--------|--------------|
| 1 | Initialize Hex-Rays plugin | `False` if unavailable |
| 2 | Get function at address | `False` if not a function |
| 3 | Decompile function | `False` if decompilation fails |
| 4 | Extract pseudo-code lines | Lines stored in `self.pseudo[ea]` |
| 5 | Identify first line (prototype) | First non-comment line |
| 6 | Store remaining lines | Body lines in `self.pseudo[ea]` |
| 7 | Return | Prototype string |

The separation of prototype from body allows the diff view to properly align function signatures.

**Sources**: [sourceimp_ida.py:502-533]()

## HTML Diff Rendering

### CHtmlDiff Class

The `CHtmlDiff` class generates side-by-side HTML diffs suitable for display in Qt's `QTextBrowser` widget:

```mermaid
classDiagram
    class CHtmlDiff {
        +_html_template str
        +_style str
        +_row_template str
        +_rexp_too_much_space regex
        +make_file(lhs, rhs) str
        -_stop_wasting_space(s) str
        -_trunc(s, changed, max_col) str
    }
    
    class CHtmlViewer {
        +browser QTextBrowser
        +layout QVBoxLayout
        +text str
        +Show(text, title)
        +PopulateForm()
    }
    
    CHtmlDiff --> CHtmlViewer : generates HTML for
    
    note for CHtmlDiff "Custom HTML diff generator\nOptimized for QTextBrowser\nsourceimp_ida.py:147-259"
```

**Sources**: [sourceimp_ida.py:147-259]()

### Diff Features

The HTML diff includes:

1. **Line-by-line comparison** using `difflib._mdiff()`
2. **Color-coded changes**:
   - Green background (`.diff_add`): Added lines
   - Yellow background (`.diff_chg`): Changed lines  
   - Red background (`.diff_sub`): Removed lines
3. **Space optimization**: Reduces excessive whitespace in assembly-style output
4. **Truncation**: Limits line length to 120 characters to prevent horizontal scrolling
5. **Fixed-width layout**: Uses table-based layout with 45% width for each column

**Sources**: [sourceimp_ida.py:204-225]()

## Performance Considerations

### Caching Strategy

The decompiler uses a caching mechanism to avoid redundant decompilations:

```mermaid
graph TB
    subgraph "Cache Structure"
        PSEUDO["self.pseudo<br/>Dictionary"]
        KEY["Key: ea (address)"]
        VALUE["Value: list of<br/>pseudo-code lines"]
    end
    
    subgraph "Cache Usage"
        MATCH["Matching Process"]
        DIFF["Interactive Diff"]
        BOTH["Both share cache"]
    end
    
    PSEUDO --> MATCH
    PSEUDO --> DIFF
    
    subgraph "Cache Benefits"
        BENEFIT1["Avoid re-decompilation"]
        BENEFIT2["Faster iterations"]
        BENEFIT3["Consistent results"]
    end
    
    BOTH --> BENEFIT1
    BOTH --> BENEFIT2
    BOTH --> BENEFIT3
```

The cache is populated during:
- First decompilation in `decompile()` method
- Interactive diff operations via `decompile_and_get()`

**Sources**: [sourceimp_core.py:170](), [sourceimp_ida.py:522-532](), [sourceimp_ida.py:539-540]()

### Performance Warning

The user interface explicitly warns that decompiler usage is "slow" due to:

1. **Decompilation overhead**: Hex-Rays decompilation is computationally expensive
2. **Per-function processing**: Each function must be decompiled individually
3. **String comparison**: Text-based similarity calculation adds overhead
4. **Cartesian product impact**: When comparing callees, decompilation multiplies with graph traversal

The system implements a timeout mechanism in callgraph matching to prevent excessive iteration times:

```python
# Conceptual representation from sourceimp_core.py:871-873
if time.time() - t >= 60 * 10:  # 10 minutes
    log("Iteration took too long, continuing...")
    break
```

**Sources**: [sourceimp_ida.py:109](), [sourceimp_core.py:871-873]()

## Summary Table

| Component | File | Purpose |
|-----------|------|---------|
| `quick_ratio()` | sourceimp_core.py:119-127 | Calculate text similarity using difflib |
| `decompile()` base | sourceimp_core.py:187-188 | Abstract decompilation interface |
| `decompile()` IDA | sourceimp_ida.py:535-567 | IDA-specific decompilation implementation |
| `decompile_and_get()` | sourceimp_ida.py:502-533 | Extract prototype and body separately |
| `get_decompiler_plugin()` | sourceimp_ida.py:92-96 | Select decompiler plugin |
| `CHtmlDiff` | sourceimp_ida.py:147-259 | Generate side-by-side HTML diffs |
| `CHtmlViewer` | sourceimp_ida.py:123-144 | Display HTML in Qt widget |
| Score adjustment | sourceimp_core.py:476-479 | Add QR to match score |
| Cache | sourceimp_core.py:170 | Store decompiled pseudo-code |

**Sources**: [sourceimp_core.py:119-127](), [sourceimp_core.py:187-188](), [sourceimp_core.py:266-484](), [sourceimp_ida.py:92-96](), [sourceimp_ida.py:147-259](), [sourceimp_ida.py:502-567]()

---

# Page: Customization Hooks

# Customization Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/example1.py](hooks/example1.py)
- [sourceimp_ida.py](sourceimp_ida.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This document describes the project-specific customization hooks system that allows users to control and modify the export and import behavior of Pigaios. Hooks are Python scripts that can filter functions, limit export ranges, and modify extracted data before it is stored in the database.

For information about the overall import workflow, see [Import Plugin Overview](#8.1). For details on the binary export process, see [Binary Export Plugin](#5.1).

## Purpose and Scope

The hooks system provides an extension mechanism for adapting Pigaios to project-specific requirements without modifying the core codebase. This is particularly useful when:

- Analyzing specific segments or address ranges within a large binary
- Filtering out unwanted functions based on custom criteria
- Modifying extracted function metadata before database storage
- Implementing project-specific naming conventions or transformations

The hooks are optional—Pigaios works without them by processing the entire binary with default behavior.

## Hook System Architecture

```mermaid
graph TB
    subgraph "User Configuration"
        SCRIPT["Project Script<br/>example1.py"]
        HOOKS_CLASS["CMyHooks Class<br/>Implements hook methods"]
        HOOKS_DICT["HOOKS Dictionary<br/>{'PigaiosHooks': CMyHooks}"]
    end
    
    subgraph "Export Plugin: sourcexp_ida.py"
        EXPORTER["CBinaryToSourceExporter"]
        LOAD_HOOKS_EXP["load_hooks()<br/>Line 330-356"]
        GET_RANGE["get_export_range()<br/>Line 712-713"]
        BEFORE_EXP["before_export_function()<br/>Line 505-508"]
        AFTER_EXP["after_export_function()<br/>Line 624-627"]
    end
    
    subgraph "Import Plugin: sourceimp_ida.py"
        IMPORTER["CIDABinaryToSourceImporter"]
        LOAD_HOOKS_IMP["load_hooks()<br/>Line 433-459"]
    end
    
    SCRIPT --> HOOKS_CLASS
    HOOKS_CLASS --> HOOKS_DICT
    
    EXPORTER --> LOAD_HOOKS_EXP
    LOAD_HOOKS_EXP --> |"imp.load_source()"| SCRIPT
    LOAD_HOOKS_EXP --> |"hooks['PigaiosHooks']"| HOOKS_DICT
    
    GET_RANGE --> |"self.hooks.get_export_range()"| HOOKS_CLASS
    BEFORE_EXP --> |"self.hooks.before_export_function()"| HOOKS_CLASS
    AFTER_EXP --> |"self.hooks.after_export_function()"| HOOKS_CLASS
    
    IMPORTER --> LOAD_HOOKS_IMP
    LOAD_HOOKS_IMP --> |"imp.load_source()"| SCRIPT
    LOAD_HOOKS_IMP --> |"hooks['PigaiosHooks']"| HOOKS_DICT
```

**Sources:** [sourcexp_ida.py:318-356](), [sourceimp_ida.py:433-459](), [hooks/example1.py:1-48]()

The hooks system uses dynamic module loading via Python's `imp.load_source()` to load project-specific scripts at runtime. Both the export plugin ([sourcexp_ida.py]()) and import plugin ([sourceimp_ida.py]()) support hooks, though most hook methods are used during the export phase.

## Hook Loading Mechanism

Both export and import plugins implement a `load_hooks()` method that follows the same pattern:

**Hook Loading Process:**

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Check if `project_script` is provided | [sourcexp_ida.py:331-332]() |
| 2 | Load Python module using `imp.load_source()` | [sourcexp_ida.py:335]() |
| 3 | Verify `HOOKS` dictionary exists in module | [sourcexp_ida.py:344-347]() |
| 4 | Verify `PigaiosHooks` entry exists in dictionary | [sourcexp_ida.py:349-352]() |
| 5 | Instantiate hooks class with Pigaios object | [sourcexp_ida.py:354-355]() |

**Sources:** [sourcexp_ida.py:330-356](), [sourceimp_ida.py:433-459]()

## Available Hook Methods

The hooks class can implement up to three methods that are invoked at specific points during the export process:

### get_export_range()

**Signature:** `get_export_range() -> Tuple[int, int]`

**Purpose:** Determines which address range to export from the IDA database.

**Return Value:** A tuple containing `(start_ea, end_ea)` representing the start and end addresses to export.

**Default Behavior:** If not implemented or if the script is not provided, Pigaios exports the entire database using `inf_get_min_ea()` and `inf_get_max_ea()`.

**Invocation:** Called once at the beginning of the export process in [sourcexp_ida.py:712-713]().

**Example Use Case:**
```python
def get_export_range(self):
    """ Export only the .text segment """
    for s in Segments():
        if SegName(s) == ".text":
            return get_segm_start(s), get_segm_end(s)
    return inf_get_min_ea(), inf_get_max_ea()
```

**Sources:** [sourcexp_ida.py:712-713](), [hooks/example1.py:19-29]()

### before_export_function()

**Signature:** `before_export_function(f: int, name: str) -> bool`

**Parameters:**
- `f`: Function start address (effective address)
- `name`: Function name from IDA

**Purpose:** Filters functions before they are exported to the database.

**Return Value:** 
- `True`: Export this function
- `False`: Skip this function (it will not be added to the database)

**Invocation:** Called for each function before feature extraction in [sourcexp_ida.py:505-508]().

**Example Use Case:**
```python
def before_export_function(self, f, name):
    """ Only export functions starting with 'SSL_' """
    if name.startswith("SSL_"):
        return True
    return False
```

**Sources:** [sourcexp_ida.py:505-508](), [hooks/example1.py:31-37]()

### after_export_function()

**Signature:** `after_export_function(d: dict) -> dict`

**Parameters:**
- `d`: Dictionary containing all extracted function metadata

**Purpose:** Modifies function metadata after extraction but before database insertion.

**Return Value:** A dictionary with the same structure as the input, potentially with modified values.

**Dictionary Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `ea` | str | Function effective address |
| `name` | str | Function name |
| `prototype` | str | Function prototype from IDA |
| `prototype2` | str | Alternative prototype |
| `conditions` | int | Number of conditional branches |
| `constants` | int | Number of constants |
| `constants_json` | str | JSON array of constant values |
| `loops` | int | Number of loops |
| `switchs` | int | Number of switch statements |
| `switchs_json` | str | JSON array of switch data |
| `calls` | int | Number of function calls |
| `externals` | int | Number of external references |
| `recursive` | bool | Whether function is recursive |
| `indirects` | int | Number of indirect calls |
| `globals` | int | Number of global variable uses |
| `callees_json` | str | JSON dictionary of callee counts |

**Invocation:** Called after feature extraction in [sourcexp_ida.py:624-627]().

**Example Use Case:**
```python
def after_export_function(self, d):
    """ Add a prefix to all function names """
    d["name"] = "myproject_" + d["name"]
    return d
```

**Sources:** [sourcexp_ida.py:624-627](), [sourcexp_ida.py:651-676](), [hooks/example1.py:39-46]()

## Hook Invocation Flow During Export

```mermaid
sequenceDiagram
    participant Main as Export Main Loop
    participant Hooks as Hooks Object
    participant Exporter as CBinaryToSourceExporter
    participant DB as SQLite Database

    Note over Main: Export process starts
    Main->>Hooks: get_export_range()
    Hooks-->>Main: (start_ea, end_ea)
    
    Note over Main: Iterate functions in range
    loop For each function
        Main->>Hooks: before_export_function(f, name)
        Hooks-->>Main: True/False
        
        alt Function should be exported
            Main->>Exporter: do_export(f)
            Exporter->>Exporter: Extract features
            Exporter->>Exporter: create_function_dictionary()
            Exporter->>Hooks: after_export_function(dict)
            Hooks-->>Exporter: Modified dict
            Exporter->>Exporter: get_function_from_dictionary()
            Exporter->>DB: INSERT INTO functions
        else Function should be skipped
            Note over Main: Skip to next function
        end
    end
```

**Sources:** [sourcexp_ida.py:699-766](), [sourcexp_ida.py:494-650]()

## Creating a Custom Hooks Script

A hooks script must follow this structure:

### Required Components

1. **Import IDA Python modules** (if using IDA-specific functionality)
2. **Define a hooks class** with desired hook methods
3. **Export a HOOKS dictionary** with the `PigaiosHooks` key

### Minimal Example

```python
# Import IDA modules if needed
from idc import *
from idaapi import *
from idautils import *

class CMyHooks:
    def __init__(self, pigaios_obj):
        """
        @pigaios_obj: CBinaryToSourceExporter or CIDABinaryToSourceImporter
        """
        self.pigaios = pigaios_obj
    
    def get_export_range(self):
        """ Optional: Return (start_ea, end_ea) """
        return inf_get_min_ea(), inf_get_max_ea()
    
    def before_export_function(self, f, name):
        """ Optional: Return True to export, False to skip """
        return True
    
    def after_export_function(self, d):
        """ Optional: Return modified dictionary """
        return d

# Required: Export HOOKS dictionary
HOOKS = {"PigaiosHooks": CMyHooks}
```

**Sources:** [hooks/example1.py:1-48]()

### Accessing the Pigaios Object

The hooks class constructor receives a reference to either `CBinaryToSourceExporter` or `CIDABinaryToSourceImporter`. This object provides access to:

- `self.pigaios.log(msg)`: Log messages to IDA console
- `self.pigaios.db`: Direct database access (use with caution)
- `self.pigaios.debug`: Debug flag
- Other internal state and methods

**Example:**
```python
def before_export_function(self, f, name):
    self.pigaios.log("Exporting function: %s at 0x%08x" % (name, f))
    return True
```

**Sources:** [hooks/example1.py:11-17](), [sourcexp_ida.py:318-328]()

## Specifying a Hooks Script

Hooks scripts are specified through the user interface when running the import plugin:

### Import Plugin Dialog

The `CSrcDiffDialog` form includes a field for selecting the project-specific Python script:

```
Project Specific Rules
<#Select the project specific Python script rules #Python script: {iProjectSpecificRules}>
```

This field appears in the dialog at [sourceimp_ida.py:99-120]() and the selected script path is passed to the `CIDABinaryToSourceImporter` constructor at [sourceimp_ida.py:642]().

### Command-Line Usage

When using Pigaios programmatically, the hooks can be provided directly:

```python
# Create exporter with hooks
exporter = CBinaryToSourceExporter(hooks=my_hooks_instance)
exporter.export(filename)

# Or for importer
importer = CIDABinaryToSourceImporter(project_script="/path/to/hooks.py")
```

**Sources:** [sourceimp_ida.py:99-120](), [sourceimp_ida.py:641-642](), [sourceimp_ida.py:495-500]()

## Common Use Cases

### Limiting Export to Specific Segments

```python
def get_export_range(self):
    """ Export only OpenSSL library segment """
    segname = ".libopenssl.so.RO"
    for s in Segments():
        if SegName(s) == segname:
            start_ea = get_segm_start(s)
            end_ea = get_segm_end(s)
            self.pigaios.log("Limiting export to 0x%08x -> 0x%08x" % (start_ea, end_ea))
            return start_ea, end_ea
    return inf_get_min_ea(), inf_get_max_ea()
```

**Sources:** [hooks/example1.py:19-29]()

### Filtering Functions by Name Pattern

```python
def before_export_function(self, f, name):
    """ Only export crypto-related functions """
    crypto_prefixes = ["AES_", "RSA_", "SHA_", "MD5_", "BN_"]
    for prefix in crypto_prefixes:
        if name.startswith(prefix):
            return True
    return False
```

### Normalizing Function Metadata

```python
def after_export_function(self, d):
    """ Normalize function names to remove project-specific prefixes """
    if d["name"].startswith("mylib_"):
        d["name"] = d["name"][6:]  # Remove "mylib_" prefix
    return d
```

### Conditional Export Based on Function Properties

```python
def before_export_function(self, f, name):
    """ Only export functions with reasonable size """
    func = get_func(f)
    if func is None:
        return False
    
    size = func.end_ea - func.start_ea
    if size < 0x10 or size > 0x10000:
        self.pigaios.log("Skipping function %s (size: 0x%x)" % (name, size))
        return False
    
    return True
```

## Error Handling

The hooks loading mechanism includes error handling for common issues:

### Missing HOOKS Dictionary

If the loaded module does not export a `HOOKS` dictionary, an error is logged:

```
Error: The project specific script doesn't export the HOOKS dictionary
```

**Sources:** [sourcexp_ida.py:345-347]()

### Missing PigaiosHooks Entry

If the `HOOKS` dictionary does not contain a `PigaiosHooks` key:

```
Error: The project specific script exports the HOOK dictionary but it doesn't 
contain a 'PigaiosHooks' entry.
```

**Sources:** [sourcexp_ida.py:349-352]()

### Script Loading Errors

Any exceptions during script loading are caught and logged:

```
Error loading project specific Python script: <exception message>
```

**Sources:** [sourcexp_ida.py:335-341]()

## Integration Points

### Export Plugin Integration

The export plugin checks for hooks at three points:

1. **Export range determination** - [sourcexp_ida.py:712-713]()
2. **Before function export** - [sourcexp_ida.py:505-508]()
3. **After function parsing** - [sourcexp_ida.py:624-627]()

### Import Plugin Integration

The import plugin loads hooks but currently does not invoke any hook methods. The hooks infrastructure is in place for future extensibility:

- Hooks are loaded in `load_hooks()` - [sourceimp_ida.py:433-459]()
- Called during importer initialization - [sourceimp_ida.py:495](), [sourceimp_ida.py:573]()

**Sources:** [sourcexp_ida.py:505-508](), [sourcexp_ida.py:624-627](), [sourcexp_ida.py:712-713](), [sourceimp_ida.py:433-459]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/py3compat.py](others/py3compat.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)

</details>



This document describes the supporting utility modules used throughout the Pigaios codebase. These utilities provide cross-platform functionality, graph algorithms, and compatibility layers that enable the core systems to operate reliably across different environments and Python versions.

The utilities covered here are:
- **Graph algorithms** - Tarjan's strongly connected components and topological sorting for loop detection
- **Terminal size detection** - Cross-platform console dimension detection for display formatting
- **Python 2/3 compatibility** - Type definitions to support both Python versions

For information about the core matching algorithms, see [Matching Engine](#6). For details on the source and binary feature extraction processes, see [Source Code Processing](#4) and [Binary Analysis with IDA Pro](#5).

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8]()

## Utility Module Overview

The following diagram shows how these utility modules integrate into the larger Pigaios system:

```mermaid
graph TB
    subgraph "Graph Algorithms"
        TARJAN["tarjan_sort.py"]
        SCC["strongly_connected_components()"]
        TOPO["topological_sort()"]
        ROBUST["robust_topological_sort()"]
    end
    
    subgraph "Terminal Utilities"
        TERM["terminalsize.py"]
        GETSIZE["get_terminal_size()"]
        LINUX["_get_terminal_size_linux()"]
        WIN["_get_terminal_size_windows()"]
        TPUT["_get_terminal_size_tput()"]
    end
    
    subgraph "Compatibility Layer"
        PY3["py3compat.py"]
        TYPES["INTEGER_TYPES"]
        LONG["long type handling"]
    end
    
    subgraph "Usage in Main Systems"
        BINEXP["sourcexp_ida.py<br/>Loop Detection"]
        CHOOSER["sourceimp_ida.py<br/>CDiffChooser Display"]
        CLANGEXP["clang_exporter.py<br/>Type Handling"]
    end
    
    TARJAN --> SCC
    TARJAN --> TOPO
    SCC --> ROBUST
    TOPO --> ROBUST
    
    TERM --> GETSIZE
    GETSIZE --> LINUX
    GETSIZE --> WIN
    GETSIZE --> TPUT
    
    PY3 --> TYPES
    PY3 --> LONG
    
    ROBUST --> BINEXP
    GETSIZE --> CHOOSER
    TYPES --> CLANGEXP
```

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8]()

## Graph Algorithms

The `others/tarjan_sort.py` module provides graph traversal algorithms essential for analyzing control flow in binaries. These algorithms are primarily used during binary feature extraction to detect loops and cycles in function control flow graphs.

### Algorithm Implementation

```mermaid
graph TB
    INPUT["Graph Dictionary<br/>node -> [successors]"]
    
    subgraph "strongly_connected_components()"
        SCC_VISIT["visit(node)<br/>Recursive DFS"]
        SCC_STACK["Stack for<br/>component tracking"]
        SCC_LOW["low[] dict<br/>tracks visit order"]
        SCC_RESULT["Returns:<br/>list of components"]
        
        SCC_VISIT --> SCC_STACK
        SCC_VISIT --> SCC_LOW
        SCC_STACK --> SCC_RESULT
    end
    
    subgraph "topological_sort()"
        TOPO_COUNT["count[] dict<br/>incoming edges"]
        TOPO_READY["ready[] queue<br/>zero-degree nodes"]
        TOPO_RESULT["Returns:<br/>sorted node list"]
        
        TOPO_COUNT --> TOPO_READY
        TOPO_READY --> TOPO_RESULT
    end
    
    subgraph "robust_topological_sort()"
        ROBUST_SCC["1. Find SCCs"]
        ROBUST_GRAPH["2. Build component graph"]
        ROBUST_TOPO["3. Topological sort"]
        ROBUST_RESULT["Returns:<br/>sorted components"]
        
        ROBUST_SCC --> ROBUST_GRAPH
        ROBUST_GRAPH --> ROBUST_TOPO
        ROBUST_TOPO --> ROBUST_RESULT
    end
    
    INPUT --> SCC_VISIT
    INPUT --> TOPO_COUNT
    INPUT --> ROBUST_SCC
```

**Sources:** [others/tarjan_sort.py:8-88]()

### Strongly Connected Components

The `strongly_connected_components()` function implements Tarjan's algorithm to identify cycles in directed graphs. This is crucial for loop detection in binary control flow analysis.

**Function signature:** [others/tarjan_sort.py:8-41]()

**Algorithm:**
- Accepts a dictionary where keys are node names and values are lists of successor nodes
- Performs depth-first search with a stack to track visit order
- Uses the `low` dictionary to identify the root of each strongly connected component
- Returns a list of tuples, where each tuple contains nodes forming a component

**Key implementation details:**
- The `visit()` nested function [others/tarjan_sort.py:19-36]() recursively explores the graph
- Nodes are assigned a number representing their visit order [others/tarjan_sort.py:22-23]()
- For each node, the algorithm tracks the lowest visit number reachable [others/tarjan_sort.py:29]()
- When a node's low value equals its visit number, a new component is identified [others/tarjan_sort.py:31-36]()

**Sources:** [others/tarjan_sort.py:8-41]()

### Topological Sorting

The `topological_sort()` function provides a standard topological ordering of nodes in a directed acyclic graph (DAG).

**Function signature:** [others/tarjan_sort.py:43-63]()

**Algorithm:**
- Counts incoming edges for each node [others/tarjan_sort.py:44-49]()
- Identifies nodes with zero incoming edges as "ready" [others/tarjan_sort.py:51]()
- Iteratively removes ready nodes and updates counts [others/tarjan_sort.py:54-61]()
- Returns an ordered list of nodes where each node appears before its successors

**Sources:** [others/tarjan_sort.py:43-63]()

### Robust Topological Sort

The `robust_topological_sort()` function combines both algorithms to handle graphs with cycles by treating strongly connected components as single units.

**Function signature:** [others/tarjan_sort.py:65-87]()

**Process:**
1. Identifies strongly connected components using Tarjan's algorithm [others/tarjan_sort.py:69]()
2. Builds a mapping from nodes to their component [others/tarjan_sort.py:71-74]()
3. Constructs a component graph where edges connect different components [others/tarjan_sort.py:76-85]()
4. Performs topological sort on the component graph [others/tarjan_sort.py:87]()

This approach ensures that cyclic structures (loops) are handled gracefully while maintaining dependency ordering.

**Sources:** [others/tarjan_sort.py:65-87]()

### Usage in Binary Analysis

The graph algorithms are used in the binary export plugin (`sourcexp_ida.py`) to detect loops in function control flow graphs. When analyzing basic blocks in IDA Pro, the system builds a graph of block transitions and applies `robust_topological_sort()` to identify loop structures, which are then stored as a feature for function matching.

**Sources:** [others/tarjan_sort.py:1-103]()

## Terminal Size Detection

The `exporters/terminalsize.py` module provides cross-platform terminal dimension detection. This functionality is used to format console output, particularly in the interactive chooser interface when displaying match results.

### Platform Detection Flow

```mermaid
graph TB
    ENTRY["get_terminal_size()"]
    DETECT["Detect OS:<br/>platform.system()"]
    
    DETECT --> WIN_CHECK{"Windows?"}
    DETECT --> UNIX_CHECK{"Linux/Darwin/CYGWIN?"}
    
    WIN_CHECK -->|Yes| WIN_API["_get_terminal_size_windows()<br/>Windows Console API"]
    WIN_API --> WIN_FAIL{"Success?"}
    WIN_FAIL -->|No| TPUT["_get_terminal_size_tput()<br/>tput command"]
    WIN_FAIL -->|Yes| RETURN
    
    UNIX_CHECK -->|Yes| LINUX["_get_terminal_size_linux()<br/>ioctl TIOCGWINSZ"]
    
    LINUX --> RETURN{"Got size?"}
    TPUT --> RETURN
    
    RETURN -->|No| DEFAULT["Default: (80, 25)"]
    RETURN -->|Yes| TUPLE["Return (width, height)"]
    DEFAULT --> TUPLE
```

**Sources:** [exporters/terminalsize.py:12-31]()

### Main Entry Point

The `get_terminal_size()` function provides a unified interface for obtaining terminal dimensions across platforms.

**Function signature:** [exporters/terminalsize.py:12-31]()

**Return value:** Tuple `(width, height)` representing terminal columns and rows

**Platform handling:**
- Windows systems attempt Windows API first, then fall back to `tput` [exporters/terminalsize.py:21-25]()
- Linux, macOS, and Cygwin systems use ioctl system calls [exporters/terminalsize.py:26-27]()
- Falls back to default `(80, 25)` if all methods fail [exporters/terminalsize.py:28-30]()

**Sources:** [exporters/terminalsize.py:12-31]()

### Windows Terminal Size Detection

The `_get_terminal_size_windows()` function uses Windows Console API to query terminal dimensions.

**Implementation:** [exporters/terminalsize.py:34-51]()

**Method:**
- Uses `ctypes` to access Windows kernel32.dll [exporters/terminalsize.py:36]()
- Gets the standard error handle (-12) [exporters/terminalsize.py:40]()
- Calls `GetConsoleScreenBufferInfo()` to retrieve console information [exporters/terminalsize.py:42]()
- Unpacks the CONSOLE_SCREEN_BUFFER_INFO structure [exporters/terminalsize.py:44-46]()
- Calculates dimensions from window coordinates [exporters/terminalsize.py:47-48]()

**Error handling:** Returns `None` on any exception, allowing fallback to alternative methods

**Sources:** [exporters/terminalsize.py:34-51]()

### Unix/Linux Terminal Size Detection

The `_get_terminal_size_linux()` function uses POSIX ioctl calls to query terminal dimensions.

**Implementation:** [exporters/terminalsize.py:65-88]()

**Method:**
The function attempts multiple strategies in order:

| Strategy | Description | Code Reference |
|----------|-------------|----------------|
| stdin ioctl | Try file descriptor 0 (stdin) | [exporters/terminalsize.py:75]() |
| stdout ioctl | Try file descriptor 1 (stdout) | [exporters/terminalsize.py:75]() |
| stderr ioctl | Try file descriptor 2 (stderr) | [exporters/terminalsize.py:75]() |
| ctermid ioctl | Open controlling terminal device | [exporters/terminalsize.py:78-80]() |
| Environment vars | Read LINES and COLUMNS variables | [exporters/terminalsize.py:84-86]() |

**ioctl implementation:** [exporters/terminalsize.py:66-74]()
- Uses `fcntl.ioctl()` with `termios.TIOCGWINSZ` request
- Unpacks result as two unsigned shorts (height, width)
- Returns in format `(width, height)` [exporters/terminalsize.py:88]()

**Sources:** [exporters/terminalsize.py:65-88]()

### Fallback: tput Command

The `_get_terminal_size_tput()` function uses the `tput` command-line utility as a fallback mechanism.

**Implementation:** [exporters/terminalsize.py:54-62]()

**Method:**
- Executes `tput cols` to get column count [exporters/terminalsize.py:58]()
- Executes `tput lines` to get row count [exporters/terminalsize.py:59]()
- Returns tuple of integers [exporters/terminalsize.py:60]()

This method is particularly useful for Cygwin environments where Windows API may not work correctly.

**Sources:** [exporters/terminalsize.py:54-62]()

## Python 2/3 Compatibility

The `others/py3compat.py` module provides type definitions to ensure code works correctly across Python 2 and Python 3.

### Integer Type Handling

**Implementation:** [others/py3compat.py:1-8]()

The module defines two key symbols:

| Symbol | Python 2 | Python 3 | Purpose |
|--------|----------|----------|---------|
| `INTEGER_TYPES` | `(int, long)` | `(int,)` | Tuple for `isinstance()` checks |
| `long` | Built-in `long` | Aliased to `int` | Backward compatibility |

**Pattern:**
```python
try:
    INTEGER_TYPES = (int, long)  # Python 2
except NameError:
    long = int                    # Python 3: long doesn't exist
    INTEGER_TYPES = (int,)
```

**Usage throughout codebase:**
- When checking if a value is an integer type, code uses `isinstance(value, INTEGER_TYPES)`
- This works correctly regardless of Python version
- The `long` alias allows Python 2 code that explicitly references `long` to work in Python 3

**Sources:** [others/py3compat.py:1-8]()

### Import Pattern

The compatibility module is typically imported at the module level in files that need to handle integer types generically:

```python
from others.py3compat import INTEGER_TYPES
```

This is particularly important in the Clang exporter and macro parser where numeric literal handling must work across both Python versions.

**Sources:** [others/py3compat.py:1-8]()

## Module Organization

```mermaid
graph LR
    subgraph "others/ Directory"
        INIT["__init__.py<br/>(empty)"]
        TARJAN["tarjan_sort.py<br/>Graph Algorithms"]
        PY3["py3compat.py<br/>Compatibility"]
    end
    
    subgraph "exporters/ Directory"
        TERM["terminalsize.py<br/>Terminal Utilities"]
    end
    
    subgraph "Importing Modules"
        BINEXP["sourcexp_ida.py"]
        SRCEXP["clang_exporter.py"]
        CHOOSER["sourceimp_ida.py"]
    end
    
    TARJAN -.->|"Loop detection"| BINEXP
    TERM -.->|"Display formatting"| CHOOSER
    PY3 -.->|"Type checks"| SRCEXP
    PY3 -.->|"Type checks"| BINEXP
```

**Sources:** [others/__init__.py:1](), [others/tarjan_sort.py:1-103](), [others/py3compat.py:1-8](), [exporters/terminalsize.py:1-93]()

### File Organization

| Module | Location | Lines of Code | Purpose |
|--------|----------|---------------|---------|
| `tarjan_sort.py` | `others/` | 103 | Graph algorithms for cycle detection |
| `terminalsize.py` | `exporters/` | 93 | Cross-platform terminal dimension detection |
| `py3compat.py` | `others/` | 8 | Python 2/3 compatibility types |
| `__init__.py` | `others/` | 1 | Package marker (empty) |

**Note:** The `terminalsize.py` module is located in the `exporters/` directory despite being a general utility. This is because it was originally developed as part of the exporter infrastructure and remains there for backward compatibility.

**Sources:** [others/tarjan_sort.py:1-103](), [exporters/terminalsize.py:1-93](), [others/py3compat.py:1-8](), [others/__init__.py:1]()

## Attribution and Licensing

### Tarjan Sort Implementation

The graph algorithm implementation is public domain code by Paul Harrison, retrieved from http://www.logarithmic.net/pfh-files/blog/01208083168/sort.py. The module header explicitly states: "Public domain, do with it as you will" [others/tarjan_sort.py:1-6]().

### Terminal Size Detection

The terminal size detection code was originally retrieved from a Stack Overflow answer addressing cross-platform console width detection [exporters/terminalsize.py:13-18](). The implementation has been adapted and extended to support multiple fallback mechanisms.

**Sources:** [others/tarjan_sort.py:1-7](), [exporters/terminalsize.py:13-18]()

---

# Page: Graph Algorithms

# Graph Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This page documents the graph algorithm utilities provided in `others/tarjan_sort.py`, which implement Tarjan's strongly connected components algorithm and topological sorting. These algorithms are used throughout Pigaios for analyzing control flow graphs in binary functions, particularly for detecting loops.

For information about how these algorithms are integrated into the binary export process, see [Binary Export Plugin](#5.1). For details on how loop counts are used in the matching engine, see [Function Comparison Logic](#6.3).

## Overview

The graph algorithm module provides three main functions for analyzing directed graphs:

| Function | Purpose | Primary Use Case |
|----------|---------|------------------|
| `strongly_connected_components(graph)` | Find all strongly connected components using Tarjan's algorithm | Loop detection in control flow graphs |
| `topological_sort(graph)` | Standard topological ordering of nodes | General graph ordering |
| `robust_topological_sort(graph)` | Topological sort that handles cycles by first finding SCCs | Ordering graphs with cycles |

All functions expect a graph represented as a dictionary mapping node names to lists of successor nodes. This representation is used throughout the Pigaios codebase for control flow analysis.

**Sources:** [others/tarjan_sort.py:1-103]()

## Tarjan's Strongly Connected Components Algorithm

The `strongly_connected_components()` function implements Tarjan's classic algorithm for finding all strongly connected components (SCCs) in a directed graph. An SCC is a maximal set of vertices where every vertex is reachable from every other vertex in the set.

### Algorithm Implementation

```mermaid
graph TB
    Start["strongly_connected_components(graph)"]
    Init["Initialize:<br/>result = []<br/>stack = []<br/>low = {}"]
    Visit["Define visit(node) function"]
    Loop["For each node in graph:<br/>visit(node)"]
    Return["Return result"]
    
    Start --> Init
    Init --> Visit
    Visit --> Loop
    Loop --> Return
    
    subgraph "visit(node) Logic"
        Check{"node in low?"}
        Skip["return (already visited)"]
        Assign["num = len(low)<br/>low[node] = num<br/>stack_pos = len(stack)<br/>stack.append(node)"]
        Recurse["For successor in graph[node]:<br/>visit(successor)<br/>low[node] = min(low[node], low[successor])"]
        CheckRoot{"num == low[node]?"}
        CreateSCC["component = tuple(stack[stack_pos:])<br/>del stack[stack_pos:]<br/>result.append(component)<br/>Set low[item] = len(graph) for items"]
        
        Check -->|Yes| Skip
        Check -->|No| Assign
        Assign --> Recurse
        Recurse --> CheckRoot
        CheckRoot -->|Yes| CreateSCC
        CheckRoot -->|No| Skip
    end
```

The algorithm maintains:
- `low[node]`: The smallest node number reachable from this node
- `stack`: Nodes in the current SCC being explored
- `result`: List of completed SCCs

**Sources:** [others/tarjan_sort.py:8-41]()

### Graph Representation Format

The graph input format expected by all functions is a dictionary where:
- Keys are node identifiers (any hashable type)
- Values are lists of successor node identifiers

Example from the module's test code:

```python
graph = {
    0: [1, 2, 4],
    1: [3, 4],
    2: [0, 3],
    3: [],
    4: [1]
}
```

**Sources:** [others/tarjan_sort.py:99-102]()

## Topological Sorting

The module provides two topological sorting implementations: `topological_sort()` for acyclic graphs and `robust_topological_sort()` for graphs with cycles.

### Standard Topological Sort

The `topological_sort()` function performs Kahn's algorithm for topological ordering:

```mermaid
graph LR
    Count["Count in-degrees:<br/>count[node] = 0 for all nodes<br/>count[successor] += 1 for edges"]
    Ready["ready = nodes with count == 0"]
    Loop["While ready not empty:<br/>node = ready.pop()<br/>result.append(node)"]
    Update["For successor in graph[node]:<br/>count[successor] -= 1<br/>if count == 0: ready.append(successor)"]
    Return["Return result"]
    
    Count --> Ready
    Ready --> Loop
    Loop --> Update
    Update --> Loop
    Loop --> Return
```

This produces a linear ordering where all edges point from earlier to later nodes in the sequence.

**Sources:** [others/tarjan_sort.py:43-63]()

### Robust Topological Sort

The `robust_topological_sort()` function handles graphs with cycles by first collapsing each SCC into a single node, then performing topological sort on the resulting DAG:

```mermaid
graph TB
    Input["robust_topological_sort(graph)"]
    SCC["components = strongly_connected_components(graph)"]
    Map["Build node_component mapping:<br/>node_component[node] = component"]
    Build["Build component_graph:<br/>component -> [successor components]"]
    Topo["topological_sort(component_graph)"]
    Output["Return component ordering"]
    
    Input --> SCC
    SCC --> Map
    Map --> Build
    Build --> Topo
    Topo --> Output
```

This ensures a valid ordering even when the original graph contains cycles.

**Sources:** [others/tarjan_sort.py:65-87]()

## Usage in Binary Feature Extraction

The primary use of `strongly_connected_components()` in Pigaios is for loop detection during binary feature extraction in the IDA Pro plugin.

### Loop Detection in CBinaryToSourceExporter

The binary export plugin uses Tarjan's algorithm to detect loops in function control flow graphs:

```mermaid
graph TB
    subgraph "CBinaryToSourceExporter.do_export()"
        BuildGraph["Build bb_relations dictionary:<br/>bb_relations[block_ea] = [successor_eas]"]
        CallTarjan["strongly_connected = strongly_connected_components(bb_relations)"]
        CountLoops["Count loops:<br/>For each SCC:<br/>- len(sc) > 1: loops += 1<br/>- sc[0] in bb_relations[sc[0]]: loops += 1"]
        StoreDB["Store loops count in database"]
        
        BuildGraph --> CallTarjan
        CallTarjan --> CountLoops
        CountLoops --> StoreDB
    end
    
    IDA["IDA FlowChart API:<br/>For each basic block"]
    Relations["bb_relations dict:<br/>block_ea -> [succ_eas]"]
    
    IDA --> BuildGraph
    BuildGraph --> Relations
    Relations --> CallTarjan
```

The loop detection logic:
1. Iterates through basic blocks in a function using IDA's `FlowChart`
2. Builds a `bb_relations` dictionary mapping each basic block address to its successors
3. Calls `strongly_connected_components(bb_relations)` to find all SCCs
4. Counts loops: an SCC with multiple blocks is a loop, or a single-block SCC that points to itself is a loop

**Sources:** [sourcexp_ida.py:530-601]()

### Integration Points

The following diagram shows how `strongly_connected_components` is imported and used in the codebase:

```mermaid
graph LR
    Module["others/tarjan_sort.py"]
    Import["from others.tarjan_sort import strongly_connected_components"]
    Usage["CBinaryToSourceExporter.do_export()"]
    Graph["bb_relations = {}<br/>Basic block control flow graph"]
    Call["strongly_connected = strongly_connected_components(bb_relations)"]
    LoopCount["loops variable<br/>Stored in functions table"]
    
    Module -->|defines| Import
    Import -->|imported by| Usage
    Usage -->|builds| Graph
    Graph -->|passed to| Call
    Call -->|produces| LoopCount
    
    style Module fill:#f9f9f9
    style LoopCount fill:#f9f9f9
```

**Sources:** [sourcexp_ida.py:35](), [sourcexp_ida.py:589-601]()

### Basic Block Relationships Data Structure

The `bb_relations` dictionary built during feature extraction follows this structure:

```mermaid
graph TB
    subgraph "bb_relations Dictionary Structure"
        Key1["block.start_ea"]
        Val1["[succ_block.start_ea, ...]"]
        Key2["pred_block.start_ea"]
        Val2["[block.start_ea, ...]"]
        
        Key1 -.->|maps to| Val1
        Key2 -.->|maps to| Val2
    end
    
    subgraph "Built from IDA FlowChart"
        BB["For block in FlowChart(func)"]
        Succ["For succ_block in block.succs():<br/>bb_relations[block_ea].append(succ_block.start_ea)"]
        Pred["For pred_block in block.preds():<br/>bb_relations[pred_block.start_ea].append(block.start_ea)"]
        
        BB --> Succ
        BB --> Pred
    end
    
    Succ -.->|creates| Key1
    Pred -.->|creates| Key2
```

This creates a complete directed graph where nodes are basic block addresses and edges represent control flow between blocks.

**Sources:** [sourcexp_ida.py:530-555]()

### Example: Loop Detection Logic

The loop counting logic after SCC computation:

```mermaid
graph TD
    Input["strongly_connected = [scc1, scc2, ...]<br/>Each SCC is a tuple of basic block EAs"]
    
    Loop["For sc in strongly_connected:"]
    
    CheckSize{"len(sc) > 1?"}
    Multi["Multi-block SCC<br/>loops += 1"]
    
    CheckSelf{"sc[0] in bb_relations and<br/>sc[0] in bb_relations[sc[0]]?"}
    Self["Self-loop<br/>loops += 1"]
    
    NoLoop["Not a loop<br/>Continue"]
    
    Done["Store loops count<br/>in database"]
    
    Input --> Loop
    Loop --> CheckSize
    CheckSize -->|Yes| Multi
    CheckSize -->|No| CheckSelf
    CheckSelf -->|Yes| Self
    CheckSelf -->|No| NoLoop
    Multi --> Loop
    Self --> Loop
    NoLoop --> Loop
    Loop -->|All SCCs processed| Done
```

A loop is detected when:
1. An SCC contains multiple basic blocks (natural loop with back edge)
2. An SCC is a single block that has an edge to itself (simple self-loop)

**Sources:** [sourcexp_ida.py:596-601]()

## Error Handling

The binary export plugin wraps the SCC call in exception handling to prevent crashes from malformed control flow graphs:

```python
try:
    strongly_connected = strongly_connected_components(bb_relations)
except:
    print("Exception:", str(sys.exc_info()[1]))
    return False
```

This ensures that even if the graph analysis fails, the export process can continue without the loop count data.

**Sources:** [sourcexp_ida.py:589-593]()

## Algorithm Complexity

| Algorithm | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| `strongly_connected_components()` | O(V + E) | O(V) |
| `topological_sort()` | O(V + E) | O(V) |
| `robust_topological_sort()` | O(V + E) | O(V) |

Where V is the number of vertices (nodes) and E is the number of edges in the graph. All algorithms are linear in the size of the graph, making them efficient even for large control flow graphs.

**Sources:** [others/tarjan_sort.py:8-87]()

---

# Page: Terminal Size Detection

# Terminal Size Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)

</details>



The terminal size detection system provides cross-platform utilities for determining the dimensions (width and height) of the terminal window. This functionality is used by the source code exporter to truncate log messages so they fit within the terminal width, preventing line wrapping and improving readability of progress output.

For information about other utility modules in the system, see [Utilities and Helpers](#9).

## Purpose and Implementation

The terminal size detection module is implemented in [exporters/terminalsize.py](). It provides a single public function `get_terminal_size()` that returns a tuple of `(columns, rows)` representing the terminal dimensions. The implementation adapts to the underlying operating system, using platform-specific APIs to query terminal dimensions.

**Sources:** [exporters/terminalsize.py:1-93]()

## Cross-Platform Detection Strategy

The module detects the operating system using `platform.system()` and dispatches to the appropriate platform-specific detection method:

```mermaid
flowchart TD
    Start["get_terminal_size()"] --> DetectOS["platform.system()"]
    DetectOS --> IsWindows{"OS == 'Windows'?"}
    DetectOS --> IsUnix{"OS in ['Linux', 'Darwin']<br/>or starts with 'CYGWIN'?"}
    
    IsWindows -->|Yes| WinMethod["_get_terminal_size_windows()"]
    WinMethod --> WinSuccess{"Success?"}
    WinSuccess -->|No| TputFallback["_get_terminal_size_tput()"]
    WinSuccess -->|Yes| Return
    TputFallback --> Return
    
    IsUnix -->|Yes| UnixMethod["_get_terminal_size_linux()"]
    UnixMethod --> UnixSuccess{"Success?"}
    UnixSuccess -->|Yes| Return
    UnixSuccess -->|No| Default
    
    IsWindows -->|No| CheckDefault{"tuple_xy is None?"}
    IsUnix -->|No| CheckDefault
    CheckDefault -->|Yes| Default["Return (80, 25)"]
    
    Default --> Return["Return (cols, rows)"]
```

**Sources:** [exporters/terminalsize.py:12-31]()

## Platform-Specific Detection Methods

### Windows Detection

On Windows platforms, the module uses the Windows Console API through `ctypes` to query the console screen buffer information.

| Method | Implementation | API Used |
|--------|---------------|----------|
| Primary | `_get_terminal_size_windows()` | `GetStdHandle(-12)` (stderr handle)<br/>`GetConsoleScreenBufferInfo()` |
| Fallback | `_get_terminal_size_tput()` | `tput cols` and `tput lines` commands |

The Windows method:
1. Obtains a handle to stderr using `windll.kernel32.GetStdHandle(-12)`
2. Creates a 22-byte buffer for console screen buffer info
3. Calls `windll.kernel32.GetConsoleScreenBufferInfo()` to populate the buffer
4. Unpacks the buffer using `struct.unpack("hhhhHhhhhhh", csbi.raw)` to extract window coordinates
5. Calculates dimensions as `right - left + 1` for width and `bottom - top + 1` for height

**Sources:** [exporters/terminalsize.py:34-51]()

### Unix/Linux Detection

On Linux, macOS (Darwin), and Cygwin systems, the module uses the `ioctl` system call with the `TIOCGWINSZ` request to query terminal window size.

```mermaid
flowchart TD
    Start["_get_terminal_size_linux()"] --> Try0["ioctl_GWINSZ(0)<br/>stdin"]
    Try0 --> Success0{"Success?"}
    Success0 -->|Yes| Return["Return (cols, rows)"]
    Success0 -->|No| Try1["ioctl_GWINSZ(1)<br/>stdout"]
    
    Try1 --> Success1{"Success?"}
    Success1 -->|Yes| Return
    Success1 -->|No| Try2["ioctl_GWINSZ(2)<br/>stderr"]
    
    Try2 --> Success2{"Success?"}
    Success2 -->|Yes| Return
    Success2 -->|No| TryCtermid["Open os.ctermid()<br/>ioctl_GWINSZ(fd)"]
    
    TryCtermid --> Success3{"Success?"}
    Success3 -->|Yes| Return
    Success3 -->|No| TryEnv["Check LINES and<br/>COLUMNS env vars"]
    
    TryEnv --> Success4{"Success?"}
    Success4 -->|Yes| Return
    Success4 -->|No| ReturnNone["Return None"]
```

The `ioctl_GWINSZ()` helper function:
1. Imports `fcntl` and `termios` modules
2. Calls `fcntl.ioctl(fd, termios.TIOCGWINSZ, '1234')` to get window size
3. Unpacks the result using `struct.unpack('hh', ...)` to extract rows and columns

The detection attempts multiple file descriptors in order: stdin (0), stdout (1), stderr (2), then opens the controlling terminal using `os.ctermid()`, and finally checks environment variables `LINES` and `COLUMNS`.

**Sources:** [exporters/terminalsize.py:65-88]()

### tput Fallback

The `_get_terminal_size_tput()` method provides an alternative detection mechanism using the `tput` command-line utility:

```python
cols = int(subprocess.check_call(shlex.split('tput cols')))
rows = int(subprocess.check_call(shlex.split('tput lines')))
```

This fallback is primarily used on Windows when the native Windows API fails, such as when running Python within Cygwin's xterm.

**Sources:** [exporters/terminalsize.py:54-62]()

## Usage in Pigaios

The terminal size detection is integrated into the source code export logging system through the `truncate_str()` function in the base exporter framework.

```mermaid
graph LR
    subgraph "exporters/base_support.py"
        Import["from terminalsize<br/>import get_terminal_size"] --> TruncateFunc["truncate_str(data)"]
        TruncateFunc --> GetSize["cols, rows =<br/>get_terminal_size()"]
        GetSize --> Calculate["size = cols - 3"]
        Calculate --> Truncate["data[:size] + '..'<br/>if len > size"]
        
        TruncateFunc --> ExportLog["export_log(msg)"]
        ExportLog --> PrintLock["print_lock.acquire()"]
        PrintLock --> Print["print(print_str)"]
    end
    
    subgraph "exporters/terminalsize.py"
        GetSizeFunc["get_terminal_size()"] --> Platform["Platform-specific<br/>detection"]
    end
    
    GetSize -.->|"Calls"| GetSizeFunc
```

The integration flow:
1. `export_log()` is called with a log message [exporters/base_support.py:151]()
2. `truncate_str()` is invoked to fit the message to terminal width [exporters/base_support.py:152]()
3. `get_terminal_size()` retrieves current terminal dimensions [exporters/base_support.py:145]()
4. Message is truncated to `cols - 3` characters, appending `..` if truncation occurred [exporters/base_support.py:146-147]()
5. The truncated message is printed with thread-safe locking [exporters/base_support.py:169-172]()

This ensures that progress messages during parallel source file processing do not wrap across multiple lines, maintaining clean, readable output even when processing dozens of files concurrently.

**Sources:** [exporters/base_support.py:31, 144-147, 151-172]()

## Default Fallback Behavior

If all platform-specific detection methods fail, the module returns a default terminal size of `(80, 25)` - a standard 80-column by 25-row terminal:

```python
if tuple_xy is None:
    print("default")
    tuple_xy = (80, 25)    # default value
return tuple_xy
```

This default ensures that the system continues to function even when running in non-interactive environments (such as CI/CD pipelines, cron jobs, or redirected output) where terminal size cannot be determined.

**Sources:** [exporters/terminalsize.py:28-31]()

## Module Structure

The module exports the following functions:

| Function | Visibility | Purpose |
|----------|-----------|---------|
| `get_terminal_size()` | Public | Main entry point for terminal size detection |
| `_get_terminal_size_windows()` | Private | Windows-specific detection using Console API |
| `_get_terminal_size_tput()` | Private | Cross-platform fallback using tput command |
| `_get_terminal_size_linux()` | Private | Unix/Linux detection using ioctl |

The module includes a standalone test harness at the bottom that prints the detected terminal dimensions when run directly:

```python
if __name__ == "__main__":
    sizex, sizey = get_terminal_size()
    print('width =', sizex, 'height =', sizey)
```

**Sources:** [exporters/terminalsize.py:90-92]()

---

# Page: Python 2/3 Compatibility

# Python 2/3 Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/terminalsize.py](exporters/terminalsize.py)
- [others/__init__.py](others/__init__.py)
- [others/py3compat.py](others/py3compat.py)
- [others/tarjan_sort.py](others/tarjan_sort.py)

</details>



## Purpose and Scope

This document describes the compatibility layer that enables Pigaios to run on both Python 2 and Python 3 interpreters. Pigaios must support multiple Python versions because it integrates with IDA Pro, which may use either Python 2 or Python 3 depending on the IDA version, while also providing standalone command-line tools that users may run in various Python environments.

This page focuses specifically on the compatibility mechanisms and patterns used. For information about terminal utilities, see [Terminal Size Detection](#9.2). For general utility modules, see [Utilities and Helpers](#9).

## Compatibility Requirements

Pigaios faces unique compatibility challenges due to its dual-environment nature:

| Component | Python Version Requirement | Reason |
|-----------|---------------------------|---------|
| IDA Pro Plugins (`sourceimp_ida.py`, `sourcexp_ida.py`) | Matches IDA Pro's Python | IDA Pro 6.x uses Python 2.7; IDA Pro 7.x+ uses Python 3 |
| CLI Tools (`srcbindiff.py`) | User's system Python | May be Python 2.7 or Python 3.x |
| Clang Exporter | Python 2.7 or 3.x | Depends on Clang Python bindings availability |
| ML Components | Python 3.x preferred | scikit-learn has better Python 3 support |

The system uses a minimal compatibility layer rather than comprehensive translation libraries to maintain simplicity and reduce dependencies.

**Sources:** Context from high-level architecture diagrams, `exporters/terminalsize.py:1`, `others/py3compat.py:1-8`

## Compatibility Architecture

The following diagram shows how the compatibility layer integrates across Pigaios components:

```mermaid
graph TB
    subgraph "Core Compatibility Module"
        PY3COMPAT["others/py3compat.py<br/>INTEGER_TYPES<br/>long"]
    end
    
    subgraph "Import Locations"
        CORE["sourceimp_core.py<br/>Core matching logic"]
        EXPORT["exporters/*<br/>Feature extraction"]
        ML["ml/*<br/>ML components"]
        TOOLS["srcbindiff.py<br/>CLI tools"]
    end
    
    subgraph "Runtime Environments"
        IDA2["IDA Pro 6.x<br/>Python 2.7"]
        IDA3["IDA Pro 7.x<br/>Python 3.x"]
        SYS2["System Python 2.7"]
        SYS3["System Python 3.x"]
    end
    
    PY3COMPAT --> CORE
    PY3COMPAT --> EXPORT
    PY3COMPAT --> ML
    PY3COMPAT --> TOOLS
    
    CORE --> IDA2
    CORE --> IDA3
    TOOLS --> SYS2
    TOOLS --> SYS3
    EXPORT --> IDA2
    EXPORT --> IDA3
    EXPORT --> SYS2
    EXPORT --> SYS3
    
    IDA2 -.->|"provides Python 2 runtime"| PY3COMPAT
    IDA3 -.->|"provides Python 3 runtime"| PY3COMPAT
    SYS2 -.->|"provides Python 2 runtime"| PY3COMPAT
    SYS3 -.->|"provides Python 3 runtime"| PY3COMPAT
```

**Sources:** `others/py3compat.py:1-8`, context from architecture overview

## The `py3compat.py` Module

The `others/py3compat.py` module provides the primary compatibility layer for handling differences between Python 2 and Python 3.

### Integer Type Compatibility

The most significant compatibility issue addressed is the handling of integer types:

**Python 2 Behavior:**
- Has two integer types: `int` (native machine integers) and `long` (arbitrary precision integers)
- `long` literals use `L` suffix: `123456789L`
- Type checking requires checking both: `isinstance(x, (int, long))`

**Python 3 Behavior:**
- Has single unified `int` type (arbitrary precision)
- No `long` type exists; `long` is not a built-in name
- Type checking uses: `isinstance(x, int)`

The compatibility module handles this at [others/py3compat.py:2-7]():

```python
try:
  INTEGER_TYPES = (int, long)
except NameError:
  long = int
  INTEGER_TYPES = (int,)
```

This pattern works as follows:

1. **Python 2 execution:** The `try` block succeeds because `long` exists. `INTEGER_TYPES` is set to `(int, long)` for comprehensive type checking.

2. **Python 3 execution:** The `try` block raises `NameError` because `long` doesn't exist. The `except` block creates `long` as an alias for `int` and sets `INTEGER_TYPES` to `(int,)`.

**Sources:** `others/py3compat.py:2-7`

## Usage Patterns

### Importing the Compatibility Layer

Modules that need to handle integer types should import from `py3compat`:

```python
from others.py3compat import INTEGER_TYPES, long
```

This provides:
- `INTEGER_TYPES`: Tuple for use with `isinstance()` checks
- `long`: Either the native Python 2 `long` or Python 3 `int` alias

### Type Checking Pattern

The recommended pattern for checking if a value is any integer type:

```python
if isinstance(value, INTEGER_TYPES):
    # Handle integer value
    pass
```

This works identically in both Python 2 and Python 3.

### Creating Long Integers

When creating long integer literals (e.g., for addresses, large constants):

```python
# Instead of: value = 0x12345678L  # Only works in Python 2
value = long(0x12345678)  # Works in both versions
```

**Sources:** `others/py3compat.py:2-7`

## Print Function Compatibility

Several modules use the `print_function` future import to enable Python 3-style print syntax in Python 2:

At [exporters/terminalsize.py:3]():
```python
from __future__ import print_function
```

This allows using `print()` as a function rather than a statement:

```python
# Python 3 style (works in Python 2 with __future__ import)
print('width =', sizex, 'height =', sizey)

# Instead of Python 2 statement style:
# print 'width =', sizex, 'height =', sizey
```

The `__future__` import must appear before any other code except docstrings and comments.

**Sources:** `exporters/terminalsize.py:1-3`, `exporters/terminalsize.py:92`

## Compatibility Decision Tree

The following diagram illustrates how Pigaios determines which compatibility mechanisms to apply:

```mermaid
graph TB
    START["Module Initialization"]
    
    CHECK_LONG{"Does 'long'<br/>type exist?"}
    PY2["Python 2 Detected"]
    PY3["Python 3 Detected"]
    
    SET_PY2["INTEGER_TYPES = (int, long)<br/>long = long"]
    SET_PY3["INTEGER_TYPES = (int,)<br/>long = int"]
    
    IMPORT_PRINT{"Uses print<br/>statements?"}
    ADD_FUTURE["from __future__ import print_function"]
    NO_FUTURE["Native print() function"]
    
    RUNTIME["Application Code"]
    USE_COMPAT["Use INTEGER_TYPES for isinstance()<br/>Use long() for creating values"]
    
    START --> CHECK_LONG
    CHECK_LONG -->|"try: long"| PY2
    CHECK_LONG -->|"except NameError"| PY3
    
    PY2 --> SET_PY2
    PY3 --> SET_PY3
    
    SET_PY2 --> IMPORT_PRINT
    SET_PY3 --> IMPORT_PRINT
    
    IMPORT_PRINT -->|"Yes"| ADD_FUTURE
    IMPORT_PRINT -->|"No (modern code)"| NO_FUTURE
    
    ADD_FUTURE --> RUNTIME
    NO_FUTURE --> RUNTIME
    
    RUNTIME --> USE_COMPAT
```

**Sources:** `others/py3compat.py:2-7`, `exporters/terminalsize.py:3`

## Additional Compatibility Considerations

While not explicitly implemented in dedicated modules, developers working with Pigaios should be aware of other Python 2/3 differences:

### String and Bytes

| Aspect | Python 2 | Python 3 |
|--------|----------|----------|
| Default string type | `str` (bytes) | `str` (unicode) |
| Bytes type | `str` or `bytes` | `bytes` only |
| Unicode type | `unicode` | `str` |
| String literals | `"text"` or `u"text"` | `"text"` (unicode) or `b"bytes"` |

### Dictionary Methods

| Method | Python 2 | Python 3 |
|--------|----------|----------|
| `.keys()` | Returns list | Returns view object |
| `.values()` | Returns list | Returns view object |
| `.items()` | Returns list | Returns view object |
| `.iterkeys()` | Returns iterator | Removed (use `.keys()`) |
| `.itervalues()` | Returns iterator | Removed (use `.values()`) |
| `.iteritems()` | Returns iterator | Removed (use `.items()`) |

### Division Operator

| Operation | Python 2 | Python 3 |
|-----------|----------|----------|
| `5 / 2` | `2` (integer division) | `2.5` (true division) |
| `5 // 2` | `2` (floor division) | `2` (floor division) |

**Sources:** General Python compatibility knowledge

## Compatibility Testing Strategy

To ensure Pigaios works correctly across Python versions:

```mermaid
graph LR
    subgraph "Test Environments"
        T1["IDA Pro 6.x<br/>Python 2.7"]
        T2["IDA Pro 7.x<br/>Python 3.x"]
        T3["Standalone<br/>Python 2.7"]
        T4["Standalone<br/>Python 3.6+"]
    end
    
    subgraph "Test Scenarios"
        S1["Export from IDA"]
        S2["Import to IDA"]
        S3["CLI Source Export"]
        S4["ML Training"]
    end
    
    T1 --> S1
    T1 --> S2
    T2 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S3
    T4 --> S4
    
    S1 -.->|"Validates"| COMPAT["py3compat module<br/>INTEGER_TYPES usage"]
    S2 -.->|"Validates"| COMPAT
    S3 -.->|"Validates"| COMPAT
    S4 -.->|"Validates"| COMPAT
```

**Sources:** Context from architecture overview, testing requirements inferred from dual-environment support

## Implementation Guidelines

When adding new code to Pigaios, follow these guidelines to maintain compatibility:

### For Integer Handling

```python
# ✓ CORRECT
from others.py3compat import INTEGER_TYPES, long

def process_address(addr):
    if isinstance(addr, INTEGER_TYPES):
        return long(addr) & 0xFFFFFFFF
    return None

# ✗ INCORRECT
def process_address(addr):
    if isinstance(addr, (int, long)):  # NameError in Python 3
        return long(addr)
```

### For Print Statements

```python
# ✓ CORRECT
from __future__ import print_function

def debug_message(msg):
    print("DEBUG:", msg)

# ✗ INCORRECT (Python 2 only)
def debug_message(msg):
    print "DEBUG:", msg
```

### For Division

```python
# ✓ CORRECT (explicit about intent)
quotient = total // count      # Floor division
ratio = float(total) / count   # True division

# ✗ AMBIGUOUS
result = total / count  # Behavior differs between Python 2/3
```

**Sources:** `others/py3compat.py:2-7`, `exporters/terminalsize.py:3`, Python compatibility best practices

## Module Dependencies

The compatibility layer has minimal dependencies:

```mermaid
graph TB
    PY3COMPAT["others/py3compat.py"]
    BUILTINS["Python Built-ins<br/>(int, long)"]
    
    PY3COMPAT -->|"Uses"| BUILTINS
    
    CONSUMERS["Other Modules"]
    CONSUMERS -->|"Import from"| PY3COMPAT
    
    style PY3COMPAT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The module has no external dependencies and only relies on Python built-in types, making it safe to import from any context.

**Sources:** `others/py3compat.py:1-8`, `others/__init__.py:1`

## Future Compatibility Considerations

As Python 2 reached end-of-life on January 1, 2020, the long-term trajectory is:

1. **Current State:** Full Python 2/3 compatibility maintained for IDA Pro 6.x support
2. **Transition Period:** Gradual migration as users upgrade to IDA Pro 7.x
3. **Future State:** Python 3-only codebase once IDA Pro 6.x support is dropped

The minimal nature of the `py3compat` module makes it easy to remove when Python 2 support is no longer needed. The module can be deleted and all imports replaced with standard Python 3 constructs:

```python
# When Python 2 support is dropped:
# - Remove: from others.py3compat import INTEGER_TYPES, long
# - Replace: isinstance(x, INTEGER_TYPES) → isinstance(x, int)
# - Replace: long(x) → int(x)
# - Remove: from __future__ import print_function
```

**Sources:** `others/py3compat.py:1-8`, context from IDA Pro version compatibility requirements

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_core.py](sourceimp_core.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This page provides detailed technical reference material for Pigaios, including configuration file formats, command-line tool options, database schemas, and core API constants. This reference is intended for developers who need quick lookup of technical details or users customizing Pigaios for specific workflows.

For practical usage examples, see [Quick Start Tutorial](#2.2). For architectural concepts, see [Architecture Overview](#3). For database schema usage, see [Database Schema](#3.3).

---

## Configuration File Format

Pigaios uses an INI-style configuration file (default name: `sbd.project`) to define source code parsing projects. This file is created by `srcbindiff.py -create` and edited by users to customize parsing behavior.

### File Structure

The configuration file contains three main sections:

```ini
[GENERAL]
includes = /usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include
inlines = 0

[PROJECT]
cflags = -Izlib_dir -Izlib_dir/include
cxxflags = -Izlib_dir -Izlib_dir/include
export-file = zlib-1.2.11.sqlite
export-header = zlib-1.2.11-exported.h
export-indent = clang-format -i

[FILES]
src/file1.c = 1
src/file2.cpp = 0
```

### Section: GENERAL

Defines global settings for the Clang parser.

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `includes` | Path | System include directory for Clang headers | `/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include` |
| `inlines` | Integer (0/1) | Whether to analyze inline functions (0=disabled, 1=enabled) | `0` |

The `includes` path is automatically detected by running `clang -print-file-name=include` during project creation.

### Section: PROJECT

Defines project-specific compilation and export settings.

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `cflags` | String | Compiler flags for C files (typically include paths) | `-Izlib_dir -Izlib_dir/include` |
| `cxxflags` | String | Compiler flags for C++ files | `-Izlib_dir -Izlib_dir/include` |
| `export-file` | Filename | Output SQLite database filename | `zlib-1.2.11.sqlite` |
| `export-header` | Filename | Output header file containing exported definitions | `zlib-1.2.11-exported.h` |
| `export-indent` | Command | Command to format the exported header file | `clang-format -i` |

### Section: FILES

Lists all source files to be analyzed, with a status flag.

Each line has the format: `filepath = status`

- **filepath**: Relative or absolute path to a C/C++/Objective-C source file
- **status**: `1` to enable parsing, `0` to disable

Example:
```ini
[FILES]
zlib.c = 1
deflate.c = 1
examples/test.c = 0
```

Files with status `0` are ignored during export. This allows selective compilation without deleting entries from the configuration file.

**Sources:** [srcbindiff.py:44-105](), [README.md:54-88]()

---

## Command-Line Reference

### srcbindiff.py

The primary command-line tool for creating projects and exporting source code features.

```bash
srcbindiff.py <options>
```

#### Options

| Option | Description |
|--------|-------------|
| `-create` or `-c` | Create a new project file in the current directory by discovering all source files |
| `-export` or `-e` | Parse source files and export features to SQLite database |
| `-project <file>` | Specify custom project filename (default: `sbd.project`) |
| `-clang` | Use Clang Python bindings for parsing (default, currently only option) |
| `--no-parallel` | Disable parallel compilation (useful for small codebases or debugging) |
| `--profile-export` or `-p` | Run export with profiling enabled and show timing statistics |
| `--analyze-headers` | Include header files (`.h`, `.hpp`) in analysis, not just source files |
| `-test` or `-t` | Test for availability of required exporters (Clang bindings) |
| `-help` or `-h` | Display usage information |

#### Workflow Example

```bash
# Create project
cd /path/to/source
srcbindiff.py -create

# Edit sbd.project to customize flags/files

# Export features
srcbindiff.py -export
```

#### Parallel Processing

By default, `srcbindiff.py -export` uses multiprocessing to parse files in parallel. The number of worker processes equals the number of CPU cores. Use `--no-parallel` to disable this for debugging or when overhead exceeds benefits.

**Sources:** [srcbindiff.py:134-156](), [srcbindiff.py:158-204]()

### sourcexp_ida.py

IDA Pro plugin for exporting binary features. Not a command-line tool; loaded via IDA's plugin system.

#### Usage in IDA

1. Load binary in IDA Pro
2. Run script: `File > Script file... > sourcexp_ida.py`
3. Plugin exports features to SQLite database with same name as IDB

#### Optional: Project Hooks

Can be customized by creating a `project_hooks.py` file with a `PigaiosHooks` class to control export behavior.

**Sources:** Architecture diagrams, [IDA Pro Integration](#8)

### sourceimp_ida.py

IDA Pro plugin for importing matches from source databases. Not a command-line tool; loaded via IDA's plugin system.

#### Usage in IDA

1. Export binary features using `sourcexp_ida.py`
2. Run script: `File > Script file... > sourceimp_ida.py`
3. Select source database in dialog
4. Configure matching thresholds
5. Review matches in interactive chooser
6. Import selected symbols

**Sources:** Architecture diagrams, [Import Plugin Overview](#8.1)

### pigaios_ml.py

Machine learning model training and testing tool.

```bash
pigaios_ml.py <options>
```

#### Options

| Option | Description |
|--------|-------------|
| `-multi` or `-m` | Use multi-classifier ensemble (Decision Tree, Naive Bayes, Gradient Boosting, Random Forest) |
| `-single` or `-s` | Use single Decision Tree classifier |
| `-train` or `-t` | Train model on dataset and save to `clf.pkl` |
| `-test` | Test model accuracy on dataset |
| `-dataset <file>` | Specify dataset CSV file (default: `dataset.csv`) |

#### Example

```bash
# Train multi-classifier
python pigaios_ml.py -multi -train -dataset training_data.csv

# Test model accuracy
python pigaios_ml.py -multi -test -dataset test_data.csv
```

**Sources:** [Machine Learning Enhancement](#7), [ml/pigaios_ml.py]()

### pigaios_create_dataset.py

Tool for generating training datasets from matched source/binary pairs.

```bash
pigaios_create_dataset.py <source.sqlite> <binary.sqlite> <output.csv>
```

Extracts feature vectors from known good/bad function matches to create training data for the ML model.

**Sources:** [Dataset Creation Tool](#7.3)

---

## Database Schema Reference

Pigaios uses SQLite databases with identical schemas for both source and binary feature storage. Binary databases attach source databases as `src.` schema.

### Core Tables

```mermaid
erDiagram
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ constants : "has"
    functions ||--o{ source_files : "declared_in"
    
    functions {
        INTEGER id PK
        INTEGER ea "binary address or 0 for source"
        TEXT name
        TEXT prototype
        INTEGER conditions
        INTEGER constants
        TEXT constants_json
        INTEGER loops
        INTEGER switchs
        TEXT switchs_json
        INTEGER calls
        INTEGER externals
        INTEGER recursive
        INTEGER globals
        TEXT callees_json
        TEXT source "source code"
        TEXT basename "source filename"
        TEXT guessed_name "for binaries"
        TEXT all_guessed_names "JSON array"
    }
    
    callgraph {
        INTEGER id PK
        INTEGER caller FK
        INTEGER callee FK
    }
    
    constants {
        INTEGER id PK
        INTEGER func_id FK
        TEXT constant
    }
    
    source_files {
        INTEGER id PK
        INTEGER ea
        TEXT basename
    }
```

### Table: functions

Primary table storing extracted features for each function.

| Column | Type | Description | Source | Binary |
|--------|------|-------------|--------|--------|
| `id` | INTEGER | Primary key, auto-increment | ✓ | ✓ |
| `ea` | INTEGER | Effective address (0 for source functions) | 0 | Address |
| `name` | TEXT | Function name | ✓ | ✓ |
| `prototype` | TEXT | Function prototype/signature | ✓ | - |
| `conditions` | INTEGER | Number of conditional statements | ✓ | ✓ |
| `constants` | INTEGER | Number of constants | ✓ | ✓ |
| `constants_json` | TEXT | JSON array of constant values | ✓ | ✓ |
| `loops` | INTEGER | Number of loops | ✓ | ✓ |
| `switchs` | INTEGER | Number of switch statements | ✓ | ✓ |
| `switchs_json` | TEXT | JSON object with switch case details | ✓ | ✓ |
| `calls` | INTEGER | Number of function calls | ✓ | ✓ |
| `externals` | INTEGER | Number of external function calls | ✓ | ✓ |
| `recursive` | INTEGER | 1 if recursive, 0 otherwise | ✓ | ✓ |
| `globals` | INTEGER | Number of global variable references | ✓ | ✓ |
| `callees_json` | TEXT | JSON array of called function names | ✓ | ✓ |
| `source` | TEXT | Full source code of function | ✓ | - |
| `basename` | TEXT | Source filename | ✓ | - |
| `guessed_name` | TEXT | Heuristically guessed name | - | ✓ |
| `all_guessed_names` | TEXT | JSON array of all name guesses | - | ✓ |

### Table: callgraph

Stores caller-callee relationships for building function call graphs.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `caller` | INTEGER | Function ID of caller (FK to functions.id) |
| `callee` | INTEGER | Function ID of callee (FK to functions.id) |

**Note:** In binary databases, `caller` and `callee` may reference effective addresses rather than IDs for external functions.

### Table: constants

Stores individual constants found in each function for rare constant matching.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `func_id` | INTEGER | Function ID (FK to functions.id) |
| `constant` | TEXT | Constant value (string or numeric) |

Used by the SAME_RARE_CONSTANT heuristic to find functions with uncommon constants.

### Table: source_files

Maps binary effective addresses to source filenames (binary databases only).

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `ea` | INTEGER | Binary effective address |
| `basename` | TEXT | Source filename extracted from debug info or strings |

Used by the SAME_SOURCE_FILE heuristic.

### Table: definitions

Stores structure, enum, and typedef definitions extracted from source code.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `name` | TEXT | Name of the type definition |
| `type` | TEXT | Definition type: 'struct', 'enum', 'typedef' |
| `definition` | TEXT | C code definition |

**Sources:** [sourceimp_core.py:203-211](), [Database Schema](#3.3), [Feature Extraction Subsystems](#diagram-5)

---

## Core Constants and Heuristics

### Comparison Fields

The `COMPARE_FIELDS` list defines which function attributes are compared during matching:

```python
COMPARE_FIELDS = [
    "name",           # Function name
    "conditions",     # Number of conditionals
    "constants_json", # Array of constants
    "loops",          # Number of loops
    "switchs",        # Number of switch statements
    "switchs_json",   # Switch case details
    "calls",          # Number of function calls
    "externals",      # Number of external calls
    "recursive",      # Recursion flag
    "globals",        # Number of global references
    "callees_json"    # Array of called functions
]
```

**Sources:** [sourceimp_core.py:73-75]()

### ML Feature Fields

The `ML_FIELDS_ORDER` list defines the feature vector order for machine learning:

```python
ML_FIELDS_ORDER = [
    'bin_calls', 'bin_conditions', 'bin_externals',
    'bin_globals', 'bin_loops', 'bin_recursive', 'bin_switchs',
    'callees_json_bin_total', 'callees_json_matched', 
    'callees_json_non_matched', 'callees_json_src_total',
    'calls_diff', 'conditions_diff',
    'constants_json_bin_total', 'constants_json_matched',
    'constants_json_non_matched', 'constants_json_src_total',
    'externals_diff', 'globals_diff', 'heuristic',
    'loops_diff', 'recursive_diff', 'src_calls',
    'src_conditions', 'src_externals', 'src_globals',
    'src_loops', 'src_recursive', 'src_switchs',
    'switchs_diff', 'switchs_json',
    'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses'
]
```

This 33-element feature vector is used by the ML classifier for scoring function pairs.

**Sources:** [sourceimp_core.py:77-86]()

### Heuristic Constants

Pigaios uses seven matching heuristics, each with an assigned ID and weight:

```mermaid
graph TB
    subgraph "Heuristic Types"
        H0["ATTRIBUTES_MATCHING = 0<br/>Weight: 1.0<br/>ML Weight: 1.0"]
        H1["SAME_RARE_CONSTANT = 1<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H2["NEARBY_FUNCTION = 2<br/>Weight: 0.8<br/>ML Weight: 4.0"]
        H3["CALLGRAPH_MATCH = 3<br/>Weight: 0.7<br/>ML Weight: 9.0"]
        H4["SPECIFIC_CALLEE_SEARCH = 4<br/>Weight: 0.7<br/>ML Weight: 5.0"]
        H5["SAME_SOURCE_FILE = 5<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H6["SAME_GUESSED_FUNCTION = 6<br/>Weight: 1.0<br/>ML Weight: 2.0"]
    end
    
    subgraph "Usage"
        INIT["Initial SQL Queries"]
        GRAPH["Callgraph Expansion"]
    end
    
    H0 --> INIT
    H1 --> INIT
    H5 --> INIT
    H6 --> INIT
    
    H2 --> GRAPH
    H3 --> GRAPH
    H4 --> GRAPH
```

#### Heuristic Definitions

| Constant | Value | Weight | ML Weight | Description |
|----------|-------|--------|-----------|-------------|
| `ATTRIBUTES_MATCHING` | 0 | 1.0 | 1.0 | Functions match on multiple attributes (conditions, constants, loops) |
| `SAME_RARE_CONSTANT` | 1 | 1.0 | 2.0 | Functions share an uncommon constant value |
| `NEARBY_FUNCTION` | 2 | 0.8 | 4.0 | Functions are spatially adjacent in databases |
| `CALLGRAPH_MATCH` | 3 | 0.7 | 9.0 | Functions discovered via caller/callee relationships |
| `SPECIFIC_CALLEE_SEARCH` | 4 | 0.7 | 5.0 | Functions match as callees during comparison |
| `SAME_SOURCE_FILE` | 5 | 1.0 | 2.0 | Binary function has debug info pointing to source filename |
| `SAME_GUESSED_FUNCTION` | 6 | 1.0 | 2.0 | Binary has heuristically guessed name matching source |

#### Weight Usage

- **Weight**: Multiplier applied to comparison score for non-ML scoring
- **ML Weight**: Divisor applied when ML score enhances non-ML score

Higher ML weights (like CALLGRAPH_MATCH = 9.0) indicate the ML model is trusted more for those heuristics.

**Sources:** [sourceimp_core.py:88-116]()

### Scoring Formulas

```mermaid
graph LR
    subgraph "Score Calculation"
        COMPARE["compare_functions()"]
        
        FIELDS["Compare COMPARE_FIELDS<br/>Base score calculation"]
        HEUR["Apply heuristic weight<br/>score *= HEURISTICS[heur]"]
        ML["Get ML probability<br/>ml = model.predict_proba()"]
        QR["Quick ratio decompiled code<br/>qr = quick_ratio()"]
        
        ADJUST["Adjust with ML/QR<br/>if ml > score:<br/>  score += ml / ML_HEURISTICS[heur]<br/>score += qr"]
        
        FINAL["final_score = min(score, 1.0)"]
    end
    
    COMPARE --> FIELDS
    FIELDS --> HEUR
    HEUR --> ML
    ML --> QR
    QR --> ADJUST
    ADJUST --> FINAL
```

**Final Score Formula:**
```
base_score = (sum of field comparisons) / len(COMPARE_FIELDS)
weighted_score = base_score * HEURISTICS[heuristic]

if ml_score > weighted_score and weighted_score < min_display_level:
    adjusted_score = weighted_score + (ml_score / ML_HEURISTICS[heuristic])
elif ml_score > weighted_score:
    adjusted_score = weighted_score + 0.3
else:
    adjusted_score = weighted_score

if decompiled_code_available:
    adjusted_score += quick_ratio(decompiled, source)

final_score = min(adjusted_score, 1.0)
```

**Sources:** [sourceimp_core.py:266-484]()

---

## CBinaryToSourceImporter API

The core matching engine class used both standalone and within IDA Pro.

### Class Definition

```python
class CBinaryToSourceImporter:
    def __init__(self, db_path)
```

**Constructor Parameters:**
- `db_path` (str): Path to binary SQLite database

**Sources:** [sourceimp_core.py:157-186]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `db_path` | str | Path to binary database |
| `db` | sqlite3.Connection | Database connection with source DB attached as `src` |
| `min_level` | float | Minimum score to add match (default: auto-calculated) |
| `min_display_level` | float | Minimum score to display match (default: auto-calculated) |
| `max_cartesian_product` | int | Maximum caller×callee combinations (default: 10000) |
| `best_matches` | dict | Dictionary of best matches: `{src_id: (ea, name, heur, score, reasons, ml, qr)}` |
| `dubious_matches` | dict | Debug storage for rejected matches |
| `ml_model` | CPigaiosMultiClassifier | Loaded ML model (if available) |

### Core Methods

#### find_initial_rows()

Discovers seed matches using SQL queries with multiple heuristics.

```python
def find_initial_rows(self) -> bool
```

**Returns:** True if any matches found, False otherwise

Executes SQL queries for:
1. Attribute matching (conditions, constants, loops)
2. Rare constant matching
3. Guessed function name matching
4. Source file matching

**Sources:** [sourceimp_core.py:493-624]()

#### find_callgraph_matches()

Iteratively expands matches by traversing callgraph relationships.

```python
def find_callgraph_matches(self)
```

For each discovered match, searches for:
- Nearby functions (spatially adjacent in databases)
- Caller functions
- Callee functions

Continues iteration until no new matches discovered.

**Sources:** [sourceimp_core.py:839-877]()

#### compare_functions()

Compares two functions and returns similarity score with reasons.

```python
def compare_functions(self, src_id, bin_id, heuristic) -> (float, list, float, float)
```

**Parameters:**
- `src_id` (int): Source function ID
- `bin_id` (int): Binary function ID
- `heuristic` (int): Heuristic constant

**Returns:** Tuple of (score, reasons, ml_score, quick_ratio)
- `score` (float): Final similarity score [0.0-1.0]
- `reasons` (list): List of string explanations
- `ml_score` (float): ML model probability
- `quick_ratio` (float): Decompiled code similarity

**Sources:** [sourceimp_core.py:266-484]()

#### choose_best_matches()

Resolves conflicts when multiple source/binary functions match each other.

```python
def choose_best_matches(self, is_final=False)
```

**Parameters:**
- `is_final` (bool): If True, use `min_display_level`; otherwise use `min_level`

Removes matches where:
- Score below threshold
- Appears to be false positive (name mismatch)
- Lower score than competing match for same source/binary function

**Sources:** [sourceimp_core.py:879-927]()

### Method Call Sequence

```mermaid
sequenceDiagram
    participant User
    participant Importer as CBinaryToSourceImporter
    participant DB as SQLite Database
    participant ML as ML Model
    
    User->>Importer: __init__(db_path)
    Importer->>DB: Connect and attach source DB
    
    User->>Importer: find_initial_rows()
    Importer->>DB: Execute SQL queries
    DB-->>Importer: Initial candidate rows
    loop For each candidate
        Importer->>Importer: compare_functions()
        Importer->>DB: Fetch function details
        opt ML available
            Importer->>ML: predict_proba()
            ML-->>Importer: ML score
        end
        Importer->>Importer: add_match()
    end
    
    User->>Importer: find_callgraph_matches()
    loop Iterations until convergence
        loop For each match
            Importer->>Importer: find_nearby_functions()
            Importer->>Importer: find_one_callgraph_match(callee)
            Importer->>Importer: find_one_callgraph_match(caller)
        end
        Importer->>Importer: choose_best_matches()
    end
    
    User->>Importer: choose_best_matches(is_final=True)
    Importer-->>User: best_matches dictionary
```

**Sources:** [sourceimp_core.py:157-927](), [Core Matching Algorithm](#6.1)

---

## Environment Variables

Pigaios respects the following environment variables:

| Variable | Effect |
|----------|--------|
| `DIAPHORA_PROFILE` | If set (any value), enables SQL query profiling and logs slow queries (>0.5s) |

**Usage:**
```bash
export DIAPHORA_PROFILE=1
python sourceimp_ida.py
```

**Sources:** [sourceimp_core.py:144-154]()

---

This reference provides the technical details needed to use, customize, or extend Pigaios. For conceptual understanding, refer to the architecture pages. For practical workflows, see the tutorial and plugin documentation.

---

# Page: Configuration File Format

# Configuration File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [srcbindiff.py](srcbindiff.py)

</details>



This document describes the structure and contents of the `sbd.project` configuration file used by Pigaios to define source code projects for analysis. This file controls which source files are parsed, what compilation flags are used, and where output is generated.

For information about using the command-line tool to create and export projects, see [Command-Line Reference](#10.2). For details about the resulting database schema, see [Database Schema Reference](#10.3).

---

## Overview

The `sbd.project` file is an INI-style configuration file created by `srcbindiff.py -create` that defines a source code project for analysis. It specifies:
- Compiler include paths and general parsing settings
- Project-specific compilation flags (CFLAGS, CXXFLAGS)
- Output file locations for SQLite databases and exported headers
- A list of source files to include in the analysis

The configuration file is read by [srcbindiff.py:108-127]() when exporting source code features to SQLite databases.

**Sources:** [README.md:42-88](), [srcbindiff.py:47-105]()

---

## File Format Structure

The configuration file uses Python's `ConfigParser` format (standard INI file format) with three main sections:

```mermaid
graph TB
    PROJ["sbd.project<br/>ConfigParser INI Format"]
    
    PROJ --> GENERAL["[GENERAL]<br/>Clang Configuration"]
    PROJ --> PROJECT["[PROJECT]<br/>Build Configuration"]
    PROJ --> FILES["[FILES]<br/>Source File List"]
    
    GENERAL --> G1["includes = path"]
    GENERAL --> G2["inlines = 0|1"]
    
    PROJECT --> P1["cflags = flags"]
    PROJECT --> P2["cxxflags = flags"]
    PROJECT --> P3["export-file = name.sqlite"]
    PROJECT --> P4["export-header = name.h"]
    PROJECT --> P5["export-indent = command"]
    
    FILES --> F1["path/to/file.c = 1"]
    FILES --> F2["path/to/file.cpp = 0"]
    FILES --> F3["..."]
```

**Configuration File Creation Flow:**

```mermaid
flowchart LR
    USER["User runs<br/>srcbindiff.py -create"]
    PROJ_CLASS["CSBDProject<br/>create_project()"]
    PARSER["ConfigParser.RawConfigParser<br/>optionxform = str"]
    CLANG["resolve_clang_includes()<br/>popen2: clang -print-file-name"]
    WALK["os.walk()<br/>Discover source files"]
    FILE["sbd.project<br/>Written to disk"]
    
    USER --> PROJ_CLASS
    PROJ_CLASS --> PARSER
    PROJ_CLASS --> CLANG
    PROJ_CLASS --> WALK
    PARSER --> FILE
    CLANG --> FILE
    WALK --> FILE
```

The file is created by [srcbindiff.py:59-105]() using `ConfigParser.RawConfigParser` with `optionxform = str` to preserve case sensitivity in option names.

**Sources:** [srcbindiff.py:50-105]()

---

## [GENERAL] Section

The `[GENERAL]` section contains global settings that apply to all source file parsing operations.

### Configuration Options

| Option | Type | Description | Default Behavior |
|--------|------|-------------|------------------|
| `includes` | Path | Clang's built-in include directory path | Auto-detected via `clang -print-file-name=include` |
| `inlines` | Integer | Whether to parse inline functions (0 or 1) | `0` (disabled) |

### includes Option

The `includes` option specifies the path to Clang's standard library headers. This path is automatically detected by executing `clang -print-file-name=include` via [srcbindiff.py:54-57](). If the path contains spaces, it is automatically quoted.

**Example:**
```ini
[GENERAL]
includes = /usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include
```

Or on systems with spaces in paths:
```ini
[GENERAL]
includes = "C:/Program Files/LLVM/lib/clang/5.0.0/include"
```

### inlines Option

The `inlines` option controls whether inline functions are parsed and exported. Set to `0` to skip inline functions, or `1` to include them. Inline functions can add noise to the analysis if the source code heavily uses inline templates or macros.

**Sources:** [srcbindiff.py:54-74]()

---

## [PROJECT] Section

The `[PROJECT]` section contains project-specific build configuration and output settings.

### Configuration Options

| Option | Type | Description | Default Value |
|--------|------|-------------|---------------|
| `cflags` | String | Compiler flags for C source files | `-Iproject_dir -Iproject_dir/include` |
| `cxxflags` | String | Compiler flags for C++ source files | `-Iproject_dir -Iproject_dir/include` |
| `export-file` | Filename | Output SQLite database filename | `project_name.sqlite` |
| `export-header` | Filename | Output header file with type definitions | `project_name-exported.h` |
| `export-indent` | Command | Command to format exported header file | `clang-format -i` |

### cflags and cxxflags Options

These options specify compilation flags passed to the Clang parser when processing C and C++ source files respectively. The flags are automatically initialized with include paths pointing to the project directory and its `include/` subdirectory.

**Common use cases:**
- Adding include directories: `-I/path/to/headers`
- Defining preprocessor macros: `-DDEBUG_MODE -DVERSION=123`
- Setting language standards: `-std=c99` or `-std=c++11`
- Platform-specific flags: `-D_WIN32` or `-D__linux__`

**Example:**
```ini
[PROJECT]
cflags = -Izlib-1.2.11 -Izlib-1.2.11/include -DHAVE_CONFIG_H
cxxflags = -Izlib-1.2.11 -Izlib-1.2.11/include -std=c++11
```

The flags are constructed at [srcbindiff.py:82-83]() using `os.path.relpath()` and forward slashes for cross-platform compatibility.

### export-file Option

Specifies the SQLite database filename where extracted features will be stored. The database contains tables for functions, callgraphs, constants, and type definitions (see [Database Schema Reference](#10.3)).

**Example:**
```ini
[PROJECT]
export-file = zlib-1.2.11.sqlite
```

The default filename is generated at [srcbindiff.py:84]() as `{project_basename}.sqlite`.

### export-header Option

Specifies the filename for the exported C header file containing structure, enum, and typedef definitions. This file is generated during the export process and can be used to import type information into IDA Pro.

**Example:**
```ini
[PROJECT]
export-header = zlib-1.2.11-exported.h
```

The default filename is generated at [srcbindiff.py:85]() as `{project_basename}-exported.h`.

### export-indent Option

Specifies a command to run on the exported header file to format it. This is typically a code formatting tool like `clang-format`. The command receives the filename as an argument via the `-i` flag.

**Example:**
```ini
[PROJECT]
export-indent = clang-format -i
```

Set to an empty value or omit to disable formatting:
```ini
[PROJECT]
export-indent = 
```

**Sources:** [srcbindiff.py:76-86]()

---

## [FILES] Section

The `[FILES]` section contains a list of source files to include in the analysis. Each entry maps a file path to an enabled/disabled flag.

### File Entry Format

Each line in the `[FILES]` section follows this format:
```ini
path/to/source.c = 1
```

Where:
- **Key**: Relative file path from the project directory
- **Value**: `1` to enable parsing, `0` to disable

File paths are automatically discovered by [srcbindiff.py:91-97]() using `os.walk()` and checking with `is_source_file()` or optionally `is_header_file()`.

### File Path Handling

Paths containing spaces are automatically quoted:
```ini
"path with spaces/source.c" = 1
```

All paths are converted to forward slashes (`/`) for cross-platform compatibility, even on Windows systems.

### Enabling/Disabling Files

To exclude a file from analysis, change its value from `1` to `0`:
```ini
examples/test.c = 0
contrib/broken.cpp = 0
```

This allows selective analysis without removing entries from the file. Files marked with `0` are skipped during the export process.

### File Type Detection

The file discovery process uses these functions from [exporters/base_support.py]():
- `is_source_file(name)`: Detects `.c`, `.cpp`, `.cc`, `.cxx`, `.c++` files
- `is_header_file(name)`: Detects `.h`, `.hpp`, `.hxx`, `.h++` files (only when `--analyze-headers` is used)

**Example FILES section:**
```ini
[FILES]
adler32.c = 1
compress.c = 1
crc32.c = 1
deflate.c = 1
gzclose.c = 1
gzlib.c = 1
examples/zpipe.c = 0
test/minigzip.c = 0
```

**Sources:** [srcbindiff.py:88-97](), [README.md:69-81]()

---

## Configuration File Example

Here is a complete example of an `sbd.project` file generated for the zlib project:

```ini
####################################################
# Default Source-Binary-Differ project configuration
####################################################
[GENERAL]
includes = /usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include
inlines = 0

[PROJECT]
cflags = -Izlib-1.2.11 -Izlib-1.2.11/include
cxxflags = -Izlib-1.2.11 -Izlib-1.2.11/include
export-file = zlib-1.2.11.sqlite
export-header = zlib-1.2.11-exported.h
export-indent = clang-format -i

[FILES]
adler32.c = 1
compress.c = 1
crc32.c = 1
deflate.c = 1
gzclose.c = 1
gzlib.c = 1
gzread.c = 1
gzwrite.c = 1
infback.c = 1
inffast.c = 1
inflate.c = 1
inftrees.c = 1
trees.c = 1
uncompr.c = 1
zutil.c = 1
examples/zpipe.c = 0
test/example.c = 0
```

**Sources:** [README.md:56-81]()

---

## Creating Configuration Files

Configuration files are created using the `srcbindiff.py` command-line tool with the `-create` option:

```bash
$ cd /path/to/source/project
$ srcbindiff.py -create
Project file 'sbd.project' created.
```

### Custom Project Filename

To use a different filename, use the `-project` option:

```bash
$ srcbindiff.py -create -project my_custom.cfg
Project file 'my_custom.cfg' created.
```

### Including Header Files

By default, only source files (`.c`, `.cpp`, etc.) are included. To also analyze header files, use the `--analyze-headers` flag:

```bash
$ srcbindiff.py -create --analyze-headers
```

This adds `.h`, `.hpp`, and other header files to the `[FILES]` section with `analyze_headers = True` set in [srcbindiff.py:52]() and checked in [srcbindiff.py:93]().

### Creation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff
    participant CSBDProject
    participant clang
    participant filesystem
    participant ConfigParser
    
    User->>srcbindiff: -create -project sbd.project
    srcbindiff->>CSBDProject: create_project(os.getcwd(), "sbd.project")
    CSBDProject->>filesystem: Check if file exists
    CSBDProject->>clang: popen2("clang -print-file-name=include")
    clang-->>CSBDProject: /usr/lib/llvm-3.8/.../include
    CSBDProject->>filesystem: os.walk(path) to find sources
    filesystem-->>CSBDProject: List of .c, .cpp, .h files
    CSBDProject->>ConfigParser: Create sections and options
    CSBDProject->>filesystem: Write sbd.project
    CSBDProject-->>srcbindiff: Success
    srcbindiff-->>User: "Project file 'sbd.project' created."
```

**Sources:** [srcbindiff.py:59-105](), [srcbindiff.py:171-175]()

---

## Modifying Configuration Files

After creation, the configuration file can be edited manually to customize the analysis:

### Common Modifications

**1. Excluding test and example files:**
```bash
$ grep -E "(test|example)" sbd.project
examples/zpipe.c = 1
examples/gzlog.c = 1
test/example.c = 1
```

Change these to `0` or remove the lines entirely.

**2. Adding additional include paths:**
```ini
[PROJECT]
cflags = -Izlib-1.2.11 -Izlib-1.2.11/include -I/usr/local/include
```

**3. Defining preprocessor macros:**
```ini
[PROJECT]
cflags = -Izlib-1.2.11 -DHAVE_CONFIG_H -DDEBUG_MODE=1
```

**4. Changing output locations:**
```ini
[PROJECT]
export-file = output/database/zlib.sqlite
export-header = output/headers/zlib-types.h
```

### Case Sensitivity

The configuration parser preserves case in option names due to `optionxform = str` at [srcbindiff.py:65](). This means `export-file` and `EXPORT-FILE` would be treated as different options (though the standard convention uses lowercase).

**Sources:** [srcbindiff.py:64-105](), [README.md:54-89]()

---

## Using Configuration Files

Once created and configured, the project file is used by the export process:

```bash
$ srcbindiff.py -export
Using a total of 8 thread(s)
[+] CC adler32.c -I/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include -I. -I./include
[+] CC compress.c -I/usr/lib/llvm-3.8/bin/../lib/clang/3.8.0/include -I. -I./include
...
```

### Export Process

The export process is implemented in [srcbindiff.py:108-132]():

```mermaid
flowchart TB
    USER["User: srcbindiff.py -export"]
    
    EXPORTER["CSBDExporter<br/>__init__(cfg_file, parallel)"]
    CLANGEXP["CClangExporter<br/>Load configuration"]
    PARSER["ConfigParser<br/>Read sbd.project"]
    
    SECTIONS["Parse sections:<br/>[GENERAL], [PROJECT], [FILES]"]
    
    COMPILE["For each enabled file:<br/>Parse with Clang<br/>Extract features"]
    
    DB["SQLite Database:<br/>export-file option"]
    HEADER["C Header File:<br/>export-header option"]
    
    USER --> EXPORTER
    EXPORTER --> CLANGEXP
    CLANGEXP --> PARSER
    PARSER --> SECTIONS
    SECTIONS --> COMPILE
    COMPILE --> DB
    COMPILE --> HEADER
```

### Configuration Loading

The `CClangExporter` class reads the configuration at [exporters/clang_exporter.py]() using `ConfigParser.read()`. It extracts:
1. `includes` from `[GENERAL]` → Passed to Clang parser
2. `cflags` and `cxxflags` from `[PROJECT]` → Used for compilation
3. `export-file` from `[PROJECT]` → SQLite database path
4. File list from `[FILES]` → Only files with value `1` are processed

### Specifying Custom Project Files

To use a non-default project file during export:

```bash
$ srcbindiff.py -export -project custom.cfg
```

The project file is passed to [srcbindiff.py:181]() via the `-project` command-line argument.

**Sources:** [srcbindiff.py:108-132](), [srcbindiff.py:176-182]()

---

## Configuration Options Reference Table

| Section | Option | Type | Purpose | Set By |
|---------|--------|------|---------|--------|
| `[GENERAL]` | `includes` | Path | Clang standard library headers | Auto-detected |
| `[GENERAL]` | `inlines` | 0\|1 | Parse inline functions | Default: 0 |
| `[PROJECT]` | `cflags` | String | C compilation flags | Auto-generated |
| `[PROJECT]` | `cxxflags` | String | C++ compilation flags | Auto-generated |
| `[PROJECT]` | `export-file` | Filename | Output SQLite database | Auto-generated |
| `[PROJECT]` | `export-header` | Filename | Output C header file | Auto-generated |
| `[PROJECT]` | `export-indent` | Command | Header formatter command | Default: clang-format |
| `[FILES]` | `<filepath>` | 0\|1 | Enable/disable source file | Auto-discovered |

**Sources:** [srcbindiff.py:64-97]()

---

# Page: Command-Line Reference

# Command-Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ml/pigaios_create_dataset.py](ml/pigaios_create_dataset.py)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This document provides a comprehensive reference for all command-line tools in the Pigaios system. It covers command syntax, options, and their effects on the matching pipeline.

For step-by-step tutorials on using these tools, see [Quick Start Tutorial](#2.2). For configuration file options referenced by these commands, see [Configuration File Format](#10.1). For programmatic usage of the underlying classes, see [API Reference](#10.4).

## Overview of Command-Line Tools

Pigaios provides three primary command-line tools:

| Tool | Purpose | Primary Class |
|------|---------|---------------|
| `srcbindiff.py` | Create projects and export source code to SQLite databases | `CSBDProject`, `CSBDExporter` |
| `pigaios_ml.py` | Train and test machine learning models for match scoring | `CPigaiosClassifier`, `CPigaiosMultiClassifier` |
| `pigaios_create_dataset.py` | Generate training datasets from matched function pairs | `CPigaiosTrainer` |

```mermaid
graph LR
    subgraph "Phase 1: Source Processing"
        SRC["Source Code<br/>C/C++/ObjC Files"]
        CREATE["srcbindiff.py -create<br/>CSBDProject"]
        PROJECT["sbd.project<br/>ConfigParser"]
        EXPORT["srcbindiff.py -export<br/>CSBDExporter"]
        SRCDB[("source.sqlite<br/>functions table")]
    end
    
    subgraph "Phase 2: ML Training (Optional)"
        TRAINDATA["pigaios_create_dataset.py<br/>CPigaiosTrainer"]
        DATASET[("dataset.csv<br/>Feature Vectors")]
        TRAIN["pigaios_ml.py --train<br/>CPigaiosClassifier"]
        MODEL[("clf.pkl<br/>Trained Model")]
    end
    
    SRC --> CREATE
    CREATE --> PROJECT
    PROJECT --> EXPORT
    EXPORT --> SRCDB
    
    SRCDB -.->|"With binary.sqlite"| TRAINDATA
    TRAINDATA --> DATASET
    DATASET --> TRAIN
    TRAIN --> MODEL
```

**Sources:** [srcbindiff.py:1-205](), [ml/pigaios_ml.py:1-391](), [ml/pigaios_create_dataset.py:1-255]()

## srcbindiff.py

The `srcbindiff.py` tool manages source code project creation and export. It operates in two primary modes: project creation (`-create`) and source export (`-export`).

### Synopsis

```bash
srcbindiff.py <options>
```

### Command-Line Options

| Option | Short Form | Arguments | Description |
|--------|------------|-----------|-------------|
| `-create` | `-c` | None | Create a project file by discovering source files in current directory |
| `-export` | `-e` | None | Export source code to SQLite database using existing project file |
| `-project` | N/A | `<file>` | Specify project filename (default: `sbd.project`) |
| `-clang` | N/A | None | Use Clang Python bindings for parsing (default, requires explicit flag) |
| `--no-parallel` | N/A | None | Disable parallel processing of source files |
| `--profile-export` | `-p` | None | Run export with cProfile profiling and display statistics |
| `--analyze-headers` | N/A | None | Include header files (.h) in project file discovery |
| `-test` | `-t` | None | Check availability of Clang Python bindings |
| `-help` | `-h` | None | Display usage information |

### Project Creation Workflow

When invoked with `-create`, `srcbindiff.py` executes the following steps:

```mermaid
flowchart TD
    START["srcbindiff.py -create"]
    CHECK{"sbd.project<br/>exists?"}
    WALK["os.walk()<br/>Discover Files"]
    FILTER["is_source_file()<br/>is_header_file()"]
    CLANG["resolve_clang_includes()<br/>popen2('clang -print-file-name=include')"]
    CONFIG["ConfigParser<br/>Create Sections"]
    GENERAL["GENERAL Section<br/>includes, inlines"]
    PROJECT["PROJECT Section<br/>cflags, export-file"]
    FILES["FILES Section<br/>Discovered Files"]
    WRITE["Write sbd.project"]
    ERROR["Print Error<br/>Exit"]
    
    START --> CHECK
    CHECK -->|"No"| WALK
    CHECK -->|"Yes"| ERROR
    WALK --> FILTER
    FILTER --> CLANG
    CLANG --> CONFIG
    CONFIG --> GENERAL
    CONFIG --> PROJECT
    CONFIG --> FILES
    GENERAL --> WRITE
    PROJECT --> WRITE
    FILES --> WRITE
```

**Sources:** [srcbindiff.py:50-106]()

### Export Workflow

When invoked with `-export`, the tool parses the project configuration and exports to SQLite:

```mermaid
flowchart TD
    START["srcbindiff.py -export"]
    LOAD["CSBDExporter(cfg_file, parallel)"]
    CLANG["CClangExporter(cfg_file)"]
    PARALLEL{"parallel<br/>flag?"}
    SEQ["exporter.export()"]
    PAR["exporter.export_parallel()"]
    DB[("export-file.sqlite<br/>functions, callgraph,<br/>constants, definitions")]
    STATS["Print warnings,<br/>errors, fatals"]
    
    START --> LOAD
    LOAD --> CLANG
    CLANG --> PARALLEL
    PARALLEL -->|"False"| SEQ
    PARALLEL -->|"True"| PAR
    SEQ --> DB
    PAR --> DB
    DB --> STATS
```

**Sources:** [srcbindiff.py:108-132]()

### Configuration File Interaction

The tool reads and writes configuration files using Python's `ConfigParser` module:

| Section | Key | Created By | Used By | Description |
|---------|-----|------------|---------|-------------|
| `GENERAL` | `includes` | `-create` | `-export` | Clang include directory path |
| `GENERAL` | `inlines` | `-create` | `-export` | Whether to export inline functions (0/1) |
| `PROJECT` | `cflags` | `-create` | `-export` | C compiler flags for parsing |
| `PROJECT` | `cxxflags` | `-create` | `-export` | C++ compiler flags for parsing |
| `PROJECT` | `export-file` | `-create` | `-export` | Output SQLite database filename |
| `PROJECT` | `export-header` | `-create` | `-export` | Output header file for macro definitions |
| `PROJECT` | `export-indent` | `-create` | `-export` | Command to format exported header file |
| `FILES` | `<filepath>` | `-create` | `-export` | Each discovered source file (value: "1") |

**Sources:** [srcbindiff.py:64-103]()

### Examples

#### Create a project for a source tree

```bash
# Navigate to source root directory
cd /path/to/project

# Create project file
python srcbindiff.py -create

# Creates: sbd.project
```

#### Create a project with custom name and include headers

```bash
python srcbindiff.py -create -project myproject.cfg --analyze-headers
```

#### Export source code to database

```bash
# Using default project file (sbd.project)
python srcbindiff.py -export -clang

# Using custom project file
python srcbindiff.py -export -project myproject.cfg

# Export without parallel processing (useful for debugging)
python srcbindiff.py -export --no-parallel
```

#### Profile export performance

```bash
python srcbindiff.py --profile-export
# Displays cProfile statistics sorted by time
```

#### Test for dependencies

```bash
python srcbindiff.py -test
# Outputs: Has Clang Python Bindings: True/False
```

**Sources:** [srcbindiff.py:134-204]()

## pigaios_ml.py

The `pigaios_ml.py` tool trains and evaluates machine learning models for enhancing function match scoring. It supports multiple classifier types and training modes.

### Synopsis

```bash
pigaios_ml.py [classifier_type] [action] [criterion]
```

### Command-Line Options

#### Model Selection

| Option | Short Form | Class Used | Description |
|--------|------------|------------|-------------|
| `--multi-classifier` | `-multi` | `CPigaiosMultiClassifier` | Use ensemble of 4 classifiers (default, recommended) |
| `--dt-classifier` | `-dt` | `tree.DecisionTreeClassifier` | Use single decision tree classifier |
| `--dt-regressor` | `-dr` | `tree.DecisionTreeRegressor` | Use decision tree regressor |
| `--logistic-regression` | `-lr` | `linear_model.LogisticRegression` | Use logistic regression |
| `--sgd-classifier` | `-sc` | `linear_model.SGDClassifier` | Use stochastic gradient descent classifier |
| `--gaussian-naive-bayes` | `-gauss` | `naive_bayes.GaussianNB` | Use Gaussian Naive Bayes |
| `--multinomial-bayes` | `-m` | `naive_bayes.MultinomialNB` | Use Multinomial Naive Bayes |
| `--bernoulli-bayes` | `-bnb` | `naive_bayes.BernoulliNB` | Use Bernoulli Naive Bayes |
| `--gradient-boost-classifier` | `-gbc` | `ensemble.GradientBoostingClassifier` | Use gradient boosting classifier |
| `--gradient-boost-regressor` | `-gbr` | `ensemble.GradientBoostingRegressor` | Use gradient boosting regressor |
| `--voting-classifier` | `-vt` | `CPigaiosVotingClassifier` | Use voting ensemble (hard voting) |
| `--mlp-classifier` | `-mlpc` | `neural_network.MLPClassifier` | Use multi-layer perceptron |
| `--random-forest` | `-rf` | `ensemble.RandomForestClassifier` | Use random forest classifier |

#### Actions

| Option | Short Form | Method Called | Description |
|--------|------------|---------------|-------------|
| `--train` | `-t` | `CPigaiosClassifier.train()` | Train model and save to `clf.pkl` |
| `--verify` | `-v` | `CPigaiosClassifier.test()` | Test trained model against dataset |
| `--graphviz` | `-g` | `CPigaiosClassifier.graphviz()` | Visualize decision tree with GraphViz |

#### Criterion Selection

| Option | Short Form | Applies To | Value | Description |
|--------|------------|------------|-------|-------------|
| `--criterion-gini` | `-gini` | Classifiers | `"gini"` | Use Gini impurity criterion |
| `--criterion-entropy` | `-entropy` | Classifiers | `"entropy"` | Use information gain criterion |
| `--criterion-mse` | `-mse` | Regressors | `"mse"` | Use mean squared error criterion |
| `--criterion-fmse` | `-fmse` | Regressors | `"friedman_mse"` | Use Friedman's MSE criterion |
| `--criterion-mae` | `-mae` | Regressors | `"mae"` | Use mean absolute error criterion |

**Sources:** [ml/pigaios_ml.py:285-385]()

### Multi-Classifier Architecture

The default `CPigaiosMultiClassifier` combines predictions from multiple models:

```mermaid
graph TB
    INPUT["Feature Vector<br/>ML_FIELDS_ORDER"]
    
    subgraph CPigaiosMultiClassifier
        DT["DecisionTreeClassifier<br/>tree.DecisionTreeClassifier"]
        BNB["BernoulliNB<br/>naive_bayes.BernoulliNB"]
        GBC["GradientBoostingClassifier<br/>ensemble.GradientBoostingClassifier"]
        RFC["RandomForestClassifier<br/>ensemble.RandomForestClassifier"]
        
        AVG["Average Predictions<br/>predict_proba()"]
    end
    
    OUTPUT["Probability Score<br/>0.0 to 1.0"]
    
    INPUT --> DT
    INPUT --> BNB
    INPUT --> GBC
    INPUT --> RFC
    
    DT --> AVG
    BNB --> AVG
    GBC --> AVG
    RFC --> AVG
    
    AVG --> OUTPUT
```

**Sources:** [ml/pigaios_ml.py:111-160]()

### Training Workflow

```mermaid
flowchart TD
    START["pigaios_ml.py --train"]
    LOAD["load_data('dataset.csv')<br/>CSV Reader"]
    PARSE["Parse Features<br/>X: feature vectors<br/>y: is_match labels"]
    SELECT{"Classifier<br/>Type"}
    SINGLE["Single Classifier<br/>clf.fit(X, y)"]
    MULTI["CPigaiosMultiClassifier<br/>4 parallel threads"]
    FIT["Fit All Models<br/>threading.Thread"]
    PREDICT["predict()<br/>Calculate Accuracy"]
    STATS["Print Statistics<br/>FP/FN Rates"]
    SAVE["joblib.dump()<br/>Save clf.pkl"]
    
    START --> LOAD
    LOAD --> PARSE
    PARSE --> SELECT
    SELECT -->|"Single"| SINGLE
    SELECT -->|"Multi"| MULTI
    MULTI --> FIT
    SINGLE --> PREDICT
    FIT --> PREDICT
    PREDICT --> STATS
    STATS --> SAVE
```

**Sources:** [ml/pigaios_ml.py:225-239]()

### Model File Output

Training produces a pickled model file:

| File | Format | Created By | Loaded By | Size |
|------|--------|------------|-----------|------|
| `clf.pkl` | joblib pickle | `joblib.dump()` in `train()` | `joblib.load()` in `load_model()` | ~10-50 MB |

**Sources:** [ml/pigaios_ml.py:220-239]()

### Examples

#### Train the default multi-classifier

```bash
cd ml/
python pigaios_ml.py --multi-classifier --train

# Expected output:
# [timestamp] Using the Pigaios Multi Classifier
# [timestamp] Loading data...
# [timestamp] Fitting data with CPigaiosMultiClassifier(None)...
# Fitting <classifier1>
# Fitting <classifier2>
# ...
# [timestamp] Predicting...
# [timestamp] Correctly predicted X out of Y (false negatives Z -> %, false positives W -> %)
# [timestamp] Total right matches X -> %
# [timestamp] Saving model...
```

#### Train a single decision tree classifier

```bash
python pigaios_ml.py --dt-classifier --criterion-gini --train
```

#### Test a trained model

```bash
python pigaios_ml.py --verify

# Loads clf.pkl and evaluates against dataset.csv
```

#### Visualize a decision tree

```bash
python pigaios_ml.py --dt-classifier --graphviz

# Generates pigaios.dot and opens in X11
# Requires GraphViz installed
```

#### Train with different classifiers for comparison

```bash
# Random Forest
python pigaios_ml.py --random-forest --train

# Gradient Boosting
python pigaios_ml.py --gradient-boost-classifier --train

# Neural Network
python pigaios_ml.py --mlp-classifier --train
```

**Sources:** [ml/pigaios_ml.py:308-390]()

## pigaios_create_dataset.py

The `pigaios_create_dataset.py` tool generates training datasets by comparing all possible source-to-binary function pairs and computing feature vectors.

### Synopsis

```bash
pigaios_create_dataset.py <source_database> <binary_database> <output_dataset>
```

### Arguments

| Position | Argument | Type | Description |
|----------|----------|------|-------------|
| 1 | `<source_database>` | Path | Source SQLite database (`.sqlite` file from `srcbindiff.py -export`) |
| 2 | `<binary_database>` | Path | Binary SQLite database (`.sqlite` file from IDA `sourcexp_ida.py`) |
| 3 | `<output_dataset>` | Path | Output CSV file (will be created or appended to) |

### Feature Extraction Process

The tool generates feature vectors by comparing function pairs across all combinations:

```mermaid
flowchart TD
    START["pigaios_create_dataset.py"]
    CONNECT["sqlite3.connect(binary_db)<br/>ATTACH source_db"]
    QUERY["SELECT from<br/>src.functions JOIN<br/>main.functions"]
    
    subgraph "Per Function Pair"
        COMPARE["get_compare_functions_data()<br/>Compare COMPARE_FIELDS"]
        FILTER{"Function in<br/>BANNED_FUNCTIONS?"}
        FEATURES["Extract Features<br/>name, conditions, constants_json<br/>loops, switchs, calls, etc."]
        
        subgraph "Field Processing"
            INT["Integer Fields<br/>src_X, bin_X, X_diff"]
            JSON["JSON Fields<br/>X_src_total, X_bin_total<br/>X_matched, X_non_matched"]
            NAME["Name Matching<br/>accurate, guessed_name"]
        end
    end
    
    BATCH["Batch Rows<br/>100k at a time"]
    CSV["csv.writer()<br/>Write dataset.csv"]
    
    START --> CONNECT
    CONNECT --> QUERY
    QUERY --> COMPARE
    COMPARE --> FILTER
    FILTER -->|"No"| FEATURES
    FILTER -->|"Yes"| QUERY
    FEATURES --> INT
    FEATURES --> JSON
    FEATURES --> NAME
    INT --> BATCH
    JSON --> BATCH
    NAME --> BATCH
    BATCH --> CSV
```

**Sources:** [ml/pigaios_create_dataset.py:120-240]()

### Generated Dataset Schema

The output CSV file contains the following columns:

| Column Group | Fields | Description |
|--------------|--------|-------------|
| Identifiers | `name1`, `name2` | Source and binary function names |
| Match Label | `accurate` | 1 if names match exactly, 0 otherwise |
| Heuristic | `heuristic` | Heuristic type used (0 for dataset generation) |
| Name Matching | `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Name matching indicators |
| Integer Fields | `src_<field>`, `bin_<field>`, `<field>_diff` | For each integer field (conditions, loops, switchs, calls, externals, etc.) |
| JSON Fields | `<field>_src_total`, `<field>_bin_total`, `<field>_matched`, `<field>_non_matched` | For JSON array fields (constants_json, callees_json, switchs_json) |

### Fields Analyzed

The tool compares these fields between source and binary functions:

| Field | Type | Processing |
|-------|------|------------|
| `name` | String | Exact match check, substring matching in guesses |
| `conditions` | Integer | Source value, binary value, absolute difference |
| `constants_json` | JSON Array | Total counts, matched elements, non-matched elements |
| `loops` | Integer | Source value, binary value, absolute difference |
| `switchs` | Integer | Source value, binary value, absolute difference |
| `switchs_json` | JSON Array | Exact match comparison |
| `calls` | Integer | Source value, binary value, absolute difference |
| `externals` | Integer | Source value, binary value, absolute difference |
| `recursive` | Integer | Source value, binary value, absolute difference |
| `globals` | Integer | Source value, binary value, absolute difference |
| `callees_json` | JSON Array | Total counts, matched elements, non-matched elements |

**Sources:** [ml/pigaios_create_dataset.py:28-176]()

### Banned Functions

The tool excludes common library functions from the dataset to avoid noise:

```mermaid
graph TD
    CHECK["Function Pair"]
    BANNED{"Name in<br/>BANNED_FUNCTIONS?"}
    SKIP["Skip<br/>Return None"]
    PROCESS["Process<br/>Generate Features"]
    
    CHECK --> BANNED
    BANNED -->|"Yes:<br/>__builtin_*, __*_chk<br/>main, DllMain, etc."| SKIP
    BANNED -->|"No"| PROCESS
```

A total of 104 functions are banned, including:
- All `__builtin_*` functions
- All `*_chk` security wrappers  
- Standard entry points: `main`, `DllMain`, `WinMain`, `pmain`, `wmain`
- Stack protection: `__stack_chk_fail`

**Sources:** [ml/pigaios_create_dataset.py:32-105]()

### Examples

#### Generate a training dataset

```bash
python ml/pigaios_create_dataset.py source.sqlite binary.sqlite dataset.csv

# Expected output:
# [timestamp] Getting training data for <func_name>, <func_name> (100000 rows processed)
# [timestamp] Getting training data for <func_name>, <func_name> (200000 rows processed)
# ...
```

#### Append to an existing dataset

```bash
# The tool checks if dataset.csv exists
# If it exists, appends data without writing header again
python ml/pigaios_create_dataset.py source2.sqlite binary2.sqlite dataset.csv
```

#### Typical workflow for multiple binaries

```bash
# Generate initial dataset
python ml/pigaios_create_dataset.py src1.sqlite bin1.sqlite dataset.csv

# Append more training data from different binaries
python ml/pigaios_create_dataset.py src1.sqlite bin2.sqlite dataset.csv
python ml/pigaios_create_dataset.py src1.sqlite bin3.sqlite dataset.csv

# Train model on combined dataset
cd ml/
python pigaios_ml.py --multi-classifier --train

# Result: clf.pkl with improved accuracy
```

**Sources:** [ml/pigaios_create_dataset.py:242-254]()

## Tool Interaction Workflow

The three command-line tools work together in a complete machine learning workflow:

```mermaid
flowchart LR
    subgraph "1. Source Export"
        SRC["Source Code"]
        CREATE["srcbindiff.py<br/>-create"]
        PROJ["sbd.project"]
        EXPORT["srcbindiff.py<br/>-export"]
        SRCDB[("source.sqlite")]
    end
    
    subgraph "2. Binary Export (IDA)"
        IDA["IDA Database"]
        BINEXP["sourcexp_ida.py"]
        BINDB[("binary.sqlite")]
    end
    
    subgraph "3. Dataset Generation"
        TRAIN["pigaios_create_dataset.py<br/>src.sqlite bin.sqlite<br/>dataset.csv"]
        DATASET[("dataset.csv")]
    end
    
    subgraph "4. Model Training"
        ML["pigaios_ml.py<br/>--multi-classifier<br/>--train"]
        MODEL[("clf.pkl")]
    end
    
    subgraph "5. Matching (IDA)"
        IMP["sourceimp_ida.py<br/>Load in IDA"]
        RESULTS["CDiffChooser<br/>Interactive Results"]
    end
    
    SRC --> CREATE
    CREATE --> PROJ
    PROJ --> EXPORT
    EXPORT --> SRCDB
    
    IDA --> BINEXP
    BINEXP --> BINDB
    
    SRCDB --> TRAIN
    BINDB --> TRAIN
    TRAIN --> DATASET
    
    DATASET --> ML
    ML --> MODEL
    
    SRCDB --> IMP
    BINDB --> IMP
    MODEL -.->|"Optional"| IMP
    IMP --> RESULTS
```

**Sources:** [srcbindiff.py:1-205](), [ml/pigaios_ml.py:1-391](), [ml/pigaios_create_dataset.py:1-255]()

## Error Handling and Exit Codes

### srcbindiff.py

| Condition | Behavior | Exit Code |
|-----------|----------|-----------|
| No arguments | Display usage, exit | 0 |
| Project file exists during `-create` | Print error message, continue | 0 |
| Clang bindings not available during `-export` | Raise `Exception` | 1 |
| `KeyboardInterrupt` during export | Print "Aborted.", exit cleanly | 0 |
| Warnings/errors/fatals during export | Print summary statistics, exit | 0 |

**Sources:** [srcbindiff.py:113-132, 158-199]()

### pigaios_ml.py

| Condition | Behavior | Exit Code |
|-----------|----------|-----------|
| No arguments | Display usage, exit | 0 |
| `dataset.csv` not found | FileNotFoundError | 1 |
| `clf.pkl` not found during `--verify` | FileNotFoundError | 1 |
| Unsupported criterion for scikit-learn version | Continue with available options | 0 |

**Sources:** [ml/pigaios_ml.py:170-184, 240-245, 386-390]()

### pigaios_create_dataset.py

| Condition | Behavior | Exit Code |
|-----------|----------|-----------|
| Wrong number of arguments | Display usage, exit | 0 |
| Source database not found | sqlite3.OperationalError | 1 |
| Binary database not found | sqlite3.OperationalError | 1 |
| Output directory not writable | IOError | 1 |

**Sources:** [ml/pigaios_create_dataset.py:242-254]()

## Performance Considerations

### Parallel Processing

The `srcbindiff.py` tool supports parallel processing for faster exports:

| Mode | Flag | Class Method | Use Case |
|------|------|--------------|----------|
| Serial | `--no-parallel` | `CClangExporter.export()` | Small codebases, debugging |
| Parallel | (default) | `CClangExporter.export_parallel()` | Large codebases, production |

**Sources:** [srcbindiff.py:109-127]()

### Profiling

Use the `--profile-export` flag to identify performance bottlenecks:

```bash
python srcbindiff.py --profile-export
# Outputs cProfile statistics sorted by cumulative time
```

**Sources:** [srcbindiff.py:183-188]()

### Dataset Generation Batching

The dataset generation tool processes in 100,000 row batches:

```python
# From pigaios_create_dataset.py
if len(l) % 100000 == 0:
    log("Getting training data for %s, %s (%d rows processed)" % 
        (row["src_name"], row["bin_name"], len(l)))
```

**Sources:** [ml/pigaios_create_dataset.py:225-228]()

## Environment Variables

None of the command-line tools use environment variables directly. Configuration is managed through:

- Command-line arguments
- Project configuration files (`sbd.project`)
- Input/output file paths

**Sources:** [srcbindiff.py:1-205](), [ml/pigaios_ml.py:1-391](), [ml/pigaios_create_dataset.py:1-255]()

---

# Page: Database Schema Reference

# Database Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This page provides comprehensive documentation of the SQLite database schemas used by Pigaios to store extracted features from source code and binary files. The system uses two parallel but slightly different schemas: one for source code databases (created by `CClangExporter`) and one for binary databases (created by `CBinaryToSourceExporter`). Both schemas share core tables to enable feature comparison during the matching process.

For information about how these databases are created, see [Source Code Processing](#4) and [Binary Analysis with IDA Pro](#5). For information about how the schemas are used during matching, see [Matching Engine](#6).

## Database Types

Pigaios maintains two types of SQLite databases with parallel but distinct schemas:

| Database Type | Created By | File Extension | Primary Use |
|---------------|------------|----------------|-------------|
| Source Database | `CClangExporter` via `srcbindiff.py` | `.sqlite` | Stores features extracted from C/C++/Objective-C source code using Clang AST parser |
| Binary Database | `CBinaryToSourceExporter` via `sourcexp_ida.py` | `-src.sqlite` | Stores features extracted from compiled binaries analyzed in IDA Pro |

Both databases use the same core table structure (`functions`, `callgraph`, `constants`) to enable the matching engine to compare equivalent features between source and binary. However, each database type includes specialized tables and fields for its specific domain.

**Sources:** [exporters/base_support.py:234-310](), [sourcexp_ida.py:358-429]()

## Schema Overview

### Source Database Schema

```mermaid
erDiagram
    functions ||--o{ constants : "has"
    functions ||--o{ callgraph : "caller"
    functions ||--o{ callgraph : "callee"
    definitions }o--|| functions : "used_by"
    
    functions {
        integer id PK
        text ea
        text name
        text filename
        text basename
        text prototype
        text prototype2
        integer conditions
        text conditions_json
        integer constants
        text constants_json
        number loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        text source
        integer recursive
        integer indirect
        integer globals
        integer inlined
        integer static
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    definitions {
        integer id PK
        text type
        text name
        text source
    }
    
    version {
        text value
    }
```

**Sources:** [exporters/base_support.py:250-310]()

### Binary Database Schema

```mermaid
erDiagram
    functions ||--o{ constants : "has"
    functions ||--o{ callgraph : "caller"
    functions ||--o{ callgraph : "callee"
    functions ||--o{ source_files : "found_in"
    
    functions {
        integer id PK
        integer project_id
        text ea
        text name
        text prototype
        text prototype2
        integer conditions
        text conditions_json
        integer constants
        text constants_json
        number loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        integer recursive
        integer indirects
        integer globals
        text guessed_name
        text all_guessed_names
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    source_files {
        integer id PK
        text full_path
        text basename
        text ea FK
    }
    
    version {
        text value
        text status
    }
```

**Sources:** [sourcexp_ida.py:374-427]()

## Core Tables

### `functions` Table

The `functions` table is the central table in both database types, storing extracted features for each function. While both schemas share most fields, there are important differences.

#### Common Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-incrementing unique identifier |
| `ea` | TEXT | Effective address (source: sequential ID, binary: hex address) |
| `name` | TEXT | Function name |
| `prototype` | TEXT | Function signature/prototype |
| `prototype2` | TEXT | Alternative prototype representation |
| `conditions` | INTEGER | Number of conditional branches |
| `conditions_json` | TEXT | Reserved for future use |
| `constants` | INTEGER | Count of numeric constants |
| `constants_json` | TEXT | JSON array of constant values |
| `loops` | NUMBER | Number of loops detected |
| `switchs` | INTEGER | Number of switch statements |
| `switchs_json` | TEXT | JSON array of switch cases: `[[case_count, [values]], ...]` |
| `calls` | INTEGER | Number of function calls made |
| `externals` | INTEGER | Number of external references |
| `callees_json` | TEXT | JSON object mapping callee names to call counts |
| `recursive` | INTEGER | Boolean: 1 if function is recursive |
| `globals` | INTEGER | Number of global variable references |

**Sources:** [exporters/base_support.py:251-274](), [sourcexp_ida.py:376-397]()

#### Source-Specific Fields

| Field | Type | Description |
|-------|------|-------------|
| `filename` | TEXT | Full path to source file |
| `basename` | TEXT | Lowercase basename of source file |
| `source` | TEXT | Complete function source code |
| `indirect` | INTEGER | Number of indirect calls |
| `inlined` | INTEGER | Boolean: 1 if function marked inline |
| `static` | INTEGER | Boolean: 1 if function is static |

The `filename` and `basename` fields enable matching by source file name. The `source` field stores the complete function text for reference. The `inlined` and `static` fields are used by the inline function synthesizer ([exporters/base_support.py:523-581]()).

**Sources:** [exporters/base_support.py:251-274](), [exporters/clang_exporter.py:644-661]()

#### Binary-Specific Fields

| Field | Type | Description |
|-------|------|-------------|
| `project_id` | INTEGER | Optional project identifier for multi-project databases |
| `indirects` | INTEGER | Number of indirect calls detected |
| `guessed_name` | TEXT | Best-guess function name from string analysis |
| `all_guessed_names` | TEXT | JSON array of all candidate guessed names |

The `guessed_name` field is populated by heuristic analysis of strings in the binary ([sourcexp_ida.py:690-697]()). This enables matching even when debug symbols are stripped.

**Sources:** [sourcexp_ida.py:376-397](), [sourcexp_ida.py:202-247]()

### `callgraph` Table

Stores caller-callee relationships between functions. Used by the matching engine's callgraph expansion algorithm (see [Core Matching Algorithm](#6.1)).

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-incrementing unique identifier |
| `caller` | TEXT | Function ID of the caller (references `functions.id`) |
| `callee` | TEXT | Function ID of the callee (references `functions.id`) |

**Index:** Unique index on `(caller, callee)` or `(callee, caller)` prevents duplicate edges.

The callgraph is built in a post-processing step after all functions are exported:
- Source: [exporters/base_support.py:401-431]()
- Binary: [sourcexp_ida.py:640-642]()

**Sources:** [exporters/base_support.py:277-282](), [sourcexp_ida.py:400-405]()

### `constants` Table

Stores individual constant values extracted from functions. This enables rare constant matching heuristics.

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-incrementing unique identifier |
| `func_id` | INTEGER | Foreign key to `functions.id` |
| `constant` | TEXT | String representation of the constant value |

Only constants meeting certain criteria are stored:
- Numeric constants must pass `constant_filter()`: value >= 0x1000 (source) or 0x10000 (binary), not single-bit flags
- String constants must be longer than 4 characters

The table is populated in post-processing from the `constants_json` field:
- Source: [exporters/base_support.py:583-598]()
- Binary: [sourcexp_ida.py:644-647]()

**Sources:** [exporters/base_support.py:284-288](), [sourcexp_ida.py:407-411](), [exporters/base_support.py:88-111](), [sourcexp_ida.py:278-301]()

### `version` Table

Stores schema version information for compatibility checking.

#### Source Database

| Field | Type | Description |
|-------|------|-------------|
| `value` | TEXT | Version string (e.g., "Pigaios Source Exporter 1.1") |

**Sources:** [exporters/base_support.py:300-307]()

#### Binary Database

| Field | Type | Description |
|-------|------|-------------|
| `value` | TEXT | Version string (e.g., "Pigaios IDA Exporter 1.4") |
| `status` | TEXT | Export status: "done" when complete |

The `status` field is set to "done" at the end of the export process ([sourcexp_ida.py:762]()).

**Sources:** [sourcexp_ida.py:423-427](), [sourcexp_ida.py:762]()

## Source Database-Specific Tables

### `definitions` Table

Stores type definitions (structs, enums, typedefs) extracted from source code. Used to populate IDA Pro's type library during symbol import.

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-incrementing unique identifier |
| `type` | TEXT | Definition type: "struct", "enum", "typedef" |
| `name` | TEXT | Name of the type |
| `source` | TEXT | Complete C source code of the definition |

Definitions are extracted from two sources:
1. **Clang AST parsing**: Structs, typedefs, enums from source files ([exporters/clang_exporter.py:603-615]())
2. **Macro extraction**: Macros grouped into synthetic enums using fuzzy hashing ([exporters/clang_exporter.py:585-589]())

The definitions are also written to an optional header file for reference ([exporters/base_support.py:600-645]()).

**Sources:** [exporters/base_support.py:290-295](), [exporters/base_support.py:600-645]()

## Binary Database-Specific Tables

### `source_files` Table

Stores source file paths discovered by analyzing strings in the binary. Used for source file matching heuristic.

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-incrementing unique identifier |
| `full_path` | TEXT | Complete source file path found in binary |
| `basename` | TEXT | Lowercase basename for matching |
| `ea` | TEXT | Function address where the string was referenced |

Source files are detected using regex pattern matching on strings ([sourcexp_ida.py:118-192]()):
```
SOURCE_FILES_REGEXP = r"([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )"
```

This enables the `HEUR_SAME_SOURCE_FILE` matching heuristic even in stripped binaries.

**Sources:** [sourcexp_ida.py:413-418](), [sourcexp_ida.py:678-688](), [sourcexp_ida.py:164-192]()

## Database Indexes

Indexes are created to optimize common query patterns used by the matching engine.

### Source Database Indexes

```sql
CREATE INDEX IF NOT EXISTS idx_callgraph ON callgraph (callee, caller)
CREATE INDEX IF NOT EXISTS idx_functions_01 ON functions (name, conditions, constants_json)
CREATE INDEX IF NOT EXISTS idx_functions_02 ON functions (conditions, constants_json)
CREATE INDEX IF NOT EXISTS idx_functions_03 ON functions (basename)
```

**Sources:** [exporters/base_support.py:297-298](), [exporters/base_support.py:433-441]()

### Binary Database Indexes

```sql
CREATE UNIQUE INDEX idx_callgraph ON callgraph (caller, callee)
CREATE INDEX IF NOT EXISTS idx_functions_01 ON functions (name, conditions, constants_json)
CREATE INDEX IF NOT EXISTS idx_functions_02 ON functions (conditions, constants_json)
CREATE INDEX IF NOT EXISTS idx_functions_03 ON functions (guessed_name, all_guessed_names)
CREATE INDEX IF NOT EXISTS idx_source_file ON source_files (basename)
```

The binary database uses a `UNIQUE` index on callgraph and includes additional indexes for guessed names and source files.

**Sources:** [sourcexp_ida.py:420](), [sourcexp_ida.py:750-760]()

## Data Flow Diagram

```mermaid
flowchart TB
    subgraph SourceExport["Source Code Export Process"]
        SRC["Source Files<br/>.c/.cpp/.m"]
        CLANG["CClangExporter"]
        FUNC_SRC["functions table<br/>insert per function"]
        DEFS["definitions table<br/>structs/enums/typedefs"]
        CG_SRC["callgraph table<br/>build_callgraphs()"]
        CONST_SRC["constants table<br/>build_constants_list()"]
    end
    
    subgraph BinaryExport["Binary Export Process"]
        IDA["IDA Database"]
        BINEXP["CBinaryToSourceExporter"]
        FUNC_BIN["functions table<br/>do_export() per function"]
        SRCFILES["source_files table<br/>save_source_files()"]
        GUESS["guessed_name fields<br/>save_guessed_function_names()"]
        CG_BIN["callgraph table<br/>inline during export"]
        CONST_BIN["constants table<br/>inline during export"]
    end
    
    SRC --> CLANG
    CLANG --> FUNC_SRC
    CLANG --> DEFS
    FUNC_SRC --> CG_SRC
    FUNC_SRC --> CONST_SRC
    
    IDA --> BINEXP
    BINEXP --> FUNC_BIN
    BINEXP --> SRCFILES
    BINEXP --> GUESS
    FUNC_BIN --> CG_BIN
    FUNC_BIN --> CONST_BIN
    
    SRCDB[("source.sqlite")]
    BINDB[("binary-src.sqlite")]
    
    CG_SRC --> SRCDB
    CONST_SRC --> SRCDB
    DEFS --> SRCDB
    
    CG_BIN --> BINDB
    CONST_BIN --> BINDB
    SRCFILES --> BINDB
    GUESS --> BINDB
```

**Sources:** [exporters/base_support.py:647-695](), [sourcexp_ida.py:699-765]()

## Field Comparison Matrix

This table shows which fields are available in each database type and how they map between source and binary:

| Feature | Source Field | Binary Field | Notes |
|---------|--------------|--------------|-------|
| Function Address | `ea` (sequential) | `ea` (hex address) | Different formats but same purpose |
| Function Name | `name` | `name` | Identical |
| Source File | `filename`, `basename` | N/A | Source only; binary uses `source_files` table |
| Source Code | `source` | N/A | Full function source text (source only) |
| Guessed Names | N/A | `guessed_name`, `all_guessed_names` | Binary only; from string analysis |
| Inline Marker | `inlined` | N/A | Source only; from AST |
| Static Marker | `static` | N/A | Source only; from AST |
| Project ID | N/A | `project_id` | Binary only; for multi-project support |
| Indirect Calls | `indirect` | `indirects` | Different field names, same concept |
| Conditions | `conditions` | `conditions` | Identical |
| Loops | `loops` | `loops` | Identical |
| Switches | `switchs`, `switchs_json` | `switchs`, `switchs_json` | Identical |
| Constants | `constants`, `constants_json` | `constants`, `constants_json` | Identical |
| Calls | `calls`, `callees_json` | `calls`, `callees_json` | Identical |
| Externals | `externals` | `externals` | Identical |
| Global Uses | `globals` | `globals` | Identical |
| Recursive | `recursive` | `recursive` | Identical |

The matching engine handles these differences when comparing functions from different database types.

**Sources:** [exporters/base_support.py:251-274](), [sourcexp_ida.py:376-397]()

## JSON Field Formats

Several fields store complex data as JSON-encoded strings. Here are their formats:

### `constants_json`

Array of constant values (strings or numbers):
```json
["some_string", "0x12345678", 3.14159]
```

**Sources:** [exporters/clang_exporter.py:655](), [sourcexp_ida.py:620]()

### `switchs_json`

Array of switch statement data: `[[case_count, [case_values]], ...]`
```json
[[3, ["1", "2", "5"]], [2, ["10", "20"]]]
```

**Sources:** [exporters/clang_exporter.py:656](), [sourcexp_ida.py:621]()

### `callees_json`

Object mapping callee names to call counts:
```json
{"malloc": 2, "free": 1, "printf": 5}
```

**Sources:** [exporters/clang_exporter.py:658](), [sourcexp_ida.py:623]()

### `all_guessed_names` (Binary Only)

Array of candidate function names from string analysis:
```json
["parse_header", "process_data", "init_module"]
```

**Sources:** [sourcexp_ida.py:696]()

## Schema Version History

| Version String | Database Type | Changes |
|----------------|---------------|---------|
| "Pigaios Source Exporter 1.1" | Source | Current version |
| "Pigaios IDA Exporter 1.4" | Binary | Current version |

The version string is checked during database operations to ensure compatibility. Mismatched versions may indicate schema incompatibilities.

**Sources:** [exporters/base_support.py:44](), [sourcexp_ida.py:45]()

## SQLite Pragmas

Both exporters configure SQLite for performance during bulk insert operations:

```sql
PRAGMA synchronous = OFF        -- Disable sync for speed
PRAGMA journal_mode = MEMORY    -- Source: in-memory journal
PRAGMA threads = <cpu_count>    -- Source: parallel processing
```

These pragmas significantly improve export performance but should only be used during initial database creation.

**Sources:** [exporters/base_support.py:372-374](), [sourcexp_ida.py:702-703]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [sourceimp_core.py](sourceimp_core.py)
- [sourceimp_ida.py](sourceimp_ida.py)

</details>



This page documents the main classes, methods, and interfaces for programmatic use of Pigaios. It covers the core matching engine, IDA integration layer, and source code export framework. For command-line usage, see [Command-Line Reference](#10.2). For database structure details, see [Database Schema Reference](#10.3).

---

## Core Matching Classes

The primary classes for implementing binary-to-source matching functionality are `CBinaryToSourceImporter` (core matching engine) and `CIDABinaryToSourceImporter` (IDA Pro integration).

### Class Hierarchy

```mermaid
classDiagram
    class CBinaryToSourceImporter {
        +db_path: str
        +db: sqlite3.Connection
        +best_matches: dict
        +min_level: float
        +min_display_level: float
        +ml_model: CPigaiosClassifier
        +__init__(db_path)
        +find_initial_rows() bool
        +find_callgraph_matches() void
        +choose_best_matches(is_final) void
        +compare_functions(src_id, bin_id, heur) tuple
        +add_match(match_id, func_ea, match_name, heur, score, reasons, ml, qr) void
        +decompile(ea) str
        +get_binary_id_ea(field, value) tuple
        +get_source_func_name(id) str
    }
    
    class CIDABinaryToSourceImporter {
        +project_script: str
        +hooks: PigaiosHooks
        +use_decompiler: bool
        +pseudo: dict
        +__init__(project_script)
        +import_src(src_db) void
        +import_items(import_items, import_definitions) void
        +decompile(ea) str
        +decompile_and_get(ea) str
        +load_hooks() bool
        +open_or_create_database(force) void
    }
    
    CBinaryToSourceImporter <|-- CIDABinaryToSourceImporter
```

**Sources:** [sourceimp_core.py:157-928](), [sourceimp_ida.py:420-616]()

---

## CBinaryToSourceImporter

The core matching engine that identifies correspondences between source and binary functions. This class operates independently of IDA Pro and can be used in standalone scripts.

### Constructor

```python
CBinaryToSourceImporter(db_path)
```

**Parameters:**
- `db_path` (str): Path to the binary SQLite database (typically `.idb-src.sqlite`)

**Attributes Initialized:**
- `db_filename` (str): Database file path
- `db` (sqlite3.Connection): Database connection with attached source database
- `best_matches` (dict): Dictionary mapping source function IDs to match tuples
- `dubious_matches` (dict): Low-confidence matches for debugging
- `min_level` (float): Minimum score for internal calculations (default: calculated automatically)
- `min_display_level` (float): Minimum score for displaying results (default: calculated automatically)
- `ml_model`: Machine learning classifier (loaded on demand)
- Various caches: `source_names_cache`, `binary_funcs_cache`, `compare_ratios`, etc.

**Sources:** [sourceimp_core.py:157-186]()

### Key Methods

#### find_initial_rows()

Executes Stage 1 of the matching algorithm using SQL queries to find high-confidence seed matches based on multiple heuristics.

```python
def find_initial_rows() -> bool
```

**Returns:** `True` if any matches were found, `False` otherwise

**Heuristics Applied:**
- `ATTRIBUTES_MATCHING`: Functions with matching conditions, constants, and loops
- `SAME_RARE_CONSTANT`: Functions sharing rare constants (appearing ≤3 times)
- `SAME_GUESSED_FUNCTION`: Functions where binary's guessed name matches source name
- `SAME_SOURCE_FILE`: Functions from the same source file basename

**Side Effects:**
- Populates `best_matches` dictionary
- Automatically calculates `min_level` and `min_display_level` if set to 0.0

**Sources:** [sourceimp_core.py:493-624]()

---

#### find_callgraph_matches()

Executes Stage 2 of the matching algorithm, iteratively expanding matches using callgraph relationships and spatial proximity.

```python
def find_callgraph_matches() -> None
```

**Algorithm:**
1. Iterate through existing matches in `best_matches`
2. For each match, find nearby functions (adjacent IDs)
3. Find caller/callee relationships in callgraph
4. Compare discovered function pairs
5. Repeat until convergence or timeout (10 minutes per iteration)
6. Call `choose_best_matches()` after each iteration to remove conflicts

**Heuristics Applied:**
- `NEARBY_FUNCTION`: Functions with adjacent database IDs
- `CALLGRAPH_MATCH`: Functions in caller/callee relationships
- `SPECIFIC_CALLEE_SEARCH`: Deep search for unmatched callees

**Sources:** [sourceimp_core.py:839-877]()

---

#### choose_best_matches(is_final=False)

Executes Stage 3 of the matching algorithm, resolving conflicts where multiple source or binary functions match the same counterpart.

```python
def choose_best_matches(is_final: bool = False) -> None
```

**Parameters:**
- `is_final` (bool): If `True`, uses `min_display_level` threshold; otherwise uses `min_level`

**Conflict Resolution Logic:**
1. For each source function ID, keep only the highest-scoring binary match
2. For each binary function EA, keep only the highest-scoring source match
3. Remove matches that fail the false positive heuristic
4. Move removed matches to `dubious_matches` if `_DEBUG` is enabled

**Sources:** [sourceimp_core.py:879-927]()

---

#### compare_functions(src_id, bin_id, heuristic)

Compares two functions (source and binary) and returns a similarity score with supporting evidence.

```python
def compare_functions(src_id: int, bin_id: int, heuristic: int) -> tuple
```

**Parameters:**
- `src_id` (int): Source function ID from `src.functions` table
- `bin_id` (int): Binary function ID from `functions` table  
- `heuristic` (int): One of the heuristic constants (e.g., `ATTRIBUTES_MATCHING`, `CALLGRAPH_MATCH`)

**Returns:** Tuple of `(score, reasons, ml_score, quick_ratio)`:
- `score` (float): Similarity score 0.0-1.0, weighted by heuristic
- `reasons` (list): Human-readable list of match reasons
- `ml_score` (float): ML model probability if available
- `quick_ratio` (float): Decompiler pseudo-code similarity if available

**Comparison Fields:**
Fields compared are defined in `COMPARE_FIELDS` constant: `name`, `conditions`, `constants_json`, `loops`, `switchs`, `switchs_json`, `calls`, `externals`, `recursive`, `globals`, `callees_json`

**Sources:** [sourceimp_core.py:266-484](), [sourceimp_core.py:73-75]()

---

#### add_match(match_id, func_ea, match_name, heur, score, reasons, ml, qr)

Adds or updates a match in the `best_matches` dictionary.

```python
def add_match(match_id: int, func_ea: int, match_name: str, 
              heur: str, score: float, reasons: list, 
              ml: float, qr: float) -> None
```

**Parameters:**
- `match_id` (int): Source function ID
- `func_ea` (int/long): Binary function effective address
- `match_name` (str): Source function name
- `heur` (str): Human-readable heuristic description
- `score` (float): Match score
- `reasons` (list): List of match reasons
- `ml` (float): ML probability score
- `qr` (float): Quick ratio from decompiler comparison

**Behavior:**
- If score < `min_level` and `ml` < `min_level`, match is rejected
- If `match_id` already exists and new score is lower, match is rejected
- Otherwise, match tuple is stored/updated in `best_matches[match_id]`

**Sources:** [sourceimp_core.py:626-637]()

---

### Database Query Methods

The following methods provide cached access to database information:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `get_binary_id_ea(field, value)` | field: str, value: any | (id, ea) tuple | Get binary function ID and EA by field value |
| `get_binary_func_id(ea)` | ea: int | int or None | Get binary function ID from effective address |
| `get_source_func_name(id)` | id: int | str or None | Get source function name from ID |
| `get_source_ids(field, value)` | field: str, value: any | list[int] | Get all source function IDs matching field |
| `get_source_field_name(id, field)` | id: int, field: str | any | Get arbitrary field value from source function |
| `get_source_callees(src_id)` | src_id: int | list[Row] | Get functions called by source function |
| `get_binary_callees(bin_id)` | bin_id: int | list[Row] | Get functions called by binary function |
| `get_source_callers(src_id)` | src_id: int | list[Row] | Get functions calling source function |
| `get_binary_callers(bin_id)` | bin_id: int | list[Row] | Get functions calling binary function |

**Sources:** [sourceimp_core.py:639-762]()

---

### Decompiler Integration (Override Point)

```python
def decompile(ea: int) -> str or None
```

**Parameters:**
- `ea` (int): Effective address of binary function

**Returns:** Decompiled pseudo-code as string, or `None` if unavailable

**Note:** The base class implementation always returns `None`. Subclasses should override this to integrate with decompilers (e.g., Hex-Rays).

**Sources:** [sourceimp_core.py:187-188]()

---

## CIDABinaryToSourceImporter

Extends `CBinaryToSourceImporter` to integrate with IDA Pro, providing symbol import capabilities and Hex-Rays decompiler integration.

### Constructor

```python
CIDABinaryToSourceImporter(project_script)
```

**Parameters:**
- `project_script` (str): Path to project-specific Python hooks script, or empty string

**Additional Attributes:**
- `hooks` (PigaiosHooks or None): Project-specific customization hooks
- `use_decompiler` (bool): Whether to use Hex-Rays for enhanced matching
- `pseudo` (dict): Cache of decompiled pseudo-code by EA

**Sources:** [sourceimp_ida.py:420-428]()

---

### import_src(src_db)

Main entry point for performing matching and displaying results in IDA.

```python
def import_src(src_db: str) -> None
```

**Parameters:**
- `src_db` (str): Path to exported source SQLite database

**Workflow:**
1. Attach source database using `ATTACH DATABASE` SQL command
2. Execute `find_initial_rows()` to find seed matches
3. Execute `find_callgraph_matches()` to expand matches
4. Execute `choose_best_matches(is_final=True)` to finalize
5. Display results in `CDiffChooser` interactive UI
6. If no matches found, display warning

**Sources:** [sourceimp_ida.py:572-596]()

---

### import_items(import_items, import_definitions=True)

Imports selected function symbols and type definitions into the IDA database.

```python
def import_items(import_items: list, import_definitions: bool = True) -> None
```

**Parameters:**
- `import_items` (list): List of `[src_id, src_name, bin_ea]` tuples to import
- `import_definitions` (bool): Whether to also import struct/enum/typedef definitions

**Actions Performed:**
1. If `import_definitions` is `True`, parse and import all definitions using `ParseTypes()`
2. For each item in `import_items`:
   - If binary function has IDA-generated name (e.g., `sub_XXXXX`), rename it using `MakeName()`
   - Get function prototype from source database
   - Apply prototype using `SetType()`

**Sources:** [sourceimp_ida.py:598-616]()

---

### Decompiler Methods

#### decompile(ea)

Decompiles a function and returns its pseudo-code, with caching.

```python
def decompile(ea: int) -> str or False
```

**Parameters:**
- `ea` (int): Effective address of function

**Returns:** 
- Decompiled pseudo-code as string if successful
- `False` if decompiler unavailable or decompilation failed
- Cached result if previously decompiled

**Sources:** [sourceimp_ida.py:535-567]()

---

#### decompile_and_get(ea)

Decompiles a function and returns only the first line (prototype).

```python
def decompile_and_get(ea: int) -> str or False
```

**Parameters:**
- `ea` (int): Effective address of function

**Returns:**
- First line of decompiled output (typically function prototype)
- `False` if decompilation failed

**Side Effects:**
- Populates `self.pseudo[ea]` with remaining lines of pseudo-code

**Sources:** [sourceimp_ida.py:502-533]()

---

### Hook System

#### load_hooks()

Loads project-specific customization hooks from a Python script.

```python
def load_hooks() -> bool
```

**Returns:** `True` if hooks loaded successfully, `False` on error

**Expected Hook Script Structure:**
```python
HOOKS = {
    'PigaiosHooks': CustomHooksClass
}
```

The `CustomHooksClass` should implement methods like `get_export_range()`, `before_export_function()`, etc. See [Customization Hooks](#8.4) for details.

**Sources:** [sourceimp_ida.py:433-459]()

---

## Export Framework Classes

### CBaseExporter

Base class for source code exporters, providing database management, parallel processing, and common export workflows.

```mermaid
graph TB
    CBaseExporter["CBaseExporter<br/>(base_support.py)"]
    CClangExporter["CClangExporter<br/>(clang_exporter.py)"]
    
    CBaseExporter -->|"inherits"| CClangExporter
    
    ConfigFile["sbd.project<br/>ConfigParser"]
    SQLiteDB["export.sqlite<br/>Database"]
    
    ConfigFile -->|"reads"| CBaseExporter
    CBaseExporter -->|"creates"| SQLiteDB
    
    Methods["Key Methods:<br/>- export()<br/>- export_parallel()<br/>- export_one() [abstract]<br/>- build_callgraphs()<br/>- build_inlines()<br/>- create_schema()"]
    
    CBaseExporter -.->|"implements"| Methods
```

**Sources:** [exporters/base_support.py:211-699]()

---

### Constructor

```python
CBaseExporter(cfg_file)
```

**Parameters:**
- `cfg_file` (str): Path to `.sbd.project` configuration file

**Initialized Attributes:**
- `cfg_file` (str): Configuration file path
- `config` (ConfigParser): Parsed configuration
- `db` (dict): Dictionary of SQLite connections by thread ID
- `filename` (str): Export database filename
- `parallel` (bool): Whether parallel processing is active
- `warnings`, `errors`, `fatals` (int): Error counters

**Sources:** [exporters/base_support.py:211-224]()

---

### Schema Management

#### create_schema(filename, remove=False)

Creates the SQLite database schema with all required tables.

```python
def create_schema(filename: str, remove: bool = False) -> sqlite3.Connection
```

**Parameters:**
- `filename` (str): Database file path
- `remove` (bool): If `True`, delete existing database file

**Tables Created:**
- `functions`: Function metadata (see [Database Schema Reference](#10.3))
- `callgraph`: Caller-callee relationships
- `constants`: Per-function constant values
- `definitions`: Struct/enum/typedef definitions
- `version`: Schema version tracking

**Returns:** Database connection object

**Sources:** [exporters/base_support.py:234-310]()

---

### Export Methods

#### export()

Sequentially exports all source files listed in the configuration.

```python
def export() -> None
```

**Workflow:**
1. Read `cflags` and `cxxflags` from config
2. Iterate through files in `[FILES]` section
3. For each enabled file, call `export_one(filename, args, is_c)`
4. Call `final_steps()` to build callgraphs, indexes, etc.

**Sources:** [exporters/base_support.py:661-695]()

---

#### export_parallel()

Exports all source files using multiprocessing for speed.

```python
def export_parallel() -> None
```

**Workflow:**
1. Build list of `(filename, args, is_c)` tuples
2. Create process pool with `cpu_count()` workers
3. Use `Pool.map()` to process files in parallel
4. Collect all insert operations via shared `Manager.list()`
5. Execute bulk inserts using `executemany()`
6. Call `final_steps()`

**Performance Notes:**
- Uses `PRAGMA synchronous = OFF` and `PRAGMA journal_mode = MEMORY`
- Sets `PRAGMA threads` to CPU count
- Significantly faster than sequential export for large projects

**Sources:** [exporters/base_support.py:338-399]()

---

#### export_one(filename, args, is_c)

Abstract method that subclasses must implement to export a single source file.

```python
def export_one(filename: str, args: list, is_c: bool) -> None
```

**Parameters:**
- `filename` (str): Source file path
- `args` (list): Compiler flags/arguments
- `is_c` (bool): `True` for C files, `False` for C++, `2` for Objective-C

**Implementation Note:** This is the main extension point. `CClangExporter` implements this to parse files with Clang. See [Clang Exporter](#4.2) for details.

**Sources:** [exporters/base_support.py:697-698]()

---

### Post-Processing Methods

The exporter framework includes several post-processing steps executed by `final_steps()`:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `build_definitions(cur)` | Export type definitions to header file | Writes struct/enum/typedef to `.h` file, inserts to `definitions` table |
| `build_callgraphs(cur)` | Build callgraph relationships | Parses `callees_json`, creates `callgraph` table entries |
| `build_constants_list(cur)` | Populate constants table | Extracts constants from `constants_json`, creates searchable table |
| `build_inlines(cur)` | Create inlined function variants | Generates synthetic functions with inlined callees merged |
| `create_indexes(cur)` | Create database indexes | Indexes on `(name, conditions, constants_json)` and other frequently-queried fields |

**Sources:** [exporters/base_support.py:401-659]()

---

## Constants and Heuristics

### Heuristic Type Constants

These constants identify different matching heuristics and are used as the `heuristic` parameter in `compare_functions()`:

```python
ATTRIBUTES_MATCHING     = 0  # SQL-based attribute matching
SAME_RARE_CONSTANT      = 1  # Shared rare constant values
NEARBY_FUNCTION         = 2  # Adjacent database IDs
CALLGRAPH_MATCH         = 3  # Caller/callee relationships
SPECIFIC_CALLEE_SEARCH  = 4  # Deep callee matching
SAME_SOURCE_FILE        = 5  # Same source file basename
SAME_GUESSED_FUNCTION   = 6  # Guessed name matches source name
```

**Sources:** [sourceimp_core.py:89-96]()

---

### Heuristic Weights

Two weight dictionaries adjust scoring based on match quality:

**HEURISTICS** - Standard weight multipliers:
```python
HEURISTICS = {
    ATTRIBUTES_MATCHING:    1.0,  # Highest confidence
    SAME_RARE_CONSTANT:     1.0,
    SAME_SOURCE_FILE:       1.0,
    SAME_GUESSED_FUNCTION:  1.0,
    NEARBY_FUNCTION:        0.8,  # Medium confidence
    CALLGRAPH_MATCH:        0.7,
    SPECIFIC_CALLEE_SEARCH: 0.7,
}
```

**ML_HEURISTICS** - Weight adjustments when ML score exceeds basic score:
```python
ML_HEURISTICS = {
    ATTRIBUTES_MATCHING:    1.0,
    SAME_RARE_CONSTANT:     2.0,
    SAME_SOURCE_FILE:       2.0,
    SAME_GUESSED_FUNCTION:  2.0,
    NEARBY_FUNCTION:        4.0,
    CALLGRAPH_MATCH:        9.0,  # ML heavily weighted for callgraph
    SPECIFIC_CALLEE_SEARCH: 5.0,
}
```

The final score is computed as: `score *= HEURISTICS[heuristic]`, then optionally adjusted by `score += ml / ML_HEURISTICS[heuristic]` if ML score is higher.

**Sources:** [sourceimp_core.py:98-116]()

---

### Comparison Field Lists

**COMPARE_FIELDS** - Fields compared during function matching:
```python
COMPARE_FIELDS = [
    "name", "conditions", "constants_json", "loops", "switchs",
    "switchs_json", "calls", "externals", "recursive", "globals",
    "callees_json"
]
```

**ML_FIELDS_ORDER** - Feature vector order for ML model (31 features):
```python
ML_FIELDS_ORDER = [
    'bin_calls', 'bin_conditions', 'bin_externals', 'bin_globals',
    'bin_loops', 'bin_recursive', 'bin_switchs',
    'callees_json_bin_total', 'callees_json_matched', 
    'callees_json_non_matched', 'callees_json_src_total',
    'calls_diff', 'conditions_diff', 'constants_json_bin_total',
    'constants_json_matched', 'constants_json_non_matched',
    'constants_json_src_total', 'externals_diff', 'globals_diff',
    'heuristic', 'loops_diff', 'recursive_diff', 'src_calls',
    'src_conditions', 'src_externals', 'src_globals', 'src_loops',
    'src_recursive', 'src_switchs', 'switchs_diff', 'switchs_json',
    'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses'
]
```

**Sources:** [sourceimp_core.py:73-86]()

---

## Helper Functions

### quick_ratio(buf1, buf2)

Computes similarity ratio between two text buffers using `difflib.SequenceMatcher`.

```python
def quick_ratio(buf1: str, buf2: str) -> float
```

**Parameters:**
- `buf1`, `buf2` (str): Text buffers to compare

**Returns:** Similarity ratio between 0.0 and 1.0

**Usage:** Used to compare decompiled pseudo-code against source code.

**Sources:** [sourceimp_core.py:119-127]()

---

### seems_false_positive(src_name, bin_name)

Heuristic to detect potential false positive matches based on name similarity.

```python
def seems_false_positive(src_name: str, bin_name: str) -> bool
```

**Parameters:**
- `src_name` (str): Source function name
- `bin_name` (str): Binary function name

**Returns:** `True` if names suggest a false positive, `False` otherwise

**Logic:**
- Returns `False` if `bin_name` is IDA-generated (`sub_`, `j_`, `unknown`, `nullsub_`)
- Returns `True` if `bin_name` does not contain `src_name` as substring
- Otherwise returns `False`

**Sources:** [sourceimp_core.py:130-136]()

---

### constant_filter(value)

Filters out uninteresting constant values (from REgoogle).

```python
def constant_filter(value: int) -> bool
```

**Parameters:**
- `value` (int): Constant value to test

**Returns:** `True` if constant should be included in analysis

**Filters Out:**
- Small values (< 0x1000)
- High byte patterns (0xFFFFFF00, etc.)
- Single bit flags (powers of 2)

**Sources:** [exporters/base_support.py:88-111]()

---

### json_loads(line)

UTF-8 safe JSON deserialization with fallback handling.

```python
def json_loads(line: bytes or str) -> object
```

**Parameters:**
- `line` (bytes or str): JSON data

**Returns:** Deserialized Python object

**Note:** Handles both Python 2/3 string types and decodes with `ignore` error handling.

**Sources:** [sourceimp_core.py:139-141](), [exporters/base_support.py:185-186]()

---

## Data Structures

### Match Tuple Format

The `best_matches` dictionary maps source function IDs to 7-element tuples:

```python
best_matches[src_id] = (func_ea, match_name, heuristic, score, reasons, ml, qr)
```

| Index | Field | Type | Description |
|-------|-------|------|-------------|
| 0 | `func_ea` | int/long | Binary function effective address |
| 1 | `match_name` | str | Source function name |
| 2 | `heuristic` | str | Human-readable heuristic description |
| 3 | `score` | float | Match score (0.0-1.0) |
| 4 | `reasons` | list[str] | Match evidence strings |
| 5 | `ml` | float | ML model probability |
| 6 | `qr` | float | Quick ratio from decompiler |

**Sources:** [sourceimp_core.py:626-637](), [sourceimp_ida.py:263-287]()

---

### ML Feature Vector Format

Feature vectors for ML classification must be ordered according to `ML_FIELDS_ORDER` and contain 31 numeric values. The `get_compare_functions_data()` method generates these vectors.

**Example Feature Extraction:**
```python
def get_compare_functions_data(src_id, bin_id, heur):
    # Returns list of 31 values in ML_FIELDS_ORDER
    # e.g., [5, 3, 2, 1, 2, 0, 1, ...]
```

**Sources:** [sourceimp_core.py:190-264]()

---

## Typical Usage Patterns

### Standalone Matching (No IDA)

```python
from sourceimp_core import CBinaryToSourceImporter

# Initialize with binary database
importer = CBinaryToSourceImporter("/path/to/binary.idb-src.sqlite")

# Attach source database
importer.db.execute('attach "/path/to/source.sqlite" as src')

# Set matching thresholds
importer.min_level = 0.3
importer.min_display_level = 0.5

# Execute matching pipeline
if importer.find_initial_rows():
    importer.find_callgraph_matches()
    importer.choose_best_matches(is_final=True)
    
    # Access results
    for src_id, match_data in importer.best_matches.items():
        ea, name, heur, score, reasons, ml, qr = match_data
        print(f"{name} @ 0x{ea:08x} (score: {score:.2f})")
```

**Sources:** [sourceimp_core.py:157-928]()

---

### IDA Integration

```python
from sourceimp_ida import CIDABinaryToSourceImporter

# Initialize with optional project hooks
importer = CIDABinaryToSourceImporter(project_script="/path/to/hooks.py")

# Configure matching
importer.min_level = 0.3
importer.min_display_level = 0.5
importer.use_decompiler = True

# Run matching and show results
importer.import_src("/path/to/source.sqlite")

# Results displayed in CDiffChooser UI
# User can interactively diff, view, and import
```

**Sources:** [sourceimp_ida.py:618-667]()

---

### Custom Exporter Implementation

```python
from exporters.base_support import CBaseExporter

class MyExporter(CBaseExporter):
    def export_one(self, filename, args, is_c):
        # Parse source file
        # Extract features
        # Insert into database
        
        cur = self.get_db().cursor()
        sql = "insert into functions (...) values (...)"
        self.insert_row(sql, args_tuple, cur)
        cur.close()

# Use exporter
exporter = MyExporter("/path/to/sbd.project")
exporter.export_parallel()  # or export() for sequential
```

**Sources:** [exporters/base_support.py:211-699]()

---

## Version Information

The database schema version is stored in the `version` table and checked for compatibility:

**Current Version:**
```python
VERSION_VALUE = "Pigaios Source Exporter 1.1"
```

**Version Checking:**
The `CIDABinaryToSourceImporter.different_versions()` method compares stored version against `VERSION_VALUE` and prompts for database recreation if mismatch detected.

**Sources:** [exporters/base_support.py:44](), [sourceimp_ida.py:461-486](), [sourcexp_ida.py]()