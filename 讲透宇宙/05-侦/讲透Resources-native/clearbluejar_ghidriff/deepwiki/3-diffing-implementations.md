<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 3 Diffing Implementations · fetched 2026-11-16 -->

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

