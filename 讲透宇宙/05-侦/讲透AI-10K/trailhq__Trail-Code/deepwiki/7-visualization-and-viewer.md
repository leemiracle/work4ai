<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 7 Visualization and Viewer · fetched 2026-11-19 -->

# Visualization and Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blast/diff.ts](src/blast/diff.ts)
- [src/blast/viz.ts](src/blast/viz.ts)
- [src/viz/assemble.ts](src/viz/assemble.ts)
- [src/viz/export.ts](src/viz/export.ts)
- [test/blast-viz.test.ts](test/blast-viz.test.ts)
- [test/blast.test.ts](test/blast.test.ts)
- [test/viz-export.test.ts](test/viz-export.test.ts)
- [viewer/data.ts](viewer/data.ts)
- [viewer/detail.ts](viewer/detail.ts)
- [viewer/graph.ts](viewer/graph.ts)
- [viewer/main.ts](viewer/main.ts)
- [viewer/style.css](viewer/style.css)

</details>



## Purpose and Scope

The Visualization and Viewer layer provides an interactive, web-based graphical interface for exploring code wiring graphs, concept maps, and pull request blast radii. Built with a zero-server philosophy, graft's visualization engine can either stream live data from a local build or pack an entire interactive session into a single self-contained HTML file [src/viz/export.ts:1-16](). 

This is a parent page. For deep technical details, refer to the child pages:
- [Viewer Frontend](#7.1) — Covers client-side TypeScript modules (`viewer/main.ts`, `viewer/graph.ts`, `viewer/detail.ts`, `viewer/data.ts`), styles (`viewer/style.css`), and the build bundle pipeline.
- [Viz Assembly, Serve and Export](#7.2) — Covers graph serialization (`src/viz/assemble.ts`), standalone export packaging (`src/viz/export.ts`), and blast radius visual representations (`src/blast/viz.ts`).

Sources: `src/viz/export.ts:1-16`, `src/viz/assemble.ts:1-15`, `viewer/main.ts:1-9`

---

## Architecture Overview

The visualization workflow bridges conceptual documentation, deterministic code graph extractions [viewer/data.ts:133-172](), and git diff analysis [src/blast/viz.ts:1-20](). 

```mermaid
flowchart TD
  sub5 ["Natural Language Space"]
    A["Concept Markdown files (.md)"] --> B["assembleContextGraph() src/viz/assemble.ts"]
  sub6 ["Code Entity Space"]
    C["wiring.json / Code Graph"] --> D["loadCodeGraph() viewer/data.ts"]
    E["Git Diff / Blast Report"] --> F["blastVizGraph() src/blast/viz.ts"]
  B --> G["VizGraph Document"]
  D --> G
  F --> G
  G --> H["exportViz() src/viz/export.ts"]
  H --> I["Standalone index.html Artifact"]
  G --> J["Local Dev Server /SSE"]
  J --> K["GraphView d3-force viewer/graph.ts"]
  I --> K

  classDef default stroke:#000,fill:none;
```
*Diagram: Flow of graph assembly, transformation, and export combining natural language concept spaces with code entity graphs.*

Sources: `src/viz/assemble.ts:132-183`, `src/viz/export.ts:92-143`, `viewer/data.ts:133-172`, `src/blast/viz.ts:160-223`

---

## 7.1 Viewer Frontend

The client-side viewer is structured as modular TypeScript components located in the `viewer/` directory. It uses `d3-force` to render force-directed wiring diagrams and provides split-pane sidebars for node details, contributor metadata, and file diff evidence.

For detailed technical specifications regarding the DOM wiring, state management, tree outlines, and d3 physics simulation, see [Viewer Frontend](#7.1).

Sources: `viewer/main.ts:1-10`, `viewer/graph.ts:1-21`, `viewer/detail.ts:1-7`

---

## 7.2 Viz Assembly, Serve and Export

Server-side visualization utilities coordinate the ingestion of `.md` concept files, wiring inventories (`.graph/wiring.json`), and pull request diffs (`src/blast/diff.ts`), transforming them into a unified `VizGraph` contract consumed by the frontend [src/viz/assemble.ts:82-95](). 

```mermaid
flowchart TB
  sub1 ["Assembly & Export Pipeline"]
    AA["Context Dir (.md files)"] --> AB["assembleContextGraph() src/viz/assemble.ts"]
    AC[".graph/wiring.json"] --> AD["codeGraph() src/viz/export.ts"]
    AE["Blast Report"] --> AF["blastVizGraph() src/blast/viz.ts"]
    AB --> AG["VizGraph Payload"]
    AD --> AG
    AF --> AG
    AG --> AH["inlineJson() src/viz/export.ts"]
    AH --> AI["exportViz() src/viz/export.ts"]
    AI --> AJ["Self-Contained HTML Artifact"]
  end

  classDef default stroke:#000,fill:none;
```
*Diagram: Assembly and export mechanisms turning disparate graph stores into deployable single-file visualizations.*

For details on local server routes, SSE live-reload streams, and static HTML bundling guards, see [Viz Assembly, Serve and Export](#7.2).

Sources: `src/viz/assemble.ts:132-183`, `src/viz/export.ts:59-143`, `src/blast/viz.ts:160-223`

---

