<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 6 Comparison Engine · fetched 2026-11-16 -->

# Comparison Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/analyze.py](reccmp/compare/analyze.py)
- [reccmp/compare/core.py](reccmp/compare/core.py)
- [reccmp/compare/event.py](reccmp/compare/event.py)
- [reccmp/compare/mutate.py](reccmp/compare/mutate.py)

</details>



The Comparison Engine is the central orchestration layer of `reccmp`. It is encapsulated primarily in the `Compare` class [reccmp/compare/core.py:74-88](), which manages the lifecycle of a comparison: from ingesting debug symbols and source annotations to performing heuristic analysis and matching entities across the original and recompiled address spaces.

The engine uses a specialized `EntityDb` to store and relate `ReccmpEntity` and `ReccmpMatch` objects, providing a unified view of the two binaries.

### Comparison Pipeline Overview

The `Compare.run()` method [reccmp/compare/core.py:181-228]() executes a multi-stage pipeline. The sequence is critical because later stages (like heuristic matching) rely on the foundational data (like PDB symbols) populated in earlier stages.

#### 1. Ingestion
The engine first populates the `EntityDb` with "ground truth" data. This includes:
*   **PDB Symbols:** Loading types, symbols, and line information from the recompiled binary's PDB via `load_cvdump` [reccmp/compare/core.py:195]().
*   **Source Markers:** Parsing C++ source files for annotations to identify original addresses [reccmp/compare/core.py:200-209]().
*   **Data Sources:** Integrating external CSV or text-based symbol maps via `load_data_sources` [reccmp/compare/core.py:211]().

For details, see [Entity Database (EntityDb)](#6.1) and [Data Ingestion Pipeline](#6.2).

#### 2. Initial Matching
Once data is loaded, the engine attempts to link entities by name or line number. Functions like `match_symbols`, `match_functions`, and `match_lines` establish the primary relationship between the `ORIG` and `RECOMP` address spaces [reccmp/compare/core.py:215-217]().

#### 3. Heuristic Analysis
For entities not explicitly defined in the PDB or source code, the engine runs automated passes to discover:
*   **Floating point constants** via `create_analysis_floats` [reccmp/compare/analyze.py:96-110]().
*   **String literals** via `create_analysis_strings` [reccmp/compare/analyze.py:66-94]().
*   **Thunks and Imports** by inspecting the PE image structures [reccmp/compare/analyze.py:142-173]().
*   **MSVC-specific structures** like `vtordisp` adjusters and SEH handlers [reccmp/compare/analyze.py:112-140]().

For details, see [Static Analysis Passes](#6.3).

#### 4. Mutation and Refinement
The final stage involves resolving ambiguities and propagating names. This includes expanding array elements and naming thunks based on their targets via `name_thunks` [reccmp/compare/mutate.py:64-72]().

For details, see [Mutation and Matching](#6.4).

### System Architecture

The following diagram illustrates the flow of data from the binary/source inputs through the `Compare` class and into the `EntityDb`.

**Comparison Engine Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Compare[Compare] --> EntityDb[EntityDb]
        Compare --> LinesDb[LinesDb]
        Compare --> CvdumpAnalysis[CvdumpAnalysis]
    end

    subgraph "Input Space"
        PEImage_ORIG[PEImage_ORIG] -- "load_markers" --> Compare
        PEImage_RECOMP[PEImage_RECOMP] -- "load_cvdump" --> Compare
        SourceFiles[SourceFiles] -- "DecompParser" --> Compare
    end

    EntityDb -- "match_symbols" --> ReccmpMatch[ReccmpMatch]
    EntityDb -- "set/get" --> ReccmpEntity[ReccmpEntity]
```
Sources: [reccmp/compare/core.py:74-124](), [reccmp/compare/db.py:1-50]()

### Entity Management

The `EntityDb` acts as the "source of truth" during the comparison. It abstracts the two binaries into `ImageId.ORIG` and `ImageId.RECOMP` [reccmp/types.py:1-20]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Batch Updates** | High-performance updates using a context manager to minimize database overhead. | [reccmp/compare/db.py:1-50]() |
| **Address Lookup** | Supports exact matches or "nearest neighbor" lookups for size-based analysis. | [reccmp/compare/db.py:51-150]() |
| **Metadata** | Entities store dynamic attributes like `EntityType`, `size`, and `name`. | [reccmp/compare/db.py:1-50]() |

For details, see [Entity Database (EntityDb)](#6.1).

### Logical Pipeline Sequence

The pipeline transitions from raw data to a structured map of functional equivalents.

**Pipeline Stage Transitions**
```mermaid
stateDiagram-v2
    [*] --> Ingestion: load_cvdump_load_markers
    Ingestion --> InitialMatching: match_symbols_match_functions
    InitialMatching --> StaticAnalysis: create_analysis_floats_create_thunks
    StaticAnalysis --> Refinement: match_array_elements_name_thunks
    Refinement --> [*]: Comparison_Ready
```
Sources: [reccmp/compare/core.py:181-228]()

### Key Components

*   **`Compare`**: The coordinator. It holds references to the binary images, the PDB analysis, and the database [reccmp/compare/core.py:74-88]().
*   **`EntityDb`**: The storage layer. It handles the merging of `ORIG` and `RECOMP` entities into matches [reccmp/compare/db.py:1-50]().
*   **`FunctionComparator`**: A specialized tool used later in the process to perform the actual assembly-level diffing [reccmp/compare/core.py:130-138]().

Sources: [reccmp/compare/core.py:1-228](), [reccmp/compare/analyze.py:1-320](), [reccmp/compare/mutate.py:1-117]()

---

