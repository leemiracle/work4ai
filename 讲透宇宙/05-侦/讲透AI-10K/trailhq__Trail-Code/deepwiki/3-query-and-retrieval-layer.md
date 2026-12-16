<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 3 Query and Retrieval Layer · fetched 2026-11-19 -->

# Query and Retrieval Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ask/ask.ts](src/ask/ask.ts)
- [src/ask/fuse.ts](src/ask/fuse.ts)
- [src/context/node-file.ts](src/context/node-file.ts)
- [src/graph/cards.ts](src/graph/cards.ts)
- [test/ask-fusion.test.ts](test/ask-fusion.test.ts)
- [test/ask-scope-comparability.test.ts](test/ask-scope-comparability.test.ts)
- [test/ask.test.ts](test/ask.test.ts)
- [test/context.test.ts](test/context.test.ts)
- [test/covers.test.ts](test/covers.test.ts)

</details>



The query and retrieval layer acts as the active intelligence interface of `graft`, converting plain-language developer queries into lean, ranked context packs (`[src/ask/ask.ts:1-15]()`). Rather than relying on heavy LLM inference or whole-file context dumps for retrieval, this subsystem combines deterministic structural graph traversals (`[src/graph/traverse.ts]`), corpus-wide lexical scoring (BM25/IDF), and cross-scope fusion (`[src/ask/fuse.ts:1-42]()`) to output precise code spans and pointers.

```mermaid
graph TD
  Query["NaturalLanguageQuery: \"find token store and auth callers\""] --> Router["askRoute: src/ask/ask.ts"]
  
  subgraph NaturalLanguageSpace
    Router -->|IntentDetection| Struct["StructuralIntent: resolveSymbol"]
    Router -->|TermOverlap| Lex["LexicalRank: ask-index.json"]
  end

  subgraph CodeEntitySpace
    Struct -->|WalksEdges| Graph["WiringGraph: graft/.graph/wiring.json"]
    Lex -->|ScoresCorpus| Sidecar["IndexFile: src/ask/index-file.ts"]
    Graph --> Result["AskHit: auth.ts:L12-L25"]
    Sidecar --> Result
  end

  Result --> Pack["ContextPack: formatAsk()"]

  Sources: src/ask/ask.ts:1-15, src/ask/fuse.ts:1-42, src/graph/traverse.ts
```

---

## 3.1. ask: Structural and Lexical Ranking

When a user runs `graft ask "<task>"`, the engine evaluates the query's intent. If the query exhibits structural intent (e.g., asking for callers, imports, or dependencies of a specific symbol), the retriever bypasses keyword search entirely and walks the directed edges of the wiring graph using `resolveSymbol` (`[src/ask/ask.ts:1-15]()`). 

For all other queries, it performs lexical ranking over concept nodes and wiring symbols using a build-time term/IDF sidecar. Results undergo deterministic post-processing, including test-file de-ranking (`[test/ask.test.ts:17-22]()`) and strong-match coverage metrics (`[src/ask/ask.ts:133-141]()`), before being formatted into Markdown context packs (`[src/ask/ask.ts:1-15]`).

For detailed mechanisms, scoring formulas, and test de-ranking logic, see [ask: Structural and Lexical Ranking](#3.1).

*Sources:* `[src/ask/ask.ts:1-148]`, `[test/ask.test.ts:17-38]`

---

## 3.2. Scope Fusion and Graph Rank

Monorepos introduce scoring distortion because larger sub-projects naturally dominate corpus-wide statistics. The query layer resolves this via `fuseScopes` (`[src/ask/fuse.ts:127-137]()`), which partitions documents by their scope prefix, ranks them independently against shared repo-wide IDF statistics, and normalizes scores against a global denominator (`[src/ask/fuse.ts:1-42]()`).

Reciprocal Rank Fusion (RRF) combines these partition rankings while strict participation ratios filter out weak, incidental body-token collisions into an `alsoMatched` metadata bucket (`[src/ask/fuse.ts:71-86]()`). Personalized PageRank graph ranking further weights nodes based on local connectivity and relational proximity (`[src/ask/ask.ts:45-48]()`).

For information on monorepo scope comparability, participation thresholds, and personalized PageRank algorithms, see [Scope Fusion and Graph Rank](#3.2).

*Sources:* `[src/ask/fuse.ts:1-137]`, `[src/ask/ask.ts:45-54]`

---

## 3.3. Ask Index Sidecar and Grep Search

To maintain sub-millisecond retrieval speeds without a heavy runtime database, `graft` compiles a token and IDF sidecar file (`ask-index.json`) during graph builds (`[src/ask/index-file.ts]`). This sidecar stores inverted token indexes, document lengths, and frequency stats.

Alongside the sidecar, the `src/search` module provides symbol-grouped regular expression searches. This allows agents to execute precise pattern lookups across indexed codebases, scoping regex execution strictly to relevant candidate symbol boundaries rather than blindly scanning raw disk files.

For details on the sidecar schema, tokenization rules, and regex search internals, see [Ask Index Sidecar and Grep Search](#3.3).

*Sources:* `[src/ask/index-file.ts]`, `[src/ask/ask.ts:50]`

---

## 3.4. Markdown Context Cards and Savings

The passive retrieval channel projects machine-owned graph nodes into readable Markdown files under `graft/` (`[src/context/node-file.ts:1-23]()`, `[src/graph/cards.ts:1-16]()`). Each source file receives a corresponding "wiring card" containing its symbols, line spans (`L<start>-L<end>`), and one-line summaries.

Because agents can read these compact cards (`~150` tokens) instead of opening entire source files, `graft` tracks cumulative token-savings and price accounting (`[src/context/node-file.ts:1-23]()`, `[src/ask/ask.ts:125-127]()`). The `manifest.json` tracker verifies tree freshness and detects structural drift in `O(files)` time without invoking LLMs (`[src/context/node-file.ts:63-74]()`).

```mermaid
graph TD
  SourceCode["SourceFiles: src/ai/providers.ts"] --> GraftBuild["graft build"]
  
  subgraph CodeEntitySpace
    GraftBuild --> WiringJson["graft/.graph/wiring.json"]
    GraftBuild --> CardMd["MarkdownCard: graft/src/ai/providers.md"]
    GraftBuild --> Manifest["Manifest: graft/manifest.json"]
  end

  CardMd --> AgentRead["Agent Ref: Read ~150 tokens instead of whole file"]
  Manifest --> CheckDrift["graft check: O(files) drift detection"]

  Sources: src/context/node-file.ts:1-74, src/graph/cards.ts:1-16
```

For card generation rules, `INDEX.md` layouts, and token-savings accounting models, see [Markdown Context Cards and Savings](#3.4).

*Sources:* `[src/context/node-file.ts:1-74]`, `[src/graph/cards.ts:1-42]`

---

