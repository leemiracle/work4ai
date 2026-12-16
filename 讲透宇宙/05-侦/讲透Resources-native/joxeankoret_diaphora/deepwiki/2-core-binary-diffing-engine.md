<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 2 Core Binary Diffing Engine · fetched 2026-11-16 -->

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

