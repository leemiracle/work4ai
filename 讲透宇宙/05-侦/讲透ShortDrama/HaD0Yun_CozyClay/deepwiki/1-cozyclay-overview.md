<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 1 CozyClay Overview · fetched 2026-11-12 -->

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

