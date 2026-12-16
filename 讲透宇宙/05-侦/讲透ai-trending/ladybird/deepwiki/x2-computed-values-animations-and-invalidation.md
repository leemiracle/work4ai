<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · extra page Computed Values, Animations and Invalidation · fetched 2026-12-07 -->

# Computed Values, Animations and Invalidation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibWeb/Animations/AnimationEffect.cpp](Libraries/LibWeb/Animations/AnimationEffect.cpp)
- [Libraries/LibWeb/Animations/AnimationEffect.h](Libraries/LibWeb/Animations/AnimationEffect.h)
- [Libraries/LibWeb/Animations/RecordHandles.h](Libraries/LibWeb/Animations/RecordHandles.h)
- [Libraries/LibWeb/Bindings/Rust/src/css/css_font_face_descriptors.rs](Libraries/LibWeb/Bindings/Rust/src/css/css_font_face_descriptors.rs)
- [Libraries/LibWeb/CSS/CSSDescriptors.cpp](Libraries/LibWeb/CSS/CSSDescriptors.cpp)
- [Libraries/LibWeb/CSS/CSSFontFaceDescriptors.idl](Libraries/LibWeb/CSS/CSSFontFaceDescriptors.idl)
- [Libraries/LibWeb/CSS/CSSFontFaceRule.cpp](Libraries/LibWeb/CSS/CSSFontFaceRule.cpp)
- [Libraries/LibWeb/CSS/CSSFontFaceRule.h](Libraries/LibWeb/CSS/CSSFontFaceRule.h)
- [Libraries/LibWeb/CSS/CascadeOrigin.h](Libraries/LibWeb/CSS/CascadeOrigin.h)
- [Libraries/LibWeb/CSS/ComputedStyleWorkingSet.cpp](Libraries/LibWeb/CSS/ComputedStyleWorkingSet.cpp)
- [Libraries/LibWeb/CSS/ComputedStyleWorkingSet.h](Libraries/LibWeb/CSS/ComputedStyleWorkingSet.h)
- [Libraries/LibWeb/CSS/ComputedValues.cpp](Libraries/LibWeb/CSS/ComputedValues.cpp)
- [Libraries/LibWeb/CSS/ComputedValues.h](Libraries/LibWeb/CSS/ComputedValues.h)
- [Libraries/LibWeb/CSS/CountersSet.cpp](Libraries/LibWeb/CSS/CountersSet.cpp)
- [Libraries/LibWeb/CSS/CountersSet.h](Libraries/LibWeb/CSS/CountersSet.h)
- [Libraries/LibWeb/CSS/Descriptors.json](Libraries/LibWeb/CSS/Descriptors.json)
- [Libraries/LibWeb/CSS/Enums.json](Libraries/LibWeb/CSS/Enums.json)
- [Libraries/LibWeb/CSS/FontComputer.cpp](Libraries/LibWeb/CSS/FontComputer.cpp)
- [Libraries/LibWeb/CSS/FontComputer.h](Libraries/LibWeb/CSS/FontComputer.h)
- [Libraries/LibWeb/CSS/FontFace.cpp](Libraries/LibWeb/CSS/FontFace.cpp)
- [Libraries/LibWeb/CSS/FontFace.h](Libraries/LibWeb/CSS/FontFace.h)
- [Libraries/LibWeb/CSS/FontFace.idl](Libraries/LibWeb/CSS/FontFace.idl)
- [Libraries/LibWeb/CSS/FontFaceSnapshot.h](Libraries/LibWeb/CSS/FontFaceSnapshot.h)
- [Libraries/LibWeb/CSS/FontFaceState.h](Libraries/LibWeb/CSS/FontFaceState.h)
- [Libraries/LibWeb/CSS/FontResolution.cpp](Libraries/LibWeb/CSS/FontResolution.cpp)
- [Libraries/LibWeb/CSS/FontResolution.h](Libraries/LibWeb/CSS/FontResolution.h)
- [Libraries/LibWeb/CSS/Keywords.json](Libraries/LibWeb/CSS/Keywords.json)
- [Libraries/LibWeb/CSS/Length.cpp](Libraries/LibWeb/CSS/Length.cpp)
- [Libraries/LibWeb/CSS/Length.h](Libraries/LibWeb/CSS/Length.h)
- [Libraries/LibWeb/CSS/Properties.json](Libraries/LibWeb/CSS/Properties.json)
- [Libraries/LibWeb/CSS/QuirksMode.css](Libraries/LibWeb/CSS/QuirksMode.css)
- [Libraries/LibWeb/CSS/StyleStructRef.h](Libraries/LibWeb/CSS/StyleStructRef.h)
- [Libraries/LibWeb/HTML/EventLoop/ClockPlan.cpp](Libraries/LibWeb/HTML/EventLoop/ClockPlan.cpp)
- [Libraries/LibWeb/HTML/HTMLSlotElement.cpp](Libraries/LibWeb/HTML/HTMLSlotElement.cpp)
- [Libraries/LibWeb/LargestContentfulPaint/LargestContentfulPaint.cpp](Libraries/LibWeb/LargestContentfulPaint/LargestContentfulPaint.cpp)
- [Libraries/LibWeb/LargestContentfulPaint/LargestContentfulPaint.h](Libraries/LibWeb/LargestContentfulPaint/LargestContentfulPaint.h)
- [Libraries/LibWeb/PaintTiming/DocumentPaintTimingState.h](Libraries/LibWeb/PaintTiming/DocumentPaintTimingState.h)
- [Libraries/LibWeb/PaintTiming/PaintTiming.cpp](Libraries/LibWeb/PaintTiming/PaintTiming.cpp)
- [Libraries/LibWeb/PaintTiming/PaintTiming.h](Libraries/LibWeb/PaintTiming/PaintTiming.h)
- [Libraries/LibWeb/Rust/src/animations/animation.rs](Libraries/LibWeb/Rust/src/animations/animation.rs)
- [Libraries/LibWeb/Rust/src/animations/ffi.rs](Libraries/LibWeb/Rust/src/animations/ffi.rs)
- [Libraries/LibWeb/Rust/src/animations/procedures.rs](Libraries/LibWeb/Rust/src/animations/procedures.rs)
- [Libraries/LibWeb/Rust/src/animations/rendering_update.rs](Libraries/LibWeb/Rust/src/animations/rendering_update.rs)
- [Libraries/LibWeb/Rust/src/animations/timeline.rs](Libraries/LibWeb/Rust/src/animations/timeline.rs)
- [Libraries/LibWeb/Rust/src/animations/timeline_host.rs](Libraries/LibWeb/Rust/src/animations/timeline_host.rs)
- [Libraries/LibWeb/Rust/src/animations/weak_record_set.rs](Libraries/LibWeb/Rust/src/animations/weak_record_set.rs)
- [Libraries/LibWeb/Rust/src/css/animated_overlay.rs](Libraries/LibWeb/Rust/src/css/animated_overlay.rs)
- [Libraries/LibWeb/Rust/src/css/computed_longhand_table.rs](Libraries/LibWeb/Rust/src/css/computed_longhand_table.rs)
- [Libraries/LibWeb/Rust/src/css/computed_value_types.rs](Libraries/LibWeb/Rust/src/css/computed_value_types.rs)
- [Libraries/LibWeb/Rust/src/css/computed_value_views.rs](Libraries/LibWeb/Rust/src/css/computed_value_views.rs)
- [Libraries/LibWeb/Rust/src/css/computed_values.rs](Libraries/LibWeb/Rust/src/css/computed_values.rs)
- [Libraries/LibWeb/Rust/src/css/counter_representation.rs](Libraries/LibWeb/Rust/src/css/counter_representation.rs)
- [Libraries/LibWeb/Rust/src/css/counter_representation/tests.rs](Libraries/LibWeb/Rust/src/css/counter_representation/tests.rs)
- [Libraries/LibWeb/Rust/src/css/mod.rs](Libraries/LibWeb/Rust/src/css/mod.rs)
- [Libraries/LibWeb/Rust/src/css/resolved_value.rs](Libraries/LibWeb/Rust/src/css/resolved_value.rs)
- [Libraries/LibWeb/Rust/src/css/serialize/shorthand.rs](Libraries/LibWeb/Rust/src/css/serialize/shorthand.rs)
- [Libraries/LibWeb/Rust/src/css/style/boundary.rs](Libraries/LibWeb/Rust/src/css/style/boundary.rs)
- [Libraries/LibWeb/Rust/src/css/style/bridge/records.rs](Libraries/LibWeb/Rust/src/css/style/bridge/records.rs)
- [Libraries/LibWeb/Rust/src/css/style/column.rs](Libraries/LibWeb/Rust/src/css/style/column.rs)
- [Libraries/LibWeb/Rust/src/css/style/container_queries.rs](Libraries/LibWeb/Rust/src/css/style/container_queries.rs)
- [Libraries/LibWeb/Rust/src/css/style/element_declarations.rs](Libraries/LibWeb/Rust/src/css/style/element_declarations.rs)
- [Libraries/LibWeb/Rust/src/css/style/engine.rs](Libraries/LibWeb/Rust/src/css/style/engine.rs)
- [Libraries/LibWeb/Rust/src/css/style/font_resolution.rs](Libraries/LibWeb/Rust/src/css/style/font_resolution.rs)
- [Libraries/LibWeb/Rust/src/css/style/hover_lane.rs](Libraries/LibWeb/Rust/src/css/style/hover_lane.rs)
- [Libraries/LibWeb/Rust/src/css/style/installed_records.rs](Libraries/LibWeb/Rust/src/css/style/installed_records.rs)
- [Libraries/LibWeb/Rust/src/css/style/layout_style.rs](Libraries/LibWeb/Rust/src/css/style/layout_style.rs)
- [Libraries/LibWeb/Rust/src/css/style/memory_report.rs](Libraries/LibWeb/Rust/src/css/style/memory_report.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/counters.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/counters.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/declared_only.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/declared_only.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/demand.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/demand.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/differential_tests.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/differential_tests.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/drive.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/drive.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/extent_map.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/extent_map.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/install.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/install.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/install_scratch.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/install_scratch.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/invalidation.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/invalidation.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/live.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/live.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/main_effects.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/main_effects.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/matched_declarations.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/matched_declarations.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/matching.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/matching.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/mod.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/mod.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/per_thread.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/per_thread.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/records.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/records.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/rule_changes.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/rule_changes.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store/identities.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store/identities.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store/staging.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/rule_store/staging.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/rules.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/rules.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/self_check.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/self_check.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/sharing.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/sharing.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/traversal.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/traversal.rs)
- [Libraries/LibWeb/Rust/src/css/style/pipeline/traversal/cache_audit.rs](Libraries/LibWeb/Rust/src/css/style/pipeline/traversal/cache_audit.rs)
- [Libraries/LibWeb/Rust/src/css/style/position_try.rs](Libraries/LibWeb/Rust/src/css/style/position_try.rs)
- [Libraries/LibWeb/Rust/src/css/style/reaction_application.rs](Libraries/LibWeb/Rust/src/css/style/reaction_application.rs)
- [Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs](Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs)
- [Libraries/LibWeb/Rust/src/css/table_group_builder.rs](Libraries/LibWeb/Rust/src/css/table_group_builder.rs)
- [Libraries/LibWeb/Rust/src/layout/counters.rs](Libraries/LibWeb/Rust/src/layout/counters.rs)
- [Libraries/LibWeb/Rust/src/layout/first_paint_text.rs](Libraries/LibWeb/Rust/src/layout/first_paint_text.rs)
- [Libraries/LibWeb/Rust/src/layout/generated_content.rs](Libraries/LibWeb/Rust/src/layout/generated_content.rs)
- [Libraries/LibWeb/Rust/src/layout/viewport_propagation.rs](Libraries/LibWeb/Rust/src/layout/viewport_propagation.rs)
- [Libraries/LibWeb/Rust/src/painting/record/paint/svg.rs](Libraries/LibWeb/Rust/src/painting/record/paint/svg.rs)
- [Libraries/LibWeb/Rust/src/render_state/clock.rs](Libraries/LibWeb/Rust/src/render_state/clock.rs)
- [Libraries/LibWeb/Rust/src/render_state/clock/effects.rs](Libraries/LibWeb/Rust/src/render_state/clock/effects.rs)
- [Libraries/LibWeb/Rust/src/render_state/clock/hover.rs](Libraries/LibWeb/Rust/src/render_state/clock/hover.rs)
- [Libraries/LibWeb/Rust/src/render_state/clock/lane.rs](Libraries/LibWeb/Rust/src/render_state/clock/lane.rs)
- [Libraries/LibWeb/UIEvents/TouchEvent.cpp](Libraries/LibWeb/UIEvents/TouchEvent.cpp)
- [Libraries/LibWeb/UIEvents/TouchList.cpp](Libraries/LibWeb/UIEvents/TouchList.cpp)
- [Libraries/LibWeb/UIEvents/TouchList.h](Libraries/LibWeb/UIEvents/TouchList.h)
- [Meta/Linters/check_rust_address_keys.py](Meta/Linters/check_rust_address_keys.py)
- [Tests/LibWeb/Crash/CSS/kept-hidden-element-starts-reading-its-container.html](Tests/LibWeb/Crash/CSS/kept-hidden-element-starts-reading-its-container.html)
- [Tests/LibWeb/Ref/expected/font-face-weight-descriptor-clamps-variable-font-weight-ref.html](Tests/LibWeb/Ref/expected/font-face-weight-descriptor-clamps-variable-font-weight-ref.html)
- [Tests/LibWeb/Ref/expected/svg-resource-in-display-none-follows-media-rules-ref.html](Tests/LibWeb/Ref/expected/svg-resource-in-display-none-follows-media-rules-ref.html)
- [Tests/LibWeb/Ref/expected/svg-resource-in-display-none-settles-moved-elements-ref.html](Tests/LibWeb/Ref/expected/svg-resource-in-display-none-settles-moved-elements-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/quirks/tables-inherit-color-from-body-quirk-004-ref.html](Tests/LibWeb/Ref/expected/wpt-import/quirks/tables-inherit-color-from-body-quirk-004-ref.html)
- [Tests/LibWeb/Ref/expected/wpt-import/quirks/tables-inherit-color-from-body-quirk-005-ref.html](Tests/LibWeb/Ref/expected/wpt-import/quirks/tables-inherit-color-from-body-quirk-005-ref.html)
- [Tests/LibWeb/Ref/input/font-face-weight-descriptor-clamps-variable-font-weight.html](Tests/LibWeb/Ref/input/font-face-weight-descriptor-clamps-variable-font-weight.html)
- [Tests/LibWeb/Ref/input/svg-resource-in-display-none-follows-media-rules.html](Tests/LibWeb/Ref/input/svg-resource-in-display-none-follows-media-rules.html)
- [Tests/LibWeb/Ref/input/svg-resource-in-display-none-settles-moved-elements.html](Tests/LibWeb/Ref/input/svg-resource-in-display-none-settles-moved-elements.html)
- [Tests/LibWeb/Ref/input/svg/filter-in-display-none-subtree-hidden-again.html](Tests/LibWeb/Ref/input/svg/filter-in-display-none-subtree-hidden-again.html)
- [Tests/LibWeb/Ref/input/wpt-import/quirks/tables-inherit-color-from-body-quirk-001.html](Tests/LibWeb/Ref/input/wpt-import/quirks/tables-inherit-color-from-body-quirk-001.html)
- [Tests/LibWeb/Ref/input/wpt-import/quirks/tables-inherit-color-from-body-quirk-002.html](Tests/LibWeb/Ref/input/wpt-import/quirks/tables-inherit-color-from-body-quirk-002.html)
- [Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-beside-animations-of-boxless-elements.txt](Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-beside-animations-of-boxless-elements.txt)
- [Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-holds-an-element-it-cannot-sample.txt](Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-holds-an-element-it-cannot-sample.txt)
- [Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-records-a-scrolled-pane-where-it-is-scrolled.txt](Tests/LibWeb/Text/expected/HTML/frame-in-flight/clock-tick-records-a-scrolled-pane-where-it-is-scrolled.txt)
- [Tests/LibWeb/Text/expected/LargestContentfulPaint/removed-candidate-is-collectable.txt](Tests/LibWeb/Text/expected/LargestContentfulPaint/removed-candidate-is-collectable.txt)
- [Tests/LibWeb/Text/expected/WebAnimations/animations-finishing-together-resolve-in-association-order.txt](Tests/LibWeb/Text/expected/WebAnimations/animations-finishing-together-resolve-in-association-order.txt)
- [Tests/LibWeb/Text/expected/WebAnimations/finished-animation-runs-again-after-update-timing.txt](Tests/LibWeb/Text/expected/WebAnimations/finished-animation-runs-again-after-update-timing.txt)
- [Tests/LibWeb/Text/expected/css/CSSStyleDeclaration-has-indexed-property-getter.txt](Tests/LibWeb/Text/expected/css/CSSStyleDeclaration-has-indexed-property-getter.txt)
- [Tests/LibWeb/Text/expected/css/CSSStyleProperties-all-supported-properties-and-default-values.txt](Tests/LibWeb/Text/expected/css/CSSStyleProperties-all-supported-properties-and-default-values.txt)
- [Tests/LibWeb/Text/expected/css/computed-style-without-layout-box.txt](Tests/LibWeb/Text/expected/css/computed-style-without-layout-box.txt)
- [Tests/LibWeb/Text/expected/css/css-connected-font-face-parsing.txt](Tests/LibWeb/Text/expected/css/css-connected-font-face-parsing.txt)
- [Tests/LibWeb/Text/expected/css/font-face-css-text.txt](Tests/LibWeb/Text/expected/css/font-face-css-text.txt)
- [Tests/LibWeb/Text/expected/css/font-face-reconnect-after-descriptor-change.txt](Tests/LibWeb/Text/expected/css/font-face-reconnect-after-descriptor-change.txt)
- [Tests/LibWeb/Text/expected/css/font-face-remove-property.txt](Tests/LibWeb/Text/expected/css/font-face-remove-property.txt)
- [Tests/LibWeb/Text/expected/css/font-weight-range.txt](Tests/LibWeb/Text/expected/css/font-weight-range.txt)
- [Tests/LibWeb/Text/expected/css/getComputedStyle-margins-of-aligned-grid-items.txt](Tests/LibWeb/Text/expected/css/getComputedStyle-margins-of-aligned-grid-items.txt)
- [Tests/LibWeb/Text/expected/css/getComputedStyle-print-all.txt](Tests/LibWeb/Text/expected/css/getComputedStyle-print-all.txt)
- [Tests/LibWeb/Text/expected/css/getComputedStyle-transform-z-scale.txt](Tests/LibWeb/Text/expected/css/getComputedStyle-transform-z-scale.txt)
- [Tests/LibWeb/Text/expected/css/hidden-container-query-waiting-children.txt](Tests/LibWeb/Text/expected/css/hidden-container-query-waiting-children.txt)
- [Tests/LibWeb/Text/expected/css/line-height-resolved-value-is-unrounded.txt](Tests/LibWeb/Text/expected/css/line-height-resolved-value-is-unrounded.txt)
- [Tests/LibWeb/Text/expected/css/line-height-resolved-value-without-a-box.txt](Tests/LibWeb/Text/expected/css/line-height-resolved-value-without-a-box.txt)
- [Tests/LibWeb/Text/expected/css/style-engine/where-is-subject-class-invalidation.txt](Tests/LibWeb/Text/expected/css/style-engine/where-is-subject-class-invalidation.txt)
- [Tests/LibWeb/Text/expected/css/svg-resource-below-display-none-through-many-fonts.txt](Tests/LibWeb/Text/expected/css/svg-resource-below-display-none-through-many-fonts.txt)
- [Tests/LibWeb/Text/expected/css/transform-non-invertible-discrete-fallback.txt](Tests/LibWeb/Text/expected/css/transform-non-invertible-discrete-fallback.txt)
- [Tests/LibWeb/Text/expected/empty-declaration-value.txt](Tests/LibWeb/Text/expected/empty-declaration-value.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-cascade/all-prop-revert-layer.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-cascade/all-prop-revert-layer.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-font-loading/fontface-css-connected-descriptors.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-font-loading/fontface-css-connected-descriptors.txt)
- [Tests/LibWeb/Text/expected/wpt-import/css/css-font-loading/fontface-width.txt](Tests/LibWeb/Text/expected/wpt-import/css/css-font-loading/fontface-width.txt)
- [Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-beside-animations-of-boxless-elements.html](Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-beside-animations-of-boxless-elements.html)
- [Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-holds-an-element-it-cannot-sample.html](Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-holds-an-element-it-cannot-sample.html)
- [Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-records-a-scrolled-pane-where-it-is-scrolled.html](Tests/LibWeb/Text/input/HTML/frame-in-flight/clock-tick-records-a-scrolled-pane-where-it-is-scrolled.html)
- [Tests/LibWeb/Text/input/LargestContentfulPaint/removed-candidate-is-collectable.html](Tests/LibWeb/Text/input/LargestContentfulPaint/removed-candidate-is-collectable.html)
- [Tests/LibWeb/Text/input/css/css-connected-font-face-parsing.html](Tests/LibWeb/Text/input/css/css-connected-font-face-parsing.html)
- [Tests/LibWeb/Text/input/css/font-face-css-text.html](Tests/LibWeb/Text/input/css/font-face-css-text.html)
- [Tests/LibWeb/Text/input/css/font-face-reconnect-after-descriptor-change.html](Tests/LibWeb/Text/input/css/font-face-reconnect-after-descriptor-change.html)
- [Tests/LibWeb/Text/input/css/font-face-remove-property.html](Tests/LibWeb/Text/input/css/font-face-remove-property.html)
- [Tests/LibWeb/Text/input/css/getComputedStyle-margins-of-aligned-grid-items.html](Tests/LibWeb/Text/input/css/getComputedStyle-margins-of-aligned-grid-items.html)
- [Tests/LibWeb/Text/input/css/getComputedStyle-transform-z-scale.html](Tests/LibWeb/Text/input/css/getComputedStyle-transform-z-scale.html)
- [Tests/LibWeb/Text/input/css/hidden-container-query-waiting-children.html](Tests/LibWeb/Text/input/css/hidden-container-query-waiting-children.html)
- [Tests/LibWeb/Text/input/css/line-height-resolved-value-is-unrounded.html](Tests/LibWeb/Text/input/css/line-height-resolved-value-is-unrounded.html)
- [Tests/LibWeb/Text/input/css/line-height-resolved-value-without-a-box.html](Tests/LibWeb/Text/input/css/line-height-resolved-value-without-a-box.html)
- [Tests/LibWeb/Text/input/css/style-engine/where-is-subject-class-invalidation.html](Tests/LibWeb/Text/input/css/style-engine/where-is-subject-class-invalidation.html)
- [Tests/LibWeb/Text/input/css/svg-resource-below-display-none-through-many-fonts.html](Tests/LibWeb/Text/input/css/svg-resource-below-display-none-through-many-fonts.html)
- [Tests/LibWeb/Text/input/empty-declaration-value.html](Tests/LibWeb/Text/input/empty-declaration-value.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-font-loading/fontface-css-connected-descriptors.html](Tests/LibWeb/Text/input/wpt-import/css/css-font-loading/fontface-css-connected-descriptors.html)
- [Tests/LibWeb/Text/input/wpt-import/css/css-font-loading/fontface-width.html](Tests/LibWeb/Text/input/wpt-import/css/css-font-loading/fontface-width.html)
- [Tests/LibWeb/Text/input/wpt-import/fonts/Lato-Medium.ttf](Tests/LibWeb/Text/input/wpt-import/fonts/Lato-Medium.ttf)

</details>



## Purpose and Scope
This page describes LibWeb's hybrid C++/Rust rendering pipeline mechanisms for computed values, font computation, `@font-face` resolution, animated overlays, CSS transitions, Web Animations (`Animation`, `KeyframeEffect`), the render-state clock, container queries, and style invalidation.

---

## 1. Computed Values and Rust Style Group Layouts
Ladybird structures computed styles into discrete style groups (such as `FontValues`, `BorderValues`, `BoxValues`, `SurroundValues`, `SizingValues`, etc.) owned entirely by Rust with atomic reference-counted headers [Libraries/LibWeb/Rust/src/css/computed_values.rs:7-12](). 

The layout contract across the FFI boundary (`StyleStructRef`) places an atomic reference count header (`ArcHeader`) immediately before the payload. This ensures shared ownership never crosses the FFI boundary, while allowing the C++ side to read and update atomic headers inline [Libraries/LibWeb/Rust/src/css/computed_values.rs:13-21]().

```mermaid
graph TD
    subgraph "Rust Memory Space"
        ArcHeader["\"ArcHeader (RefCount in first usize)\""]
        Payload["\"Payload struct (e.g. SizingValues, FontValues)\""]
        ArcHeader -->|"Precedes inline"| Payload
    end
    subgraph "C++ Side (ComputedValues.h)"
        CppMirror["\"C++ ComputedValues / StyleStructRef\""]
    end
    Payload -->|"FFI raw pointer exchange (points at payload)"| CppMirror
```
Sources: [Libraries/LibWeb/Rust/src/css/computed_values.rs:7-22](), [Libraries/LibWeb/CSS/ComputedValues.h:30-48]()

Static assertions in C++ verify that the size and alignment of Rust group types match their FFI mirror types [Libraries/LibWeb/CSS/ComputedValues.cpp:46-69](). For instance, `ComputedValues::InheritedListTableValues` and `ComputedValuesFFI::InheritedListTableValues` are validated via `static_assert` [Libraries/LibWeb/CSS/ComputedValues.cpp:48-49]().

Lazy readers in Rust (`ComputedValuesView`, `LengthPercentageRef`) decode length-percentages and calc expressions on demand without intermediate heap allocations [Libraries/LibWeb/Rust/src/css/computed_value_views.rs:7-11]().

Sources: [Libraries/LibWeb/Rust/src/css/computed_values.rs:1-174](), [Libraries/LibWeb/CSS/ComputedValues.cpp:46-82](), [Libraries/LibWeb/Rust/src/css/computed_value_views.rs:1-146]()

---

## 2. Font Computation and `@font-face` Resolution
Font metrics depend on font size, x-height, cap-height, zero advance, line height, and whether font metrics depend on viewport metrics (`FONT_METRICS_DEPEND_ON_VIEWPORT_METRICS`) [Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs:15-64]().

`RootFontInputs` captures root-relative computation inputs independently of the inheritance parent, allowing exact equality checks without invalidation generation lookups [Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs:25-34](). When root font inputs change (such as loading a face into the root element's font), `RootFontInputs::moved_from()` determines whether only metrics or full font sizes need recomputation [Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs:38-49]().

Table group builders (`GroupBuildInputs`) combine color resolution inputs, used color schemes, animated overlays, and platform font resources (`FfiFontGroupBuildInputs`) to construct group payloads natively [Libraries/LibWeb/Rust/src/css/table_group_builder.rs:86-116]().

Sources: [Libraries/LibWeb/Rust/src/css/style/pipeline/compute.rs:25-120](), [Libraries/LibWeb/Rust/src/css/table_group_builder.rs:86-116]()

---

## 3. Animated Overlays and Style Working Sets
During style computation and animation ticks, `AnimatedOverlay` instances supply active animation and transition values that override the base computed style table without mutating underlying rule results [Libraries/LibWeb/Rust/src/css/table_group_builder.rs:28-28](). 

The pipeline gathers longhand values from the cascade winner store, applies sparse override spans from the `AnimatedOverlay`, and resolves color/opacity sidecars natively [Libraries/LibWeb/Rust/src/css/table_group_builder.rs:7-17]().

Sources: [Libraries/LibWeb/Rust/src/css/table_group_builder.rs:7-28](), [Libraries/LibWeb/Animations/AnimationEffect.cpp:37-43]()

---

## 4. CSS Transitions and Web Animations
Web Animations and CSS transitions are coordinated across LibWeb and Rust animation engines.

### CSS Transitions
`FfiTransitionInput` and `FfiTransitionAction` manage transition lifecycles (start, remove, cancel) [Libraries/LibWeb/Rust/src/css/transition.rs:23-70](). `TransitionProperty` compares before-change and after-change values to decide whether a property is transitionable [Libraries/LibWeb/Rust/src/css/transition.rs:75-141](). Custom properties interpolate in accordance with their registered syntax or fallback behaviors [Libraries/LibWeb/Rust/src/css/transition.rs:142-156]().

### Web Animations (`Animation`, `KeyframeEffect`, `ScrollTimeline`)
`AnimationEffect` and `KeyframeEffect` manage timing, specified start/end delays, fill modes, playback directions, and keyframe processing [Libraries/LibWeb/Animations/AnimationEffect.cpp:104-162](), [Libraries/LibWeb/Animations/KeyframeEffect.cpp:78-154](). 

Keyframe processing parses keyframe-like objects from JavaScript into typed property-indexed keyframes or base keyframe sequences [Libraries/LibWeb/Animations/KeyframeEffect.cpp:78-154]().

```mermaid
graph TD
    subgraph "JS API Space"
        JSAnim["\"KeyframeEffect & Animation JS bindings\""]
        ProcessKF["\"process_a_keyframe_like_object()\""]
    end
    subgraph "Rust Engine Space"
        Plan["\"ClockPlan & AnimationTimelineSamples\""]
        Transition["\"FfiTransitionAction / TransitionProperty\""]
    end
    JSAnim --> ProcessKF
    ProcessKF --> Plan
    Plan --> Transition
```
Sources: [Libraries/LibWeb/Animations/AnimationEffect.cpp:104-162](), [Libraries/LibWeb/Animations/KeyframeEffect.cpp:78-154](), [Libraries/LibWeb/Rust/src/css/transition.rs:23-70]()

---

## 5. The Render-State Clock and Animation Ticks
The render clock manages presentation lanes for document frames on the Render thread [Libraries/LibWeb/Rust/src/render_state/clock.rs:7-18](). 

A `ClockPlan` captures the items sampled during ticks:
- `elements`: Style nodes whose running animations are sampled [Libraries/LibWeb/Rust/src/render_state/clock.rs:73-75]().
- `time_origin`: Monotonic time zero reference [Libraries/LibWeb/Rust/src/render_state/clock.rs:76-77]().
- `scroll_timelines`: Scroll and view timelines driven by compositor scroll offsets [Libraries/LibWeb/Rust/src/render_state/clock.rs:81-125]().

Ticks sample running animations, update hover states, lay out moved boxes, and trigger paint record passes without blocking the main browser thread [Libraries/LibWeb/Rust/src/render_state/clock.rs:9-17]().

Sources: [Libraries/LibWeb/Rust/src/render_state/clock.rs:7-125]()

---

## 6. Container Queries
Container queries evaluate size, inline-size, and scroll-state containment types (`ContainerType`, `Containment`) [Libraries/LibWeb/CSS/ComputedValues.h:156-177]() to query container dimensions during style computation and layout passes. When container size or scroll state changes, the style engine re-evaluates dependent query rules and marks affected subtrees for relayout.

Sources: [Libraries/LibWeb/CSS/ComputedValues.h:156-177]()

---

## 7. Style Invalidation and Change Propagation
`StyleInvalidation` in Rust tracks invalidation levels (`INVALIDATION_REPAINT`, `INVALIDATION_RELAYOUT`, `INVALIDATION_REBUILD_LAYOUT_TREE`) and structural changes when element styles move between records [Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs:19-68]().

```mermaid
graph TD
    subgraph "Rust Style Invalidation"
        Invalidation["\"StyleInvalidation struct\""]
        LevelCheck["\"ensure_level(level)\""]
        BoxCheck["\"stays_in_its_box() / stays_in_its_box_and_visual_contexts()\""]
    end
    subgraph "Layout and Paint Action"
        Repaint["\"Repaint only\""]
        Relayout["\"Relayout box\""]
        Rebuild["\"Rebuild Layout Tree (rebuild_root)\""]
    end
    Invalidation --> LevelCheck
    LevelCheck --> BoxCheck
    BoxCheck -->|"Level < Rebuild"| Repaint
    BoxCheck -->|"Level == Relayout"| Relayout
    BoxCheck -->|"Level >= Rebuild"| Rebuild
```
Sources: [Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs:90-170]()

The invalidation engine computes whether damage stays within an element's own box or propagates to visual contexts, stacking contexts, scroll containers (`resnap_scroll_container`), and text decorations (`repaint_text_decorations`) [Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs:90-158]().

Sources: [Libraries/LibWeb/Rust/src/css/style/style_invalidation.rs:1-168]()

---

