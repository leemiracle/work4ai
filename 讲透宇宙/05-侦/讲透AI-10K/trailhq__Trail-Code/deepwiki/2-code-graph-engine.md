<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 2 Code Graph Engine · fetched 2026-11-19 -->

# Code Graph Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/build.ts](src/graph/build.ts)
- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/scopes.ts](src/graph/scopes.ts)
- [src/graph/source-files.ts](src/graph/source-files.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)
- [test/graph-scopes.test.ts](test/graph-scopes.test.ts)

</details>



The Code Graph Engine is the Tier-1 deterministic extraction and resolution pipeline that parses source files, builds AST representations, resolves cross-file references, and produces the wiring graph (`.context/graph.json`). Operating entirely locally without LLM dependencies, it establishes the fundamental structural context used by queries, agents, and navigation tools.

```mermaid
graph TD
    subcode["Source Code Space"]
    SourceFiles["source-files.ts"] --> ExtractFile["extract.ts"]
    ExtractFile --> RawEdges["RawEdge Intents"]
    RawEdges --> ResolveEdges["resolve.ts"]
    ResolveEdges --> WiringGraph["graph.json"]
    
    style SourceFiles fill:none,stroke:#000,stroke-width:1px
    style ExtractFile fill:none,stroke:#000,stroke-width:1px
    style ResolveEdges fill:none,stroke:#000,stroke-width:1px
    style WiringGraph fill:none,stroke:#000,stroke-width:1px
```

*Diagram 1: High-level architectural dataflow from file ingestion to the persisted wiring graph.*

Sources: `[src/graph/build.ts:1-15]()`, `[src/graph/extract.ts:1-8]()`, `[src/graph/resolve.ts:1-14]()`

---

## 2.1 Build Pipeline and Scope Discovery

The build pipeline orchestrates file walking, dependency discovery, extraction caching, and graph assembly. Managed by `buildGraph` in `[src/graph/build.ts:72-102]()`, it starts by discovering source files through `[src/ingest/fs.ts:1-12]()` and `[src/graph/source-files.ts:64-85]()`. Monorepo scopes are detected via project markers (`package.json`, `go.mod`, `Cargo.toml`, etc.) implemented in `[src/graph/scopes.ts:1-33]`, applying depth guards and nesting collapses to partition ranking boundaries.

For detailed documentation on orchestration, file walking, monorepo scope discovery, graph-only builds, and sidecar output, see [Build Pipeline and Scope Discovery](#2.1).

Sources: `[src/graph/build.ts:72-102]()`, `[src/graph/scopes.ts:1-33]`, `[src/graph/source-files.ts:64-85]()`

---

## 2.2 Language Extraction Tiers

Language support is structured into tiers: depth-tier hand-written extractors for core languages (TypeScript, Python, Go, Java, Kotlin, Swift, PHP, R), breadth-tier WASM grammars using `tags.scm` queries for long-tail languages, and container extractors. Supported extensions and grammar mappings are defined in `[src/graph/extract.ts:40-60]()`.

```mermaid
graph TD
    File["SourceFile"] --> DepthTier["Depth-Tier Hand-Written Parsers"]
    File --> BreadthTier["Breadth-Tier WASM tags.scm"]
    File --> ContainerTier["Container Tier"]
    DepthTier --> NodeEmit["NodeV1 & RawEdge Emission"]
    BreadthTier --> NodeEmit
    ContainerTier --> NodeEmit

    style File fill:none,stroke:#000,stroke-width:1px
    style DepthTier fill:none,stroke:#000,stroke-width:1px
    style BreadthTier fill:none,stroke:#000,stroke-width:1px
    style ContainerTier fill:none,stroke:#000,stroke-width:1px
    style NodeEmit fill:none,stroke:#000,stroke-width:1px
```

*Diagram 2: Language ingestion tiers routing diverse codebases into uniform AST definitions.*

Sources: `[src/graph/extract.ts:40-60]()`, `[src/graph/source-files.ts:18-22]()`

For detailed information, see [Language Extraction Tiers](#2.2).

### 2.2.1 Extraction Internals (extractFile)

Extraction relies on chunked `tree-sitter` parsing (`[src/graph/extract.ts:9-21]()`) to produce `NodeV1` definitions and `RawEdge` intents. Local bindings are gathered via `[src/graph/bindings.ts:1-20]()` to track scope-local variables, receiver variables (`goReceiverVarOf`), and resolved receiver types (`resolveRecvType`). Per-language description handlers capture signatures, export flags, and whitespace-normalized searchable bodies.

Sources: `[src/graph/extract.ts:9-21]`, `[src/graph/bindings.ts:1-20]()`

### 2.2.2 Edge Resolution (resolveEdges)

Unresolved `RawEdge` intents are processed by `resolveEdges` in `[src/graph/resolve.ts:101-114]()`. Name indexes, language family boundaries (`FAMILIES` defined in `[src/graph/resolve.ts:55-62]()`), owner-qualified method indexes, heritage walking (extends/implements), and language-specific import resolvers convert raw symbol references into concrete `EdgeV1` structures with provenance confidence levels (`extracted`, `inferred`, `lsp_resolved`, `lsp_dispatch`).

Sources: `[src/graph/resolve.ts:55-114]()`, `[src/graph/types.ts:34-40]()`

---

## 2.3 Freshness, Caching and Incremental Refresh

To minimize rebuild latency, the engine implements fingerprinting (`[src/graph/fingerprint.ts]`) and an extraction cache (`[src/graph/extract-cache.ts]`). Files whose size and modification timestamps remain unchanged replay their cached AST parse results, ensuring incremental builds perform efficiently. State checking paths, graph loading/writing (`[src/graph/write.ts]`, `[src/graph/load.ts]`), worktree seeding (`[src/graph/seed.ts]`), and graph invariants guarantee consistency.

For details on caching mechanisms, freshness probes, and invariant checks, see [Freshness, Caching and Incremental Refresh](#2.3).

Sources: `[src/graph/build.ts:16-34]()`, `[src/graph/extract-cache.ts]`

---

## 2.4 Graph Traversal, Map and Blast Radius

The graph traversal layer (`[src/graph/traverse.ts]`) powers dependency calculations, incoming/outgoing caller lookups, and blast radius computations (`traverse-cli`). It computes token-budgeted repository maps (`[src/graph/map.ts]`), renders blast radiuses, and aggregates structural evidence and code owners.

For details on traversal algorithms, token budgeting, and blast radius rendering, see [Graph Traversal, Map and Blast Radius](#2.4).

Sources: `[src/graph/map.ts]`, `[test/graph-resolve-typed.test.ts:111-134]()`

---

