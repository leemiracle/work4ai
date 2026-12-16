<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Semantic Passes · fetched 2026-11-19 -->

# Semantic Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_k8s.c](internal/cbm/extract_k8s.c)
- [src/pipeline/pass_importance.c](src/pipeline/pass_importance.c)
- [src/pipeline/pass_infrascan.c](src/pipeline/pass_infrascan.c)
- [src/pipeline/pass_k8s.c](src/pipeline/pass_k8s.c)
- [src/pipeline/pass_semantic.c](src/pipeline/pass_semantic.c)
- [src/pipeline/pass_semantic_edges.c](src/pipeline/pass_semantic_edges.c)
- [src/pipeline/pass_similarity.c](src/pipeline/pass_similarity.c)
- [src/pipeline/pass_usages.c](src/pipeline/pass_usages.c)
- [src/semantic/semantic.c](src/semantic/semantic.c)
- [src/semantic/semantic.h](src/semantic/semantic.h)
- [src/simhash/minhash.c](src/simhash/minhash.c)
- [src/simhash/minhash.h](src/simhash/minhash.h)
- [tests/test_complexity.c](tests/test_complexity.c)
- [tests/test_importance.c](tests/test_importance.c)
- [tests/test_simhash.c](tests/test_simhash.c)

</details>



This page documents the suite of semantic relationship passes (Pass 4-8) that run after entity extraction and call resolution to enrich the knowledge graph with imports, usages, type references, implementation/decorator relations, thrown exceptions, read/write accesses, semantic enrichment, similarity, and semantic edges. These passes bridge raw definitions to rich semantic graphs supporting structural queries and code intelligence.

---

## Pass Execution Overview

The semantic passes follow initial structure and call-resolution passes and run mostly sequentially. They operate on the `cbm_gbuf_t` graph buffer, the `cbm_registry_t` symbol registry, and cached extraction results (`CBMFileResult`), reading and writing graph nodes and edges.

```mermaid
flowchart TD
    P2["Pass 2: pass_definitions\n(Structure Extraction)"]
    P3["Pass 3: pass_calls\n(CALLS/LSP resolution)"]
    P4["Pass 4: pass_pkgmap\n(IMPORTS resolution)"]
    P5["Pass 5: pass_semantic\n(IMPLEMENTS/DECORATES)"]
    Enrich["pass_enrichment\n(decorator tagging)"]
    P6["Pass 6: pass_usages\n(USAGE, THROWS edges)"]
    P7["Pass 7: pass_usages\n(READS/WRITES edges)"]
    P8["Pass 8: pass_similarity\n(SIMILAR_TO edges)"]
    PSE["Pass 8.1: pass_semantic_edges\n(SEMANTICALLY_RELATED edges)"]

    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> Enrich
    Enrich --> P6
    P6 --> P7
    P7 --> P8
    P8 --> PSE
```

This ordering ensures dependent data is available progressively, minimizing recomputation and memory use.

Sources: [src/pipeline/pass_semantic.c:1-13](), [src/pipeline/pass_usages.c:1-13](), [src/pipeline/pass_semantic_edges.c:1-11]()

---

## Edge Types Created by Semantic Passes

| Edge Type           | Source Node Type        | Target Node Type          | Key Properties                  | Implemented In                   |
|---------------------|------------------------|--------------------------|--------------------------------|---------------------------------|
| `IMPORTS`           | File/Module             | Module/File               | `local_name`, `via`             | `pass_semantic.c`, `pass_calls.c` |
| `IMPLEMENTS`        | Class/Struct            | Interface                 | —                              | `pass_semantic.c`               |
| `DECORATES`         | Function/Method         | Function                  | `decorator`                    | `pass_semantic.c`               |
| `THROWS` / `RAISES` | Function                | Class (Exception type)    | `exception_name`               | `pass_usages.c`                 |
| `READS` / `WRITES`  | Function/Method         | Variable                  | —                              | `pass_usages.c`                 |
| `USAGE`             | Any                    | Any                       | —                              | `pass_usages.c`                 |
| `SIMILAR_TO`        | Function/Method         | Function/Method           | `jaccard` similarity            | `pass_similarity.c`             |
| `SEMANTICALLY_RELATED` | Any                  | Any                       | `score`, `signals`             | `pass_semantic_edges.c`         |
| `CONFIGURES`        | File/Function           | Environment Variable      | `key`, `value`                 | `pass_configlink.c`             |

Sources: [src/pipeline/pass_usages.c:1-13](), [src/pipeline/pass_semantic.c:1-13](), [src/pipeline/pass_semantic_edges.c:1-11](), [src/pipeline/pass_configlink.c:1-10]()

---

## Pass 4: Import and Configuration Resolution

### Import Map Construction

The pipeline builds a per-file import map linking import aliases (`local_name`) to target module qualified names (QNs). This map is reused across passes that perform name resolution and edge creation.

The fast path reads from the cached `CBMFileResult.imports` array, extracting valid `(local_name, module_path)` pairs. It converts module paths to module QNs and looks up corresponding graph buffer nodes [src/pipeline/pass_semantic.c:78-115](). This avoids JSON parsing and redundant graph queries.

If no cached extraction is available, the fallback scans the graph buffer edges of type `IMPORTS` from the file node, parsing the `local_name` property from each edge's JSON to collect import mappings [src/pipeline/pass_semantic.c:118-162]().

Memory allocation and freeing helpers manage keys and values arrays carefully to avoid leaks [src/pipeline/pass_semantic.c:165-175]().

### Configuration Linkage

`pass_configlink.c` builds `CONFIGURES` edges linking files or functions to environment variables or config keys referenced.

These edges are materialized by analyzing extracted environment variable access carriers in the file results [src/pipeline/pipeline_internal.h:148-150]().

---

## Pass 5: Semantic Relationships (Inherits, Implements, Decorates)

### Inheritance & Implementation Edges

This pass processes `INHERITS`, `IMPLEMENTS`, and `DECORATES` edges based on class inheritance, interface implementation, and function/method decorators.

- Re-extracts files to read `base_classes`, `decorators`, and `impl_traits` fields from `CBMDefinition` entries, since this info is not stored in node properties JSON [src/pipeline/pass_semantic.c:9-13]().
- Uses `cbm_registry_resolve` to resolve names to QNs in the registry [src/pipeline/pass_semantic.c:171-182]().
- The `resolve_as_class` helper ensures targets are container types (Class, Struct, Interface, Trait), supporting Rust/Go/Swift/D traits and Go struct embedding [src/pipeline/pass_semantic.c:178-188]().
- Supports directory-module languages (Java, Go) by deriving module QNs from containing directories [src/pipeline/pass_semantic.c:31-37]().

### Decorator Extraction and Tokenization

Decorator functions (e.g., Rust's `#[derive(Debug)]`, Python/TS `@app.route`) are extracted as clean identifiers.

- Parsed by `extract_decorator_func` - strips syntax trees and identifier delimiters to yield simple decorator names for lookup and conversion to QNs [src/pipeline/pass_semantic.c:190-205]().
- Later passes (e.g., `pass_enrichment.c`) perform camelCase splitting and tokenization to enrich semantic vectors with decorator info.

---

## Pass 6 & 7: Usages, Throws, and Read/Write Access

The `pass_usages.c` module handles identifier usage resolution, exception throwing, and variable read/write edge generation, all in a single combined pass to optimize file re-extractions and registry lookups.

### Usage Resolution

- Re-extracts files and uses the shared import map builder (`build_import_map`) to map import keys to QNs [src/pipeline/pass_usages.c:110-120]().
- Resolves usage nodes to targets using the registry. Falls back to approximate or same-module resolution heuristics [src/pipeline/pass_usages.c:147-168]().
- Properly associates usages within the enclosing function or file, avoiding attribution to project or folder nodes [src/pipeline/pass_usages.c:125-144]().

### Throws / Checked Exceptions

- Detects throws/raises and links to exception class nodes.
- Uses `is_checked_exception` heuristic to discriminate checked exceptions by absence of words "Error", "Panic", etc. [src/pipeline/pass_usages.c:96-110]().

### Read/Write Data Flow Edges

- Resolves variable reads and writes similarly through the registry.
- Tracks data flow in the graph for impact and tracing analyses.

---

## Pass 8: Similarity and Semantic Edges

### MinHash-Based Similarity (`SIMILAR_TO` edges)

`pass_similarity.c` compares function and method nodes to detect near-clones or highly similar code segments by structural fingerprinting:

- Reads MinHash fingerprint hex strings ("fp") from node properties [src/pipeline/pass_similarity.c:45-70]().
- Builds locality-sensitive hash (LSH) indices for efficient near neighbor queries in large corpora.
- Emits `SIMILAR_TO` edges for pairs exceeding a configurable Jaccard threshold (default ~0.95) [src/simhash/minhash.h:1-132]().

### Enhanced Semantic Edge Pass (`SEMANTICALLY_RELATED`)

The `pass_semantic_edges.c` pass computes edges based on 11 combined semantic signals such as:

- TF-IDF vocabulary overlap.
- Random Indexing co-occurrence.
- API and type signature matching.
- Decorator pattern similarity.
- AST structural profiles.
- Data flow parameters.
- Graph diffusion to propagate similarity scores.

It uses zero external dependencies, relying solely on the graph buffer metadata and extracted AST profiles [src/pipeline/pass_semantic_edges.c:1-171]().

#### Semantic Pattern Token Injection

To bridge vocabulary gaps, the pass injects semantic tokens from body text, call targets, and recognized code patterns (e.g., error handling, logging).

This allows abstract notions (e.g., "error handling") to be linked across differently named but semantically related functions [src/pipeline/pass_semantic_edges.c:150-175]().

#### Candidate Scoring and Edge Emission

- Builds LSH multi-band indices for candidate pairs.
- Scores candidate pairs with weighted linear combinations of signals.
- Applies graph diffusion for transitive closure enhancement.
- Emits `SEMANTICALLY_RELATED` edges respecting max edges and thresholds.

---

## Diagrams Bridging Natural Language and Code Entity Spaces

### Semantic Token Injection Bridging NLP Concepts to Code Functions

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["'How are errors handled in the API?'"]
    end

    subgraph "Code Entity Space"
        PassSemanticEdges["pass_semantic_edges.c: inject_body_pattern_tokens()"]
        Func1["ValidateUser (Go)"]
        Func2["LogError (Go)"]
    end

    Query --> PassSemanticEdges
    PassSemanticEdges -- "Inject tokens: error, handling" --> Func1
    PassSemanticEdges -- "Inject tokens: error, logging" --> Func2
    Func1 -- "SEMANTICALLY_RELATED (0.88)" --> Func2
```

### Import Resolution Flow Connecting File Imports to Graph Nodes

```mermaid
flowchart LR
    File["File Node: src/main.go"]
    ImportMap["build_import_map()"]
    LocalNames["Local Names: fmt, io"]
    TargetModules["Target Modules: fmt (std), io (custom)"]
    Registry["cbm_registry_t (symbol registry)"]
    GraphBuffer["cbm_gbuf_t (graph buffer)"]

    File --> ImportMap
    ImportMap --> LocalNames
    LocalNames --> Registry
    Registry --> TargetModules
    TargetModules --> GraphBuffer
```

---

## Summary

Semantic passes 4 through 8 advance the MCP indexing pipeline from raw definitions and calls to rich semantic graphs by:

- Resolving imports and configuration access.
- Establishing inheritance, implementation, and decoration relations.
- Mapping usage references, exceptions, and data flow edges.
- Computing similarity via MinHash fingerprints.
- Constructing semantically related edges from multi-signal embeddings and code patterns.

This layered pass design yields a knowledge graph that facilitates precise, structural, behavioral, and semantic queries over large codebases.

Sources:  
[src/pipeline/pass_semantic.c:1-182](),  
[src/pipeline/pass_usages.c:1-169](),  
[src/pipeline/pass_semantic_edges.c:1-171](),  
[src/pipeline/pass_similarity.c:1-200](),  
[src/simhash/minhash.h:1-132](),  
[src/semantic/semantic.h:1-171](),  
[src/pipeline/pipeline_internal.h:140-150](),  
[src/pipeline/pass_configlink.c:1-10]()

---

