<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 3 Analysis Engine · fetched 2026-11-16 -->

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)

</details>



The Analysis Engine is responsible for processing bytecode, extracting meaningful information, and enabling various features like search, graph generation, and deobfuscation. It leverages a worker pool for parallel processing and manages the lifecycle of analysis states for entries.

## Analysis Pipeline & Workers

The analysis pipeline orchestrates how bytecode entries are processed. It defines different `AnalysisState`s (e.g., `NONE`, `PARTIAL`, `FULL`) [src/lib/workspace/analysis/index.ts:17-21]() that an `Entry` can be in, reflecting the depth of analysis performed. Analysis tasks are offloaded to a pool of `AnalysisWorker` instances [src/lib/workspace/analysis/index.ts:23](), which run in Web Workers to prevent blocking the main UI thread. These workers perform tasks such as reading class files, collecting entry points, and identifying characteristics of classes. Background analysis is scheduled to process entries efficiently without user intervention.

For details, see [Analysis Pipeline & Workers](#3.1).

Sources:
- src/lib/workspace/analysis/index.ts
- src/lib/workspace/analysis/worker.ts

## Search

The search functionality allows users to query the loaded bytecode for various patterns. It supports different `QueryType`s (e.g., `PSEUDOCODE`, `CONSTANT_POOL`, `STRING`, `FIELD`, `METHOD`) and `SearchMode`s (e.g., `PARTIAL_MATCH`, `EXACT_MATCH`, `REGEXP`) [src/lib/workspace/analysis/search.ts:4-16](). Search queries are executed on `AnalysisWorker` instances [src/lib/workspace/analysis/index.ts:187]() to leverage parallel processing. The results are then displayed in a dedicated search pane, allowing users to navigate to the relevant code sections.

For details, see [Search](#3.2).

### Search Workflow Diagram

```mermaid
graph TD
    A[User Input in Search Pane] --> B{Search Pane UI: search.svelte};
    B -- "Query (QueryType, SearchMode, Value)" --> C[search() function: index.ts];
    C -- "Filter Class Entries" --> D[Rate-limited ClassEntry Iteration];
    D -- "Dispatch to AnalysisWorker" --> E[AnalysisWorker.search(): worker.ts];
    E -- "Process SearchData (Node, Query)" --> F{Create Comparator};
    F -- "Apply Comparator based on QueryType" --> G[Search Logic (e.g., searchPoolEntries, searchMembers)];
    G -- "SearchResultData (value, member)" --> H[onResult Callback in search() function];
    H -- "Aggregate SearchResult (value, entry, member)" --> I[Update Search Pane Results];
    I --> J[Render Results in ResultGroup: results.svelte];

    subgraph UI Thread
        B
        C
        D
        H
        I
        J
    end

    subgraph Worker Thread
        E
        F
        G
    end

    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- src/lib/workspace/analysis/index.ts
- src/lib/workspace/analysis/search.ts
- src/lib/workspace/analysis/worker.ts
- src/lib/components/pane/search/search.svelte
- src/lib/components/pane/search/dropdown.svelte

## Transformers

Bytecode transformers modify the bytecode representation of classes. These transformations can be used for normalization, improving readability, or applying deobfuscation techniques. Transformers are applied at specific `TransformationPoint`s during the analysis lifecycle [src/lib/workspace/analysis/index.ts:46](), ensuring that modifications occur at the appropriate stage. They can operate in-place on the `ClassEntry`'s `Node` object.

For details, see [Transformers](#3.3).

Sources:
- src/lib/workspace/analysis/index.ts

## Graphs: Control Flow, Call and Hierarchy

The Analysis Engine computes various graph representations of the codebase to aid understanding. This includes:
*   **Control Flow Graphs (CFG)**: Illustrate the flow of execution within methods.
*   **Call Graphs**: Show relationships between methods (who calls whom).
*   **Inheritance Graphs**: Depict class hierarchies.

These graphs are computed by the `AnalysisWorker`s [src/lib/workspace/analysis/worker.ts:21]() and then laid out using algorithms like ELK. The visual rendering is handled by SvelteFlow, with custom Svelte components for nodes and edges.

For details, see [Graphs: Control Flow, Call and Hierarchy](#3.4).

Sources:
- src/lib/workspace/analysis/worker.ts

## Mappings (Deobfuscation)

Mappings are crucial for deobfuscation, allowing the tool to translate obfuscated names back to their original, human-readable forms. The Analysis Engine supports various mapping formats, including Tiny v1/v2, SRG, CSRG, TSRG, and ProGuard. It provides functionality to load, store, and export these mappings, which are then applied during analysis and display to enhance readability.

For details, see [Mappings (Deobfuscation)](#3.5).

---

