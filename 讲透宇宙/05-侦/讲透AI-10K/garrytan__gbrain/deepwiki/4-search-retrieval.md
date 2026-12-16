<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 4 Search & Retrieval · fetched 2026-11-19 -->

# Search & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/RETRIEVAL.md](docs/architecture/RETRIEVAL.md)
- [docs/architecture/key-files/entity-recall.md](docs/architecture/key-files/entity-recall.md)
- [docs/guides/entity-recall.md](docs/guides/entity-recall.md)
- [src/core/by-mention.ts](src/core/by-mention.ts)
- [src/core/search/explain-formatter.ts](src/core/search/explain-formatter.ts)
- [src/core/search/explain-target.ts](src/core/search/explain-target.ts)
- [src/core/search/hybrid.ts](src/core/search/hybrid.ts)
- [src/core/search/hybrid/arms.ts](src/core/search/hybrid/arms.ts)
- [src/core/search/hybrid/keyword-only.ts](src/core/search/hybrid/keyword-only.ts)
- [src/core/search/hybrid/rank.ts](src/core/search/hybrid/rank.ts)
- [src/core/search/hybrid/request.ts](src/core/search/hybrid/request.ts)
- [src/core/search/mode.ts](src/core/search/mode.ts)
- [src/core/search/modes-report.ts](src/core/search/modes-report.ts)
- [src/core/search/read-enrichment.ts](src/core/search/read-enrichment.ts)
- [src/core/search/relational-recall.ts](src/core/search/relational-recall.ts)
- [src/core/search/saved-facts-match.ts](src/core/search/saved-facts-match.ts)
- [test/by-mention-hangul.test.ts](test/by-mention-hangul.test.ts)
- [test/by-mention.test.ts](test/by-mention.test.ts)
- [test/cross-modal-phase1.test.ts](test/cross-modal-phase1.test.ts)
- [test/extract-by-mention-rebuild.test.ts](test/extract-by-mention-rebuild.test.ts)
- [test/fts-language-cache-isolation.serial.test.ts](test/fts-language-cache-isolation.serial.test.ts)
- [test/mentions-pass.test.ts](test/mentions-pass.test.ts)
- [test/query-cache-knobs-hash.serial.test.ts](test/query-cache-knobs-hash.serial.test.ts)
- [test/read-aliases-title-scope.test.ts](test/read-aliases-title-scope.test.ts)
- [test/search-alias-resolved-boost.test.ts](test/search-alias-resolved-boost.test.ts)
- [test/search-mode.test.ts](test/search-mode.test.ts)
- [test/search-response-meta-concurrency.test.ts](test/search-response-meta-concurrency.test.ts)
- [test/search-saved-facts-match.test.ts](test/search-saved-facts-match.test.ts)
- [test/search/arm-confidence.test.ts](test/search/arm-confidence.test.ts)
- [test/search/explain.test.ts](test/search/explain.test.ts)
- [test/search/knobs-hash-reranker.test.ts](test/search/knobs-hash-reranker.test.ts)
- [test/search/saved-facts-probe.test.ts](test/search/saved-facts-probe.test.ts)

</details>



GBrain implements a multi-layered retrieval architecture designed to bridge the gap between high-level natural language queries and the underlying structured data and unstructured text chunks. The system combines traditional keyword matching, modern vector embeddings, hybrid query expansion, and graph-based relational traversal to provide comprehensive and contextually relevant results to AI agents and users.

The retrieval engine is primarily managed within the `src/core/search/` directory, coordinating between the `BrainEngine` [src/core/engine.ts]() implementations (such as `PostgresEngine` or `PGLiteEngine`) and external embedding services. The design ensures integration of keyword and vector searches alongside source-aware ranking and multi-stage post-processing.

Sources: [src/core/search/hybrid.ts:12-22](), [src/core/search/hybrid/arms.ts:12-13]()

---

## Retrieval Architecture Overview

GBrain’s search pipeline operates as a coordinated multi-arm process that executes parallel keyword and vector retrievals, fuses the ranked candidates using Reciprocal Rank Fusion (RRF), applies normalization and metadata boosts, then runs reranking and deduplication stages before presenting final results.

**Search Modes**—packaged as `conservative`, `balanced`, and `tokenmax` profiles—bundle configuration knobs controlling token budgets, query expansion, and reranker usage [src/core/search/mode.ts:80-86]().

**Key retrieval layers include:**

- **Keyword Search:** Full-text search with source-level ranking biases via `engine.searchKeyword()` [src/core/search/hybrid/arms.ts:81]() and related modules.
- **Vector Search:** Semantic search across vector-embedded chunks guarded by source and detail filters via `engine.searchVector()` [src/core/search/hybrid.ts:543-543]().
- **Hybrid Fusion with RRF:** Combining multiple recall arms (keyword, vector, expansions) into a single ranked list using reciprocal rank fusion via `accumulateRrf()` [src/core/search/hybrid.ts:31-31]() and `fuseArms()` [src/core/search/hybrid.ts:553-553]().
- **Post-Fusion Boosts and Reranking:** Applying detailed boosts such as alias resolution, backlinks, metadata gates, and cosine re-scoring to improve relevance.
- **Deduplication Pipeline:** Removing redundant or overlapping chunks via `dedupResults()` [src/core/search/hybrid.ts:30-30]() to maintain answer diversity and precision.
- **Graph Traversal:** Using typed relational links in the knowledge graph for structural and context-aware retrieval.
- **Think & Synthesis Integration:** Downstream multi-hop synthesis over fused retrieval results to generate calibrated answers.

Sources: [src/core/search/hybrid.ts:1-10](), [src/core/search/mode.ts:80-86](), [src/core/search/hybrid/arms.ts:81](), [src/core/search/hybrid.ts:543-553]()

### Diagram: Hybrid Search Pipeline Execution Flow

```mermaid
graph TD
    UQ["UserQuery"] --> Cache["SemanticQueryCache"]
    Cache -- "Miss" --> QueryIntent["classifyQueryWithBrainPatterns()"]
    QueryIntent --> HybridRequest["resolveHybridRequest()"]
    HybridRequest --> LexicalArms["runLexicalArms()"]
    HybridRequest --> VectorArms["startVectorSide()"]
    LexicalArms --> KWSearch["engine.searchKeyword()"]
    LexicalArms --> TitleSearch["engine.searchTitles()"]
    VectorArms --> VecSearch["engine.searchVector()"]
    KWSearch & TitleSearch & VecSearch --> Fusion["fuseArms()"]
    Fusion --> PostFusion["buildPostFusionOpts()"]
    PostFusion --> Rerank["rerankAndPin()"]
    Rerank --> Dedup["dedupResults()"]
    Dedup --> Pages["pages table"]
    Dedup --> Chunks["content_chunks table"]
    Dedup --> Alias["slug_aliases table"]
    Dedup --> Links["links table"]
```

This diagram maps natural language queries to concrete function symbols and storage tables within `src/core/search/hybrid.ts`, `src/core/search/hybrid/arms.ts`, and `src/core/search/hybrid/request.ts`.

Sources: [src/core/search/hybrid.ts:1-10](), [src/core/search/mode.ts:80-86](), [src/core/search/hybrid/arms.ts:48-111](), [src/core/search/hybrid/request.ts:107-111]()

---

## Hybrid Search & RRF Fusion

The core search method is `hybridSearch` [src/core/search/hybrid.ts:1546]() which runs keyword and vector searches in parallel, merges the candidate lists with Reciprocal Rank Fusion (RRF) [src/core/search/hybrid.ts:2-61](), and applies normalization and domain-specific boosts. RRF score is computed across parallel arms with configurable weighting constants, followed by metadata boosts like alias resolution, backlink counts, title-phrase exact matches, and source ranking factors. The `PRE_FUSION_POOL_FLOOR` [src/core/search/hybrid.ts:67-67]() ensures a minimum number of candidates from each arm before fusion.

For comprehensive details on parallel vector and keyword fetching, query expansion, intent classification, search modes, knobs hash cache invalidation, reranking gates, and telemetry, see the [Hybrid Search & RRF Fusion](#4.1) page.

Sources: [src/core/search/hybrid.ts:2-61](), [src/core/search/hybrid.ts:67-67](), [src/core/search/hybrid.ts:1546]()

---

## 4-Layer Deduplication & Evidence Delivery

Post-search, the `dedupResults` system [src/core/search/hybrid.ts:30-30]() applies four distinct filters to reduce noise and redundancy: selecting the best chunk per page, executing Jaccard similarity filtering across text segments, applying page type diversity caps, and enforcing strict maximum chunk limits per page. This process ensures that the delivered evidence is diverse and relevant.

For implementation details, see the [4-Layer Deduplication & Evidence Delivery](#4.2) page.

Sources: [src/core/search/hybrid.ts:30-30]()

---

## Graph Traversal & Relational Links

GBrain treats the knowledge base as a typed property graph, with relationships stored in the `links` table. The system supports adding, removing, and querying typed links and backlinks, executing recursive graph traversal queries via Common Table Expressions (CTEs) in `readRelationalFanout()` [src/core/search/read-enrichment.ts:19-86]() and `readChainHop()` [src/core/search/read-enrichment.ts:117-117](), structural retrieval using `code_edges`, and WhoKnows expertise routing. The `relationalRecall` arm [src/core/search/relational-recall.ts:1-25]() injects graph-derived candidates into the RRF fusion.

See full details at [Graph Traversal & Relational Links](#4.3).

Sources: [src/core/search/read-enrichment.ts:19-86](), [src/core/search/read-enrichment.ts:117-117](), [src/core/search/relational-recall.ts:1-25]()

---

## Think & Synthesis Pipeline

Beyond retrieval, GBrain integrates a multi-hop synthesis pipeline accessible via `gbrain think`. It orchestrates gathering context chunks, ranking and reranking within token budgets, source-scope isolation, calibration-aware answers, and brainstorm orchestration. This pipeline leverages the retrieved information to generate comprehensive and coherent responses.

Refer to [Think & Synthesis Pipeline](#4.4) for deep insight.

Sources: [src/core/search/hybrid.ts:1-10]()

---

### Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    NLQuery["Natural Language Query"] --> ClassifyIntent["classifyQueryWithBrainPatterns()"]
    ClassifyIntent --> ResolveRequest["resolveHybridRequest()"]
    ResolveRequest --> RelationalArm["buildRelationalArm()"]
    RelationalArm --> ParseRelationalQuery["parseRelationalQuery()"]
    ParseRelationalQuery --> ResolveSeed["resolveEntitySlugWithSource()"]
    ResolveSeed --> ScopeSources["scopeSources()"]
    ScopeSources --> ReadFanout["readRelationalFanout()"]
    ReadFanout --> PagesTable["pages table"]
    ReadFanout --> LinksTable["links table"]
    ReadFanout --> ContentChunksTable["content_chunks table"]
    ReadFanout --> RelationalCandidates["Relational SearchResults"]
```

This diagram illustrates how a natural language query is processed to identify relational intent and then translated into graph traversal operations to retrieve relevant code entities.

Sources: [src/core/search/query-intent.ts](), [src/core/search/hybrid/request.ts:107-111](), [src/core/search/relational-recall.ts:1-25](), [src/core/search/relational-intent.ts](), [src/core/search/read-enrichment.ts:19-86](), [src/core/search/relational-recall.ts:140-152]()

---

## Belief Ledger & Memory History

The belief ledger provides a point-in-time view of pages and facts, recording their state and history. It tracks subjects, coverage reports, and manages link validity windows. This system is crucial for understanding the evolution of knowledge within GBrain and for supporting features like `search.saved_facts_supersede` [src/core/search/saved-facts-match.ts:32-32](), which prioritizes newer, corrective facts over older ones in search results.

For more details, see [Belief Ledger & Memory History](#4.5).

Sources: [src/core/search/saved-facts-match.ts:32-32](), [test/search-saved-facts-match.test.ts:9-14]()

---

## Performance, Caching & Telemetry

To optimize latency and costs, GBrain uses a **Semantic Query Cache** storing embedding results keyed by a `knobsHash` [src/core/search/mode.ts:15-24]() that encodes all relevant search mode parameters, embedding dimensions, and reranker settings. The `KNOBS_HASH_VERSION` [src/core/search/mode.ts:18-24]() ensures any configuration change invalidates cached results, preventing stale data risks or data mixing across modes [test/query-cache-knobs-hash.serial.test.ts](). Search telemetry is collected asynchronously in memory buckets per-process via background work drainers and telemetry recorders [src/core/search/hybrid.ts:27-27]().

Sources: [src/core/search/mode.ts:15-24](), [src/core/search/hybrid.ts:27-27](), [test/query-cache-knobs-hash.serial.test.ts]()

---

## Summary: Parent-Child Page Navigation

- **[Hybrid Search & RRF Fusion](#4.1)** — Deep dive into `hybridSearch` internals, query expansion, RRF fusion logic, search modes, and reranking.
- **[4-Layer Deduplication & Evidence Delivery](#4.2)** — Detailed explanation of deduplication stages maximizing result diversity and precision, and how evidence is presented.
- **[Graph Traversal & Relational Links](#4.3)** — Typed link system, backlinks, recursion via CTEs, and code-edge structural retrieval.
- **[Think & Synthesis Pipeline](#4.4)** — Multi-hop reasoning for answer synthesis, source isolation, and calibrated output control.
- **[Belief Ledger & Memory History](#4.5)** — The belief ledger (append, state, history, subjects, coverage reports, purge/review), link validity windows, and how beliefs provide point-in-time views of pages and facts.

Sources: [docs/architecture/RETRIEVAL.md:1-5]()

---

