<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 3 Heuristics System · fetched 2026-11-16 -->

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

