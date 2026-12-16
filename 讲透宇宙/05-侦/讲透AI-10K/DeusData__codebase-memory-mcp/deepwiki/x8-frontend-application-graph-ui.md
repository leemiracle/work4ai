<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Frontend Application (graph-ui) · fetched 2026-11-19 -->

# Frontend Application (graph-ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph-ui/package-lock.json](graph-ui/package-lock.json)
- [graph-ui/package.json](graph-ui/package.json)
- [graph-ui/src/App.test.tsx](graph-ui/src/App.test.tsx)
- [graph-ui/src/App.tsx](graph-ui/src/App.tsx)
- [graph-ui/src/components/ControlTab.tsx](graph-ui/src/components/ControlTab.tsx)
- [graph-ui/src/components/DisplaySettingsMenu.tsx](graph-ui/src/components/DisplaySettingsMenu.tsx)
- [graph-ui/src/components/EdgeLines.tsx](graph-ui/src/components/EdgeLines.tsx)
- [graph-ui/src/components/FilterPanel.tsx](graph-ui/src/components/FilterPanel.tsx)
- [graph-ui/src/components/GraphLoader.tsx](graph-ui/src/components/GraphLoader.tsx)
- [graph-ui/src/components/GraphScene.test.ts](graph-ui/src/components/GraphScene.test.ts)
- [graph-ui/src/components/GraphScene.tsx](graph-ui/src/components/GraphScene.tsx)
- [graph-ui/src/components/GraphTab.deadcode.test.tsx](graph-ui/src/components/GraphTab.deadcode.test.tsx)
- [graph-ui/src/components/GraphTab.selection.test.tsx](graph-ui/src/components/GraphTab.selection.test.tsx)
- [graph-ui/src/components/GraphTab.test.ts](graph-ui/src/components/GraphTab.test.ts)
- [graph-ui/src/components/GraphTab.tsx](graph-ui/src/components/GraphTab.tsx)
- [graph-ui/src/components/MissedCallout.tsx](graph-ui/src/components/MissedCallout.tsx)
- [graph-ui/src/components/NodeCloud.tsx](graph-ui/src/components/NodeCloud.tsx)
- [graph-ui/src/components/NodeDetailPanel.test.tsx](graph-ui/src/components/NodeDetailPanel.test.tsx)
- [graph-ui/src/components/NodeDetailPanel.tsx](graph-ui/src/components/NodeDetailPanel.tsx)
- [graph-ui/src/components/NodeTooltip.tsx](graph-ui/src/components/NodeTooltip.tsx)
- [graph-ui/src/components/Sidebar.tsx](graph-ui/src/components/Sidebar.tsx)
- [graph-ui/src/components/StatsTab.test.tsx](graph-ui/src/components/StatsTab.test.tsx)
- [graph-ui/src/components/StatsTab.tsx](graph-ui/src/components/StatsTab.tsx)
- [graph-ui/src/hooks/useGraphData.test.ts](graph-ui/src/hooks/useGraphData.test.ts)
- [graph-ui/src/hooks/useGraphData.ts](graph-ui/src/hooks/useGraphData.ts)
- [graph-ui/src/lib/colors.ts](graph-ui/src/lib/colors.ts)
- [graph-ui/src/lib/density.test.ts](graph-ui/src/lib/density.test.ts)
- [graph-ui/src/lib/density.ts](graph-ui/src/lib/density.ts)
- [graph-ui/src/lib/i18n.test.ts](graph-ui/src/lib/i18n.test.ts)
- [graph-ui/src/lib/i18n.ts](graph-ui/src/lib/i18n.ts)
- [graph-ui/src/lib/types.ts](graph-ui/src/lib/types.ts)
- [graph-ui/src/styles/globals.css](graph-ui/src/styles/globals.css)
- [graph-ui/vite.config.ts](graph-ui/vite.config.ts)
- [pkg/glama/Dockerfile](pkg/glama/Dockerfile)
- [pkg/glama/verify.sh](pkg/glama/verify.sh)
- [scripts/ci/ensure-defender.ps1](scripts/ci/ensure-defender.ps1)
- [scripts/gen-third-party-notices.sh](scripts/gen-third-party-notices.sh)
- [scripts/gen-ui-licenses.py](scripts/gen-ui-licenses.py)
- [scripts/license-gate-check-npm.py](scripts/license-gate-check-npm.py)
- [scripts/license-gate.sh](scripts/license-gate.sh)
- [test-infrastructure/Dockerfile.glibc22](test-infrastructure/Dockerfile.glibc22)
- [tests/test_security_gate_fail_closed.sh](tests/test_security_gate_fail_closed.sh)

</details>



The `graph-ui` module is the React-based frontend application providing a 3D interactive visualization of the code knowledge graph maintained by Codebase Memory MCP. It uses modern frontend technologies: React 19, Three.js with `@react-three/fiber` and `@react-three/drei`, Radix UI components, TailwindCSS for styling, and the Vite build system. The frontend renders nodes and edges of the knowledge graph, allowing users to filter, explore, and inspect graph data in an immersive way.

This documentation covers the core frontend components, their implementation details, data flow, key hooks, internationalization support, testing strategy, and the asset build pipeline.

---

## 1. Architecture and Component Overview

The frontend app is composed of several React components organized by UI concerns:

- **App** — Root component managing top-level routing (tabs and project selection) and version info.
- **GraphTab** — Central panel displaying the graph visualization and controls, managing filters, selection, and node budgets.
- **GraphScene** — The 3D scene using Three.js that renders node clouds, edge lines, labels, and tooltips.
- **NodeCloud** & **EdgeLines** — Specialized 3D rendering components that manage graph nodes and edges respectively.
- **FilterPanel** — UI controls to enable/disable display of node labels, edge types, status filters, and toggle missed skeleton view.
- **Sidebar** — Auxiliary panel for graph info and project metadata.
- **StatsTab** — Project indexing overview and management.
- **NodeDetailPanel** — Detailed information and metadata display for the currently selected graph node.
- **DisplaySettingsMenu** — Controls for adjusting visual display parameters such as node glow and bloom.
- **MissedCallout** — UI element for missed skeleton visualization toggle.
- **hooks/useGraphData** — Custom React hooks that drive data fetching, filtering, and budgeting.
- **lib/i18n** — Internationalization support.
- **vitest tests** — Comprehensive test coverage using Vitest and React Testing Library.

The assets are built and embedded with `embed-frontend.sh`, which packages the final static bundle into the native server.

### Principles

- **Modular React Components** implement UI pieces with a clean separation of concerns.
- **State & Hooks** centralized filtering, pagination, budgets, and data fetch control.
- **Three.js rendering pipeline** leveraging `react-three/fiber` and post-processing effects for immersive graph visualization.
- **Local storage persistence** for user panel widths and node rendering budgets.
- **Internationalization (i18n)** with English and Chinese messages.
- **Automated testing** via vitest with mocks and simulated DOM environment.
- **Efficient data handling** of large graph data via filtering and rendering limits.

---

```mermaid
flowchart TB
  subgraph FrontendApp["React Frontend Application (graph-ui)"]
    App["App (src/App.tsx)"]
    GraphTab["GraphTab (src/components/GraphTab.tsx)"]
    StatsTab["StatsTab (src/components/StatsTab.tsx)"]
    ControlTab["ControlTab"]

    subgraph Visualization["Graph Visualization"]
      GraphScene["GraphScene (src/components/GraphScene.tsx)"]
      NodeCloud["NodeCloud (src/components/NodeCloud.tsx)"]
      EdgeLines["EdgeLines (src/components/EdgeLines.tsx)"]
      NodeLabels
      NodeTooltip
    end

    FilterPanel["FilterPanel (src/components/FilterPanel.tsx)"]
    Sidebar["Sidebar (src/components/Sidebar.tsx)"]
    NodeDetailPanel["NodeDetailPanel (src/components/NodeDetailPanel.tsx)"]
    DisplaySettingsMenu["DisplaySettingsMenu (src/components/DisplaySettingsMenu.tsx)"]
    MissedCallout["MissedCallout (src/components/MissedCallout.tsx)"]

    hooks["useGraphData (src/hooks/useGraphData.ts)"]
    i18n["i18n (src/lib/i18n.ts)"]
    vitestTests["Vitest Test Suites"]

    App -->|switch tabs + projects| GraphTab
    App --> StatsTab
    App --> ControlTab

    GraphTab --> hooks
    GraphTab --> FilterPanel
    GraphTab --> GraphScene
    GraphTab --> Sidebar
    GraphTab --> NodeDetailPanel
    GraphTab --> DisplaySettingsMenu
    GraphTab --> MissedCallout

    GraphScene --> NodeCloud
    GraphScene --> EdgeLines
    GraphScene --> NodeLabels
    GraphScene --> NodeTooltip

    hooks --> GraphScene
    hooks --> FilterPanel

    App --> i18n

    vitestTests -. test coverage .-> GraphTab
    vitestTests -. test coverage .-> StatsTab
    vitestTests -. test coverage .-> GraphScene
    vitestTests -. test coverage .-> NodeDetailPanel
    vitestTests -. test coverage .-> i18n
  end
```

Sources:  
- `graph-ui/src/App.tsx` [33-159]()  
- `graph-ui/src/components/GraphTab.tsx` [1-170]()  
- `graph-ui/src/components/GraphScene.tsx` [1-207]()  
- `graph-ui/src/components/FilterPanel.tsx` [1-179]()  
- `graph-ui/src/lib/i18n.ts` [1-215]()  
- `graph-ui/src/components/StatsTab.tsx` [1-164]()  
- `graph-ui/src/hooks/useGraphData.ts` (not shown but key)  
- `graph-ui/src/components/NodeDetailPanel.tsx` (not shown but part of UI)  
- `graph-ui/src/components/NodeCloud.tsx` & `EdgeLines.tsx` (not fully shown)  

---

## 2. Core Components and Implementation Details

### 2.1 App (src/App.tsx)

- Manages top-level application state: currently active tab (graph, stats, control) and selected project.
- Reads the current route (query string `tab` and `project`) for bookmarkable URLs.
- Updates URL query parameters via `window.history.pushState` to preserve state.
- Fetches UI config to obtain server version for display.
- Renders the tab header and conditionally renders the selected tab's component.
- Uses the `useUiMessages` hook for i18n messages.

```tsx
// Excerpt: Reading route and switching tabs
function readRoute(): RouteState { ... }
const [route, setRoute] = useState<RouteState>(readRoute);

const navigate = useCallback((tab, project) => { ... });

return (
  <>
    <header>{/* Tabs, version display, project selection */}</header>
    <main>
      {activeTab === "graph" ? <GraphTab project={selectedProject} /> : ... }
    </main>
  </>
);
```

Sources: `graph-ui/src/App.tsx` [15-155]()


### 2.2 GraphTab (src/components/GraphTab.tsx)

- Primary UI tab that displays the 3D graph visualization, filters, and controls.
- Uses the `useGraphData` hook to fetch graph data for the selected project, managing loading, error, and progress states.
- Maintains internal state for:
  - Highlighted nodes
  - Selected path and selected node details
  - Camera target for fly-to animations
  - Repo metadata
  - Whether labels are shown
  - Display visual settings saved to localStorage
  - Panel widths (left/right)
  - Node rendering budget persisted per project
  - Filters enabled for node labels and edge types
  - Filters for dead code view and missed skeleton cluster toggle.
- Computes filtered graph data based on enabled filters and status masks.
- Handles committing user budget input with clamping and persistence.
- Passes filtered and filtered linked projects with offset data to `GraphScene`.
- Embeds components for sidebar, filter panel, detail panel, label display toggles.

Key functions:
- `loadWidth/saveWidth` persist panel widths in localStorage.
- `loadNodeBudget/saveNodeBudget` persist node rendering budget keyed by project.
- `commitBudget` applies new node budget after parsing and clamping.
- `formatGraphLimitNotice` shows a notice if graph is truncated by rendering limit.

```tsx
// Excerpt: Filtering nodes and edges by enabled labels, edge types, and status filters
const filteredData: GraphData | null = useMemo(() => {
  if (!data) return null;
  const statusOk = (n: GraphNode) => { ... };
  const paint = (n: GraphNode) => deadCodeView ? recolor : n;
  const keep = (n: GraphNode) => enabledLabels.has(n.label) && statusOk(n);

  const nodes = data.nodes.filter(keep).map(paint);
  const nodeIds = new Set(nodes.map(n => n.id));
  const edges = data.edges.filter(e => enabledEdgeTypes.has(e.type) && nodeIds.has(e.source) && nodeIds.has(e.target));

  // Also filter linked projects nodes, edges, and cross edges similarly
  ...
  return { ...data, nodes, edges, linked_projects };
}, [data, enabledLabels, enabledEdgeTypes, deadCodeView, showOnlyDead, hideEntryPoints, hideTests]);
```

Sources: `graph-ui/src/components/GraphTab.tsx` [1-170]()

### 2.3 GraphScene (src/components/GraphScene.tsx)

- The 3D canvas that renders the graph using Three.js via React bindings.
- Receives filtered graph data, missed skeleton data (as a satellite cluster), highlighted node IDs, camera target, display settings, and callbacks.
- Uses `Canvas` from `@react-three/fiber` specifying camera parameters, rendering options (DPR, antialiasing off for perf).
- Renders:
  - `EdgeLines` — lines between connected nodes with opacity and brightness controls.
  - `NodeCloud` — instanced points or spheres representing nodes with glow/boost parameters.
  - `NodeLabels` — optional label text near nodes.
- Missed skeleton cluster shown with reduced opacity.
- Handles mouse hovering and click events, notifying parent via callbacks.
- Implements smooth camera fly-to animation via the `CameraAnimator` component, easing camera position and controls target.
- Idle auto-rotation behavior is implemented to slowly orbit the camera after inactivity.
- Postprocessing bloom effects applied using `EffectComposer` and `Bloom` from `@react-three/postprocessing`.

```tsx
// Excerpt: CameraAnimator driving smooth fly-to on node selection
function CameraAnimator({ target, controlsRef }) {
  const { camera } = useThree();
  const progress = useRef(1); // animation progress 0..1

  useEffect(() => { if (target) { progress.current = 0; } }, [target]);
  useFrame(() => {
    if (!target || progress.current >= 1) return;
    progress.current = Math.min(1, progress.current + 0.02);
    const t = 1 - Math.pow(1 - progress.current, 3); // ease out cubic
    camera.position.lerp(target.position, t * 0.08);
    controlsRef.current?.target.lerp(target.lookAt, t * 0.08);
    controlsRef.current?.update();
  });
  return null;
}
```

Sources: `graph-ui/src/components/GraphScene.tsx` [1-207]()


### 2.4 FilterPanel (src/components/FilterPanel.tsx)

- React component rendering UI controls for node label filters, edge type filters, dead code view toggles, and missed skeleton toggle.
- Uses memoized counts of labels, edge types, and node status groups to display counts next to filter buttons.
- Provides "All" / "None" toggles to quickly select/deselect all filters.
- Implements visually styled checkbox buttons.
- Supports dead code filtering options like "show only dead", hide entry points/tests, and recoloring nodes by status.
- Displays a toggle control for the missed skeleton cluster.

Sources: `graph-ui/src/components/FilterPanel.tsx` [1-179]()


### 2.5 Sidebar, NodeDetailPanel, DisplaySettingsMenu, MissedCallout

- These components handle:
  - Display of detailed node information and metadata.
  - Visualization display parameters such as bloom and node glow.
  - Missed skeleton callout toggle and legend.
- They integrate closely with `GraphTab` state and callbacks.

(Specific details not fully shown in provided sources, but exist as part of the UI module.)

---

## 3. Data Flow and Interactions

- The `App` component manages which tab is active and what project is selected.
- `GraphTab` uses `useGraphData` hook to request graph data from backend for the selected project.
- `useGraphData` manages fetch, caching, loading, error, and progress states.
- When data is available, `GraphTab` computes derived filtered graph data based on user-enabled filters.
- `GraphScene` consumes filtered data and renders graphical nodes and edges.
- Users interact with `GraphScene` (e.g. clicking a node) to change `selectedNode` and camera target.
- `NodeDetailPanel` shows metadata for the selected node.
- `FilterPanel` and `DisplaySettingsMenu` emit filter and display change events to update `GraphTab` state.
- User preferences like panel widths and node rendering budget persist via `localStorage`.
- Dead-code view induces recoloring and additional filters on nodes.
- When node budget changes, `GraphTab` triggers a data fetch with the new limit.
- Missed skeleton satellite cluster is rendered beside the main graph as a ghost white cluster; it can be toggled visible/invisible.

```mermaid
sequenceDiagram
  participant User
  participant App
  participant GraphTab
  participant useGraphData
  participant GraphScene
  participant FilterPanel

  User->>App: Select project + tab "graph"
  App->>GraphTab: Render with project
  GraphTab->>useGraphData: Fetch graph data for project (node budget)
  useGraphData-->>GraphTab: Provide graph data (nodes/edges)
  GraphTab->>FilterPanel: Render filters with enabledLabels, enabledEdgeTypes
  User->>FilterPanel: Toggle label/edge filters
  FilterPanel-->>GraphTab: Updates filter sets
  GraphTab->>GraphScene: Render filtered nodes and edges
  User->>GraphScene: Hover/click node
  GraphScene-->>GraphTab: Update selected node + camera target
  GraphTab->>NodeDetailPanel: Show node details
  User->>GraphTab: Change node budget (input)
  GraphTab->>useGraphData: Fetch graph data with new limit
  useGraphData-->>GraphTab: Updated data
  GraphTab->>GraphScene: Rerender with new data
```

Sources: `graph-ui/src/App.tsx` [33-159](),  
`graph-ui/src/components/GraphTab.tsx` [1-170](),  
`graph-ui/src/hooks/useGraphData.ts` (not shown but essential)

---

## 4. Internationalization (i18n)

- Implemented in `src/lib/i18n.ts`.
- Supports English ("en") and Chinese ("zh").
- Messages are structured as nested objects keyed by language.
- Language detection fallback via HTTP `/api/ui-config`, browser language, or override.
- Provides `useUiMessages` hook to access current UI strings reactively.
- Includes typed message keys for tab names, buttons, labels, and tooltips.

```tsx
// Sample usage in components
const t = useUiMessages();
<button>{t.common.cancel}</button>
```

Sources: `graph-ui/src/lib/i18n.ts` [1-215]()


---

## 5. Testing

- Testing is based on Vitest with DOM environment enabled (`@vitest-environment jsdom`).
- Tests use `@testing-library/react` for component rendering, interaction, and assertions.
- Example: `StatsTab.test.tsx` mocks network fetches to `/rpc` and API endpoints, verifying UI behavior for:
  - Submitting new indexing requests.
  - Folder filtering and navigation.
  - Handling Windows drive paths and breadcrumbs.
- Other tests cover node selection, filtering, budget adjustment, and detail panel rendering.
- Tests ensure i18n message loading, route handling, and UI interactions behave as expected.

Sources:  
- `graph-ui/src/components/StatsTab.test.tsx` [1-176]()  
- `graph-ui/src/components/GraphTab.test.ts` (not fully extracted)  
- `graph-ui/src/hooks/useGraphData.test.ts` (not shown)  
- `graph-ui/src/lib/i18n.test.ts` (not shown)  

---

## 6. Asset Pipeline and Build System

- Source code is written in TypeScript with JSX.
- Uses Vite as the development/build tool (`vite.config.ts` present but not shown).
- Run scripts defined in `package.json`:
  - `dev` for local dev server
  - `build` for production build with `tsc` checks and Vite build
  - `preview` for local static serving
  - `test`, `test:watch`, and `test:coverage` for running Vitest suites.
- The `embed-frontend.sh` script packages the built frontend assets into the embedded HTTP server part of the MCP backend, enabling a single binary deployment with all static assets internally served.

```jsonc
// Extracted package.json dependencies
"dependencies": {
  "react": "^19.0.0",
  "react-dom": "^19.0.0",
  "three": "~0.183.0",
  "@react-three/fiber": "^9.5.0",
  "@react-three/drei": "^10.7.0",
  "@react-three/postprocessing": "^3.0.4",
  "radix-ui": "^1.4.3",
  "tailwind-merge": "^3.5.0",
  "clsx": "^2.1.1",
  "lucide-react": "^0.577.0"
}
```

Sources:  
- `graph-ui/package.json` [1-48]()  
- `graph-ui/package-lock.json` [1-66]()  

---

## Appendix: Bridging Natural Language with Code Entities

### Diagram 1: Mapping UI Concepts to Code Components

```mermaid
graph LR
  "Project Selection" --> "App.tsx:readRoute / navigate()"
  "Tab Switching" --> "App.tsx:tabs rendering (lines 76-80)"
  "Graph View" --> "GraphTab.tsx: data fetch, filtering, budget state"
  "Fetch Graph Data" --> "useGraphData.ts"
  "3D Rendering" --> "GraphScene.tsx + NodeCloud.tsx + EdgeLines.tsx"
  "Visual Filters" --> "FilterPanel.tsx:enabledLabels, enabledEdgeTypes"
  "Node Details" --> "NodeDetailPanel.tsx"
  "Display Settings" --> "DisplaySettingsMenu.tsx"
  "Localization" --> "i18n.ts: useUiMessages()"
  "Tests" --> "StatsTab.test.tsx, GraphTab.test.ts, useGraphData.test.ts"
```

### Diagram 2: Data Flow - User Action to Visualization Update

```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant G as GraphTab
  participant H as useGraphData Hook
  participant F as FilterPanel
  participant S as GraphScene

  U->>A: Select project & tab
  A->>G: Render GraphTab with project
  G->>H: Fetch data (node budget)
  H-->>G: Deliver graph data
  G->>F: Update filter options from data
  U->>F: Toggle node label filter
  F-->>G: Report filter change
  G->>G: Compute filtered data
  G->>S: Render filtered 3D graph
  U->>S: Click node
  S-->>G: Update selected node and cameraTarget
  G->>Sidebar/NodeDetailPanel: Show node info
```

---

# Summary

The `graph-ui` frontend application is a sophisticated React/Three.js environment that enables seamless exploration and visualization of the code knowledge graph maintained by the MCP backend. Its modular architecture, extensive state management with hooks, persistent user preferences, flexible filtering, and immersive 3D rendering provide a performant and user-friendly interface. Internationalization and comprehensive testing ensure accessibility and robustness. The Vite-based asset pipeline supports modern development workflows and production embedding into the MCP server binary.

---

# Sources

- `graph-ui/src/App.tsx` [1-159]()  
- `graph-ui/src/components/GraphTab.tsx` [1-170]()  
- `graph-ui/src/components/GraphScene.tsx` [1-207]()  
- `graph-ui/src/components/FilterPanel.tsx` [1-179]()  
- `graph-ui/src/components/StatsTab.tsx` [1-164]()  
- `graph-ui/src/lib/i18n.ts` [1-215]()  
- `graph-ui/package.json` [1-48]()  
- `graph-ui/package-lock.json` [1-66]()  
- `graph-ui/src/components/StatsTab.test.tsx` [1-176]()

---

