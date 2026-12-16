<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Layout Tree Construction and Incremental Updates · fetched 2026-12-07 -->

# Layout Tree Construction and Incremental Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibGfx/Font/FontDatabase.cpp](Libraries/LibGfx/Font/FontDatabase.cpp)
- [Libraries/LibGfx/Font/GlobalFontConfig.cpp](Libraries/LibGfx/Font/GlobalFontConfig.cpp)
- [Libraries/LibGfx/Font/GlobalFontConfig.h](Libraries/LibGfx/Font/GlobalFontConfig.h)
- [Libraries/LibGfx/Font/SystemFontMatcherFontconfig.cpp](Libraries/LibGfx/Font/SystemFontMatcherFontconfig.cpp)
- [Libraries/LibGfx/FontCascadeList.cpp](Libraries/LibGfx/FontCascadeList.cpp)
- [Libraries/LibGfx/FontCascadeList.h](Libraries/LibGfx/FontCascadeList.h)
- [Libraries/LibGfx/Rust/src/font.rs](Libraries/LibGfx/Rust/src/font.rs)
- [Libraries/LibUnicode/CharacterTypes.cpp](Libraries/LibUnicode/CharacterTypes.cpp)
- [Libraries/LibUnicode/CharacterTypes.h](Libraries/LibUnicode/CharacterTypes.h)
- [Libraries/LibWeb/Bindings/Rust/src/canvas_2d/text.rs](Libraries/LibWeb/Bindings/Rust/src/canvas_2d/text.rs)
- [Libraries/LibWeb/Bindings/Rust/src/html/canvas_text.rs](Libraries/LibWeb/Bindings/Rust/src/html/canvas_text.rs)
- [Libraries/LibWeb/CSS/StyleEngineBridge.cpp](Libraries/LibWeb/CSS/StyleEngineBridge.cpp)
- [Libraries/LibWeb/CSS/StyleEngineBridge.h](Libraries/LibWeb/CSS/StyleEngineBridge.h)
- [Libraries/LibWeb/CSS/StyleEngineInput.cpp](Libraries/LibWeb/CSS/StyleEngineInput.cpp)
- [Libraries/LibWeb/CSS/StyleEngineInput.h](Libraries/LibWeb/CSS/StyleEngineInput.h)
- [Libraries/LibWeb/CSS/UpdateStyle.cpp](Libraries/LibWeb/CSS/UpdateStyle.cpp)
- [Libraries/LibWeb/DOM/Element.cpp](Libraries/LibWeb/DOM/Element.cpp)
- [Libraries/LibWeb/DOM/Element.h](Libraries/LibWeb/DOM/Element.h)
- [Libraries/LibWeb/DOM/Node.cpp](Libraries/LibWeb/DOM/Node.cpp)
- [Libraries/LibWeb/DOM/Node.h](Libraries/LibWeb/DOM/Node.h)
- [Libraries/LibWeb/DOM/PseudoElement.cpp](Libraries/LibWeb/DOM/PseudoElement.cpp)
- [Libraries/LibWeb/DOM/PseudoElement.h](Libraries/LibWeb/DOM/PseudoElement.h)
- [Libraries/LibWeb/Editing/ClipboardSerializer.cpp](Libraries/LibWeb/Editing/ClipboardSerializer.cpp)
- [Libraries/LibWeb/Editing/ClipboardSerializer.h](Libraries/LibWeb/Editing/ClipboardSerializer.h)
- [Libraries/LibWeb/Layout/Node.cpp](Libraries/LibWeb/Layout/Node.cpp)
- [Libraries/LibWeb/Layout/Node.h](Libraries/LibWeb/Layout/Node.h)
- [Libraries/LibWeb/Layout/TreeBuilder.cpp](Libraries/LibWeb/Layout/TreeBuilder.cpp)
- [Libraries/LibWeb/Layout/UpdateLayout.cpp](Libraries/LibWeb/Layout/UpdateLayout.cpp)
- [Libraries/LibWeb/Rust/build.rs](Libraries/LibWeb/Rust/build.rs)
- [Libraries/LibWeb/Rust/src/css/cascaded_properties.rs](Libraries/LibWeb/Rust/src/css/cascaded_properties.rs)
- [Libraries/LibWeb/Rust/src/css/custom_properties.rs](Libraries/LibWeb/Rust/src/css/custom_properties.rs)
- [Libraries/LibWeb/Rust/src/css/style/bridge.rs](Libraries/LibWeb/Rust/src/css/style/bridge.rs)
- [Libraries/LibWeb/Rust/src/css/style/computed.rs](Libraries/LibWeb/Rust/src/css/style/computed.rs)
- [Libraries/LibWeb/Rust/src/css/style/custom_property_cascade.rs](Libraries/LibWeb/Rust/src/css/style/custom_property_cascade.rs)
- [Libraries/LibWeb/Rust/src/css/style/engine_calls.rs](Libraries/LibWeb/Rust/src/css/style/engine_calls.rs)
- [Libraries/LibWeb/Rust/src/css/style/flush.rs](Libraries/LibWeb/Rust/src/css/style/flush.rs)
- [Libraries/LibWeb/Rust/src/css/style/inputs.rs](Libraries/LibWeb/Rust/src/css/style/inputs.rs)
- [Libraries/LibWeb/Rust/src/css/style/mod.rs](Libraries/LibWeb/Rust/src/css/style/mod.rs)
- [Libraries/LibWeb/Rust/src/css/style/ordering.rs](Libraries/LibWeb/Rust/src/css/style/ordering.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication.rs](Libraries/LibWeb/Rust/src/css/style/publication.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication/demand.rs](Libraries/LibWeb/Rust/src/css/style/publication/demand.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication/pseudo.rs](Libraries/LibWeb/Rust/src/css/style/publication/pseudo.rs)
- [Libraries/LibWeb/Rust/src/css/style/style_job.rs](Libraries/LibWeb/Rust/src/css/style/style_job.rs)
- [Libraries/LibWeb/Rust/src/css/style/tests.rs](Libraries/LibWeb/Rust/src/css/style/tests.rs)
- [Libraries/LibWeb/Rust/src/css/style/tree.rs](Libraries/LibWeb/Rust/src/css/style/tree.rs)
- [Libraries/LibWeb/Rust/src/gfx_test_stubs.rs](Libraries/LibWeb/Rust/src/gfx_test_stubs.rs)
- [Libraries/LibWeb/Rust/src/layout/abspos_inputs.rs](Libraries/LibWeb/Rust/src/layout/abspos_inputs.rs)
- [Libraries/LibWeb/Rust/src/layout/host_tables.rs](Libraries/LibWeb/Rust/src/layout/host_tables.rs)
- [Libraries/LibWeb/Rust/src/layout/inline_content.rs](Libraries/LibWeb/Rust/src/layout/inline_content.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_changes.rs](Libraries/LibWeb/Rust/src/layout/layout_changes.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs](Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_node_arena/main_thread_entries.rs](Libraries/LibWeb/Rust/src/layout/layout_node_arena/main_thread_entries.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_pass.rs](Libraries/LibWeb/Rust/src/layout/layout_pass.rs)
- [Libraries/LibWeb/Rust/src/layout/mod.rs](Libraries/LibWeb/Rust/src/layout/mod.rs)
- [Libraries/LibWeb/Rust/src/layout/node_data.rs](Libraries/LibWeb/Rust/src/layout/node_data.rs)
- [Libraries/LibWeb/Rust/src/layout/node_facts.rs](Libraries/LibWeb/Rust/src/layout/node_facts.rs)
- [Libraries/LibWeb/Rust/src/layout/partial_relayout.rs](Libraries/LibWeb/Rust/src/layout/partial_relayout.rs)
- [Libraries/LibWeb/Rust/src/layout/query/inline_cursor.rs](Libraries/LibWeb/Rust/src/layout/query/inline_cursor.rs)
- [Libraries/LibWeb/Rust/src/layout/rendered_text.rs](Libraries/LibWeb/Rust/src/layout/rendered_text.rs)
- [Libraries/LibWeb/Rust/src/layout/row_reads.rs](Libraries/LibWeb/Rust/src/layout/row_reads.rs)
- [Libraries/LibWeb/Rust/src/layout/run_state.rs](Libraries/LibWeb/Rust/src/layout/run_state.rs)
- [Libraries/LibWeb/Rust/src/layout/shell_reads.rs](Libraries/LibWeb/Rust/src/layout/shell_reads.rs)
- [Libraries/LibWeb/Rust/src/layout/text_chunker.rs](Libraries/LibWeb/Rust/src/layout/text_chunker.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_builder.rs](Libraries/LibWeb/Rust/src/layout/tree_builder.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_mutation.rs](Libraries/LibWeb/Rust/src/layout/tree_mutation.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_shape.rs](Libraries/LibWeb/Rust/src/layout/tree_shape.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_update_marks.rs](Libraries/LibWeb/Rust/src/layout/tree_update_marks.rs)
- [Libraries/LibWeb/Rust/src/layout/update_layout.rs](Libraries/LibWeb/Rust/src/layout/update_layout.rs)
- [Libraries/LibWeb/Rust/src/layout/update_layout/main_thread_entries.rs](Libraries/LibWeb/Rust/src/layout/update_layout/main_thread_entries.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_changes.rs](Libraries/LibWeb/Rust/src/painting/paint_changes.rs)
- [Libraries/LibWeb/Rust/src/painting/paintable_data.rs](Libraries/LibWeb/Rust/src/painting/paintable_data.rs)
- [Libraries/LibWeb/Rust/src/render_state.rs](Libraries/LibWeb/Rust/src/render_state.rs)
- [Libraries/LibWeb/Rust/src/render_state/document_host.rs](Libraries/LibWeb/Rust/src/render_state/document_host.rs)
- [Libraries/LibWeb/Rust/src/render_state/wait.rs](Libraries/LibWeb/Rust/src/render_state/wait.rs)
- [Libraries/LibWeb/Selection/Selection.cpp](Libraries/LibWeb/Selection/Selection.cpp)
- [Services/Compositor/FontSkia.h](Services/Compositor/FontSkia.h)
- [Tests/LibUnicode/TestUnicodeCharacterTypes.cpp](Tests/LibUnicode/TestUnicodeCharacterTypes.cpp)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-text/word-break/reference/word-break-break-all-ref-031.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-text/word-break/reference/word-break-break-all-ref-031.html)
- [Tests/LibWeb/Ref/expected/wpt-import/css/css-text/word-break/reference/word-break-keep-all-ref-010.html](Tests/LibWeb/Ref/expected/wpt-import/css/css-text/word-break/reference/word-break-keep-all-ref-010.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-024.html](Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-024.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-025.html](Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-025.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-031.html](Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-break-all-031.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-keep-all-010.html](Tests/LibWeb/Ref/input/wpt-import/css/css-text/word-break/word-break-keep-all-010.html)
- [Tests/LibWeb/Screenshot/expected/canvas-text.png](Tests/LibWeb/Screenshot/expected/canvas-text.png)
- [Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-lane-drag-selection-beside-a-task.txt](Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-lane-drag-selection-beside-a-task.txt)
- [Tests/LibWeb/Text/expected/canvas/measureText-em-square.txt](Tests/LibWeb/Text/expected/canvas/measureText-em-square.txt)
- [Tests/LibWeb/Text/expected/canvas/text-non-positive-max-width.txt](Tests/LibWeb/Text/expected/canvas/text-non-positive-max-width.txt)
- [Tests/LibWeb/Text/expected/css/word-break-soft-wrap-opportunities.txt](Tests/LibWeb/Text/expected/css/word-break-soft-wrap-opportunities.txt)
- [Tests/LibWeb/Text/expected/intrinsic-inline-content-sizing.txt](Tests/LibWeb/Text/expected/intrinsic-inline-content-sizing.txt)
- [Tests/LibWeb/Text/expected/latin1-line-break-opportunities.txt](Tests/LibWeb/Text/expected/latin1-line-break-opportunities.txt)
- [Tests/LibWeb/Text/expected/select-all-respects-user-select-none.txt](Tests/LibWeb/Text/expected/select-all-respects-user-select-none.txt)
- [Tests/LibWeb/Text/expected/select-text.txt](Tests/LibWeb/Text/expected/select-text.txt)
- [Tests/LibWeb/Text/expected/selection-drag-below-line-with-side-content.txt](Tests/LibWeb/Text/expected/selection-drag-below-line-with-side-content.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-text/white-space/white-space-intrinsic-size-021.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-text/white-space/white-space-intrinsic-size-021.txt)
- [Tests/LibWeb/Text/input/canvas/measureText-em-square.html](Tests/LibWeb/Text/input/canvas/measureText-em-square.html)
- [Tests/LibWeb/Text/input/canvas/text-non-positive-max-width.html](Tests/LibWeb/Text/input/canvas/text-non-positive-max-width.html)
- [Tests/LibWeb/Text/input/css/word-break-soft-wrap-opportunities.html](Tests/LibWeb/Text/input/css/word-break-soft-wrap-opportunities.html)
- [Tests/LibWeb/Text/input/intrinsic-inline-content-sizing.html](Tests/LibWeb/Text/input/intrinsic-inline-content-sizing.html)
- [Tests/LibWeb/Text/input/latin1-line-break-opportunities.html](Tests/LibWeb/Text/input/latin1-line-break-opportunities.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-text/white-space/white-space-intrinsic-size-021.html](Tests/LibWeb/Text/input/wpt-import/css/css-text/white-space/white-space-intrinsic-size-021.html)

</details>



## Purpose and scope

This page describes how LibWeb turns styled DOM content into layout nodes, handles layout-tree changes incrementally, and publishes render state for later layout and paint work. The layout tree is Rust-owned; C++ remains responsible for DOM identity and lifecycle, while `DocumentHost` connects host-side work to the render-thread state. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:1-30]()[Libraries/LibWeb/Rust/src/render_state.rs:7-13]()[Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-54]()

Sources: [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:1-30](), [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-54]()

---

## 1. TreeBuilder and Anonymous Box Generation

`TreeBuilder` is the Rust layout-tree construction subsystem. It reads style records and layout inputs, and uses `LayoutNodeArena` to represent layout nodes. The builder’s state tracks work needed after the tree walk, including rebuilt subtree roots, child lists that gained boxes, quote-depth changes, and style records pinned for the duration of the build. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:7-30]()[Libraries/LibWeb/Rust/src/layout/tree_builder.rs:33-65]()

A DOM element’s computed `display` does not always directly determine the layout box. `used_display_of_box` adjusts the used display for cases such as `display: contents`, fieldsets, and replaced elements; `node_kind_for_display` maps displays to layout node kinds and returns no node kind for `display: none` or `display: contents`. The builder also imports table-fixup helpers, which are part of its table-related tree planning. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:92-147]()[Libraries/LibWeb/Rust/src/layout/tree_builder.rs:26-30]()

The style engine publishes `PublishedBoxFacts` for elements whose layout box may not exist yet. These facts include `display` and `content_visibility`; a published style record can also be summarized into a `StyleBoxSummary` for tree construction. [Libraries/LibWeb/Rust/src/css/style/inputs.rs:101-107]()[Libraries/LibWeb/Rust/src/css/style/inputs.rs:131-145]()

**From styled DOM inputs to layout nodes**

```mermaid
flowchart LR
    DOM["DOM nodes: C++ host"] -->|"style inputs and identities"| Style["StyleEngine: published records"]
    Style -->|"PublishedBoxFacts / PublishedLayoutRecord"| Builder["TreeBuilder"]
    Builder -->|"NodeSlotId allocations and tree updates"| Arena["LayoutNodeArena"]
    Builder -->|"display and table fixup decisions"| Boxes["Principal and anonymous layout boxes"]
    Boxes --> Arena
```

Sources: [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:7-30](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:92-147](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:101-145](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-30]()

### Anonymous box generation

Layout tree construction sometimes needs box relationships that are not represented directly by the DOM. The builder imports `AnonymousStyleKind`, `AnonymousStyleOverrides`, and table-fixup helpers, and defines display adjustment and node-kind selection functions used by its construction logic. The available source excerpt establishes these mechanisms, but does not show the full anonymous-box creation routines or every formatting-context case. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:17-30]()[Libraries/LibWeb/Rust/src/layout/tree_builder.rs:92-147]()

`TreeBuilderState` also records child lists that gained boxes and the boxes added to each list. That information is retained as build state rather than being inferred later from the DOM. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-57]()

Sources: [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:17-30](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-57](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:92-147]()

---

## 2. Layout Tree Update Marks and Partial Relayout

Layout updates distinguish between repainting an existing box, relaying it out, and rebuilding its layout-tree representation. The style bridge defines `REPAINT_LEVEL`, `RELAYOUT_LEVEL`, and `REBUILD_LEVEL`; its invalidation flags also represent effects such as whitespace-collapse changes and whether descendants need recomputation. [Libraries/LibWeb/Rust/src/css/style/bridge.rs:71-101]()

`RenderState` stores streamed layout-tree update marks separately from the arena’s current marks. When a host job lends marks to the render owner, `with_marks` folds in the marks produced by streamed writes before running the job. `apply_streamed` applies queued arena changes into a separate mark set for a subsequent host job. [Libraries/LibWeb/Rust/src/render_state.rs:39-54]()[Libraries/LibWeb/Rust/src/render_state.rs:94-123]()

Style invalidation determines whether a changed style requires layout work or a tree rebuild. When the render state has not already installed the style change, `apply_element_style_invalidation_after_style_change` can request relayout, mark an element for tree rebuild, or mark it for a whitespace-related layout-tree update. When the render state has already installed the change, the render-state update is expected to perform the layout work. [Libraries/LibWeb/CSS/UpdateStyle.cpp:106-139]()

**From invalidation to a tree or layout update**

```mermaid
flowchart TD
    Change["DOM or style change"] --> Invalidation["Style invalidation"]
    Invalidation --> Level{"Required work"}
    Level -->|"REPAINT_LEVEL"| Paint["Repaint existing box"]
    Level -->|"RELAYOUT_LEVEL"| Relayout["Relayout"]
    Level -->|"REBUILD_LEVEL"| Rebuild["Rebuild layout-tree subtree"]
    Invalidation --> Marks["LayoutTreeUpdateMarks"]
    Marks --> Host["DocumentHost lends marks"]
    Host --> State["RenderState::with_marks"]
    State --> Builder["TreeBuilder / layout update"]
```

Sources: [Libraries/LibWeb/Rust/src/css/style/bridge.rs:71-101](), [Libraries/LibWeb/CSS/UpdateStyle.cpp:106-139](), [Libraries/LibWeb/Rust/src/render_state.rs:94-123](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:108-116]()

### Partial relayout

The builder records which subtree roots it rebuilt and whether a change escaped the rebuild roots. It also records child lists that gained boxes. These build results describe the scope and consequences of tree construction for subsequent layout work. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-57]()

The available source excerpts identify `partial_relayout.rs` as part of the layout implementation, but do not include its implementation. Consequently, the exact containment rules and algorithms for selecting a relayout boundary are not specified here. The visible update flow does establish that style invalidation communicates a relayout or rebuild requirement, and that marks are delivered to the render state for processing. [Libraries/LibWeb/CSS/UpdateStyle.cpp:117-139]()[Libraries/LibWeb/Rust/src/render_state.rs:94-123]()

Sources: [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-57](), [Libraries/LibWeb/CSS/UpdateStyle.cpp:117-139](), [Libraries/LibWeb/Rust/src/render_state.rs:94-123]()

---

## 3. Tree Mutation and Shape Tracking

The layout arena imports `TreeShape`, `ShapeWriter`, `ShapeWrites`, and `Chunk`, tying arena storage to shape-tracking structures. It also imports `HostCalls` and layout-change queue types, showing that tree mutation and queued changes are represented alongside arena state. The available excerpts do not expose the full mutation algorithms or the shape-writing rules. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-13]()[Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:31-35]()

The arena defines `SLOTS_PER_CHUNK` as 256 and imports `PUBLISHED_ROWS_PER_CHUNK` from `tree_shape.rs`. The former is the arena’s slot-chunk constant; the excerpt does not establish that it is the value of `PUBLISHED_ROWS_PER_CHUNK`. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:11-13]()[Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:56-56]()

`NodeSlotId` identifies an arena slot with a generation. Free-list entries encode a slot index and generation; when a free slot is selected for its next row, the generation is advanced. Arena access detects invalid IDs and stale or unused slots. This prevents an ID for a previous occupant from silently referring to a reused slot. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-30]()[Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:58-93]()

**Tree-shape and mutation entities**

```mermaid
flowchart LR
    Builder["TreeBuilder"] -->|"tree edits"| Mutation["HostCalls / layout changes"]
    Mutation -->|"queued changes"| Arena["LayoutNodeArena"]
    Arena -->|"slots identified by"| Slot["NodeSlotId: index + generation"]
    Arena -->|"shape bookkeeping"| Shape["TreeShape / ShapeWriter / ShapeWrites"]
    Shape -->|"chunk-related structure"| Chunk["Chunk / PUBLISHED_ROWS_PER_CHUNK"]
```

Sources: [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:26-30](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-13](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:56-93]()

Sources: [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-13](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:56-93]()

---

## 4. Node Facts/Rows and Copy-On-Write Publication

`LayoutNodeArena` owns the Rust layout-node representation and its associated data. Its imports include `NodeData`, `NodeKind`, `NodeSlotId`, node facts, style references, paint facts, and copy-on-write column and map types. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:12-13]()[Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35]()

The `CowColumn`, `CowVec`, and `ColumnSnapshot` types are used by the arena to represent column-like data and snapshots. The host side retains published row snapshots through reference-counted `Rc<RowSnapshot>` values; the `DocumentHost` comment explains that rows are handed out by reference count so republishing does not free data still read by an outer call. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:12-13]()[Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-53]()[Libraries/LibWeb/Rust/src/render_state/document_host.rs:67-70]()

**Arena data and host-visible snapshots**

```mermaid
flowchart LR
    Arena["LayoutNodeArena"] -->|"NodeData / NodeKind / NodeSlotId"| Facts["Layout node facts"]
    Arena -->|"CowColumn / CowVec"| Columns["Copy-on-write columns"]
    Columns -->|"ColumnSnapshot"| Snapshot["Published snapshot"]
    Snapshot -->|"RowSnapshot reference"| Host["DocumentHost"]
    Host -->|"host reads between jobs"| Reads["Layout and paint reads"]
```

Sources: [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:12-13](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-53](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:67-70]()

The `RenderState` is owned on the render thread. The host does not directly name or access it; it hands work to the render owner and receives results through jobs, queued writes, or a frame. The host separately stores published rows for reads between jobs. [Libraries/LibWeb/Rust/src/render_state.rs:7-13]()[Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70]()

Sources: [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:12-13](), [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70]()

---

## 5. Text Chunking and Rendered Text

Text inputs are published as `PublishedTextSource`. The source contains UTF-16 text data, an optional locale, and a password-input flag; its documentation states that the characters are shared with the document rather than copied. `TextStyleParentFacts` carries information about the text’s flat-tree style parent, including whether that parent uses `display: contents` and whether it collapses whitespace. [Libraries/LibWeb/Rust/src/css/style/inputs.rs:12-21]()[Libraries/LibWeb/Rust/src/css/style/inputs.rs:90-99]()

`TreeBuilder` imports `GraphemeSegmenter` and helpers for reading code points and their code-unit lengths from `text_chunker.rs`. The arena imports the rendered-text types `FfiTextSourceRange`, `PublishedTextSlot`, `RenderedTextBoundary`, `TextContent`, and `TextFragments`. Together these interfaces connect text-source ranges and segmentation to layout and rendered-text storage; the excerpts do not show the full chunking or shaping algorithm. [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:24-25]()[Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-10]()

**Text source to layout text**

```mermaid
flowchart LR
    DOMText["DOM text data"] -->|"PublishedTextSource: UTF-16"| Inputs["Style/layout inputs"]
    Inputs -->|"GraphemeSegmenter and code-point helpers"| Chunker["text_chunker"]
    Chunker -->|"text ranges"| Builder["TreeBuilder"]
    Builder -->|"FfiTextSourceRange / PublishedTextSlot"| Text["RenderedText: TextContent / TextFragments"]
```

Sources: [Libraries/LibWeb/Rust/src/css/style/inputs.rs:12-21](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:90-99](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:24-25](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-10]()

Sources: [Libraries/LibWeb/Rust/src/css/style/inputs.rs:12-21](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:24-25](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:7-10]()

---

## 6. Main-Thread Entry Points and Document Lifecycle

The DOM-side code includes the layout bridge and tree-builder FFI headers, while the style-update path applies invalidation and requests layout or a tree update. For example, a style change can call `render_state_relayout_element_after_style_change`; a rebuild requirement can set a layout-tree rebuild mark, and a whitespace-collapse change can request a layout-tree update. [Libraries/LibWeb/DOM/Element.cpp:143-147]()[Libraries/LibWeb/CSS/UpdateStyle.cpp:117-139]()

`DocumentHost` is the host-side owner of the relationship to a document’s render state. It keeps the host tables, published rows, queued changes, and layout-tree update marks, and lends marks to render-owner jobs. `RenderState` applies the lent marks and returns the resulting marks after the job. [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70]()[Libraries/LibWeb/Rust/src/render_state/document_host.rs:93-116]()[Libraries/LibWeb/Rust/src/render_state.rs:94-112]()

The arena exposes `MainThreadFfiEntry` from its `main_thread_entries` module. The available excerpt establishes this export, but does not show the individual entry points or their call signatures. Similarly, the provided source excerpts do not include the `Document` implementation of update methods or `ForcedReadScope`; those details are not expanded here. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:44-54]()

**Host-to-render update path**

```mermaid
sequenceDiagram
    participant DOM as "C++ DOM / style update"
    participant Host as "DocumentHost"
    participant Owner as "RenderState owner"
    participant Arena as "LayoutNodeArena"
    DOM->>Host: "Queue changes and layout-tree marks"
    Host->>Owner: "Run job with lent marks"
    Owner->>Arena: "Apply changes and process marks"
    Owner-->>Host: "Return updated marks and published rows"
    Host-->>DOM: "Expose host-side reads and update results"
```

Sources: [Libraries/LibWeb/CSS/UpdateStyle.cpp:117-139](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:93-116](), [Libraries/LibWeb/Rust/src/render_state.rs:94-112]()

Sources: [Libraries/LibWeb/DOM/Element.cpp:143-147](), [Libraries/LibWeb/CSS/UpdateStyle.cpp:117-139](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:44-54](), [Libraries/LibWeb/Rust/src/render_state.rs:94-123](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:93-116]()

---

