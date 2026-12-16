<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 4 Rendering & Export · fetched 2026-11-16 -->

# Rendering & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/pdf/src/draw.rs](crates/pdf/src/draw.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/raster.rs](crates/pdf/src/raster.rs)
- [crates/render/src/backdrop.rs](crates/render/src/backdrop.rs)
- [crates/render/src/draw.rs](crates/render/src/draw.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/shadow.rs](crates/render/src/shadow.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)

</details>



The Rendering & Export subsystem is responsible for translating the document scene graph into visual pixels on screen via CPU-driven rasterization, serializing vector graphics to standard interchange formats (SVG, PDF), and persisting documents into native archive formats (`.figcraft`, `.fig`, and REST JSON). 

All rendering pipelines are engineered to run identically across desktop platforms, web assemblies, and headless test suites by avoiding platform-specific GPU APIs in core layout rendering.

Sources: [crates/render/src/lib.rs:1-5](), [crates/svg/src/lib.rs:1-18](), [crates/pdf/src/lib.rs:1-34]()

---

## Architecture to Code Entity Mapping

The following diagram bridges the high-level rendering and export concepts to their underlying Rust module and function implementations across the workspace.

Title: "Rendering and Export Architecture Mapping"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ViewRender["Interactive Canvas View"]
        PDFExport["PDF Document Generation"]
        SVGExport["Vector SVG Output"]
        FigImport["Figma .fig Parsing"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RenderView["crates/render::render_view\n[crates/render/src/lib.rs:101-114]"]
        ExportPDF["crates/pdf::export_pdf\n[crates/pdf/src/lib.rs:83-86]"]
        SvgModule["crates/svg\n[crates/svg/src/lib.rs:1-22]"]
        FormatMod["crates/format::rest::try_import\n[crates/format/src/rest/mod.rs:109-111]"]
    end

    ViewRender --> RenderView
    PDFExport --> ExportPDF
    SVGExport --> SvgModule
    FigImport --> FormatMod
```
Sources: [crates/render/src/lib.rs:101-114](), [crates/pdf/src/lib.rs:83-86](), [crates/svg/src/lib.rs:1-22](), [crates/format/src/rest/mod.rs:109-111]()

---

## 4.1 Raster Renderer

The raster renderer resides in `crates/render` and utilizes `tiny-skia` to rasterize document trees into premultiplied RGBA pixmaps. It handles draw pipelines, complex paint styles (solid, linear, radial, angular, and image fills), shadows, backdrop blurs, and color management entirely on the CPU. 

The primary entry point for drawing viewport regions is `render_view`, which accepts a `Document`, a page `NodeId`, a `View` descriptor (origin and scale), and rendering `Options` [crates/render/src/lib.rs:31-40, 101-114].

For details, see [Raster Renderer](#4.1).

Sources: [crates/render/src/lib.rs:1-114]()

---

## 4.2 Render Performance: LOD, Bands & Retained Scene

To maintain high frame rates during interactive panning and zooming, the rendering subsystem implements Level-of-Detail (LOD) approximations, parallel horizontal banding via Rayon, and a retained scene cache (`Retained`, `Work`) managed on a dedicated UI worker thread. Banding divides large viewport renders into overlapping horizontal strips to parallelize CPU utilization without introducing visual artifacts at band boundaries.

For details, see [Render Performance: LOD, Bands & Retained Scene](#4.2).

Sources: [crates/render/src/lib.rs:100-158](), [crates/render/src/retained.rs]()

---

## 4.3 SVG & PDF Backends

Vector export pipelines are split across `crates/svg` and `crates/pdf`. The SVG backend produces compliant SVG markup using `SvgOptions`, retaining vector paths where possible while embedding raster fallbacks for complex filters like glass, progressive blur, or noise. The PDF backend uses `krilla` to generate precise page-vector descriptions while embedding true subset fonts for searchable text and handling multi-page layouts and print configurations.

For details, see [SVG & PDF Backends](#4.3).

Sources: [crates/svg/src/lib.rs:38-54](), [crates/pdf/src/lib.rs:44-63]()

---

## File Format & Serialization Flow

Title: "Document Serialization and Interchange Data Flow"
```mermaid
graph TD
    subgraph Inputs["Interchange Inputs"]
        FigFile[".fig Archive File"]
        RestJSON["REST API JSON"]
    end

    subgraph Formats["crates/format Module"]
        KiwiParser["crates/format/src/fig/map.rs\n[crates/format/src/map.rs:30-51]"]
        RestImporter["crates/format/src/rest\n[crates/format/src/rest/mod.rs:133-136]"]
    end

    subgraph Native["Native Storage"]
        NativeArchive["crates/format (.figcraft)\n[docs/file-format-parity.md:23]"]
    end

    subgraph DocumentModel["Engine Core"]
        Doc["figcraft_doc::Document"]
    end

    FigFile --> KiwiParser --> Doc
    RestJSON --> RestImporter --> Doc
    Doc --> NativeArchive
```
Sources: [crates/format/src/fig/map.rs:30-51](), [crates/format/src/rest/mod.rs:133-136](), [docs/file-format-parity.md:20-24]()

---

## 4.4 File Formats: .figcraft, .fig and REST JSON

Document persistence and round-tripping are handled by `crates/format`. The native `.figcraft` format is an uncompressed or zipped archive containing `document.json` and associated media assets, optimized for fast streaming and recovery [docs/file-format-parity.md:23]. Interoperability with Figma ecosystem files is achieved via a best-effort Kiwi binary decoder for `.fig` files [crates/format/src/fig/map.rs:30-51] and standard REST API JSON ingestion [crates/format/src/rest/mod.rs:1-15].

For details, see [File Formats: .figcraft, .fig and REST JSON](#4.4).

Sources: [crates/format/src/fig/map.rs:30-51](), [crates/format/src/rest/mod.rs:1-15](), [docs/file-format-parity.md:20-25]()

---

