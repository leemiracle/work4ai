<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · extra page Explorer Frontend Workspaces (React + Sigma.js) · fetched 2026-11-19 -->

# Explorer Frontend Workspaces (React + Sigma.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/uv-tool.in](.github/requirements/uv-tool.in)
- [.github/requirements/uv-tool.txt](.github/requirements/uv-tool.txt)
- [explorer/README.md](explorer/README.md)
- [explorer/package-lock.json](explorer/package-lock.json)
- [explorer/package.json](explorer/package.json)

</details>



## Purpose and Scope
This document provides full technical documentation for the React 19 and Sigma.js frontend application powering the Semantica Knowledge Explorer (`explorer/`). It details the component architecture, graph rendering engine, specialized workspaces (`GraphWorkspace`, `OntologyWorkspace`, `DecisionWorkspace`, `LineageWorkspace`, `SparqlWorkspace`, `DiffMergeWorkspace`), state management stores, Vite build system, and test suite infrastructure.

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:1-50]`

---

## Frontend Architecture & Core Technology Stack
The Semantica Explorer frontend is implemented as a React 19 single-page application built with TypeScript. It relies heavily on:

- **React 19** for UI component rendering (`[explorer/package.json:23-25]()`).
- **Sigma.js v3** for high-performance WebGL graph visualization (`[explorer/package.json:29]()`).
- **Graphology** for in-memory graph data structures and analytics (`[explorer/package.json:16-20]()`).
- **TanStack React Query** for server state data fetching and caching (`[explorer/package.json:14]()`).
- **Lucide React** for UI iconography (`[explorer/package.json:28]()`).
- **Vite** as the build system for rapid development and optimized production bundling (`[explorer/package.json:52-59]()`).

The workspace architecture consists of multiple independent workspaces, each implementing a distinct domain of functionality, rendering and interacting with specialized views of the knowledge graph and ontology.

Title: Natural Language Space to Code Entity Space: Explorer Architecture
```mermaid
graph TD
  subgraph "NaturalLanguageSpace:UserDomains"
    NL_SHELL["ApplicationShellAndTabs"]
    NL_GRAPH["InteractiveGraphExplorer"]
    NL_ONTO["OntologyAndVocabularyStudio"]
    NL_DECISION["DecisionIntelligence"]
    NL_LINEAGE["DataLineage"]
    NL_SPARQL["SparqlQueryEditor"]
    NL_DIFFMERGE["DiffAndMerge"]
    NL_MANAGE["KgOverviewAndManagement"]
  end

  subgraph "CodeEntitySpace:FrontendModules"
    NL_SHELL --> CE_TABS["ExploreWorkspaceTabs.tsx"]
    CE_TABS --> CE_GW["GraphWorkspace.tsx"]
    CE_TABS --> CE_OM["OntologyManager.tsx"]
    CE_TABS --> CE_DW["DecisionWorkspace.tsx"]
    CE_TABS --> CE_LW["LineageDiagram.tsx"]
    CE_TABS --> CE_SW["SparqlWorkspace.tsx"]
    CE_TABS --> CE_DMW["DiffMergeWorkspace.tsx"]
    CE_TABS --> CE_KGO["KGOverviewTab.tsx"]

    CE_GW --> CE_GC["GraphCanvas.tsx"]
    CE_GW --> CE_MC["MarkdownContentViewer.tsx"]
    CE_GW --> CE_GIP["GraphInspectorPanel.tsx"]
    CE_GC --> CE_SS["graphSceneState.ts"]
    CE_GC --> CE_GS["graphStore.ts"]

    CE_OM --> CE_AT["AlignmentsTab.tsx"]
    CE_OM --> CE_SKS["SKOSVocabularyManager.tsx"]
    CE_OM --> CE_SHACL["ShaclStudio.tsx"]
  end
```

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:132-144]`

---

## GraphWorkspace & Sigma.js Rendering Pipeline
The `GraphWorkspace` is the main interface for interactive graph exploration. It provides dynamic rendering, interaction handlers, and plugin extensibility, encapsulating low-level Sigma.js rendering with higher-level domain logic.

### Key Components & Concepts

- **`GraphWorkspace.tsx`** — The root component for graph exploration, controlling graph data loading, UI state inspection, panel toggles, and plugin lifecycles (`[explorer/package.json:11-15]()`).
- **Graph Plugins** — Modular subcomponents enhancing the graph with overlays, inspection panels, and toolbar commands.
- **`GraphCanvas.tsx`** — Manages the Sigma.js instance lifecycle, integrating the Graphology graph, rendering layers, and ForceAtlas2 layout worker (`[explorer/package.json:18-29]()`).
- **ForceAtlas2 Layout Worker** — Sigma executes graph layout asynchronously using the `graphology-layout-forceatlas2` worker package (`[explorer/package.json:18]()`).
- **`graphSceneState.ts`** — Contains logic for graph data transformation into visual state snapshots, including structural distance BFS (`buildStructuralDistanceSnapshot`), semantic heatmap sampling (`buildHeatmapRenderSnapshot`), and visual style resolution (`resolveDistanceNodeStyle`, `resolveDistanceEdgeStyle`) (`[explorer/package.json:11-15]()`).
- **`MarkdownContentViewer.tsx`** — Renders Markdown content associated with graph nodes using `react-markdown` and `remark-gfm` (`[explorer/package.json:27-28]()`).
- **`GraphInspectorPanel.tsx`** — Displays detailed node metadata, provenance fields, and advanced path distance intelligence (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:14-38]`, `[explorer/README.md:136]`

### Data Flow Overview

Title: Natural Language Space to Code Entity Space: Graph Workflow
```mermaid
graph TD
  subgraph "NaturalLanguageSpace:GraphActions"
    NL_LOAD["LoadGraphData"]
    NL_INTERACT["UserInteractionOrHoverOrSelect"]
    NL_ANALYZE["GraphAnalyticsOrPathfinding"]
    NL_EDIT_MD["EditNodeMarkdown"]
  end

  subgraph "CodeEntitySpace:GraphPipeline"
    NL_LOAD --> CE_LOAD["useLoadGraph.ts"]
    CE_LOAD --> CE_STORE["graphStore.ts"]
    CE_STORE --> CE_STATE["graphSceneState.ts"]
    CE_STATE --> CE_CANVAS["GraphCanvas.tsx"]
    NL_INTERACT --> CE_CANVAS
    CE_CANVAS --> CE_FA2["ForceAtlas2LayoutWorker"]
    CE_CANVAS --> CE_SIGMA["SigmaInstance"]
    NL_ANALYZE --> CE_GIP["GraphInspectorPanel.tsx"]
    CE_GIP --> CE_API_PATH["/api/graph/path"]
    CE_GIP --> CE_API_PREDICT["/api/graph/predict"]
    NL_EDIT_MD --> CE_MC["MarkdownContentViewer.tsx"]
    CE_MC --> CE_API_MD["/api/markdown"]
  end
```

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:136]`

---

## OntologyWorkspace & Management Tabs
The Ontology Workspace provides schema and vocabulary management features including ontology loading, validation, alignment, and SKOS navigation.

- **`OntologyManager.tsx`** — Manages the ontology registry list, displaying ontology URI, status badges, format badges, and entity counts (`[explorer/package.json:11-15]()`).
- **`AlignmentsTab.tsx`** — Handles semantic alignment links between ontologies, supporting OWL and SKOS mapping relations (`[explorer/package.json:11-15]()`).
- **SHACL Studio & SKOSVocabularyManager** — Provides editors for SHACL constraints (`ShaclStudio.tsx`) and vocabulary concept scheme browsing (`SKOSVocabularyManager.tsx`) (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:142]`

---

## Specialized Workspaces
The frontend includes other domain-specific workspaces implemented as React modules:

- **DecisionWorkspace** — Focuses on decision intelligence lifecycle management, including recording, querying, policy evaluation, and visualization of causal chains (`[explorer/README.md:138]()`).
- **LineageWorkspace** — Renders detailed lineage and provenance diagrams tracing data sources to graph entities (`[explorer/README.md:143]()`).
- **SparqlWorkspace** — Provides a SPARQL 1.1 query interface to execute triple store queries with syntax highlighting (`[explorer/README.md:138]()`).
- **DiffMergeWorkspace** — Enables ontology diff and merge workflows for change management and conflict resolution (`[explorer/README.md:134]()`).
- **KGOverviewTab** — Provides a quick-view dashboard for the Knowledge Graph, showing node/edge counts, type distributions, and top connected nodes (`[explorer/README.md:141]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:132-144]`

---

## State Management & Stores
The frontend uses lightweight stores implemented via React state and Context to manage shared data:

- **`graphStore.ts`** — Core graph store holding the singleton Graphology graph instance, exposing batch mutation utilities (`batchMergeNodes`, `batchMergeEdges`) (`[explorer/package.json:11-15]()`).
- **`registryStore.ts`** — Manages event logs and plugin registration state tracking (`[explorer/package.json:11-15]()`).

Sources: `[explorer/package.json:11-38]`, `[explorer/README.md:132-140]`

---

## Vite Build, Testing & Quality Assurance

### Build Setup
- The frontend project uses **Vite** (`vite`) for fast development and production bundling (`[explorer/package.json:52-59]()`).
- TypeScript builds are managed via `tsc -b` with type checking (`[explorer/package.json:8]()`).
- React plugin for Vite (`@vitejs/plugin-react`) enables fast refresh and optimized JSX compilation (`[explorer/package.json:42()`]).

### Testing Framework & Script Commands
- Tests run via Node.js built-in test runner with auxiliary `tsx` import support (`[explorer/package.json:11-15]()`).

| Test Script | Description |
|-------------|-------------|
| `test:graph-store` | Tests for the graph store's multi-edge capabilities (`[explorer/package.json:11]()`). |
| `test:graph-workspace` | Unit and integration tests for graph workspace, markdown viewers, scene state, temporal lifecycles, and layout behavior (`[explorer/package.json:12]()`). |
| `test:deterministic-e2e` | End-to-end deterministic rendering tests for explorer UI (`[explorer/package.json:13]()`). |
| `test:graph-legend-e2e` | Testing for graph color legend rendering and interaction (`[explorer/package.json:14]()`). |
| `test:plugin-registry` | Tests verifying plugin load predicates and state lifecycle logic (`[explorer/package.json:15]()`). |

Sources: `[explorer/package.json:1-67]`, `[explorer/README.md:159-182]`

---

