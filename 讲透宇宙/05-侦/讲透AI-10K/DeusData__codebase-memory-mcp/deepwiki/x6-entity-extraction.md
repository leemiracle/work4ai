<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Entity Extraction · fetched 2026-11-19 -->

# Entity Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipeline/fqn.c](src/pipeline/fqn.c)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_doclinks.c](src/pipeline/pass_doclinks.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pass_pkgmap.c](src/pipeline/pass_pkgmap.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/repro/repro_issue964.c](tests/repro/repro_issue964.c)
- [tests/test_doclinks.c](tests/test_doclinks.c)
- [tests/test_edge_imports.c](tests/test_edge_imports.c)
- [tests/test_edge_structural.c](tests/test_edge_structural.c)
- [tests/test_fqn.c](tests/test_fqn.c)
- [tests/test_lang_contract.c](tests/test_lang_contract.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>



This page documents the entity extraction phase of the indexing pipeline, specifically Passes 1-2, focusing on:

- Building structural nodes representing projects, folders, packages, and files.
- Extracting code definitions (`CBMDefinition` entities).
- Computing fully qualified names (FQNs) for definitions.
- Managing the extraction result cache to optimize repeated parsing during the pipeline.

This phase is a core foundation for building the persistent code knowledge graph with precise symbol information necessary for subsequent passes like call resolution and semantic indexing.

---

## Overview of Pass 1-2 (Entity Extraction)

The entity extraction phase corresponds largely to the **Phase 3A** parallel extraction phase in the pipeline [`src/pipeline/pass_parallel.c:4-12`]().

### Key responsibilities:

1. **Structural Node Creation:** Establish nodes in the graph for hierarchical structure such as Project, Folder, Package, and File.

2. **Source File Reading:** Load the source files' bytes from disk.

3. **Definition Extraction:** Invoke language-specific extraction to discover entities like functions, methods, classes, variables, etc.

4. **CBMDefinition Population:** Create detailed `CBMDefinition` structs recording entity properties, source locations, signatures, and semantic features.

5. **Qualified Name (FQN) Computation:** Compute canonical fully qualified names for entities accounting for module paths and special cases such as Python `__init__.py` or JavaScript/TypeScript `index` files.

6. **Extraction Result Caching:** Cache `CBMFileResult` instances to avoid redundant re-parsing during downstream resolution passes.

7. **Memory Back-pressure & Source Retention:** Optionally retain file text in-memory arenas for rapid cross-file type inference while bounding memory usage.

### Data flow overview:

```mermaid
graph LR
    A["Work Queue: Files to Index"] --> B["Parallel workers in pass_parallel.c"]
    B --> C["Read Source File from Disk"]
    C --> D["cbm_extract_file() - Extraction Core"]
    D --> E["Extract Definitions (CBMDefinition)"]
    D --> F["Extract Calls, Imports, Usages (other passes)"]
    E --> G["Compute FQN for each Definition"]
    E --> H["Create Graph Buffer Nodes"]
    B --> I["Cache CBMFileResult per file"]
    I --> J["Used by resolver phase to reuse parse results"]
```

Sources: [src/pipeline/pass_parallel.c:4-12](), [src/pipeline/pass_definitions.c:1-206](), [internal/cbm/cbm.h:182-220]()

---

## Core Extraction: `cbm_extract_file`

### Function Purpose

The function `cbm_extract_file` is the core entry point for entity extraction. It takes a source file path, buffer, language spec, and callback hooks, then produces a `CBMFileResult` containing all discovered definitions, calls, imports, etc.

### Workflow inside `cbm_extract_file`:

- **Arena and Parser Setup:** Initializes a memory arena for allocations and obtains a thread-local Tree-sitter parser instance.

- **AST Parsing:** Parses the source code into a syntax tree using Tree-sitter.

- **Unified Extraction:** Delegates to extraction helpers (`extract_unified_file`) that implement language-agnostic & language-specific logic to traverse AST nodes and discover definitions and other entities.

- **Extraction Modules:** `cbm_extract_file` incorporates multiple extraction submodules including definitions, calls, imports, usages, semantic edges, type references, environment accesses and type assignments.

### Extraction modularity

Extraction divides responsibilities among multiple modules specializing in distinct entity types:

| Extraction Module   | Purpose                        | Key Types Produced           |
|---------------------|--------------------------------|-----------------------------|
| `extract_defs.c`    | Extracting definitions like functions, classes, methods | `CBMDefinition`              |
| `extract_calls.c`   | Extracting call expressions and targets                 | `CBMCall`                   |
| `extract_imports.c` | Extracting import statements and module aliases         | `CBMImport`                 |
| `extract_usages.c`  | Extracting usage references                               | `CBMUsage`                  |
| `extract_semantic.c`| Collecting semantic relations (implements, decorates)   | Semantic edge data          |
| `extract_type_refs.c`| Extracting type reference information                    | TypeRefs                    |
| `extract_env_accesses.c`| Environment variable accesses                         | EnvAccess                   |
| `extract_type_assigns.c`| Type assignment nodes                                  | TypeAssign                  |
| `extract_channels.c`| Channels in asynchronous code                             | `CBMChannel`                |

```mermaid
graph TD
    cbm_extract_file --> extract_defs["extract_defs.c: CBMDefinition"]
    cbm_extract_file --> extract_calls["extract_calls.c: CBMCall"]
    cbm_extract_file --> extract_imports["extract_imports.c: CBMImport"]
    cbm_extract_file --> extract_usages["extract_usages.c: CBMUsage"]
    cbm_extract_file --> extract_semantic["extract_semantic.c"]
    cbm_extract_file --> extract_type_refs["extract_type_refs.c"]
    cbm_extract_file --> extract_env_accesses["extract_env_accesses.c"]
    cbm_extract_file --> extract_type_assigns["extract_type_assigns.c"]
    cbm_extract_file --> extract_channels["extract_channels.c: CBMChannel"]
```

Sources: [internal/cbm/extract_defs.c:84-112](), [internal/cbm/extract_calls.c:90-163](), [src/pipeline/pass_definitions.c:44-105]()

---

## CBMDefinition: Code Entity Representation

`CBMDefinition` represents a single code entity extracted from source. It contains rich semantic and positional information.

### Important fields in `CBMDefinition`:

| Field               | Description                                                                                                            | Code Reference                  |
|---------------------|------------------------------------------------------------------------------------------------------------------------|--------------------------------|
| `label`             | Entity type label (e.g. "Function", "Class", "Method", "Variable", "Macro")                                            | [internal/cbm/cbm.h:183]()      |
| `name`              | Short/simple name of the entity                                                                                        | [internal/cbm/cbm.h:184]()      |
| `qualified_name`    | Fully-qualified name (FQN), computed by joining project, package, and symbol names                                      | [internal/cbm/cbm.h:185]()      |
| `file_path`          | Rel path of source file containing the definition                                                                      | [internal/cbm/cbm.h:186]()      |
| `start_byte`, `end_byte` | Byte offsets in source file for the definition span                                                                 | [internal/cbm/cbm.h:187-188]()  |
| `start_line`, `end_line` | Line numbers for the definition's extent                                                                             | [internal/cbm/cbm.h:189-190]()  |
| `signature`          | String capturing the function or method signature                                                                       | [internal/cbm/cbm.h:191]()      |
| `return_type`        | Return type annotation, if any                                                                                          | [internal/cbm/cbm.h:192]()      |
| `param_names` / `param_types` | Arrays of parameter names and types                                                                               | [internal/cbm/cbm.h:193-194]()  |
| `docs`               | Documentation comment or docstring                                                                                      | [internal/cbm/cbm.h:195]()      |
| `exported`           | Boolean indicating if the entity is exported/public                                                                     | [internal/cbm/cbm.h:196]()      |
| `test`               | Flag if entity appears to be a test function/method                                                                     | [internal/cbm/cbm.h:197]()      |
| `class_name`         | If a method, the enclosing class name                                                                                   | [internal/cbm/cbm.h:198]()      |
| `module_name`        | Name of the module or package the entity is contained in                                                                | [internal/cbm/cbm.h:199]()      |
| `fingerprint`        | MinHash fingerprint (k-shingles) computed from function body for similarity detection                                   | [internal/cbm/cbm.h:200]()      |
| `fingerprint_k`      | Number of hashes in fingerprint                                                                                          | [internal/cbm/cbm.h:201]()      |
| `structural_profile` | AST structural profile string that encodes the shape of the code                                                         | [internal/cbm/cbm.h:202]()      |
| `body_tokens`        | Raw identifier tokens extracted from the body, used for semantic search                                                  | [internal/cbm/cbm.h:203]()      |
| `lines`              | Count of lines in the entity’s body                                                                                      | [internal/cbm/cbm.h:212]()      |
| Method/class flags   | Booleans indicating `is_constructor`, `is_static`, `is_abstract`, `is_interface`, `is_enum`                             | [internal/cbm/cbm.h:213-217]()  |
| Variable flags       | Booleans for `is_field`, `is_global`, `is_local`                                                                        | [internal/cbm/cbm.h:218-220]()  |

---

### Semantic Metadata Computations

The `extract_defs.c` phase calls specialized functions:

- `compute_fingerprint` to generate MinHash fingerprints of function bodies using `cbm_minhash_compute` to support similarity-based semantic analysis [`internal/cbm/extract_defs.c:131-168`]().

- `cbm_ast_profile_compute` generates compact strings encoding the AST’s structural profile for a definition (indicating nesting and control flow forms), used downstream for indexing coverage and similarity [`internal/cbm/extract_defs.c:155-167`]().

- `extract_body_ident_tokens` recursively scans the function body AST subtree and accumulates unique identifier tokens (variables, properties, fields) useful for semantic retrieval [`internal/cbm/extract_defs.c:84-126`]().

Sources: [internal/cbm/extract_defs.c:84-168](), [internal/cbm/cbm.h:182-220]()

---

## FQN (Fully Qualified Name) Computation

Fully Qualified Names are computed to yield globally unique and canonical identifiers for entities, respecting language-specific conventions.

### Key points:

- **Project Name Prefix:** The project name prefixes all FQNs, e.g., `"myproj.pkg.func"`.

- **Path Normalization:** File and package path segments are dot-separated in the FQN, matching language package/module semantics.

- **Special Module File Stripping:**

  - Python `__init__.py` files are treated specially: symbols inside map to the package QN (no `__init__` in the QN), but the module QN for the file itself contains `__init__` to avoid collision with the folder QN.

  - JavaScript/TypeScript `index.js`, `index.ts` module files are stripped similarly for cleaner QNs.

- **File Nodes:** Files themselves have a special file node with the name `"__file__"`.

- The library provides:

  - `cbm_pipeline_fqn_compute(project, file_rel_path, symbol_name)` to compute symbol FQNs.

  - `cbm_pipeline_fqn_module(project, file_rel_path)` to compute the module/file FQN.

  - `cbm_pipeline_fqn_folder(project, folder_rel_path)` for folder-level QNs.

Test cases verify these naming conventions and collisions prevention [`tests/test_registry.c:13-212`]().

Sources: [src/pipeline/fqn.c (implied)], [tests/test_registry.c:13-212]()

---

## Structural Nodes (Project, Folder, Package, File)

During Pass 1-2, structural nodes representing the repository’s hierarchy are created and inserted in the graph buffer.

- **Project Node:** Root node representing the entire project.

- **Folder Nodes:** Represent directories, with qualified names matching their path segments.

- **Package Nodes:** For languages with explicit package/module manifests.

- **File Nodes:** Represented by QN `"__file__"` appended to the module QN, distinguishing the file node from symbols declared inside it.

These nodes form the backbone for scoping and for edges linking definitions, imports, and calls.

Sources: [src/pipeline/pipeline.c] (implied orchestration), [src/pipeline/pass_definitions.c]()

---

## Extraction Result Cache

### Purpose

The pipeline caches the `CBMFileResult` (which holds definitions, calls, imports, etc.) per file index position to avoid redundant parsing and extraction in later passes, especially during call resolution.

### Implementation

- In `cbm_pipeline_ctx_t` (the pipeline context), there is a `result_cache` array indexed by file position [`src/pipeline/pipeline_internal.h:98-103`]().

- During Phase 3A extraction (`pass_parallel.c`), results are stored in this cache instead of freeing immediately.

- Later passes reuse cached extraction results instead of re-extracting, eliminating extra file I/O and Tree-sitter parsing [`src/pipeline/pass_parallel.c:8-12`]().

---

## Incremental Re-indexing and Entity Extraction

When incremental re-indexing is performed (`pipeline_incremental.c`), extraction is selectively rerun only on changed files after comparing file timestamps and hashes to stored metadata:

- Changed files are wiped from the graph DB before re-extraction.

- The extraction passes produce updated definitions and structural nodes.

- Merging updates into the disk-backed SQLite DB follows extraction [`src/pipeline/pipeline_incremental.c:1-11`]().

This strategy conserves work while keeping extracted entity data up-to-date.

Sources: [src/pipeline/pipeline_incremental.c:1-11]()

---

## Natural Language Space to Code Entity Space Mapping

Two sample diagrams illustrating flow from system natural language concepts (e.g., project names, route names) to extracted code entities (e.g., function nodes, route nodes):

### Diagram 1: Project Structure Mapping

```mermaid
graph TD
    NL_ProjectName["\"MyCoolProject\" (Natural Language Project Name)"]
    NL_Folder["\"pkg/util/\" (Folder Path)"]
    NL_File["\"helper.go\" (File Name)"]
    NL_Function["\"Help()\" (Function Symbol)"]

    NL_ProjectName --> QN_Project["Node: cbm_gbuf_node_t(label='Project', name='MyCoolProject')"]
    NL_Folder --> QN_Folder["Node: cbm_gbuf_node_t(label='Folder', qualified_name='MyCoolProject.pkg.util')"]
    NL_File --> QN_File["Node: cbm_gbuf_node_t(label='File', qualified_name='MyCoolProject.pkg.util.helper.__file__')"]
    NL_Function --> QN_Def["CBMDefinition(name='Help', qualified_name='MyCoolProject.pkg.util.Help', label='Function')"]

    QN_Project --> QN_Folder
    QN_Folder --> QN_File
    QN_File --> QN_Def
```

### Diagram 2: Route Name to Function Mapping (Service Patterns)

```mermaid
graph TD
    NatRouteName["HTTP Route: \"/user/{id}\""]
    CanonRouteName["Canonicalized Route: \"/user/{}\""]
    RouteNode["Graph Node: cbm_gbuf_node_t(label='Route', name='__route__/user/{}')"]
    HandlerFunc["Function Node: cbm_gbuf_node_t(label='Function', qualified_name='MyCoolProject.api.UserHandler')"]

    NatRouteName --> CanonRouteName
    CanonRouteName --> RouteNode
    RouteNode --> HandlerFunc
    HandlerFunc -.->|CALLS Edge| OtherFunc["Other Functions"]

    subgraph ServicePatternMatch
        RouteNode
        HandlerFunc
    end
```

These diagrams illustrate how textual names/concepts in the system (project, route names) correspond to concrete code graph entities and definitions extracted during Pass 1-2.

---

# Summary

Pass 1-2 of the indexing pipeline builds the foundational structural nodes and extracts rich semantic definitions from all source files. Central components include:

- The parallel extraction phase in `pass_parallel.c` managing file reading, parsing, and caching.

- The `CBMDefinition` entity structure representing code symbols with detailed source and semantic metadata.

- Fully qualified name computations customized for language idioms and module patterns.

- An extraction cache reused during multi-pass indexing to maximize performance.

- Support for incremental re-indexing to optimize update costs.

Together, these enable rapid structural queries and precise semantic resolution downstream in the indexing pipeline.

---

# Sources

- `src/pipeline/pass_parallel.c:4-12`  
- `src/pipeline/pass_parallel.c:30-35`  
- `src/pipeline/pass_definitions.c:44-105`  
- `internal/cbm/extract_defs.c:84-168`  
- `internal/cbm/cbm.h:182-220`  
- `internal/cbm/extract_calls.c:90-163`  
- `src/pipeline/pass_calls.c:10-190`  
- `src/pipeline/pipeline_incremental.c:1-11`  
- `src/pipeline/pipeline_internal.h:98-103`  
- `tests/test_registry.c:13-212`

---

