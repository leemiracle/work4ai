<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Formatting Contexts and Sizing · fetched 2026-12-07 -->

# Formatting Contexts and Sizing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibGfx/Rust/src/text_layout.rs](Libraries/LibGfx/Rust/src/text_layout.rs)
- [Libraries/LibGfx/TextLayout.cpp](Libraries/LibGfx/TextLayout.cpp)
- [Libraries/LibGfx/TextLayout.h](Libraries/LibGfx/TextLayout.h)
- [Libraries/LibWeb/Rust/src/layout/abspos_engine.rs](Libraries/LibWeb/Rust/src/layout/abspos_engine.rs)
- [Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs](Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs)
- [Libraries/LibWeb/Rust/src/layout/flex_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/flex_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/formatting_context.rs](Libraries/LibWeb/Rust/src/layout/formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/fragment_tree.rs](Libraries/LibWeb/Rust/src/layout/fragment_tree.rs)
- [Libraries/LibWeb/Rust/src/layout/geometry.rs](Libraries/LibWeb/Rust/src/layout/geometry.rs)
- [Libraries/LibWeb/Rust/src/layout/grid_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/grid_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/in_flow_block_cache.rs](Libraries/LibWeb/Rust/src/layout/in_flow_block_cache.rs)
- [Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/inline_level_iterator.rs](Libraries/LibWeb/Rust/src/layout/inline_level_iterator.rs)
- [Libraries/LibWeb/Rust/src/layout/intrinsic_sizing.rs](Libraries/LibWeb/Rust/src/layout/intrinsic_sizing.rs)
- [Libraries/LibWeb/Rust/src/layout/line_box.rs](Libraries/LibWeb/Rust/src/layout/line_box.rs)
- [Libraries/LibWeb/Rust/src/layout/line_box_fragment.rs](Libraries/LibWeb/Rust/src/layout/line_box_fragment.rs)
- [Libraries/LibWeb/Rust/src/layout/line_builder.rs](Libraries/LibWeb/Rust/src/layout/line_builder.rs)
- [Libraries/LibWeb/Rust/src/layout/math_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/math_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/replaced_with_children_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/replaced_with_children_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/run_repeatability.rs](Libraries/LibWeb/Rust/src/layout/run_repeatability.rs)
- [Libraries/LibWeb/Rust/src/layout/sizing_context.rs](Libraries/LibWeb/Rust/src/layout/sizing_context.rs)
- [Libraries/LibWeb/Rust/src/layout/svg_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/svg_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/table_formatting_context.rs](Libraries/LibWeb/Rust/src/layout/table_formatting_context.rs)
- [Libraries/LibWeb/Rust/src/layout/used_values.rs](Libraries/LibWeb/Rust/src/layout/used_values.rs)
- [Tests/LibWeb/Assets/NotoSansKR-jamo-subset.otf](Tests/LibWeb/Assets/NotoSansKR-jamo-subset.otf)
- [Tests/LibWeb/Crash/Layout/glyph-cluster-longer-than-32767-code-units.html](Tests/LibWeb/Crash/Layout/glyph-cluster-longer-than-32767-code-units.html)
- [Tests/LibWeb/Layout/expected/grid/ratio-only-replaced-item-size-transfer-matrix.txt](Tests/LibWeb/Layout/expected/grid/ratio-only-replaced-item-size-transfer-matrix.txt)
- [Tests/LibWeb/Layout/expected/grid/replaced-item-preferred-ratio-source-matrix.txt](Tests/LibWeb/Layout/expected/grid/replaced-item-preferred-ratio-source-matrix.txt)
- [Tests/LibWeb/Ref/expected/text-overflow-ellipsis-on-a-later-line-ref.html](Tests/LibWeb/Ref/expected/text-overflow-ellipsis-on-a-later-line-ref.html)
- [Tests/LibWeb/Ref/expected/text-overflow-rtl-ref.html](Tests/LibWeb/Ref/expected/text-overflow-rtl-ref.html)
- [Tests/LibWeb/Ref/expected/text-overflow.html](Tests/LibWeb/Ref/expected/text-overflow.html)
- [Tests/LibWeb/Ref/input/text-overflow-rtl.html](Tests/LibWeb/Ref/input/text-overflow-rtl.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-sizing/replaced-aspect-ratio-stretch-fit-001.html](Tests/LibWeb/Ref/input/wpt-import/css/css-sizing/replaced-aspect-ratio-stretch-fit-001.html)
- [Tests/LibWeb/Ref/input/wpt-import/css/css-sizing/replaced-aspect-ratio-stretch-fit-002.html](Tests/LibWeb/Ref/input/wpt-import/css/css-sizing/replaced-aspect-ratio-stretch-fit-002.html)
- [Tests/LibWeb/Text/expected/abspos-run-reuse-across-static-position-moves.txt](Tests/LibWeb/Text/expected/abspos-run-reuse-across-static-position-moves.txt)
- [Tests/LibWeb/Text/expected/css/aspect-ratio-min-max-transfer-matrix.txt](Tests/LibWeb/Text/expected/css/aspect-ratio-min-max-transfer-matrix.txt)
- [Tests/LibWeb/Text/expected/css/aspect-ratio-percentage-height-matrix.txt](Tests/LibWeb/Text/expected/css/aspect-ratio-percentage-height-matrix.txt)
- [Tests/LibWeb/Text/expected/css/aspect-ratio-percentage-height-of-indefinite-containing-block.txt](Tests/LibWeb/Text/expected/css/aspect-ratio-percentage-height-of-indefinite-containing-block.txt)
- [Tests/LibWeb/Text/expected/css/grid-aspect-ratio-percentage-height-in-fixed-rows-with-gap.txt](Tests/LibWeb/Text/expected/css/grid-aspect-ratio-percentage-height-in-fixed-rows-with-gap.txt)
- [Tests/LibWeb/Text/expected/css/ratio-only-image-available-size.txt](Tests/LibWeb/Text/expected/css/ratio-only-image-available-size.txt)
- [Tests/LibWeb/Text/expected/css/ratio-only-image-stretch-fit-minimum.txt](Tests/LibWeb/Text/expected/css/ratio-only-image-stretch-fit-minimum.txt)
- [Tests/LibWeb/Text/expected/css/svg-image-natural-height-intrinsic-width.txt](Tests/LibWeb/Text/expected/css/svg-image-natural-height-intrinsic-width.txt)
- [Tests/LibWeb/Text/expected/floats-above-block-formatting-context-root.txt](Tests/LibWeb/Text/expected/floats-above-block-formatting-context-root.txt)
- [Tests/LibWeb/Text/expected/hangul-syllable-with-choseong-filler.txt](Tests/LibWeb/Text/expected/hangul-syllable-with-choseong-filler.txt)
- [Tests/LibWeb/Text/expected/layout-in-flow-reuse-collapsed-margins.txt](Tests/LibWeb/Text/expected/layout-in-flow-reuse-collapsed-margins.txt)
- [Tests/LibWeb/Text/expected/layout-in-flow-reuse-next-to-floats.txt](Tests/LibWeb/Text/expected/layout-in-flow-reuse-next-to-floats.txt)
- [Tests/LibWeb/Text/expected/layout-in-flow-reuse.txt](Tests/LibWeb/Text/expected/layout-in-flow-reuse.txt)
- [Tests/LibWeb/Text/input/abspos-run-reuse-across-static-position-moves.html](Tests/LibWeb/Text/input/abspos-run-reuse-across-static-position-moves.html)
- [Tests/LibWeb/Text/input/css/aspect-ratio-min-max-transfer-matrix.html](Tests/LibWeb/Text/input/css/aspect-ratio-min-max-transfer-matrix.html)
- [Tests/LibWeb/Text/input/css/aspect-ratio-percentage-height-matrix.html](Tests/LibWeb/Text/input/css/aspect-ratio-percentage-height-matrix.html)
- [Tests/LibWeb/Text/input/css/aspect-ratio-percentage-height-of-indefinite-containing-block.html](Tests/LibWeb/Text/input/css/aspect-ratio-percentage-height-of-indefinite-containing-block.html)
- [Tests/LibWeb/Text/input/css/grid-aspect-ratio-percentage-height-in-fixed-rows-with-gap.html](Tests/LibWeb/Text/input/css/grid-aspect-ratio-percentage-height-in-fixed-rows-with-gap.html)
- [Tests/LibWeb/Text/input/display_list/paint-damage-containing-block-change.html](Tests/LibWeb/Text/input/display_list/paint-damage-containing-block-change.html)
- [Tests/LibWeb/Text/input/floats-above-block-formatting-context-root.html](Tests/LibWeb/Text/input/floats-above-block-formatting-context-root.html)
- [Tests/LibWeb/Text/input/hangul-syllable-with-choseong-filler.html](Tests/LibWeb/Text/input/hangul-syllable-with-choseong-filler.html)
- [Tests/LibWeb/Text/input/layout-in-flow-reuse-collapsed-margins.html](Tests/LibWeb/Text/input/layout-in-flow-reuse-collapsed-margins.html)
- [Tests/LibWeb/Text/input/layout-in-flow-reuse-next-to-floats.html](Tests/LibWeb/Text/input/layout-in-flow-reuse-next-to-floats.html)
- [Tests/LibWeb/Text/input/layout-in-flow-reuse.html](Tests/LibWeb/Text/input/layout-in-flow-reuse.html)
- [Tests/LibWeb/Text/input/layout-run-cache-viewport-resize-scenarios.html](Tests/LibWeb/Text/input/layout-run-cache-viewport-resize-scenarios.html)
- [Tests/LibWeb/Text/input/layout-trace.html](Tests/LibWeb/Text/input/layout-trace.html)

</details>



This page details the implementation of CSS formatting contexts, sizing passes, fragment tree construction, absolute positioning, line building, and the layout run caching engine within the Rust layout tier of Ladybird's LibWeb rendering engine (`[Libraries/LibWeb/Rust/src/layout/formatting_context.rs:1-191]`).

---

## 1. Formatting Context Dispatch

The layout system determines how boxes are laid out by dispatching them to specific formatting context handlers based on their computed display type and formatting context roots. The entry point function `run_formatting_context` in `[Libraries/LibWeb/Rust/src/layout/formatting_context.rs:171-173]()` classifies independent formatting contexts and routes layout operations.

Supported formatting context implementations include:
- **Block Formatting Context (BFC):** Manages block-level boxes (`[Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs:1-181]()`), floats, and vertical stacking.
- **Inline Formatting Context (IFC):** Manages inline-level content, line breaking, and text runs (`[Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:1-162]()`).
- **Flex Formatting Context:** Implements CSS Flexbox layout rules (`[Libraries/LibWeb/Rust/src/layout/flex_formatting_context.rs:1-184]()`).
- **Grid Formatting Context:** Implements CSS Grid layout (`[Libraries/LibWeb/Rust/src/layout/grid_formatting_context.rs:1-183]()`), track sizing, and alignment.
- **Table Formatting Context:** Implements CSS table layout (`[Libraries/LibWeb/Rust/src/layout/table_formatting_context.rs:1-167]()`), including collapsed border resolution.
- **SVG Formatting Context:** Handles SVG layout (`[Libraries/LibWeb/Rust/src/layout/svg_formatting_context.rs:1-174]()`), coordinate transforms, and text character cells.
- **Math Formatting Context:** Manages MathML formatting structures.
- **Replaced Formatting Context:** Handles replaced elements with children.

```mermaid
graph TD
    sub5["formatting_context.rs"] -->|"run_formatting_context()"| A["run_formatting_context"]
    A -->|"FormattingContextType::Block"| B["block_formatting_context.rs"]
    A -->|"FormattingContextType::Inline"| C["inline_formatting_context.rs"]
    A -->|"FormattingContextType::Flex"| D["flex_formatting_context.rs"]
    A -->|"FormattingContextType::Grid"| E["grid_formatting_context.rs"]
    A -->|"FormattingContextType::Table"| F["table_formatting_context.rs"]
    A -->|"FormattingContextType::Svg"| G["svg_formatting_context.rs"]
    A -->|"FormattingContextType::Math"| H["math_formatting_context.rs"]
```
*Figure 1: Formatting Context Dispatch Architecture bridging logical dispatch to implementation modules.*

Sources: `[Libraries/LibWeb/Rust/src/layout/formatting_context.rs:104-181](), [Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs:1-181](), [Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:1-162](), [Libraries/LibWeb/Rust/src/layout/flex_formatting_context.rs:1-184](), [Libraries/LibWeb/Rust/src/layout/grid_formatting_context.rs:1-183](), [Libraries/LibWeb/Rust/src/layout/table_formatting_context.rs:1-167](), [Libraries/LibWeb/Rust/src/layout/svg_formatting_context.rs:1-174]()`

---

## 2. SizingContext and Intrinsic Sizing

Box sizing relies on `SizingContext` and constraint solvers defined in `[Libraries/LibWeb/Rust/src/layout/sizing_context.rs:1-198]()`. Boxes measure their intrinsic content sizes using `AvailableSpace` structures which can be definite, indefinite, or contain min-content/max-content constraints.

Key data structures involved in sizing include:
- `ContentSizes`: Holds minimum and maximum content inline sizes (`min` and `max`) (`[Libraries/LibWeb/Rust/src/layout/sizing_context.rs:76-89]()`).
- `ReplacedIntrinsicSize`: Stores replaced element natural width, height, and aspect ratio (`PixelFraction`) (`[Libraries/LibWeb/Rust/src/layout/formatting_context.rs:77-83]()`).
- `SizedBox`: Represents a box being sized along with its metrics cells (`[Libraries/LibWeb/Rust/src/layout/sizing_context.rs:157-198]()`).

```mermaid
graph LR
    sub3["sizing_context.rs"] -->|"ContentSizes"| A["ContentSizes"]
    sub3 -->|"SizedBox"| B["SizedBox"]
    A -->|"min"| C["min_content_inline_size"]
    A -->|"max"| D["max_content_inline_size"]
    B -->|"metrics()"| E["ResolvedBlockSize"]
```
*Figure 2: Sizing structures and their relationships.*

Sources: `[Libraries/LibWeb/Rust/src/layout/sizing_context.rs:1-198](), [Libraries/LibWeb/Rust/src/layout/formatting_context.rs:77-83]()`

---

## 3. Margin Collapsing

Vertical margins between adjacent block-level boxes in a Block Formatting Context collapse according to CSS specification rules. The block formatting engine (`[Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs:1-181]()`) tracks margin collapsing states, identifying whether boxes collapse through (`collapses_through`) and merging adjacent margins into a single used distance (`[Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs:43-67]()`).

Sources: `[Libraries/LibWeb/Rust/src/layout/block_formatting_context.rs:1-181]()`

---

## 4. Absolute Positioning via AbsposEngine

Out-of-flow elements with `position: absolute` or `position: fixed` are positioned independently of normal flow via the `AbsposEngine` located in `[Libraries/LibWeb/Rust/src/layout/abspos_engine.rs:1-173]()`. 

The engine evaluates axis modes, resolves static positions via `static_position_rect_for_sizing` (`[Libraries/LibWeb/Rust/src/layout/abspos_engine.rs:50-66]()`), and calculates anchor positioning through `ResolvedAnchorInsets` when CSS anchor positioning functions are used (`[Libraries/LibWeb/Rust/src/layout/formatting_context.rs:14-31]()`).

```mermaid
graph TD
    sub8["abspos_engine.rs"] -->|"AbsposEngine::for_run"| A["AbsposLayoutInputs"]
    A -->|"static_position_rect_for_sizing"| B["StaticPositionRect"]
    B -->|"ResolvedAnchorInsets"| C["ResolvedAnchorInsets"]
    C -->|"OutOfFlowBox"| D["OutOfFlowBox"]
```
*Figure 3: Absolute positioning data flow bridging engine entry points to coordinate resolution.*

Sources: `[Libraries/LibWeb/Rust/src/layout/abspos_engine.rs:1-173](), [Libraries/LibWeb/Rust/src/layout/formatting_context.rs:14-31]()`

---

## 5. The Fragment Tree

The output of a layout pass is an immutable fragment tree composed of `Fragment` and `FragmentLink` records defined in `[Libraries/LibWeb/Rust/src/layout/fragment_tree.rs:1-168]()`. Fragments store final used geometry, border/padding dimensions (`BoxSides`, `[Libraries/LibWeb/Rust/src/layout/fragment_tree.rs:40-46]()`), line data, and formatting context-specific payloads (`FcPayload`, `[Libraries/LibWeb/Rust/src/layout/fragment_tree.rs:112-119]()`) such as grid layout data, flex layout data, or SVG facts.

```mermaid
graph TD
    sub12["fragment_tree.rs"] -->|"BoxSides"| A["BoxSides"]
    sub12 -->|"FcPayload"| B["FcPayload"]
    A -->|"border_box_edges()"| C["CollapsingBorders"]
    B -->|"Grid/Flex/Table"| D["FragmentContent"]
```
*Figure 4: Fragment tree data payload structure.*

Sources: `[Libraries/LibWeb/Rust/src/layout/fragment_tree.rs:1-168]()`

---

## 6. Line Building, Bidi, and Text Shaping

Inline formatting and text layout are managed by `[Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:1-162]()` and `[Libraries/LibWeb/Rust/src/layout/inline_level_iterator.rs:1-179]()`. This module handles text truncation (`truncate_line_at_glyph_boundary`, `[Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:11-62]()`), line wrapping, text overflow ellipses (`TextOverflowEllipsis`, `[Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:65-117]()`), and glyph boundary alignment using underlying text layout services from `libgfx_rust`.

Sources: `[Libraries/LibWeb/Rust/src/layout/inline_formatting_context.rs:1-162](), [Libraries/LibWeb/Rust/src/layout/inline_level_iterator.rs:1-179]()`

---

## 7. FcRunCache Run-Caching and Run Repeatability Verification

To optimize layout performance, formatting context runs are cached using `LayoutRequest` structures in `[Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs:1-137]()`. The cache captures input parameters, root input cells, and layout constraints. During incremental relayout, stored layout outcomes are reused when input parameters match or when unobserved inputs can be safely relaxed via `observations_of` (`[Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs:84-122]()`) and `cells_at_probe` (`[Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs:50-70]()`).

```mermaid
graph TD
    sub7["fc_run_cache.rs"] -->|"LayoutRequest"| A["LayoutRequest"]
    A -->|"observations_of"| B["RunObservations"]
    B -->|"cells_at_probe"| C["RootInputCells"]
    C -->|"RunRepeatability"| D["CachedOutcomeReuse"]
```
*Figure 5: Run caching request validation and probe cell resolution.*

Sources: `[Libraries/LibWeb/Rust/src/layout/fc_run_cache.rs:1-137]()`

---

