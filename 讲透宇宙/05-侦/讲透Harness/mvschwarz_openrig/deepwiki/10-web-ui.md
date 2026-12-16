<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 10 Web UI · fetched 2026-11-13 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/graph-projection.ts](packages/daemon/src/domain/graph-projection.ts)
- [packages/daemon/test/graph-projection-pl019.test.ts](packages/daemon/test/graph-projection-pl019.test.ts)
- [packages/daemon/test/graph-projection.test.ts](packages/daemon/test/graph-projection.test.ts)
- [packages/ui/src/components/AppShell.tsx](packages/ui/src/components/AppShell.tsx)
- [packages/ui/src/components/Explorer.tsx](packages/ui/src/components/Explorer.tsx)
- [packages/ui/src/components/RigGraph.tsx](packages/ui/src/components/RigGraph.tsx)
- [packages/ui/src/components/RigNode.tsx](packages/ui/src/components/RigNode.tsx)
- [packages/ui/src/components/SharedDetailDrawer.tsx](packages/ui/src/components/SharedDetailDrawer.tsx)
- [packages/ui/src/lib/edge-styles.ts](packages/ui/src/lib/edge-styles.ts)
- [packages/ui/src/lib/graph-layout.ts](packages/ui/src/lib/graph-layout.ts)
- [packages/ui/src/routes.tsx](packages/ui/src/routes.tsx)
- [packages/ui/test/app-shell.test.tsx](packages/ui/test/app-shell.test.tsx)
- [packages/ui/test/explorer-mobile-zindex-layering.test.tsx](packages/ui/test/explorer-mobile-zindex-layering.test.tsx)
- [packages/ui/test/graph-layout.test.ts](packages/ui/test/graph-layout.test.ts)
- [packages/ui/test/rig-graph.test.tsx](packages/ui/test/rig-graph.test.tsx)

</details>



The Web UI (`packages/ui`) serves as the browser-based control plane and graphical console for OpenRig [packages/ui/src/components/AppShell.tsx:1-22](). Built on React, TanStack Router [packages/ui/src/routes.tsx:1-19](), and Tailwind CSS, it offers a real-time window into multi-agent topologies, tmux/cmux terminal sessions, event feeds, and system configuration. 

This page provides a high-level architectural overview of the web console. For granular technical specifications, consult the child pages linked below:
- [App Shell, Routing and Topology Graph](#10.1) — `AppShell` chrome, navigation rail, Explorer trees, `RigGraph`, `RigNode`, layout engines, and detail drawers [packages/ui/src/components/AppShell.tsx:1-48](), [packages/ui/src/components/RigGraph.tsx:1-24]().
- [Terminal Views and Live Previews](#10.2) — Focused terminals, progressive streaming, preview popovers, and WebSocket brokers.
- [Feeds, Attention and Seat Details](#10.3) — "For You" feeds, activity classifiers, storytelling cards, and `LiveNodeDetails` [packages/ui/src/routes.tsx:36]().
- [Library, Specs Review and Design System](#10.4) — Specification libraries, skill details, design tokens, and `shadcn` components [packages/ui/src/routes.tsx:44-50]().

---

### Console Architecture and Component Hierarchy

The console organizes layout around a universal shell layout contract [packages/ui/src/components/AppShell.tsx:3-21](), routing requests via TanStack Router [packages/ui/src/routes.tsx:79-90]() to specialized views, and rendering topological structures using React Flow [packages/ui/src/components/RigGraph.tsx:1-4]().

Title: Web UI Architecture Overview
```mermaid
graph TD
    RootRoute["packages/ui/src/routes.tsx:createRootRoute"] --> AppShell["packages/ui/src/components/AppShell.tsx:AppShell"]
    AppShell --> Rail["Navigation Rail"]
    AppShell --> Explorer["packages/ui/src/components/Explorer.tsx:Explorer"]
    AppShell --> SharedDetailDrawer["packages/ui/src/components/SharedDetailDrawer.tsx:SharedDetailDrawer"]
    AppShell --> Outlet["TanStack Router Outlet"]
    Outlet --> RigGraph["packages/ui/src/components/RigGraph.tsx:RigGraph"]
    RigGraph --> RigNode["packages/ui/src/components/RigNode.tsx:RigNode"]
```
Sources: [packages/ui/src/components/AppShell.tsx:1-48](), [packages/ui/src/routes.tsx:79-90](), [packages/ui/src/components/RigGraph.tsx:1-78](), [packages/ui/src/components/RigNode.tsx:79-86]()

---

## 10.1 App Shell, Routing and Topology Graph

The core application layout is managed by `AppShell`, which enforces a desktop layout consisting of a 48px navigation rail, a 280px `Explorer` tree sidebar (`Explorer.tsx`), a flexible center workspace, and a conditional detail drawer (`SharedDetailDrawer`) [packages/ui/src/components/AppShell.tsx:1-46](). 

Navigation routes are defined in `routes.tsx` using `createRootRoute` and nested route segments supporting hosts, rigs, pods, and seats [packages/ui/src/routes.tsx:79-128](). Topological maps are rendered via `RigGraph` and `RigNode`, combining state projections from the daemon into React Flow nodes with hierarchical tree layouts [packages/ui/src/components/RigGraph.tsx:1-78](), [packages/ui/src/lib/graph-layout.ts:1-52]().

For detailed mechanics on routing trees, layout calculations, and drawer selection states, see [App Shell, Routing and Topology Graph](#10.1).

Sources: [packages/ui/src/components/AppShell.tsx:1-203](), [packages/ui/src/routes.tsx:1-177](), [packages/ui/src/components/RigGraph.tsx:1-122](), [packages/ui/src/lib/graph-layout.ts:1-52]()

---

## 10.2 Terminal Views and Live Previews

Interacting with underlying agent processes requires deep terminal integration. The Web UI mounts focused and progressive terminal views that communicate with the daemon over WebSockets. Users can launch terminal streams, inspect pane states, trigger `cmux` surfaces, and view live interactive card previews directly from node elements [packages/ui/src/components/RigNode.tsx:18-72]().

For deeper coverage of terminal streaming mechanics and runner bindings, see [Terminal Views and Live Previews](#10.2).

Sources: [packages/ui/src/components/RigNode.tsx:18-72]()

---

## 10.3 Feeds, Attention and Seat Details

To help operators triage fleet events, the UI provides a "For You" recommendation and activity feed driven by custom classification logic [packages/ui/src/routes.tsx:43](). Seat details, token consumption counters, and active work qitems (`CurrentQitemSummary`) are surfaced both in the Explorer tree and node inspection cards [packages/ui/src/components/Explorer.tsx:132-176](), [packages/ui/src/components/RigNode.tsx:55-64]().

For details on activity indicators, attention signals, and storytelling cards, see [Feeds, Attention and Seat Details](#10.3).

Sources: [packages/ui/src/components/Explorer.tsx:132-176](), [packages/ui/src/components/RigNode.tsx:25-72](), [packages/ui/src/routes.tsx:43]()

---

## 10.4 Library, Specs Review and Design System

The specification library surfaces trees for agent specs, plugin details, and YAML configuration reviews [packages/ui/src/routes.tsx:44-50](). These interfaces rely on the system's underlying design tokens (`globals.css`) and modular components to maintain consistent styling across review flows and wizards.

For information on spec validation pipelines, library browsers, and design tokens, see [Library, Specs Review and Design System](#10.4).

Sources: [packages/ui/src/routes.tsx:44-50]()

---

### Data Projection Pipeline

The topology rendering process transforms backend database relations and session inventories into interactive React Flow structures.

Title: Topology Dataflow Pipeline
```mermaid
graph LR
    DB["Database Records @ packages/daemon/src/domain/types.ts"] --> Proj["packages/daemon/src/domain/graph-projection.ts:projectRigToGraph"]
    Proj --> Flow["ReactFlowGraph Structure"]
    Flow --> Layout["packages/ui/src/lib/graph-layout.ts:applyTreeLayout"]
    Layout --> Render["packages/ui/src/components/RigNode.tsx:RigNode"]
```
Sources: [packages/daemon/src/domain/graph-projection.ts:100-115](), [packages/ui/src/lib/graph-layout.ts:49-55](), [packages/ui/src/components/RigNode.tsx:79-86]()

---

