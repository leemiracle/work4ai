<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 5 CAD Explorer Viewer · fetched 2026-11-19 -->

# CAD Explorer Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/references/viewer-features.md](skills/cad-viewer/references/viewer-features.md)
- [skills/cad-viewer/scripts/viewer/package.json](skills/cad-viewer/scripts/viewer/package.json)

</details>



The **CAD Explorer Viewer** is a React-based web application built with Vite that serves as the primary visual feedback loop for LLM coding agents and developers. It provides a real-time 3D environment to inspect generated STEP models, DXF drawings, and URDF robot assemblies. The viewer is designed to run locally, typically on port `4178`, allowing agents to "see" the results of their code changes through a hot-reloading catalog system.

The viewer is intentionally read-only regarding the active scan root; it discovers existing files and sidecar assets but does not execute CAD generation or Python scripts itself.

### System Context
The viewer bridges the gap between the **Natural Language Space** (agent prompts) and the **Code Entity Space** (Python generation scripts and binary artifacts).

**Viewer Data Flow**
The following diagram illustrates how the viewer resolves local file entities into visual workspace tabs.

```mermaid
graph TD
    subgraph "Local Filesystem (CAD_DIR)"
        A[".part.step/"] --> B["model.glb"]
        C["gen_urdf.py"] --> D["robot.urdf"]
        E["gen_dxf.py"] --> F["drawing.dxf"]
    end

    subgraph "Vite Dev Server (Port 4178)"
        G["cadCatalogPlugin"] -- "watches" --> A
        G -- "virtual:cad-catalog" --> H["cadManifestStore"]
        J["agent:start"] -- "launches" --> G
    end

    subgraph "React Application (CadWorkspace)"
        I["CadWorkspace.js"] -- "subscribes" --> H
        I -- "upsertTabRecord" --> K["Tab State"]
        K -- "useCadAssets" --> L["Three.js Scene"]
    end
```
Sources: [skills/cad-viewer/references/viewer-features.md:7-13](), [skills/cad-viewer/scripts/viewer/package.json:7]()

---

## 5.1 CadWorkspace: Tabs, Sessions, and Asset Loading
`CadWorkspace` is the root orchestrator of the viewer UI. It manages the lifecycle of workspace tabs and coordinates data fetching via specialized hooks.

*   **Session Management**: Synchronizes the active file and view state with the URL and `sessionStorage`. Per-file state is namespaced by the active scan root using `useCadWorkspaceSession`.
*   **Asset Orchestration**: Handles the asynchronous loading of GLB, DXF, and URDF assets via the `useCadAssets` hook.
*   **Live Reload**: Integrates with the `cadManifestStore` to update the file list and active views when the filesystem changes or when artifacts are regenerated.

For details, see [CadWorkspace: Tabs, Sessions, and Asset Loading](#5.1).

---

## 5.2 CadViewer: 3D Rendering and Interaction
The `CadViewer` component (often wrapped in a render pane) encapsulates the Three.js-based rendering engine. It translates raw geometry data into interactive scenes.

*   **Picking Pipeline**: Implements face, edge, and vertex picking. For STEP files, this utilizes topology attributes to resolve `@cad[...]` references [skills/cad-viewer/references/viewer-features.md:7,19]().
*   **Camera & Transitions**: Supports smooth transitions between perspective and orthographic views using the view sphere [skills/cad-viewer/references/viewer-features.md:17]().
*   **Drawing Overlay**: Allows freehand or surface-projected strokes to be drawn directly on the 3D model for annotation [skills/cad-viewer/references/viewer-features.md:20]().

For details, see [CadViewer: 3D Rendering and Interaction](#5.2).

---

## 5.3 Workbench UI Components
The Workbench provides the interface chrome surrounding the 3D viewport, including sidebars and file-specific sheets.

| Component | Purpose |
| :--- | :--- |
| `FileExplorerSidebar` | Tree view for searching and selecting files/ids/paths [skills/cad-viewer/references/viewer-features.md:18](). |
| `UrdfFileSheet` | Joint sliders and reset pose controls for robot descriptions [skills/cad-viewer/references/viewer-features.md:11,21](). |
| `DxfFileSheet` | 3D flat-pattern viewing for DXF drawings [skills/cad-viewer/references/viewer-features.md:9,21](). |
| `StepFileSheet` | Tree navigation for STEP assembly structures, part visibility, and parameters [skills/cad-viewer/references/viewer-features.md:7,21](). |

For details, see [Workbench UI Components](#5.3).

---

## 5.4 Look Settings and Visual Presets
The viewer features a "Look" system to toggle between different visual styles such as `Workbench`, `Cinematic`, `Terminal`, or `Clay`.

*   **Visual Categories**: Controls materials, edges, background, floor/grid, lighting, and color mode [skills/cad-viewer/references/viewer-features.md:22-23]().
*   **Presets**: Built-in read-only presets (e.g., "System") provide one-click visual overhauls [skills/cad-viewer/references/viewer-features.md:23]().
*   **Persistence**: Customizations are stored in a single "Custom" slot state [skills/cad-viewer/references/viewer-features.md:23]().

For details, see [Look Settings and Visual Presets](#5.4).

---

## 5.5 Vite Plugin and CAD Catalog
The integration between the filesystem and the browser is handled by a custom Vite architecture.

*   **Vite Plugin**: Discovers files and manages the `/__cad/catalog` dev-server endpoint.
*   **Environment Control**: Uses the `CAD_DIR` environment variable to define scanning boundaries.
*   **Hot Reload**: A file-watcher-driven mechanism triggers `cad-catalog:changed` events to refresh the UI.

For details, see [Vite Plugin and CAD Catalog](#5.5).

---

## 5.6 Viewer Backend: Local Filesystem and Vercel Blob
The viewer uses an abstraction layer to fetch assets from different backends.

*   **Local Backend**: Serves files from the local disk during development via the Vite dev server [skills/cad-viewer/scripts/viewer/package.json:7-8]().
*   **STEP Artifacts**: Resolves `.step` files through hidden GLB sidecars (`.part.step/model.glb`) [skills/cad-viewer/references/viewer-features.md:7]().
*   **Hosted Backend**: Supports Vercel Blob for cloud-hosted deployments of the catalog using the `upload-catalog-to-blob.mjs` script.

For details, see [Viewer Backend: Local Filesystem and Vercel Blob](#5.6).

---

## Code Entity Mapping
This diagram bridges the visual components to the underlying library logic and file formats.

```mermaid
graph LR
    subgraph "UI Components"
        CW["CadWorkspace"]
        CV["CadViewer"]
        UFS["UrdfFileSheet"]
        DFS["DxfFileSheet"]
    end

    subgraph "Logic & Parsers"
        CV -- "renders" --> GLB["model.glb"]
        UFS -- "parses" --> URDF[".urdf XML"]
        DFS -- "extrudes" --> DXF[".dxf Path"]
    end

    subgraph "State & Assets"
        CW --> UA["useCadAssets"]
        CW --> US["useCadWorkspaceSession"]
        CW --> CMS["cadManifestStore"]
    end
```
Sources: [skills/cad-viewer/references/viewer-features.md:7-13,21]()

---

