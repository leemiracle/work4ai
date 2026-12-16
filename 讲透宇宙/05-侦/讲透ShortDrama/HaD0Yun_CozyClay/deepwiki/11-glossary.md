<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 11 Glossary · fetched 2026-11-12 -->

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