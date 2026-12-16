<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Display List Recording and Replay · fetched 2026-12-07 -->

# Display List Recording and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibCompositing/Rust/src/display_list/builder.rs](Libraries/LibCompositing/Rust/src/display_list/builder.rs)
- [Libraries/LibCompositing/Rust/src/display_list/chunks.rs](Libraries/LibCompositing/Rust/src/display_list/chunks.rs)
- [Libraries/LibCompositing/Rust/src/display_list/commands.rs](Libraries/LibCompositing/Rust/src/display_list/commands.rs)
- [Libraries/LibCompositing/Rust/src/display_list/effect_clip_plan.rs](Libraries/LibCompositing/Rust/src/display_list/effect_clip_plan.rs)
- [Libraries/LibCompositing/Rust/src/display_list/storage.rs](Libraries/LibCompositing/Rust/src/display_list/storage.rs)
- [Libraries/LibCompositing/Rust/src/display_list/summary.rs](Libraries/LibCompositing/Rust/src/display_list/summary.rs)
- [Libraries/LibCompositing/Rust/src/display_list/validate.rs](Libraries/LibCompositing/Rust/src/display_list/validate.rs)
- [Libraries/LibCompositing/Rust/src/host/replay.rs](Libraries/LibCompositing/Rust/src/host/replay.rs)
- [Libraries/LibCompositing/Rust/src/scrolling/async_scrolling_state.rs](Libraries/LibCompositing/Rust/src/scrolling/async_scrolling_state.rs)
- [Libraries/LibCompositing/Scrolling/AsyncScrollingState.h](Libraries/LibCompositing/Scrolling/AsyncScrollingState.h)
- [Libraries/LibWeb/Painting/HitTestQuery.cpp](Libraries/LibWeb/Painting/HitTestQuery.cpp)
- [Libraries/LibWeb/Rust/src/painting/border_shape.rs](Libraries/LibWeb/Rust/src/painting/border_shape.rs)
- [Libraries/LibWeb/Rust/src/painting/display_list/dump.rs](Libraries/LibWeb/Rust/src/painting/display_list/dump.rs)
- [Libraries/LibWeb/Rust/src/painting/display_list/recorder.rs](Libraries/LibWeb/Rust/src/painting/display_list/recorder.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/walk.rs](Libraries/LibWeb/Rust/src/painting/hit_test/walk.rs)
- [Libraries/LibWeb/Rust/src/painting/ink_overflow.rs](Libraries/LibWeb/Rust/src/painting/ink_overflow.rs)
- [Libraries/LibWeb/Rust/src/painting/layout_tree_dump.rs](Libraries/LibWeb/Rust/src/painting/layout_tree_dump.rs)
- [Libraries/LibWeb/Rust/src/painting/node_painting.rs](Libraries/LibWeb/Rust/src/painting/node_painting.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_order.rs](Libraries/LibWeb/Rust/src/painting/paint_order.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs](Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs)
- [Libraries/LibWeb/Rust/src/painting/record/async_scroll_metadata.rs](Libraries/LibWeb/Rust/src/painting/record/async_scroll_metadata.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/background.rs](Libraries/LibWeb/Rust/src/painting/record/paint/background.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/border_image.rs](Libraries/LibWeb/Rust/src/painting/record/paint/border_image.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/column_rule.rs](Libraries/LibWeb/Rust/src/painting/record/paint/column_rule.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/gradient_resolution.rs](Libraries/LibWeb/Rust/src/painting/record/paint/gradient_resolution.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/inline_box.rs](Libraries/LibWeb/Rust/src/painting/record/paint/inline_box.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/inspector_overlay.rs](Libraries/LibWeb/Rust/src/painting/record/paint/inspector_overlay.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/math.rs](Libraries/LibWeb/Rust/src/painting/record/paint/math.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/mod.rs](Libraries/LibWeb/Rust/src/painting/record/paint/mod.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/overlay.rs](Libraries/LibWeb/Rust/src/painting/record/paint/overlay.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/shadow.rs](Libraries/LibWeb/Rust/src/painting/record/paint/shadow.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/table_backgrounds.rs](Libraries/LibWeb/Rust/src/painting/record/paint/table_backgrounds.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/table_borders.rs](Libraries/LibWeb/Rust/src/painting/record/paint/table_borders.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/text.rs](Libraries/LibWeb/Rust/src/painting/record/paint/text.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/text_decoration.rs](Libraries/LibWeb/Rust/src/painting/record/paint/text_decoration.rs)
- [Libraries/LibWeb/Rust/src/painting/stacking_context/dump.rs](Libraries/LibWeb/Rust/src/painting/stacking_context/dump.rs)
- [Libraries/LibWeb/Rust/src/painting/stacking_context/entries.rs](Libraries/LibWeb/Rust/src/painting/stacking_context/entries.rs)
- [Libraries/LibWeb/Rust/src/painting/stacking_context/verify.rs](Libraries/LibWeb/Rust/src/painting/stacking_context/verify.rs)
- [Libraries/LibWeb/Rust/src/painting/text_fragment.rs](Libraries/LibWeb/Rust/src/painting/text_fragment.rs)
- [Libraries/LibWeb/Rust/src/painting/vector_image_records.rs](Libraries/LibWeb/Rust/src/painting/vector_image_records.rs)
- [Libraries/LibWeb/Rust/src/render_state/clock/selection.rs](Libraries/LibWeb/Rust/src/render_state/clock/selection.rs)
- [Libraries/LibWeb/Rust/src/stage.rs](Libraries/LibWeb/Rust/src/stage.rs)
- [Services/Compositor/DisplayListPlayerSkia.cpp](Services/Compositor/DisplayListPlayerSkia.cpp)
- [Services/Compositor/DisplayListPlayerSkia.h](Services/Compositor/DisplayListPlayerSkia.h)
- [Services/Compositor/DisplayListRasterCache.cpp](Services/Compositor/DisplayListRasterCache.cpp)
- [Services/Compositor/DisplayListRasterCache.h](Services/Compositor/DisplayListRasterCache.h)
- [Services/Compositor/Rust/src/frame_inputs.rs](Services/Compositor/Rust/src/frame_inputs.rs)
- [Services/Compositor/Rust/src/overlays.rs](Services/Compositor/Rust/src/overlays.rs)
- [Tests/LibWeb/Crash/Painting/inline-box-removed-before-scroll-snap-restyle.html](Tests/LibWeb/Crash/Painting/inline-box-removed-before-scroll-snap-restyle.html)
- [Tests/LibWeb/Crash/Painting/transformed-child-moved-by-fraction-of-pixel.html](Tests/LibWeb/Crash/Painting/transformed-child-moved-by-fraction-of-pixel.html)
- [Tests/LibWeb/Ref/expected/border-image-svg-ref.html](Tests/LibWeb/Ref/expected/border-image-svg-ref.html)
- [Tests/LibWeb/Ref/expected/css-gradient-stops-outside-range-ref.html](Tests/LibWeb/Ref/expected/css-gradient-stops-outside-range-ref.html)
- [Tests/LibWeb/Ref/expected/inline-background-image-slice-ref.html](Tests/LibWeb/Ref/expected/inline-background-image-slice-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-combined-shadow-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-combined-shadow-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-shadow-blur-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-shadow-blur-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-shadow-ref.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-borders/border-shape/border-shape-shadow-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-images/reference/100x100-blue.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-images/reference/100x100-blue.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-images/reference/200x200-blue-black-green-red.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-images/reference/200x200-blue-black-green-red.html)
- [Tests/LibWeb/Ref/input/border-image-svg.html](Tests/LibWeb/Ref/input/border-image-svg.html)
- [Tests/LibWeb/Ref/input/css-gradient-stops-outside-range.html](Tests/LibWeb/Ref/input/css-gradient-stops-outside-range.html)
- [Tests/LibWeb/Ref/input/inline-background-image-slice.html](Tests/LibWeb/Ref/input/inline-background-image-slice.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-conic-2.html](Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-conic-2.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-conic.html](Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-conic.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-linear-2.html](Tests/LibWeb/Ref/input/wpt-import/css/css-images/normalization-linear-2.html)
- [Tests/LibWeb/Text/expected/display_list/empty-inline-caret.txt](Tests/LibWeb/Text/expected/display_list/empty-inline-caret.txt)
- [Tests/LibWeb/Text/expected/hit_testing/boxes-hoisted-to-stacking-contexts.txt](Tests/LibWeb/Text/expected/hit_testing/boxes-hoisted-to-stacking-contexts.txt)
- [Tests/LibWeb/Text/input/display_list/empty-inline-caret.html](Tests/LibWeb/Text/input/display_list/empty-inline-caret.html)
- [Tests/LibWeb/Text/input/display_list/will-change-transform-value-update.html](Tests/LibWeb/Text/input/display_list/will-change-transform-value-update.html)
- [Tests/LibWeb/Text/input/hit_testing/boxes-hoisted-to-stacking-contexts.html](Tests/LibWeb/Text/input/hit_testing/boxes-hoisted-to-stacking-contexts.html)
- [Tests/LibWeb/Text/input/visual-context/value-only-update-keeps-tree.html](Tests/LibWeb/Text/input/visual-context/value-only-update-keeps-tree.html)

</details>



## Purpose and Scope

This page describes the display-list path from Rust painting and command construction through validation, storage, diagnostics, and raster replay. The command protocol and tape builder are in `LibCompositing`; `LibWeb` uses painting recorders to produce display-list content; and the Compositor’s `DisplayListPlayerSkia` bridges Rust replay to Skia-backed painting surfaces. [Libraries/LibCompositing/Rust/src/display_list/commands.rs:15-16]()[Libraries/LibCompositing/Rust/src/display_list/builder.rs:15-17]()[Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:17-23]()[Services/Compositor/DisplayListPlayerSkia.h:42-59]()

Sources: [Libraries/LibCompositing/Rust/src/display_list/commands.rs:15-16](), [Libraries/LibCompositing/Rust/src/display_list/builder.rs:15-17](), [Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:17-23](), [Services/Compositor/DisplayListPlayerSkia.h:42-59]()

---

## 1. The LibCompositing Command Set and Rust Data Representation

`DisplayListCommandType` is the byte-sized command discriminator for display-list records. Its variants cover text and geometry drawing, image and video frames, gradients and shadows, paths and filters, composited contexts, compositor-related metadata, and Canvas 2D operations. `from_u8()` accepts values in the enum’s dense range; `name()` supplies a printable name for each command. [Libraries/LibCompositing/Rust/src/display_list/commands.rs:18-83]()[Libraries/LibCompositing/Rust/src/display_list/commands.rs:134-173]()

The enum also classifies commands by how they participate in recording and replay. `is_compositor_metadata()` identifies wheel-hit-test, scrollbar, and related metadata commands. `is_alone_in_its_run()` marks commands such as `DrawCanvas`, `DrawVideoFrame`, `DrawCompositedContext`, `PaintCaret`, and `PaintScrollBar`, whose records may be separated into compositor layers. `is_canvas_2d()` identifies the Canvas 2D command stream; the command definitions state that such commands replay against a canvas’s own surface and are not part of a page display list. [Libraries/LibCompositing/Rust/src/display_list/commands.rs:85-132]()

**Diagram: Command categories and code-level classifications**

```mermaid
graph TD
    A["DisplayListCommandType"] --> B["DrawGlyphRun"]
    A --> C["FillRect"]
    A --> D["StrokePath"]
    A --> E["PaintLinearGradient"]
    A --> F["DrawCanvas"]
    A --> G["DrawVideoFrame"]
    A --> H["DrawCompositedContext"]
    A --> I["CompositorWheelHitTestTarget"]
    A --> J["Canvas2DFillPath"]
    F --> K["is_alone_in_its_run"]
    G --> K
    H --> K
    I --> L["is_compositor_metadata"]
    J --> M["is_canvas_2d"]
```

Sources: [Libraries/LibCompositing/Rust/src/display_list/commands.rs:18-132]()

The command module re-exports the tape layout from `tape`; its comment specifies that Rust alone reads the record and run layout on the tape. Command types are represented with `#[repr(u8)]` and bridged as a byte enum. [Libraries/LibCompositing/Rust/src/display_list/commands.rs:7-16]()[Libraries/LibCompositing/Rust/src/display_list/commands.rs:18-20]()

Sources: [Libraries/LibCompositing/Rust/src/display_list/commands.rs:7-20]()

---

## 2. Rust Recorder and Builder Architecture

The recording-side `CommandPayloadBuilder` prepares a command’s fixed-size struct and its inline variable-length data. `new()` records the payload start offset and command size and debug-asserts that the builder’s current byte size satisfies `COMMAND_ALIGNMENT`. `append_data()` and `append_objects()` add aligned bytes to the payload; `append_objects()` serializes values through `FfiBytes`. The builder exposes spans with offsets and sizes relative to the command payload. [Libraries/LibCompositing/Rust/src/display_list/recorder.rs:15-48]()[Libraries/LibCompositing/Rust/src/display_list/recorder.rs:50-89]()

In `LibWeb`, painting code uses a `PaintRecorder`; for example, background painting resolves inputs and records resolved background layers through that recorder. Paint-order planning represents work as ordered producers and nested paint scopes, separating the planned order from the act of recording commands. [Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:70-79]()[Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:114-171]()[Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs:7-11]()[Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs:128-148]()

**Diagram: Painting and command construction from code entities**

```mermaid
graph LR
    A["LayoutNodeArena"] --> B["PaintRead"]
    B --> C["PaintScope"]
    C --> D["PaintProducer"]
    D --> E["PaintRecorder"]
    E --> F["CommandPayloadBuilder"]
    F --> G["DisplayListBuilder"]
    G --> H["RecordedDisplayList"]
```

Sources: [Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs:7-18](), [Libraries/LibWeb/Rust/src/painting/paint_order_plan.rs:128-148](), [Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:70-79](), [Libraries/LibWeb/Rust/src/painting/display_list/recorder.rs:15-48](), [Libraries/LibCompositing/Rust/src/display_list/builder.rs:7-17]()

`DisplayListBuilder` computes record bounds from a command’s bounding rectangle, an optional inline transform, and inline clips that confine the command. Its `record_bounding_rect()` transforms the bounds when applicable and intersects them with confining clips. The clip representation supports rectangular, rounded-rect, and path clips; clips can intersect or subtract, and a clip can be assigned its own spatial space. [Libraries/LibCompositing/Rust/src/display_list/builder.rs:19-29]()[Libraries/LibCompositing/Rust/src/display_list/builder.rs:31-117]()[Libraries/LibCompositing/Rust/src/display_list/builder.rs:120-172]()

`CommandPayloadBuilder` serializes gradient data into spans as well: `ColorStops::append_to()` stores color and position arrays and records whether the gradient repeats. Paint styles include linear and radial gradients and patterns. [Libraries/LibCompositing/Rust/src/display_list/recorder.rs:91-107]()[Libraries/LibCompositing/Rust/src/display_list/recorder.rs:135-161]()

Sources: [Libraries/LibCompositing/Rust/src/display_list/recorder.rs:15-89](), [Libraries/LibCompositing/Rust/src/display_list/recorder.rs:91-107](), [Libraries/LibCompositing/Rust/src/display_list/recorder.rs:135-161](), [Libraries/LibCompositing/Rust/src/display_list/builder.rs:19-29](), [Libraries/LibCompositing/Rust/src/display_list/builder.rs:31-117](), [Libraries/LibCompositing/Rust/src/display_list/builder.rs:120-172](), [Libraries/LibWeb/Rust/src/painting/record/paint/background.rs:70-79]()

---

## 3. Damage Computation, Validation, and Diagnostics

### Damage Computation

The provided code identifies `bounding_rect_computed_from_payload()` as a way to recover a record’s bounds from its command header and payload. It derives the command’s bounds, inline transform, and confining inline clips, then passes them through the same bounded rectangle computation used during building. This is per-record bounding information; the available excerpts do not show the display-list damage-comparison entry point or its frame-to-frame algorithm. [Libraries/LibCompositing/Rust/src/display_list/builder.rs:125-179]()

Sources: [Libraries/LibCompositing/Rust/src/display_list/builder.rs:125-179]()

### Validation

`validate.rs` documents its role as validating a tape received from another process before it is read. The stated checks ensure well-formed records, valid enum and boolean bytes, and spans contained within their payloads, making later typed reads safe. It also specifies that page tapes and Canvas 2D tapes hold commands of their respective kinds. [Libraries/LibCompositing/Rust/src/display_list/validate.rs:7-10]()

The validation helpers reject boolean bytes greater than one and enum discriminants not listed as valid. Span checks use checked addition to detect overflow and reject spans that extend past the payload. Array spans must contain a whole number of aligned values. [Libraries/LibCompositing/Rust/src/display_list/validate.rs:122-159]()

The storage layer references `validate_tape` and represents records in aligned storage. It can copy records into `AlignedBytes` or share records and runs from a locally made chunk when alignment permits. [Libraries/LibCompositing/Rust/src/display_list/storage.rs:10-23]()[Libraries/LibCompositing/Rust/src/display_list/storage.rs:28-57]()[Libraries/LibCompositing/Rust/src/display_list/storage.rs:99-117]()[Libraries/LibCompositing/Rust/src/display_list/storage.rs:139-165]()

Sources: [Libraries/LibCompositing/Rust/src/display_list/validate.rs:7-10](), [Libraries/LibCompositing/Rust/src/display_list/validate.rs:122-159](), [Libraries/LibCompositing/Rust/src/display_list/storage.rs:10-23](), [Libraries/LibCompositing/Rust/src/display_list/storage.rs:28-57](), [Libraries/LibCompositing/Rust/src/display_list/storage.rs:99-117](), [Libraries/LibCompositing/Rust/src/display_list/storage.rs:139-165]()

### Dump and Debug Tooling

`FfiDisplayListDumpOptions` controls extra display-list dump information: recording owners, glyph text, font details, record IDs, chunk boundaries and sizes, raw visual-context node indices, or JSON Lines output. `FfiPaintingDumpCallbacks` provides callbacks for describing a layout slot, appending text, and describing a font; the Rust wrappers invoke those callbacks synchronously to collect descriptions. [Libraries/LibWeb/Rust/src/painting/display_list/dump.rs:41-98]()

Dump support also builds an ownership map from visual-context node indices to `NodeSlotId` values by walking the `LayoutNodeArena` from the viewport and collecting spatial, clip, and effect handles. [Libraries/LibWeb/Rust/src/painting/display_list/dump.rs:100-142]()

Sources: [Libraries/LibWeb/Rust/src/painting/display_list/dump.rs:41-98](), [Libraries/LibWeb/Rust/src/painting/display_list/dump.rs:100-142]()

---

## 4. Compositor Replay Pipeline (`DisplayListPlayerSkia`)

`DisplayListPlayerSkia` paints commands replayed by Rust into Skia-backed surfaces. The class interface describes it as a Skia painter driven by Rust replay and states that values it receives are already resolved for drawing; it does not itself manage the visual-context tree, scroll offsets, or frames. `begin_painting()` takes a painting surface, drawn fonts, optional image frames, a `DisplayListRasterCache`, optional canvas surfaces, a current-video-frame callback, and an LCD-text option. [Services/Compositor/DisplayListPlayerSkia.h:42-59]()

The C++ `PainterCallbacks::for_player()` constructs an `FfiRasterPainter` table of callbacks. These callbacks route Rust replay operations—such as matrix and clip changes, layers and masks, commands, isolated groups, tile rasters, and vector images—to methods on the `DisplayListPlayerSkia` instance. [Services/Compositor/DisplayListPlayerSkia.cpp:97-127]()

**Diagram: Rust replay callbacks and Skia player entities**

```mermaid
graph LR
    A["Rust replay"] --> B["FfiRasterPainter"]
    B --> C["PainterCallbacks::for_player"]
    C --> D["DisplayListPlayerSkia"]
    D --> E["Gfx::PaintingSurface"]
    D --> F["DisplayListRasterCache"]
    D --> G["DrawnFonts"]
    D --> H["DrawnImageFrames"]
    D --> I["OwnedCanvasSurfaces"]
    D --> J["CurrentVideoFrame"]
```

Sources: [Services/Compositor/DisplayListPlayerSkia.cpp:97-127](), [Services/Compositor/DisplayListPlayerSkia.h:42-59](), [Services/Compositor/DisplayListPlayerSkia.h:64-88]()

### Execution Flow and Raster Caching

The player keeps replay state for active tile and vector-image rasterization, and its callbacks include entry and exit points for tile raster and vector image work. Its surface stack tracks the current drawing surface, including surfaces used for tile or vector-image rasters. [Services/Compositor/DisplayListPlayerSkia.cpp:53-77]()[Services/Compositor/DisplayListPlayerSkia.h:115-144]()

The raster cache contains caches and retained resources for Skia replay. The shown implementation includes generation-based caches for layer image filters, image-frame images that retain the decoded frame alongside the Skia image, video-sink images that retain the drawn frame, repeated tile rasters, bounded vector-image rasters, and text blobs. [Services/Compositor/DisplayListRasterCache.cpp:38-80]()[Services/Compositor/DisplayListRasterCache.cpp:82-109]()[Services/Compositor/DisplayListRasterCache.cpp:111-159]()[Services/Compositor/DisplayListRasterCache.cpp:161-176]()

`DisplayListSummary` provides information about resources referenced by records, including font IDs, image-frame IDs, video sinks, vector images, canvases, and composited contexts. It also records live-content entries such as canvases, video frames, image frames, composited contexts, carets, and scrollbars. The summary code identifies which command types contribute these resource and live-content references. [Libraries/LibCompositing/Rust/src/display_list/summary.rs:7-17]()[Libraries/LibCompositing/Rust/src/display_list/summary.rs:36-86]()[Libraries/LibCompositing/Rust/src/display_list/summary.rs:98-127]()

Sources: [Services/Compositor/DisplayListPlayerSkia.cpp:53-77](), [Services/Compositor/DisplayListPlayerSkia.cpp:97-127](), [Services/Compositor/DisplayListPlayerSkia.h:42-59](), [Services/Compositor/DisplayListPlayerSkia.h:115-144](), [Services/Compositor/DisplayListRasterCache.cpp:38-80](), [Services/Compositor/DisplayListRasterCache.cpp:82-109](), [Services/Compositor/DisplayListRasterCache.cpp:111-159](), [Services/Compositor/DisplayListRasterCache.cpp:161-176](), [Libraries/LibCompositing/Rust/src/display_list/summary.rs:7-17](), [Libraries/LibCompositing/Rust/src/display_list/summary.rs:36-86](), [Libraries/LibCompositing/Rust/src/display_list/summary.rs:98-127]()

---

