<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 4 Knowledge Graph · fetched 2026-11-13 -->

# Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/render-settings/route.ts](app/api/graph/render-settings/route.ts)
- [components/graph-canvas.ts](components/graph-canvas.ts)
- [components/graph-view.tsx](components/graph-view.tsx)
- [config.ts](config.ts)
- [src/agent/subagents/extraction.ts](src/agent/subagents/extraction.ts)
- [src/core/contracts/graph.ts](src/core/contracts/graph.ts)
- [src/core/graph.ts](src/core/graph.ts)
- [src/core/ports.ts](src/core/ports.ts)
- [src/core/render-settings.ts](src/core/render-settings.ts)
- [src/store/graph.ts](src/store/graph.ts)
- [tests/extraction.test.ts](tests/extraction.test.ts)
- [tests/graph-canvas.test.ts](tests/graph-canvas.test.ts)
- [tests/graph-rename-labels.test.ts](tests/graph-rename-labels.test.ts)
- [tests/graph.test.ts](tests/graph.test.ts)
- [tests/render-settings.test.ts](tests/render-settings.test.ts)

</details>



The Knowledge Graph subsystem serves as LearnHarness's global world model `[components/graph-view.tsx:3-4]()`. It extracts pure logical reasoning chains from teaching sessions and imported personal notes, persists them via append-only JSONL ledgers, derives untyped graph topologies dynamically, and projects them onto interactive visual surfaces `[src/agent/subagents/extraction.ts:35-79](), [src/core/contracts/graph.ts:1-18]()`. By decoupling core logical propositions from transient chat mechanics (such as quiz interactions or pedagogical state), the graph functions as a unified, cross-session repository of student and curriculum knowledge `[src/core/contracts/graph.ts:4-10]()`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SessionProse[""Teacher Prose & Session Transcripts""]
        RawNotes[""Personal Notes Files""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Extractor[""runExtraction() in src/agent/subagents/extraction.ts""]
        Auditor[""auditFindings() via graph tools""]
        Merger[""mergeFindings() in src/core/graph.ts""]
        Store[""graphStore in src/store/graph.ts""]
    end

    SessionProse --> Extractor
    RawNotes --> Extractor
    Extractor -->|SessionFindings| Auditor
    Auditor -->|AuditVerdicts| Merger
    Merger -->|GraphChain & GraphNode| Store
```
Sources: `[src/agent/subagents/extraction.ts:35-84](), [src/core/graph.ts:1-38](), [src/store/graph.ts:1-33]()`

---

## 4.1 Extraction Pipeline

The extraction pipeline is the sole graph writer in the system, operating asynchronously through a three-stage sequence: the LLM-driven extractor, the LLM-driven auditor, and the deterministic `mergeFindings()` function `[src/agent/subagents/extraction.ts:35-76]()`. The extractor consumes session teacher prose or imported note stretches digest-aware, emitting new core propositions and reasoning chains `[src/agent/subagents/extraction.ts:43-61]()`. The auditor explores existing graph nodes using tools to resolve proposition identities via `linkTo` actions, avoiding string matching `[src/agent/subagents/extraction.ts:62-71]()`. Finally, the merger applies these findings deterministically to the storage ledgers `[src/agent/subagents/extraction.ts:72-76]()`.

For full details on extractor prompts, digest-aware state, coverage tracking, and notes import mechanics, see [Extraction Pipeline](#4.1).

Sources: `[src/agent/subagents/extraction.ts:35-105](), [src/core/graph.ts:1-50]()`

---

## 4.2 Graph Core & Storage

Graph storage relies on append-only JSONL ledgers backed by the `GraphStore` port and implemented via `graphStore` in `[src/store/graph.ts:1-33]()`. The core data contracts define `GraphNode` (representing unique self-contained propositions with message-granular provenance) and `GraphChain` (representing arguments where premises jointly imply a conclusion) `[src/core/contracts/graph.ts:34-54](), [src/core/contracts/graph.ts:126-147]()`. 

Chains serve as the stored truth; edges and implication nodes are derived dynamically on read via `getGraph()` rather than persisted directly `[src/core/contracts/graph.ts:23-32](), [src/store/graph.ts:17-21]()`.

For details on schema validation, snapshot derivation, chain simplification passes, and atomic record deletion, see [Graph Core & Storage](#4.2).

Sources: `[src/core/contracts/graph.ts:23-72](), [src/store/graph.ts:1-48](), [src/core/ports.ts:76-129]()`

```mermaid
graph TD
    subgraph Ledger_Storage ["Ledger Storage (Code Space)"]
        NodesFile[""nodes.jsonl (LEDGER_FILES.nodes)""]
        ChainsFile[""chains.jsonl (LEDGER_FILES.chains)""]
        CoverageFile[""coverage.jsonl (LEDGER_FILES.coverage)""]
        CheckpointsFile[""sessions.jsonl (LEDGER_FILES.sessions)""]
    end

    subgraph Core_Derivation ["Core Derivation Logic"]
        GetGraph[""getGraph() in src/core/graph.ts""]
        DeriveView[""deriveView() / graphSnapshot()""]
    end

    NodesFile --> GetGraph
    ChainsFile --> GetGraph
    CoverageFile --> GetGraph
    CheckpointsFile --> GetGraph
    GetGraph --> DeriveView
```
Sources: `[config.ts:62-70](), [src/core/graph.ts:1-50](), [src/store/graph.ts:1-16]()`

---

## 4.3 Layout, Clusters & Positions

Spatial visualization of the graph relies on resting coordinate calculations stored in `positions.json` and governed by incremental layout passes `[config.ts:78-81](), [src/core/ports.ts:108-113]()`. Community detection and cluster partitioning group related propositions into semantic neighborhoods, while settlement scripts balance repulsion and spring forces to keep visual layouts stable across extractions `[src/core/graph.ts:60-70]()`.

For details on `d3-force` integration, settle passes, session clustering algorithms, and replay utilities, see [Layout, Clusters & Positions](#4.3).

Sources: `[config.ts:78-81](), [src/core/graph.ts:60-70](), [src/core/ports.ts:108-113]()`

---

## 4.4 Graph Visualization

The UI projects graph state using dedicated canvas rendering components (`GraphCanvasRenderer` in `[components/graph-canvas.ts:4-32]()`) and reactive view controllers (`GraphView` in `[components/graph-view.tsx:4-31]()`). Users configure visibility, zoom, and filtering options through the client UI, which persists rendering preferences in `render-settings.json` via `sanitizeRenderSettings()` `[config.ts:85-87](), [src/core/render-settings.ts:79-113]()`.

For details on the `GraphView` container, `GraphCanvasRenderer`, chrome overlays, and settings persistence, see [Graph Visualization](#4.4).

Sources: `[config.ts:85-87](), [components/graph-canvas.ts:4-52](), [src/core/render-settings.ts:79-113]()`

---

## 4.5 Chain Table & Graph Editing

Operators and learners can inspect raw argument structures via the chain table overlay or perform corrective maintenance using node deletion dialogs and notes import interfaces `[src/core/ports.ts:115-129]()`. Furthermore, live sessions utilize graph context seeding to retrieve relevant background propositions during active teaching turns.

For details on the table overlay, deletion choreography, and context injection, see [Chain Table & Graph Editing](#4.5).

Sources: `[src/core/ports.ts:115-129]()`

---

