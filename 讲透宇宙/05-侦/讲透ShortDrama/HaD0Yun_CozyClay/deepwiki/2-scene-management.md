<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 2 Scene Management · fetched 2026-11-12 -->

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

