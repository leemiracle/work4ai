<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 6 Scoring, Reporting & Static Site · fetched 2026-11-16 -->

# Scoring, Reporting & Static Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decbench/rendering/aggregate.py](decbench/rendering/aggregate.py)
- [decbench/rendering/assets/app.js](decbench/rendering/assets/app.js)
- [docs/site.md](docs/site.md)
- [tests/test_aggregate.py](tests/test_aggregate.py)

</details>



## Purpose and Scope
This section covers how raw evaluation metrics and per-function telemetry are transformed into build-time aggregates, interactive HTML reports, and the published GitHub Pages scoreboard site. Decbench shifts computational overhead from client-side execution to build-time precomputation using `decbench/rendering/aggregate.py`, ensuring fast browser performance and compliance with static hosting constraints `[docs/site.md:1-119]()`.

For deep technical details, refer to the child pages:
- [Aggregation & Scoreboard Models](#6.1)
- [Site Data Contracts](#6.2)
- [Frontend Application](#6.3)
- [Content, Templates & Page Generation](#6.4)
- [Snapshots](#6.5)

---

## Architecture & Rendering Pipeline
The reporting module located under `decbench/rendering/` processes content sources, calculates scoreboards, and builds either a single self-contained HTML report or a split GitHub Pages artifact tree `[docs/site.md:3-55]`.

### Diagram: Rendering Pipeline Architecture
```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    ContentSources[""content/ TOML and Markdown Files""] -->|Loaded by| ContentPy[""decbench/rendering/content.py:load_content()""]
    FunctionRecords[""FunctionRecord Data Model""] -->|Aggregated by| AggregatePy[""decbench/rendering/aggregate.py:build_aggregates()""]
    ContentPy --> SitePy[""decbench/rendering/site.py:build_site()""]
    AggregatePy --> SitePy
    SitePy --> AggregatesJson[""site/data/aggregates.json""]
    SitePy --> HtmlShell[""decbench/rendering/html.py:build_page()""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class ContentSources,ContentPy,FunctionRecords,AggregatePy,SitePy,AggregatesJson,HtmlShell default;
```
Sources: `docs/site.md:1-72()`, `decbench/rendering/aggregate.py:1-53()`

---

## 6.1 Aggregation & Scoreboard Models
Raw evaluation outputs are structured into `Scoreboard` and `FunctionData` models inside `decbench/models/scoreboard.py` and `decbench/models/function_data.py`. The build-time aggregator (`decbench/rendering/aggregate.py`) computes all preset and normalize-failure combinations (`5 presets × 2 toggles = 10 combos`), enforcing shared denominators and strict fairness rules `[decbench/rendering/aggregate.py:1-28]()`. 

For details, see [Aggregation & Scoreboard Models](#6.1).

Sources: `decbench/rendering/aggregate.py:1-53()`, `docs/site.md:42-49()`

---

## 6.2 Site Data Contracts
The deployed frontend consumes static JSON contracts generated during the build phase. These include `aggregates.json` (precomputed combos and registry metadata), `dataset.json`, `samples.json`, and snapshot indices `[docs/site.md:112-119]()`.

For details, see [Site Data Contracts](#6.2).

Sources: `docs/site.md:112-119()`

---

## 6.3 Frontend Application
The client-side single-page application is driven by `decbench/rendering/assets/app.js`, which handles routing, state management, lazy payload fetching, and syntax highlighting via built-in tokenizers `hlC`, `hlAsm`, and `applyStaticHighlights` `[decbench/rendering/assets/app.js:1-42]()`. The layout is styled with a strict terminal aesthetic defined in `app.css`.

### Diagram: Client-Side Data Flow & Highlighting
```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    
    BrowserFetch[""Browser fetch() request""] -->|Loads payload| AppJs[""decbench/rendering/assets/app.js:loadData()""]
    AppJs --> StateMachine[""DOM View State Switcher""]
    StateMachine -->|Highlights code panels| Highlighter[""decbench/rendering/assets/app.js:applyStaticHighlights()""]
    Highlighter --> CTokenizer[""decbench/rendering/assets/app.js:hlC()""]
    Highlighter --> AsmTokenizer[""decbench/rendering/assets/app.js:hlAsm()""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BrowserFetch,AppJs,StateMachine,Highlighter,CTokenizer,AsmTokenizer default;
```
Sources: `decbench/rendering/assets/app.js:1-42()`, `docs/site.md:34-41()`

For details, see [Frontend Application](#6.3).

Sources: `decbench/rendering/assets/app.js:1-42()`, `docs/site.md:34-41()`

---

## 6.4 Content, Templates & Page Generation
All prose, view definitions, decompiler registries, and metric descriptions reside as maintainable TOML and Markdown sources inside `decbench/rendering/content/` `[docs/site.md:15-33]()`. Generators `html.py` and `site.py` combine these assets with precomputed aggregates to output the final distribution via GitHub Actions workflows `[docs/site.md:3-7]`.

For details, see [Content, Templates & Page Generation](#6.4).

Sources: `docs/site.md:3-33()`

---

## 6.5 Snapshots
Historical snapshots of scoreboards and metadata files (`meta.json`) are maintained under `snapshots/` and `site/data/snapshots/` to track benchmark progression over time `[docs/site.md:70-71]()`. Ingestion utilities update history indices without altering historical score contracts.

For details, see [Snapshots](#6.5).

Sources: `docs/site.md:70-71()`

---

