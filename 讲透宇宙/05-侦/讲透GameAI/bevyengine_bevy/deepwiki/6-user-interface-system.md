<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 6 User Interface System · fetched 2026-11-12 -->

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_ui/src/geometry.rs
- crates/bevy_ui/src/layout/convert.rs
- crates/bevy_ui/src/layout/layout_tree.rs
- crates/bevy_ui/src/layout/mod.rs
- crates/bevy_ui/src/lib.rs
- crates/bevy_ui/src/measurement.rs
- crates/bevy_ui/src/picking_backend.rs
- crates/bevy_ui/src/ui_node.rs
- crates/bevy_ui/src/ui_transform.rs
- crates/bevy_ui/src/update.rs
- crates/bevy_ui/src/widget/image.rs
- examples/ui/layout/fixed_node.rs

</details>



## Purpose and Scope

The User Interface System provides layout computation, interaction handling, and rendering integration for 2D UI elements in Bevy. It uses the **Taffy** layout engine to implement CSS Flexbox and Grid layout algorithms, manages user interactions (hover, click), and integrates with the rendering pipeline to draw UI nodes.

As a parent page, this section offers a high-level architectural overview of Bevy's UI system. For deep technical details, refer to the child pages:
- [UI Components and Layout](#6.1) — Document Node, ComputedNode, UiSurface/Taffy, Val, layout computation, clipping.
- [UI Interaction and Focus](#6.2) — Explain hover/press states, hit testing, FocusPolicy, input focus navigation, scroll areas.
- [UI Rendering Pipeline](#6.3) — Document UI extraction, clipping, UiStack z-ordering, gradients, shadows, debug overlay, a11y.
- [UI Widgets and Feathers](#6.4) — Document bevy_ui_widgets primitives and bevy_feathers styled widget library with theming, number inputs.

**Sources:** [crates/bevy_ui/src/lib.rs:8-12]()

---

## Architecture Overview

The UI system operates primarily in the `PreUpdate` schedule for input handling and `PostUpdate` for layout computation [crates/bevy_ui/src/lib.rs:150-191](). The layout subsystem maps Bevy ECS entities to nodes inside the Taffy tree.

### System Data Flow

```mermaid
graph TB
    subgraph "ECS Components (Natural Language Space)"
        Node["Node<br/>Layout properties"]
        ComputedNode["ComputedNode<br/>Computed results"]
        TargetCam["ComputedUiTargetCamera<br/>Camera association"]
    end
    
    subgraph "Core Resources (Code Entity Space)"
        UiStack["UiStack<br/>Z-ordered node list"]
        UiScale["UiScale<br/>Global scale multiplier"]
        UiRoots["UiRoots<br/>Root nodes tracking"]
    end
    
    subgraph "Layout Engine"
        Taffy["TaffyTree<br/>External engine"]
        LayoutContext["LayoutContext<br/>Scale + physical size"]
    end
    
    subgraph "System Execution (PostUpdate)"
        PropagateCamera["propagate_ui_target_cameras"]
        Layout["update_computed_nodes"]
        Stack["ui_stack_system"]
        Clipping["update_clipping_system"]
    end
    
    Node --> Layout
    Layout --> Taffy
    LayoutContext --> Taffy
    
    PropagateCamera --> Layout
    Layout --> ComputedNode
    Layout --> Stack
    Stack --> UiStack
    
    UiStack --> ui_picking["ui_picking (PreUpdate / PickingSystems::Backend)"]
```

**Diagram: UI System Architecture**

**Sources:** [crates/bevy_ui/src/lib.rs:95-191](), [crates/bevy_ui/src/layout/mod.rs:104-170](), [crates/bevy_ui/src/update.rs:19-74](), [crates/bevy_ui/src/stack.rs:24-35]()

---

## Core Components

The UI layout and structure rely on fundamental components that define sizing units, layout styles, and computed geometry.

| Component | Role | Key Fields |
|:---|:---|:---|
| `Node` | Style Definition | `display`, `position_type`, `flex_direction`, `grid_template_columns`, `overflow` [crates/bevy_ui/src/layout/convert.rs:100-164]() |
| `ComputedNode` | Layout Result | `size`, `content_size`, `border`, `padding`, `inverse_scale_factor` [crates/bevy_ui/src/ui_node.rs:36-74]() |

The `Val` enum specifies sizes in logical pixels, percentages, or viewport units like `Vw`, `Vh`, `VMin`, and `VMax` [crates/bevy_ui/src/geometry.rs:32-68]().

For details, see [UI Components and Layout](#6.1).

**Sources:** [crates/bevy_ui/src/ui_node.rs:36-74](), [crates/bevy_ui/src/geometry.rs:32-68](), [crates/bevy_ui/src/layout/convert.rs:100-164]()

---

## Layout System (Taffy Integration)

Bevy maps its ECS hierarchy to a Taffy tree to compute layout positions and constraints.

```mermaid
graph LR
    subgraph "Bevy ECS Space"
        Entity["Entity"]
        NodeComp["Node Component"]
        ContentSize["ContentSize<br/>(NodeMeasure)"]
    end
    
    subgraph "Layout Engine (Code Entity Space)"
        TaffyTree["taffy::Style"]
        TaffyCompute["compute_flexbox_layout / compute_grid_layout"]
    end
    
    Entity --> NodeComp
    NodeComp --> TaffyTree
    ContentSize --> TaffyTree
    
    TaffyTree --> TaffyCompute
```

**Diagram: ECS to Taffy Mapping**

The layout systems synchronize changes from `Node` components into Taffy, trigger layout computation using `LayoutContext`, and update `ComputedNode` dimensions [crates/bevy_ui/src/layout/mod.rs:32-60](), [crates/bevy_ui/src/layout/convert.rs:100-164]().

For details, see [UI Components and Layout](#6.1).

**Sources:** [crates/bevy_ui/src/layout/mod.rs:32-60](), [crates/bevy_ui/src/layout/convert.rs:100-164](), [crates/bevy_ui/src/measurement.rs:97-122]()

---

## Interaction and Focus

User interaction handling is integrated into Bevy's picking backend and input schedules.

-   **Hit Testing**: The `ui_picking` system traverses the `UiStack` back-to-front, performing bounding box and layout hit tests against pointers [crates/bevy_ui/src/picking_backend.rs:101-169]().
-   **Picking Integration**: The `UiPickingPlugin` registers backend systems in `PreUpdate` under `PickingSystems::Backend` [crates/bevy_ui/src/picking_backend.rs:71-81]().

For details, see [UI Interaction and Focus](#6.2).

**Sources:** [crates/bevy_ui/src/picking_backend.rs:71-81](), [crates/bevy_ui/src/picking_backend.rs:101-169]()

---

## Rendering and Clipping

The UI rendering pipeline coordinates drawing order, clipping rectangles, and target camera assignments.

1.  **Z-Ordering**: `ui_stack_system` constructs the `UiStack` resource, organizing nodes back-to-front by hierarchical depth and `ComputedStackIndex` [crates/bevy_ui/src/stack.rs:24-35]().
2.  **Clipping**: `update_clipping_system` handles overflow bounds and calculates clipping regions for scroll containers [crates/bevy_ui/src/lib.rs:80]().
3.  **Camera Target Propagation**: `propagate_ui_target_cameras` assigns target cameras and render target scale factors down the UI tree [crates/bevy_ui/src/update.rs:18-73]().

For details, see [UI Rendering Pipeline](#6.3).

**Sources:** [crates/bevy_ui/src/lib.rs:80](), [crates/bevy_ui/src/update.rs:18-73](), [crates/bevy_ui/src/stack.rs:24-35]()

---

## Widgets and Feathers

Bevy provides primitives and styled widget libraries to build rich interfaces:
-   **ImageNode**: Renders textures with scaling, flipping, and source rectangle cropping [crates/bevy_ui/src/widget/image.rs:14-45]().
-   **Text Integration**: Renders text blocks with glyph measurement callbacks for Taffy layout integration [crates/bevy_ui/src/measurement.rs:106-122]().
-   **Widget Ecosystem**: Primitives and styled component libraries offer ready-to-use controls, layouts, and theming.

For details, see [UI Widgets and Feathers](#6.4).

**Sources:** [crates/bevy_ui/src/widget/image.rs:14-45](), [crates/bevy_ui/src/measurement.rs:106-122]()

---

