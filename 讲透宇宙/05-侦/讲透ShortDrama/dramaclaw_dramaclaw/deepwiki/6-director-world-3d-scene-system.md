<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 6 Director World (3D Scene System) · fetched 2026-11-12 -->

# Director World (3D Scene System)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/index.css

</details>



The **Director World** subsystem provides a spatial bridge between 3D environmental captures and the 2D visual production pipeline. It allows creators to build, explore, and "photograph" 3D scenes—primarily reconstructed via **3D Gaussian Splatting (3GS)**—to serve as consistent spatial anchors for story beats.

## System Overview

Director World operates as a specialized layer within the [Freezone (Infinite Canvas)](#4) and the [Production Pipeline](#3). It manages complex spatial assets that combine panoramic imagery, depth data, and point-cloud reconstructions.

### Key Capabilities
*   **3D Scene Reconstruction**: Converting 360° panoramas or image sets into navigable 3GS environments (`.sog` or `.ply` formats) [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:99-108]().
*   **Spatial Consistency**: Using 3D worlds as "Background Anchors" to ensure that multiple camera angles within the same location maintain perfect geometric continuity [frontend/src/features/canvas/nodes/ImageGenNode.tsx:93-98]().
*   **Virtual Cinematography**: Providing a "Director's Camera" interface to pan, tilt, and zoom within a reconstructed scene to capture 2D frames for further AI rendering [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:117-145]().

---

## Data Flow: From 3D Capture to 2D Sketch

The following diagram illustrates how 3D spatial data is processed and eventually fed into the generative pipeline.

**Spatial Asset Pipeline**
```mermaid
graph LR
    subgraph "3D Environment Space"
        Pano["360 Pano Image"] -- "3GS Reconstruction" --> SOG[".sog / .ply (3GS Model)"]
        SOG --> Manifest["DirectorStageManifest"]
    end

    subgraph "Director World Controller"
        Manifest --> Viewer["Pano360ViewerNode / threeDWorld Node"]
        Viewer -- "Camera Capture" --> Frame["2D Background Frame"]
    end

    subgraph "Generative Pipeline"
        Frame -- "snapAsBackgroundAnchor" --> ImageGen["ImageGenNode (Sketch/Render)"]
    end

    Sources["Sources: [frontend/src/features/canvas/domain/assetDrag.ts:86-120](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:74-95]()"]
```

---

## Core Components

### 1. 3D Scene Building and Pano-360
The backend service handles the heavy lifting of spatial reconstruction. It manages the **Stage Manifest**, which tracks voxel palettes, block world structures, and scene overlaps. This allows the system to understand the spatial relationship between different captures.

For details, see [3D Scene Building and Pano-360](#6.1).

### 2. Canvas Integration
In the Freezone, Director World is represented by specific node types:
*   **`threeDWorld`**: A node holding the 3GS model data and environment state [frontend/src/features/canvas/domain/canvasNodes.ts:65]().
*   **`Pano360ViewerNode`**: A specialized viewer for 360° panoramas with grid-capture capabilities [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:3-38]().

These nodes utilize the `DirectorControlBundle` to synchronize camera positions and "linked-drag" behaviors, allowing a 3D environment to move in tandem with its 2D captures.

For details, see [Director World Canvas Integration](#6.2).

---

## Code Entities and Relationships

The system bridges natural language "Scene" concepts with specific technical entities in the codebase.

**Director World Entity Map**
```mermaid
graph TD
    subgraph "Code Entities (frontend/src/...)"
        Node3D["threeDWorld (CanvasNode)"]
        Manifest["DirectorStageManifest (Interface)"]
        Viewer["Viewer (PhotoSphereViewer)"]
        Asset["CanvasAsset (Kind: 'model')"]
    end

    subgraph "System Roles"
        Node3D -- "Hydrates from" --> Manifest
        Node3D -- "Categorized as" --> Asset
        Viewer -- "Renders" --> Node3D
    end

    subgraph "API Operations"
        Capture["captureToGroup"]
        Sync["snapAsBackgroundAnchor"]
    end

    Node3D -- "Triggers" --> Capture
    Capture -- "Feeds into" --> Sync
    
    Sources["Sources: [frontend/src/features/canvas/domain/assetDrag.ts:21-56](), [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]()"]
```

### Key Technical References

| Entity | Role | Location |
| :--- | :--- | :--- |
| `DirectorStageManifest` | Definition of the 3D scene structure and metadata. | [frontend/src/features/viewer-kit/three-d/directorManifest.ts:42-44]() |
| `threeDWorld` | Node type for 3GS environment interaction on the canvas. | [frontend/src/features/canvas/domain/canvasNodes.ts:65]() |
| `recordsToAssetBuckets` | Logic for categorizing `.sog`/`.ply` files into the `model` bucket. | [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]() |
| `spawnAssetNode` | Handles instantiation of 3D nodes from drag-and-drop payloads. | [frontend/src/features/canvas/domain/assetDrag.ts:86-120]() |

---

## Asset Management

Director World assets are tracked via the `CanvasHistoryAssetsModal`. Unlike standard images, `model` assets carry specific properties:
*   **`plyUrl`**: The primary 3GS point cloud file [frontend/src/features/canvas/domain/canvasAssets.ts:39-41]().
*   **`panoUrl`**: The source 360° panorama [frontend/src/features/canvas/domain/canvasAssets.ts:178-186]().
*   **`previewUrl`**: A 2D cover image used for the asset card [frontend/src/features/canvas/domain/canvasAssets.ts:112]().

When a user selects "Use" on a model asset, the system invokes `spawnAssetNode` with a `kind: "model"` payload, which reconstructs the `threeDWorld` node with its full `director_control_bundle` and `mainline_context` [frontend/src/features/canvas/domain/assetDrag.ts:86-119]().

**Sources:**
* [frontend/src/features/canvas/domain/canvasNodes.ts]()
* [frontend/src/features/canvas/domain/assetDrag.ts]()
* [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx]()
* [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx]()

---

