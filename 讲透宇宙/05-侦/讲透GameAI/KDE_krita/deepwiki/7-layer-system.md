<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 7 Layer System · fetched 2026-11-12 -->

# Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

The Layer System provides the hierarchical node structure that organizes all visual content in a Krita document. This includes paint layers, group layers, masks, and other node types. The system handles node creation, manipulation, reordering, property management, and UI representation in the Layers docker.

This page serves as a high-level entry point for the node architecture and manipulation systems.

*   For details on the class hierarchy and UI synchronization, see **[Node Architecture](#7.1)**.
*   For details on merging, flattening, and batch operations, see **[Layer Operations](#7.2)**.
*   For details on how the layer tree is composited and updated on screen, see **[Image Update and Projection System](#7.3)**.

## Core Architecture

### Node Hierarchy

Krita's layer system is built on a tree structure where `KisNode` is the abstract base class for all elements. Nodes are organized into a tree where `KisLayer` objects can contain `KisMask` objects, and `KisGroupLayer` objects can contain other layers.

```mermaid
graph TB
    KisNode["KisNode<br/>(libs/image/kis_node.h)"]
    KisLayer["KisLayer<br/>(libs/image/kis_layer.h)"]
    KisMask["KisMask<br/>(libs/image/kis_mask.h)"]
    
    KisNode --> KisLayer
    KisNode --> KisMask
    
    KisPaintLayer["KisPaintLayer<br/>(Raster painting)"]
    KisGroupLayer["KisGroupLayer<br/>(Container for children)"]
    KisAdjustmentLayer["KisAdjustmentLayer<br/>(Filter effects)"]
    KisShapeLayer["KisShapeLayer<br/>(Vector graphics)"]
    
    KisLayer --> KisPaintLayer
    KisLayer --> KisGroupLayer
    KisLayer --> KisAdjustmentLayer
    KisLayer --> KisShapeLayer
    
    KisTransparencyMask["KisTransparencyMask"]
    KisFilterMask["KisFilterMask"]
    KisTransformMask["KisTransformMask"]
    
    KisMask --> KisTransparencyMask
    KisMask --> KisFilterMask
    KisMask --> KisTransformMask
```

The `KisImage` object [libs/image/kis_image.h]() owns the root node and coordinates all operations across the tree.

**Sources:** [libs/image/kis_node.h:48-60](), [libs/image/kis_layer.h:38-50](), [libs/image/kis_mask.h:36-45](), [libs/image/kis_paint_layer.h:41-50](), [libs/image/kis_group_layer.h:38-45]()

### Node Dummy System

The UI and node tree are decoupled through a "Dummy" system. Because Krita processes image updates asynchronously in the background, the UI thread cannot safely traverse the `KisNode` tree directly without risking race conditions. Instead, the UI interacts with `KisNodeDummy` objects.

```mermaid
graph LR
    subgraph "Image Thread Space"
        KisImage["KisImage"]
        KisNode["KisNode Tree"]
    end

    subgraph "UI Thread Space"
        KisDummiesFacade["KisDummiesFacadeBase"]
        KisNodeDummy["KisNodeDummy<br/>(Stable Reference)"]
        KisNodeModel["KisNodeModel<br/>(Qt Model)"]
        NodeView["NodeView<br/>(QTreeView)"]
    end
    
    KisImage --> KisDummiesFacade
    KisDummiesFacade --> KisNodeDummy
    KisNodeDummy --> KisNodeModel
    KisNodeModel --> NodeView
```

For more details on how the dummy system maintains synchronization, see **[Node Architecture](#7.1)**.

**Sources:** [libs/ui/kis_node_dummies_graph.h:35-50](), [libs/ui/kis_dummies_facade_base.h:30-45]()

## Node Management

### Coordination Classes

Node management is split between logic for the image tree and logic for UI interaction:

| Component | File | Responsibility |
|-----------|------|----------------|
| `KisNodeManager` | [libs/ui/kis_node_manager.h]() | Coordinates selection, node creation, and UI actions. |
| `KisLayerManager` | [libs/ui/kis_layer_manager.h]() | Specifically handles layer-level operations like adding paint/group layers. |
| `KisNodeModel` | [libs/ui/kis_node_model.h]() | The Qt model that provides data to the Layers docker. |

**Sources:** [libs/ui/kis_node_manager.cpp:192-250](), [libs/ui/kis_layer_manager.cc:105-130]()

## Layer Operations

### Manipulation and Utilities

Complexity in the layer system arises when performing operations that affect multiple nodes or frames (animation). `KisLayerUtils` provides the static logic for these high-level transformations.

*   **Merging:** Combines multiple layers while preserving blending and transparency.
*   **Flattening:** Reduces a group or the entire image to a single paint layer.
*   **Batch Moves:** `KisNodeJugglerCompressed` handles complex drag-and-drop operations where multiple nodes are moved simultaneously.

For details on these algorithms and the command pattern used for undo/redo, see **[Layer Operations](#7.2)**.

**Sources:** [libs/image/kis_layer_utils.h:45-150](), [libs/ui/kis_node_juggler_compressed.h:35-60]()

## Rendering and Updates

The visual representation of the layer stack (the "Projection") is computed asynchronously. Each node has a `KisProjectionLeaf` that determines how it contributes to the final image.

```mermaid
graph TD
    KisImageUpdate["KisImage::refreshGraphAsync()"]
    Scheduler["KisUpdateScheduler"]
    UpdaterContext["KisUpdaterContext"]
    Job["KisLayerUpdateJob"]
    
    KisImageUpdate --> Scheduler
    Scheduler --> UpdaterContext
    UpdaterContext --> Job
    Job --> Leaf["KisProjectionLeaf"]
```

The system uses a tiled data manager to handle massive images by breaking them into 64x64 pixel tiles, allowing for multi-threaded updates and memory swapping.

For details on the projection pipeline and the scheduler, see **[Image Update and Projection System](#7.3)**.

**Sources:** [libs/image/kis_projection_leaf.h:38-60](), [libs/image/kis_update_scheduler.h:45-80]()

## UI Representation

The Layers docker is the primary interface for the layer system. It utilizes a `NodeView` (derived from `QTreeView`) and a custom `NodeDelegate` to render thumbnails, visibility toggles, and lock icons.

| UI Component | Purpose |
|--------------|---------|
| `NodeView` | Handles drag-and-drop and selection logic. |
| `NodeDelegate` | Custom painting for layer rows, including thumbnails and progress bars. |
| `KisNodeFilterProxyModel` | Allows searching for layers by name or filtering by color label. |

**Sources:** [plugins/dockers/layerdocker/NodeView.cpp:70-100](), [plugins/dockers/layerdocker/NodeDelegate.cpp:115-150](), [libs/ui/kis_node_filter_proxy_model.h:35-55]()

---

