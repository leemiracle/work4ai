<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 6 Playable Nodes (Web Stories) · fetched 2026-11-12 -->

# Playable Nodes (Web Stories)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/playable-nodes/README.md
- docs/playable-nodes/agent.md
- docs/playable-nodes/authoring.md
- docs/playable-nodes/runtime.md
- docs/playable-nodes/vision.md
- src/renderer/playable-editor-workspace.tsx
- src/renderer/playable-node-workbench.tsx
- src/shared/playable-editor.ts
- test/playable-editor.test.ts

</details>



## Purpose and Scope

This page serves as the parent overview for the Playable Nodes (Web Stories) system in OhMyGame. Playable Nodes provide a local-first authoring framework and runtime engine designed for interactive stories, branching narratives, and rich web-based games [docs/playable-nodes/README.md:1-5](). 

Rather than enforcing rigid, predefined node types (such as static choice forms or hardcoded menus), every node represents a free, programmable screen combining project media with modular web code [docs/playable-nodes/README.md:11-18](). The system separates concerns cleanly: individual nodes own their presentation and input, while the lightweight runtime owns global state, navigation history, asset resolution, and persistence [docs/playable-nodes/runtime.md:7-19]().

As a parent page, this document provides a high-level architectural summary. For detailed technical specifications, refer to the following child pages:
- **6.1 Playable Editor & Node Workbench** — Editor workspace, flow canvas editing, undo/redo state management, debounced saves, preview workbench tools, and project settings.
- **6.2 Playable Graph, Codebase & Presets** — `graph.json` schema validation, navigation states, daemon codebase rebasers, and preset integration.
- **6.3 Playable Runtime, Player & Story Web** — Node runtime protocol (`mount`), player execution loops, story-web bundling, asset management, and chat context bridge.

Sources: [docs/playable-nodes/README.md:1-18](), [docs/playable-nodes/runtime.md:7-19]()

---

## System Architecture & Vocabulary

The playable system bridges high-level authoring concepts ("Natural Language Space") with concrete underlying data structures and code entities ("Code Entity Space"). Authors interact with scenes, exits, and variables, which translate directly into graph nodes, signals, edges, and state keys in the codebase [docs/playable-nodes/README.md:46-75]().

```mermaid
graph TD
  sub5 ["Natural Language Space"]
  sub6 ["Code Entity Space"]

  sub5 --> N1["Scene"]
  sub5 --> N2["Exit"]
  sub5 --> N3["Allow Back"]
  sub5 --> N4["Start"]
  sub5 --> N5["Variables"]

  sub6 --> C1["PlayableNode / nodes/<id>/"]
  sub6 --> C2["Signal & Edge / graph.json"]
  sub6 --> C3["Edge Mode: push / runtime.md"]
  sub6 --> C4["entryNodeId / graph.json"]
  sub6 --> C5["Project State initialState"]

  N1 --> C1
  N2 --> C2
  N3 --> C3
  N4 --> C4
  N5 --> C5

  style sub5 fill:none,stroke:#000,stroke-width:1px
  style sub6 fill:none,stroke:#000,stroke-width:1px
  style N1 fill:none,stroke:#000,stroke-width:1px
  style N2 fill:none,stroke:#000,stroke-width:1px
  style N3 fill:none,stroke:#000,stroke-width:1px
  style N4 fill:none,stroke:#000,stroke-width:1px
  style N5 fill:none,stroke:#000,stroke-width:1px
  style C1 fill:none,stroke:#000,stroke-width:1px
  style C2 fill:none,stroke:#000,stroke-width:1px
  style C3 fill:none,stroke:#000,stroke-width:1px
  style C4 fill:none,stroke:#000,stroke-width:1px
  style C5 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Mapping authoring concepts to underlying codebase entities.*

Sources: [docs/playable-nodes/README.md:46-75]()

---

## 6.1 Playable Editor & Node Workbench

The authoring interface is housed within `PlayableEditorWorkspace`, providing a canvas-driven node graph editor and a specialized single-node inspection workbench (`PlayableNodeWorkbench`) [src/renderer/playable-editor-workspace.tsx:122-1359](), [src/renderer/playable-node-workbench.tsx:95-155](). Authors can manipulate visual node positions, establish signal connections, perform undo/redo history tracking across 50 history entries [src/renderer/playable-editor-workspace.tsx:98-109](), and inspect live previews equipped with interaction tools like element picking, text editing, and movement inspection [src/renderer/playable-node-workbench.tsx:73-74]().

For detailed coverage of layout management, debounced saves, rebase logic, and workbench toolbars, see [Playable Editor & Node Workbench](#6.1).

Sources: [src/renderer/playable-editor-workspace.tsx:98-1359](), [src/renderer/playable-node-workbench.tsx:73-155]()

---

## 6.2 Playable Graph, Codebase & Presets

Project runtime state and relationships are structured via explicit schemas defined in `graph.json` [docs/playable-nodes/runtime.md:61-138](). The daemon codebase utilities (`rebasePlayableCodebase`, `renamePlayableSignal`, `addPlayableNodeAsset`) maintain consistency between disk files and graph mutations when the AI agent or the user updates assets and signals [src/shared/playable-codebase.ts:31-31](), [src/shared/playable-editor.ts:43-138](). Edges support different navigation modes such as `replace` for standard transitions and `push` for history-stack traversal allowing back navigation [docs/playable-nodes/runtime.md:112-137]().

```mermaid
graph TD
  sub7 ["Graph & Codebase Entities"]

  sub7 --> G1["NodeGraph / graph.json"]
  sub7 --> G2["NodeCodebase / playable-codebase.ts"]
  sub7 --> G3["PlayablePresetSummary / playable-editor.ts"]
  sub7 --> G4["addPlayableNodeAsset / playable-editor.ts"]

  G1 -->|Validated by| R1["NodeGraphValidationIssue"]
  G2 -->|Rebased via| R2["rebasePlayableCodebase"]
  G3 -->|Instantiates| R4["nodes/<id>/index.html"]
  G4 -->|Updates| R5["graph.assets Map"]

  style sub7 fill:none,stroke:#000,stroke-width:1px
  style G1 fill:none,stroke:#000,stroke-width:1px
  style G2 fill:none,stroke:#000,stroke-width:1px
  style G3 fill:none,stroke:#000,stroke-width:1px
  style G4 fill:none,stroke:#000,stroke-width:1px
  style R1 fill:none,stroke:#000,stroke-width:1px
  style R2 fill:none,stroke:#000,stroke-width:1px
  style R4 fill:none,stroke:#000,stroke-width:1px
  style R5 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Structure of graph files, asset allocation, and codebase rebasing.*

For full details on graph validation, preset ingestion flows, and backdrop asset utilities, see [Playable Graph, Codebase & Presets](#6.2).

Sources: [src/shared/playable-codebase.ts:31-31](), [src/shared/playable-editor.ts:43-138](), [docs/playable-nodes/runtime.md:61-138]()

---

## 6.3 Playable Runtime, Player & Story Web

The published output and local preview rely on a web-story architecture [docs/playable-nodes/runtime.md:21-28](). The project root exposes `index.html` which loads the runtime modules from `story/`, interpreting `graph.json` and mounting individual node modules dynamically [docs/playable-nodes/runtime.md:33-40](). Each node exports a standard lifecycle contract (`mount(context)`), returning optional cleanup functions while interacting with persistent project state through `context.state` and emitting navigation signals via `context.navigation.emit(...)` [docs/playable-nodes/runtime.md:161-173]().

For a complete breakdown of the runtime contract, player protocols, thumbnail generation, and chat context injection, see [Playable Runtime, Player & Story Web](#6.3).

Sources: [docs/playable-nodes/runtime.md:21-40](), [docs/playable-nodes/runtime.md:161-173]()

---

