<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 4 Rendering Pipeline · fetched 2026-11-16 -->

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



## Purpose and Scope

The rendering pipeline subsystem (`vectorcraft-render`) is responsible for translating VectorCraft’s pure-data vector document model (`vectorcraft_doc::Document`) into high-fidelity, premultiplied RGBA pixel buffers [crates/render/src/lib.rs:1-8](). The rendering backend is built around `vello_cpu`, utilizing SIMD-accelerated sparse strip rasterization to handle complex vector graphics, appearance stacks, text outlines, and raster effects efficiently [crates/render/src/lib.rs:3-7](). 

This is a parent page providing a high-level architectural overview of how documents become pixels. For implementation details, algorithm specifics, and sub-systems, refer to the child pages:
- [Renderer Internals and Caching](#4.1)
- [Raster Effects, Patterns and Freeform Gradients](#4.2)

---

## Architectural Overview

The rendering process starts with an immutable persistent document tree (`vectorcraft_doc::Document`) and a set of viewing parameters (`vectorcraft_render::RenderOptions`). The renderer applies view transformations to map document coordinates to output pixels, culls objects outside the visible bounds using `painted_bounds`, and evaluates nested appearance stacks (multiple fills and strokes, blend modes, opacity masks, and dash patterns) [crates/render/src/lib.rs:3-43]().

```mermaid
graph TD
    Doc["vectorcraft_doc::Document"] --> Renderer["vectorcraft_render::Renderer"]
    Opts["vectorcraft_render::RenderOptions"] --> Renderer
    Renderer --> Cull["vectorcraft_render::painted_bounds"]
    Cull --> Raster["vello_cpu::Pixmap"]
    Raster --> Output["vectorcraft_render::Rendered"]

    subsch "Natural Language to Code Entity Space"
    style Doc fill:none
    style Renderer fill:none
    style Opts fill:none
    style Cull fill:none
    style Raster fill:none
    style Output fill:none
```
Sources: [crates/render/src/lib.rs:1-43](), [crates/doc/src/lib.rs:1-5]()

---

## Configuration and Sizing Bounds

Views and exports are configured via the `RenderOptions` struct, which controls parameters such as wireframe outlines, pasteboard backgrounds, artboard rendering, template dimming, overprint previews, and edge anti-aliasing modes [crates/render/src/lib.rs:68-100](). 

To prevent memory exhaustion and overflow panics in the CPU rasterizer, the rendering engine enforces strict raster dimension limits (`MAX_RASTER_SIDE` and `MAX_RASTER_PIXELS`) through the `raster_size` validation function [crates/render/src/lib.rs:46-66](). Edges can be rendered using different anti-aliasing strategies defined by the `AntiAlias` enum [crates/render/src/lib.rs:102-145]().

```mermaid
graph TD
    Region["vectorcraft_geom::Rect"] --> Check["vectorcraft_render::raster_size"]
    Check --> MaxSide["vectorcraft_render::MAX_RASTER_SIDE"]
    Check --> MaxPx["vectorcraft_render::MAX_RASTER_PIXELS"]
    Check --> Options["vectorcraft_render::RenderOptions"]
    Options --> AA["vectorcraft_render::AntiAlias"]

    subsch "Options and Sizing Controls"
    style Region fill:none
    style Check fill:none
    style MaxSide fill:none
    style MaxPx fill:none
    style Options fill:none
    style AA fill:none
```
Sources: [crates/render/src/lib.rs:46-145]()

---

## Child Pages

For deeper technical details, algorithms, and specialized rendering subsystems, consult the following child pages:

1. **[Renderer Internals and Caching](#4.1)** — Covers the public renderer API, `RenderOptions` configuration, `vello_cpu` rasterization integration, `PtrMap` caching mechanisms, clipping groups, thumbnail generation, ink separation plates, and performance benchmarks.
2. **[Raster Effects, Patterns and Freeform Gradients](#4.2)** — Covers live raster effects (`render/fx.rs`), pattern tiling engines (`render/pattern.rs`), freeform gradient mesh interpolation (`render/freeform.rs`), soft-proofing, color profiles, and raster encoders.

---

