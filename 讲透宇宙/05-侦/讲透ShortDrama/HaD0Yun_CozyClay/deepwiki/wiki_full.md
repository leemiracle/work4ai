# Page: CozyClay Overview

# CozyClay Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/index.html
- index.html
- package.json
- src/App.jsx
- src/styles.css

</details>



CozyClay is a browser-based 3D staging and previsualization (previs) studio designed for blocking scenes, posing characters, and authoring camera moves. Built with **Three.js** and **React Three Fiber**, it provides a high-performance editing environment that follows industry-standard 3D editor conventions (such as the Unity-style W/E/R gizmo and WASD camera flight) without requiring a desktop installation [README.md:26-32]().

The system integrates character posing, timeline-based shot authoring, and a bridge to the **ARDY** motion generation engine, allowing users to move from rough blocking to generated AI video within a single unified workspace [README.md:40-45]().

## System Architecture

CozyClay is structured as a single-page application (SPA) that manages a complex 3D state through a React-based UI layer and a high-performance Three.js rendering loop. The application uses a "demand-mode" render loop to conserve resources when the scene is static [src/use-render-activity.js:1-20]().

### Bridge: Natural Language to Code Entity Space

The following diagram maps the high-level user concepts to the primary code entities and files that implement them:

**Core System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Scene Objects & Props"]
        B["Timeline & Shots"]
        C["Character Posing (IK)"]
        D["Dual Viewport"]
    end

    subgraph "Code Entity Space"
        A1["scene-objects.js"]
        A2["createSceneObject()"]
        B1["cuts.js"]
        B2["Timeline.jsx"]
        C1["ik.js"]
        C2["PoseHandles"]
        D1["DualRender"]
        D2["dualview.jsx"]
    end

    A --- A1
    A1 --> A2
    B --- B2
    B2 --> B1
    C --- C2
    C2 --> C1
    D --- D2
    D2 --> D1
```
Sources: [src/scene-objects.js:43-50](), [src/ardy/timeline.jsx:12-15](), [src/cuts.js:115-125](), [src/ardy/ik.js:82-99](), [src/dualview.jsx:17-18]()

## Major Subsystems

CozyClay is composed of several interdependent subsystems that manage the lifecycle of a 3D production:

### 1. Scene and Object Management
The studio maintains a hierarchy of scene objects (characters, props, lights) that can be manipulated using a standard 3D gizmo. State is persisted locally, and every mutation is tracked by a transaction-based history store for robust undo/redo support.
*   **Key Entities:** `createSceneObject` [src/scene-objects.js:43](), `createSceneHistoryStore` [src/scene-history.js:51]().
*   For details, see [Scene Management](#2).

### 2. Viewport and Manipulation
The 3D environment features a dual-viewport layout, typically splitting the screen between a "Shot View" (what the camera sees) and a "Plan/Poser View" (for staging). It implements standard 3D controls including orbit, fly, and pan.
*   **Key Entities:** `DualRender` [src/dualview.jsx:17](), `ObjectGizmo` [src/object-gizmo.jsx:66](), `FlyControls` [src/controls.jsx:14]().
*   For details, see [3D Viewport and Object Manipulation](#3).

### 3. Character Posing and Animation
Characters are posed using an Inverse Kinematics (IK) system. The studio supports capturing poses, sequencing them on a timeline, and playing back motion clips in the `.npz` format.
*   **Key Entities:** `resolveIkRig` [src/ardy/ik.js:91](), `applyMotionFrame` [src/ardy/playback.js:10](), `PoseStudioPanel` [src/posestudio.jsx:81]().
*   For details, see [Character Posing and Animation](#4).

### 4. Timeline and Shot Authoring
The timeline manages multi-track data, including motion prompts, IK keyframes, and camera shots. It handles the scheduling of camera rails and follow-logic for dynamic shots.
*   **Key Entities:** `Timeline` [src/ardy/timeline.jsx:12](), `cameraAtFrame` [src/cuts.js:115](), `resolveRailSchedule` [src/camera-rail-schedule.js:37]().
*   For details, see [Timeline and Shot Authoring](#5).

### 5. ARDY and AI Generation
CozyClay acts as a frontend for the ARDY motion engine and various AI video providers. It compiles 3D scene data into "Shot Specs" for external generation services.
*   **Key Entities:** `ardyGenerate` [src/ardy/client.js:7](), `useGeneration` [src/generation/use-generation.js:55](), `composePrompt` [src/shot.js:109]().
*   For details, see [ARDY Motion Generation](#6) and [AI Video Generation](#7).

## Application Data Flow

The following diagram illustrates how user input flows through the UI to update the 3D scene and trigger external generation.

**Data Flow Architecture**
```mermaid
graph LR
    [User Input] --> UI["React Components (Hierarchy, Inspector, Timeline)"]
    UI --> Store["Scene History Store (Undo/Redo)"]
    Store --> State["Scene State (Objects, Shots, Poses)"]
    State --> R3F["React Three Fiber / Three.js"]
    R3F --> Canvas["WebGL Canvas (DualRender)"]
    
    State -.-> Bridge["ARDY Bridge / Generation Client"]
    Bridge -.-> AI["External AI Services (Runway, Kling, etc.)"]
```
Sources: [src/App.jsx:1-125](), [src/scene-history.js:51-52](), [src/dualview.jsx:17-18](), [src/generation/use-generation.js:55]()

## Getting Started & Architecture
For technical details on setting up the development environment, using the CLI, or understanding the internal React + Three.js stack, refer to the following child pages:
*   [Getting Started](#1.1) — Installation, CLI usage, and local server setup.
*   [Application Architecture](#1.2) — The render loop, panel layout, and Unity-style editor patterns.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .npmignore
- README.md
- app/index.html
- bin/cozyclay.mjs
- index.html
- package-lock.json
- package.json
- test/generation/verify-runway-provider.mjs
- tools/dev-full.mjs
- vite.config.js

</details>



CozyClay is a browser-based 3D staging studio designed for previs (previsualization). It allows users to block scenes, pose characters, and author camera moves within a local workspace that follows Unity-style editor conventions. The system is distributed as a prebuilt studio that can be run with zero installation via `npx`, or cloned for local development.

### System Overview Diagram

This diagram illustrates the relationship between the distribution model, the local server, and the browser environment.

"System Distribution and Runtime"
```mermaid
graph TD
    subgraph "Local Environment"
        [npx_cozyclay] -- "spawns" --> [bin/cozyclay.mjs]
        [bin/cozyclay.mjs] -- "serves" --> [dist_assets]
        [bin/cozyclay.mjs] -- "proxies /ardy" --> [ARDY_Bridge]
        
        subgraph "Browser (Chromium)"
            [dist_assets] -- "loads" --> [React_Three_Fiber_App]
            [React_Three_Fiber_App] -- "HTTP /ardy" --> [bin/cozyclay.mjs]
        end
    end

    subgraph "Remote Machine (Optional)"
        [ARDY_Bridge] -- "SSH / Python" --> [ARDY_Generation_Scripts]
    end

    style [npx_cozyclay] stroke-dasharray: 5 5
```
Sources: [README.md:26-32](), [bin/cozyclay.mjs:17-23](), [bin/cozyclay.mjs:105-120]()

## Setup and Distribution

CozyClay is distributed primarily through npm. The package includes a prebuilt version of the studio in the `dist/` directory, allowing it to run without a local compilation step.

### CLI Usage (`npx cozyclay`)
The entry point for users is the `cozyclay` command, defined in `package.json` [package.json:52-54](). Running `npx cozyclay` executes `bin/cozyclay.mjs`, which performs the following:
1.  **Static File Server**: Serves the prebuilt studio from the `dist/` folder [bin/cozyclay.mjs:26-27]().
2.  **MIME Mapping**: Maps file extensions (e.g., `.wasm`, `.fbx`, `.npz`) to correct Content-Types [bin/cozyclay.mjs:30-45]().
3.  **Bridge Proxy**: Forwards requests from the browser's `/ardy` endpoint to the local ARDY sidecar on port 5181 [bin/cozyclay.mjs:105-112]().
4.  **Process Supervision**: Ties the lifetime of the ARDY bridge to the CLI process [bin/cozyclay.mjs:12-16]().

**Command Line Options:**
| Flag | Description | Default |
| --- | --- | --- |
| `--port <number>` | Port to serve the studio UI. | `5180` |
| `--host <address>` | Host address to bind to. | `127.0.0.1` |
| `--no-ardy` | Disables the motion-generation sidecar. | `false` |
| `--no-open` | Prevents the CLI from automatically opening the browser. | `false` |

Sources: [bin/cozyclay.mjs:47-70](), [bin/cozyclay.mjs:79-89](), [package.json:52-54]()

## Development Environment

For contributors, the repository supports a full development workflow using Vite and a process supervisor.

### Development Scripts
| Script | Command | Purpose |
| --- | --- | --- |
| `npm run dev` | `node tools/dev-full.mjs` | Starts the Vite dev server and the ARDY bridge side-by-side [package.json:6]() |
| `npm run dev:ui` | `vite` | Starts only the React/Three.js UI without backend services [package.json:7]() |
| `npm run build` | `vite build` | Compiles the studio into the `dist/` directory [package.json:8]() |
| `npm run test:history` | `node test/verify-history.mjs` | Validates the undo/redo transaction store [package.json:11]() |

### Process Orchestration
`tools/dev-full.mjs` uses `tools/process-supervisor.mjs` to manage the lifecycle of the Vite server and the ARDY bridge. It ensures that if one process crashes, the other is terminated cleanly using `terminateOwned` [tools/dev-full.mjs:13-26]().

Sources: [package.json:5-39](), [tools/dev-full.mjs:1-29]()

## Environment Variables

CozyClay uses environment variables to configure connectivity to external generation services.

| Variable | Description |
| --- | --- |
| `CCLAY_ARDY_HOST` | The SSH connection string (e.g., `user@gpu-box`) for the machine running ARDY [README.md:67-68](). |
| `CCLAY_ARDY_BRIDGE_URL` | Overrides the default bridge URL (`http://127.0.0.1:5181`) [vite.config.js:5-6](). |
| `COZYCLAY_BRIDGE_PORT` | Sets the port for the local bridge sidecar [bin/cozyclay.mjs:28](). |

Sources: [README.md:67-68](), [vite.config.js:5-6](), [bin/cozyclay.mjs:28]()

## Browser Requirements

The studio is built for **Chromium-based browsers** [README.md:51](). It relies on several modern web technologies:
*   **WebGL 2.0**: For rendering the 3D viewport via Three.js [app/index.html:49]().
*   **WebWorkers**: Used for heavy computations like IK solving and NPZ decoding.
*   **Service Workers**: The PWA implementation uses `sw.js` for offline asset caching [app/index.html:16]().

### Data Flow: CLI to Viewport

"Startup Data Flow"
```mermaid
sequenceDiagram
    participant CLI as "bin/cozyclay.mjs"
    participant Vite as "Vite Dev Server"
    participant Browser as "Chromium Browser"
    participant Bridge as "tools/ardy/bridge.mjs"

    CLI->>Bridge: spawnOwned()
    CLI->>Vite: spawnOwned()
    Browser->>Vite: GET /app/index.html
    Vite-->>Browser: main.jsx + Assets
    Browser->>CLI: POST /ardy/health (via Proxy)
    CLI->>Bridge: Forward to :5181
    Bridge-->>Browser: HTTP 200 (Ready)
```
Sources: [bin/cozyclay.mjs:105-120](), [tools/dev-full.mjs:13-16](), [app/index.html:54]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/App.jsx
- src/dualview.jsx
- src/object-gizmo.jsx
- src/styles.css
- src/use-render-activity.js
- test/verify-layout.mjs

</details>



CozyClay is built on a modern web-based 3D stack that implements a professional "Unity-style" editor pattern. It leverages **React** for the application shell and UI, **Three.js** for 3D rendering, and **React Three Fiber (R3F)** to bridge the two. The architecture is designed for high-performance shot blocking, character posing, and AI-assisted motion generation.

## The Technology Stack

The application follows a declarative-meets-imperative model. React manages the complex state of the scene hierarchy, timeline, and inspector, while R3F handles the lifecycle of 3D objects within the WebGL context.

### Key Components
*   **React + R3F**: The core framework for the editor UI and scene graph management [src/App.jsx:2-3]().
*   **Three.js**: Used for low-level math, geometry, and rendering logic, particularly in custom shaders and IK solvers [src/dualview.jsx:3-4](), [src/ardy/ik.js:4]().
*   **Dual Viewport System**: A custom rendering pipeline that allows simultaneous "Shot" and "Plan" views [src/dualview.jsx:8-13]().

### System Overview Diagram
This diagram maps high-level system concepts to their specific code entities.

```mermaid
graph TD
    subgraph "UI Layer (React)"
        App["App.jsx"]
        Timeline["Timeline.jsx"]
        Hierarchy["HierarchyPanel.jsx"]
        Inspector["Inspector (ui.jsx)"]
    end

    subgraph "3D Rendering (R3F/Three.js)"
        DualRender["DualRender (dualview.jsx)"]
        ObjectGizmo["ObjectGizmo.jsx"]
        Room["Room.jsx"]
        StageLights["StageLights (room.jsx)"]
    end

    subgraph "State & Logic"
        History["scene-history.js"]
        SceneDoc["scenes.js"]
        IK["ik.js"]
        Cuts["cuts.js"]
    end

    App --> DualRender
    App --> Timeline
    App --> Hierarchy
    App --> Inspector
    DualRender --> ObjectGizmo
    App --> History
    App --> SceneDoc
    App --> IK
    App --> Cuts
```
**Sources**: [src/App.jsx:12-65](), [src/dualview.jsx:112](), [src/scene-history.js:1-10]()

---

## Unity-Style Editor Pattern

CozyClay adopts several interaction patterns familiar to users of game engines like Unity or DCC tools like Blender.

### 1. The Inspector & Hierarchy
The **HierarchyPanel** provides a tree-view of the scene, including characters, rigs, and props [src/hierarchy-panel.jsx:1-10](). Selecting an item updates the **Inspector**, which exposes `Vector3Row` components for transform manipulation and `Slider` components for specific properties [src/ui.jsx:100]().

### 2. Object Gizmo
The `ObjectGizmo` component provides axis-aligned handles for translation, rotation, and scaling [src/object-gizmo.jsx:8-12](). 
*   **Picking**: Unlike standard R3F events, picking is handled via custom raycasting against invisible "fat" proxy volumes to ensure reliability even in letterboxed views [src/object-gizmo.jsx:15-19]().
*   **Constant Scaling**: The gizmo maintains a consistent screen size regardless of camera distance using a `SCREEN_SCALE` factor [src/object-gizmo.jsx:92-94]().

### 3. Dual-Viewport Layout
The `DualRender` component manages two distinct views within a single WebGL canvas using the `gl.scissor` API [src/dualview.jsx:8-13]().
*   **Shot View**: The cinematic output, locked to `SHOT_ASPECT` (16:9) [src/dualview.jsx:26]().
*   **Plan View**: A top-down orthographic view for spatial blocking [src/dualview.jsx:27-28]().

**Sources**: [src/object-gizmo.jsx:1-44](), [src/dualview.jsx:1-28](), [src/hierarchy-panel.jsx:1-10]()

---

## Demand-Mode Render Loop

To optimize performance and battery life, CozyClay uses a **demand-mode** render loop rather than a continuous 60fps loop. The renderer only draws when state changes or user interaction occurs.

### Implementation
The `useRenderActivity` hook tracks interaction triggers like pointer movement, keyboard inputs (WASD/QE), and UI scrubbing [src/use-render-activity.js:23-31]().

*   **Invalidation**: R3F's `invalidate` function is called to request a new frame [src/dualview.jsx:113]().
*   **Activity Detection**: Continuous activity (like flying the camera) is tracked via `hasContinuousRenderActivity` [src/use-render-activity.js:13-15]().

```mermaid
sequenceDiagram
    participant User
    participant ActivityHook as use-render-activity.js
    participant App as App.jsx
    participant R3F as React Three Fiber
    
    User->>ActivityHook: PointerDown / KeyDown
    ActivityHook->>App: setInteractive(true)
    App->>R3F: invalidate()
    R3F->>User: Render Frame
    User->>ActivityHook: PointerUp / KeyUp
    ActivityHook->>App: setInteractive(false) (after 180ms pulse)
```
**Sources**: [src/use-render-activity.js:1-96](), [src/dualview.jsx:113-125]()

---

## Data Flow and Panel Integration

The application state flows primarily through a set of custom stores and React context providers.

| Panel | Primary Data Source | Key Functions/Classes |
| :--- | :--- | :--- |
| **Hierarchy** | `SCENES_STORAGE_KEY` | `buildHierarchyNodes` |
| **Inspector** | `selectedHierarchyId` | `updateSceneObject`, `updateCameraBlock` |
| **Timeline** | `shotDocument` | `addShotAtFrame`, `cutAtFrame`, `resizeShot` |
| **Viewport** | `DualRender` | `shotCamRef`, `planCamRef`, `GIZMO_LAYER` |

### Interaction Logic
1.  **Selection**: Clicking an object in the `HierarchyPanel` or via `ObjectGizmo` picking updates the global selection state in `App.jsx`.
2.  **Transformation**: Dragging a gizmo handle calls `onChange`, which triggers `updateSceneObject` [src/scene-objects.js:49]() and records the change in the `sceneHistoryStore` [src/scene-history.js:51]().
3.  **Layout Persistence**: The workspace configuration (sidebar width, timeline height, inset collapse state) is persisted via `WORKSPACE_LAYOUT_KEY` in `localStorage` [test/verify-layout.mjs:16-23]().

**Sources**: [src/App.jsx:40-65](), [src/scene-objects.js:40-50](), [test/verify-layout.mjs:16-45]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/history.js
- src/room.jsx
- src/scene-history.js
- src/scene-objects.js
- src/scenes.js
- test/verify-history.mjs
- test/verify-scene-objects.mjs
- test/verify-scenes.mjs

</details>



Scene management in CozyClay handles the lifecycle of 3D objects, the persistence of multi-scene documents, and a transaction-based undo/redo system. The system is designed to separate pure state logic from the React/Three.js rendering layers, ensuring that scene data can be validated, migrated, and manipulated predictably.

### System Overview

The state is organized into three primary layers:
1.  **Document Layer**: Manages a collection of scenes, the active scene selection, and persistence to `localStorage`.
2.  **Scene Layer**: Contains the "department envelopes" for a single set, including the `shotDocument` (camera/timeline), `stage` (actor positions), and `objects` (props).
3.  **Object Layer**: Defines the individual props, their geometry metadata, and transform math.

The following diagram maps the logical concepts to their corresponding code entities:

**Scene Management Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Document["Document (The Project)"]
        Scene["Scene (The Set)"]
        Prop["Prop (3D Object)"]
        History["Undo/Redo History"]
    end

    subgraph "Code Entity Space"
        SD["createSceneDocument()"]
        S["createScene()"]
        SO["createSceneObject()"]
        SHS["createSceneHistoryStore()"]
        
        SD -->|contains| S
        S -->|contains| SO
        S -.->|tracked by| SHS
    end

    [src/scenes.js:141-144]()
    [src/scenes.js:98-100]()
    [src/scene-objects.js:92-118]()
    [src/scene-history.js:23-25]()

    Sources: [src/scenes.js:1-100](), [src/scene-objects.js:1-118](), [src/scene-history.js:1-25]()
```

---

### Scene Objects and Props
Objects are the individual elements placed within the `Room` environment. Each object carries a `renderer` type (e.g., "cube", "chair", "car"), transform data (position, rotation, scale), and metadata like `footprint` and `height` [src/scene-objects.js:11-17](). 

The `OBJECT_LIBRARY` defines the available catalog, ranging from basic primitives to complex set pieces [src/scene-objects.js:59-69](). All object transformations are routed through pure math functions like `translatePatch`, `rotatePatch`, and `scalePatch` to ensure consistency between the 3D Gizmo and the Inspector UI [src/scene-objects.js:7-9]().

For detailed coverage of the object lifecycle, snapping, and transform math, see **[Scene Objects and Props](#2.1)**.

**Sources:** [src/scene-objects.js:1-131](), [src/room.jsx:30-51]()

---

### Multi-Scene Documents and Persistence
CozyClay supports multiple scenes within a single project. The `scenes.js` module provides a pure functional API for creating, duplicating, and renaming scenes [src/scenes.js:1-3](). Persistence is handled via `localStorage` using versioned keys like `cozyclay.scenes.v2` [src/scenes.js:6-9]().

A robust migration and repair system is implemented in `readSceneDocument` and `repairDocument` to handle legacy data (v1 to v2) and quarantine corrupt payloads [src/scenes.js:158-169]().

For details on storage keys, schema migration, and the scene envelope, see **[Multi-Scene Documents and Persistence](#2.2)**.

**Sources:** [src/scenes.js:5-21](), [src/scenes.js:107-128](), [src/scenes.js:158-180]()

---

### Undo/Redo History Store
The `createSceneHistoryStore` acts as the single mutation owner for scene objects [src/scene-history.js:1-4](). It uses a transaction-based approach to group complex interactions (like a mouse drag on a gizmo) into a single history entry.

**History Transaction Lifecycle**
```mermaid
sequenceDiagram
    participant P as Producer (Gizmo/Inspector)
    participant S as SceneHistoryStore
    participant H as history.js (Stack)

    P->>S: begin(owner, cancel)
    Note over S: settle() previous if open
    loop Streamed Updates
        P->>S: applyIn(token, fn)
        S->>S: emit(nextObjects)
    end
    P->>S: end(token, { commit: true })
    S->>H: pushHistory(history, objects)
    H-->>S: return new stack
```

The system supports four producer classes:
1.  **Gizmo**: Viewport 3D manipulation.
2.  **Plan Board**: Top-down 2D manipulation.
3.  **Inspector Scrubs**: Continuous numeric slider updates.
4.  **Atomic Changes**: One-shot actions like deleting an object or changing a color.

For details on the transaction lifecycle, coalescing, and the `HISTORY_LIMIT`, see **[Undo/Redo History Store](#2.3)**.

**Sources:** [src/scene-history.js:23-125](), [src/history.js:1-47](), [test/verify-history.mjs:100-144]()

---

# Page: Scene Objects and Props

# Scene Objects and Props

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/object-catalog.jsx
- src/props.jsx
- src/room.jsx
- src/scene-objects.js
- test/verify-scene-objects.mjs

</details>



Scene objects represent the physical entities placed within the 3D environment to facilitate shot blocking. The system manages the entire lifecycle of these objects, from creation via a predefined library to persistent storage and real-time transform manipulation.

## Object Lifecycle and Data Model

Every object in a CozyClay scene is defined by a plain JavaScript object that serves as the single source of truth for both the 3D renderer and the UI inspector `[src/scene-objects.js:11-18]`.

### The Scene Object Schema
| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier (e.g., "cube-2") `[src/scene-objects.js:100-100]`. |
| `name` | `string` | Human-readable label (e.g., "Cube 2") `[src/scene-objects.js:97-97]`. |
| `renderer` | `string` | The component key used in `props.jsx` (e.g., "chair") `[src/scene-objects.js:104-104]`. |
| `x, y, z` | `number` | Position in meters. `y` is height above the deck `[src/scene-objects.js:14-16]`. |
| `rot, rotX, rotZ` | `number` | Euler angles in degrees (Yaw, Pitch, Roll) `[src/scene-objects.js:15-17]`. |
| `scaleX, Y, Z` | `number` | Scaling factors (minimum 0.1) `[src/scene-objects.js:37-37]`. |
| `color` | `string` | Hex color code `[src/scene-objects.js:114-114]`. |
| `footprint` | `object` | `{ width, depth }` in meters for plan-board logic `[src/scene-objects.js:13-13]`. |

### Creation Flow
New objects are instantiated via `createSceneObject` `[src/scene-objects.js:92-92]`. This function ensures unique naming by checking against `existing` objects and clamps the initial placement within the room's boundaries `[src/scene-objects.js:95-107]`.

**Natural Language to Code Entity Space: Creation**
```mermaid
graph TD
    User["User selects 'Add Object'"] --> Catalog["CatalogueEntries (src/object-catalog.jsx)"]
    Catalog --> OnPick["onPick(kind)"]
    OnPick --> CreateFunc["createSceneObject (src/scene-objects.js)"]
    CreateFunc --> Lib["OBJECT_LIBRARY (src/scene-objects.js)"]
    CreateFunc --> NewObj["New Scene Object Record"]
    NewObj --> History["History Store Update"]
```
Sources: `[src/object-catalog.jsx:54-73]`, `[src/scene-objects.js:59-69]`, `[src/scene-objects.js:92-118]`

## The Object Library (OBJECT_LIBRARY)

The `OBJECT_LIBRARY` defines the available props, categorized into "Primitives" (Unity-style grey-boxing shapes) and "Set pieces" (pre-built clay maquettes) `[src/scene-objects.js:59-69]`.

*   **Primitives:** Cube, Sphere, Capsule, Cylinder, Cone, Plane. These default to `GREY_BOX` (`#c2c6c8`) to signify they are placeholders `[src/scene-objects.js:58-65]`.
*   **Set Pieces:** Chair, Car, Small-Plane. These maintain distinct clay colors (e.g., `#d98770` for the car) to represent their specific identity `[src/scene-objects.js:66-68]`.

Sources: `[src/scene-objects.js:58-69]`, `[src/props.jsx:179-182]`

## Transform Math and Constraints

To ensure consistency between the 3D Gizmo and the Inspector UI, all transform modifications pass through centralized "patch" functions in `src/scene-objects.js`.

### Constraints and Snapping
*   **Room Limits:** Objects are restricted to a 24x24m area (`ROOM_LIMIT` = 11m from origin) `[src/scene-objects.js:34-35]`.
*   **Verticality:** Height (`y`) is clamped between 0 (floor) and 6m (ceiling) `[src/scene-objects.js:36-36]`.
*   **Angle Wrapping:** Rotations are normalized to the `[-180, 180)` range using `wrapAngle` `[src/scene-objects.js:42-42]`.
*   **Snapping:** The `snapTo` function rounds values to specific increments (e.g., 0.05m for translation) and fixes floating-point precision issues using `.toFixed(4)` `[src/scene-objects.js:47-47]`.

### Patch Functions
| Function | Logic |
| :--- | :--- |
| `translatePatch` | Applies absolute delta from drag start, snaps to 5cm grid `[src/scene-objects.js:231-237]`. |
| `rotatePatch` | Handles Yaw/Pitch/Roll, snaps to 15° detents `[src/scene-objects.js:249-258]`. |
| `scalePatch` | Multiplies dimensions by a scale factor, clamped to `[0.1, 100]` `[src/scene-objects.js:275-281]`. |
| `dropToSurfacePatch` | Calculates `y` offset based on `objectSize` to place the object flush on the floor `[src/scene-objects.js:300-304]`. |

Sources: `[src/scene-objects.js:121-131]`, `[src/scene-objects.js:231-285]`, `[test/verify-scene-objects.mjs:114-123]`

## Footprints and Placement

The `footprint` property (width/depth) is used primarily by the **Plan Board** to render the object's 2D representation and calculate collisions or selection areas `[src/scene-objects.js:13-16]`.

When a new object is created, the `placementInFront` utility determines the drop location based on the camera's current viewport. It typically lands the object 2.6 meters "down the lens" to ensure it is immediately visible to the user `[test/verify-scene-objects.mjs:99-101]`.

Sources: `[src/scene-objects.js:306-311]`, `[test/verify-scene-objects.mjs:99-106]`

## The Room Environment

The `Room` component provides the spatial context necessary for AI video generation models to understand enclosure and depth `[src/room.jsx:4-7]`.

### Architectural Components
*   **Floor:** A 24x24m plane at `y=0` `[src/room.jsx:18-36]`.
*   **Walls:** Two perpendicular walls (Back and Side) create a corner. This provides a horizon line and depth cues without boxing in the camera `[src/room.jsx:38-45]`.
*   **Skirting:** Decorative baseboards added at the wall-floor junction for visual grounding `[src/room.jsx:21-28]`.
*   **StageLights:** A three-point lighting rig (Key, Fill, Rim) plus hemisphere and ambient lights, tuned to make clay maquettes readable from any angle `[src/room.jsx:54-64]`.

**Natural Language to Code Entity Space: Scene Layout**
```mermaid
graph LR
    subgraph "Visual Environment (src/room.jsx)"
        Room["Room Component"]
        Room --> Floor["mesh (planeGeometry)"]
        Room --> Walls["mesh (planeGeometry) x2"]
        Room --> Lights["StageLights (directional/hemisphere)"]
    end
    subgraph "Object Representation (src/props.jsx)"
        Props["Scene Objects"]
        Props --> Primitives["Primitive (Cube/Sphere/...)"]
        Props --> SetPieces["Car / Chair / SmallPlane"]
    end
    Room --- Props
```
Sources: `[src/room.jsx:30-64]`, `[src/props.jsx:44-176]`

## Implementation Details

### Scene Update Data Flow
Updates are immutable. The `updateSceneObject` function maps over the existing object array, returning a new array only if a valid change is detected `[src/scene-objects.js:133-154]`.

1.  **Validation:** Numeric inputs are checked for `isFinite` `[src/scene-objects.js:141-141]`.
2.  **Limiting:** Values are passed through `TRANSFORM_LIMITS` `[src/scene-objects.js:142-142]`.
3.  **Equality Check:** If the bounded value matches the current value, the update is skipped to prevent unnecessary re-renders `[src/scene-objects.js:143-143]`.

### Hierarchy Integration
Objects are mapped to the hierarchy tree using `sceneObjectHierarchyId`, which prefixes IDs with `object:` to distinguish them from other scene nodes like cameras or lights `[src/scene-objects.js:79-85]`.

Sources: `[src/scene-objects.js:133-155]`, `[src/scene-objects.js:79-85]`, `[test/verify-scene-objects.mjs:66-72]`

---

# Page: Multi-Scene Documents and Persistence

# Multi-Scene Documents and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- .gitignore
- public/demo/walk-then-stop.npz
- src/scenes.js
- test/verify-scenes.mjs

</details>



CozyClay implements a multi-scene document model where each "Scene" acts as a top-level container for a specific set, including its objects, timeline data, and actor configurations. Persistence is handled through a versioned JSON schema stored in `localStorage`, featuring a robust migration and quarantine mechanism to ensure data integrity across application updates.

## Scene Document Structure

A scene document is an "envelope" that wraps three distinct sub-departments of data. The `scenes.js` module treats these sub-departments as opaque payloads, meaning it manages their storage and duplication without validating their internal schemas.

| Entity | Code Symbol | Purpose |
| :--- | :--- | :--- |
| **Document** | `createSceneDocument` | The root object containing the version, list of scenes, and the active scene ID. |
| **Scene** | `createScene` | A single container holding `objects`, `shotDocument`, and `stage`. |
| **Objects** | `scene.objects` | An array of 3D objects (props) and their transforms. |
| **Shot Document** | `scene.shotDocument` | The timeline, camera blocks, and keyframe data. |
| **Stage** | `scene.stage` | Actor-specific state: positions, visibility, and assigned poses. |

### The Stage Schema
The `stage` represents the global state of actors (Character A and B) within a specific scene. It includes coordinates, rotations, and metadata like the aspect ratio.

```javascript
// src/scenes.js:11-21
export const DEFAULT_SCENE_STAGE = Object.freeze({
	charA: Object.freeze({ x: 0, z: 0, rot: 0 }),
	charB: Object.freeze({ x: 1.15, z: 0.1, rot: -14 }),
	showB: false,
	poseA: null,
	poseB: null,
	hasCharSheet: false,
	shotAspect: "16:9",
	subject: "a young woman in a tan coat",
	subject2: "a man in a dark coat",
});
```

Sources: [src/scenes.js:1-21](), [src/scenes.js:98-100](), [src/scenes.js:141-144]()

## Implementation and Data Flow

The system uses a pure functional approach for manipulating scene lists. Functions like `addScene`, `duplicateScene`, and `renameScene` return new arrays to maintain immutability, which is critical for React state integration.

### Logic for Unique Identifiers and Names
To prevent collisions when duplicating or creating scenes:
1.  **ID Generation**: `uniqueId` uses a combination of `Date.now().toString(36)` and a local `sceneSequence` counter [src/scenes.js:70-76]().
2.  **Name Generation**: `uniqueName` checks for existing names (case-insensitive and normalized). If a conflict exists, it appends a numeric suffix or increments an existing one (e.g., "Kitchen" -> "Kitchen 2") [src/scenes.js:78-96]().

### Scene Duplication (Deep Cloning)
Duplication requires a deep clone to ensure that mutating a duplicate does not contaminate the source scene. The `cloneValue` function [src/scenes.js:29-51]() recursively copies objects and arrays while handling `WeakMap` references to preserve internal circularity if present.

### Data Flow Diagram: Scene Creation to Persistence

```mermaid
graph TD
    subgraph "Logic Layer (src/scenes.js)"
        A["createScene()"] --> B["uniqueId()"]
        A --> C["uniqueName()"]
        A --> D["createSceneStage()"]
        
        E["addScene(scenes)"] --> A
        F["duplicateScene(scenes, index)"] --> G["cloneValue(source)"]
    end

    subgraph "Persistence Layer"
        H["serializeSceneDocument(doc)"] --> I["JSON.stringify()"]
        I --> J[("localStorage: cozyclay.scenes.v2")]
        
        K[("localStorage")] --> L["readSceneDocument()"]
        L --> M["repairDocument()"]
        M --> N["repairScene()"]
    end

    G -.-> F
    N -.-> O["Validated Document State"]
```
Sources: [src/scenes.js:29-51](), [src/scenes.js:70-96](), [src/scenes.js:107-115](), [src/scenes.js:141-144]()

## Version Migration and Quarantine

CozyClay utilizes a versioned storage system (`v1` to `v2`). When the application loads, it attempts to read the current version key. If it fails or finds legacy data, it triggers a migration.

### Migration (v1 → v2)
The `readSceneDocument` function handles the transition from the legacy single-scene format to the multi-scene format:
-   **V1 Structure**: Global `stage` and `objects`.
-   **V2 Structure**: A `scenes` array where each scene has its own `stage` and `objects`.
-   **Logic**: During migration, the old global `stage` is copied into every migrated scene to ensure the user's view remains consistent [src/scenes.js:158-169]().

### Quarantine Mechanism
If a document fails to parse or is severely corrupted, the system moves the raw string into a "quarantine" key (`cozyclay.scenes.v2.quarantine`) and initializes a fresh document. This prevents a crash loop while allowing technical users to recover data from the browser console [src/scenes.js:179-195]().

### Storage Keys
| Key | Usage |
| :--- | :--- |
| `cozyclay.scenes.v2` | Primary storage for Multi-Scene documents. |
| `cozyclay.scenes.v2.quarantine` | Storage for corrupted payloads. |
| `cozyclay.scenes.v1` | Legacy multi-scene (pre-release). |
| `cozyclay.scene.v1` | Legacy single-scene document. |

Sources: [src/scenes.js:5-9](), [src/scenes.js:158-177](), [src/scenes.js:179-195]()

## Key Functions Reference

| Function | File | Description |
| :--- | :--- | :--- |
| `createSceneStage` | `src/scenes.js` | Merges a partial stage object with defaults, ensuring all required actor properties exist. |
| `duplicateScene` | `src/scenes.js` | Deep clones a scene's `objects`, `shotDocument`, and `stage` using `cloneValue`. |
| `repairScene` | `src/scenes.js` | Validates a scene record during loading; filters out null objects and ensures unique names. |
| `readSceneDocument` | `src/scenes.js` | The entry point for loading; handles `localStorage` access, JSON parsing, and version migration. |
| `serializeSceneDocument` | `src/scenes.js` | Converts the document state to a JSON string for storage. |

### Entity Mapping: Natural Language to Code

```mermaid
classDiagram
    class SceneDocument {
        +Number version
        +String activeSceneId
        +Array scenes
    }
    class Scene {
        +String id
        +String name
        +Array objects
        +Object shotDocument
        +Object stage
    }
    class Stage {
        +Object charA
        +Object charB
        +Boolean showB
        +String shotAspect
    }

    SceneDocument "1" *-- "many" Scene : contains
    Scene "1" *-- "1" Stage : defines actors
    
    note for SceneDocument "Storage Key: SCENES_STORAGE_KEY"
    note for Scene "Created via: createScene()"
    note for Stage "Defaults: DEFAULT_SCENE_STAGE"
```
Sources: [src/scenes.js:5-21](), [src/scenes.js:98-100](), [src/scenes.js:141-144]()

---

# Page: Undo/Redo History Store

# Undo/Redo History Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/history.js
- src/scene-history.js
- test/verify-history.mjs

</details>



The Undo/Redo History Store is the central mutation authority for scene objects in CozyClay. It implements a transaction-based system that allows continuous interactions (like dragging a 3D gizmo or scrubbing a slider) to be treated as a single undoable entry, while also supporting discrete atomic changes.

The system is split into two layers:
1.  **`history.js`**: Pure functional primitives for stack management and transaction coordination [src/history.js:1-90]().
2.  **`scene-history.js`**: The stateful store that manages the scene object array, orchestrates the lifecycle, and emits updates to the UI [src/scene-history.js:1-125]().

## System Architecture

The store ensures that the `present` state of the history stack is always reference-equal to the live `objects` array whenever no transaction is actively being applied [src/scene-history.js:19-22]().

### Data Flow Diagram

This diagram maps the natural language lifecycle to the internal code entities and state transitions.

```mermaid
graph TD
    subgraph "Producer Classes"
        G["ObjectGizmo"]
        P["PlanBoard"]
        I["Inspector Scrubs"]
        A["Atomic Changes (Hierarchy/Delete)"]
    end

    subgraph "SceneHistoryStore (scene-history.js)"
        CREATE["createSceneHistoryStore()"]
        BEGIN["begin(owner, cancel)"]
        APPLY["applyIn(token, fn)"]
        END["end(token, {commit})"]
        ATOMIC["applyAtomic(fn)"]
        SETTLE["settle()"]
        EMIT["emit(next)"]
    end

    subgraph "History Primitives (history.js)"
        STACK["{ past, present, future }"]
        TX_COORD["createTransactions()"]
        PUSH["pushHistory()"]
    end

    G & P & I --> BEGIN
    BEGIN --> SETTLE
    SETTLE --> PUSH
    BEGIN --> TX_COORD
    
    G & P & I --> APPLY
    APPLY --> EMIT
    
    G & P & I --> END
    END -- "commit: true" --> PUSH
    END -- "commit: false" --> EMIT
    
    A --> ATOMIC
    ATOMIC --> SETTLE
    ATOMIC --> PUSH
    
    EMIT --> UI["React onObjects() Callback"]
```
**Sources:** [src/scene-history.js:1-91](), [src/history.js:1-90]()

## The Transaction Lifecycle

To prevent every mouse-move event from creating an undo entry, the store uses a **Begin-Apply-End** pattern.

1.  **`begin(owner, cancel)`**: Initiates a transaction. It calls `settle()` to commit any previous hanging transactions, captures the `before` state for potential rollbacks, and returns a unique `token` [src/scene-history.js:64-68]().
2.  **`applyIn(token, fn)`**: Applies a mutation function to the live state. It verifies the `token` is still valid (not settled or ended). If the mutation results in no change (reference equality), it skips the update [src/scene-history.js:72-77]().
3.  **`end(token, { commit })`**:
    *   If `commit: true`, the final state is pushed to the history stack as a single entry [src/scene-history.js:81-83]().
    *   If `commit: false`, the store restores the `before` state, effectively rolling back the entire drag [src/scene-history.js:84-88]().

### Coalescing and Settling

*   **Coalescing**: `pushHistory` will not create a new stack entry if the `next` state is reference-equal to the current `present` [src/history.js:14-19](). This ensures that a click without a move, or a mutation that hits a deleted ID, does not clutter the undo stack [src/scene-history.js:52-53]().
*   **Settling**: The `settle()` function is a safety mechanism. If a user starts a new action (e.g., clicks the hierarchy) while a drag is technically still "open" in another component, `settle()` commits the open transaction immediately so the new action can proceed from a clean state [src/scene-history.js:36-40]().

## Implementation Details

### History Primitives (`history.js`)

The history stack is capped by `HISTORY_LIMIT`, currently set to **50** [src/history.js:4-5](). When the limit is reached, the oldest entries are shifted out of the `past` array [src/history.js:16-17]().

| Function | Responsibility |
| :--- | :--- |
| `createHistory(present)` | Initializes the `{ past, present, future }` structure [src/history.js:6-8](). |
| `pushHistory(history, next)` | Adds current present to `past`, sets `next` as `present`, and clears `future` [src/history.js:14-19](). |
| `undoHistory(history)` | Moves `present` to `future` and pops the last `past` into `present` [src/history.js:21-29](). |
| `redoHistory(history)` | Moves `present` to `past` and shifts the first `future` into `present` [src/history.js:31-39](). |

**Sources:** [src/history.js:4-47]()

### Transaction Coordinator

The coordinator uses a `nextToken` counter to ensure that stale events (e.g., a delayed mouse-up from a previous drag) cannot affect the current state [src/history.js:56-68]().

```mermaid
sequenceDiagram
    participant P as Producer (e.g. Gizmo)
    participant S as SceneHistoryStore
    participant T as TransactionCoordinator

    P->>S: begin("gizmo", cancelFn)
    S->>T: beginTransaction()
    T-->>S: token: 1
    S-->>P: token: 1

    Note over P, S: User Drags Mouse
    P->>S: applyIn(token: 1, mutation)
    S->>T: isCurrentTransaction(1)
    T-->>S: true
    S->>S: emit(updatedObjects)

    Note over P, S: User Releases Mouse
    P->>S: end(token: 1, {commit: true})
    S->>T: endTransaction(1)
    T-->>S: true
    S->>S: pushHistory(updatedObjects)
```
**Sources:** [src/scene-history.js:64-91](), [src/history.js:70-80]()

## Producer Classes

Four main subsystems produce mutations through this store:

1.  **Object Gizmo**: Uses `begin`/`applyIn`/`end` during 3D transformations (Move/Rotate/Scale) [src/scene-history.js:1-3]().
2.  **Plan Board**: Uses the transaction lifecycle for 2D actor placement and path guidance [src/scene-history.js:1-3]().
3.  **Inspector Scrubs**: Handles continuous numeric input for transform properties [src/scene-history.js:1-3]().
4.  **Atomic Changes**: One-shot operations like deleting an object or renaming via the Hierarchy use `applyAtomic(fn)`, which internally wraps the change in a `settle` and `pushHistory` cycle [src/scene-history.js:54-60]().

## Testing and Invariants

The system is designed to be "node-importable," meaning it contains no React or DOM dependencies, allowing for rigorous unit testing of history invariants [src/scene-history.js:4-5]().

Key invariants verified in `verify-history.mjs`:
*   **Undo/Redo Reference Parity**: Undoing and then redoing must return the exact same object reference [test/verify-history.mjs:52]().
*   **Stale Token Rejection**: A transaction ended by a `settle` must reject any subsequent `applyIn` calls from the original owner [test/verify-history.mjs:133-138]().
*   **Atomic Coalescing**: An atomic mutation that returns the same state must not increase the history depth [test/verify-history.mjs:103-104]().

**Sources:** [test/verify-history.mjs:1-144]()

---

# Page: 3D Viewport and Object Manipulation

# 3D Viewport and Object Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- src/camera-follow.js
- src/controls.jsx
- src/dualview.jsx
- src/object-gizmo.jsx
- src/planview.jsx
- test/verify-camera-follow.mjs
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The CozyClay 3D environment provides a specialized dual-viewport system designed for cinematic blocking. It combines a production-standard **Shot View** with a top-down **Plan View**, allowing users to manipulate objects and characters while simultaneously monitoring the final framing. The interaction model is heavily inspired by the Unity Editor, utilizing a dedicated object gizmo for precise spatial control.

### System Overview

The editing environment is built on a React Three Fiber stack that operates in "demand-mode" rendering to conserve resources [src/dualview.jsx:113-118](). The system orchestrates multiple cameras and interaction layers to ensure that editing tools (like IK handles or transformation gizmos) do not appear in the final shot output.

The following diagram illustrates the relationship between the rendering system, the cameras, and the manipulation tools:

**Viewport and Interaction Architecture**
```mermaid
graph TD
    subgraph "React Three Fiber Canvas"
        DR["DualRender Component"]
        GL["WebGL Context"]
    end

    subgraph "Cameras & Viewports"
        SC["Shot Camera (SHOT_LAYER)"]
        PC["Plan Camera (PLAN_LAYER)"]
        PosC["Poser Camera (POSER_LAYER)"]
    end

    subgraph "Manipulation Tools"
        GZ["ObjectGizmo (GIZMO_LAYER)"]
        PB["PlanBoard Interactions"]
        FC["FlyControls (Input)"]
    end

    DR --> GL
    GL --> SC
    GL --> PC
    GL --> PosC
    
    SC -.-> GZ
    PC -.-> PB
    FC --> SC
    FC --> PosC

    style DR stroke-width:2px
    style GL stroke-dasharray: 5 5
```
**Sources:** [src/dualview.jsx:15-26](), [src/object-gizmo.jsx:4-5](), [src/controls.jsx:52-55]()

---

### Dual-Viewport Rendering
CozyClay uses a single WebGL context to render two distinct views via scissored regions [src/dualview.jsx:8-12](). 
- **Shot View:** Locked to a 16:9 aspect ratio, representing the final camera output [src/dualview.jsx:26]().
- **Plan View:** A bird's-eye orthographic projection used for spatial arrangement and actor path authoring [src/dualview.jsx:28]().

The system uses bitwise layers to manage visibility:
- `PLAN_LAYER`: Puck and wedge overlays for the top-down view [src/dualview.jsx:15-16]().
- `GIZMO_LAYER`: Transformation handles, hidden from the final export [src/dualview.jsx:22-24]().
- `INK`: A custom edge-detection shader provides a stylized "toon" outline for silhouettes [src/dualview.jsx:38-98]().

For implementation details, see **[Dual-Viewport Rendering](#3.1)**.

---

### Object Gizmo (Move / Rotate / Scale)
The `ObjectGizmo` component provides Unity-style direct manipulation of scene objects [src/object-gizmo.jsx:7-12](). It supports three primary modes: **Move** (W), **Rotate** (E), and **Scale** (R) [docs/unity-reference.md:17]().

**Key Features:**
- **Constant Screen Scaling:** Gizmos maintain a consistent size regardless of camera distance [src/object-gizmo.jsx:92-94]().
- **Pick Proxies:** Uses invisible fat volumes for reliable hit testing [src/object-gizmo.jsx:86-91]().
- **Snapping:** Translation snaps to 0.05m and rotation to 5° by default [src/object-gizmo.jsx:110-111]().
- **Screen-Space Ring:** An outer ring allows for rotation relative to the camera's view axis [src/object-gizmo.jsx:74-79]().

For implementation details, see **[Object Gizmo (Move / Rotate / Scale)](#3.2)**.

---

### Camera Controls and Plan View
CozyClay implements a unified control scheme for navigating the 3D space and managing the floor plan.

**FlyControls**
The `FlyControls` system maps the right mouse button to a first-person "flythrough" mode [src/controls.jsx:33-47]().
- **WASD + QE:** Movement and craning [src/controls.jsx:79-80]().
- **Alt + Left-Drag:** Orbits around a selection pivot [src/controls.jsx:46]().
- **Middle-Drag:** Pans the camera across its image plane [src/controls.jsx:45]().

**Plan View Interactions**
The `PlanBoard` (referenced in `planview.jsx`) provides a schematic interface for the scene.
- **Pucks:** Represent actors and cameras; can be dragged to position or rotated via outrigger handles [src/planview.jsx:77-87]().
- **Frustum Wedge:** Visualizes the camera's field of view on the floor [src/planview.jsx:47-52]().
- **Analytic Picking:** Hit testing is performed against 2D circles on the floor rather than 3D meshes for precision [src/planview.jsx:84-86]().

For implementation details, see **[Camera Controls and Plan View](#3.3)**.

---

### Manipulation Logic Flow
The following diagram maps the user input to the specific code entities responsible for transforming scene state.

**Interaction Logic Mapping**
```mermaid
graph LR
    subgraph "Input Handling"
        EV["PointerEvent"]
        FC["FlyControls.jsx"]
        GZ["ObjectGizmo.jsx"]
    end

    subgraph "Transform Logic"
        TP["translatePatch()"]
        RP["rotatePatch()"]
        SP["scalePatch()"]
    end

    subgraph "State Persistence"
        USO["updateSceneObject()"]
        SH["SceneHistoryStore"]
    end

    EV --> FC
    EV --> GZ
    
    GZ -- "Move Handle" --> TP
    GZ -- "Rotate Handle" --> RP
    GZ -- "Scale Handle" --> SP

    TP --> USO
    RP --> USO
    SP --> USO
    
    USO --> SH
```
**Sources:** [src/object-gizmo.jsx:5](), [src/scene-objects.js:5](), [src/controls.jsx:52](), [src/App.jsx:17]()

---

### Child Pages
- **[Dual-Viewport Rendering](#3.1)** — Scissored regions, Layer constants, Ink shader, and layout invalidation.
- **[Object Gizmo (Move / Rotate / Scale)](#3.2)** — Gizmo modes, pick proxies, snapping logic, and coordinate space patches.
- **[Camera Controls and Plan View](#3.3)** — FlyControls, PlanBoard pucks, and top-down authoring.

---

# Page: Dual-Viewport Rendering

# Dual-Viewport Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dualview.jsx
- src/object-gizmo.jsx
- test/verify-layout.mjs

</details>



The **Dual-Viewport Rendering** system in CozyClay allows for simultaneous visualization of the scene from two distinct perspectives: the **Shot View** (the cinematic output) and the **Plan/Poser View** (the working editor). This is achieved by rendering one scene with two cameras into scissored regions of a single WebGL canvas, avoiding the memory overhead of cloning assets like FBX models [src/dualview.jsx:5-13]().

## Architecture and Layering

CozyClay uses a single WebGL context and a demand-mode render loop [src/dualview.jsx:10-12,113-125](). To control visibility across the different viewports, the system utilizes `THREE.Layers`.

### Layer Constants
The following constants define which camera can see which specific object types:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `PLAN_LAYER` | `2` | Plan pucks and wedges; visible only to the top-down camera [src/dualview.jsx:16](). |
| `SHOT_LAYER` | `3` | Environment elements like ceilings that would obstruct the plan view [src/dualview.jsx:18](). |
| `POSER_LAYER` | `4` | IK handles and posing gizmos; visible only to the working camera [src/dualview.jsx:21](). |
| `GIZMO_LAYER` | `5` | Transform gizmos; visible in working views but stripped from exports [src/dualview.jsx:24](). |

### Entity Mapping: Viewport Logic
The following diagram maps the logical viewport concepts to their implementation entities within `dualview.jsx`.

**Viewport System Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shot View"]
        B["Plan View"]
        C["Viewport Layout"]
    end

    subgraph "Code Entity Space"
        A --> D["shotCamRef"]
        B --> E["planCamRef"]
        C --> F["fitAspect()"]
        F --> G["mainRect"]
        F --> H["insetRect"]
        D --> I["SHOT_LAYER"]
        E --> J["PLAN_LAYER"]
    end
Sources: [src/dualview.jsx:16-26](), [src/dualview.jsx:102-110](), [src/dualview.jsx:112-112]()
```

## Scissored Rendering Pipeline

The `DualRender` component manages the rendering sequence. It calculates the screen-space rectangles for both the `mainRef` and `insetRef` DOM elements, then uses the WebGL `scissor` and `viewport` commands to isolate draw calls [src/dualview.jsx:112,187-210]().

### The `draw` Function
The internal `draw` function handles the rendering pass for a specific camera and region:
1. **Scissor Setup**: `gl.setScissor` and `gl.setViewport` are called using the calculated `rect` [src/dualview.jsx:189-191]().
2. **Layer Masking**: The camera's `.layers.mask` is temporarily modified to include or exclude specific layers (e.g., `GIZMO_LAYER` is enabled for the main view but disabled for export frames) [src/dualview.jsx:195-197]().
3. **Ink Pass**: If the view is a 3D perspective, it runs an edge-detection pass (see [Ink Edge-Detection Shader](#ink-edge-detection-shader)) [src/dualview.jsx:202-205]().
4. **Final Render**: The scene is rendered using `gl.render(scene, camera)` [src/dualview.jsx:208]().

### FitAspect Letterboxing
To ensure the **Shot View** maintains its intended aspect ratio (default `16:9`) regardless of the UI pane size, the `fitAspect` function calculates the largest centered sub-rectangle within the available space [src/dualview.jsx:26,102-110]().

**Sources:** [src/dualview.jsx:26](), [src/dualview.jsx:102-110](), [src/dualview.jsx:187-210]()

## Ink Edge-Detection Shader

CozyClay implements a custom "Ink" shader to provide visual clarity for character silhouettes and depth. It uses a Sobel-style kernel on both normal and depth buffers [src/dualview.jsx:38-99]().

### Shader Components
*   **Edge Detection**: Combines depth edges (`depthEdge`) and normal edges (`normalEdge`) using a `smoothstep` to create clean lines [src/dualview.jsx:70-96]().
*   **Distance Fading**: Silhouette opacity is softened based on distance from the camera (clamped between 42% and 100%) to prevent distant objects from becoming pure black ink [src/dualview.jsx:57-62]().
*   **Linear Depth**: A helper function `linearDepth` converts non-linear WebGL depth into world-space meters, supporting both perspective and orthographic cameras [src/dualview.jsx:48-53]().

**Sources:** [src/dualview.jsx:38-99]()

## Layout and Invalidation

The viewport layout is dynamic and can be resized by the user. The `ViewportLayoutInvalidator` (implicitly managed via `useFrame` and `useEffect` in `DualRender`) ensures the WebGL context updates when DOM dimensions change.

### Data Flow: Layout to Render
```mermaid
sequenceDiagram
    participant U as User / UI
    participant R as React (App.jsx)
    participant D as DualRender (dualview.jsx)
    participant G as WebGL (gl)

    U->>R: Resize Sidebar/Timeline
    R->>R: Update WORKSPACE_LAYOUT_KEY
    R->>D: Props Change (mainRef/insetRef)
    D->>D: getBoundingClientRect()
    D->>G: setScissor(rect)
    D->>G: setViewport(rect)
    D->>G: render()
```
Sources: [test/verify-layout.mjs:16-19](), [src/dualview.jsx:113-125](), [src/dualview.jsx:187-191]()

### Key Layout Features
*   **Inset Controls**: The inset view (typically the Shot View) can be collapsed into a "tag pill" to maximize working space [test/verify-layout.mjs:19-21]().
*   **Persistence**: The workspace layout, including sidebar widths, timeline height, and inset collapse state, is persisted to `localStorage` via `WORKSPACE_LAYOUT_KEY` [test/verify-layout.mjs:16,23]().
*   **Demand Loop**: The renderer uses `invalidate()` to only draw frames when necessary (e.g., on mount, model changes, or interaction), rather than running a constant 60fps loop [src/dualview.jsx:113-120](), [test/verify-layout.mjs:30]().

**Sources:** [src/dualview.jsx:113-125](), [test/verify-layout.mjs:16-30]()

---

# Page: Object Gizmo (Move / Rotate / Scale)

# Object Gizmo (Move / Rotate / Scale)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- src/dualview.jsx
- src/object-gizmo.jsx
- src/room.jsx
- src/scene-objects.js
- test/verify-object-gizmo.mjs
- test/verify-scene-objects.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The `ObjectGizmo` component provides a standard Unity-style 3D manipulation interface for scene objects. It supports three primary modes—Move, Rotate, and Scale—allowing users to transform objects directly within the 3D viewport while maintaining alignment with the 2D Plan Board through consistent snapping logic [src/object-gizmo.jsx:7-12]().

## System Architecture

The gizmo operates as a standalone component that overlays the selected object. It bypasses standard React Three Fiber (R3F) picking to ensure accuracy within letterboxed viewports and uses a capture-phase listener to prevent camera movement during object manipulation [src/object-gizmo.jsx:15-29]().

### Component Relationship
The following diagram illustrates how the `ObjectGizmo` interacts with the scene state and the rendering layers.

**Gizmo Data Flow and Layering**
```mermaid
graph TD
    subgraph "Viewport (DualRender)"
        DR["DualRender [src/dualview.jsx]"]
        GL["GIZMO_LAYER (5) [src/dualview.jsx:24]"]
    end

    subgraph "State Management"
        Store["Scene History Store [src/scene-objects.js]"]
        Patch["Transform Patches [src/scene-objects.js:133]"]
    end

    subgraph "Gizmo Logic [src/object-gizmo.jsx]"
        OG["ObjectGizmo Component"]
        Pick["Pick Proxies (Invisible Fat Volumes)"]
        Drag["Drag Lifecycle (Begin/Apply/End)"]
    end

    OG -->|renders to| GL
    OG -->|calculates| Patch
    Patch -->|updates| Store
    Pick -->|intercepts| Drag
```
Sources: [src/object-gizmo.jsx:7-38](), [src/dualview.jsx:15-28](), [src/scene-objects.js:133-155]()

## Transformation Modes

The gizmo supports three modes, typically toggled via hotkeys (`G` for Move, `R` for Rotate, `T` for Scale) [docs/unity-reference.md:17-17]().

| Mode | Visual Handles | Logic Reference |
| :--- | :--- | :--- |
| **Move** | Axis Arrows (X, Y, Z) and Plane Handles (XY, XZ, YZ) | `translatePatch` [src/scene-objects.js:189]() |
| **Rotate** | Axis Rings (Euler) and Screen-Space Outer Ring | `rotatePatch` / `screenRotatePatch` [src/scene-objects.js:203]() |
| **Scale** | Axis Boxes and a Uniform Centre Box | `scalePatch` [src/scene-objects.js:246]() |

Sources: [src/object-gizmo.jsx:40-91](), [src/scene-objects.js:189-255]()

## Key Implementation Details

### Constant Screen Scaling
To ensure the gizmo remains usable regardless of camera distance, it applies a `SCREEN_SCALE` (0.16). This adjusts the gizmo's scale based on the distance between the camera and the object's center height [src/object-gizmo.jsx:92-99]().

### Pick Proxies
Small visual elements like 1.6cm shafts are difficult to click. The system uses "Pick Proxies"—invisible, larger geometries (e.g., `PICK_SHAFT_R = 0.09`)—to capture pointer events for the visual handles [src/object-gizmo.jsx:86-91]().

### Drag Lifecycle
Transforms follow a transactional lifecycle to support undo/redo history:
1.  **Begin**: Triggered on `pointerdown`. It captures the initial state and handle identity [src/object-gizmo.jsx:358]().
2.  **ApplyIn**: Triggered on `pointermove`. It calculates the delta and applies a "patch" to the object properties [src/object-gizmo.jsx:455]().
3.  **End**: Triggered on `pointerup`. It settles the transaction in the history store [src/object-gizmo.jsx:474]().

### Snapping Logic
Translation snaps to 0.05m increments and rotation to 5° detents [src/scene-objects.js:43-47](). While snapping is usually active, holding the **Ctrl** (or **Cmd** on macOS) modifier allows for free-form manipulation or specialized snapping like surface alignment [docs/unity-reference.md:33-35]().

Sources: [src/object-gizmo.jsx:86-99](), [src/object-gizmo.jsx:350-480](), [src/scene-objects.js:43-48]()

## Pick Geometry Mapping

The gizmo maps user interaction from screen space to internal logic using specific handle keys.

**Interaction to Logic Mapping**
```mermaid
graph LR
    subgraph "User Input"
        Pointer["Pointer Event"]
    end

    subgraph "Pick Detection [src/object-gizmo.jsx]"
        Ray["Raycaster (Letterbox Aware)"]
        Proxies["handlesRef (Map)"]
    end

    subgraph "Transform Logic [src/scene-objects.js]"
        TP["translatePatch()"]
        RP["rotatePatch()"]
        SP["scalePatch()"]
    end

    Pointer --> Ray
    Ray -->|intersects| Proxies
    Proxies -->|handleKey| TP
    Proxies -->|handleKey| RP
    Proxies -->|handleKey| SP
```
Sources: [src/object-gizmo.jsx:101-106](), [src/object-gizmo.jsx:126-128](), [src/scene-objects.js:189-255]()

## QA and Testing Hooks

The gizmo exposes internal state to the `window` object to facilitate automated testing via Chrome DevTools Protocol (CDP).

*   `window.__gizmoPick`: Reports the handle currently under the pointer [test/verify-object-gizmo.mjs:101]().
*   `window.__gizmoHandles`: Exposes the list of active handle keys for validation [test/verify-object-gizmo.mjs:130]().

Automated tests simulate real pointer input to verify that dragging an arrow correctly updates the object's `x/y/z` coordinates in the inspector [test/verify-object-gizmo.mjs:9-12]().

Sources: [test/verify-object-gizmo.mjs:9-131](), [src/object-gizmo.jsx:101-106]()

---

# Page: Camera Controls and Plan View

# Camera Controls and Plan View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- src/camera-follow.js
- src/controls.jsx
- src/planview.jsx
- test/verify-camera-follow.mjs
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The CozyClay viewport system provides two distinct interaction models for scene authoring: a **Unity-style 3D navigation** system for the Shot View and an **analytic top-down Plan View** for staging actors and props. These systems are designed to separate content manipulation (left mouse button) from camera navigation (right/middle mouse buttons) to prevent accidental view shifts during object editing.

## 1. FlyControls: 3D Navigation

The `FlyControls` component implements a navigation model based on the Unity Editor's interaction schema [docs/unity-reference.md:22-48](). It operates by capturing pointer events on the WebGL canvas and updating a shared camera state.

### 1.1 Input Bindings
The control scheme distinguishes between "content" interactions and "navigation" interactions to avoid modal confusion [src/controls.jsx:33-40]().

| Input | Modifier | Action |
| :--- | :--- | :--- |
| **Right-Drag** | — | **Flythrough**: Look around (Yaw/Pitch) [src/controls.jsx:41](). |
| **WASD / QE** | Right-Button Held | **Walk/Crane**: Move camera relative to its orientation [src/controls.jsx:42-44](). |
| **Shift** | Right-Button Held | **Boost**: Increases movement speed by 2.6x [src/controls.jsx:13](). |
| **Middle-Drag** | — | **Pan**: Slides the camera across its own image plane [src/controls.jsx:45](). |
| **Alt + Left-Drag** | — | **Orbit**: Rotates around a pivot point (selection or focus) [src/controls.jsx:46](). |
| **Scroll Wheel** | — | **Dolly**: Moves camera forward/backward along lens axis [src/controls.jsx:47](). |
| **Scroll Wheel** | Right-Button Held | **Speed Adjust**: Changes fly speed instead of dollying [src/controls.jsx:46](). |

### 1.2 Implementation Details
*   **Physical Keys**: The system uses `KeyboardEvent.code` (e.g., `KeyW`) rather than `Key` to ensure controls remain functional across different IME layouts, such as Korean Hangul [src/controls.jsx:75-79]().
*   **Damped Panning**: Panning is scaled by the distance to the pivot point, ensuring that the movement feel remains consistent regardless of whether the camera is close to or far from the subject [src/controls.jsx:158-163]().
*   **Pitch Clamping**: Vertical rotation is hard-clamped at 85° to prevent gimbal lock and "flipping" the view [src/controls.jsx:12, 150]().

**Sources:** [src/controls.jsx:5-170](), [docs/unity-reference.md:22-48]()

---

## 2. Plan View (PlanBoard)

The Plan View provides a top-down, orthographic-like perspective for precise staging. It uses the `PLAN_LAYER` to render specific annotations (pucks, labels, and footprints) that are invisible in the main Shot View [src/planview.jsx:6, 207-210]().

### 2.1 Puck Interaction and Picking
Unlike the 3D viewport which uses R3F's raycasting, the Plan View uses **analytic picking** against 2D circles and rectangles on the floor plane [src/planview.jsx:84-86]().

*   **Puck Components**: A "Puck" represents an entity (Actor or Camera). It consists of a body for translation and an outrigger handle for rotation [src/planview.jsx:87-144]().
*   **Detents**: Rotation handles support snapping to 15° increments (detents) when the Ctrl/Cmd modifier is held [src/planview.jsx:330-333]().
*   **Picking Logic**:
    *   `near(ax, az, bx, bz, r)`: Used for circular handles and puck bodies [src/planview.jsx:32]().
    *   `insideFootprint(point, entity)`: Used for rectangular scene objects [src/planview.jsx:33-44]().

### 2.2 Visual Annotations
*   **FrustumWedge**: Renders a 2D representation of the camera's field of view, allowing users to see what is "in frame" from the top-down view [src/planview.jsx:47-75]().
*   **PlanLabel**: Renders object names flat on the deck. Labels are truncated to 8 characters to prevent overlap in crowded scenes [src/planview.jsx:152-170, 174]().
*   **SceneObjectFootprint**: Renders a wireframe box and semi-transparent plane matching the `objectSize` of props [src/planview.jsx:172-203]().

**Sources:** [src/planview.jsx:11-203, 320-350]()

---

## 3. Waypoint and Rail Authoring

The Plan View serves as the primary interface for authoring motion paths (Waypoints) and camera tracks (Rails).

### 3.1 Waypoint System
Users can place waypoints to define the path for ARDY motion generation.
*   **Interaction**: Clicking on the floor in "Waypoint Mode" adds a point to the `path` array.
*   **Visualization**: Waypoints are rendered as pucks with numeric labels indicating their sequence in the path [src/planview.jsx:250-280]().

### 3.2 Rail Scheduling
Camera rails are authored by drawing or placing points that form a Catmull-Rom spline [src/camera-follow.js:132]().
*   **Rail Scheduling**: The `camera-rail-schedule.js` logic determines which segments of a rail are active during specific frames of a shot [src/camera-rail-schedule.js:1-50]().
*   **Backtrack Penalty**: The system includes a `backtrackPenalty` to prevent the camera from snapping backwards when the subject changes direction abruptly [src/camera-follow.js:233]().

**Sources:** [src/planview.jsx:250-300](), [src/camera-follow.js:132, 233](), [src/camera-rail-schedule.js:1-50]()

---

## 4. System Architecture Diagrams

### 4.1 Camera Control Data Flow
This diagram maps the flow from raw browser events to the Three.js camera state.

```mermaid
graph TD
    subgraph "Browser Events"
        A["Input.dispatchMouseEvent"] --> B["FlyControls onPointerMove"]
        C["Input.dispatchKeyEvent"] --> D["FlyControls onKeyDown"]
    end

    subgraph "Code Entity Space"
        B --> E["look.current (yaw/pitch)"]
        D --> F["keys.current (Set)"]
        E --> G["useFrame Loop"]
        F --> G
        G --> H["camRef.current.position.addScaledVector"]
        G --> I["camRef.current.quaternion.setFromEuler"]
    end

    subgraph "Natural Language Space"
        H --> J["'Walking' the camera"]
        I --> K["'Looking' around"]
    end
```
**Sources:** [src/controls.jsx:52-170](), [test/verify-object-gizmo.mjs:70-95]()

### 4.2 Plan View Interaction Logic
This diagram shows how analytic picking translates floor-plane coordinates into scene state changes.

```mermaid
graph LR
    subgraph "Input Processing"
        A["Pointer Coordinates (x, z)"] --> B{"Analytic Pick"}
        B -- "Circle Test" --> C["Puck / Handle"]
        B -- "Rect Test" --> D["Object Footprint"]
    end

    subgraph "Implementation Functions"
        C --> E["near() [planview.jsx:32]"]
        D --> F["insideFootprint() [planview.jsx:33]"]
        E --> G["handleAt() [planview.jsx:28]"]
    end

    subgraph "State Update"
        G --> H["updateSceneObject()"]
        F --> H
        H --> I["History Store (Undo/Redo)"]
    end
```
**Sources:** [src/planview.jsx:25-44, 320-380]()

---

## 5. Technical Summary Table

| Feature | Implementation | Key Logic / File |
| :--- | :--- | :--- |
| **Damped Following** | Semi-implicit Euler spring | `springStep` [src/camera-follow.js:26]() |
| **Rail Spline** | Catmull-Rom | `buildRail` [src/camera-follow.js:132]() |
| **Analytic Pick** | 2D Distance/Bounds | `near`, `insideFootprint` [src/planview.jsx:32-33]() |
| **Camera Modes** | Keys, Follow, Rail | `resolveRailSchedule` [src/camera-rail-schedule.js:15]() |
| **Fly Speed** | Exponential / Wheel adjust | `speedScale` [src/controls.jsx:56]() |

**Sources:** [src/camera-follow.js:26, 132](), [src/planview.jsx:32-33](), [src/camera-rail-schedule.js:15](), [src/controls.jsx:56]()

---

# Page: Character Posing and Animation

# Character Posing and Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/App.jsx
- src/ardy/cskel27.js
- src/ardy/ik.js
- src/ardy/playback.js
- src/posestudio.jsx
- src/styles.css
- test/ik/verify-ik.mjs
- test/verify-appearance.mjs

</details>



This section covers the character rigging, posing, and motion playback architecture. CozyClay utilizes a hybrid IK/FK posing system for manual adjustments and a positional skinning pipeline for high-fidelity motion playback generated by the ARDY engine.

The system is designed to be non-destructive, allowing users to layer manual IK corrections over generated motion data while maintaining skeleton integrity across different character proportions.

### System Overview

The animation pipeline bridges three distinct domains: manual posing via UI handles, mathematical solvers for joint resolution, and a frame-based playback engine for compressed motion files.

Character Posing and Animation Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Drag the Hand'"]
        B["'Play Walk Motion'"]
        C["'Save Custom Pose'"]
    end

    subgraph "Code Entity Space"
        direction TB
        D["PoseHandles / IkHandles"]
        E["ardy/ik.js"]
        F["ardy/playback.js"]
        G["ardy/npz.js"]
        H["poses.js"]
    end

    A --> D
    D -- "calls" --> E
    B --> G
    G -- "decoded to" --> F
    C --> H
    
    subgraph "Key Entities"
        E -- "solveIk()" --> E1["Two-Bone Analytic IK"]
        F -- "applyMotionFrame()" --> F1["Positional Skinning"]
        H -- "POSE_BONES" --> H1["Standard Bone Map"]
    end
```
Sources: [src/posestudio.jsx:38-45](), [src/ardy/ik.js:5-18](), [src/ardy/playback.js:1-17]()

---

### IK/FK Posing System
The posing system provides a DCC-standard (Digital Content Creation) experience, similar to Blender or Cascadeur. It operates in two primary modes:
*   **FK Mode**: Direct manipulation of individual joint rotations using `PoseHandles`.
*   **IK Mode**: Manipulating end-effectors (hands/feet) using `IkHandles`, which triggers the analytic two-bone solver.

The `resolveIkRig` function [src/ardy/ik.js:92-144]() maps the character's FBX hierarchy to a standard internal rig, capturing segment lengths and bind positions to ensure stable solves.

**For details, see [IK/FK Posing System](#4.1).**

---

### Motion Playback and NPZ Format
Motion data is delivered in a compressed `.npz` format containing `local_rot_mats` and `posed_joints` [src/ardy/cskel27.js:9-16](). The playback engine uses **Positional Skinning** to drive the character:
1.  It aligns the ARDY neutral skeleton with the specific proportions of the loaded rig [src/ardy/playback.js:20-24]().
2.  It applies global rotations and translations per frame via `applyMotionFrame` [src/ardy/playback.js:154-210]().
3.  It maintains foot planting by anchoring the clip's root to scene waypoints [src/ardy/playback.js:25-31]().

**For details, see [Motion Playback and NPZ Format](#4.2).**

---

### Pose Library and Extraction
CozyClay includes a library of `BUILT_IN_POSES` [src/App.jsx:72-80]() and allows users to capture custom poses. The `POSE_BONES` constant defines the 19 standard joints (hips, spine, limbs, head) that participate in the posing and library system [src/poses.js:73]().

The `PoseStudioPanel` provides the UI for selecting poses and entering "Pose Mode," where the viewport renders interactive handles on the `POSER_LAYER` [src/posestudio.jsx:6-7]().

**For details, see [Pose Library and Extraction](#4.3).**

---

### Key Data Structures

The following table summarizes the core entities used to bridge character bones to the animation system:

| Entity | File | Purpose |
| :--- | :--- | :--- |
| `POSE_BONES` | [src/poses.js]() | The definitive list of 19 joints used for library poses and FK handles. |
| `CSKEL27_JOINTS` | [src/ardy/cskel27.js]() | The 27-joint core skeleton used by the ARDY generation engine. |
| `IK_TRACKS` | [src/ardy/ik.js]() | Definitions for the four primary IK effectors (Hands, Feet). |
| `SKINNING_MAP` | [src/ardy/playback.js]() | Maps ARDY core joints to Mixamo-style bone names. |

### Rigging and Mapping Flow
The system must handle various rig naming conventions (e.g., `mixamorig:Hips` vs `Hips`). This is managed by `normalizeBoneName` and `matchesBone`.

Rig Mapping and Solver Pipeline
```mermaid
graph LR
    subgraph "Input Rig"
        R["FBX Bone Hierarchy"]
    end

    subgraph "Normalization"
        N["normalizeBoneName"]
    end

    subgraph "Solvers"
        S1["solveIk (Analytic)"]
        S2["solveMidJoint (Elbow/Knee)"]
        S3["solveHipsTranslate"]
    end

    R --> N
    N -- "Matches" --> S1
    N -- "Matches" --> S2
    N -- "Matches" --> S3
    
    S1 -- "Updates" --> R
    S2 -- "Updates" --> R
    S3 -- "Updates" --> R
```
Sources: [src/posestudio.jsx:9-15](), [src/ardy/ik.js:73-82](), [src/ardy/playback.js:107-116]()

---

### Related Components
*   **Occlusion Engine**: IK handles use a `visibilityDepth` check against `skinnedBlockerProxies` to ensure handles on the "far side" of a character are not accidentally clicked [src/ardy/ik.js:58-62]().
*   **Timeline Integration**: The `ikBakeKeyframe` function converts IK effector positions into FK local rotations for storage in the timeline, ensuring that playback remains lightweight and does not require a solver [src/ardy/ik.js:13-17]().

Sources: [src/App.jsx:81-99](), [src/posestudio.jsx:38-64](), [src/ardy/ik.js:1-40](), [src/ardy/playback.js:1-40](), [src/ardy/cskel27.js:1-27]()

---

# Page: IK/FK Posing System

# IK/FK Posing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/ik.js
- src/posestudio.jsx
- test/ik/verify-ik.mjs
- test/verify-appearance.mjs
- test/verify-ik-browser.mjs
- test/verify-pose-library.mjs

</details>



The IK/FK Posing System provides the technical foundation for character manipulation within CozyClay. It implements a non-destructive Inverse Kinematics (IK) layer and a Forward Kinematics (FK) swing-based posing system, allowing users to author complex character poses directly in the 3D viewport. The system is designed to bridge the gap between generated motion and manual adjustments, supporting features like foot planting, analytic two-bone solvers, and an occlusion-aware interaction engine.

### System Architecture Overview

The posing system is split between a React-based UI/Handle layer (`posestudio.jsx`) and a pure mathematical solver layer (`ardy/ik.js`).

| Component | Responsibility |
| :--- | :--- |
| **`PoseHandles`** | Renders and manages FK swing handles for every joint in the `POSE_BONES` library [src/posestudio.jsx:38-376](). |
| **`IkHandles`** | Manages the interactive 3D handles for IK chains, including occlusion logic and drag-state orchestration [src/posestudio.jsx:378-750](). |
| **`ardy/ik.js`** | The core solver logic, including analytic two-bone IK, mid-joint solving, and keyframe baking [src/ardy/ik.js:1-620](). |
| **`resolveIkRig`** | Analyzes a Three.js Object3D to identify Mixamo-compatible bone chains and pre-calculate segment lengths [src/ardy/ik.js:92-164](). |

#### Entity Relationship Diagram

```mermaid
graph TD
    subgraph "Viewport Layer (React/R3F)"
        PH["PoseHandles (FK)"]
        IH["IkHandles (IK)"]
        Gizmo["IkGizmo / FKGizmo"]
    end

    subgraph "Solver Layer (Pure JS)"
        RI["resolveIkRig"]
        SI["solveIk (2-Bone)"]
        SMJ["solveMidJoint"]
        IE["ikEvaluate"]
        IBK["ikBakeKeyframe"]
    end

    subgraph "Data Structures"
        IT["IK_TRACKS"]
        MT["MID_TRACKS"]
        FT["FK_TRACKS"]
        PB["POSE_BONES"]
    end

    PH -- "uses" --> PB
    IH -- "uses" --> IT
    IH -- "uses" --> MT
    IH -- "calls" --> RI
    IH -- "calls" --> SI
    IH -- "calls" --> SMJ
    IBK -- "stores" --> FK_Local_Quats
    IE -- "blends" --> FK_Local_Quats
```
**Sources:** [src/posestudio.jsx:38-376](), [src/posestudio.jsx:378-750](), [src/ardy/ik.js:22-52](), [src/ardy/ik.js:92-164]().

---

### IK Solver Layer (`ardy/ik.js`)

The IK system follows the "FK Keyframe" standard (similar to Cascadeur or Blender). While the user manipulates IK handles, the system bakes the results into **FK Local Rotations** [src/ardy/ik.js:13-17](). This ensures that poses are portable across character translations and rotations without needing re-anchoring.

#### Key Functions
*   **`solveIk(chain, target)`**: An analytic two-bone solver. It calculates the joint angles for a limb (e.g., Shoulder-Elbow-Wrist) to reach a target position. It implements **bend continuity**, ensuring the elbow or knee does not snap to the opposite side of the bone line during a drag [src/ardy/ik.js:10-12](), [src/ardy/ik.js:338-398]().
*   **`solveMidJoint(chain, target)`**: Solves for the middle joint (elbow/knee) while keeping both the root (shoulder/hip) and effector (wrist/ankle) pinned in world space [src/ardy/ik.js:29-31](), [src/ardy/ik.js:400-442]().
*   **`solveSwingAngle(joint, target)`**: Used for FK joints (spine, neck, head). It projects the pointer onto a camera-facing plane and rotates the bone so its forward direction follows the pointer [src/ardy/ik.js:444-477]().
*   **`solveHipsTranslate(joint, target)`**: Handles the vertical and lateral translation of the character's root (`mixamorigHips`) for crouching or lying poses [src/ardy/ik.js:512-536]().

#### Data Flow: IK Interaction
```mermaid
sequenceDiagram
    participant U as User (Pointer)
    participant IH as IkHandles
    participant S as solveIk (ik.js)
    participant B as Bone Hierarchy

    U->>IH: Drag Handle (leftHand)
    IH->>S: solveIk(chain, pointerWorldPos)
    S->>S: Calculate Law of Cosines
    S->>S: Apply Bend Continuity (Pole)
    S->>B: Update bone.quaternion (b0, b1)
    B->>B: updateMatrixWorld()
    IH->>U: Render updated limb
```
**Sources:** [src/ardy/ik.js:338-398](), [src/posestudio.jsx:92-114]().

---

### Occlusion and Visibility Engine

To maintain a clean viewport, the system uses a visibility engine to hide IK handles that are occluded by the character's own body (e.g., the far-side arm when the character is in profile).

*   **`ikControlIsExposed`**: Determines visibility by comparing the distance to the control center against the distance to the nearest "blocker" surface [src/ardy/ik.js:58-62]().
*   **Skinned Blocker Proxies**: Instead of raycasting against high-poly character meshes every frame, the system samples a sparse cloud of points from the character's skinned geometry to act as occlusion proxies [src/posestudio.jsx:93-97]().
*   **Visibility Depth**: Different tracks have different allowances. For example, the `hips` (centerline) has a `visibilityDepth` of 0.34, while limbs have 0.14, allowing front-facing body controls to remain visible while rejecting far-side limbs [src/ardy/ik.js:23-45]().

**Sources:** [src/ardy/ik.js:58-62](), [src/posestudio.jsx:84-90](), [test/verify-appearance.mjs:83-90]().

---

### Foot Planting and Correction

The system includes a specialized "Foot Planting" mechanism to prevent foot sliding during manual posing or when blending between animations.

*   **`ikPlantFeet`**: Captures the current world position and rotation of the feet to serve as anchors [src/ardy/ik.js:620]().
*   **`ikSolvePlantedFeet`**: During playback or posing, this function forces the leg chains to solve toward the anchored world positions, overriding the base animation's leg rotations [src/ardy/ik.js:620]().
*   **Correction Blend Window**: The system can blend the IK correction over a specific time window to smooth the transition between planted and free-moving states.

**Sources:** [src/ardy/ik.js:620](), [test/ik/verify-ik.mjs:18-24]().

---

### Keyframe Baking and Evaluation

The system supports a hybrid IK/FK timeline where IK solves are converted into keyframes for persistent storage.

*   **`ikBakeKeyframe(state, trackId, frame)`**: Captures the current local rotations of all bones in the affected chain and stores them in the `ikState` for the specified frame [src/ardy/ik.js:234-266]().
*   **`ikEvaluate(state, frame)`**: Calculates the pose for a given frame by slerping (spherical linear interpolation) between the nearest baked FK keyframes. It returns a set of bone rotations that are applied to the character rig [src/ardy/ik.js:287-336]().

**Sources:** [src/ardy/ik.js:234-336](), [test/ik/verify-ik.mjs:167-180]().

---

# Page: Motion Playback and NPZ Format

# Motion Playback and NPZ Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/cskel27-neutral.js
- src/ardy/cskel27.js
- src/ardy/npz.js
- src/ardy/playback.js
- src/ardy/to-cskel27.js
- test/ardy/verify-fk.mjs
- test/ardy/verify-playback-skinning.mjs
- test/ardy/verify-rest.mjs
- tools/ardy/npz.mjs

</details>



CozyClay utilizes a high-fidelity motion playback system designed to drive 3D character rigs from generated ARDY motion clips. This system is built around the **CoreSkeleton27 (cskel27)** specification and employs a technique called **Positional Skinning** to ensure precise foot planting and root trajectory, regardless of differences in rig proportions.

## 1. The NPZ Motion Format

Motion data is delivered to the browser as compressed `.npz` archives. An `.npz` file is a standard ZIP container holding multiple `.npy` (NumPy array) members.

### Browser Decoding and Alignment
The browser-side reader in `src/ardy/npz.js` handles both `STORED` (uncompressed) and `DEFLATE` compression methods [src/ardy/npz.js:4-7](). 

A critical implementation detail is the **ArrayBuffer alignment fix**. Because `.npy` files contain a 10-byte magic header plus a variable-length ASCII dictionary, the binary payload (float32 arrays) is often not 4-byte aligned relative to the start of the file. The decoder explicitly calculates the offset and creates a `DataView` or typed array that respects these boundaries [src/ardy/npz.js:120-138]().

### Key Data Members
A standard motion `.npz` contains the following arrays:
| Member | Shape | Description |
| :--- | :--- | :--- |
| `local_rot_mats` | `(F, 27, 3, 3)` | Local rotation matrices for all 27 joints across $F$ frames. |
| `posed_joints` | `(F, 27, 3)` | Global XYZ positions of joints in meters (Y-up). |
| `root_pos` | `(F, 3)` | The trajectory of the Hips joint in scene space. |

Sources: [src/ardy/npz.js:24-43](), [tools/ardy/npz.mjs:11-13](), [src/ardy/to-cskel27.js:2-4]()

## 2. CoreSkeleton27 (cskel27)

The `cskel27` format is the bridge between the ARDY motion generator and the CozyClay character rigs. It defines a rigid 27-joint hierarchy.

### Joint Hierarchy and Parents
The hierarchy is transcribed verbatim from the ARDY reference implementation to ensure mathematical parity between the Python generation environment and the JavaScript playback engine [src/ardy/cskel27.js:1-15]().

**Motion Data Flow: Generation to Playback**
```mermaid
graph TD
    subgraph "Natural Language & Logic"
        A["User Prompt / Waypoints"] -- "ARDY Bridge" --> B["Python Generator"]
    end

    subgraph "Data Space (NPZ)"
        B -- "cclay_worker.py" --> C["motion.npz"]
        C -- "local_rot_mats" --> D["Rotation Data"]
        C -- "posed_joints" --> E["Position Data"]
    end

    subgraph "Code Entity Space (Browser)"
        F["decodeMotionNpz"] -- "src/ardy/npz.js" --> G["Motion Object"]
        G -- "applyMotionFrame" --> H["Positional Skinning"]
        H -- "src/ardy/playback.js" --> I["THREE.Bone Updates"]
    end
    
    style A stroke-dasharray: 5 5
    style I stroke-width:4px
```
Sources: [src/ardy/cskel27.js:19-54](), [src/ardy/npz.js:1-22](), [src/ardy/playback.js:1-10]()

## 3. Positional Skinning Implementation

CozyClay uses **Positional Skinning** rather than local rotation retargeting. This method calculates bone world positions based on the ARDY joint positions and the rig's own bind pose offsets.

### The Skinning Equation
The system drives the rig using the following logic for each bone $j$ at frame $f$:
1.  **World Position**: `boneWorldPos[j] = posed[f][j] + R[f][j] @ (bindPos[j] - ardyNeutral[j])` [src/ardy/playback.js:6-8]()
2.  **World Rotation**: `boneWorldQuat[j] = R[f][j] @ bindQuat[j]` [src/ardy/playback.js:7-8]()

Where:
*   `R[f][j]` is the ARDY joint's global rotation.
*   `ardyNeutral` is the `CSKEL27_NEUTRAL` pose [src/ardy/cskel27-neutral.js:11-39]().
*   `bindPos` and `bindQuat` are captured from the rig's rest state.

### Scaling and Anchoring
*   **Uniform Scale ($s$):** The rig is scaled by the ratio of the rig's leg height to the ARDY neutral leg height ($~0.9544$m) [src/ardy/playback.js:20-24](). This ensures that if the NPZ puts a foot on the floor, the rig's foot plants exactly at the scene floor.
*   **Anchoring:** Clips are anchored to the scene waypoints. The root trajectory is shifted so the anchor frame's root sits at the rig origin, while the Character group remains static [src/ardy/playback.js:25-31]().

Sources: [src/ardy/playback.js:1-40](), [src/ardy/cskel27-neutral.js:1-10](), [test/ardy/verify-playback-skinning.mjs:83-93]()

## 4. IK Correction Layer

While the base motion comes from the NPZ, CozyClay applies an **IK Correction Layer** to allow users to modify the generated motion.

### The Playback Pipeline
The `applyMotionFrame` function handles the final bone transforms by blending three sources:
1.  **Base Motion**: Decoded from NPZ via positional skinning.
2.  **FK/Rest Pose**: The character's bind pose or authored FK pose.
3.  **IK Layer**: User-authored IK handles (e.g., hand or foot placement) that override or offset the base motion.

**Skeleton Mapping and Hierarchy Preservation**
Certain joints, specifically the shoulder and arm chains (`RightShoulder`, `RightArm`, etc.), are flagged as `HIERARCHY_PRESERVED_JOINTS` [src/ardy/playback.js:88-91](). For these joints, the system retargets rotations only and preserves authored local translations to avoid clavicle shear caused by incongruent shoulder proportions between the ARDY skeleton and the rig [src/ardy/playback.js:81-87]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "Character State"
        A["poseBind"] -- "Bind Pose" --> B["prepOf"]
    end

    subgraph "Playback Engine"
        C["applyMotionFrame"] -- "src/ardy/playback.js" --> D["Bone Transform"]
        E["IK Solver"] -- "src/ardy/ik.js" --> D
    end

    subgraph "Scene Rendering"
        D --> F["THREE.SkinnedMesh"]
        F --> G["DualRender Viewport"]
    end

    B -- "Scaling Factors" --> C
    Sources["Sources: src/ardy/playback.js, src/ardy/ik.js"]
```
Sources: [src/ardy/playback.js:59-91](), [src/ardy/playback.js:140-158](), [src/ardy/cskel27.js:65-73]()

## 5. FK and Rest Pose Pipeline

Before motion generation, user-authored poses must be converted back to the `cskel27` format.

### Pose to cskel27 Conversion
The function `poseToCskel27` performs the inverse mapping [src/ardy/to-cskel27.js:123-133]():
*   **Rotation Mapping**: Authored `CozyClayPoseV1` quaternions are converted to $3 \times 3$ matrices using the armature-space rest rotation $R_b$: $L = R_b \cdot basis \cdot R_b^T$ [src/ardy/to-cskel27.js:6-9]().
*   **Joint Filling**: Joints not authored by the user are filled with identity matrices [src/ardy/to-cskel27.js:9-12]().
*   **Canonical Reference**: If no base clip is available, the `canonicalCskel27Reference` is used, which keeps both toes at $Y=0$ to ensure stability [src/ardy/to-cskel27.js:53-62]().

Sources: [src/ardy/to-cskel27.js:1-18](), [src/ardy/to-cskel27.js:175-195](), [src/ardy/cskel27.js:57-63]()

---

# Page: Pose Library and Extraction

# Pose Library and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/pose-extract/browser.js
- src/pose-extract/fit.js
- src/pose-extract/index.js
- src/pose-extract/keyframes.js
- src/pose-extract/landmarks.js
- test/verify-pose-extract.mjs
- test/verify-pose-library.mjs
- tools/ardy/extract-rest.mjs
- tools/ardy/pose-to-npz.mjs

</details>



The Pose Library and Extraction subsystem manages the lifecycle of character poses, ranging from static built-in presets to dynamic extraction from video sources. It provides the mathematical bridge between high-level bone rotations used in the UI and the low-level `cskel27` skeleton format required by the ARDY motion engine.

## Pose Data Structures

The system uses a hierarchical bone structure defined in `src/poses.js`.

### POSE_BONES
This constant defines the subset of bones available for manual posing and built-in library definitions.
*   **Source:** [src/poses.js:24-24]() (referenced in test)
*   **Structure:** Each bone entry contains an `id` (e.g., `LeftArm`, `Spine1`) used for mapping between the UI and the rig.

### CozyClayPoseV1 Schema
The standard exchange format for poses within the application.
*   **Bones:** A dictionary where keys are bone IDs and values are Euler triples `[x, y, z]`. [test/verify-pose-library.mjs:40-43]()
*   **Metadata:** Includes `schema` ("cozyclay.pose.v1"), `category` (e.g., "Action", "Relaxed"), and `label`. [test/verify-pose-library.mjs:38-38](), [src/pose-extract/index.js:6-7]()

## Pose Extraction Pipeline

The `pose-extract` subsystem converts raw video or webcam frames into a sequence of CozyClay poses. This is a multi-stage pipeline involving landmark detection, filtering, and skeletal fitting.

### 1. Landmark Collection (`browser.js`)
Handles the boundary between the browser's MediaPipe Pose detector and the extraction logic.
*   **`collectLandmarkTrack`**: Iterates through an async stream of frames, invoking the detector and selecting the most confident person in the frame. [src/pose-extract/browser.js:24-42]()
*   **`selectMostConfidentPerson`**: Calculates a confidence score based on landmark visibility to handle multi-person scenes. [src/pose-extract/browser.js:16-22]()

### 2. Normalization and Filtering (`landmarks.js`)
Raw MediaPipe landmarks (33 points) are transformed into a normalized coordinate space.
*   **`normalizeLandmarkSample`**: Converts landmarks to be hip-centered, Y-up, and torso-normalized. Root translation is discarded at this stage as it is handled by waypoints. [src/pose-extract/landmarks.js:69-104]()
*   **`filterLandmarkTrack`**: Implements a **One-Euro filter** to reduce jitter while maintaining responsiveness to fast movements. [src/pose-extract/landmarks.js:126-162]()

### 3. Keyframe Selection (`keyframes.js`)
Reduces the dense stream of frames into a sparse set of significant poses.
*   **`poseChangeScores`**: Calculates the "velocity" of pose changes by measuring landmark distances between adjacent samples. [src/pose-extract/keyframes.js:23-37]()
*   **`selectPoseKeyframes`**: Selects local peaks in the change scores while respecting a `minSpacingS` (minimum time between keys) and `maxKeys` limit. [src/pose-extract/keyframes.js:43-74]()

### 4. Skeletal Fitting (`fit.js`)
Maps 3D landmarks to bone rotations.
*   **`fitLandmarksToPose`**: The core solver that calculates local bone rotations by comparing target landmark directions against a neutral `cskel27` rest pose. [src/pose-extract/fit.js:150-164]()
*   **Bone Release**: If landmark visibility falls below a threshold, the affected bone is "released" (left at rest) to prevent erratic fitting from occluded limbs. [src/pose-extract/fit.js:162-162](), [test/verify-pose-extract.mjs:100-104]()

### Extraction Data Flow
Direct association between system operations and code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Video/Webcam Stream"]
        B["Human Landmarks"]
        C["Smooth Motion"]
        D["Significant Poses"]
        E["Bone Rotations"]
    end

    subgraph "Code Entity Space"
        A --> F["collectLandmarkTrack (browser.js)"]
        F --> G["normalizeLandmarkSample (landmarks.js)"]
        G --> H["filterLandmarkTrack (landmarks.js)"]
        H --> I["selectPoseKeyframes (keyframes.js)"]
        I --> J["fitLandmarksToPose (fit.js)"]
        J --> K["videoLandmarksToPoseKeys (index.js)"]
    end

    F -- "Uses" --> L["MediaPipe detect()"]
    H -- "Algorithm" --> M["One-Euro Filter"]
    J -- "Reference" --> N["CSKEL27_NEUTRAL"]
```
**Sources:** [src/pose-extract/browser.js:24-42](), [src/pose-extract/landmarks.js:69-162](), [src/pose-extract/keyframes.js:43-74](), [src/pose-extract/fit.js:150-164](), [src/pose-extract/index.js:19-53]()

## Pose Studio and UI

The `PoseStudioPanel` provides the interface for applying and managing poses.

*   **Category Filtering**: Poses are grouped by categories (e.g., "Action", "Standing"). The UI allows filtering, which is verified to update the visible tiles correctly. [test/verify-pose-library.mjs:121-124]()
*   **Motion Conflict**: If a user attempts to apply a static pose while an ARDY motion is active, the UI displays a warning (`data-pose-motion-warning`) and offers to clear the motion. [test/verify-pose-library.mjs:56-57]()
*   **Custom Poses**: Users can save current character states as custom poses, which are persisted with specific labels. [test/verify-pose-library.mjs:53-54]()

## Pose to NPZ Conversion

For the ARDY motion engine to consume poses (e.g., for `FullBodyConstraintSet`), they must be converted to `.npz` files containing 27 joints.

*   **`poseToCskel27`**: Converts the 19 CozyClay authorable bones into the full 27-joint `cskel27` format. [src/ardy/to-cskel27.js]() (referenced in [tools/ardy/pose-to-npz.mjs:20-20]())
*   **Identity Filling**: The 8 joints not authored in CozyClay (e.g., finger segments, toes) are filled with identity rotations from the `cskel27-rest.json` table. [tools/ardy/pose-to-npz.mjs:5-11]()
*   **`pose-to-npz.mjs`**: A CLI utility that takes a `.json` pose export and produces a `.npz` file compatible with ARDY Python scripts. [tools/ardy/pose-to-npz.mjs:42-60]()

### NPZ Pipeline Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        JSON["UI Pose (JSON)"]
        REST["Rest Rig Data"]
        NPZ["ARDY Constraint (NPZ)"]
    end

    subgraph "Code Entity Space"
        JSON --> P2C["poseToCskel27 (to-cskel27.js)"]
        REST --> P2C
        P2C --> AM["poseArraysToNpzMembers (npz.mjs)"]
        AM --> WN["writeNpz (npz.mjs)"]
        WN --> NPZ
    end

    subgraph "CLI Entry"
        CLI["pose-to-npz.mjs"] --> P2C
    end
```
**Sources:** [tools/ardy/pose-to-npz.mjs:5-21](), [src/ardy/to-cskel27.js](), [tools/ardy/npz.mjs]()

## Technical Reference

### Key Files
| File | Role |
| :--- | :--- |
| `src/poses.js` | Definitions of built-in poses and bone structures. |
| `src/pose-extract/fit.js` | Landmark-to-bone rotation solver. |
| `src/pose-extract/landmarks.js` | MediaPipe coordinate normalization and filtering. |
| `src/posestudio.jsx` | React UI for the Pose Library. |
| `tools/ardy/extract-rest.mjs` | Utility to extract rest rotations from FBX rigs. |

### Rig Constants
*   **`CSKEL27_JOINTS`**: The canonical order of 27 joints used in NPZ files. [tools/ardy/extract-rest.mjs:38-46]()
*   **`ROTATION_MATRIX_TOLERANCE`**: Set to `1e-3` to ensure orthonormal validity when retargeting. [tools/ardy/extract-rest.mjs:49-49]()

**Sources:** [src/poses.js](), [src/pose-extract/fit.js](), [src/pose-extract/landmarks.js](), [src/posestudio.jsx](), [tools/ardy/extract-rest.mjs]()

---

# Page: Timeline and Shot Authoring

# Timeline and Shot Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/timeline-coordinates.js
- src/ardy/timeline.jsx
- src/camera-block.js
- src/camera-rail-schedule.js
- src/cuts.js
- src/shot-authoring.js
- test/verify-camera-rail-schedule.mjs
- test/verify-cuts.mjs
- test/verify-shot-authoring.mjs
- test/verify-timeline-camera.mjs
- test/verify-timeline-shots.mjs

</details>



CozyClay features a multi-track, frame-accurate timeline designed for authoring both character motion and cinematic camera sequences. The system centers around a unified **Shot** model that manages temporal boundaries, camera behaviors (keys, follow, or rail), and cinematic metadata.

### System Overview

The timeline is a controlled React component that operates at a fixed cadence (default 20 FPS) [src/ardy/timeline.jsx:21-22](). It serves as the primary interface for coordinating four distinct tracks:
1.  **Prompts**: Temporal windows for text-to-motion generation.
2.  **Full-Body**: Keyframe markers for Full-Body IK posing [src/ardy/timeline.jsx:49-51]().
3.  **2D Root**: Waypoint authoring for character pathing.
4.  **Shots**: A unified track for cinematic cuts and camera logic [src/ardy/timeline.jsx:52-52]().

### Data Architecture and Entities

The relationship between the UI and the underlying data model is bridged by the `cuts.js` and `shot-authoring.js` modules.

#### Timeline Entity Mapping
| Concept | Code Entity | Description |
| :--- | :--- | :--- |
| **Shot Block** | `createShot` [src/cuts.js:27-38]() | A discrete temporal segment with a `startFrame` and `endFrame`. |
| **Camera Mode** | `CAMERA_MODES` [src/camera-block.js:4-4]() | Determines if the camera uses `keys`, `follow` (Steadicam), or `rail` (Dolly). |
| **Camera Key** | `cameraKeys` [src/cuts.js:35-35]() | A list of `{ frame, framing }` objects used for manual interpolation. |
| **Rail Schedule** | `railFollow` [src/camera-block.js:38-38]() | A sub-segment within a shot defining when the rail/dolly is active. |

**Code Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Document Model (shot-authoring.js)"
        DOC["ShotAuthoringDocument"] -- "1:N" --> SHOT["Shot Object"]
        DOC -- "1:N" --> WP["Waypoint"]
        DOC -- "1:1" --> FC["frameCount"]
    end

    subgraph "Shot Structure (cuts.js)"
        SHOT -- "1:1" --> CB["CameraBlock"]
        SHOT -- "1:N" --> CK["cameraKeys"]
        CB -- "1:1" --> MODE["mode: keys|follow|rail"]
        CB -- "1:1" --> RS["railFollow (Schedule)"]
    end

    subgraph "UI Layer (timeline.jsx)"
        TL["Timeline Component"] --> SL["SHOTS_LANE"]
        SL --> BE["CameraBlockEditor"]
        SL --> KS["tl-shot-key-surface"]
    end

    SHOT -.-> SL
    CB -.-> BE
```
Sources: [src/shot-authoring.js:178-185](), [src/cuts.js:27-38](), [src/camera-block.js:32-40](), [src/ardy/timeline.jsx:94-102]()

---

### Shot and Cut Model
The `cuts.js` module provides a pure functional API for managing the arrangement of shots on the timeline. It enforces a "no-overlap" policy where shots are treated as discrete camera ownership cards [src/cuts.js:1-2]().

*   **Shot Creation**: `createShot` generates a unique ID and sanitizes frame boundaries [src/cuts.js:27-38]().
*   **Editorial Actions**: The system supports `cutAtFrame` (splitting a shot), `addShotAtFrame` (finding free space for a new 2-second clip), and `reorderShot` (moving a shot while keeping its local camera keys intact) [src/cuts.js:70-152]().
*   **Keyframe Sanitization**: `uniqueKeys` ensures that no two camera keys occupy the same frame within a single shot [src/cuts.js:17-25]().

For details, see [Shot and Cut Model](#5.2).

### Timeline UI and Interactions
The `Timeline` component renders the visual representation of the motion workspace. It utilizes a `GRID_STEP_FRAMES` of 10 to align ruler ticks, gridlines, and authored elements [src/ardy/timeline.jsx:56-57]().

*   **Unified Lane**: The "Shots" lane combines boundary editing and camera keyframing. Clicking the `tl-shot-key-surface` adds a camera key at the current framing [src/ardy/timeline.jsx:15-18]().
*   **CameraBlockEditor**: A specialized UI overlay that appears when a shot is selected, allowing users to toggle modes, adjust follow distance/height, and trigger rail drawing [src/ardy/timeline.jsx:94-155]().
*   **Coordinate Mapping**: `frameFromClientX` and `shotBlockGeometry` handle the translation between pixel-space drag events and frame-accurate data [src/ardy/timeline-coordinates.js:4-28]().

For details, see [Timeline UI Component](#5.1).

### Camera Modes and Rail Scheduling
Cameras operate in one of three modes defined in `src/camera-block.js`. The transition between manual keyframing and automated follow/rail logic is managed via the `CameraBlock` configuration.

**Camera Logic Flow**
```mermaid
flowchart LR
    subgraph "Input State"
        A["Frame"]
        B["Subject Position"]
        C["cameraRail Spline"]
    end

    subgraph "Resolution (camera-rail-schedule.js)"
        D{"resolveRailSchedule"}
        D -- "active" --> E["RAIL_OWNER_RAIL"]
        D -- "inactive" --> F["RAIL_OWNER_KEYS"]
    end

    subgraph "Playback"
        E --> G["FollowCamRig / Dolly"]
        F --> H["cameraMoveAt (Lerp)"]
    end

    A --> D
    C --> D
```
Sources: [src/camera-rail-schedule.js:138-150](), [src/camera-rail-schedule.js:160-175]()

*   **Rail Schedule**: `resolveRailSchedule` determines if the dolly is active based on the `railFollow` range and the presence of a valid `cameraRail` [src/camera-rail-schedule.js:138-150]().
*   **Persistence**: `shot-authoring.js` handles schema migrations (v1 to v3) and ensures that global camera settings from legacy versions are correctly mapped to individual shot blocks [src/shot-authoring.js:9-17](), [src/shot-authoring.js:93-112]().

For details, see [Camera Modes and Rail Scheduling](#5.3) and [Camera Follow and Rail Tracks](#5.4).

---

### Child Pages
*   **[Timeline UI Component](#5.1)**: React implementation, zoom/scroll, and drag-and-drop handlers.
*   **[Shot and Cut Model](#5.2)**: Functional logic for shot collisions, resizing, and the `cuts.js` API.
*   **[Camera Modes and Rail Scheduling](#5.3)**: State management for follow/rail modes and persistence migrations.
*   **[Camera Follow and Rail Tracks](#5.4)**: Geometric logic for Steadicam follow, Catmull-Rom splines, and RDP simplification.

---

# Page: Timeline UI Component

# Timeline UI Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/timeline-coordinates.js
- src/ardy/timeline-resize.js
- src/ardy/timeline.jsx
- test/ardy/verify-timeline-coordinates.mjs
- test/ardy/verify-timeline-resize.mjs
- test/verify-timeline-camera.mjs
- test/verify-timeline-shots.mjs

</details>



The Timeline is the primary interface for temporal authoring in CozyClay, serving as a live motion workspace. It operates as a controlled React component that reports interactions via a handler pattern to the main application state, including the character rig and root path systems [src/ardy/timeline.jsx:6-11]().

## Track Architecture

The timeline is organized into four distinct horizontal tracks (lanes), each dedicated to a specific aspect of the animation and shot-authoring process [src/ardy/timeline.jsx:36-47]().

| Lane Name | Data Content | Interaction Model |
| :--- | :--- | :--- |
| **Prompts** | Text-to-motion prompt blocks | 40-frame blocks, draggable and resizable [src/ardy/timeline-resize.js:1-10](). |
| **Full-Body** | IK Keyframes | Markers representing sparse joint posing [src/ardy/timeline.jsx:49-51](). |
| **2D Root** | Waypoints | Temporal markers for spatial pathing [src/ardy/timeline.jsx:12-14](). |
| **Shots** | Unified Shot/Camera blocks | Shot boundaries and camera keyframes [src/ardy/timeline.jsx:15-19](). |

### Grid and Cadence
The timeline utilizes a fixed **20 FPS** cadence, with a default duration of 300 frames (15 seconds) [src/ardy/timeline.jsx:21-22](). Ruler labels and lane gridlines share a `GRID_STEP_FRAMES` cadence of **10 frames**, ensuring that authored elements like camera dots align with visible markers [src/ardy/timeline.jsx:53-57]().

## Coordinate Space and Zoom

The timeline manages three distinct frame-related values to handle zooming and scrolling:
1.  `frameCount`: The actual total frames in the animation.
2.  `displayFrameCount`: The virtual range of frames visible based on the current zoom level [src/ardy/timeline-coordinates.js:7]().
3.  `tlFrame`: The current playhead position.

### Zoom Logic
Zooming is performed via trackpad or wheel gestures over the frame ruler. It modifies the horizontal visual scale without altering the underlying data (duration, waypoints, etc.) [src/ardy/timeline.jsx:23-25]().
*   **Min Zoom**: 1/3 (shows 3x more frames) [src/ardy/timeline.jsx:26]().
*   **Max Zoom**: 8x [src/ardy/timeline.jsx:28]().
*   **Wheel Step**: 50px per zoom step, capped at 3 steps per event to prevent over-scrolling [src/ardy/timeline.jsx:33-34]().

### Coordinate Translation
The `frameFromClientX` function translates mouse positions into frame indices by accounting for the lane's bounding box and the current zoom state [src/ardy/timeline-coordinates.js:4-9]().

## Unified Shot Lane

The `Shots` lane combines shot boundary management with camera keyframing. 

### Shot Boundaries
Each shot is represented as a block with an inclusive range. Gaps between blocks are rendered as "empty" time where the camera remains free [src/ardy/timeline-coordinates.js:19-21]().
*   **Edges**: `tl-shot-edge start` and `end` handles allow for boundary dragging [test/verify-timeline-camera.mjs:82-87]().
*   **Geometry**: Calculated via `shotBlockGeometry` to determine the percentage-based width for CSS rendering [src/ardy/timeline-coordinates.js:21-28]().

### Camera Keyframes
Camera moves are authored as "dots" (`tl-marker cam`) inside the shot blocks [test/verify-timeline-camera.mjs:26]().
*   **Creation**: Left-clicking a block's lower strip (`tl-shot-key-surface`) keys the current viewport framing [test/verify-timeline-camera.mjs:27-28]().
*   **Interaction**: Clicking a dot jumps the playhead; dragging re-times the key; right-clicking removes it [test/verify-timeline-camera.mjs:29-31]().
*   **Uniqueness**: The system enforces frame-unique keys; re-keying an existing frame overwrites the previous framing [test/verify-timeline-camera.mjs:32-33]().

### Camera Block Editor
When a shot is selected, the `CameraBlockEditor` appears above the timeline body [src/ardy/timeline.jsx:94](). It provides controls for:
*   **Modes**: Toggle between `keys`, `follow`, and `rail` [src/ardy/timeline.jsx:72-78]().
*   **Follow Parameters**: Distance, Height, Speed (m/s), and Pitch [src/ardy/timeline.jsx:123-142]().
*   **Advanced**: Damping and Look-ahead (lead) values [src/ardy/timeline.jsx:143-155]().
*   **Blocking**: If `waypointMode` is active, editing and previewing are blocked to prevent state conflicts [src/ardy/timeline.jsx:104-106]().

## Interaction Handlers

The timeline uses a `handlers` ref pattern to communicate with the parent `App.jsx`. This decouples the UI rendering from the complex state logic of the scene and animation engine.

### Interaction Flow: Camera Keyframe Move
This diagram maps the UI interaction to the code entities involved in re-timing a camera key.

```mermaid
sequenceDiagram
    participant U as User (Mouse/Touch)
    participant TL as timeline.jsx
    participant H as Handlers Ref (App.jsx)
    participant S as State (Shots/Cuts)

    U->>TL: Drag ".tl-marker.cam"
    TL->>TL: Calculate frame via frameFromClientX()
    TL->>H: onCameraKeyframeMove(fromFrame, toFrame, shotIndex)
    H->>S: updateShot(index, { cameraKeys: ... })
    S->>S: Filter target frame to ensure uniqueness
    S->>TL: Re-render with updated key positions
```
*Sources: [src/ardy/timeline.jsx:15-19](), [test/verify-timeline-camera.mjs:31-33](), [src/ardy/timeline-coordinates.js:4-9]()*

### System Component Mapping
The following diagram bridges the visual timeline tracks to their corresponding data structures and logic modules.

```mermaid
graph TD
    subgraph "Timeline UI Space"
        P_LANE["Prompts Lane"]
        IK_LANE_UI["Full-Body Lane"]
        ROOT_LANE["2D Root Lane"]
        SHOT_LANE["Shots Lane"]
    end

    subgraph "Code Entity Space"
        PR_RESIZE["timeline-resize.js: promptResizeFrame"]
        IK_DATA["Full-Body IK Keys"]
        WP_DATA["waypoints.js: alignArdyPath"]
        SHOT_MODEL["cuts.js: createShot / addShotAtFrame"]
        CAM_MOVE["camera-move.js: cameraMoveAt"]
    end

    P_LANE --> PR_RESIZE
    IK_LANE_UI --> IK_DATA
    ROOT_LANE --> WP_DATA
    SHOT_LANE --> SHOT_MODEL
    SHOT_LANE --> CAM_MOVE
```
*Sources: [src/ardy/timeline.jsx:36-52](), [src/ardy/timeline-resize.js:7-11](), [src/camera-move.js:36-37](), [test/verify-timeline-shots.mjs:36-38]()*

## Drag Interactions and Constraints

| Interaction | Logic Source | Constraint / Behavior |
| :--- | :--- | :--- |
| **Prompt Resize** | `promptResizeFrame` | Snaps to 40-frame blocks (2s) to prevent exponential growth during drag [src/ardy/timeline-resize.js:7-11](). |
| **Shot Boundary** | `beginShotBoundaryDrag` | Updates `startFrame` or `endFrame` of the shot object [test/verify-timeline-camera.mjs:82-87](). |
| **Playhead Scrub** | `onScrub` | Jumps to the frame calculated from `clientX` [test/verify-timeline-camera.mjs:29](). |
| **Rail Move** | `beginRailMove` | Adjusts the `railFollow` schedule within the shot [test/verify-timeline-camera.mjs:49-51](). |

**Sources:**
* `src/ardy/timeline.jsx`
* `src/ardy/timeline-coordinates.js`
* `src/ardy/timeline-resize.js`
* `test/verify-timeline-camera.mjs`
* `test/verify-timeline-shots.mjs`
* `src/camera-move.js`

---

# Page: Shot and Cut Model

# Shot and Cut Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/camera-block.js
- src/camera-move.js
- src/cuts.js
- test/verify-camera-move.mjs
- test/verify-cuts.mjs

</details>



The **Shot and Cut Model** manages camera ownership and editorial timing within the CozyClay timeline. Unlike a standard linear animation track, CozyClay uses a "card-on-board" metaphor where discrete `Shot` objects own the camera for specific frame ranges. The system enforces non-overlapping constraints while allowing for gaps where a "free camera" (manual user control) takes over.

## Shot Management System (`cuts.js`)

The core logic for manipulating shots is implemented in `src/cuts.js` as a set of pure functions that treat the shot list as an immutable array.

### Data Structure: The Shot Object
A `Shot` is a plain JavaScript object defined by the `createShot` factory function [src/cuts.js:27-38](). It contains:
*   `id`: A unique string generated via `Date.now()` and an incrementing counter [src/cuts.js:10]().
*   `startFrame` / `endFrame`: The inclusive integer range of the shot.
*   `cameraKeys`: An array of keyframes for "keys" mode, sanitized to ensure uniqueness and frame-clamping.
*   `camera`: A `CameraBlock` configuration object [src/camera-block.js:32-40]().

### Key Functions

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `shotIndexAtFrame` | Binary search for a shot index. | Uses `Math.floor` binary search for $O(\log n)$ lookup [src/cuts.js:45-58](). |
| `addShotAtFrame` | Places a new 40-frame card. | If the target frame is occupied, it searches for the next available free range using `freeStart` [src/cuts.js:96-114](). |
| `cutAtFrame` | Splits one shot into two. | Clones the source shot settings and distributes existing `cameraKeys` based on the split point [src/cuts.js:70-88](). |
| `resizeShot` | Adjusts start/end boundaries. | Prevents resizing if the new boundary causes an overlap with adjacent shots [src/cuts.js:116-127](). |
| `reorderShot` | Moves a shot in time. | Shifts the entire block, including local `cameraKeys`, by a calculated delta [src/cuts.js:145-160](). |

### Collision Detection and Sanitization
The system prevents overlapping shots using the `overlaps` helper [src/cuts.js:65-67](). Keyframes within a shot are sanitized by `uniqueKeys`, which ensures only one key exists per frame and that all keys stay within the `[startFrame, endFrame]` boundary [src/cuts.js:17-25]().

### System Entity Mapping: Editorial Actions
This diagram maps natural language editorial actions to the underlying code functions and data transformations.

"Editorial Logic to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Split this shot here'"]
        B["'Move this shot later'"]
        C["'Change shot length'"]
    end

    subgraph "Code Entity Space (src/cuts.js)"
        A --> F1["cutAtFrame()"]
        B --> F2["reorderShot()"]
        C --> F3["resizeShot()"]
        
        F1 --> D1["New Shot ID"]
        F2 --> D2["Frame Delta Shift"]
        F3 --> D3["Overlap Check"]
    end

    subgraph "Data Model"
        D1 --> S["Shot Object"]
        D2 --> S
        D3 --> S
    end
```
Sources: [src/cuts.js:70-88](), [src/cuts.js:116-127](), [src/cuts.js:145-160]()

## Camera Block Configuration

Every shot contains a `CameraBlock`, which defines how the camera behaves during that shot's duration. This is managed in `src/camera-block.js`.

### Camera Modes
The `mode` property determines which subsystem drives the camera transform [src/camera-block.js:4-35]():
1.  **`keys`**: Standard keyframe interpolation using `cameraKeys`.
2.  **`follow`**: A spring-based "Steadicam" system that tracks a subject.
3.  **`rail`**: A spline-based path (Dolly) where the camera position is constrained to a rail.

### Configuration Schema
The `createCameraBlock` function ensures every shot has a valid configuration, defaulting to `keys` mode if none is provided [src/camera-block.js:32-40]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `followCam` | Object | Parameters for follow distance, height, and response [src/camera-block.js:6-14](). |
| `cameraRail` | Array | A list of `{x, z}` points defining the physical track [src/camera-block.js:16-18](). |
| `railFollow` | Object | Scheduling logic for rail movement (e.g., `range` mode) [src/camera-block.js:20-29](). |

Sources: [src/camera-block.js:4-60]()

## Interpolation and Interpolated Framing

When in `keys` mode, the camera position and rotation are calculated via `cameraAtFrame` [src/cuts.js:180-184](). This function delegates to `cameraMoveAt` in `src/camera-move.js`.

### Subject-Centric Interpolation
CozyClay does not perform linear interpolation on raw world coordinates. Instead, it uses **Subject-Centric Interpolation** in `interpolateFraming` [src/camera-move.js:93-113]():
1.  **Decomposition**: The start and end framings are decomposed into distance ($r$), azimuth (angle around subject), and height relative to a subject anchor [src/camera-move.js:63-77]().
2.  **Shortest Arc**: Azimuthal rotation is calculated using `shortestArc` to ensure the camera takes the most direct path around the subject rather than cutting through them [src/camera-move.js:42-47]().
3.  **Focal Length**: The lens interpolates in focal millimeters (which mimics physical zoom ring movement) rather than raw FOV degrees [src/camera-move.js:111-112]().

### Data Flow: Frame to Transform
This diagram illustrates the flow from a frame number to the final interpolated camera framing.

"Frame-to-Framing Data Flow"
```mermaid
flowchart LR
    F["Frame Number"] --> S["shotAtFrame()"]
    S --> K["Extract cameraKeys"]
    K --> M["cameraMoveAt()"]
    
    subgraph "src/camera-move.js"
        M --> D["decompose()"]
        D --> I["interpolateFraming()"]
        I --> SA["shortestArc()"]
        I --> EA["easeInOut()"]
    end
    
    I --> OUT["Final Framing (pos, yaw, pitch, fov)"]
```
Sources: [src/cuts.js:180-184](), [src/camera-move.js:93-113](), [src/camera-move.js:42-47](), [src/camera-move.js:53-55]()

## Move Classification

The system includes a geometric classifier, `classifyMove`, which analyzes the relationship between two framings to generate cinematic labels (e.g., "Push-in", "Crane up", "Dolly-zoom") [src/camera-move.js:139-164]().

*   **Static Detection**: If the camera moves less than 0.12m, it is classified as "Static" [src/camera-move.js:160-170]().
*   **Dolly-Zoom (Vertigo)**: If the distance changes significantly but the subject's screen size remains constant (within a 15% drift budget), it is labeled a "Dolly-zoom" [src/camera-move.js:127-128]().
*   **Tempo**: Speed is calculated by physical travel distance over time, adding "slow" or "fast" modifiers to the phrase [src/camera-move.js:156-158]().

Sources: [src/camera-move.js:116-174]()

---

# Page: Camera Modes and Rail Scheduling

# Camera Modes and Rail Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/camera-block.js
- src/camera-rail-schedule.js
- src/cuts.js
- src/shot-authoring.js
- test/verify-camera-rail-schedule.mjs
- test/verify-cuts.mjs
- test/verify-shot-authoring.mjs

</details>



Camera behavior in CozyClay is managed through **Camera Blocks**, which are data structures owned by individual **Shots** on the timeline. The system supports three distinct operational modes: manual keyframing, automated character following, and spline-based rail movement.

## Camera Modes

The camera operates in one of three modes defined by `CAMERA_MODES` [src/camera-block.js:4](). Each mode determines how the camera's position, rotation, and field of view (FOV) are calculated at any given frame.

| Mode | Description | Key Code Entities |
| :--- | :--- | :--- |
| `keys` | Manual interpolation between authored `cameraKeys`. | `repairKeys` [src/shot-authoring.js:58](), `uniqueKeys` [src/cuts.js:17]() |
| `follow` | Automated tracking of a character based on spring-arm parameters. | `CAMERA_FOLLOW_DEFAULTS` [src/camera-block.js:6](), `repairFollowCam` [src/shot-authoring.js:120]() |
| `rail` | The camera follows a Catmull-Rom spline (rail) while tracking a target. | `isRailUsable` [src/camera-rail-schedule.js:38](), `repairRail` [src/shot-authoring.js:130]() |

### Data Flow: Mode Selection
A shot's camera mode is stored in the `camera.mode` property. If a shot is set to `rail` but the `cameraRail` geometry is missing or invalid (less than 2 points), the system automatically falls back to `follow` mode [src/shot-authoring.js:152-153]().

Sources: [src/camera-block.js:4-14](), [src/shot-authoring.js:44-52](), [src/shot-authoring.js:146-154]()

## Shot Authoring and Persistence

The `shot-authoring.js` module manages the lifecycle of shot data, including validation, repair, and version migration.

### Schema Migration (v1 → v2 → v3)
CozyClay has evolved from a global camera model to a per-shot ownership model. The persistence layer handles three versions:

1.  **v1**: Single global timeline with one set of `cameraKeys` and one `followCam` setting [test/verify-shot-authoring.mjs:132-138]().
2.  **v2**: Introduction of multiple `shots`, but camera settings (`followCam`, `cameraRail`) remained global [test/verify-shot-authoring.mjs:93-101]().
3.  **v3 (Current)**: Each `Shot` owns its own `CameraBlock`. Global settings are migrated by duplicating them into every repaired shot [src/shot-authoring.js:90-107]().

### Repair and Sanitization
To ensure stability, the system performs aggressive repair on loaded data:
*   **`repairShots`**: Ensures shots are sorted by `startFrame`, removes overlaps, and fills `endFrame` gaps for legacy v3 bodies [src/shot-authoring.js:76-108]().
*   **`repairKeys`**: Clamps keyframes to the shot's boundaries and ensures frame numbers are finite integers [src/shot-authoring.js:58-74]().
*   **`repairCamera`**: Validates the nested `CameraBlock`, ensuring modes are recognized and follow parameters stay within `FOLLOW_BOUNDS` [src/shot-authoring.js:120-154]().

### Persistence Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Persistence Space"
        JSON["LocalStorage JSON"]
        V1["v1: Global Keys"]
        V2["v2: Global Follow/Rail"]
        V3["v3: Per-Shot CameraBlock"]
    end

    subgraph "Code Entity Space"
        RSA["readShotAuthoring()"]
        CSAD["createShotAuthoringDocument()"]
        RS["repairShots()"]
        RC["repairCamera()"]
        MC["migratedCamera()"]
    end

    JSON --> RSA
    RSA --> V1
    RSA --> V2
    RSA --> V3
    
    V1 --> MC
    V2 --> MC
    V3 --> RS
    
    MC --> RC
    RS --> RC
    RC --> CSAD
```
Sources: [src/shot-authoring.js:9-18](), [src/shot-authoring.js:76-108](), [src/shot-authoring.js:146-165](), [test/verify-shot-authoring.mjs:53-109]()

## Rail Scheduling

The **Rail Follow Schedule** determines *when* a camera should be attached to a rail during a shot. While the `cameraRail` defines the spatial path, the `railFollow` object defines the temporal window.

### Schedule States
The function `resolveRailSchedule` [src/camera-rail-schedule.js:138]() resolves the persisted state into one of several runtime kinds:
*   **`RAIL_SCHEDULE_RANGE`**: A user-authored clip with an explicit `startFrame` and `endFrame` [src/camera-rail-schedule.js:27]().
*   **`RAIL_SCHEDULE_LEGACY`**: A default state where the rail is active for the entire timeline (used when `railFollow` is null) [src/camera-rail-schedule.js:28]().
*   **`RAIL_SCHEDULE_OFF`**: Explicitly disabled by the user [src/camera-rail-schedule.js:26]().
*   **`RAIL_SCHEDULE_NONE` / `TOO_SHORT`**: Safety states for invalid geometry or timelines shorter than `RAIL_FOLLOW_MIN_FRAMES` (10 frames) [src/camera-rail-schedule.js:21-25]().

### Rail Ownership Logic
The `railCameraOwner` function resolves which sub-system controls the camera at a specific frame. The `MoveRig` (keys) and `FollowCamRig` (rail/follow) must never both attempt to control the camera simultaneously.

```mermaid
graph TD
    Start["railCameraOwner(shot, frame)"]
    ModeCheck{"shot.camera.mode == 'rail'?"}
    ScheduleCheck{"resolveRailSchedule()"}
    ActiveCheck{"activeAt(schedule, frame)?"}
    
    Start --> ModeCheck
    ModeCheck -- "No" --> OwnerKeys["RAIL_OWNER_KEYS"]
    ModeCheck -- "Yes" --> ScheduleCheck
    ScheduleCheck --> ActiveCheck
    
    ActiveCheck -- "Yes" --> OwnerRail["RAIL_OWNER_RAIL"]
    ActiveCheck -- "No" --> OwnerKeys
```
Sources: [src/camera-rail-schedule.js:21-34](), [src/camera-rail-schedule.js:138-160](), [src/camera-rail-schedule.js:166-176]()

### Range Manipulation
The system provides pure functions for manipulating the rail schedule without side effects:
*   **`clampRailRange`**: Clamps an authored range to the timeline length while maintaining the 10-frame minimum [src/camera-rail-schedule.js:80-83]().
*   **`moveRailRange`**: Shifts the entire clip by a `delta`, preserving its duration and staying within timeline bounds [src/camera-rail-schedule.js:90-102]().
*   **`resizeRailRange`**: Moves one edge (`start` or `end`) while keeping the other fixed, respecting the `RAIL_FOLLOW_MIN_FRAMES` constraint [src/camera-rail-schedule.js:111-129]().

Sources: [src/camera-rail-schedule.js:80-129](), [test/verify-camera-rail-schedule.mjs:101-125]()

---

# Page: Camera Follow and Rail Tracks

# Camera Follow and Rail Tracks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/camera-follow.js
- src/camera-rail-schedule.js
- src/controls.jsx
- src/planview.jsx
- src/shot-authoring.js
- test/verify-camera-follow.mjs
- test/verify-camera-rail-schedule.mjs
- test/verify-shot-authoring.mjs

</details>



The camera follow system in CozyClay provides a deterministic, physics-based method for authoring cinematic tracking shots. Unlike standard keyframe interpolation, which ignores subject behavior between keys, the follow system derives the camera's trajectory from the subject's per-frame motion. It consists of three primary components: a **Rail** (spatial constraint), a **Dolly Grip** (longitudinal movement), and an **Operator** (framing and aim).

### System Overview and Code Entities

The follow system bridges the gap between manual viewport framing and automated motion. The following diagram maps the natural language concepts to their specific code implementations.

**Entity Mapping: Follow System**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical Rail"]
        B["Dolly Grip (Pusher)"]
        C["Camera Operator (Aim)"]
        D["Steadicam (Free Follow)"]
    end

    subgraph "Code Entity Space"
        A --> A1["buildRail()"]
        A --> A2["CatmullRomCurve3"]
        B --> B1["buildRailFollowTrack()"]
        B --> B2["bestSNear()"]
        C --> C1["aimAngles()"]
        C --> C2["springStep()"]
        D --> D1["buildFollowTrack()"]
        D --> D2["travelDirections()"]
    end

    [src/camera-follow.js:1-18]()
```
Sources: [src/camera-follow.js:1-18](), [src/camera-follow.js:163-176](), [src/camera-follow.js:219-232]()

---

### 1. The Rail Spline (buildRail)

The camera rail is a spatial constraint defined by a series of 2D points on the scene floor.

*   **Simplification**: Before building a rail, raw input strokes are processed via `simplifyStroke`, which uses the **Ramer-Douglas-Peucker (RDP)** algorithm to collapse jitter and redundant points into a clean path [src/camera-follow.js:347-368]().
*   **Spline Generation**: `buildRail` takes these points and constructs a **Catmull-Rom spline** using `THREE.CatmullRomCurve3`. This ensures the rail is smooth and continuous [src/camera-follow.js:370-385]().
*   **Arc-Length Parametrization**: The system pre-calculates the curve length to allow the Dolly Grip to move in meters per second rather than abstract U-coordinates [src/camera-follow.js:382-384]().

Sources: [src/camera-follow.js:347-385](), [test/verify-camera-follow.mjs:115-136]()

---

### 2. The Dolly Grip Logic

The Dolly Grip is responsible for pushing the camera along the rail to maintain a specific distance from the subject.

#### `buildRailFollowTrack`
This function integrates the camera position over the duration of the shot. It is purely deterministic; given the same subject trajectory and rail, it will always produce the identical track [src/camera-follow.js:219-225]().

*   **Backtrack Penalty**: To prevent the camera from oscillating or "hunting" when the subject moves erratically, the search for the next rail position (`bestSNear`) includes a `backtrackPenalty`. This biases the camera toward moving forward along the rail [src/camera-follow.js:296-310]().
*   **Speed Capping**: The dolly respects `maxDollySpeed` (default 4 m/s), ensuring the camera behaves like a physical piece of equipment rather than an instantaneous teleporting object [src/camera-follow.js:103-105](), [src/camera-follow.js:324-325]().
*   **Search Optimization**: `bestSNear` performs a local search around the current arc-length `s` to find the point on the rail that best satisfies the requested `distance` from the subject [src/camera-follow.js:285-312]().

**Dolly Grip Data Flow**
```mermaid
flowchart LR
    Subj["Subject Position"] --> Search["bestSNear Search"]
    Rail["Rail Geometry"] --> Search
    PrevS["Previous S (Arc Length)"] --> Search
    
    Search --> Penalty{"Backtrack Penalty?"}
    Penalty --> NextS["New S Position"]
    NextS --> Cap["Speed Cap (maxDollySpeed)"]
    Cap --> FinalPos["Camera World Pos"]
    
    [src/camera-follow.js:285-330]()
```
Sources: [src/camera-follow.js:285-330](), [src/camera-follow.js:103-105](), [test/verify-camera-follow.mjs:142-155]()

---

### 3. The Steadicam System (Free Follow)

When no rail is present, `buildFollowTrack` implements a "Steadicam" behavior.

*   **Directional Blending**: The system calculates `travelDirections` by smoothing the subject's velocity vector. The camera attempts to stay "behind" the subject relative to this direction [src/camera-follow.js:111-140]().
*   **Spring Dynamics**: Position and aim are governed by `springStep`, a semi-implicit Euler step of a critically damped spring. This allows the camera to "chase" the subject with organic weight and lag [src/camera-follow.js:20-30]().
*   **Lead Logic**: The "Operator" looks at a point ahead of the subject based on their current velocity (`lead` parameter), mimicking how a real operator anticipates motion [src/camera-follow.js:85-86](), [src/camera-follow.js:192-195]().

Sources: [src/camera-follow.js:20-30](), [src/camera-follow.js:111-140](), [src/camera-follow.js:169-217]()

---

### 4. Determinism and Scheduling

CozyClay guarantees that camera behavior is identical during scrubbing, playback, and video rendering.

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Fixed Time Step** | Integration uses a constant `dt` (1/fps) regardless of render frame rate. | [src/camera-follow.js:11-14]() |
| **Pure Functions** | `buildFollowTrack` and `buildRailFollowTrack` have no side effects. | [src/camera-follow.js:169-219]() |
| **Rail Scheduling** | `resolveRailSchedule` determines when a rail is active (Legacy, Range, or Off). | [src/camera-rail-schedule.js:138-150]() |
| **Minimum Length** | Rail clips must be at least 10 frames to prevent physics glitches. | [src/camera-rail-schedule.js:21]() |

#### Rail Schedule States
The `railFollow` field in the `shotDocument` manages the lifecycle of a rail track:
1.  **Legacy**: Field is `null`; the rail covers the entire timeline [src/camera-rail-schedule.js:142]().
2.  **Range**: Explicit `{startFrame, endFrame}`; the rail is only active during this window [src/camera-rail-schedule.js:144-148]().
3.  **Off**: Explicitly disabled; camera reverts to keyframes or free follow [src/camera-rail-schedule.js:143]().

Sources: [src/camera-follow.js:11-14](), [src/camera-rail-schedule.js:21-33](), [src/camera-rail-schedule.js:138-150](), [test/verify-camera-rail-schedule.mjs:50-88]()

---

### 5. Framing and Measurement

To convert a manual camera placement into follow parameters, `followFramingFromCamera` reverses the math:
*   **Distance/Height**: Measured directly from the camera's world position relative to the subject [src/camera-follow.js:66-71]().
*   **Pitch Offset**: Calculated as the difference between the manual tilt and the "automatic aim" (which targets the subject's chest at `aimHeight`) [src/camera-follow.js:68-72]().

Sources: [src/camera-follow.js:66-74](), [test/verify-camera-follow.mjs:33-40]()

---

# Page: ARDY Motion Generation

# ARDY Motion Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/client.js
- src/ardy/waypoints.js
- src/poses.js
- test/ardy/verify-browser-motion.mjs
- test/ardy/verify-sequence-bridge.mjs
- tools/ardy/BRIDGE.md
- tools/ardy/bridge.mjs
- tools/ardy/run-on-box.sh
- tools/ardy/run-sequence-on-box.sh

</details>



ARDY Motion Generation is the subsystem responsible for producing high-fidelity character animations from natural language prompts, 2D root waypoints, and sparse pose constraints. The pipeline bridges the CozyClay React SPA with a heavy-duty Python-based motion generation backend (based on the ARDY architecture).

The system supports three primary generation modes:
1.  **Free Generation**: Producing motion from a text prompt alone.
2.  **Constrained Generation**: Pinning specific full-body poses at specific frames or guiding the character along a 2D ground path (waypoints).
3.  **Sequence Generation**: Chaining multiple prompts autoregressively to create long-form continuous motion [tools/ardy/bridge.mjs:140-152]().

### System Architecture Overview

The architecture consists of a browser-side client, a Node.js "bridge" sidecar, and a Python execution layer. This separation allows the frontend to remain a static SPA while delegating heavy GPU/CPU workloads to a local or remote worker.

```mermaid
graph TD
    subgraph "Browser (Natural Language & UI Space)"
        UI["Timeline / Pose Studio"]
        Client["src/ardy/client.js"]
    end

    subgraph "Node.js (Code Entity / Orchestration Space)"
        Bridge["tools/ardy/bridge.mjs"]
        Runner["tools/ardy/runners/index.mjs"]
        Proc["tools/ardy/runners/proc.mjs"]
    end

    subgraph "Python / Remote (Motion Engine Space)"
        Worker["cclay_worker.py"]
        GenScript["cclay_constrained_generate.py"]
        SeqScript["cclay_sequence_generate.py"]
        Llama["Llama 3 Text Encoder"]
    end

    UI -- "Prompt / Waypoints" --> Client
    Client -- "HTTP POST /ardy/generate" --> Bridge
    Bridge -- "spawn()" --> Runner
    Runner -- "SSH / Local Process" --> Worker
    Worker -- "Tensor Rollout" --> SeqScript
    SeqScript -- ".npz Motion" --> Bridge
    Bridge -- "Streaming NDJSON" --> Client
```
**Sources:** [tools/ardy/BRIDGE.md:3-13](), [tools/ardy/bridge.mjs:74-78](), [src/ardy/client.js:85-91]()

---

## Subsystems

### 6.1 ARDY Bridge and HTTP API
The `bridge.mjs` sidecar is a dependency-free Node.js process that acts as a proxy between the browser and the motion generation scripts. It handles security (allowlisting motion IDs), process supervision (killing orphaned SSH sessions), and backend selection. It supports a **Local Mode** (running via a persistent `cclay_worker.py`) and a **Remote Mode** (running via SSH on a GPU-enabled box).

For details, see [ARDY Bridge and HTTP API](#6.1).

**Sources:** [tools/ardy/BRIDGE.md:1-13](), [tools/ardy/bridge.mjs:18-34]()

### 6.2 Waypoints and Root Path Guidance
The `waypoints.js` module handles the transformation of 2D user-authored paths into ARDY-compatible constraints. It uses a **C1 Cubic Hermite Spline** to densify sparse waypoints, ensuring that the character's gait remains natural while adhering to the authored path. It also enforces physical limits such as `WAYPOINT_SPEED_MAX_MPS` to prevent "ice-skating" artifacts.

For details, see [Waypoints and Root Path Guidance](#6.2).

**Sources:** [src/ardy/waypoints.js:42-106](), [tools/ardy/bridge.mjs:60-67]()

### 6.3 Python Generation Scripts
The core motion generation logic resides in specialized Python scripts. These scripts interface with the ARDY model weights and the Llama 3 text encoder. 
*   `cclay_constrained_generate.py`: Handles single-block pose and path constraints.
*   `cclay_sequence_generate.py`: Manages multi-prompt autoregressive rollouts, maintaining continuity between segments.
*   `cclay_motion_edit.py`: Allows for "surgical" edits to existing motions using sparse IK constraints.

For details, see [Python Generation Scripts](#6.3).

**Sources:** [test/ardy/verify-sequence-bridge.mjs:54-83](), [test/ardy/verify-sequence-bridge.mjs:111-121](), [tools/ardy/BRIDGE.md:81-86]()

---

## Data Flow: Pose to Motion

The following diagram illustrates how a user's intent (Natural Language + Poses) is transformed into the final `.npz` motion format used for playback.

```mermaid
sequenceDiagram
    participant UI as React UI
    participant WP as waypoints.js
    participant BR as bridge.mjs
    participant PY as cclay_sequence_generate.py
    participant NPZ as npz.mjs

    UI->>WP: densifyArdyWaypoints(sparseKeys)
    WP-->>UI: Dense Position/Heading Pins
    UI->>BR: POST /ardy/generate (JSON)
    BR->>NPZ: motionArraysToNpzMembers()
    BR->>PY: --root-2d pins --segment prompts
    PY->>PY: Root2DConstraintSet + Text Encoding
    PY-->>BR: out.npz
    BR-->>UI: Stream "done" event with run-id
```
**Sources:** [src/ardy/waypoints.js:108-118](), [tools/ardy/bridge.mjs:138-152](), [test/ardy/verify-sequence-bridge.mjs:79-83]()

### Key Constraints and Limits
The system enforces strict boundaries to ensure the motion model remains within its trained distribution:

| Constraint | Value | Description |
| :--- | :--- | :--- |
| `WAYPOINTS_MAX` | 32 | Maximum sparse authored root keys [tools/ardy/bridge.mjs:63](). |
| `WAYPOINT_CLIP_MAX_S` | 10s | Maximum duration for a single constrained segment [tools/ardy/bridge.mjs:64](). |
| `FPS` | 20 | The ARDY Core model's native sampling rate [tools/ardy/bridge.mjs:60](). |
| `ROOT_2D_RANGE_M` | 20m | The spatial boundary for root movement [tools/ardy/bridge.mjs:61](). |

**Sources:** [tools/ardy/bridge.mjs:60-67]()

---

# Page: ARDY Bridge and HTTP API

# ARDY Bridge and HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/waypoints.js
- src/poses.js
- test/ardy/verify-browser-motion.mjs
- test/ardy/verify-sequence-bridge.mjs
- tools/ardy/BRIDGE.md
- tools/ardy/bridge.mjs
- tools/ardy/cclay_worker.py
- tools/ardy/run-local.mjs
- tools/ardy/run-on-box.sh
- tools/ardy/run-sequence-on-box.sh
- tools/ardy/runners/index.mjs
- tools/ardy/runners/local.mjs
- tools/ardy/runners/proc.mjs
- tools/ardy/runners/remote.mjs
- tools/ardy/setup-local.mjs

</details>



The ARDY Bridge is a dependency-free Node.js sidecar process (`tools/ardy/bridge.mjs`) that acts as a secure intermediary between the CozyClay static SPA and the ARDY motion generation backend. It enables the full motion generation loop—including pose-to-NPZ conversion and remote constrained generation—without requiring the CozyClay frontend to handle low-level system processes or SSH sessions directly [tools/ardy/BRIDGE.md:3-9]().

The bridge is designed to be optional and development-only. When inactive, the UI gracefully hides generation features, and the production build maintains no dependency on it [tools/ardy/BRIDGE.md:11-13]().

## Architecture and Process Supervision

The bridge uses a backend-agnostic architecture where the specific execution logic is encapsulated in **Runners** [tools/ardy/bridge.mjs:74-78](). It manages the lifecycle of generation tasks using a process-group supervision model to prevent orphaned processes [tools/ardy/runners/proc.mjs:1-9]().

### Process Supervision Data Flow

The `globalChildren` Set tracks all active child processes. When a client disconnects or the bridge is terminated, `killGroup` is invoked to send `SIGTERM` (and a `SIGKILL` backup) to the entire process group [tools/ardy/runners/proc.mjs:14-37]().

```mermaid
graph TD
    subgraph "CozyClay UI (Browser)"
        UI["UI Fetch Client"]
    end

    subgraph "ARDY Bridge (Node.js)"
        Server["http.createServer"]
        Runner["Runner (Local/Remote)"]
        Proc["proc.mjs (spawnTracked)"]
        Allowlist["Motion Allowlist"]
    end

    subgraph "Generation Backend"
        Worker["cclay_worker.py (Local)"]
        SSH["SSH Session (Remote)"]
    end

    UI -- "POST /ardy/generate" --> Server
    Server -- "validate request" --> Runner
    Runner -- "build argv" --> Proc
    Proc -- "spawn detached" --> Worker
    Proc -- "spawn detached" --> SSH
    Proc -- "stream stdout" --> Server
    Server -- "chunked transfer" --> UI
    
    %% Sources: tools/ardy/bridge.mjs:36-45, tools/ardy/runners/proc.mjs:1-9
```
**Sources:** [tools/ardy/bridge.mjs:36-45](), [tools/ardy/runners/proc.mjs:1-9](), [tools/ardy/BRIDGE.md:22-25]()

## Backend Selection

The bridge selects exactly one backend at startup based on environment variables [tools/ardy/runners/index.mjs:4-12]():

| Mode | Trigger Condition | Implementation |
| :--- | :--- | :--- |
| **Remote** | `CCLAY_ARDY_MODE=remote` OR `CCLAY_ARDY_HOST` is set | `createRemoteRunner` [tools/ardy/runners/remote.mjs:45]() |
| **Local** | `CCLAY_ARDY_MODE=local` OR No host configured | `createLocalRunner` [tools/ardy/runners/local.mjs]() |

### Local Backend and Persistent Worker
The local backend utilizes `cclay_worker.py`, a persistent TCP worker (default port 9552) that keeps the motion model warm in VRAM [tools/ardy/cclay_worker.py:7-16](). This eliminates the multi-minute GPU kernel compilation and model loading overhead for subsequent requests [tools/ardy/cclay_worker.py:189-191](). It also implements a `_CachingEncoder` to store Llama-3 text embeddings under `~/.cozyclay/embed-cache` [tools/ardy/cclay_worker.py:118-125]().

### Remote Backend
The remote runner (`runners/remote.mjs`) communicates via SSH. It uses `run-on-box.sh` and `run-sequence-on-box.sh` to push inputs, execute the generator, and pull resulting NPZ files back to the local `out/` directory [tools/ardy/runners/remote.mjs:4-9]().

**Sources:** [tools/ardy/runners/index.mjs:17-23](), [tools/ardy/cclay_worker.py:7-34](), [tools/ardy/runners/remote.mjs:29-34]().

## HTTP API Endpoints

All endpoints are prefixed with `/ardy` and are proxied by the Vite dev server to `127.0.0.1:5181` [tools/ardy/BRIDGE.md:10-13]().

### `GET /ardy/health`
Probes the backend status. Successes and failures are cached for 5 seconds to prevent hammering SSH [tools/ardy/bridge.mjs:53-54]().
* **Returns**: `{ ok: boolean, host: string, encoder: number, device: string }` [tools/ardy/bridge.mjs:116-117]().

### `GET /ardy/bases`
Lists available `.npz` motion files on the backend from `outputs/` and `outputs/omb/` [tools/ardy/bridge.mjs:81-85]().
* **Validation**: Only plain, metacharacter-free relative paths matching `SAFE_BASE_PATH` are accepted [tools/ardy/bridge.mjs:85-86]().

### `POST /ardy/generate`
The primary generation endpoint. It supports three modes based on the request body:
1.  **Pose Mode**: Pins a full-body pose from an uploaded NPZ onto a specific frame [tools/ardy/run-on-box.sh:20-25]().
2.  **Waypoints Mode**: Constrains the root path via a 2D spline without full-body pins [tools/ardy/run-on-box.sh:26-33]().
3.  **Free Mode**: Unconstrained generation [tools/ardy/run-on-box.sh:34-37]().

### `GET /ardy/motions/<run-id>`
Serves generated NPZ files.
* **Security**: Files are only served if their `run-id` exists in the in-memory `MOTION_ALLOWLIST`. The ID is a lookup key, never a file path [tools/ardy/bridge.mjs:29-31, 68-72]().

**Sources:** [tools/ardy/bridge.mjs:109-158](), [tools/ardy/run-on-box.sh:20-37](), [tools/ardy/BRIDGE.md:109-152]().

## Waypoints and Root Guidance

The `waypoints.js` module handles the transformation between CozyClay scene space and ARDY's clip-local coordinate system [src/ardy/waypoints.js:4-9]().

### Root Path Transformation Logic
1.  **Rebasing**: The first waypoint is treated as the origin `(0,0)`.
2.  **Rotation**: The actor's scene-world yaw is removed so ARDY generates relative to the actor's forward vector [src/ardy/waypoints.js:10-26]().
3.  **Densification**: Sparse authored keys (2 to 32) are interpolated using a **Cubic Hermite C1 Spline** to ensure continuous velocity and prevent "hitching" at waypoints [src/ardy/waypoints.js:42, 108-118]().

```mermaid
graph LR
    subgraph "CozyClay Space"
        W1["Waypoint (World X, Z)"]
        Rot["Actor Rotation (Deg)"]
    end

    subgraph "Transformation (waypoints.js)"
        toArdy["toArdyWaypoints"]
        Densify["densifyArdyWaypoints"]
        Spline["C1 Hermite Spline"]
    end

    subgraph "ARDY Space"
        AW["Local Waypoints (x, z, heading)"]
    end

    W1 --> toArdy
    Rot --> toArdy
    toArdy --> Densify
    Densify --> Spline
    Spline --> AW
    
    %% Sources: src/ardy/waypoints.js:10-26, 42-158
```
**Sources:** [src/ardy/waypoints.js:10-26](), [src/ardy/waypoints.js:108-118](), [test/ardy/verify-sequence-bridge.mjs:39-42]().

## Security Model

The bridge implements a strict security posture as defined in `BRIDGE.md` [tools/ardy/bridge.mjs:18-34]():
*   **Loopback Only**: Binds strictly to `127.0.0.1` [tools/ardy/bridge.mjs:51]().
*   **Shell Injection Prevention**: All children are spawned with an `argv` array; request data never reaches a shell string [tools/ardy/bridge.mjs:20-22]().
*   **Validation**: Every request field is validated (e.g., `PROMPT_MAX_CHARS`, `WAYPOINTS_MAX`, `DURATION_MAX`) [tools/ardy/bridge.mjs:55-64]().
*   **Path Sanitization**: `SAFE_BASE_PATH` regex ensures only authorized relative paths are used in backend commands [tools/ardy/bridge.mjs:85-86]().
*   **Allowlist Lookup**: The `/ardy/motions/` endpoint uses an in-memory lookup table; it never accepts a raw file path from the URL [tools/ardy/bridge.mjs:29-31]().

**Sources:** [tools/ardy/bridge.mjs:18-34](), [tools/ardy/bridge.mjs:51-72](), [tools/ardy/BRIDGE.md:18-33]().

---

# Page: Waypoints and Root Path Guidance

# Waypoints and Root Path Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/prompt-clips.js
- src/ardy/waypoints.js
- src/poses.js
- test/ardy/verify-browser-motion.mjs
- test/ardy/verify-prompt-move.mjs
- tools/ardy/bridge.mjs
- tools/ardy/run-on-box.sh
- tools/ardy/run-sequence-on-box.sh

</details>



The waypoints system in CozyClay provides the geometric foundation for ARDY motion generation. It translates high-level authored paths from the 3D scene into constrained root trajectories that the ARDY motion model can follow. This process involves coordinate space transformations, path densification using cubic splines, and rigorous validation against physical limits.

## Overview of the Generation Pipeline

The waypoints module serves as the bridge between the **Scene Space** (where users place objects) and the **ARDY Clip-Local Space** (where the motion model operates).

1.  **Authoring**: User defines sparse waypoints in the Plan View.
2.  **Transformation**: `toArdyWaypoints` converts scene coordinates to actor-relative coordinates [src/ardy/waypoints.js:10-26]().
3.  **Densification**: `densifyArdyWaypoints` applies a cubic Hermite spline to create a smooth, continuous path [src/ardy/waypoints.js:42-157]().
4.  **Validation**: `judgeAuthoredPath` ensures the path respects the physical limits of the motion model [src/ardy/waypoints.js:235-263]().
5.  **Execution**: The processed waypoints are sent via `bridge.mjs` to the generation scripts [tools/ardy/bridge.mjs:20-33]().

## Coordinate Space Transformation

ARDY root constraints must live in the actor's clip-local coordinates. Because CozyClay allows the Subject to be rotated and translated as a scene object, these transforms must be neutralized before generation.

| Space | Description |
| :--- | :--- |
| **Scene Space** | Global world coordinates (Y-up). |
| **Clip-Local Space** | Origin (0,0,0) is at the actor's position at Frame 0. Heading 0 is the actor's initial forward vector. |

The `toArdyWaypoints` function performs this rebase by subtracting the origin waypoint and rotating the resulting vector by the inverse of the `actorRotationDeg` [src/ardy/waypoints.js:10-25]().

**Sources:** [src/ardy/waypoints.js:5-26]()

## Path Densification and Spline Interpolation

Authored paths are typically sparse (e.g., a start and end point). Sending sparse points directly to the generator can cause "ice-skating" or robotic pivots. `densifyArdyWaypoints` solves this by resampling the path.

### Cubic Hermite C1 Spline
The system uses a **C1 cubic Hermite spline** rather than a simple C0 polyline. A C0 polyline causes instantaneous direction flips and speed jumps at waypoints, which the motion model struggles to reconcile. The Hermite approach:
*   Keeps authored pins exact [src/ardy/waypoints.js:115-116]().
*   Turns corners into arcs where direction and speed ramp continuously [src/ardy/waypoints.js:116-117]().
*   Calculates velocity as the finite-difference average of segment velocities [src/ardy/waypoints.js:133-135]().

### Sampling Logic
*   **Spacing**: A sample is emitted roughly every 8 frames (approx. 0.4s at 20fps) [src/ardy/waypoints.js:42]().
*   **Heading**: Each sample heading is the path tangent, calculated via central difference [src/ardy/waypoints.js:159-162]().
*   **Stalls**: If the distance between waypoints is below `WAYPOINT_HOLD_EPS_M` (0.06m), it is treated as a deliberate hold [tools/ardy/bridge.mjs:67](), [src/ardy/waypoints.js:132]().

**Sources:** [src/ardy/waypoints.js:42-162](), [tools/ardy/bridge.mjs:60-67]()

## Path Limits and Validation

To prevent the generation of physically impossible motions, the system enforces `PATH_LIMITS`.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `speedMaxMps` | 3.0 m/s | Maximum walking/running speed allowed for authoring. |
| `clipMaxS` | 10.0 s | Maximum duration for a single constrained generation pass. |
| `ROOT_2D_RANGE_M` | 20.0 m | Maximum horizontal displacement from origin. |

The `judgeAuthoredPath` function checks every segment of the authored path. If a segment requires a speed exceeding `speedMaxMps`, it returns an error object containing the `offendingIndex` to provide UI feedback [src/ardy/waypoints.js:235-263]().

**Sources:** [src/ardy/waypoints.js:218-226](), [src/ardy/waypoints.js:235-263](), [tools/ardy/bridge.mjs:61-66]()

## Two-Pass Generation Mode

The system supports a "two-pass" mode for generating motions when a base clip is not provided or when generating from scratch.

### Logical Data Flow: Authoring to Generation
This diagram bridges the Natural Language concepts (Path, Speed) to the Code Entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Draws Path"]
        B["Path is too fast"]
        C["Smooth Motion"]
    end

    subgraph "Code Entity Space"
        A --> D["PlanBoard interaction"]
        D --> E["toArdyWaypoints()"]
        E --> F["densifyArdyWaypoints()"]
        F --> G["Cubic Hermite Spline"]
        G --> C
        
        E --> H["judgeAuthoredPath()"]
        H --> I["PATH_LIMITS.speedMaxMps"]
        I --> B
        
        F --> J["bridge.mjs /ardy/generate"]
        J --> K["run-on-box.sh"]
    end
```
**Sources:** [src/ardy/waypoints.js:10-42](), [src/ardy/waypoints.js:235-240](), [tools/ardy/bridge.mjs:20-33]()

### Generation Execution Flow
The `run-on-box.sh` script manages the remote execution logic, distinguishing between Pose, Waypoint, and Free modes.

```mermaid
sequenceDiagram
    participant UI as React UI
    participant BR as bridge.mjs
    participant SH as run-on-box.sh
    participant PY as cclay_constrained_generate.py

    UI->>BR: POST /ardy/generate (waypoints, prompt)
    BR->>BR: Validate waypoints against PATH_LIMITS
    BR->>SH: spawn(run-on-box.sh --root-2d ...)
    Note over SH: If no --base, run Free Generator first
    SH->>PY: Execute constrained pass
    PY-->>SH: out.npz
    SH-->>BR: scp out.npz to /out
    BR-->>UI: 200 OK (motionId)
```
**Sources:** [tools/ardy/bridge.mjs:18-33](), [tools/ardy/run-on-box.sh:20-37](), [tools/ardy/run-on-box.sh:123-136]()

## Key Functions Reference

### `toArdyWaypoints(waypoints, actorRotationDeg)`
Transforms waypoints from scene-world coordinates to actor-local coordinates.
*   **Input**: Array of `{x, z, frame}` in scene space.
*   **Logic**: Translates relative to `waypoints[0]` and rotates by `-actorRotationDeg`.
*   **Source**: [src/ardy/waypoints.js:10-26]()

### `densifyArdyWaypoints(waypoints, actorRotationDeg, maxPoints, spacing)`
Resamples the authored path into a high-fidelity constraint set.
*   **Interpolation**: Cubic Hermite Spline (C1 continuity).
*   **Constraint**: Ensures authored frames are always preserved as pins.
*   **Source**: [src/ardy/waypoints.js:42-157]()

### `judgeAuthoredPath(waypoints)`
Validates the path for physical feasibility.
*   **Checks**: Speed between waypoints must not exceed `PATH_LIMITS.speedMaxMps`.
*   **Returns**: `{ ok: true }` or `{ ok: false, offendingIndex, reason }`.
*   **Source**: [src/ardy/waypoints.js:235-263]()

### `alignArdyPath(samples, waypoints, actorRotationDeg)`
Inverse transform applied during playback. It takes the generated root motion and aligns it back to the scene's authored path to ensure the character lands exactly on the visual waypoints.
*   **Source**: [src/ardy/waypoints.js:189-216]()

**Sources:** [src/ardy/waypoints.js:1-263](), [tools/ardy/bridge.mjs:1-72](), [tools/ardy/run-on-box.sh:1-136]()

---

# Page: Python Generation Scripts

# Python Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/ardy/verify-npz.mjs
- tools/ardy/README.md
- tools/ardy/cclay_constrained_generate.py
- tools/ardy/cclay_motion_edit.py
- tools/ardy/cclay_sequence_generate.py
- tools/ardy/cclay_worker.py
- tools/ardy/merge-text-encoder.py
- tools/ardy/run-local.mjs
- tools/ardy/runners/index.mjs
- tools/ardy/runners/local.mjs
- tools/ardy/runners/proc.mjs
- tools/ardy/runners/remote.mjs
- tools/ardy/setup-local.mjs
- tools/ardy/setup-text-encoder-on-box.sh
- tools/ardy/setup-text-encoder.py

</details>



This section details the Python-side scripts and infrastructure that drive the ARDY motion generation pipeline. These scripts handle the heavy lifting of full-body constrained generation, sequence chaining, and motion editing, either running on a remote GPU host or via a persistent local worker.

## Overview and Execution Modes

CozyClay supports two primary execution modes for motion generation, managed by the `createRunner` logic in the bridge:

| Mode | Environment Variable | Description |
| :--- | :--- | :--- |
| **Remote** | `CCLAY_ARDY_HOST` | Executes scripts on a remote GPU-enabled machine via SSH. Uses `run-on-box.sh` and `run-sequence-on-box.sh` to sync assets and pull results. |
| **Local** | `CCLAY_ARDY_MODE=local` | Executes scripts on the local machine. Prefers the `cclay_worker.py` persistent process to avoid model loading overhead. |

Sources: `[tools/ardy/runners/index.mjs:17-23]()`, `[tools/ardy/runners/remote.mjs:48-59]()`.

---

## Core Generation Scripts

The Python scripts are designed to be "cclay-owned" and are deployed to the ARDY environment. They interface with the `ardy` package to perform sampling.

### 1. Constrained Generation (`cclay_constrained_generate.py`)
This script performs one-shot text-to-motion generation conditioned on full-body poses or 2D root waypoints.

*   **Full-Body Constraints**: Uses `--pose-from <npz> <src_frame> <dst_frame>` to pin a skeleton state from an NPZ file onto a specific frame of the generated clip `[tools/ardy/cclay_constrained_generate.py:68-74]()`.
*   **Root Waypoints**: Uses `--root-2d FRAME X Z HEADING` to pin the root's ground position and orientation `[tools/ardy/cclay_constrained_generate.py:76-82]()`.
*   **Implementation**: It initializes a `FullBodyConstraintSet` and calls the ARDY model sampling loop. It supports `mps` (Metal Performance Shaders) via a compatibility layer that downcasts `float64` buffers to `float32` `[tools/ardy/cclay_constrained_generate.py:140-160]()`.

### 2. Sequence Generation (`cclay_sequence_generate.py`)
Generates a single continuous motion rollout across multiple text segments (e.g., "run forward" then "bow").

*   **Chaining Logic**: Continuity is achieved through `init_history_sequence`, passing a short tail (default 0.6s) of the previous segment into the next `[tools/ardy/cclay_sequence_generate.py:12-25]()`.
*   **Continuity Gate**: If a segment's tail moves faster than `--max_boundary_jump`, the script regenerates that segment with a derived seed (up to `--max_segment_attempts`) to ensure a smooth transition `[tools/ardy/cclay_sequence_generate.py:26-29]()`.

### 3. Motion Editing (`cclay_motion_edit.py`)
Provides context-aware sparse editing where the source motion remains authoritative.

*   **Sparse Constraints**: Only specific joints (e.g., `leftHand`, `rightFoot`) are constrained using `SparseJointConstraint` `[tools/ardy/cclay_motion_edit.py:63-100]()`.
*   **Context**: The model receives "context-before" and "context-after" frames to ensure the edit blends naturally into the existing motion `[tools/ardy/cclay_motion_edit.py:57-58]()`.

Sources: `[tools/ardy/cclay_constrained_generate.py:8-36]()`, `[tools/ardy/cclay_sequence_generate.py:7-59]()`, `[tools/ardy/cclay_motion_edit.py:2-8]()`.

---

## Infrastructure and Optimization

### Persistent Worker (`cclay_worker.py`)
To avoid the multi-minute overhead of loading the motion model and compiling GPU kernels on every request, CozyClay uses a persistent worker.

*   **Warmup**: Upon startup, the worker runs a "no-text" warmup sampling call to force kernel compilation `[tools/ardy/cclay_worker.py:188-190]()`.
*   **Embedding Cache**: Implements `_CachingEncoder` which stores prompt embeddings in memory and under `~/.cozyclay/embed-cache` to speed up iterative authoring `[tools/ardy/cclay_worker.py:118-128]()`.
*   **Protocol**: Communicates via loopback TCP. It receives a JSON payload containing the `mode` and `argv`, then executes the corresponding script's `main()` function in-process `[tools/ardy/cclay_worker.py:18-29]()`.

### Text Encoder Setup (Llama 3)
CozyClay provides a token-free setup for the ARDY text encoder (LLM2Vec + Llama 3) to bypass Hugging Face gated access.

*   **Provisioning**: `setup-text-encoder.py` downloads byte-pinned weights from public mirrors (e.g., NousResearch) and verifies them against SHA-256 hashes `[tools/ardy/setup-text-encoder.py:5-24]()`.
*   **Merging**: `merge-text-encoder.py` bakes the MNTP LoRA adapters into the base weights. This is required because `transformers v5` removed automatic adapter resolution used by ARDY's vendored loader `[tools/ardy/merge-text-encoder.py:9-23]()`.

Sources: `[tools/ardy/cclay_worker.py:7-34]()`, `[tools/ardy/README.md:31-64]()`, `[tools/ardy/setup-text-encoder-on-box.sh:1-21]()`.

---

## Data Flow Diagrams

### Bridge to Runner Flow
This diagram shows how the ARDY Bridge selects a runner and communicates with the Python scripts.

**System Architecture: Bridge to Python Execution**
```mermaid
graph TD
    subgraph "Natural Language Space (Node.js)"
        A["bridge.mjs"] -- "createRunner()" --> B{"Runner Selection"}
        B -- "CCLAY_ARDY_MODE=remote" --> C["remote.mjs"]
        B -- "CCLAY_ARDY_MODE=local" --> D["local.mjs"]
    end

    subgraph "Code Entity Space (Python Scripts)"
        C -- "ssh run-on-box.sh" --> E["cclay_constrained_generate.py"]
        D -- "TCP Port 9552" --> F["cclay_worker.py"]
        F -- "in-process call" --> E
        F -- "in-process call" --> G["cclay_sequence_generate.py"]
        F -- "in-process call" --> H["cclay_motion_edit.py"]
    end

    subgraph "Artifacts"
        E -- "writes" --> I[".npz Motion File"]
        I -- "scp back" --> A
    end
```
Sources: `[tools/ardy/runners/index.mjs:17-23]()`, `[tools/ardy/runners/remote.mjs:166-170]()`, `[tools/ardy/cclay_worker.py:18-29]()`.

### Text Encoder Provisioning Flow
This diagram maps the setup scripts to the model entities they manage.

**Model Provisioning: Token-free Llama 3 Stack**
```mermaid
graph LR
    subgraph "Setup Scripts"
        S1["setup-text-encoder.py"]
        S2["merge-text-encoder.py"]
    end

    subgraph "Model Entities (Disk)"
        M1["NousResearch/Meta-Llama-3-8B-Instruct (Base)"]
        M2["McGill-NLP/...-mntp-src (Adapter)"]
        M3["Merged Full Model (Runtime)"]
    end

    S1 -- "Download & Verify SHA-256" --> M1
    S1 -- "Download & Verify SHA-256" --> M2
    S2 -- "Peft merge_and_unload()" --> M3
    M1 -.-> S2
    M2 -.-> S2
    M3 -- "TEXT_ENCODERS_DIR" --> P["ARDY Text Encoder Service"]
```
Sources: `[tools/ardy/setup-text-encoder.py:65-117]()`, `[tools/ardy/merge-text-encoder.py:25-36]()`, `[tools/ardy/README.md:40-61]()`.

---

## Remote Execution Wrappers

Remote generation is orchestrated by shell scripts that manage the SSH lifecycle and temporary directories on the box.

| Script | Purpose |
| :--- | :--- |
| `run-on-box.sh` | Pushes the pose NPZ, runs `cclay_constrained_generate.py`, and pulls the result. Handles SSH `BatchMode` and `ConnectTimeout` `[tools/ardy/README.md:131-147]()`. |
| `run-sequence-on-box.sh` | Orchestrates multi-segment generation using `cclay_sequence_generate.py` `[tools/ardy/runners/remote.mjs:32-33]()`. |
| `setup-text-encoder-on-box.sh` | Provisions the Llama 3 stack on the remote host by copying and running the setup/merge Python scripts `[tools/ardy/setup-text-encoder-on-box.sh:8-12]()`. |

### The Pose NPZ Contract
When CozyClay authors a pose, it is converted to an ARDY-compatible NPZ. This file contains:
*   `local_rot_mats`: Per-joint local rotations in `cskel27` format `[tools/ardy/README.md:102-107]()`.
*   `posed_joints`: Global joint positions `[tools/ardy/README.md:103-103]()`.
*   `rotation_constraint_indices`: A mask indicating which joints are authored (constrained) versus free `[tools/ardy/README.md:110-113]()`.

Sources: `[tools/ardy/README.md:100-113]()`, `[tools/ardy/runners/remote.mjs:31-43]()`, `[test/ardy/verify-npz.mjs:3-14]()`.

---

# Page: AI Video Generation

# AI Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generation/client.js
- src/generation/session.js
- src/generation/shot-spec.js
- src/generation/use-generation.js
- src/shot.js
- test/generation/verify-session.mjs
- test/generation/verify-shot-spec.mjs
- tools/generation/bridge.mjs
- tools/generation/providers/runway.mjs

</details>



The AI Video Generation system in CozyClay provides a bridge between the 3D scene blocking environment and high-end video generation models. It translates 3D geometry (camera positions, subject framing, and focal lengths) into natural language cinematic prompts and handles the asynchronous lifecycle of remote generation tasks.

### Pipeline Overview

The generation pipeline follows a structured flow from the 3D viewport to a final video result:
1.  **Geometry Analysis**: `deriveShot` analyzes the spatial relationship between the camera and subjects to determine cinematic labels (e.g., "Medium Close-up", "Low Angle") [src/shot.js:67-123]().
2.  **Spec Compilation**: The system compiles a `ShotSpec` containing the prompt, visual conditioning (start/end frames), and provider-specific parameters [src/generation/shot-spec.js:17-40]().
3.  **Bridge Handoff**: The `client.js` layer communicates with a local node sidecar (`bridge.mjs`) which manages authentication and API calls to providers like Runway or Kling [tools/generation/bridge.mjs:61-125]().
4.  **Session Management**: `runGeneration` manages the polling loop, exponential backoff, and cancellation [src/generation/session.js:5-47]().

### Geometry to Language Mapping

The following diagram illustrates how raw 3D scene data is transformed into the `ShotSpec` used by AI models.

**Scene Geometry to Shot Specification**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompting)"
        P["Prompt String"]
        SL["Slate Line"]
    end

    subgraph "Code Entity Space (Scene Logic)"
        DS["deriveShot()"]
        CP["composePrompt()"]
        CSS["compileShotSpec()"]
        PT["PRIME_SET"]
        LT["LEVEL_TABLE"]
        ST["SIZE_TABLE"]
    end

    Camera["cameraPos (x,y,z)"] --> DS
    Subject["subject (x,z,rot)"] --> DS
    FOV["fovRad"] --> DS

    DS --> LT
    DS --> ST
    DS --> PT

    LT -->|"cinematic label"| CP
    ST -->|"framing size"| CP
    PT -->|"focalMm"| CP

    CP --> P
    CP --> SL
    P --> CSS
    CSS -->|"ShotSpec Object"| Bridge["Generation Bridge"]
```
Sources: [src/shot.js:26-56](), [src/shot.js:67-123](), [src/generation/shot-spec.js:17-40]()

---

### System Components

#### Shot Spec and Prompt Composition
The system uses pure math to derive film vocabulary from geometry. It calculates the `screenFraction` (subject height vs. visible frame height) to select framing labels from `SIZE_TABLE` [src/shot.js:35-43](). It also snaps arbitrary FOV values to the `PRIME_SET` (14mm, 35mm, 50mm, etc.) to match the training data of image models [src/shot.js:26-31]().

For details, see [Shot Spec and Prompt Composition](#7.1).

#### Generation Session and Client
The `useGeneration` React hook provides the primary interface for components, managing a state machine that transitions through `validating`, `submitting`, `processing`, and `succeeded` [src/generation/use-generation.js:8-55](). The underlying `runGeneration` function handles the network lifecycle, including `AbortSignal` cancellation for active jobs [src/generation/session.js:5-47]().

For details, see [Generation Session and Client](#7.2).

#### Video Provider Integrations
CozyClay uses a sidecar bridge (`tools/generation/bridge.mjs`) to interact with external AI APIs. This keeps sensitive API keys (like `RUNWAYML_API_SECRET`) on the server/local machine rather than the browser [tools/generation/providers/runway.mjs:62-63](). The bridge supports multiple models including Runway Gen-4 Turbo, Seedance 2.0, and Google Veo 3.1 [tools/generation/providers/runway.mjs:4-9]().

For details, see [Video Provider Integrations](#7.3).

#### Result Modal and Export
Once a generation is successful, the `ResultModal` handles the handoff. It coordinates the export of the "Blocking Frame" (the 3D viewport capture) to use as a `startFrame` for image-to-video conditioning [src/generation/use-generation.js:38-50](). It also manages the download workflow for the final MP4 [tools/generation/bridge.mjs:98-107]().

For details, see [Result Modal and Export](#7.4).

---

### Generation Lifecycle

The following diagram maps the communication between the UI, the Generation Client, and the Bridge Sidecar.

**Generation Session Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "useGeneration (React)"
    participant Session as "runGeneration (session.js)"
    participant Client as "client.js"
    participant Bridge as "bridge.mjs (Node.js)"
    participant Provider as "Runway/Kling API"

    UI->>Session: start(input)
    Session->>Client: validateGeneration(spec)
    Client->>Bridge: POST /generation/validate
    Bridge-->>Session: 200 OK (verdict)

    Session->>Client: submitGeneration(spec)
    Client->>Bridge: POST /generation/jobs
    Bridge->>Provider: API Submit
    Provider-->>Bridge: Task ID
    Bridge-->>Session: 202 Accepted (Job ID)

    loop Polling
        Session->>Client: getGenerationJob(id)
        Client->>Bridge: GET /generation/jobs/:id
        Bridge->>Provider: API Poll
        Provider-->>Bridge: Status (processing/succeeded)
        Bridge-->>Session: Job Object
    end

    Session-->>UI: Job Succeeded
```
Sources: [src/generation/session.js:20-39](), [src/generation/client.js:42-56](), [tools/generation/bridge.mjs:63-125](), [tools/generation/providers/runway.mjs:81-89]()

---

# Page: Shot Spec and Prompt Composition

# Shot Spec and Prompt Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generation/shot-spec.js
- src/generation/use-generation.js
- src/shot.js
- test/generation/verify-session.mjs
- test/generation/verify-shot-spec.mjs

</details>



This section details the transformation of 3D scene geometry into film-standard vocabulary and the subsequent assembly of these parameters into a structured `ShotSpec` for AI video generation. The system translates raw coordinates and field-of-view (FOV) values into descriptive natural language prompts and validates them against provider constraints.

## Shot Geometry Logic

The core logic for interpreting the 3D scene resides in `src/shot.js`. It converts spatial data (camera position, subject position, rotation) into standardized cinematography terms like "Medium Shot," "Eye Level," or "Front 3/4."

### Framing and Vertical Scaling
Framing is calculated based on a `FRAMING_PIVOT_Y` constant set to `1.3` meters [src/shot.js:10-10](). This ensures that distance measurements target the subject's center of mass rather than the floor or the top of the head.

The system uses a `screenFraction` calculation to determine the shot size:
`screenFraction = subjectHeight / (2 * distance * tan(fovRad / 2))` [src/shot.js:75-75]().

This fraction is matched against the `SIZE_TABLE` to select a descriptive label:
| screenFraction | Size Label | Prompt Context |
| :--- | :--- | :--- |
| 2.8 | extreme close-up | ultra-realistic skin texture... |
| 1.6 | close-up | fine facial detail... |
| 0.8 | medium shot | balanced detail... |
| 0.3 | wide shot | full body in environment... |

Sources: [src/shot.js:5-10](), [src/shot.js:35-43](), [src/shot.js:75-76]()

### Level and Alignment
The `LEVEL_TABLE` maps the camera's Y-coordinate (height above floor) to physical instructions [src/shot.js:48-56](). Unlike FOV-based angle measurements, this mimics how a film crew operates (e.g., "hip level" instead of "-27 degrees").

Alignment (the camera's horizontal angle relative to the subject's facing) is determined by the dot product of the subject's facing vector and the camera-to-subject vector [src/shot.js:82-87](). This categorizes the shot into one of five primary views: `front`, `back`, `front ¾`, `rear ¾`, or `profile` [src/shot.js:93-108]().

Sources: [src/shot.js:48-58](), [src/shot.js:82-108]()

## Prompt Composition and Focal Snapping

The system snap-fits raw FOV values to the `PRIME_SET` (14mm, 18mm, 24mm, 28mm, 35mm, 50mm, 85mm, 100mm, 135mm) [src/shot.js:26-31](). This "Nearest Prime" logic is used because image models have higher training weights for standard lens sizes found in photography captions compared to arbitrary focal lengths [src/shot.js:23-25]().

### Prompt Assembly Flow
The `composePrompt` function (and the related `slateLine` utility) aggregates these derived terms into a coherent string for the generation model.

### Natural Language to Code Entity Space: Shot Mapping
The following diagram illustrates how raw 3D scene data is mapped to the internal variables used by the prompt engine.

```mermaid
graph TD
    subgraph "3D Scene Space"
        CAM_POS["cameraPos (x, y, z)"]
        SUB_POS["subject (x, z, rot)"]
        FOV["fovRad (radians)"]
    end

    subgraph "src/shot.js Logic"
        DP["deriveShot()"]
        NP["nearestPrime()"]
        PICK["pick(TABLE, value)"]
    end

    subgraph "Film Vocabulary (Result)"
        SL["sizeLabel (e.g. 'CLOSE-UP')"]
        LL["levelLabel (e.g. 'EYE LEVEL')"]
        VS["viewShort (e.g. 'FRONT 3/4 R')"]
        FMM["focalMm (e.g. '35mm')"]
    end

    CAM_POS --> DP
    SUB_POS --> DP
    FOV --> NP
    NP --> FMM
    DP --> SL
    DP --> LL
    DP --> VS
```
Sources: [src/shot.js:26-31](), [src/shot.js:67-123](), [src/shot.js:126-130]()

## Shot Spec Compilation and Validation

Before a generation job is submitted, the system compiles a `ShotSpec`. This object serves as the single source of truth for the generation bridge.

### compileShotSpec
The `compileShotSpec` function performs the following [src/generation/shot-spec.js:17-40]():
1.  **Normalization**: Trims prompts, rounds durations, and ensures aspect ratios are within `SUPPORTED_RATIOS` ("16:9" or "9:16").
2.  **Validation**: Enforces mandatory fields (model, prompt) and range-checks the `durationSeconds` (1-30s) and `seed` (0..4294967295).
3.  **Conditioning**: Packages `startFrame` (blocking frame), `endFrame`, and `referenceVideo` into a `conditioning` sub-object.

### generationDurationForShot
Because AI models often only support specific discrete durations (e.g., 5s or 10s), `generationDurationForShot` snaps the timeline shot length to the closest supported duration provided by the model metadata [src/generation/shot-spec.js:4-15]().

Sources: [src/generation/shot-spec.js:1-40](), [test/generation/verify-shot-spec.mjs:5-15]()

## The Blocking Frame Concept

A "Blocking Frame" is the visual representation of the 3D scene at a specific point in time (usually the start of a shot). 
1.  **Export**: The system captures the current viewport as a data URL (`startFrame`).
2.  **Conditioning**: This image is passed into the `ShotSpec` conditioning block [src/generation/shot-spec.js:31-31]().
3.  **Generation**: The AI model uses this blocking frame as a spatial guide, ensuring the generated video maintains the composition, character posing, and object placement authored in the 3D editor.

### Code Entity Space: Generation Submission
This diagram shows the relationship between the UI state, the spec compilation, and the session execution.

```mermaid
graph LR
    subgraph "src/generation/use-generation.js"
        UG_START["startResult(result, model)"]
    end

    subgraph "src/generation/shot-spec.js"
        GDFS["generationDurationForShot()"]
        CSS["compileShotSpec()"]
    end

    subgraph "src/generation/session.js"
        RG["runGeneration(spec)"]
    end

    UG_START --> GDFS
    GDFS --> CSS
    CSS --> RG
    RG -- "Polls Status" --> UG_START
```
Sources: [src/generation/use-generation.js:26-50](), [src/generation/shot-spec.js:4-40](), [src/generation/session.js:6-14]()

---

# Page: Generation Session and Client

# Generation Session and Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generation/client.js
- src/generation/session.js
- src/generation/shot-spec.js
- src/generation/use-generation.js
- src/shot.js
- test/generation/verify-generation-e2e.mjs
- test/generation/verify-job-store.mjs
- test/generation/verify-session.mjs
- test/generation/verify-shot-spec.mjs
- tools/generation/job-store.mjs

</details>



The generation session and client layer orchestrates the lifecycle of an AI video generation request. It manages the transition from a 3D scene specification to a validated job, handles asynchronous polling with exponential backoff, and provides a robust React hook for UI integration.

## System Overview

The generation system is divided into three distinct layers:
1.  **HTTP Client (`client.js`)**: Low-level fetch wrappers with retry logic for transient network failures.
2.  **Session Orchestrator (`session.js`)**: A state machine that drives the `validate → submit → poll` lifecycle.
3.  **React Integration (`use-generation.js`)**: A hook that exposes generation state and history to the editor UI.

### Logic Flow: Natural Language to Code Entity Space

The following diagram maps the conceptual "Generation Lifecycle" to the specific code entities responsible for each phase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User clicks Generate"]
        B["System checks validity"]
        C["Job sent to Bridge"]
        D["Waiting for video"]
        E["Video ready"]
    end

    subgraph "Code Entity Space"
        A --> |"calls startResult()"| F["use-generation.js:38-50"]
        F --> |"calls compileShotSpec()"| G["shot-spec.js:17-40"]
        G --> |"calls runGeneration()"| H["session.js:5-47"]
        H --> |"POST /generation/validate"| I["client.js:42-44"]
        H --> |"POST /generation/jobs"| J["client.js:46-48"]
        H --> |"GET /generation/jobs/:id"| K["client.js:50-52"]
        K --> |"status === 'succeeded'"| L["TERMINAL State"]
    end
```
**Sources:** [src/generation/use-generation.js:38-50](), [src/generation/shot-spec.js:17-40](), [src/generation/session.js:5-47](), [src/generation/client.js:42-52]()

## The HTTP Client (`client.js`)

The client provides a hardened wrapper around `fetch` specifically tuned for generation workloads.

### Retry Logic and Timeouts
The `requestJson` function implements an exponential backoff strategy for specific HTTP status codes defined in the `RETRYABLE` set: `429` (Too Many Requests), `500`, `502`, `503`, and `504` [src/generation/client.js:3-24]().

| Feature | Configuration |
| :--- | :--- |
| **Default Timeout** | 5,000ms [src/generation/client.js:2]() |
| **Long-Poll Timeout** | 30,000ms (for Submit/Poll) [src/generation/client.js:47-51]() |
| **Retry Delay** | `250 * (2 ** attempt)` ms [src/generation/client.js:14]() |
| **Retry Limit** | Up to 3 retries for polling [src/generation/client.js:51]() |

**Sources:** [src/generation/client.js:1-56]()

## Session Orchestration (`session.js`)

The `runGeneration` function is the core orchestrator. It manages a job's lifecycle and ensures that cancellations or timeouts are handled gracefully.

### State Transitions
The session moves through a series of statuses, notifying the UI via an `onUpdate` callback [src/generation/session.js:18-22]().

1.  **`validating`**: Sending the `shot-spec` to the bridge to ensure parameters are within provider limits [src/generation/session.js:26-27]().
2.  **`submitting`**: Sending the job to the bridge's job queue [src/generation/session.js:28-29]().
3.  **`processing` / `pending`**: The job is active. The session enters a `while` loop, polling the bridge [src/generation/session.js:32-37]().
4.  **`succeeded` / `failed`**: Terminal states that exit the loop [src/generation/session.js:3-32]().

### Cancellation and Timeouts
The session supports standard `AbortSignal` for user-initiated cancellation and an internal `AbortSignal.timeout` (defaulting to 10 minutes) to prevent zombie sessions [src/generation/session.js:7-21](). If a session is canceled while a job is active, it attempts to call the bridge's `DELETE` endpoint to stop remote generation [src/generation/session.js:43-44]().

```mermaid
sequenceDiagram
    participant U as UI (use-generation)
    participant S as session.js
    participant C as client.js
    participant B as Bridge API

    U->>S: runGeneration(spec)
    S->>C: validate(spec)
    C->>B: POST /generation/validate
    B-->>C: 200 OK
    S->>C: submit(spec)
    C->>B: POST /generation/jobs
    B-->>C: 202 Accepted (Job ID)
    loop Until TERMINAL
        S->>S: sleep(delay)
        S->>C: poll(id)
        C->>B: GET /generation/jobs/:id
        B-->>C: { status: "processing" }
    end
    S-->>U: Return Final Job Object
```
**Sources:** [src/generation/session.js:1-47](), [src/generation/client.js:42-56]()

## React Integration (`use-generation.js`)

The `useGeneration` hook provides a centralized interface for the editor to interact with the generation subsystem.

### Key Capabilities
-   **Bridge Discovery**: On mount, it checks bridge health and populates available models and job history [src/generation/use-generation.js:15-24]().
-   **State Tracking**: Maintains the `IDLE`, `validating`, `submitting`, and `processing` states for UI feedback [src/generation/use-generation.js:6-11]().
-   **Auto-Polling History**: Refreshes the local history list whenever a generation starts or completes [src/generation/use-generation.js:33-35]().
-   **Cancellation**: Provides a `cancel()` function that triggers the `AbortController` linked to the active session [src/generation/use-generation.js:52]().

### Shot Spec Compilation
Before submission, the hook calls `compileShotSpec` to transform the UI's `input` (which includes raw frame numbers and camera modes) into a versioned JSON schema required by the bridge [src/generation/use-generation.js:30](). This includes calculating the optimal duration based on the shot's frame range and the model's supported durations [src/generation/shot-spec.js:4-15]().

**Sources:** [src/generation/use-generation.js:1-55](), [src/generation/shot-spec.js:1-40]()

## Job Persistence and Storage

While the client-side hook tracks history for the current session, the generation bridge (sidecar) maintains a persistent `jobs.json` file.

-   **`createJobStore`**: Manages the local JSON database and a directory for downloaded video results [tools/generation/job-store.mjs:10-12]().
-   **TTL Cleanup**: Jobs that have reached a terminal state and are older than the `DEFAULT_COMPLETED_TTL_MS` (7 days) are automatically purged from the store and disk [tools/generation/job-store.mjs:7-45]().
-   **Atomic Writes**: The store uses a write queue and temporary files to ensure `jobs.json` is not corrupted during concurrent updates [tools/generation/job-store.mjs:26-31]().

**Sources:** [tools/generation/job-store.mjs:1-51](), [test/generation/verify-job-store.mjs:1-21]()

---

# Page: Video Provider Integrations

# Video Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .npmignore
- bin/cozyclay.mjs
- docs/generation/providers-research.md
- package-lock.json
- test/generation/verify-bridge.mjs
- test/generation/verify-kling-provider.mjs
- test/generation/verify-runway-provider.mjs
- test/generation/verify-seedance-provider.mjs
- test/generation/verify-veo-provider.mjs
- tools/dev-full.mjs
- tools/generation/README.md
- tools/generation/bridge.mjs
- tools/generation/providers/kling.mjs
- tools/generation/providers/runway.mjs
- tools/generation/providers/seedance.mjs
- tools/generation/providers/shared.mjs
- tools/generation/providers/veo.mjs

</details>



The Video Provider Integration layer facilitates the translation of CozyClay's provider-neutral `ShotSpec` into specific API requests for external AI video generation services. This subsystem is architected as a Node.js sidecar bridge that handles authentication, request mapping, status polling, and result persistence, ensuring that sensitive API credentials never reach the client browser [tools/generation/README.md:3-3]().

## Generation Bridge Architecture

The bridge (`tools/generation/bridge.mjs`) acts as a secure intermediary. It exposes a standardized REST API to the CozyClay studio and communicates with various providers (Runway, Kling, Seedance, Google Veo) using their respective proprietary protocols [tools/generation/bridge.mjs:10-14]().

### Data Flow: Generation Lifecycle

The bridge manages the transition of a generation request through a strictly defined lifecycle: `validate` → `submit` → `poll` → `download`.

1.  **Validation**: The client sends a `ShotSpec` to `/generation/validate`. The bridge routes this to the specific provider's `validate` function to check constraints like prompt length, duration, and required conditioning frames [tools/generation/bridge.mjs:77-84]().
2.  **Submission**: Upon submission to `/generation/jobs`, the bridge generates a local `job.id` (UUID) and maps the spec to the provider's payload format [tools/generation/bridge.mjs:85-97]().
3.  **Polling**: The bridge periodically polls the provider's remote task status. Once a "succeeded" state is reached, it retrieves the remote `outputUrl` [tools/generation/bridge.mjs:124-135]().
4.  **Persistence**: The bridge downloads the final MP4 from the provider's CDN to a local `outputPath` to prevent link expiration and provide a stable local URL to the studio [tools/generation/bridge.mjs:44-59]().

### System Entity Mapping

The following diagram bridges the high-level generation concepts to the specific code entities in the bridge and provider implementations.

**Bridge Entity Mapping**
```mermaid
graph TD
    subgraph "Studio (Browser)"
        A["runGeneration()"] -- "ShotSpec" --> B["/generation/jobs"]
    end

    subgraph "Bridge (Node.js)"
        B --> C["createGenerationServer"]
        C --> D["JobStore"]
        C --> E["Provider Interface"]
        
        subgraph "Providers"
            E --> F["runwayProvider"]
            E --> G["klingProvider"]
            E --> H["seedanceProvider"]
            E --> I["veoProvider"]
        end
    end

    subgraph "Remote APIs"
        F --> J["Runway API"]
        G --> K["Kling AI API"]
        H --> L["BytePlus ModelArk"]
        I --> M["Vertex AI / Veo"]
    end

    D -- "UUID" --> N[".mp4 Local Storage"]
```
Sources: `tools/generation/bridge.mjs:61-62`(), `tools/generation/providers/runway.mjs:91-101`(), `tools/generation/providers/kling.mjs:66-76`(), `tools/generation/providers/seedance.mjs:76-87`(), `tools/generation/providers/veo.mjs:1-10`()

## Provider Contract

Every provider implementation must adhere to a shared contract defined in the provider object. This ensures the bridge can treat different backends polymorphically.

| Property | Description | Source |
| :--- | :--- | :--- |
| `id` | Unique string identifier (e.g., `"runway"`) | [tools/generation/providers/runway.mjs:92-92]() |
| `available()` | Returns `true` if required environment variables are set | [tools/generation/providers/runway.mjs:95-95]() |
| `models` | Array of supported model descriptors (resolutions, durations) | [tools/generation/providers/runway.mjs:96-96]() |
| `validate(spec)` | Returns `{ ok, errors, warnings }` based on provider constraints | [tools/generation/providers/runway.mjs:97-97]() |
| `submit(spec)` | Asynchronous call to initiate generation; returns `providerJobId` | [tools/generation/providers/runway.mjs:99-99]() |
| `poll(id)` | Asynchronous status check; returns `status` and `outputUrl` | [tools/generation/providers/runway.mjs:100-100]() |
| `cancel(id)` | (Optional) Remote cancellation if supported by the provider | [tools/generation/providers/seedance.mjs:86-86]() |

### Cost Estimation
The bridge provides cost estimates where pricing is predictable. Runway models use a `costPerSecondUsd` multiplier [tools/generation/providers/runway.mjs:5-8](). Other providers (Kling, Seedance, Veo) currently return `null` for `estimatedCostUsd` because their pricing models (credits, tokens, or resolution-based tiers) are not easily converted to a flat USD estimate without account-specific metadata [docs/generation/providers-research.md:38-40]().

## Implementation Details

### Runway (Gen-4 Turbo / Gen-4.5)
The Runway adapter targets the `image_to_video` endpoint [tools/generation/providers/runway.mjs:5-6](). It requires `conditioning.startFrame` as a mandatory input [tools/generation/providers/runway.mjs:55-55](). The bridge maps CozyClay's `9:16` aspect ratio to Runway's `720:1280` format [tools/generation/providers/runway.mjs:70-70]().

### Kling 3.0
The Kling provider uses the Open Platform I2V path [docs/generation/providers-research.md:22-22](). It supports both `startFrame` and `endFrame` (mapped to `image` and `image_tail`) [tools/generation/providers/kling.mjs:36-42](). It uses a "pro" mode for 1080p and "std" for 720p [tools/generation/providers/kling.mjs:38-38]().

### Seedance 2.0 (BytePlus ModelArk)
Seedance supports a flexible duration of 4–15 seconds [tools/generation/providers/seedance.mjs:9-9](). It is unique in supporting `referenceVideo` as a conditioning input [tools/generation/providers/seedance.mjs:39-39](). It also supports remote cancellation via the `DELETE` method on the task endpoint [tools/generation/providers/seedance.mjs:70-74]().

### Google Veo 3.1 (Vertex AI)
The Veo implementation utilizes Google Cloud's `predictLongRunning` pattern [docs/generation/providers-research.md:30-30](). It accepts `bytesBase64Encoded` for staged images [test/generation/verify-veo-provider.mjs:18-19](). Audio generation is enabled by default in the parameters [test/generation/verify-veo-provider.mjs:20-20]().

**Provider Implementation Logic**
```mermaid
graph TD
    subgraph "tools/generation/providers/"
        A["shared.mjs"] --> B["runway.mjs"]
        A --> C["kling.mjs"]
        A --> D["seedance.mjs"]
        A --> E["veo.mjs"]
    end

    subgraph "Key Functions (Seedance Example)"
        D -- "Validates constraints" --> F["validateSeedanceSpec"]
        D -- "Translates ShotSpec" --> G["mapSeedanceRequest"]
        D -- "HTTP POST" --> H["submitSeedance"]
        D -- "HTTP GET" --> I["pollSeedance"]
        D -- "HTTP DELETE" --> J["cancelSeedance"]
    end
```
Sources: `tools/generation/providers/seedance.mjs:18-87`(), `tools/generation/providers/shared.mjs:1-5`()

## Security and Authentication

The bridge relies on environment variables for API authentication, keeping secrets out of the client-side bundle and version control [tools/generation/README.md:22-27]().

*   **Runway**: `RUNWAYML_API_SECRET`
*   **Seedance**: `ARK_API_KEY`
*   **Kling**: `KLING_API_TOKEN`
*   **Veo**: `GOOGLE_CLOUD_ACCESS_TOKEN` and `GOOGLE_CLOUD_PROJECT`

The bridge server binds only to the loopback interface (`127.0.0.1`) by default, preventing unauthorized external access to the generation endpoints in local development environments [tools/generation/bridge.mjs:16-17]().

Sources: `tools/generation/bridge.mjs:1-150`(), `tools/generation/providers/runway.mjs:1-101`(), `tools/generation/providers/kling.mjs:1-76`(), `tools/generation/providers/seedance.mjs:1-87`(), `docs/generation/providers-research.md:1-41`(), `tools/generation/README.md:1-30`()

---

# Page: Result Modal and Export

# Result Modal and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/manifest.webmanifest
- public/sw.js
- src/ardy/export.js
- src/ardy/mp4-duration.js
- src/main.jsx
- src/result-modal.jsx
- test/verify-mp4-duration.mjs
- test/verify-pwa.mjs

</details>



The `ResultModal` component serves as the final handoff point between the CozyClay staging environment and AI video/image generation providers. It manages the presentation of generated prompts, the export of visual "blocking frames," and the orchestration of the generation lifecycle state machine.

## Component Overview

The `ResultModal` is a blocking UI overlay [src/result-modal.jsx:40-41]() that presents the user with the output of a shot compilation. It handles two primary workflows:
1.  **Manual Handoff**: Providing prompts and reference frames for the user to copy/download and paste into external tools (e.g., Runway, Kling).
2.  **Integrated Generation**: Displaying the progress and results of an active AI generation session initiated via the `useGeneration` hook.

### Generation State Machine

The modal tracks the `generation.status` [src/result-modal.jsx:70-81]() to update the UI according to the following lifecycle:

| State | UI Representation | Available Actions |
| :--- | :--- | :--- |
| `idle` | Prompt and blocking frames only. | Copy Prompt, Download Frames. |
| `validating` | Status text "Video generation: validating". | Cancel Generation. |
| `submitting` | Status text "Video generation: submitting". | Cancel Generation. |
| `processing` | Status text "Video generation: processing". | Cancel Generation. |
| `succeeded` | Inline `<video>` player with `outputUrl`. | Download, Copy Prompt. |
| `failed` | Error message display. | Retry (via external triggers). |

**Sources:** [src/result-modal.jsx:70-81]()

## Blocking Frame Export

A "blocking frame" is a Three.js render of the scene used as a reference for AI image-to-video or image-to-image models. The modal conditions its instructions based on the presence of these frames.

### Frame Conditioning Logic
The component adapts its instructional text (`nextStep`) based on the `result` object's metadata:

*   **Single Frame**: If `result.frame` exists, it is labeled as `blocking-frame.png` [src/result-modal.jsx:19-27]().
*   **Start/End Frames**: If `result.frameB` exists (indicating a camera move or sequence), the UI displays two previews [src/result-modal.jsx:48-61]() and instructs the user to use them as `blocking-frame-A-start.png` and `blocking-frame-B-end.png` [src/result-modal.jsx:9-18]().
*   **Prompt Only**: If no frames are provided, it defaults to a text-only prompt copy workflow [src/result-modal.jsx:35-37]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how user-facing concepts in the Result Modal map to specific code entities and data structures.

**Entity Mapping: Result Modal Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Your shot is ready'"]
        B["'Start / End Frames'"]
        C["'Prompt'`"]
        D["'AI Video Preview'"]
    end

    subgraph "Code Entity Space (src/result-modal.jsx)"
        A1["ResultModal Component"]
        B1["result.frame & result.frameB"]
        C1["result.prompt"]
        D1["generation.job.outputUrl"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
**Sources:** [src/result-modal.jsx:3-124]()

## MP4 Duration Repair Utility

When recording video directly in the browser (e.g., for reference videos mentioned in the modal [src/result-modal.jsx:114-119]()), browsers often produce malformed MP4 headers. Specifically, the `MediaRecorder` API frequently writes the `mdhd` (Media Header) duration using the `mvhd` (Movie Header) timescale (usually 1000Hz) instead of the media track's own timescale (usually 30000Hz) [src/ardy/mp4-duration.js:62-69](). This results in videos that appear 30x too short or fail to seek.

### Repair Workflow
The `repairMp4MediaDurations` function performs a non-destructive bitwise repair:
1.  **Box Walking**: It traverses the MP4 atom tree (`moov` -> `trak` -> `mdia`) [src/ardy/mp4-duration.js:12-34]().
2.  **Timescale Extraction**: It reads the movie timescale from `mvhd` and the media timescale from `mdhd` [src/ardy/mp4-duration.js:82-85]().
3.  **Duration Recalculation**: It calculates the corrected duration: `(movie.duration * media.timescale) / movie.timescale` [src/ardy/mp4-duration.js:91-93]().
4.  **Bitwise Update**: It overwrites the duration bytes in the `mdhd` box [src/ardy/mp4-duration.js:52-59]().

**System Interaction: MP4 Repair**
```mermaid
graph LR
    subgraph "Input (Buggy)"
        A["Blob (video/mp4)"]
    end

    subgraph "Logic (src/ardy/mp4-duration.js)"
        B["repairRecordedMp4"]
        C["repairMp4MediaDurations"]
        D["walkBoxes"]
        E["writeDuration"]
    end

    subgraph "Output (Fixed)"
        F["Repaired Blob"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Finds mdhd" --> E
    E --> F
```
**Sources:** [src/ardy/mp4-duration.js:1-102](), [test/verify-mp4-duration.mjs:42-78]()

## PWA and Offline Capabilities

The Result Modal and the wider application are supported by a Service Worker (`sw.js`) that ensures the tool remains functional offline, which is critical for local-only staging workflows.

*   **Asset Caching**: The worker caches the "App Shell" and core assets including fonts, 3D models (`x-bot-tpose.fbx`), and demo animations [public/sw.js:11-25]().
*   **Range Request Simulation**: For media playback (like the video preview in the Result Modal), the worker simulates `206 Partial Content` responses from the cache to support seeking in browsers that require range requests for `<video>` tags [public/sw.js:80-105]().
*   **Bypass Rules**: Requests to the `/ardy/` bridge (motion generation) are explicitly excluded from the cache to ensure real-time communication with the generation backend [public/sw.js:79-79]().

**Sources:** [public/sw.js:1-127](), [test/verify-pwa.mjs:40-50]()

---

# Page: Hierarchy Panel and Inspector

# Hierarchy Panel and Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/hierarchy-model.js
- src/hierarchy-panel.jsx
- src/ui.jsx
- test/verify-hierarchy.mjs

</details>



The Hierarchy Panel and Inspector provide the primary interface for managing scene structure and object properties within CozyClay. The Hierarchy Panel manages the logical relationship between objects, characters, and rig bones, while the Inspector Sidebar facilitates granular control over transforms, colors, and specific object parameters.

### System Overview

The UI is divided into two primary vertical sidebars. The **Hierarchy Panel** (left) focuses on the "what" of the scene—listing active objects and the skeletal structure of characters. The **Inspector** (right) focuses on the "how"—providing controls for the currently selected entity. These panels interact with the `sceneObjects` data model and the `HIERARCHY_NODES` template to maintain a consistent view of the 3D world.

#### Data to UI Mapping
The following diagram illustrates how internal code structures are mapped to the visual components in the Hierarchy and Inspector.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scene Tree"]
        B["Object Properties"]
        C["Scene Documents"]
    end

    subgraph "Code Entity Space"
        A --- D["HIERARCHY_NODES [src/hierarchy-model.js]"]
        D --- E["buildHierarchyNodes()"]
        E --- F["HierarchyPanel [src/hierarchy-panel.jsx]"]
        
        B --- G["Inspector [src/inspector.jsx]"]
        G --- H["vec3-row / color-swatch [src/ui.jsx]"]
        
        C --- I["SceneSwitcher [src/hierarchy-panel.jsx]"]
        I --- J["scenes array [src/App.jsx]"]
    end
```
**Sources:** [src/hierarchy-model.js:6-96](), [src/hierarchy-panel.jsx:138-168](), [src/App.jsx:1-100]()

---

### Hierarchy Panel

The Hierarchy Panel consists of two main sections: the **Scene Switcher** and the **Entity Tree**.

*   **Scene Switcher**: Manages multiple scene documents. It supports creating, duplicating, renaming (via double-click), and deleting scenes [src/hierarchy-panel.jsx:138-215](). It enforces a protection where the last remaining scene cannot be deleted [src/hierarchy-panel.jsx:160-167]().
*   **Entity Tree**: A recursive tree structure generated by `buildHierarchyNodes` [src/hierarchy-model.js:98-113](). It visualizes the relationship between the Camera, Characters, Environment, and Props.
*   **IK Integration**: Selecting specific rig nodes (e.g., `rig.head`, `rig.leftHand`) automatically routes the application into IK mode and focuses the corresponding IK handle [src/App.jsx:60-68]().
*   **Dynamic Objects**: While the core structure is static, the "Props" group dynamically populates its children based on the current `sceneObjects` array [src/hierarchy-model.js:101-106]().

For details, see [Hierarchy Panel](#8.1).

**Sources:** [src/hierarchy-panel.jsx:138-215](), [src/hierarchy-model.js:98-113](), [test/verify-hierarchy.mjs:60-68]()

---

### Inspector and UI Components

The Inspector is a context-aware sidebar that updates based on the active selection. It utilizes a library of shared UI primitives defined in `src/ui.jsx`.

*   **Property Cards**: Controls are grouped into "cards" (e.g., Transform, Appearance). The Transform card typically uses `vec3-row` layouts for Position, Rotation, and Scale.
*   **Shared Primitives**:
    *   `Dropdown`: A custom portaled menu that handles keyboard navigation and prevents clipping in scrolling containers [src/ui.jsx:14-183]().
    *   `Slider`: A range input with support for snap-to-step and unit labels [src/ui.jsx:202-212]().
    *   `Toast`: An auto-dismissing notification system for user feedback [src/ui.jsx:187-198]().
*   **Object Catalog**: A popover menu for adding new primitives or assets to the scene, integrated directly into the Hierarchy's "Add" workflow [src/hierarchy-panel.jsx:5-6]().
*   **Localization**: The UI supports Korean and English via the `ko()` and `isKo` utilities, affecting labels in both the hierarchy and inspector [src/hierarchy-panel.jsx:7-36]().

For details, see [Inspector and UI Components](#8.2).

**Sources:** [src/ui.jsx:14-212](), [src/hierarchy-panel.jsx:7-36](), [src/object-catalog.jsx:1-50]()

---

### Component Interaction Flow

This diagram shows how a user interaction in the Hierarchy Panel flows through the system to update the Inspector and the underlying Scene State.

```mermaid
sequenceDiagram
    participant U as User
    participant HP as HierarchyPanel
    participant A as App.jsx
    participant I as Inspector
    participant S as SceneState

    U->>HP: Click "Character 1"
    HP->>A: onSelect("characterA")
    A->>S: Set activeSelection = "characterA"
    S-->>A: State Updated
    A->>I: Render(activeSelection)
    I->>U: Show Character Controls
    
    U->>I: Scrub X-Position
    I->>A: updateSceneObject(id, { x })
    A->>S: Apply Transform Patch
    S-->>A: Notify Render Loop
```
**Sources:** [src/hierarchy-panel.jsx:203-207](), [src/App.jsx:69-74](), [src/ui.jsx:202-212]()

---

# Page: Hierarchy Panel

# Hierarchy Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/hierarchy-model.js
- src/hierarchy-panel.jsx
- test/verify-hierarchy.mjs

</details>



The **Hierarchy Panel** provides a structured, tree-based view of all entities within a 3D scene. It facilitates selection, organization, and document management, serving as the primary interface for navigating the scene graph. Unlike workflow-specific views (like the Timeline), the Hierarchy focuses on what exists in the 3D space, including characters, rigs, cameras, and props [src/hierarchy-model.js:1-5]().

## Hierarchy Data Model

The hierarchy is driven by a static template that defines the fundamental structure of a CozyClay scene.

### HIERARCHY_NODES Template
The `HIERARCHY_NODES` constant defines the core skeletal structure of the scene [src/hierarchy-model.js:6-96](). It uses a nested object approach where each node contains:
*   `id`: A unique identifier for selection routing.
*   `label`: The display name (English).
*   `kind`: A category string (e.g., `scene`, `camera`, `character`, `rig`, `bone`, `object`) used for icon assignment [src/hierarchy-panel.jsx:52-121]().
*   `children`: An array of sub-nodes.

### buildHierarchyNodes
The `buildHierarchyNodes` function generates the live tree by cloning the static template and injecting dynamic scene objects (props) into the `props` group [src/hierarchy-model.js:98-113]().

| Node ID | Type | Description |
| :--- | :--- | :--- |
| `shot` | `scene` | The root node representing the active scene [src/hierarchy-model.js:10-12](). |
| `camera` | `camera` | The viewport camera entity [src/hierarchy-model.js:14-14](). |
| `characterA.rig` | `rig` | The skeletal root for Character 1 [src/hierarchy-model.js:26-28](). |
| `rig.torso` | `rig` | Grouping for Hips, Spine, Chest, Neck, and Head [src/hierarchy-model.js:31-33](). |
| `object:{id}` | `object` | Dynamic props created via the Object Catalog [src/hierarchy-model.js:102-106](). |

**Constraints:**
*   **Tree Depth:** The hierarchy is designed to stay scannable, maintaining a maximum depth of 5 levels [test/verify-hierarchy.mjs:46-46]().
*   **Exclusions:** Workflow nodes such as motion blocks, IK keys, and prompt settings are excluded from the hierarchy to maintain focus on 3D entities [src/hierarchy-model.js:1-5](), [test/verify-hierarchy.mjs:26-31]().

### Hierarchy Structure Diagram
This diagram maps the code-defined `HIERARCHY_NODES` to the visual tree structure.

```mermaid
graph TD
    subgraph "HIERARCHY_NODES Template"
        Root["'shot' (kind: scene)"]
        Cam["'camera' (kind: camera)"]
        Chars["'characters' (kind: group)"]
        Env["'environment' (kind: environment)"]
        Props["'props' (kind: props)"]
        
        Root --> Cam
        Root --> Chars
        Root --> Env
        Root --> Props
        
        subgraph "Character Rigging"
            C1["'characterA' (kind: character)"]
            Rig["'characterA.rig' (kind: rig)"]
            Torso["'rig.torso' (kind: rig)"]
            Bones["'rig.hips', 'rig.spine', etc. (kind: bone)"]
            
            Chars --> C1
            C1 --> Rig
            Rig --> Torso
            Torso --> Bones
        end
        
        subgraph "Dynamic Injection"
            Obj["'object:ID' (kind: object)"]
            Props -.->|buildHierarchyNodes| Obj
        end
    end
```
Sources: [src/hierarchy-model.js:6-113](), [src/hierarchy-panel.jsx:52-121]()

## SceneSwitcher Document Management

The `SceneSwitcher` component manages the multi-scene document lifecycle. It sits above the entity tree and allows users to toggle between different scene files [src/hierarchy-panel.jsx:138-146]().

### Document Lifecycle
*   **Selection:** Clicking a scene in the `scene-list` triggers `onSceneSelect`. To prevent redundant state updates, selection is ignored if the scene is already active [src/hierarchy-panel.jsx:203-205]().
*   **Creation/Duplication:** `onSceneCreate` and `onSceneDuplicate` callbacks handle the instantiation of new scene documents [src/hierarchy-panel.jsx:176-178](), [src/hierarchy-panel.jsx:217-217]().
*   **Deletion:** Deletion requires a two-step "Confirm delete" interaction to prevent accidental data loss [src/hierarchy-panel.jsx:161-164](). Deletion is disabled if only one scene remains [src/hierarchy-panel.jsx:160-160]().
*   **Persistence:** Before switching, the application snapshots the current scene state via `snapshotActiveScene()` to ensure unsaved changes are captured in the document list [test/verify-hierarchy.mjs:74-74]().

Sources: [src/hierarchy-panel.jsx:138-220](), [test/verify-hierarchy.mjs:74-74]()

## Tree Interaction and UI Logic

### Auto-Scroll and Expansion
When an object is selected (either via the viewport or the inspector), the Hierarchy Panel automatically ensures the corresponding node is visible:
1.  **Parent Expansion:** The panel tracks `expandedIds`. When a selection change occurs, all ancestors of the selected ID are added to the expanded set [src/hierarchy-panel.jsx:364-370]().
2.  **Auto-Scroll:** The `useEffect` hook monitors the `selectedId`. If the selected node is not in view, `scrollIntoView` is called on the node's DOM element [src/hierarchy-panel.jsx:371-377]().

### In-Place Renaming
Users can rename scene documents or dynamic props directly within the tree:
1.  **Trigger:** A double-click on a scene item [src/hierarchy-panel.jsx:206-206]() or a "Rename" selection from the context menu [src/hierarchy-panel.jsx:455-455]() activates an `<input>` field.
2.  **Lifecycle:** The `doneRef` pattern (via `onBlur` or `Enter` key) ensures the rename is committed exactly once [src/hierarchy-panel.jsx:192-194]().
3.  **Cancellation:** Pressing `Escape` reverts the editing state without committing changes [src/hierarchy-panel.jsx:195-195]().

### Context Menu
Right-clicking a row (specifically for props) opens a context menu providing actions like "Rename", "Duplicate", and "Delete" [src/hierarchy-panel.jsx:448-466]().

Sources: [src/hierarchy-panel.jsx:185-207](), [src/hierarchy-panel.jsx:360-380](), [src/hierarchy-panel.jsx:448-466]()

## IK Routing and Selection Logic

The hierarchy panel serves as a bridge to the Inverse Kinematics (IK) system. When specific rig nodes are selected, the application routes the focus to the corresponding IK control handles.

### Selection Routing Diagram
This diagram illustrates how a selection in the `HierarchyPanel` propagates through `App.jsx` to activate IK modes.

```mermaid
sequenceDiagram
    participant User
    participant HP as HierarchyPanel (UI)
    participant App as App.jsx (State)
    participant IK as IK System (ardy/ik.js)

    User->>HP: Click "rig.head"
    HP->>App: onSelect("rig.head")
    Note over App: Map "rig.head" to IK focus "head"
    App->>App: setIkMode(true)
    App->>App: setIkFocus("head")
    App->>IK: ikEvaluate() with focus
    Note over App: leaveIkMode() clears focus [test/verify-hierarchy.mjs:64-67]
```
Sources: [test/verify-hierarchy.mjs:60-68](), [src/hierarchy-panel.jsx:382-390]()

### Key Routing Mappings
Specific nodes in the hierarchy are mapped to IK targets in `App.jsx` [test/verify-hierarchy.mjs:60-62]():
*   `rig.head` → `head`
*   `rig.chest` → `chest`
*   `rig.leftShoulder` → `leftShoulder`
*   `rig.rightShoulder` → `rightShoulder`

When IK mode is exited (e.g., by selecting a non-rig object), `leaveIkMode()` is called to clear `ikMode` and `ikFocus` states [test/verify-hierarchy.mjs:64-67]().

---

# Page: Inspector and UI Components

# Inspector and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- src/locale-toggle.jsx
- src/locale.js
- src/object-catalog.jsx
- src/ui.jsx
- test/verify-korean-ui.mjs
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The Inspector and UI subsystem provides the interface for manipulating scene object properties, navigating the object catalog, and managing global application settings like localization. It follows a Unity-inspired interaction model, emphasizing numeric precision through specialized input components and clear visual feedback.

## Inspector Sidebar

The Inspector pane is the primary interface for viewing and editing the properties of the currently selected scene object. It is located in the right sidebar of the application [docs/unity-reference.md:17-17]().

### Transform Card
The "Object Transform" card provides direct access to the object's spatial properties. It consists of nine `Slider` widgets organized into three rows [docs/unity-reference.md:17-17]():
*   **Position**: X, Y, and Z coordinates (step: 0.05m).
*   **Rotation**: X, Y, and Z Euler angles (step: 1°).
*   **Scale**: X, Y, and Z factors (step: 0.05).

The UI uses a monospace font role (`--mono: ui-monospace`) for these numeric fields to ensure alignment and readability during scrubbing [test/verify-theme.mjs:19-19]().

### UI Primitives (`ui.jsx`)
The inspector and broader editor UI rely on a set of shared primitives defined in `src/ui.jsx`:

| Component | Description | Key Logic |
| :--- | :--- | :--- |
| `Slider` | A range input with a filled-track gradient. | Clamps values to `min`/`max` and rounds labels to the slider's `step` precision [src/ui.jsx:202-207](). |
| `Dropdown` | A custom select menu portaled to `document.body`. | Uses `useLayoutEffect` to position itself relative to the trigger, flipping above if space below is insufficient [src/ui.jsx:43-59](). |
| `Toast` | Auto-dismissing status messages. | Uses a `setTimeout` that restarts if the message changes and clears on unmount [src/ui.jsx:187-194](). |

### Drag-to-Scrub Labels
While the standard HTML `range` input is used, the styling and monospace formatting support a "scrubbing" feel. The `Slider` component calculates a `percent` value to render a custom filled track that matches the Unity dark theme [src/ui.jsx:204-204]().

**Sources:** [docs/unity-reference.md:17-17](), [src/ui.jsx:14-183](), [src/ui.jsx:202-215](), [test/verify-theme.mjs:19-19]().

---

## Object Catalog

The Object Catalog (or "Add Object" menu) is a popover interface used to instantiate new objects into the scene. It is shared between the toolbar and the hierarchy's context menu to ensure consistency [src/object-catalog.jsx:39-41]().

### Library Organization
Objects are defined in the `OBJECT_LIBRARY` and grouped into categories such as "Primitives" and "Set pieces" [src/object-catalog.jsx:5-8](). Picking an entry drops the object in front of the camera and automatically selects it [src/object-catalog.jsx:34-36]().

### Component Architecture
*   **`CatalogueEntries`**: A pure functional component that maps the `OBJECT_LIBRARY` into grouped buttons with color swatches and footprint dimensions [src/object-catalog.jsx:54-73]().
*   **`AddObjectMenu`**: Manages the popover state (open/closed) and handles click-outside/Escape key dismissal [src/object-catalog.jsx:75-93]().

**Sources:** [src/object-catalog.jsx:5-8](), [src/object-catalog.jsx:34-73](), [src/object-catalog.jsx:75-119]().

---

## Localization System

CozyClay supports English (default) and Korean locales. The system is designed to be opt-in; it does not automatically follow the browser's `navigator.language` [src/locale.js:3-4](), [test/verify-korean-ui.mjs:88-90]().

### Implementation Detail
Localization is handled by `src/locale.js`. The `LOCALE` is determined at module load time and remains fixed for the lifetime of the page; changing the language triggers a full page reload [src/locale.js:5-6]().

*   **`ko(en, koText)`**: A helper function that returns the appropriate string based on the active `isKo` state [src/locale.js:22-24]().
*   **`LocaleToggle`**: A header component that displays the language the user would switch *to* (e.g., showing "한국어" when the UI is in English) [src/locale-toggle.jsx:3-17]().

### Data Flow: Localization
The following diagram illustrates how a locale change propagates through the system.

**Locale State and Persistence**
```mermaid
graph TD
    subgraph "Storage Layer"
        LS["localStorage ('cozyclay.locale')"]
    end

    subgraph "Locale Module (src/locale.js)"
        STORED["stored()"]
        LOCALE_VAL["LOCALE constant"]
        KO_FN["ko(en, ko)"]
    end

    subgraph "UI Components"
        TOGGLE["LocaleToggle.jsx"]
        CATALOG["ObjectCatalog.jsx"]
        APP["App.jsx"]
    end

    LS -->|Read at Load| STORED
    STORED -->|Defaults to 'en'| LOCALE_VAL
    LOCALE_VAL -->|Logic Check| KO_FN
    
    TOGGLE -->|setLocale('ko')| LS
    LS -->|Trigger| RELOAD["window.location.reload()"]
    
    KO_FN -->|Translate Labels| CATALOG
    KO_FN -->|Translate UI| APP
```
**Sources:** [src/locale.js:1-34](), [src/locale-toggle.jsx:1-18](), [test/verify-korean-ui.mjs:88-112]().

---

## Technical Data Flow

The Inspector acts as a bridge between the React UI state and the scene object data model. When a user interacts with a slider, the change flows through the history system to ensure undo/redo support.

### Inspector Interaction Flow
```mermaid
graph LR
    subgraph "UI Space (React)"
        Slider["Slider Component"]
        Input["HTML Input (range)"]
    end

    subgraph "State Space"
        History["SceneHistoryStore"]
        ObjState["SceneObject Property"]
    end

    subgraph "3D Space (Three.js)"
        Gizmo["ObjectGizmo"]
        Mesh["THREE.Mesh"]
    end

    Input -->|onChange| Slider
    Slider -->|applyIn| History
    History -->|Update| ObjState
    ObjState -->|Reactive Prop| Mesh
    ObjState -->|Update Position| Gizmo
```

### Key UI Constants
The UI theme is strictly defined to match the "Unity Dark" aesthetic:
*   **Background (`--bg`)**: `#1e1e1e` [test/verify-theme.mjs:21-21]().
*   **Panel (`--panel`)**: `#2c2c2c` [test/verify-theme.mjs:23-23]().
*   **Accent (`--accent`)**: `#3a7cbf` (Unity selection blue) [test/verify-theme.mjs:24-24]().
*   **Monospace Font**: Used for all numeric editing to prevent layout shift during value changes [test/verify-theme.mjs:19-19]().

**Sources:** [src/ui.jsx:202-215](), [test/verify-theme.mjs:15-39](), [docs/unity-reference.md:17-17]().

---

## Testing and Verification

The UI components are verified through both unit tests and end-to-end browser tests.

### Headless Browser Testing
`test/verify-object-gizmo.mjs` uses the Chrome DevTools Protocol (CDP) to simulate real user input. It verifies that the Inspector correctly reflects changes made via the 3D Gizmo by querying the DOM:
*   It locates transform rows using the `.inspector-pane .vec3-row` selector [test/verify-object-gizmo.mjs:134-137]().
*   It reads input values to ensure the internal scene state matches the UI representation [test/verify-object-gizmo.mjs:136-136]().

### Locale Verification
`test/verify-korean-ui.mjs` ensures that Korean text never appears as "bare strings" in JSX. It enforces that all localized text is wrapped in `ko()` calls or defined in `_KO` mapping tables [test/verify-korean-ui.mjs:40-53]().

**Sources:** [test/verify-object-gizmo.mjs:133-137](), [test/verify-korean-ui.mjs:40-53](), [tools/qa-browser.mjs:45-51]().

---

# Page: PWA, Service Worker, and Infrastructure

# PWA, Service Worker, and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/traffic-archive.yml
- .metrics/daily.csv
- .metrics/daily.json
- .metrics/paths.json
- .metrics/referrers.json
- public/manifest.webmanifest
- public/sw.js
- src/main.jsx
- src/result-modal.jsx
- test/verify-pwa.mjs
- tools/metrics/archive-traffic.mjs
- vite.config.js

</details>



CozyClay is built as a fully static, browser-based studio that utilizes **Progressive Web App (PWA)** technologies to enable offline functionality and high-performance asset loading. The infrastructure is managed via **Vite** and a custom build pipeline that supports both local development with AI sidecars and automated CI/CD for metrics and quality assurance.

### System Infrastructure Overview

The infrastructure bridges the gap between a standard React application and a desktop-like studio experience. It manages the lifecycle of the application from the initial build and local development proxying to the deployment of a service worker that caches heavy 3D assets and motion files.

#### Infrastructure Logic Flow
The following diagram illustrates how the build configuration, service worker, and development server interact to provide the studio environment.

**Diagram: Infrastructure & PWA Orchestration**
```mermaid
graph TD
    subgraph "Build & Dev (Vite)"
        [vite.config.js] --> |"proxy /ardy"| [ArdyBridge]
        [vite.config.js] --> |"base: /"| [BuildOutput]
    end

    subgraph "PWA Shell (sw.js)"
        [BuildOutput] --> |"Scans APP_SHELL"| [sw.js]
        [sw.js] --> |"Caches"| [CORE_ASSETS]
        [sw.js] --> |"Intercepts"| [FetchEvent]
    end

    subgraph "CI/CD & Metrics"
        [traffic-archive.yml] --> |"Runs"| [archive-traffic.mjs]
        [archive-traffic.mjs] --> |"Snapshots to"| [.metrics/daily.json]
    end

    [FetchEvent] --> |"Range Request"| [206 Partial Content]
    [FetchEvent] --> |"Navigation"| [APP_SHELL Cache]
```
**Sources:** [vite.config.js:8-37](), [public/sw.js:10-25](), [.github/workflows/traffic-archive.yml:46-50]()

---

### Progressive Web App (PWA)

The PWA implementation ensures that the studio remains functional without an internet connection once installed. The core of this system is `sw.js`, which manages a versioned cache (`cozyclay-pwa-v5`) containing both hardcoded assets and dynamically discovered dependencies from the application shell.

Key features include:
*   **Asset Caching:** A list of `CORE_ASSETS` including 3D models (`.fbx`) and motion files (`.npz`) are cached during the `install` phase [public/sw.js:11-25]().
*   **Dynamic Discovery:** The service worker fetches the `APP_SHELL` (`/app/`), parses it for script and style tags, and automatically caches those built assets to ensure the specific build version is offline-ready [public/sw.js:35-48]().
*   **Media Seeking:** To support video previews and large binary assets, the service worker simulates **HTTP 206 Partial Content** responses for range requests, allowing the browser to seek through cached media [public/sw.js:80-105]().

For implementation details on the service worker lifecycle and PWA verification, see **[Progressive Web App (PWA)](#9.1)**.

**Sources:** [public/sw.js:8-25](), [public/sw.js:80-105](), [public/manifest.webmanifest:1-16]()

---

### Build and Tooling

CozyClay uses **Vite** as its primary build tool and development server. The configuration is designed to keep the production build entirely static while providing a rich development environment through proxying.

*   **Vite Configuration:** The project uses a root-absolute base path to ensure that the studio (served from `/app/`) can correctly resolve public assets located at the root [vite.config.js:8-24]().
*   **Dev Proxying:** During development, Vite proxies requests to `/ardy` and `/generation` to local sidecar processes (e.g., the ARDY bridge on port 5181), allowing the frontend to communicate with Python-based AI models seamlessly [vite.config.js:32-35]().
*   **Infrastructure Testing:** The PWA and build integrity are verified via `test/verify-pwa.mjs`, which simulates service worker installation and validates the `manifest.webmanifest` structure [test/verify-pwa.mjs:9-50]().

For details on the dev server orchestrator and QA tools, see **[Build, Dev Server, and Tooling](#9.2)**.

**Sources:** [vite.config.js:8-37](), [test/verify-pwa.mjs:9-30]()

---

### CI/CD and Traffic Metrics

The repository includes a specialized workflow for archiving GitHub traffic statistics. Since GitHub only retains traffic data for 14 days, the `traffic-archive.yml` workflow snapshots this data into a permanent time series within the `.metrics/` directory.

*   **Metric Archiving:** The `archive-traffic.mjs` script uses the GitHub API to fetch views, clones, and referrers, merging them into `daily.json` and `daily.csv` [tools/metrics/archive-traffic.mjs:87-108]().
*   **Automation:** This job runs daily via a cron schedule, provided a `TRAFFIC_TOKEN` with repository admin rights is present [.github/workflows/traffic-archive.yml:14-16]().

**Sources:** [.github/workflows/traffic-archive.yml:1-16](), [tools/metrics/archive-traffic.mjs:18-51](), [.metrics/daily.json:1-86]()

---

### Code Entity Mapping

The following diagram maps high-level infrastructure concepts to specific files and symbols in the codebase.

**Diagram: Infrastructure Entity Map**
```mermaid
classDiagram
    class BuildConfiguration {
        vite.config.js
        base: "/"
        proxy: "/ardy"
    }
    class ServiceWorker {
        sw.js
        CACHE_NAME: "cozyclay-pwa-v5"
        APP_SHELL: "/app/"
        CORE_ASSETS: Array
    }
    class PWAManifest {
        manifest.webmanifest
        start_url: "/app/"
        display: "standalone"
    }
    class MetricsSystem {
        archive-traffic.mjs
        daily.json
        daily.csv
    }

    BuildConfiguration --> PWAManifest : "References via index.html"
    ServiceWorker --> BuildConfiguration : "Caches output"
    MetricsSystem --> "GitHub API" : "Polls traffic"
```
**Sources:** [vite.config.js:8-37](), [public/sw.js:1-25](), [public/manifest.webmanifest:1-9](), [tools/metrics/archive-traffic.mjs:87-92]()

---

# Page: Progressive Web App (PWA)

# Progressive Web App (PWA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- public/ardy/cskel27-rest.json
- public/favicon.ico
- public/fonts/instrument-serif-italic-latin.woff2
- public/fonts/instrument-serif-latin.woff2
- public/fonts/inter-latin.woff2
- public/icons/apple-touch-icon.png
- public/icons/icon-192.png
- public/icons/icon-32.png
- public/icons/icon-512.png
- public/icons/icon-maskable-512.png
- public/manifest.webmanifest
- public/models/x-bot-tpose.fbx
- public/sw.js
- src/main.jsx
- src/pwa.js
- src/result-modal.jsx
- test/verify-pwa.mjs

</details>



CozyClay is designed as a Progressive Web App (PWA) to ensure offline availability, rapid loading, and a standalone desktop-like experience for 3D staging and character posing. The implementation centers around a robust service worker strategy that handles aggressive caching of core assets, dynamic discovery of built assets, and specialized handling for media range requests.

## Service Worker Lifecycle

The service worker `sw.js` manages the application lifecycle through standard event listeners, ensuring that the `APP_SHELL` is always available offline.

### Installation and Asset Discovery
During the `install` phase, the service worker performs two distinct caching operations:
1.  **Core Asset Caching**: It fetches and stores a static list of `CORE_ASSETS` defined in `sw.js`, including the manifest, icons, fonts, and base FBX models [public/sw.js:11-25]().
2.  **Dynamic Asset Discovery**: The function `cacheBuiltAssets` fetches the `APP_SHELL` (`/app/`), parses the returned HTML for `src` and `href` attributes using a regular expression, and automatically caches any discovered local assets (such as Vite-bundled JS and CSS files) [public/sw.js:35-48]().

### Activation and Cache Rotation
To prevent storage bloat and ensure consistency, the `activate` event performs cache rotation. It identifies old caches starting with `CACHE_PREFIX` ("cozyclay-pwa-") and deletes any that do not match the current `CACHE_NAME` (currently `v5`) [public/sw.js:61-69]().

### Update Logic
The client-side `pwa.js` listens for `updatefound` events. When a new service worker is installed but waiting, it dispatches a `PWA_UPDATE_EVENT` (`cozyclay:pwa-update-ready`) to the window [src/pwa.js:1-5](). The service worker includes a `message` listener for `SKIP_WAITING`, allowing the UI to trigger an immediate takeover [public/sw.js:71-73]().

### Data Flow: PWA Registration and Update
The following diagram illustrates the interaction between the main entry point, the registration utility, and the service worker.

```mermaid
sequenceDiagram
    participant Main as "src/main.jsx"
    participant Reg as "src/pwa.js (registerPwa)"
    participant SW as "public/sw.js"
    participant Nav as "navigator.serviceWorker"

    Main->>Reg: call registerPwa()
    Reg->>Nav: register("sw.js")
    Nav->>SW: "install" event
    activate SW
    SW->>SW: fetch(CORE_ASSETS)
    SW->>SW: cacheBuiltAssets(APP_SHELL)
    deactivate SW
    SW-->>Reg: registration complete
    
    Note over Reg, SW: When new version detected
    Nav->>SW: "install" (new version)
    SW-->>Reg: "updatefound" event
    Reg->>Reg: announceUpdate()
    Reg->>Main: dispatch PWA_UPDATE_EVENT
```
**Sources:** [src/main.jsx:8-8](), [src/pwa.js:7-42](), [public/sw.js:50-59]().

---

## Fetch Strategy and Range Requests

The `fetch` listener in `sw.js` implements a "Cache First, Network Fallback" strategy for assets, with special exceptions for ARDY API calls and media seeking.

### Range Request Simulation
Standard service worker `caches.match()` does not natively support HTTP Range requests, which are required for seeking within video files or large binary buffers. `sw.js` intercepts requests containing a `range` header [public/sw.js:80-105](). 
- If the network fetch fails, it retrieves the full asset from the cache.
- It manually parses the `bytes=start-end` header [public/sw.js:88-91]().
- It slices the `ArrayBuffer` and returns a `206 Partial Content` response with appropriate `content-range` and `content-length` headers [public/sw.js:92-101]().

### Navigation and API Exclusions
- **Navigation**: Requests with `mode: "navigate"` (e.g., page refreshes) attempt to fetch from the network first to get the latest version, falling back to the cached `APP_SHELL` or `index.html` if offline [public/sw.js:107-118]().
- **ARDY Bypass**: Requests to the ARDY bridge (pathnames including `/ardy/`) are never cached, as they represent dynamic local server interactions [public/sw.js:79-79]().

**Sources:** [public/sw.js:75-127]().

---

## Manifest and Branding

The application is defined as a standalone tool via `manifest.webmanifest`.

| Property | Value | Description |
| :--- | :--- | :--- |
| `id` / `start_url` | `/app/` | Scopes the app to the studio environment [public/manifest.webmanifest:2-8](). |
| `display` | `standalone` | Removes browser UI for an app-like feel [public/manifest.webmanifest:9-9](). |
| `orientation` | `landscape-primary` | Forces landscape for the dual-viewport editor [public/manifest.webmanifest:14-14](). |
| `theme_color` | `#232323` | Matches the editor's dark interface [public/manifest.webmanifest:16-16](). |

### Icons
The PWA includes a suite of PNG icons redrawn for version `v5` to improve legibility and platform integration (e.g., maskable icons for Android) [public/sw.js:7-8]().
- `icon-192.png`: General purpose icon [public/manifest.webmanifest:24-28]().
- `icon-512.png`: High-resolution splash screen icon [public/manifest.webmanifest:30-34]().
- `icon-maskable-512.png`: Adaptive icon for varied platform shapes [public/manifest.webmanifest:36-40]().

**Sources:** [public/manifest.webmanifest:1-42](), [public/sw.js:1-8]().

---

## Verification and Testing

PWA integrity is maintained via `test/verify-pwa.mjs`, which performs static and behavioral checks.

### Static Verification
The test suite reads `public/manifest.webmanifest` and `index.html` to ensure:
- Manifest properties (name, start_url, display mode) are correct [test/verify-pwa.mjs:9-15]().
- Icons exist on disk and match the dimensions specified in the manifest [test/verify-pwa.mjs:22-30]().
- The HTML metadata correctly links the manifest and `apple-touch-icon` [test/verify-pwa.mjs:33-38]().

### Behavioral Simulation
The suite uses `node:vm` to run `sw.js` in a simulated service worker context. The `simulateWorkerInstall` function mocks the `caches` and `fetch` APIs to verify that the installation logic correctly handles missing assets by rejecting the `install` promise [test/verify-pwa.mjs:52-90]().

### Entity Mapping: PWA Components
This diagram maps the logical PWA requirements to the specific files and functions implementing them.

```mermaid
graph TD
    subgraph "Browser Space"
        main["src/main.jsx"]
        pwa_reg["src/pwa.js: registerPwa()"]
    end

    subgraph "Service Worker (sw.js)"
        install["install listener"]
        fetch_logic["fetch listener"]
        range_req["Range Request Simulation"]
        asset_discovery["cacheBuiltAssets()"]
    end

    subgraph "Static Assets"
        manifest["public/manifest.webmanifest"]
        icons["public/icons/*.png"]
    end

    main --> pwa_reg
    pwa_reg -- "registers" --> install
    install -- "parses APP_SHELL" --> asset_discovery
    fetch_logic -- "handles seeking" --> range_req
    pwa_reg -- "reads" --> manifest
    manifest -- "references" --> icons
```
**Sources:** [src/main.jsx:8-8](), [src/pwa.js:25-27](), [public/sw.js:35-40](), [public/sw.js:80-102](), [public/manifest.webmanifest:22-41]().

**Sources:**
- `public/sw.js`
- `src/pwa.js`
- `src/main.jsx`
- `public/manifest.webmanifest`
- `test/verify-pwa.mjs`

---

# Page: Build, Dev Server, and Tooling

# Build, Dev Server, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/traffic-archive.yml
- .metrics/daily.csv
- .metrics/daily.json
- .metrics/paths.json
- .metrics/referrers.json
- .npmignore
- bin/cozyclay.mjs
- package-lock.json
- test/generation/verify-runway-provider.mjs
- test/process/verify-lifecycle.mjs
- tools/dev-full.mjs
- tools/metrics/archive-traffic.mjs
- tools/process-supervisor.mjs
- tools/qa-crop3.mjs
- tools/qa-playview.mjs
- tools/qa-screenshot.mjs
- tools/qa-visual.mjs
- vite.config.js

</details>



CozyClay utilizes a modern frontend toolchain centered around Vite, supplemented by custom Node.js orchestrators to manage the dual-process nature of the studio (Frontend + ARDY Bridge). The build system is designed to produce a zero-dependency static distribution while providing a robust development environment that integrates local or remote AI motion generation services.

## Vite Configuration

The build process is managed by Vite, configured to handle a multi-page entry point structure. This allows the repository to serve the landing page, the studio application, and educational content from a single build artifact.

### Entry Points and Base Path
The configuration defines three primary HTML entry points:
*   **Landing**: The root `index.html` for the marketing site [vite.config.js:17-17]().
*   **App**: The core studio application located at `app/index.html` [vite.config.js:19-19]().
*   **AI Camera Control**: A specific search-facing article [vite.config.js:21-21]().

The `base` is set to `/` because the studio is served from the `/app/` directory while public assets (like 3D models) reside at the root. A relative base would cause asset resolution failures in the deep-linked application paths [vite.config.js:9-12]().

### Dev Proxy
During development, Vite proxies specific paths to local sidecar services:
*   `/ardy`: Proxied to the ARDY Bridge (default port 5181) for motion generation [vite.config.js:33-33]().
*   `/generation`: Proxied to the AI Video Bridge (default port 5182) [vite.config.js:34-34]().

**Sources:** [vite.config.js:8-37]()

## Development Orchestration

### The `dev-full.mjs` Orchestrator
To simplify development, the `dev-full.mjs` script acts as a master process that launches both the Vite development server and the `ardy/bridge.mjs` sidecar. This ensures that developers have access to the full suite of AI generation tools without manually starting multiple terminal sessions.

### Process Supervisor
The `tools/process-supervisor.mjs` utility manages the lifecycle of child processes. It ensures that if the main development process is terminated, all child sidecars (Vite, Python workers, Bridge) are cleanly shut down to prevent orphaned processes from hanging onto GPU memory or network ports.

### Browser Launcher (`npx cozyclay`)
The `bin/cozyclay.mjs` script provides a zero-dependency entry point for users running the studio via `npx`.

| Feature | Implementation |
| :--- | :--- |
| **Static Serving** | Built-in HTTP server using `node:http` and `node:fs` [bin/cozyclay.mjs:91-101](). |
| **MIME Mapping** | Comprehensive `TYPES` map for `.wasm`, `.fbx`, `.npz`, and standard web assets [bin/cozyclay.mjs:30-45](). |
| **Bridge Proxy** | Manual pipe implementation to forward `/ardy` requests to the sidecar [bin/cozyclay.mjs:105-120](). |
| **Star Prompt** | A non-intrusive CLI prompt that asks for a GitHub star only after 60 seconds of use [bin/cozyclay.mjs:155-180](). |

**Sources:** [bin/cozyclay.mjs:1-180](), [tools/process-supervisor.mjs:1-50]()

## QA and Visual Testing Tools

CozyClay includes specialized tools for automated visual inspection and documentation generation using the Chrome DevTools Protocol (CDP).

### Automated Documentation Screenshots
The `tools/qa-screenshot.mjs` script automates the creation of the main studio screenshot used in the project README. It performs the following sequence:
1.  Connects to a running browser instance via WebSocket [tools/qa-screenshot.mjs:7-8]().
2.  Waits for the React application to hydrate and the hierarchy to populate [tools/qa-screenshot.mjs:16-16]().
3.  Programmatically clicks the "Add Object" trigger and selects a "Cube" to show the gizmo and inspector [tools/qa-screenshot.mjs:17-19]().
4.  Captures a PNG and writes it to `docs/images/cozyclay-studio.png` [tools/qa-screenshot.mjs:21-22]().

### Visual Regression Capture
`tools/qa-visual.mjs` captures multiple UI states to help developers identify layout shifts or spacing regressions across different panels:
*   **Default**: The empty scene state [tools/qa-visual.mjs:24-24]().
*   **Transform**: The inspector showing `vec3-row` transform cards [tools/qa-visual.mjs:31-31]().
*   **Motion**: The ARDY motion inspector [tools/qa-visual.mjs:36-36]().
*   **PlayView**: The specialized playback viewport [tools/qa-visual.mjs:46-46]().

**Sources:** [tools/qa-screenshot.mjs:1-24](), [tools/qa-visual.mjs:1-51]()

## Tooling Data Flow

The following diagram illustrates how the various tooling components interact to provide a unified development experience.

**Tooling Process Hierarchy**
```mermaid
graph TD
    subgraph "Host Process"
        Orchestrator["dev-full.mjs / bin/cozyclay.mjs"]
    end

    subgraph "Child Processes"
        Vite["Vite Dev Server (Port 5180)"]
        Bridge["ARDY Bridge (Port 5181)"]
        Python["Python Worker (ARDY Gen)"]
    end

    subgraph "QA Tools (CDP)"
        QABrowser["qa-browser.mjs"]
        QAShot["qa-screenshot.mjs"]
    end

    Orchestrator -->|spawn| Vite
    Orchestrator -->|spawn| Bridge
    Bridge -->|spawn| Python
    
    QAShot -->|WebSocket| Vite
    QABrowser -->|Input.dispatch| Vite
    
    Vite -.->|Proxy /ardy| Bridge
```
**Sources:** [bin/cozyclay.mjs:105-120](), [vite.config.js:32-35](), [tools/qa-screenshot.mjs:7-11]()

## Publishing and Metrics

### NPM Filter
The `.npmignore` file is configured to exclude development-only directories (`test/`, `tools/`, `.github/`) and source assets (`public/`) that are already bundled into `dist/` during the build process [ .npmignore:4-12](). This ensures the published package is lean and contains only the production-ready application and the `npx` launcher.

### Traffic Metrics Workflow
The project maintains a permanent time series of repository traffic using a GitHub Action (`.github/workflows/traffic-archive.yml`) and a custom script (`tools/metrics/archive-traffic.mjs`).

1.  **Retention Bypass**: Since GitHub only keeps traffic data for 14 days, the `archive-traffic.mjs` script fetches views, clones, and referrers via the GitHub API [tools/metrics/archive-traffic.mjs:87-92]().
2.  **Deduplication**: Daily counts are keyed by timestamp in `daily.json`, allowing the script to update the current day's numbers without creating duplicates [tools/metrics/archive-traffic.mjs:101-108]().
3.  **CSV Export**: The script also generates a `daily.csv` for easy consumption by external data analysis tools [tools/metrics/archive-traffic.mjs:123-132]().

**Sources:** [.github/workflows/traffic-archive.yml:1-62](), [tools/metrics/archive-traffic.mjs:1-138]()

## Entity Mapping: Tooling to Code

This diagram maps conceptual tooling roles to the specific files and classes that implement them.

**Tooling Entity Map**
```mermaid
classDiagram
    class BuildSystem {
        vite.config.js
        package.json
    }
    class RuntimeOrchestrator {
        dev-full.mjs
        bin/cozyclay.mjs
        process-supervisor.mjs
    }
    class QATools {
        qa-browser.mjs
        qa-screenshot.mjs
        qa-visual.mjs
    }
    class MetricsEngine {
        archive-traffic.mjs
        traffic-archive.yml
    }

    BuildSystem --|> RuntimeOrchestrator : "Provides dist/"
    RuntimeOrchestrator --|> QATools : "Targets dev server"
    MetricsEngine --|> BuildSystem : "Tracks repo health"
```
**Sources:** [vite.config.js:8-37](), [bin/cozyclay.mjs:1-16](), [tools/qa-screenshot.mjs:1-4](), [tools/metrics/archive-traffic.mjs:1-11]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- package.json
- test/scene-panel-harness.html
- test/scene-panel-harness.jsx
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The CozyClay testing infrastructure is designed to ensure stability across both the mathematical core (Node.js unit tests) and the interactive 3D editor (headless browser tests). The strategy prioritizes **deterministic execution** and **environment isolation**, particularly for the complex interactions between the React state, Three.js render loop, and the Chrome DevTools Protocol (CDP).

### Test Strategy Overview

The codebase utilizes two distinct testing tiers to validate the application:

1.  **Headless Browser Tests (CDP):** These tests drive a real instance of Chrome/Chromium to validate behaviors that cannot be simulated in a pure Node.js environment, such as WebGL picking, layer masking, and pointer-event propagation [test/verify-object-gizmo.mjs:2-12]().
2.  **Unit and Integration Tests:** These are pure Node.js scripts that validate business logic, such as scene state transitions, history management, and the ARDY motion generation pipeline [package.json:9-15]().

### Test Execution Lifecycle

Testing is orchestrated via `npm` scripts defined in `package.json`. Browser-based tests are supervised by `qa-browser.mjs`, which handles the lifecycle of the headless browser and the test runner [tools/qa-browser.mjs:44-84]().

#### Testing Infrastructure Components
| Component | Responsibility | Key Symbols |
| :--- | :--- | :--- |
| **QA Browser Supervisor** | Manages Chrome lifecycle, CDP port allocation, and temporary profile cleanup. | `spawnOwned`, `CDP_PORT`, `profileDir` |
| **CDP Bridge** | Dispatches low-level input events (mouse/key) and evaluates JS in the page context. | `Input.dispatchMouseEvent`, `Runtime.evaluate` |
| **QA Hooks** | Global window objects exposed by the app for test inspection. | `window.__sceneHistory`, `window.__gizmoHandles` |
| **Process Supervisor** | Ensures child processes are terminated on test completion or failure. | `terminateOwned`, `installSignalCleanup` |

**Sources:** [package.json:5-38](), [tools/qa-browser.mjs:1-84](), [test/verify-object-gizmo.mjs:18-56]()

### System Interaction: Test Runner to Browser
This diagram illustrates how the testing infrastructure bridges the gap between the terminal (Natural Language/CLI Space) and the internal application state (Code Entity Space).

**Test Orchestration Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        A["npm run test:objects"] --> B["qa-browser.mjs"]
    end

    subgraph "Process Space"
        B --> C["Headless Chrome"]
        B --> D["verify-object-gizmo.mjs"]
    end

    subgraph "Code Entity Space (Browser)"
        D -- "CDP: Input.dispatchMouseEvent" --> E["ObjectGizmo.jsx"]
        D -- "CDP: Runtime.evaluate" --> F["window.__sceneHistory"]
        E -- "Update State" --> F
    end

    D -- "Assertion" --> G["Terminal Output (PASS/FAIL)"]
```
**Sources:** [tools/qa-browser.mjs:45-72](), [test/verify-object-gizmo.mjs:70-79](), [test/verify-object-gizmo.mjs:130-132]()

---

### Browser-Based End-to-End Tests
These tests validate the "Unity-style" interaction model [docs/unity-reference.md:1-24](). They use `Input.dispatchMouseEvent` to simulate dragging gizmo handles and verify that the 3D transforms in the `Inspector` update correctly [test/verify-object-gizmo.mjs:70-89](). 

Key areas covered include:
*   **Object Manipulation:** Validating that axis arrows and rotation rings correctly update `scene-objects.js` state [test/verify-object-gizmo.mjs:9-12]().
*   **Viewport Layout:** Ensuring the dual-render scissor regions correctly map pointer coordinates.
*   **PWA Functionality:** Verifying `sw.js` caching and offline capabilities.

For details, see [Browser-Based End-to-End Tests](#10.1).

**Sources:** [test/verify-object-gizmo.mjs:2-16](), [docs/unity-reference.md:22-48]()

---

### Unit and Integration Tests
Node.js tests focus on the "pure" logic of the system. These scripts import modules directly and assert on data structures without a browser environment.

**Core Test Categories:**
*   **History & State:** `verify-history.mjs` validates the transaction-based undo/redo store [package.json:11]().
*   **Motion Pipeline:** The ARDY test suite (`verify-fk`, `verify-npz`, etc.) ensures skeletal animations and bridge communications remain consistent [package.json:25]().
*   **UI & Theme:** `verify-theme.mjs` checks that CSS tokens and React constants align with the brand guidelines (e.g., "Unity dark" background `#1e1e1e`) [test/verify-theme.mjs:21-24]().

For details, see [Unit and Integration Tests](#10.2).

**Sources:** [package.json:9-25](), [test/verify-theme.mjs:4-39]()

### Data Flow: State Validation
This diagram maps how the test suite interacts with the core application logic entities.

**State Verification Mapping**
```mermaid
graph LR
    subgraph "Test Suite (Node.js)"
        T1["verify-history.mjs"]
        T2["verify-theme.mjs"]
    end

    subgraph "Application Core (Code Entities)"
        S1["createSceneHistoryStore"]
        S2["styles.css"]
        S3["App.jsx (Constants)"]
    end

    T1 -- "Validates Transactions" --> S1
    T2 -- "Regex Check Tokens" --> S2
    T2 -- "Verify Brand Strings" --> S3
```
**Sources:** [package.json:11](), [test/verify-theme.mjs:10-13](), [test/verify-theme.mjs:15-21]()

---

# Page: Browser-Based End-to-End Tests

# Browser-Based End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- public/manifest.webmanifest
- public/sw.js
- src/main.jsx
- src/result-modal.jsx
- test/scene-panel-harness.html
- test/scene-panel-harness.jsx
- test/verify-ik-browser.mjs
- test/verify-layout.mjs
- test/verify-object-gizmo.mjs
- test/verify-pwa.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The browser-based end-to-end (E2E) test suite provides verification of features that cannot be adequately tested in a headless Node.js environment. This includes 3D viewport interactions, pointer-capture ordering, CSS layout persistence, and Chrome DevTools Protocol (CDP) driven input simulation.

## 1. Test Supervision and Orchestration

The E2E suite is managed by `qa-browser.mjs`, which acts as a process supervisor for the browser environment.

### qa-browser.mjs
This script automates the lifecycle of a headless Chrome/Chromium instance. It performs the following steps:
1.  **Environment Discovery**: Locates a Chrome binary using a list of candidates or the `CHROME_PATH` environment variable [tools/qa-browser.mjs:20-27]().
2.  **Port Management**: Ensures the CDP port (default `9222`) is available before launching [tools/qa-browser.mjs:29-37]().
3.  **Profile Isolation**: Creates a unique temporary user data directory for every run to prevent state leakage between tests [tools/qa-browser.mjs:39-42]().
4.  **Process Lifecycle**: Spawns the browser with `--headless=new` and `--remote-debugging-port`, waits for the CDP `/json/version` endpoint to respond, and then executes the specified test runner command [tools/qa-browser.mjs:45-72]().
5.  **Cleanup**: Automatically terminates child processes and deletes temporary profiles upon completion or interruption [tools/qa-browser.mjs:80-84]().

**Sources:** [tools/qa-browser.mjs:1-84]()

## 2. CDP-Driven Input Simulation

Tests interact with the application by sending raw commands over the Chrome DevTools Protocol. This bypasses the DOM event system to simulate realistic user behavior like dragging and key combinations.

### Input Dispatching
Tests utilize `Input.dispatchMouseEvent` and `Input.dispatchKeyEvent` to drive the UI:
*   **Mouse Interaction**: The `mouse` function wraps `Input.dispatchMouseEvent`, handling button masks (Left: 1, Right: 2, Middle: 4) and modifier bits [test/verify-object-gizmo.mjs:65-79]().
*   **Drag Simulation**: The `drag` function interpolates positions over a series of `mouseMoved` events to simulate natural movement, which is critical for the Object Gizmo's logic [test/verify-object-gizmo.mjs:80-89]().
*   **Key Combos**: `pressKeyCombo` allows sending `keyDown`/`keyUp` events with modifiers like Ctrl/Cmd for undo/redo testing [test/verify-object-gizmo.mjs:97-102]().

### Browser-to-Code Interaction Map
This diagram shows how the test scripts bridge the gap between high-level "Natural Language" test steps and the underlying CDP/Application entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Step1["'Drag the Cube'" ]
        Step2["'Undo the Move'" ]
    end

    subgraph "Code Entity Space"
        CDP_M["Input.dispatchMouseEvent"]
        CDP_K["Input.dispatchKeyEvent"]
        Gizmo["ObjectGizmo Component"]
        History["window.__sceneHistory"]
        
        Step1 --> CDP_M
        Step2 --> CDP_K
        CDP_M --> Gizmo
        CDP_K --> History
    end
    
    style Step1 stroke-dasharray: 5 5
    style Step2 stroke-dasharray: 5 5
```
**Sources:** [test/verify-object-gizmo.mjs:65-102](), [src/object-gizmo.jsx:1-15]() (implied by context)

## 3. Runtime Hooks and QA Verification

The application exposes specific hooks on the `window` object to allow the test suite to inspect internal state that is not reflected in the DOM.

### Key Hooks
*   `window.__sceneHistory`: Used to verify the length and state of the undo/redo stack [test/verify-object-gizmo.mjs:130]().
*   `window.__cozyclay.rigA`: Provides access to the character rig for IK testing [test/verify-ik-browser.mjs:90]().
*   `window.__ikControlScreenPositions()`: Returns the 2D screen coordinates of IK handles, allowing the test to click exactly on a joint [test/verify-ik-browser.mjs:101-104]().
*   `window.__ikVisibilityPerformance()`: Exposes metrics on raycasting passes to ensure the visibility engine is optimized [test/verify-ik-browser.mjs:106-118]().

### Implementation Flow
```mermaid
sequenceDiagram
    participant Test as verify-ik-browser.mjs
    participant CDP as Chrome DevTools Protocol
    participant App as CozyClay App (Browser)

    Test->>CDP: Runtime.evaluate("window.__ikControlScreenPositions()")
    CDP->>App: Execute JS
    App-->>CDP: Return { head: {x, y}, ... }
    CDP-->>Test: JSON Response
    Test->>CDP: Input.dispatchMouseEvent(type: mousePressed, x, y)
    CDP->>App: Inject Mouse Event
    App->>App: update ikFocus state
```
**Sources:** [test/verify-ik-browser.mjs:54-67](), [test/verify-ik-browser.mjs:101-124]()

## 4. Specific Test Suites

### verify-object-gizmo.mjs
Focuses on the 3D manipulation pipeline. It verifies that:
*   The Move, Rotate, and Scale gizmos are pickable and transform objects correctly [test/verify-object-gizmo.mjs:10-12]().
*   Snap modifiers (Ctrl/Cmd) function as expected [test/verify-object-gizmo.mjs:67-69]().
*   Persistence survives page reloads by clearing and checking `localStorage` [test/verify-object-gizmo.mjs:153-160]().

### verify-layout.mjs
A static analysis and runtime check for the React-based workspace.
*   **Persistence**: Checks for `WORKSPACE_LAYOUT_KEY` usage to ensure sidebar widths and panel states are saved [test/verify-layout.mjs:16-23]().
*   **Interactions**: Verifies the presence of `beginWorkspaceResize` and `beginInsetDrag` handlers [test/verify-layout.mjs:17-22]().
*   **Conditional Rendering**: Ensures the inset view skips its render pass when collapsed to save performance [test/verify-layout.mjs:24]().

### verify-ik-browser.mjs
Tests the Inverse Kinematics visibility and interaction system.
*   **Occlusion**: Verifies that joints hidden by the character's own body (e.g., a far shoulder) are not interactable [test/verify-ik-browser.mjs:138-157]().
*   **Performance**: Ensures that the IK visibility pass stays below the interaction-jank threshold (<100ms) and reuses results when idle [test/verify-ik-browser.mjs:106-118]().

### verify-pwa.mjs
Validates the Progressive Web App infrastructure.
*   **Manifest**: Checks `manifest.webmanifest` for correct `start_url`, `display` mode, and icon availability [test/verify-pwa.mjs:9-31]().
*   **Service Worker**: Simulates the `sw.js` installation lifecycle and verifies that it fails if core assets (like `.npz` or `.fbx` models) are missing [test/verify-pwa.mjs:42-90]().
*   **Range Requests**: Confirms the service worker handles `bytes` range requests, which is necessary for media seeking in the browser [test/verify-pwa.mjs:48-49]().

**Sources:** [test/verify-layout.mjs:1-68](), [test/verify-object-gizmo.mjs:1-160](), [test/verify-ik-browser.mjs:1-165](), [test/verify-pwa.mjs:1-96]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/timeline-coordinates.js
- src/ardy/timeline.jsx
- src/camera-block.js
- src/camera-follow.js
- src/camera-rail-schedule.js
- src/controls.jsx
- src/cuts.js
- src/hierarchy-model.js
- src/hierarchy-panel.jsx
- src/history.js
- src/locale-toggle.jsx
- src/locale.js
- src/planview.jsx
- src/scene-history.js
- src/scenes.js
- src/shot-authoring.js
- test/ardy/compare-npz.mjs
- test/ardy/parity-e2e.mjs
- test/ardy/verify-base-free.mjs
- test/ardy/verify-compare-npz.mjs
- test/ardy/verify-fill.mjs
- test/ardy/verify-npz.mjs
- test/ardy/verify-playback-skinning.mjs
- test/ardy/verify-pose-shape.mjs
- test/ardy/verify-sequence-bridge.mjs
- test/verify-camera-follow.mjs
- test/verify-camera-rail-schedule.mjs
- test/verify-cuts.mjs
- test/verify-hierarchy.mjs
- test/verify-history.mjs
- test/verify-korean-ui.mjs
- test/verify-scenes.mjs
- test/verify-shot-authoring.mjs
- test/verify-timeline-camera.mjs
- test/verify-timeline-shots.mjs
- tools/ardy/BRIDGE.md
- tools/ardy/README.md

</details>



The CozyClay testing infrastructure utilizes a dual-strategy approach: **Browser-Based E2E Tests** (via Chrome DevTools Protocol) and **Node.js Unit/Integration Tests**. This page details the Node.js suite, which validates core business logic, data persistence, and the ARDY motion engine in a headless environment.

## Core Domain Logic Tests

These tests verify the "Pure" logic of the system—modules that manage state, history, and mathematical transformations without requiring a DOM or WebGL context.

### Scene and Document Persistence
The scene management tests ensure that multi-scene documents can be created, duplicated, and migrated across schema versions without data loss or reference contamination.

*   **Implementation**: `verify-scenes.mjs` exercises the `src/scenes.js` module. It validates that duplicating a scene performs a deep clone of the `shotDocument`, `stage`, and `objects` to prevent "contamination" (where mutating a duplicate affects the source) [test/verify-scenes.mjs:51-67]().
*   **Migration Logic**: It verifies the transition from `v1` (global actor setup) to `v2` (per-scene actor envelopes), ensuring every migrated scene receives the legacy global state [test/verify-scenes.mjs:111-143]().
*   **Data Flow**:
    1.  `serializeSceneDocument` converts state to JSON [src/scenes.js:207-209]().
    2.  `readSceneDocument` parses and tags the status (`valid`, `migrated`, `corrupt`) [src/scenes.js:179-205]().
    3.  `repairDocument` handles structural fixes and unique ID generation [src/scenes.js:158-169]().

### Shot and Cut Editorial Model
The `verify-cuts.mjs` suite validates the temporal logic of the timeline's shot lane.

*   **Key Behaviors**:
    *   **Collision Detection**: `reorderShot` and `resizeShot` must reject operations that result in overlapping shots [test/verify-cuts.mjs:42-53]().
    *   **Split Logic**: `cutAtFrame` divides a shot into two, ensuring `cameraKeys` are partitioned correctly based on the cut frame [test/verify-cuts.mjs:55-58]().
    *   **Gap Management**: Uncovered timeline regions are treated as "free camera" time, returning `null` from `shotAtFrame` [test/verify-cuts.mjs:22-31]().

### Undo/Redo History
`verify-history.mjs` tests the transaction-based history store. It verifies the lifecycle of `begin()`, `applyIn()`, and `end()`, ensuring that multiple atomic changes can be coalesced into a single undo step and that the `HISTORY_LIMIT` is respected.

| Test Script | Target Module | Key Functions Verified |
| :--- | :--- | :--- |
| `verify-scenes.mjs` | `src/scenes.js` | `duplicateScene`, `repairDocument`, `readSceneDocument` |
| `verify-cuts.mjs` | `src/cuts.js` | `cutAtFrame`, `reorderShot`, `shotIndexAtFrame` |
| `verify-history.mjs` | `src/history.js` | `createHistoryStore`, `undo`, `redo`, `coalesce` |
| `verify-shot-authoring.mjs`| `src/shot-authoring.js`| `repairKeys`, `migrateCamera`, `repairRail` |

**Sources**: [test/verify-scenes.mjs:1-22](), [src/scenes.js:1-10](), [test/verify-cuts.mjs:1-15](), [src/cuts.js:1-7](), [test/verify-shot-authoring.mjs:1-13]().

---

## Timeline and Camera Integration

These tests verify the integration between the UI components and the underlying mathematical models for camera movement.

### Unified Timeline Contract
`verify-timeline-camera.mjs` performs a static analysis of `App.jsx` and `timeline.jsx` to ensure the "Unified Shot Block" contract is maintained.

*   **Lane Cadence**: Verifies that ruler labels and gridlines share a `GRID_STEP_FRAMES` of 10 [test/verify-timeline-camera.mjs:21-22]().
*   **Camera Dots**: Ensures camera keyframes are rendered as dots (`tl-marker cam`) rather than chips, and that dragging them triggers `onCameraKeyframeMove` [test/verify-timeline-camera.mjs:26-31]().
*   **Interpolation**: Validates that `cameraMoveAt` samples keys segment-by-segment using `interpolateFraming` [test/verify-timeline-camera.mjs:36-37]().

### Camera Follow and Rail Scheduling
*   **Follow Logic**: `verify-camera-follow.mjs` tests the `src/camera-follow.js` module, specifically the spring-based damping system.
*   **Rail Scheduling**: `verify-camera-rail-schedule.mjs` validates `resolveRailSchedule`, ensuring the camera dolly correctly clamps to the `RAIL_SCHEDULE_RANGE` and handles the `railStartMode` (Head vs Nearest) [src/shot-authoring.js:120-127]().

**Sources**: [test/verify-timeline-camera.mjs:1-50](), [src/ardy/timeline.jsx:53-58](), [src/shot-authoring.js:35-43]().

---

## Hierarchy and UI Localization

### Hierarchy Model
`verify-hierarchy.mjs` validates the structural integrity of the `HIERARCHY_NODES` template.

*   **Tree Constraints**: Verifies that the tree depth does not exceed 5 levels and that all `rig` nodes (e.g., `rig.leftHand`) route to the correct IK focus IDs in the application [test/verify-hierarchy.mjs:46-62]().
*   **Scene Isolation**: Ensures workflow nodes like `motion` or `ik` stay out of the scene tree, as they are managed via specific sidebar tabs [test/verify-hierarchy.mjs:26-31]().

### Korean Localization
`verify-korean-ui.mjs` ensures the robustness of the `ko()` translation wrapper.

*   **No Bare Korean**: The test scans source files to ensure no Korean characters exist outside of `ko()` calls, `isKo` branches, or `*_KO` mapping tables [test/verify-korean-ui.mjs:40-53]().
*   **Fallback Determinism**: Validates that the UI defaults to English even on a Korean browser if no `localStorage` preference is set [test/verify-korean-ui.mjs:88-90]().

**Sources**: [test/verify-hierarchy.mjs:18-31](), [src/hierarchy-panel.jsx:7-36](), [test/verify-korean-ui.mjs:1-15](), [src/locale.js:1-10]().

---

## ARDY Motion Engine Suite

The ARDY suite (located in `test/ardy/`) verifies the motion generation and playback pipeline.

### NPZ and Playback
*   **`verify-npz.mjs`**: Validates the decoding of `.npz` motion files, ensuring the `ArrayBuffer` alignment matches the `cskel27` skeleton format.
*   **`verify-playback-skinning.mjs`**: Tests `applyMotionFrame`, verifying that the IK correction layer is correctly blended over the base motion data.
*   **`verify-fill.mjs`**: Tests the motion "in-filling" logic used when transitions occur between clips.

### Bridge and Sequence
*   **`verify-sequence-bridge.mjs`**: Validates the communication between the browser and the `bridge.mjs` sidecar. It mocks the `/ardy/generate` endpoint to ensure the waypoint splines are correctly densified before being sent to the Python backend.
*   **`parity-e2e.mjs`**: A high-level integration test that runs a full generation cycle (Waypoints → Bridge → Python Worker → NPZ Result) to ensure end-to-end determinism.

**Sources**: [test/ardy/verify-sequence-bridge.mjs:1-20](), [tools/ardy/BRIDGE.md:1-15]().

---

## Data Flow: Code Entity Space

The following diagrams map the relationship between test scripts and the architectural components they verify.

### Persistence and Migration Flow
This diagram shows how `verify-scenes.mjs` and `verify-shot-authoring.mjs` validate the data pipeline from storage to runtime.

```mermaid
graph TD
    subgraph "Test Space"
        T1["verify-scenes.mjs"]
        T2["verify-shot-authoring.mjs"]
    end

    subgraph "Code Entity Space (src/)"
        S1["scenes.js: readSceneDocument"]
        S2["scenes.js: repairDocument"]
        S3["shot-authoring.js: loadShotAuthoring"]
        S4["shot-authoring.js: repairKeys"]
    end

    subgraph "Storage Space"
        D1[("cozyclay.scenes.v2")]
        D2[("cozyclay.shot-authoring.v3")]
    end

    T1 --> S1
    S1 --> S2
    S2 --> D1
    T2 --> S3
    S3 --> S4
    S4 --> D2
```
**Sources**: [src/scenes.js:6-10](), [src/shot-authoring.js:9-18](), [test/verify-scenes.mjs:4-22]().

### Timeline Interaction and Camera Logic
This diagram associates timeline UI events with the camera movement functions verified by the integration tests.

```mermaid
graph LR
    subgraph "Natural Language Actions"
        A1["'Click timeline dot'"]
        A2["'Drag shot edge'"]
        A3["'Preview camera'"]
    end

    subgraph "Code Entity Space"
        E1["timeline.jsx: onCameraKeyframeAdd"]
        E2["cuts.js: resizeShot"]
        E3["camera-move.js: cameraMoveAt"]
        E4["timeline-coordinates.js: shotBlockGeometry"]
    end

    subgraph "Verification Scripts"
        V1["verify-timeline-camera.mjs"]
        V2["verify-cuts.mjs"]
    end

    A1 --> E1
    A2 --> E2
    A3 --> E3
    
    V1 -- "Validates" --> E1
    V1 -- "Validates" --> E4
    V2 -- "Validates" --> E2
    V1 -- "Validates" --> E3
```
**Sources**: [test/verify-timeline-camera.mjs:26-37](), [src/ardy/timeline.jsx:2-4](), [src/cuts.js:116-127]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/index.html
- index.html
- package.json
- src/App.jsx
- src/ardy/ik.js
- src/ardy/timeline-coordinates.js
- src/ardy/timeline.jsx
- src/ardy/waypoints.js
- src/camera-block.js
- src/camera-follow.js
- src/camera-rail-schedule.js
- src/controls.jsx
- src/cuts.js
- src/dualview.jsx
- src/generation/client.js
- src/generation/session.js
- src/generation/shot-spec.js
- src/generation/use-generation.js
- src/history.js
- src/object-gizmo.jsx
- src/planview.jsx
- src/poses.js
- src/posestudio.jsx
- src/room.jsx
- src/scene-history.js
- src/scene-objects.js
- src/shot-authoring.js
- src/shot.js
- src/styles.css
- test/ardy/verify-browser-motion.mjs
- test/generation/verify-session.mjs
- test/generation/verify-shot-spec.mjs
- test/ik/verify-ik.mjs
- test/verify-appearance.mjs
- test/verify-camera-follow.mjs
- test/verify-camera-rail-schedule.mjs
- test/verify-cuts.mjs
- test/verify-history.mjs
- test/verify-scene-objects.mjs
- test/verify-shot-authoring.mjs
- test/verify-timeline-camera.mjs
- test/verify-timeline-shots.mjs
- tools/ardy/bridge.mjs
- tools/ardy/run-on-box.sh
- tools/ardy/run-sequence-on-box.sh

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the CozyClay codebase. It serves as a reference for engineers to map conceptual requirements to implementation details.

## Core System Concepts

### ARDY
The motion generation backend developed by NVIDIA. CozyClay communicates with ARDY via a local bridge to generate character motion from text prompts.
*   **Implementation**: The bridge is managed in [tools/ardy/bridge.mjs:1-50]().
*   **Data Flow**: Prompts are sent via `ardyGenerate` [src/App.jsx:7-7]() and results are returned as `.npz` files.

### Dual-Viewport (DualRender)
A rendering pattern where a single WebGL canvas is partitioned into multiple scissored regions to display different cameras (e.g., Shot View vs. Plan View) without the overhead of multiple WebGL contexts.
*   **Implementation**: [src/dualview.jsx:12-24]() defines the layer constants (`PLAN_LAYER`, `SHOT_LAYER`, etc.) used to filter object visibility between views.
*   **Key Function**: `DualRender` [src/dualview.jsx:112-112]() handles the per-frame scissor and layer mask logic.

### Scene Object
 The fundamental unit of the 3D environment. Every primitive, character, or set piece is a `SceneObject`.
*   **Data Structure**: Defined in [src/scene-objects.js:41-50](). Objects contain `x, y, z` coordinates, `rot` (rotation), and `scale`.
*   **Lifecycle**: Created via `createSceneObject` and modified through `updateSceneObject`.

### Shot Authoring
The system for managing timing, camera movements, and cuts on the timeline.
*   **Persistence**: Handled in [src/shot-authoring.js:9-18]() with versioned keys (v1, v2, v3).
*   **Repair Logic**: The `repairShots` function [src/shot-authoring.js:76-108]() ensures data integrity during migration and loading.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **NPZ** | NumPy compressed archive format used for ARDY motion data. | [src/ardy/npz.js:1-10]() |
| **Puck** | A 2D circular handle in the `PlanBoard` used for moving and rotating actors. | [src/planview.jsx:87-144]() |
| **W/E/R** | Industry standard hotkeys for **W**ork (Move), **E**ngage (Rotate), and **R**esize (Scale). | [README.md:107-107]() |
| **IK/FK** | Inverse Kinematics (moving a limb by its tip) and Forward Kinematics (moving joints individually). | [src/ardy/ik.js:91-99]() |
| **Frustum Wedge** | A visual representation of the camera's field of view in the Plan View. | [src/planview.jsx:47-75]() |
| **Scissor** | A WebGL command to restrict rendering to a specific pixel rectangle. | [src/dualview.jsx:8-13]() |

---

## Architecture Diagrams

### Natural Language to Code Entity Mapping: Scene Mutation
This diagram bridges the gap between a user action (e.g., "Moving a box") and the underlying code entities responsible for state, history, and rendering.

```mermaid
graph TD
    UserAction["'User Drags Move Gizmo'"] -- "Triggers" --> Gizmo["ObjectGizmo.jsx"]
    Gizmo -- "Calls" --> History["scene-history.js: createSceneHistoryStore"]
    History -- "Applies Patch" --> SceneState["scenes.js: serializeSceneDocument"]
    SceneState -- "Updates" --> Props["props.jsx: SetProps"]
    Props -- "Renders to" --> Viewport["dualview.jsx: DualRender"]

    subgraph "Logic Space"
        Gizmo
        History
    end

    subgraph "Data Space"
        SceneState
    end

    subgraph "Visual Space"
        Viewport
    end
```
**Sources**: [src/App.jsx:51-65](), [src/object-gizmo.jsx:1-20](), [src/dualview.jsx:112-126]().

### Camera Control & Follow Logic
Maps the conceptual "Camera Follow" system to the specific functions that calculate framing and rail movement.

```mermaid
graph LR
    subgraph "Input Space"
        Timeline["ardy/timeline.jsx"]
        Plan["planview.jsx"]
    end

    subgraph "Calculation Space"
        Follow["camera-follow.js: buildFollowTrack"]
        Rail["camera-follow.js: buildRail"]
        Schedule["camera-rail-schedule.js: resolveRailSchedule"]
    end

    subgraph "Execution Space"
        App["App.jsx: cameraAtFrame"]
        Three["Three.js PerspectiveCamera"]
    end

    Timeline --> Schedule
    Plan --> Rail
    Schedule --> Follow
    Follow --> App
    App --> Three
```
**Sources**: [src/camera-follow.js:28-28](), [src/camera-rail-schedule.js:37-37](), [src/App.jsx:115-125]().

---

## Domain Concepts

### The History Store
CozyClay uses a transaction-based history system. Every mutation is wrapped in a `begin` / `applyIn` / `end` lifecycle to support multi-step coalescing (like a continuous drag).
*   **Implementation**: [src/scene-history.js:1-51]() and [src/history.js:1-30]().
*   **Verification**: Unit tests in [test/verify-history.mjs:1-50]().

### Waypoints & Paths
Characters move along paths defined by temporal waypoints. The `waypoints.js` module handles the interpolation and density of these paths for the ARDY generator.
*   **Key Function**: `alignArdyPath` [src/ardy/waypoints.js:13-13]() transforms scene coordinates to the generator's local space.
*   **Constraints**: `PATH_LIMITS` [src/ardy/waypoints.js:13-13]() defines maximum speeds and clip durations.

### Camera Rail
A spline-based path (Catmull-Rom) that a camera follows during a shot.
*   **Authoring**: Created in the `PlanBoard` [src/planview.jsx:1-10]().
*   **Logic**: The `buildRail` function [src/camera-follow.js:28-28]() simplifies the user's hand-drawn stroke into a smooth path.

---

## UI Components & Layout

### Hierarchy Panel
Displays a tree view of all objects in the scene, allowing for selection and visibility toggling.
*   **Code**: [src/hierarchy-panel.jsx:1-20]().
*   **Focus Mapping**: `RIG_HIERARCHY_FOCUS` [src/App.jsx:160-181]() maps rig bones to inspector labels.

### Timeline Lanes
The timeline is divided into four primary tracks:
1.  **Prompts**: Text instructions for ARDY.
2.  **Full-Body**: Keyframes for IK posing.
3.  **2D Root**: Waypoints for character navigation.
4.  **Shots**: Camera cuts and movement blocks.
*   **Code**: `TRACKS` array in [src/ardy/timeline.jsx:36-41]().

**Sources**:
*   [src/App.jsx:1-212]()
*   [src/dualview.jsx:1-112]()
*   [src/ardy/timeline.jsx:1-78]()
*   [src/shot-authoring.js:1-180]()
*   [src/planview.jsx:1-203]()
*   [README.md:1-144]()