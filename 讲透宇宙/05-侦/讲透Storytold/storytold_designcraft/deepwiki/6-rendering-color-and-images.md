<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 6 Rendering, Color and Images · fetched 2026-11-16 -->

# Rendering, Color and Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/item.rs](crates/doc/src/item.rs)
- [crates/engine/src/cmd/transitions.rs](crates/engine/src/cmd/transitions.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/pdfx.rs](crates/pdf/src/pdfx.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/transitions.rs](crates/pdf/src/transitions.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



The rendering, color, and image pipeline in DesignCraft transforms abstract document models, composed text, and external graphic assets into high-fidelity on-screen raster views and prepress-ready print exports. Rendering tasks are partitioned between interactive rasterization using `vello_cpu` [crates/render/src/lib.rs:1-8]() and vector-based publishing via the PDF export subsystem [crates/pdf/src/lib.rs:1-5]().

This parent page provides a high-level overview of the rendering and color architecture. For comprehensive implementation details, see the respective child pages:
- **Raster Renderer**: For `vello_cpu` integration, `RenderOptions`, display quality modes, and separations preview, see [Raster Renderer](#6.1).
- **Color Management**: For swatches, gradients, ICC/CMS pipelines, and ink management, see [Color Management](#6.2).
- **Image and Graphic Import**: For raster decoding, EPS/PSD handling, and PDF bounding boxes, see [Image and Graphic Import](#6.3).

---

## Pipeline Architecture

DesignCraft separates non-printing UI chrome (such as guides, frame edges, and selection handles) from document content rendering. The renderer consumes spreads, placements, and view transforms to produce premultiplied RGBA buffers [crates/render/src/lib.rs:1-8]().

```mermaid
graph TD
    subgraph "Document Model Space"
        Document["Document"] --> Spreads["Spread"]
        Spreads --> Items["Item (Fill, Stroke, Text)"]
    end

    subgraph "Rasterization & Export Pipeline"
        Items --> RenderOpts["RenderOptions (crates/render/src/lib.rs)"]
        RenderOpts --> VelloCPU["vello_cpu Renderer"]
        VelloCPU --> Rendered["Rendered (RGBA Pixels)"]
        
        Items --> PdfOpts["PdfOptions (crates/pdf/src/lib.rs)"]
        PdfOpts --> KrillaWriter["krilla Backend"]
        KrillaWriter --> PdfBytes["PDF Export Output"]
    end

    style Document fill:#f9f,stroke:#333,stroke-width:2px
    style VelloCPU fill:#f9f,stroke:#333,stroke-width:2px
    style KrillaWriter fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [crates/render/src/lib.rs:1-23](), [crates/pdf/src/lib.rs:1-43]()*

---

## 6.1 Raster Renderer

The rasterization engine targets real-time viewport drawing and thumbnail generation. It manages display quality toggles, background overrides, and debugging highlights (such as overset text or missing fonts) using the `RenderOptions` configuration struct [crates/render/src/lib.rs:119-163]().

For deeper information on render passes, blend spaces, separation previews, and test suites, see [Raster Renderer](#6.1).

*Sources: [crates/render/src/lib.rs:119-163]()*

---

## 6.2 Color Management

DesignCraft utilizes a robust color and swatch model supporting spot colors, process colors, tints, and gradients [crates/doc/src/item.rs:13-81](). Fills and strokes reference document swatches rather than raw anonymous values, ensuring consistent color reproduction across screens and print devices.

```mermaid
graph TD
    subgraph "Color & Fill Entities"
        Fill["Fill (crates/doc/src/item.rs)"] --> SwatchRef["Swatch Name String"]
        Fill --> Tint["Tint Multiplier (f32)"]
        Fill --> Gradient["GradientSpec (Angle / Vector)"]
        
        SwatchValue["SwatchValue"] --> ColorType["ColorType (Process / Spot)"]
        SwatchValue --> ColorModel["Color (CMYK / RGB / Gray)"]
    end

    style Fill fill:#f9f,stroke:#333,stroke-width:2px
    style SwatchValue fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [crates/doc/src/item.rs:13-81]()*

For details on ICC profiles, ASE imports, ink managers, and rich black handling, see [Color Management](#6.2).

---

## 6.3 Image and Graphic Import

The graphics pipeline handles ingestion of external raster and vector assets. Placed images maintain bounding box constraints, clipping paths, and color profile translations. PDF and EPS assets are parsed to extract bounding geometries and vector fallback representations.

For details on raster decoding, EPS/PSD parsing, and PDF bounds computation, see [Image and Graphic Import](#6.3).

---

