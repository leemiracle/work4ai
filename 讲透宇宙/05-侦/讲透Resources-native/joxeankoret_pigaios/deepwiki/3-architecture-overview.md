<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 3 Architecture Overview · fetched 2026-11-16 -->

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

