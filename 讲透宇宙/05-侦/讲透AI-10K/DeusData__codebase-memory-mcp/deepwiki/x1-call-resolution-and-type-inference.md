<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Call Resolution and Type Inference · fetched 2026-11-19 -->

# Call Resolution and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/lsp/go_lsp.c](internal/cbm/lsp/go_lsp.c)
- [internal/cbm/lsp/go_lsp.h](internal/cbm/lsp/go_lsp.h)
- [internal/cbm/lsp/scope.c](internal/cbm/lsp/scope.c)
- [internal/cbm/lsp/scope.h](internal/cbm/lsp/scope.h)
- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/lsp_resolve.h](src/pipeline/lsp_resolve.h)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_lsp_cross.c](src/pipeline/pass_lsp_cross.c)
- [src/pipeline/pass_lsp_cross.h](src/pipeline/pass_lsp_cross.h)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)
- [tests/test_parallel.c](tests/test_parallel.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>



This page details Pass 3 of the indexing pipeline in `codebase-memory-mcp`: how calls are resolved to target definitions and how type inference via language servers (LSPs) contributes to precision. Key subsystems including the function registry, multi-strategy resolution algorithms, package manifest handling (pkgmap), service pattern matching, and cross-LSP resolution are covered. This process produces critical edges like `CALLS`, `HTTP_CALLS`, and `ASYNC_CALLS` which enrich the code knowledge graph.

---

## Overview

After Pass 2 extracts code definitions, Pass 3 focuses on resolving each call site encountered during re-extraction. Calls vary from simple direct calls (e.g., `foo()`) to qualified calls (`pkg.foo()`) or chained method calls (`obj.Get().Set()`). Call resolution involves mapping callee identifiers to fully-qualified names (QNs) representing graph nodes.

This subsystem consists of:

- **Function Registry (`cbm_registry_t`)**: Holds all registered callable symbols indexed by qualified and simple names to support candidate lookup and scoring [src/pipeline/registry.c:3-99]().
- **Multi-Strategy Resolution**: Implements prioritized strategies including import map lookup, same-module matching, unique-name disambiguation, and suffix-based fuzzy matching with scoring heuristics [src/pipeline/registry.c:6-90]().
- **Package Manifest (pkgmap) Resolution**: Maps bare module imports (e.g., `@myorg/pkg`) to corresponding local source entries based on package manifests like `package.json` and `go.mod` [src/pipeline/pass_pkgmap.c:2-100]() (file excerpts provided).
- **Service Pattern Matcher**: Identifies calls to known HTTP/async libraries via pattern matching to decorate call edges with service kinds and handle special routing/call edges [internal/cbm/service_patterns.c:1-50]() (from cluster context).
- **Cross-LSP Type-Aware Resolution**: Uses language-specific LSP-driven logic to resolve method calls based on inferred types and cross-file bindings, implemented in cross-file resolution passes [src/pipeline/pass_lsp_cross.c:3-180]().
- **Call Edge Emission**: Resolved calls are emitted as graph edges with confidence values and strategy metadata for downstream clients and analyses.

These elements work in concert during Pass 3, operating on cached extraction results optimized for multi-threaded execution [src/pipeline/pass_parallel.c:1-159]().

Sources: [src/pipeline/registry.c:3-99](), [src/pipeline/pass_calls.c:1-190](), [src/pipeline/pass_lsp_cross.c:1-171](), [src/pipeline/pass_pkgmap.c:1-182](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_parallel.c:1-159]()

---

## 1. Multi-Strategy Call Resolution Algorithm

`cbm_registry_t` uses a prioritized, tiered approach to resolve callee names, applying each strategy in sequence until a match with sufficient confidence is found.

### Strategies:

| Strategy Name    | Description                                    | Confidence Score |
|------------------|------------------------------------------------|------------------|
| **Import Map**   | Direct resolution via the file's imports map, i.e., local aliases mapping to modules [src/pipeline/registry.c:57-60]() | 0.95 |
| **Same Module**  | Definitions in the same source file or package/module as the caller [src/pipeline/registry.c:60-63]() | 0.90 |
| **Unique Name**  | Names with only one candidate registered across the entire project [src/pipeline/registry.c:63-65]() | 0.75 |
| **Suffix Match** | Fuzzy matching by suffix with scoring considering reference distance and test-code demotion [src/pipeline/registry.c:66-170]() | 0.55 |

### Confidence Score Details

- Import map matches have highest confidence (0.95), reflecting explicit imports.
- Same-module matches have near-import confidence (0.90), capturing local context.
- Unique-name matches reflect global uniqueness (0.75) but lower than direct imports.
- Suffix matches apply when multiple candidates with matching names exist, scoring candidates by common prefix length and penalizing test/mock code using `REG_TEST_PENALTY`.

### Bail-Out on Candidate Explosion

To prevent performance degradation, names with more than 256 candidates are pruned early, as these become unresolvable by name alone and cause disproportionate CPU overhead (e.g., common names like `dev` or `flags`) [src/pipeline/registry.c:15-22]().

### Reachability Memoization

To optimize repeated reachability checks from a caller module to a candidate definition (e.g., checking import chains), the registry uses a thread-local cache `_reach_cache` for memoizing these checks per file during a pass, minimizing redundant computation especially on large repos [src/pipeline/registry.c:180-191]().

---

## 2. Package Manifest Resolution (pkgmap)

To address external imports and bare module references, the pipeline includes a **pkgmap** subsystem that maps package manifest files to local repository entries.

### Key Features

- **Manifest Types**: Supports Go (`go.mod`), Node.js/TS (`package.json`), Rust (`Cargo.toml`), Python (`pyproject.toml`), PHP (`composer.json`), and others.
- **Depth-Limited Walk**: Recursively searches directories up to `PKGMAP_WALK_MAX_DEPTH` (64) to locate manifests, avoiding infinite loops on symlinks/junctions.
- **Entry Point Resolution**: Extracts project name and main entry file(s) from manifest contents.
- **QN Computation**: Combines manifest directory path and entry point file path, normalizing and stripping extensions to form a qualified module path [src/pipeline/pass_pkgmap.c:167-182]().

---

## 3. Service Pattern Matching and HTTP Call Resolution

The system detects service-level call patterns for HTTP and async messaging libraries (e.g., `axios.get()`, Express.js routes) using internal pattern tables.

### Route Node Canonicalization

- Framework-specific route parameters (`:id`, `{id}`, `<id>`, `${param}`) are normalized to a canonical `{}` token via `cbm_route_canon_path()` to enable exact graph matching across service calls and route handler definitions [src/pipeline/pass_route_nodes.c:47-58]().
- Route nodes are created with deterministic QNs like `__route__METHOD__canonicalized_path`.
- Calls matching known HTTP/async library patterns produce `HTTP_CALLS` or `ASYNC_CALLS` edges targeted at these route nodes.
- Corresponding handler functions are linked via `HANDLES` edges, allowing construction of cross-service call graphs.

### Service Discovery Mermaid Diagram

```mermaid
flowchart TD
    Consumer["Service A (Consumer)"]
    Provider["Service B (Provider)"]

    subgraph Consumer
        A_Code["axios.get('/users/123')"] --> A_Edge["HTTP_CALLS\n(url_path='/users/123')"]
    end

    subgraph Provider
        B_Code["app.get('/users/:id', handler)"] --> B_Canon["cbm_route_canon_path\n('/users/{}')"]
        B_Canon --> B_Route["Route Node\n(__route__GET__/users/{})"]
        B_Route --> B_Handler["Function: handler\n(HANDLES edge)"]
    end

    A_Edge -.->|"Query Match\n(Canonical Path)"| B_Route
```

Sources: [src/pipeline/pass_route_nodes.c:1-58](), [internal/cbm/service_patterns.c:1-50]()

---

## 4. Cross-LSP Type-Aware Resolution

To boost precision beyond name resolution, Pass 3 integrates multiple language-specific LSP modules that perform type inference and cross-file resolution.

- The pass gathers per-file extraction state (`CBMDefinition`, `CBMImport`) and feeds it to registered LSP cross-file resolvers.
- Languages currently supported include Go, Python, TypeScript, PHP, Java, Kotlin, Rust, and C [src/pipeline/pass_lsp_cross.c:1-171]().
- These LSP resolvers produce `CBMResolvedCall` entries that map calls to qualified symbols with confidence.
- The LSP-based results either complement or override registry resolution for improved accuracy.

---

## 5. Implementation Data Flow

The following diagram illustrates the overall flow of call site resolution and edge emission during Pass 3 within the indexing pipeline:

```mermaid
flowchart TD
    AST["Tree-sitter AST"]
    Ext["cbm_extract_file\n-defined CBMCall structs"]
    CBMCall["CBMCall Struct\n(callee_name, enclosing_func_qn)"]
    Reg["cbm_registry_t\n(function registry)"]
    LSP["LSP-Style Type Inference\n(language-specific cross-file resolvers)"]
    ResQN["CBMResolvedCall\n(resolved QN with confidence)"]
    SvcMatch["Service Pattern Matching\n(internal/cbm/service_patterns)"]
    EdgeType{"Service Kind?"}
    HEdge["HTTP_CALLS Edge\nEmitted to graph buffer"]
    AEdge["ASYNC_CALLS Edge\nEmitted to graph buffer"]
    CEdge["CALLS Edge\nRegular call edge"]
    GBuf["cbm_gbuf_t\n(Graph Buffer)"]

    AST --> Ext --> CBMCall
    CBMCall --> LSP
    LSP -- "Hit" --> ResQN
    LSP -- "Miss" --> Reg
    Reg --> ResQN

    ResQN --> SvcMatch --> EdgeType
    EdgeType -- "HTTP" --> HEdge --> GBuf
    EdgeType -- "ASYNC" --> AEdge --> GBuf
    EdgeType -- "None" --> CEdge --> GBuf
```

### Description

- The AST extraction produces calls (`CBMCall`) with context.
- Calls are first attempted to be resolved with type-aware LSPs for highest precision.
- Missed calls fall back to the registry-based multi-strategy resolver.
- Resolved calls pass through a service pattern matcher that determines if they represent special HTTP/async service edges.
- Finally, edges of types `CALLS`, `HTTP_CALLS`, or `ASYNC_CALLS` are emitted into the graph buffer for persistence.

Sources: [src/pipeline/pass_calls.c:1-190](), [src/pipeline/registry.c:3-99](), [src/pipeline/pass_lsp_cross.c:1-171](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_parallel.c:1-159]()

---

## Key Functions and Components

### `cbm_registry_t`

- Holds exact (qualified name → label) and by-name (simple name → candidate QNs) indices for callables.
- Manages candidate lists capped at 256 entries per name to avoid resolution explosion.
- Implements scoring heuristics considering test/mock demotion, namespace proximity, and import reachability.
- Refer to [src/pipeline/registry.c:88-185]() for internal structure and resolution flow.

### `cbm_registry_resolve`

- Tries resolution strategies in order: import map, same module, unique name, suffix match.
- Returns a `CBMResolvedCall` that includes the resolved qualified name and confidence band.
- Utilizes cached import maps built per-file during call extraction.
- Refer to [src/pipeline/registry.c:50-170]().

### `build_import_map` (Pass Calls)

- Extracts the call site's local name to module map from cached extraction results or graph buffer import edges.
- Enables fast resolution of imported symbols via `import_map` strategy.
- Refer to [src/pipeline/pass_calls.c:90-190]().

### `cbm_route_canon_path`

- Normalizes HTTP route paths by canonicalizing parameter names to `{}` tokens.
- Supports multiple framework syntaxes uniformly to enable route node QN assignment.
- Refer to [src/pipeline/pipeline_internal.h:30-45]() for signature and details, and usage in pass_route_nodes.c.

### `pass_lsp_cross`

- Implements the cross-file type resolution pass that invokes language-specific LSP modules.
- Converts extracted definitions into LSP registrar inputs and merges resolved calls back.
- Supports languages such as Go, Python, TypeScript, PHP, Java, Kotlin, Rust.
- See [src/pipeline/pass_lsp_cross.c:1-171]() for implementation details.

### Service Pattern Matcher

- Matches resolved QNs to known HTTP/async service call patterns (e.g., REST clients, Kafka consumers).
- Assigns `cbm_svc_kind_t` values that influence the emitted edge type and confidence.
- See internal/cbm/service_patterns.c for pattern databases and matching logic.

---

## Summary

Pass 3 call resolution and type inference act as a critical semantic enrichment phase of the MCP indexing pipeline. By combining a multi-layered registry, language-aware LSP resolvers, package manifest mapping, and service pattern recognition, the system robustly maps call expressions to graph nodes. This supports accurate call graphs, cross-module navigation, and service relationship analysis.

The modular layering ensures extensibility for new languages, improved LSP integration, and more nuanced resolution strategies in the future.

---

# Appendix: Call Resolution Dataflow in Pass 3

```mermaid
flowchart TD
    Extract["Source File Extraction\n(CBMFileResult: defs, calls, imports)"]
    ImportMap["Build Import Map\n(local_name → qualified_name pairs)"]
    Registry["Function Registry\n(cbm_registry_t)"]
    CrossLSP["Cross-LSP Type-Aware Resolver\n(cbm_run_X_lsp_cross)"]
    CallSites["Calls to Resolve\n(from CBMFileResult calls array)"]
    ResolvedCalls["CBMResolvedCall List\n(resolved targets + confidence)"]
    ServiceMatch["Service Pattern Match\n(HTTP/Async libraries)"]
    EdgeEmit["Emit CALLS / HTTP_CALLS / ASYNC_CALLS edges"]
    GraphBuf["Graph Buffer (cbm_gbuf_t)"]

    Extract --> ImportMap
    Extract --> CallSites
    ImportMap --> Registry
    CallSites --> CrossLSP --> ResolvedCalls
    CallSites --> Registry
    Registry & ResolvedCalls --> ServiceMatch --> EdgeEmit --> GraphBuf
```

This diagram highlights the intertwined execution paths where extracted imports form maps that feed the registry, extracted calls are resolved via LSP or registry fallback, and service matches influence edge types emitted into the graph.

Sources: [src/pipeline/pass_calls.c:1-190](), [src/pipeline/registry.c:3-99](), [src/pipeline/pass_lsp_cross.c:1-171](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_pkgmap.c:1-182]()

---

# References

- `src/pipeline/registry.c` lines 1-185  
- `src/pipeline/pass_calls.c` lines 1-190  
- `src/pipeline/pass_lsp_cross.c` lines 1-171  
- `src/pipeline/pass_pkgmap.c` lines 1-182  
- `src/pipeline/pass_parallel.c` lines 1-159  
- `src/pipeline/pipeline_internal.h` lines 30-45  
- `src/pipeline/pass_route_nodes.c` lines 1-58  
- `internal/cbm/service_patterns.c` lines 1-50  

Sources: [src/pipeline/registry.c:1-185](), [src/pipeline/pass_calls.c:1-190](), [src/pipeline/pass_lsp_cross.c:1-171](), [src/pipeline/pass_pkgmap.c:1-182](), [src/pipeline/pass_parallel.c:1-159](), [src/pipeline/pipeline_internal.h:30-45](), [src/pipeline/pass_route_nodes.c:1-58](), [internal/cbm/service_patterns.c:1-50]()

---

