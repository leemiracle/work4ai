<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 5 Painting and Sculpting · fetched 2026-11-12 -->

# Painting and Sculpting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_paint.hh
- source/blender/blenkernel/BKE_paint_types.hh
- source/blender/blenkernel/intern/paint.cc
- source/blender/editors/sculpt_paint/curves/sculpt_add.cc
- source/blender/editors/sculpt_paint/curves/sculpt_density.cc
- source/blender/editors/sculpt_paint/curves/sculpt_ops.cc
- source/blender/editors/sculpt_paint/grease_pencil/draw_ops.cc
- source/blender/editors/sculpt_paint/mesh/brushes/clay_strips.cc
- source/blender/editors/sculpt_paint/mesh/brushes/draw_vector_displacement.cc
- source/blender/editors/sculpt_paint/mesh/brushes/mask.cc
- source/blender/editors/sculpt_paint/mesh/brushes/plane.cc
- source/blender/editors/sculpt_paint/mesh/brushes/relax.cc
- source/blender/editors/sculpt_paint/mesh/brushes/surface_smooth.cc
- source/blender/editors/sculpt_paint/mesh/mesh_brush_common.hh
- source/blender/editors/sculpt_paint/mesh/mesh_paint.cc
- source/blender/editors/sculpt_paint/mesh/mesh_paint.hh
- source/blender/editors/sculpt_paint/mesh/paint_cursor.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc
- source/blender/editors/sculpt_paint/mesh/paint_vertex.cc
- source/blender/editors/sculpt_paint/mesh/paint_weight.cc
- source/blender/editors/sculpt_paint/mesh/sculpt.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_cloth.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_color.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_paint_color.cc
- source/blender/editors/sculpt_paint/mesh/vw_paint_intern.hh
- source/blender/editors/sculpt_paint/paint_cursor.cc
- source/blender/editors/sculpt_paint/paint_intern.hh
- source/blender/editors/sculpt_paint/paint_sample_color.cc
- source/blender/editors/sculpt_paint/paint_stroke.cc

</details>



The Painting and Sculpting system provides interactive mesh deformation and surface attribute modification capabilities. This encompasses sculpting (geometric deformation), vertex painting (color attributes), weight painting (vertex groups), and texture painting (image-based painting). All modes share common infrastructure for brush management, stroke processing, and paint settings while implementing mode-specific operations.

## System Overview

The system is divided into a shared core for brush/stroke logic and specialized backends for different data types (Mesh, BMesh, Grids). Sculpting uses the `bke::pbvh::Tree` spatial acceleration structure [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:158-160](), while painting modes apply attributes to vertices or image textures.

### Common Architecture

The following diagram illustrates how shared infrastructure relates to mode-specific implementations and the UI.

```mermaid
graph TD
    subgraph "Shared_Infrastructure"
        BrushDNA["Brush (DNA_brush_types.h)"] --> PaintStruct["Paint (BKE_paint.hh)"]
        PaintStruct --> UnifiedPaintSettings["UnifiedPaintSettings"]
        PaintStrokeStruct["PaintStroke (paint_intern.hh)"] --> PaintStruct
    end

    subgraph "Mode_Implementations"
        PaintStrokeStruct --> SculptMode["Sculpt Mode"]
        PaintStrokeStruct --> VertexPaint["Vertex Paint"]
        PaintStrokeStruct --> WeightPaint["Weight Paint"]
        PaintStrokeStruct --> TexturePaint["Texture Paint"]
    end

    subgraph "UI_and_Input"
        WMToolsSystem["WM_toolsystem"] --> BrushDNA
        PaintCursorCC["paint_cursor.cc"] --> PaintStruct
    end
```
Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:64-75](), [source/blender/editors/sculpt_paint/paint_intern.hh:109-130](), [source/blender/blenkernel/intern/paint.cc:154-183]()

## Paint System Architecture

The paint system architecture handles the lifecycle of paint data and the visual feedback provided during an active stroke. Brushes and paint states are coordinated through central data structures and managed across modes like vertex painting, weight painting, and texture painting [source/blender/editors/sculpt_paint/mesh/paint_vertex.cc:162-174]().

*   **Data Structures**: The `Paint` struct and its derivatives store mode-specific settings such as cavity curves, symmetry flags, and active brushes [source/blender/blenkernel/BKE_paint.hh:70]().
*   **Brush Management**: Brushes are `ID` data-blocks managed via `BKE_paint_brush_for_read` and related helpers [source/blender/blenkernel/BKE_paint.hh:177-179]().
*   **Cursor & Overlays**: Rendering of the brush circle, smoothing lines, and stroke indicators is handled via immediate mode graphics and modal handlers [source/blender/editors/sculpt_paint/paint_stroke.cc:59-98]().

For detailed information on data structures, mode management, and texture painting, see [Paint System Architecture](#5.1).

Sources: [source/blender/blenkernel/BKE_paint.hh:70-179](), [source/blender/editors/sculpt_paint/paint_stroke.cc:59-150]()

## Stroke Processing and PBVH

The stroke processing system translates raw input (mouse or tablet events) into geometric or attribute modifications. 

*   **Stroke Modal**: The `PaintStroke` class manages the modal event loop, handling sample collection, pressure sensitivity, and spacing [source/blender/editors/sculpt_paint/paint_intern.hh:197-212]().
*   **PBVH Acceleration**: Sculpting relies on the Paint Bounding Volume Hierarchy (`bke::pbvh::Tree`) to accelerate spatial queries across meshes, BMeshes, and multiresolution grids [source/blender/editors/sculpt_paint/mesh/sculpt.cc:165-174]().
*   **Mesh Modification**: Brush actions compute deformations or attribute changes locally, updating vertex positions, colors, or weights through optimized parallel tasks [source/blender/editors/sculpt_paint/mesh/paint_vertex.cc:175-185]().

### Stroke to Code Mapping

This diagram maps the natural language "Stroke Step" to specific code entities involved in the modification of a mesh.

```mermaid
graph TD
    subgraph "Input_Phase"
        wmEvent["wmEvent"] --> PaintStrokeModal["PaintStroke::modal (paint_intern.hh)"]
        PaintStrokeModal --> PaintStrokeUpdate["PaintStroke::update (paint_stroke.cc)"]
    end

    subgraph "Processing_Phase"
        PaintStrokeUpdate --> GetLocation["PaintStroke::get_location"]
        GetLocation --> StrokeCache["StrokeCache (sculpt_intern.hh)"]
        StrokeCache --> SculptBrushAction["sculpt_brush_action (sculpt.cc)"]
    end

    subgraph "Execution_Phase"
        SculptBrushAction --> PBVHSearchNodes["bke::pbvh::search_nodes"]
        PBVHSearchNodes --> MeshModification["Mesh Modification"]
    end

    PaintStrokeModal:::code
    PaintStrokeUpdate:::code
    StrokeCache:::code
    PBVHSearchNodes:::code
    classDef code font-family:monospace
```
Sources: [source/blender/editors/sculpt_paint/paint_intern.hh:197-212](), [source/blender/editors/sculpt_paint/paint_stroke.cc:234-238](), [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:194-225](), [source/blender/editors/sculpt_paint/mesh/sculpt.cc:162-176]()

For detailed information on stroke handling, spatial structures, and dynamic topology, see [Stroke Processing and PBVH](#5.2).

## Integration and Undo

Painting and sculpting systems integrate closely with Blender's global undo, dependency graph, and tool systems.

*   **Undo System**: Undo operations are handled per-mode. Sculpting utilizes PBVH-based undo nodes, while image and vertex painting manage state backups via dedicated undo steps [source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc:163-166]().
*   **Tool System**: The tool system integrates with `WM_toolsystem` to bind specific brushes to tool definitions and handle runtime activation [source/blender/blenkernel/BKE_paint.hh:190-200]().

Sources: [source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc:163-166](), [source/blender/blenkernel/BKE_paint.hh:190-200]()

---

