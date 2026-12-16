<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · extra page Meshy Desktop Frontend · fetched 2026-11-16 -->

# Meshy Desktop Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/.gitignore](meshy/.gitignore)
- [meshy/dashboard/dist/index.js](meshy/dashboard/dist/index.js)
- [meshy/dashboard/manifest.json](meshy/dashboard/manifest.json)
- [meshy/package-lock.json](meshy/package-lock.json)
- [meshy/package.json](meshy/package.json)
- [meshy/sdk.d.ts](meshy/sdk.d.ts)
- [meshy/src/chat.ts](meshy/src/chat.ts)
- [meshy/src/formats.ts](meshy/src/formats.ts)
- [meshy/src/gallery.ts](meshy/src/gallery.ts)
- [meshy/src/parse-model.ts](meshy/src/parse-model.ts)
- [meshy/src/progress.tsx](meshy/src/progress.tsx)
- [meshy/src/provenance.ts](meshy/src/provenance.ts)
- [meshy/src/stage.ts](meshy/src/stage.ts)
- [meshy/src/status.ts](meshy/src/status.ts)
- [meshy/src/task-card.tsx](meshy/src/task-card.tsx)
- [meshy/src/task-poll.ts](meshy/src/task-poll.ts)
- [meshy/src/upload.ts](meshy/src/upload.ts)
- [meshy/tests/gallery.test.mjs](meshy/tests/gallery.test.mjs)
- [meshy/tests/test_docs.py](meshy/tests/test_docs.py)
- [meshy/tests/test_plugin_api.py](meshy/tests/test_plugin_api.py)
- [meshy/tests/test_plugin_api_desktop.py](meshy/tests/test_plugin_api_desktop.py)
- [meshy/tests/test_plugin_api_hardening.py](meshy/tests/test_plugin_api_hardening.py)
- [meshy/tsconfig.json](meshy/tsconfig.json)

</details>



The Meshy Desktop Frontend plugin implements the interactive 3D viewer, transcript widgets, gallery management, and WebGL rendering pipeline for Meshy integration within Hermes Desktop. Built using React, TypeScript, and `three.js`, the frontend registers dashboard tabs, transcript directives, and status bar chips, interfacing with the local Meshy plugin backend via REST API calls.

Sources: [meshy/package.json:1-22](), [meshy/sdk.d.ts:1-113]()

---

## 1. Plugin Registration and Build Configuration

The frontend package defines its build lifecycle via `package.json`, leveraging `esbuild` to bundle `src/plugin.tsx` into the compiled output `desktop/plugin.js` [meshy/package.json:8-12](). The build configuration treats React, JSX runtime, and the Hermes plugin SDK as external dependencies to share runtime contexts with the host application [meshy/package.json:10-10]().

```mermaid
graph TD
  A["src/plugin.tsx"] -->|esbuild| B["desktop/plugin.js"]
  B --> C["Hermes Desktop Host"]
  D["@hermes/plugin-sdk"] -.->|Externalized| C
  E["react"] -.->|Externalized| C

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Esbuild bundling flow for `desktop/plugin.js`.*

Sources: [meshy/package.json:1-22](), [meshy/src/stage.ts:1-67]()

---

## 2. Transcript Directives and Task Cards

When an agent invokes a Meshy tool, the assistant transcript can embed a `::meshy-model{task="..."}` directive. The `TaskCard` component handles rendering of ongoing tasks, progress meters, thumbnails, and interactive 3D previews [meshy/src/task-card.tsx:71-88]().

Polling behavior is managed by `useTask`, which queries the backend endpoint `task?task=` under a dedicated poller policy [meshy/src/task-card.tsx:35-53](). Once a task reaches the `SUCCEEDED` status, clicking the viewer poster downloads the model file lazily via a `save` request, caching the resulting `Source` object [meshy/src/task-card.tsx:99-122]().

```mermaid
sequenceDiagram
  participant U as User
  participant TC as TaskCard (task-card.tsx)
  participant TP as createTaskPoller (task-poll.ts)
  participant API as Meshy Backend API (plugin_api.py)

  U->>TC: Mount directive ::meshy-model{task="id"}
  TC->>TP: Initialize useTask poller
  loop Every Poll Interval
    TP->>API: GET task?task=id
    API-->>TP: TaskInfo (status, progress, thumbnail)
    TP-->>TC: Update poll state
  end
  alt Task Succeeded
    U->>TC: Click "View in 3D"
    TC->>API: POST save {task, format}
    API-->>TC: { path }
    TC->>TC: Mount ModelViewer (stage.ts)
  end
```
*Figure 2: Lifecycle of a `::meshy-model` directive and task polling flow.*

Sources: [meshy/src/task-card.tsx:1-175](), [meshy/src/gallery.ts:1-55]()

---

## 3. WebGL Rendering Engine & Lifecycle

The three.js graphics pipeline is encapsulated in `stage.ts` via the `createStage` function [meshy/src/stage.ts:89-193](). To prevent memory leaks and protect against Chromium's hard limit of ~16 live WebGL contexts, the React container mounts an empty `<div>`, hands it over to `createStage`, and triggers `dispose()` upon unmount [meshy/src/stage.ts:1-67]().

```mermaid
graph TD
  subgraph Natural Language Space
    A["User Opens 3D Model Transcript"]
    B["Transcript Card Unmounts"]
  end

  subgraph Code Entity Space
    A --> C["createStage(host, background) in stage.ts"]
    C --> D["new WebGLRenderer() & Scene Setup"]
    D --> E["IntersectionObserver & ResizeObserver"]
    E --> F["requestAnimationFrame(tick) Loop"]
    B --> G["Stage.dispose()"]
    G --> H["renderer.dispose() & uncacheRoot()"]
  end

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
  style H fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Bridging natural language card visibility states to `stage.ts` WebGL context allocation and disposal.*

The renderer employs an on-demand rendering strategy: frames are drawn only when camera controls update (`OrbitControls` change events) or model animation states change, and skip rendering entirely when the viewport is off-screen or the browser tab is hidden [meshy/src/stage.ts:145-179]().

Sources: [meshy/src/stage.ts:1-193]()

---

## 4. Gallery and Format Handling

The gallery view manages collections of local saved files and remote assets fetched from Meshy APIs [meshy/src/gallery.ts:5-34](). 

`formats.ts` defines the ranking order and compatibility checks for renderable formats (`glb`, `gltf`, `fbx`, `obj`, `stl`, `usdz`, `3mf`) and non-viewable export formats like `blend` [meshy/src/formats.ts:8-16](). When multiple formats exist for a single task, `bestForTask` selects the richest asset (preferring `glb` over `fbx`, `usdz`, `obj`, etc.) to maximize visual fidelity and feature support [meshy/src/formats.ts:75-91]().

Sources: [meshy/src/gallery.ts:1-178](), [meshy/src/formats.ts:1-91]()

---

## 5. Scope, Profile Management, and Status Store

The status store (`status.ts`) maintains the user's Meshy credit balance and preferences (`MeshySettings`), updating dynamically when profile scopes or connections change [meshy/src/status.ts:1-58]().

```mermaid
graph TD
  subgraph Natural Language Space
    A["User Switches Desktop Profile"]
  end

  subgraph Code Entity Space
    A --> B["watchScope() in scope.ts"]
    B --> C["StatusStore.rescope() in status.ts"]
    C --> D["Increment scope counter & reset balance to null"]
    C --> E["Emit empty balance/default settings"]
    C --> F["Execute rest('status') for new profile"]
    F --> G["Filter stale replies via mine === scope"]
  end

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 4: Rescoping flow when switching profiles or backend connection contexts.*

Sources: [meshy/src/status.ts:1-130]()

---

## 6. Provenance Tracking

`provenance.ts` tracks associations between agent tool calls and generated Meshy tasks [meshy/src/provenance.ts:5-15](). Because Meshy task records store prompts but omit input reference images or ancestor links for derived tasks (such as remeshing, rigging, or retexturing), the frontend captures tool completion events via `creationsFrom` [meshy/src/provenance.ts:27-61]().

The `createProvenanceWriter` utility ensures multi-profile safety by validating origin ownership (`isForeignOrigin`), sending lightweight ID-only records before transmitting full prompt payloads, and queuing failed or mismatched records for retry upon subsequent profile or connection switches [meshy/src/provenance.ts:70-170]().

Sources: [meshy/src/provenance.ts:1-170]()

---

