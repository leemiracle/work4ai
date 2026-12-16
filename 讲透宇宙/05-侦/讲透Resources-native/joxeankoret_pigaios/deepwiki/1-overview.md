<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 1 Overview · fetched 2026-11-16 -->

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

