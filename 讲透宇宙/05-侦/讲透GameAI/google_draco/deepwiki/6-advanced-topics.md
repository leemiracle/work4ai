<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 6 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/core/constants.h
- src/draco/scene/light.cc
- src/draco/scene/light_test.cc
- src/draco/scene/scene_utils.cc
- src/draco/scene/scene_utils.h

</details>



This document covers advanced technical topics for Draco power users and contributors. It provides high-level explanations of the core algorithms and the scene transcoder used in Draco's compression and decompression pipeline.

## Advanced Topics Overview

The advanced features of Draco allow for sophisticated optimization of 3D data. These are categorized into connectivity compression (EdgeBreaker), attribute optimization (Prediction Schemes), and scene-level processing (Transcoder).

```mermaid
graph TD
    subgraph "Advanced Compression Techniques"
        EB["EdgeBreaker Algorithm"]
        PS["Prediction Schemes"]
    end

    subgraph "Scene & Transcoding"
        TR["Transcoder"]
        SG["Scene Graph"]
    end

    EB -->|Connectivity| Core["Draco Core Library"]
    PS -->|Attributes| Core
    TR -->|Processing| SG
    SG -->|Input/Output| Core
```

Sources:
- [src/draco/scene/scene_utils.h:27-158]()
- [src/draco/scene/light.h:25-41]()

## Prediction Schemes

Prediction schemes are a core part of Draco's attribute compression. They reduce data entropy by predicting attribute values based on previously decoded data and encoding only the difference between the prediction and the actual value. Draco implements several specialized schemes:

*   **Parallelogram Prediction**: Exploits local planarity by using three vertices of a parallelogram to predict the fourth.
*   **Multi-Parallelogram Prediction**: Uses multiple adjacent faces to generate a weighted average prediction.
*   **Texture Coordinate Prediction**: Specialized for UV coordinates, considering geometric positions to predict texture mapping.
*   **Geometric Normal Prediction**: Computes predicted normal vectors based on the configuration of adjacent triangles.

For details, see [Prediction Schemes](#6.1).

## EdgeBreaker Algorithm

The EdgeBreaker algorithm is the primary method for mesh connectivity compression in Draco. It represents mesh traversal using a sequence of symbols (C, S, L, R, E) that describe how triangles are connected.

*   **Traversal Modes**: Supports different mesh types and manifoldness.
*   **Topology Split Events**: Handles complex topologies like holes and handles by recording split points in the traversal.
*   **Valence-based Decoding**: Optimizes the reconstruction of the mesh by tracking vertex connectivity.

For details, see [EdgeBreaker Algorithm](#6.2).

## Transcoder and Scene Graph

The Draco Transcoder is a high-level component designed for processing complex 3D scenes, particularly for glTF conversion. Unlike the core library which focuses on individual meshes, the Transcoder operates on a `draco::Scene` [src/draco/scene/scene_utils.h:22]().

### Scene Management Entities
The `draco::Scene` architecture manages multiple meshes, materials, and their spatial relationships.

```mermaid
classDiagram
    class SceneUtils {
        +ComputeAllInstances(Scene)
        +MeshToScene(Mesh)
        +Cleanup(Scene)
        +SetDracoCompressionOptions()
    }
    class MeshInstance {
        +MeshIndex mesh_index
        +SceneNodeIndex scene_node_index
        +Matrix4d transform
    }
    class Light {
        +Vector3f color
        +float intensity
        +LightType type
    }
    SceneUtils ..> MeshInstance : "Computes"
    SceneUtils ..> Light : "Processes in Scene"
```

### Key Transcoder Features
*   **Instance Management**: `SceneUtils::ComputeAllInstances` [src/draco/scene/scene_utils.cc:36-49]() calculates global transformations for all mesh instances in a scene hierarchy.
*   **Mesh Instantiation**: `SceneUtils::InstantiateMesh` [src/draco/scene/scene_utils.cc:119-120]() allows creating concrete mesh data from instanced definitions.
*   **Scene Optimization**: The `SceneUtils::Cleanup` [src/draco/scene/scene_utils.cc:134-135]() function removes unused meshes, materials, and nodes to reduce file size.
*   **Light Support**: The `draco::Light` [src/draco/scene/light.cc:25-31]() class manages point, spot, and directional lights within the scene graph, supporting intensity and cone angle properties.

For details, see [Transcoder and Scene Graph](#6.3).

Sources:
- [src/draco/scene/scene_utils.h:27-158]()
- [src/draco/scene/scene_utils.cc:36-115]()
- [src/draco/scene/light.h:25-41]()
- [src/draco/scene/light.cc:25-41]()

---

