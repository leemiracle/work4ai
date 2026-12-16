<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Visual Contexts, Hit Testing and Scrolling · fetched 2026-12-07 -->

# Visual Contexts, Hit Testing and Scrolling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibCompositing/DisplayList/DisplayListCommand.h](Libraries/LibCompositing/DisplayList/DisplayListCommand.h)
- [Libraries/LibCompositing/Rust/build.rs](Libraries/LibCompositing/Rust/build.rs)
- [Libraries/LibCompositing/Rust/src/display_list/mod.rs](Libraries/LibCompositing/Rust/src/display_list/mod.rs)
- [Libraries/LibCompositing/Rust/src/display_list/replay.rs](Libraries/LibCompositing/Rust/src/display_list/replay.rs)
- [Libraries/LibCompositing/Rust/src/ffi.rs](Libraries/LibCompositing/Rust/src/ffi.rs)
- [Libraries/LibCompositing/Rust/src/visual_context/mod.rs](Libraries/LibCompositing/Rust/src/visual_context/mod.rs)
- [Libraries/LibCompositing/Rust/src/visual_context/queries.rs](Libraries/LibCompositing/Rust/src/visual_context/queries.rs)
- [Libraries/LibCompositing/Rust/src/visual_context/serialize.rs](Libraries/LibCompositing/Rust/src/visual_context/serialize.rs)
- [Libraries/LibWeb/DOM/CommitMessages.cpp](Libraries/LibWeb/DOM/CommitMessages.cpp)
- [Libraries/LibWeb/DOM/CommitMessages.h](Libraries/LibWeb/DOM/CommitMessages.h)
- [Libraries/LibWeb/Layout/TextNode.cpp](Libraries/LibWeb/Layout/TextNode.cpp)
- [Libraries/LibWeb/Layout/TextNode.h](Libraries/LibWeb/Layout/TextNode.h)
- [Libraries/LibWeb/Painting/BoxViews.cpp](Libraries/LibWeb/Painting/BoxViews.cpp)
- [Libraries/LibWeb/Painting/BoxViews.h](Libraries/LibWeb/Painting/BoxViews.h)
- [Libraries/LibWeb/Painting/DocumentPaintState.cpp](Libraries/LibWeb/Painting/DocumentPaintState.cpp)
- [Libraries/LibWeb/Painting/DocumentPaintState.h](Libraries/LibWeb/Painting/DocumentPaintState.h)
- [Libraries/LibWeb/Painting/PaintingRustBridge.cpp](Libraries/LibWeb/Painting/PaintingRustBridge.cpp)
- [Libraries/LibWeb/Painting/PaintingRustBridge.h](Libraries/LibWeb/Painting/PaintingRustBridge.h)
- [Libraries/LibWeb/Rust/src/css/transform_functions.rs](Libraries/LibWeb/Rust/src/css/transform_functions.rs)
- [Libraries/LibWeb/Rust/src/layout/commit.rs](Libraries/LibWeb/Rust/src/layout/commit.rs)
- [Libraries/LibWeb/Rust/src/layout/script_entries.rs](Libraries/LibWeb/Rust/src/layout/script_entries.rs)
- [Libraries/LibWeb/Rust/src/layout/text_queries.rs](Libraries/LibWeb/Rust/src/layout/text_queries.rs)
- [Libraries/LibWeb/Rust/src/layout/used_transform.rs](Libraries/LibWeb/Rust/src/layout/used_transform.rs)
- [Libraries/LibWeb/Rust/src/painting/ffi.rs](Libraries/LibWeb/Rust/src/painting/ffi.rs)
- [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs](Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/caret.rs](Libraries/LibWeb/Rust/src/painting/hit_test/caret.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/mod.rs](Libraries/LibWeb/Rust/src/painting/hit_test/mod.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/query.rs](Libraries/LibWeb/Rust/src/painting/hit_test/query.rs)
- [Libraries/LibWeb/Rust/src/painting/hit_test/resolve.rs](Libraries/LibWeb/Rust/src/painting/hit_test/resolve.rs)
- [Libraries/LibWeb/Rust/src/painting/host/hit_test.rs](Libraries/LibWeb/Rust/src/painting/host/hit_test.rs)
- [Libraries/LibWeb/Rust/src/painting/host/paint.rs](Libraries/LibWeb/Rust/src/painting/host/paint.rs)
- [Libraries/LibWeb/Rust/src/painting/host/visual_context.rs](Libraries/LibWeb/Rust/src/painting/host/visual_context.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_passes.rs](Libraries/LibWeb/Rust/src/painting/paint_passes.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_read.rs](Libraries/LibWeb/Rust/src/painting/paint_read.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_state.rs](Libraries/LibWeb/Rust/src/painting/paint_state.rs)
- [Libraries/LibWeb/Rust/src/painting/paintable_rows.rs](Libraries/LibWeb/Rust/src/painting/paintable_rows.rs)
- [Libraries/LibWeb/Rust/src/painting/published_frame.rs](Libraries/LibWeb/Rust/src/painting/published_frame.rs)
- [Libraries/LibWeb/Rust/src/painting/record/assemble.rs](Libraries/LibWeb/Rust/src/painting/record/assemble.rs)
- [Libraries/LibWeb/Rust/src/painting/record/hit_test_items.rs](Libraries/LibWeb/Rust/src/painting/record/hit_test_items.rs)
- [Libraries/LibWeb/Rust/src/painting/record/inputs.rs](Libraries/LibWeb/Rust/src/painting/record/inputs.rs)
- [Libraries/LibWeb/Rust/src/painting/record/mod.rs](Libraries/LibWeb/Rust/src/painting/record/mod.rs)
- [Libraries/LibWeb/Rust/src/painting/record/order_tree.rs](Libraries/LibWeb/Rust/src/painting/record/order_tree.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/outline.rs](Libraries/LibWeb/Rust/src/painting/record/paint/outline.rs)
- [Libraries/LibWeb/Rust/src/painting/record/producers.rs](Libraries/LibWeb/Rust/src/painting/record/producers.rs)
- [Libraries/LibWeb/Rust/src/painting/record/publish.rs](Libraries/LibWeb/Rust/src/painting/record/publish.rs)
- [Libraries/LibWeb/Rust/src/painting/record/recorder_state.rs](Libraries/LibWeb/Rust/src/painting/record/recorder_state.rs)
- [Libraries/LibWeb/Rust/src/painting/record/scratch.rs](Libraries/LibWeb/Rust/src/painting/record/scratch.rs)
- [Libraries/LibWeb/Rust/src/painting/record/traversal.rs](Libraries/LibWeb/Rust/src/painting/record/traversal.rs)
- [Libraries/LibWeb/Rust/src/painting/recording_slot.rs](Libraries/LibWeb/Rust/src/painting/recording_slot.rs)
- [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs](Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs)
- [Libraries/LibWeb/Rust/src/painting/selection.rs](Libraries/LibWeb/Rust/src/painting/selection.rs)
- [Libraries/LibWeb/Rust/src/painting/style_queries.rs](Libraries/LibWeb/Rust/src/painting/style_queries.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_animation_builder.rs](Libraries/LibWeb/Rust/src/painting/visual_animation_builder.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/box_build.rs](Libraries/LibWeb/Rust/src/painting/visual_context/box_build.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/build.rs](Libraries/LibWeb/Rust/src/painting/visual_context/build.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/dirty.rs](Libraries/LibWeb/Rust/src/painting/visual_context/dirty.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/dump.rs](Libraries/LibWeb/Rust/src/painting/visual_context/dump.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/incremental.rs](Libraries/LibWeb/Rust/src/painting/visual_context/incremental.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/node_values.rs](Libraries/LibWeb/Rust/src/painting/visual_context/node_values.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/offset_transform.rs](Libraries/LibWeb/Rust/src/painting/visual_context/offset_transform.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/records.rs](Libraries/LibWeb/Rust/src/painting/visual_context/records.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/refresh.rs](Libraries/LibWeb/Rust/src/painting/visual_context/refresh.rs)
- [Libraries/LibWeb/Rust/src/painting/visual_context/shape.rs](Libraries/LibWeb/Rust/src/painting/visual_context/shape.rs)
- [Libraries/LibWeb/Rust/src/render_state/owner.rs](Libraries/LibWeb/Rust/src/render_state/owner.rs)
- [Libraries/LibWeb/Rust/src/stage_thread.rs](Libraries/LibWeb/Rust/src/stage_thread.rs)
- [Libraries/LibWeb/SVG/SVGGraphicsElement.cpp](Libraries/LibWeb/SVG/SVGGraphicsElement.cpp)
- [Libraries/LibWeb/SVG/SVGGraphicsElement.h](Libraries/LibWeb/SVG/SVGGraphicsElement.h)
- [Meta/Linters/check_rust_process_wide_state.py](Meta/Linters/check_rust_process_wide_state.py)
- [Tests/LibWeb/Text/expected/caret-position-in-inline-block-padding.txt](Tests/LibWeb/Text/expected/caret-position-in-inline-block-padding.txt)
- [Tests/LibWeb/Text/expected/css/oversized-sticky-end-inset.txt](Tests/LibWeb/Text/expected/css/oversized-sticky-end-inset.txt)
- [Tests/LibWeb/Text/expected/css/size-container-growing-with-its-units-settles.txt](Tests/LibWeb/Text/expected/css/size-container-growing-with-its-units-settles.txt)
- [Tests/LibWeb/Text/input/caret-position-in-inline-block-padding.html](Tests/LibWeb/Text/input/caret-position-in-inline-block-padding.html)
- [Tests/LibWeb/Text/input/css/oversized-sticky-end-inset.html](Tests/LibWeb/Text/input/css/oversized-sticky-end-inset.html)
- [Tests/LibWeb/Text/input/css/size-container-growing-with-its-units-settles.html](Tests/LibWeb/Text/input/css/size-container-growing-with-its-units-settles.html)
- [Tests/LibWeb/Text/input/display_list/window-focus-change-records-caret.html](Tests/LibWeb/Text/input/display_list/window-focus-change-records-caret.html)
- [Tests/LibWeb/Text/input/display_list/window-focus-change-records-focus-dependent-output.html](Tests/LibWeb/Text/input/display_list/window-focus-change-records-focus-dependent-output.html)

</details>



This page covers how LibWeb prepares visual contexts and scroll-related paint state, exposes committed paint data through its Rust/C++ boundary, and shares recorded scrolling state with the compositor. The available source excerpts establish these interfaces and data flows, but do not show the implementations of hit-test display-list construction, caret resolution, `AutoScrollHandler`, or the complete scroll-chaining path.

Sources: [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:7-23](), [Libraries/LibWeb/Rust/src/painting/ffi.rs:32-42](), [Libraries/LibCompositing/Rust/src/ffi.rs:7-16]()

---

## 1. Accumulated Visual Context Tree and Incremental Updates

Painting preparation keeps a `VisualContextTree` in the render state. A paint pass can update dirty boxes or rebuild visual contexts, and its outcome reports whether display-list recording is required, whether the visual context tree needs updating, and whether visual-context values may have changed. The pass machinery distinguishes passes that rewrite rows, preserve prepared paint state, or make that preparation stale. [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:30-68]()

A visual-context update can be incremental. During clock-tick preparation, the code settles scrollable overflow, checks whether SVG paint resources or the root background require host work, and declines the fast path when every box must be rebuilt. If the tree can be reused, the result carries the existing tree; a restructured tree can carry compositor animations over to nodes representing the same boxes. [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:90-143]()

Paintable rows hold visual-context node handles and records, while dirty tracking identifies boxes whose visual contexts need updates. When a paintable is cleared, the layout arena clears its fragment link and may reset its row; clearing can also invalidate committed ancestor geometry. [Libraries/LibWeb/Rust/src/painting/paintable_rows.rs:7-20](), [Libraries/LibWeb/Rust/src/painting/ffi.rs:44-70]()

### Visual-context update flow

**Diagram: paint preparation and visual-context update**

```mermaid
flowchart TD
    Host["DocumentHost"] --> Pass["paint_passes::run"]
    Pass --> Overflow["settle_scrollable_overflow"]
    Overflow --> Gate{"Host work needed?"}
    Gate -->|"SVG resources or root background changed"| HostPath["VisualContextsNeedHost"]
    Gate -->|"No host work"| Dirty["VisualContextState dirty boxes"]
    Dirty --> Update["update_visual_context_tree"]
    Update --> Outcome["VisualContextUpdateOutcome"]
    Outcome --> Tree["VisualContextTree"]
    Tree --> Record["Display-list recording required"]
```

Sources: [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:7-23](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:61-68](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:90-143]()

The Rust/C++ boundary exposes a main-thread entry point for the main visual-context tree and callbacks for paint preparation and geometry. `read_arena` answers queries from the document’s render state, spending the requested wait, while the FFI paint-preparation host is registered on the `DocumentHost`. [Libraries/LibWeb/Rust/src/painting/ffi.rs:26-42](), [Libraries/LibWeb/Rust/src/painting/ffi.rs:153-177]()

**Diagram: names in the visual-context path and their code entities**

```mermaid
flowchart LR
    Document["DocumentHost"] --> Preparation["FfiPaintPreparationHostCallbacks"]
    Preparation --> Passes["painting::paint_passes"]
    Passes --> Incremental["update_visual_context_tree"]
    Incremental --> State["VisualContextState"]
    State --> Tree["VisualContextTree"]
    Tree --> Tick["ClockTickVisualContexts"]
    Tick --> Compositor["LibCompositing"]
```

Sources: [Libraries/LibWeb/Rust/src/painting/ffi.rs:153-177](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:13-28](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:61-99]()

---

## 2. Hit Test Display Lists and Caret Resolution

The supplied excerpts show that paint preparation covers both painting and hit-testing properties, and that paint changes can explicitly mark rows as needing hit-test updates. Scrollable-overflow changes, for example, record `SCROLL_METADATA`, `DRAWING`, and `HIT_TESTING` changes. The excerpts do not include the hit-test display-list data structures or the code that resolves a pointer hit to a DOM node. [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:30-46](), [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:110-138]()

The script-facing layout entries do show a related geometry-query path. `layout_script_text_range_rects` reads published paint rows and handles a collapsed range as a caret rectangle; other entries query client rectangles and bounding client rectangles using a viewport mapping. These are geometry APIs, not evidence of the separate hit-test display-list query path. [Libraries/LibWeb/Rust/src/layout/script_entries.rs:7-24](), [Libraries/LibWeb/Rust/src/layout/script_entries.rs:44-71](), [Libraries/LibWeb/Rust/src/layout/script_entries.rs:156-180]()

### Geometry reads and caret-related queries

Script geometry entries use `ScriptForcedRead` and `host.read_rows` so the query observes the document’s render state. The documented contract says the render state answers from published rows and the host asks again only where it has written rows since. [Libraries/LibWeb/Rust/src/layout/script_entries.rs:7-10](), [Libraries/LibWeb/Rust/src/layout/script_entries.rs:27-38]()

The text-range entry checks for a collapsed selection range before proceeding with range geometry; its comment specifies that a collapsed range has the rect of the caret it is in text, with no width. The remainder of caret resolution is not present in the supplied excerpt. [Libraries/LibWeb/Rust/src/layout/script_entries.rs:156-180]()

**Diagram: script geometry query path**

```mermaid
flowchart LR
    Script["Script geometry call"] --> Entry["layout_script_text_range_rects"]
    Entry --> ForcedRead["ScriptForcedRead"]
    ForcedRead --> Rows["DocumentHost::read_rows"]
    Rows --> Range["Text range geometry"]
    Range --> Collapsed{"Collapsed range?"}
    Collapsed -->|"Yes"| CaretRect["Caret rect with no width"]
    Collapsed -->|"No"| RangeRects["Range rect calculation"]
```

Sources: [Libraries/LibWeb/Rust/src/layout/script_entries.rs:7-38](), [Libraries/LibWeb/Rust/src/layout/script_entries.rs:156-180]()

### Rust/C++ boundary for committed paint data

The FFI paint-row functions first use rows already known to the host when possible, and otherwise read the render-state arena. `render_state_paintable_row` copies a populated row to its caller, while `render_state_has_paintable_row` checks whether a row is populated. [Libraries/LibWeb/Rust/src/painting/ffi.rs:112-145]()

On the C++ side, `BoxViews.cpp` uses those functions to expose committed-row access and box-presence checks. It also uses Rust FFI entries for scrollable-overflow data and paintable geometry. [Libraries/LibWeb/Painting/BoxViews.cpp:52-77](), [Libraries/LibWeb/Painting/BoxViews.cpp:85-115](), [Libraries/LibWeb/Painting/BoxViews.cpp:171-185]()

Sources: [Libraries/LibWeb/Rust/src/painting/ffi.rs:112-145](), [Libraries/LibWeb/Painting/BoxViews.cpp:52-77](), [Libraries/LibWeb/Painting/BoxViews.cpp:171-185]()

---

## 3. Scroll Frames, Scroll Chaining and Scroll Snapping

Scrollable-overflow state is maintained with the layout arena. It tracks requested overflow recalculations, candidate offsets that may need clamping, and whether overflow geometry or scrollability changed. A change can mark drawing, hit testing, and scroll metadata as dirty; a change in whether the box has scrollable overflow also dirties visual-context state. [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:96-108](), [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:110-139]()

When overflow changes, the arena can settle requested recalculations and return scroll offsets that moved out of range so the document can store their clamped values. The clamp candidates are deduplicated, and candidates are checked for live slots and populated paintable rows. [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:147-173]()

### Scroll geometry and direction

Physical overflow directions are derived from writing mode and axis direction, with additional handling for flex direction and reverse wrapping. This determines whether physical horizontal and vertical overflow axes are positive. [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:29-43](), [Libraries/LibWeb/Rust/src/painting/scrollable_overflow.rs:45-94]()

The main-thread FFI entries expose minimum and maximum scroll offsets, wheel-scrollable axes, resize axes, and scroll-snap geometry using measured paint rows. [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:18-82](), [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:84-108]()

### Scroll snapping

Snap-container geometry and snap areas are read from paintable rows and converted to LibCompositing Rust types. Snap-area identities use the node IDs stamped onto rows, because a re-snap immediately after layout can occur before the visual-context tree names the area’s element. [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:84-108]()

`render_state_select_snap_destination` returns false if there is no snap-container geometry or if the selection strategy evaluates no axes. Otherwise it selects a destination from the container geometry and snap areas, then synchronously passes that destination to the receiver callback. [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:110-167]()

**Diagram: scroll geometry and snap destination path**

```mermaid
flowchart TD
    Rows["Measured paint rows"] --> Geometry["snap_container_geometry"]
    Rows --> Areas["for_each_snap_area"]
    Geometry --> Select["select_snap_destination"]
    Areas --> Select
    Strategy["FfiSnapSelectionStrategy"] --> Axes["axes_to_evaluate"]
    Axes --> Select
    Select --> Destination["FfiSnapDestination callback"]
```

Sources: [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:18-25](), [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:84-108](), [Libraries/LibWeb/Rust/src/painting/ffi/main_thread_entries.rs:110-167]()

### Compositor scrolling and wheel routing

LibCompositing’s FFI exposes functions for smooth-scroll animation creation, sampling, retargeting, and destruction. It also builds an `AsyncScrollTree` from a display list and its visual-context tree, constructs wheel-hit-test targets using a scroll-state snapshot, and routes the first wheel step using input-routing admission. [Libraries/LibCompositing/Rust/src/ffi.rs:7-16](), [Libraries/LibCompositing/Rust/src/ffi.rs:38-88](), [Libraries/LibCompositing/Rust/src/ffi.rs:104-128](), [Libraries/LibCompositing/Rust/src/ffi.rs:142-171]()

The first-wheel-step route uses the display list, accumulated visual-context tree, scroll snapshot, and newest wheel-event-listener state generation. This is the available excerpt’s compositor-side routing path; it does not show the full scroll-chaining policy or the main-thread fallback implementation. [Libraries/LibCompositing/Rust/src/ffi.rs:104-128](), [Libraries/LibCompositing/Rust/src/ffi.rs:142-171]()

**Diagram: code entities involved in compositor wheel routing**

```mermaid
flowchart LR
    DisplayList["DisplayList"] --> State["async_scrolling_state_from"]
    Tree["VisualContextTree"] --> Accumulated["AccumulatedVisualContextTree"]
    Snapshot["ScrollStateSnapshot"] --> ScrollTree["AsyncScrollTree"]
    State --> ScrollTree
    Accumulated --> ScrollTree
    ScrollTree --> Targets["rebuild_wheel_hit_test_targets"]
    Targets --> Route["route_first_wheel_step"]
    Admission["WheelRoutingAdmission"] --> Route
```

Sources: [Libraries/LibCompositing/Rust/src/ffi.rs:90-128](), [Libraries/LibCompositing/Rust/src/ffi.rs:142-171]()

### Auto-scroll handler

The supplied excerpts do not include `AutoScrollHandler` or `MiddleButtonScrollHandler` implementations. They therefore do not establish how drag auto-scrolling chooses a target, schedules updates, or interacts with the scroll-offset APIs.

Sources: [Libraries/LibWeb/Painting/PaintingRustBridge.cpp:43-45]()

---

## 4. Compositor-Driven Animation State

Paint preparation can publish visual-context trees on clock ticks. `ClockTickVisualContexts` carries the tree, optional scroll offsets, and whether the tree was restructured. The clock-tick fast path can reuse the existing tree when only compositor animation or scroll-table state needs to be reflected; when the tree is restructured, the code carries shared visual animations forward. [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:77-88](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:90-143]()

LibCompositing’s FFI provides the smooth-scroll animation lifecycle. It creates an animation with start and destination offsets, a pixel scale, and an animation kind; sampling returns the current offset and completion status, and retargeting changes the destination at a specified elapsed time. [Libraries/LibCompositing/Rust/src/ffi.rs:38-50](), [Libraries/LibCompositing/Rust/src/ffi.rs:53-88]()

The supplied excerpts do not include the implementation that lowers CSS transitions or Web Animations keyframes into compositor visual-animation properties. They establish compositor animation state and smooth scrolling interfaces, but not the detailed property mapping or keyframe translation.

### Clock-tick tree publication

**Diagram: visual-context state on a clock tick**

```mermaid
flowchart TD
    Tick["Clock tick"] --> Prepare["prepare_for_clock_tick"]
    Prepare --> Overflow["settle_scrollable_overflow"]
    Overflow --> Check["Check SVG resources and root background"]
    Check -->| "Host resolution required" | Host["VisualContextsNeedHost"]
    Check -->| "Fast path available" | Dirty["Check dirty boxes"]
    Dirty -->| "No dirty boxes" | Existing["Reuse VisualContextTree"]
    Dirty -->| "Incremental update" | Update["update_visual_context_tree"]
    Existing --> Publish["ClockTickVisualContexts"]
    Update --> Publish
    Publish --> Compositor["Compositor frame state"]
```

Sources: [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:77-99](), [Libraries/LibWeb/Rust/src/painting/paint_passes.rs:100-143]()

### Thread and state boundary

The rendering crate documents separate Render and Paint stage threads: the Render thread runs jobs on document render state, while the Paint thread records display lists from published frames. The host can wait for a job or submit owned work to run alongside it. [Libraries/LibWeb/Rust/src/stage_thread.rs:7-20]()

The process-wide-state linter specifically tracks state in `libweb_rust` because render states are intended to move to a render thread; it requires each Rust static or thread-local state entry to be accounted for with respect to thread safety. [Meta/Linters/check_rust_process_wide_state.py:15-21]()

Sources: [Libraries/LibWeb/Rust/src/stage_thread.rs:7-20](), [Meta/Linters/check_rust_process_wide_state.py:15-21]()

---

