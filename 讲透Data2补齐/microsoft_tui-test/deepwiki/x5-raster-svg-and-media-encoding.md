<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · extra page Raster, SVG and Media Encoding · fetched 2026-11-22 -->

# Raster, SVG and Media Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/render/font.rs](crates/tui-test/src/render/font.rs)
- [crates/tui-test/src/render/mod.rs](crates/tui-test/src/render/mod.rs)
- [crates/tui-test/src/render/nerd_font.rs](crates/tui-test/src/render/nerd_font.rs)
- [crates/tui-test/src/render/raster.rs](crates/tui-test/src/render/raster.rs)
- [crates/tui-test/src/render/raster/draw.rs](crates/tui-test/src/render/raster/draw.rs)
- [crates/tui-test/src/render/raster/font.rs](crates/tui-test/src/render/raster/font.rs)
- [crates/tui-test/src/render/raster/tests.rs](crates/tui-test/src/render/raster/tests.rs)
- [crates/tui-test/src/render/snapshot_tests.rs](crates/tui-test/src/render/snapshot_tests.rs)
- [crates/tui-test/src/render/svg.rs](crates/tui-test/src/render/svg.rs)
- [crates/tui-test/tests/render-snapshots/nerd-fonts.gif](crates/tui-test/tests/render-snapshots/nerd-fonts.gif)
- [crates/tui-test/tests/render-snapshots/nerd-fonts.png](crates/tui-test/tests/render-snapshots/nerd-fonts.png)
- [crates/tui-test/tests/render-snapshots/pixel-alignment.gif](crates/tui-test/tests/render-snapshots/pixel-alignment.gif)
- [crates/tui-test/tests/render-snapshots/pixel-alignment.png](crates/tui-test/tests/render-snapshots/pixel-alignment.png)

</details>



## Purpose and Scope
This document details the rendering subsystem within `tui-test`, responsible for transforming terminal grid states (`Frame`) into pixel-accurate raster graphics, scalable vector graphics (SVG), and encoded media outputs (PNG/APNG, GIF, and MP4). It covers the rasterization engine (`raster.rs` and `draw.rs`), vector SVG generation (`svg.rs`), the font resolution catalog and caching layer (`font.rs`, `nerd_font.rs`, and `raster/font.rs`), container encoding, and the regression snapshot test suite (`snapshot_tests.rs`).

---

## 1. Vector and Raster Rendering Pipeline
The rendering architecture bridges terminal grid cell states with high-performance vector graphics and raster rendering libraries. 

- **`FrameRenderer` Trait**: The core abstraction defined in `crates/tui-test/src/render/raster.rs` [crates/tui-test/src/render/raster.rs:50-53]() which defines methods to render a `Frame` into an `RgbaFrame` and query pixel dimensions.
- **`GridRenderer`**: Implements `FrameRenderer` to manage bitmap allocations using `tiny_skia::Pixmap` [crates/tui-test/src/render/raster.rs:55-67](). It handles layout calculations, zoom levels, device-pixel ratios, frame scaling, padding, and background color overrides.
- **Drawing Primitives**: The `draw` module (`crates/tui-test/src/render/raster/draw.rs`) houses low-level shape and glyph rendering functions using `tiny_skia` [crates/tui-test/src/render/raster/draw.rs:1-120](). This includes `draw_glyph` for TrueType/OpenType vectors, `fill_rounded_rect`, `stroke_rounded_rect`, `fill_antialiased_rect`, and `fill_circle`.

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        A["Frame"] --> B["GridRenderer::render"]
        B --> C["svg::RenderState"]
        B --> D["FontSystem::resolve"]
        D --> E["raster::font::FontSystem"]
        E --> F["catalog::Catalog"]
        B --> G["draw::draw_glyph"]
        G --> H["tiny_skia::Pixmap"]
        H --> I["RgbaFrame"]
    end
```
*Sources: [crates/tui-test/src/render/raster.rs:50-67](), [crates/tui-test/src/render/raster/draw.rs:1-60](), [crates/tui-test/src/render/raster/font.rs:25-81]()*

### Vector SVG Generation
Vector output is managed by `crates/tui-test/src/render/svg.rs`, which produces crisp, standalone SVG terminal snapshots styled after window managers with macOS-style controls (`DOT_R`, `RED_DOT_R`) [crates/tui-test/src/render/svg.rs:1-26](). 
- **`RenderColors` Trait**: Unifies color palette resolution across `Emulator`, `Profile`, and captured `RenderState` structs [crates/tui-test/src/render/svg.rs:53-131]().
- **Exact Width Enforcement**: Runs of styled cells calculate exact column widths via SVG `textLength` attributes to ensure alignment is independent of runtime font metric discrepancies [crates/tui-test/src/render/svg.rs:1-10]().

---

## 2. Font Resolution and Glyph Management
To maintain deterministic rendering across operating systems without requiring host fonts, `tui-test` bundles JetBrains Mono font variants and a specialized Nerd Font symbol dataset.

- **`Catalog` and Database**: `crates/tui-test/src/render/font.rs` sets up a global `fontdb::Database` initialized with bundled fonts, system fallback fonts, and size-bounded custom font loader rules (`MAX_FONT_FILE_BYTES = 64 MB`) [crates/tui-test/src/render/font.rs:86-144]().
- **`FontSystem`**: Implemented in `crates/tui-test/src/render/raster/font.rs`, it queries the catalog for matching `GlyphKey` items (character, bold, italic flags) and extracts vector outlines using `ttf_parser::Face` and `OutlineBuilder` [crates/tui-test/src/render/raster/font.rs:25-81]().
- **Synthetic Styles and Special Handling**: Handles synthetic bolding/italicization shear transforms and identifies private-use / Powerline separator characters (`nerd_font::is_powerline_separator`) [crates/tui-test/src/render/raster/font.rs:51-72]().

```mermaid
graph TD
    subgraph "Font Resolution Architecture"
        AA["FontFamilies"] --> BB["font::catalog_for"]
        BB --> CC["font::Catalog"]
        CC --> DD["fontdb::Database"]
        DD --> EE["Bundled JetBrains Mono"]
        DD --> FF["Nerd Font Symbols"]
        CC --> GG["FontSystem::load"]
        GG --> HH["ttf_parser::Face"]
        HH --> II["GlyphOutline"]
    end
```
*Sources: [crates/tui-test/src/render/font.rs:86-141](), [crates/tui-test/src/render/raster/font.rs:25-81]()*

---

## 3. Media Encoding Subsystem
When recordings are finalized or exported, frame sequences are processed by the media encoding layer (`crates/tui-test/src/render/encode.rs` / `render/mod.rs`). 

- **Formats**: Supports APNG, GIF, and container formats via configurable frame-rate, duration, and color quantization.
- **Integration**: The encoding function orchestrates the iteration over captured `Frame` collections, invoking the `FrameRenderer` to generate raw RGBA pixel buffers, which are then passed to target encoders.

*Sources: [crates/tui-test/src/render/mod.rs:5-11](), [crates/tui-test/tests/render-snapshots/snapshot_tests.rs:44]*

---

## 4. Render Snapshot Tests and Fixtures
Visual regression testing is implemented in `crates/tui-test/src/render/snapshot_tests.rs`. 

- **Snapshot Suite**: The test `single_frame_gif_and_png_renders_match_snapshots` loops through defined `SnapshotCase` structs (`regular`, `styles`, `nerd-fonts`, `pixel-alignment`) and compares generated APNG/GIF outputs against committed binary fixtures in `crates/tui-test/tests/render-snapshots/` [crates/tui-test/src/render/snapshot_tests.rs:18-86]().
- **Update Mode**: Setting the environment variable `UPDATE_TUI_TEST_RENDER_SNAPSHOTS=1` automatically overwrites expected snapshot fixtures during local test runs (`UPDATE_ENV`) [crates/tui-test/src/render/snapshot_tests.rs:16]().

*Sources: [crates/tui-test/src/render/snapshot_tests.rs:1-50]()*

---

