<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 5 Timeline and Shot Authoring · fetched 2026-11-12 -->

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

