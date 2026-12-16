<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 8 Vector Graphics · fetched 2026-11-12 -->

# Vector Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document provides a high-level overview of Krita's vector graphics architecture. Krita utilizes a "flake" system (inherited from Calligra) where vector elements are treated as independent shapes within a coordinate system.

For deep technical implementation details, please refer to the following child pages:
- **[Shape System](#8.1)**: Details on the `KoShape` hierarchy, `KoShapeManager` spatial indexing (R-Tree), and the rendering pipeline.
- **[SVG Text System](#8.2)**: Deep dive into `KoSvgTextShape`, complex text layout (raqm/HarfBuzz), and SVG/CSS property inheritance.

## Architecture Overview

The vector system is built on a flexible shape-based architecture centered around the `KoShape` base class. It separates the representation of data (shapes) from the management of those shapes on a canvas.

### Core Components Diagram
This diagram bridges the high-level concepts to the specific classes found in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Vector Shape"]
        B["Shape Container"]
        C["Spatial Index"]
        D["Text Element"]
    end

    subgraph "Code Entity Space"
        A --- AShape["KoShape"]
        B --- BContainer["KoShapeContainer"]
        C --- CTree["KoRTree<KoShape*>"]
        D --- DText["KoSvgTextShape"]
        
        AShape --> Path["KoPathShape"]
        AShape --> Group["KoShapeGroup"]
        
        Manager["KoShapeManager"] o-- AShape
        Manager o-- CTree
    end
```
Sources: [libs/flake/KoShape.h:91-150](), [libs/flake/KoShapeManager.h:28-87](), [libs/flake/text/KoSvgTextShape.h:41-80]()

## The Shape System

The `KoShape` class is the foundation for all vector elements. It handles transformations (position, scale, rotation), appearance (fills and strokes), and hierarchy.

*   **Geometry**: Shapes manage their own transformations via `QTransform` and provide an `outline()` for hit-testing and rendering [libs/flake/KoShape.h:382-428]().
*   **Management**: The `KoShapeManager` coordinates shapes on the canvas. It uses a `KoRTree` (a spatial index) to perform efficient hit-tests and determine which shapes need repainting [libs/flake/KoShapeManager.cpp:475-584]().
*   **Paths**: `KoPathShape` represents vector paths using `KoPathPoint` and `KoPathSegment`, supporting cubic Bezier curves [libs/flake/KoPathShape.h:41-105]().

For more details on z-order, grouping, and the rendering pipeline, see **[Shape System](#8.1)**.

Sources: [libs/flake/KoShape.cpp:159-206](), [libs/flake/KoShapeManager.cpp:258-318](), [libs/flake/KoPathShape.cpp:60-105]()

## SVG Text System

Krita's text system is fully SVG-compliant, moving away from older ODT-based text to a modern pipeline that supports complex scripts and CSS styling.

*   **Storage**: Text is stored as SVG-compatible XML inside `KoSvgTextShape` [libs/flake/text/KoSvgTextShape.cpp:87-115]().
*   **Layout Engine**: The system uses a multi-stage pipeline:
    1.  **Parsing**: CSS properties are resolved via `KoSvgTextProperties` [libs/flake/text/KoSvgTextProperties.cpp:31-126]().
    2.  **Shaping**: The `raqm` library (integrating HarfBuzz and FreeType) handles glyph shaping and bidirectional text [libs/flake/text/KoSvgTextShape_p_layout.cpp:112-170]().
    3.  **Rendering**: Glyphs are converted to paths or painted directly to the canvas.

For details on text-on-path, text-in-shape, and the `SvgTextTool`, see **[SVG Text System](#8.2)**.

Sources: [libs/flake/text/KoSvgText.h:33-86](), [libs/flake/text/KoSvgTextShape_p_glyphs.cpp:38-50]()

## Interaction and Tools

Vector interaction is handled by specialized tools that manipulate the `KoShape` objects through the `KoShapeManager`.

### Tool Interaction Pipeline
The following diagram illustrates how user input is routed to vector entities.

```mermaid
graph LR
    User["Input Event"] --> Proxy["KoToolProxy"]
    Proxy --> Manager["KoToolManager"]
    Manager --> ActiveTool["KoToolBase (e.g., KoPathTool)"]
    ActiveTool --> Shape["KoShape / KoPathPoint"]
    
    subgraph "Interaction Strategies"
        ActiveTool --> Strategy["KoInteractionStrategy"]
        Strategy --> Move["KoShapeMoveStrategy"]
        Strategy --> PointMove["KoPathPointMoveStrategy"]
    end
```
Sources: [libs/flake/KoToolProxy.h:35-70](), [libs/flake/tools/KoPathTool.h:30-60](), [libs/flake/KoInteractionStrategy.h:30-55]()

### Key Tools
| Tool | Class | Responsibility |
| :--- | :--- | :--- |
| **Shape Selection** | `KoInteractionTool` | Selecting, moving, and transforming shapes. |
| **Path Tool** | `KoPathTool` | Editing individual nodes and Bezier handles. |
| **Text Tool** | `SvgTextTool` | On-canvas text editing and SVG source manipulation. |

Sources: [libs/flake/tools/KoPathTool.cpp:40-100](), [libs/flake/text/KoSvgTextShape.cpp:483-498]()

## Integration with Krita Core

While the vector system (Flake) is largely independent, it integrates with Krita's core in several ways:
1.  **Layers**: Vector shapes reside in `KisVectorLayer` objects, which act as a bridge between the Flake `KoShapeManager` and Krita's `KisImage` projection system.
2.  **Resources**: Shapes can use Krita's global resources (gradients, patterns) for their backgrounds via `KoShapeBackground` [libs/flake/KoShape.h:1050-1100]().
3.  **File I/O**: The `SvgParser` and `SvgWriter` handle the conversion between the in-memory `KoShape` tree and the standard SVG file format [libs/flake/svg/SvgParser.cpp:126-165]().

Sources: [libs/flake/svg/SvgParser.cpp:126-165](), [libs/flake/KoShape.cpp:223-307]()

---

