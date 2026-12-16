<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 8 Graphics and Effects · fetched 2026-11-12 -->

# Graphics and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/maths/__tests__/Rectangle.test.ts
- src/scene/graphics/shared/GraphicsContext.ts
- src/scene/graphics/shared/__tests__/GraphicsPath.transform.test.ts
- src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts
- src/scene/graphics/shared/path/GraphicsPath.ts
- src/scene/graphics/shared/path/ShapePath.ts
- src/scene/graphics/shared/path/roundShape.ts

</details>



This page covers the vector graphics system, visual effects, and HTML integration in PixiJS. The graphics system provides programmatic drawing through `GraphicsContext` and `GraphicsPath`. Visual effects are handled via the `FilterSystem` for post-processing and a robust masking system. Additionally, the `DOMContainer` allows for seamless integration of HTML elements into the scene graph.

## System Overview

PixiJS graphics and effects integrate with the rendering pipeline through specialized pipes and systems.

### Graphics and Effects Architecture

```mermaid
flowchart TB
    subgraph VectorGraphics["Vector Graphics (8.1)"]
        GraphicsContext["GraphicsContext"] --> GraphicsPath["GraphicsPath"]
        GraphicsPath --> ShapePath["ShapePath"]
        GraphicsContext --> SVGParser["SVGParser"]
        toFillStyle["toFillStyle"] --> FillTypes["Gradients & Patterns"]
    end
    
    subgraph FilterSystem["Filters (8.2)"] 
        FilterSystem2["FilterSystem"] --> Filter["Filter"]
        Filter --> BlurFilter["BlurFilter"]
        Filter --> BlurFilterPass["BlurFilterPass"]
        FilterSystem2 --> TexturePool["TexturePool"]
    end
    
    subgraph MaskEffects["Masks & HTML (8.3)"]
        MaskSystem["Masking (Stencil/Sprite)"]
        DOMContainer["DOMContainer"] --> DOMPipe["DOMPipe"]
        DOMPipe --> CanvasObserver["CanvasObserver"]
    end
    
    VectorGraphics --> RenderPipeline["Rendering Pipeline"]
    FilterSystem --> RenderPipeline
    MaskEffects --> RenderPipeline
```

Sources:
- [src/scene/graphics/shared/GraphicsContext.ts:35-68]()
- [src/filters/Filter.ts:134-184]()
- [src/dom/DOMContainer.ts:89-103]()
- [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:155-194]()

## Vector Graphics

The vector graphics system provides a Canvas-like API for defining 2D shapes and paths. It uses `GraphicsContext` to record drawing instructions, which are then converted into geometry for the GPU.

- **GraphicsContext**: The primary state machine for drawing. It manages fills, strokes, and a list of drawing instructions. It can be shared between `Graphics` objects to reuse geometry generation. [src/scene/graphics/shared/GraphicsContext.ts:81-158]()
- **GraphicsPath**: Defines the geometry of a path using commands like `moveTo`, `lineTo`, and `arc`. It stores a sequence of `PathInstruction` objects. [src/scene/graphics/shared/path/GraphicsPath.ts:37-82]()
- **ShapePath**: An internal class used by `GraphicsPath` to translate high-level drawing commands into a format suitable for the `GraphicsContext` rendering engine. It handles path starts, ends, and transformations for shapes. [src/scene/graphics/shared/path/ShapePath.ts:37-46]()
- **Fills and Strokes**: Supports solid colors, textures, `FillGradient`, and `FillPattern`. The `toFillStyle` utility handles the conversion of various input types into a standard internal format. [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:155-194]()
- **SVG Parsing**: The `SVGParser` can take SVG strings or elements and translate them into `GraphicsContext` instructions. [src/scene/graphics/shared/svg/SVGParser.ts:37-76]()

For details, see [Vector Graphics](#8.1).

## Filters

Filters are GPU shaders applied to a display object's rendered texture. They enable effects like blurs, color adjustments, and displacement mapping.

- **Filter Class**: The base class for all effects. It requires `GlProgram` for WebGL and `GpuProgram` for WebGPU. [src/filters/Filter.ts:134-150]()
- **Blur System**: The `BlurFilter` manages high-quality Gaussian blurs by coordinating multiple `BlurFilterPass` instances (horizontal and vertical). [src/filters/defaults/blur/BlurFilter.ts:130-172]()
- **Performance**: Filters use a `TexturePool` to manage temporary render targets, reducing allocation overhead. [src/filters/defaults/blur/BlurFilterPass.ts:143-146]()
- **Optimization**: Modern filters support optimized passes (e.g., halving strength per pass) and UBO batching on WebGPU. [src/filters/defaults/blur/BlurFilterPass.ts:168-221]()

For details, see [Filters](#8.2).

## Masks and Effects

This section covers how PixiJS restricts rendering areas and integrates non-canvas content.

- **Masking**: Supports stencil masks (geometry-based), scissor masks (rectangular), and sprite masks (texture-alpha based).
- **DOMContainer**: An experimental feature that allows HTML elements (like `<input>` or `<div>`) to be treated as display objects. [src/dom/DOMContainer.ts:89-125]()
- **DOMPipe**: Synchronizes the DOM element's CSS transform with the PixiJS world transform, ensuring HTML content moves and scales with the scene. [src/dom/DOMPipe.ts:140-148]()
- **CanvasObserver**: Monitors the canvas position and scale to ensure the `DOMPipe` overlays elements accurately. [src/dom/CanvasObserver.ts:3-10]()

For details, see [Masks and Effects](#8.3).

## Code Entity Mapping

The following diagram maps high-level concepts to the specific classes and files that implement them.

```mermaid
flowchart LR
    subgraph ConceptSpace["Natural Language Concepts"]
        VectorDrawing["Vector Drawing"]
        PathDefinition["Path Definition"]
        PathBuilding["Path Building"]
        PostProcessing["Post-Processing"]
        HTMLIntegration["HTML Integration"]
        FillLogic["Fill/Stroke Logic"]
    end

    subgraph CodeSpace["Code Entities"]
        GraphicsContext["GraphicsContext.ts"]
        GraphicsPath["GraphicsPath.ts"]
        ShapePath["ShapePath.ts"]
        Filter["Filter.ts"]
        DOMContainer["DOMContainer.ts"]
        toFillStyle["convertFillInputToFillStyle.ts"]
        BlurFilter["BlurFilter.ts"]
        buildAdaptiveQuadratic["buildAdaptiveQuadratic.ts"]
        roundedShapeArc["roundShape.ts"]
    end

    VectorDrawing -- uses --> GraphicsContext
    GraphicsContext -- defines instructions for --> GraphicsPath
    GraphicsPath -- builds geometry via --> ShapePath
    ShapePath -- uses build commands --> buildAdaptiveQuadratic
    ShapePath -- uses build commands --> roundedShapeArc
    PostProcessing -- base class --> Filter
    PostProcessing -- specific implementation --> BlurFilter
    HTMLIntegration -- integrates --> DOMContainer
    FillLogic -- converts input to style --> toFillStyle
```

Sources:
- [src/scene/graphics/shared/GraphicsContext.ts:1-100]()
- [src/scene/graphics/shared/path/GraphicsPath.ts:1-100]()
- [src/scene/graphics/shared/path/ShapePath.ts:1-100]()
- [src/filters/Filter.ts:1-150]()
- [src/dom/DOMContainer.ts:1-50]()
- [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:1-100]()
- [src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts:1-40]()
- [src/scene/graphics/shared/path/roundShape.ts:1-100]()

### Graphics Implementation Table

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Path Definition** | `GraphicsPath` | `src/scene/graphics/shared/path/GraphicsPath.ts` |
| **Shape Path Builder** | `ShapePath` | `src/scene/graphics/shared/path/ShapePath.ts` |
| **Quadratic Curve Builder** | `buildAdaptiveQuadratic` | `src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts` |
| **Rounded Shape Arc** | `roundedShapeArc` | `src/scene/graphics/shared/path/roundShape.ts` |
| **Blur Effect** | `BlurFilter` | `src/filters/defaults/blur/BlurFilter.ts` |
| **HTML Wrapper** | `DOMContainer` | `src/dom/DOMContainer.ts` |
| **SVG Converter** | `SVGParser` | `src/scene/graphics/shared/svg/SVGParser.ts` |
| **Geometry Builder** | `buildContextBatches` | `src/scene/graphics/shared/utils/buildContextBatches.ts` |

Sources:
- [src/scene/graphics/shared/path/GraphicsPath.ts:37-46]()
- [src/scene/graphics/shared/path/ShapePath.ts:37-46]()
- [src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts:24-30]()
- [src/scene/graphics/shared/path/roundShape.ts:12-16]()
- [src/filters/defaults/blur/BlurFilter.ts:130-132]()
- [src/dom/DOMContainer.ts:89-92]()
- [src/scene/graphics/shared/svg/SVGParser.ts:37-40]()
- [src/scene/graphics/shared/utils/buildContextBatches.ts:44-50]()

---

