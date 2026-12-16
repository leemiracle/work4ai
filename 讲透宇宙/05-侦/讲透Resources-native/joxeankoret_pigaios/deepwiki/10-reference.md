<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 10 Reference · fetched 2026-11-16 -->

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

