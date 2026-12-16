<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page Glyph and Graph Rendering · fetched 2026-11-19 -->

# Glyph and Graph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/less/icons.less](bokehjs/src/less/icons.less)
- [bokehjs/src/less/icons/open.svg](bokehjs/src/less/icons/open.svg)
- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/enums.ts](bokehjs/src/lib/core/enums.ts)
- [bokehjs/src/lib/core/hittest.ts](bokehjs/src/lib/core/hittest.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/block.ts](bokehjs/src/lib/models/glyphs/block.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/glyphs/index.ts](bokehjs/src/lib/models/glyphs/index.ts)
- [bokehjs/src/lib/models/glyphs/step.ts](bokehjs/src/lib/models/glyphs/step.ts)
- [bokehjs/src/lib/models/glyphs/webgl/step.ts](bokehjs/src/lib/models/glyphs/webgl/step.ts)
- [bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts](bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/actions/action_tool.ts](bokehjs/src/lib/models/tools/actions/action_tool.ts)
- [bokehjs/src/lib/models/tools/actions/save_tool.ts](bokehjs/src/lib/models/tools/actions/save_tool.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png](bokehjs/test/baselines/linux/Bug__in_issue_#12412__displays_canvas_step_glyph_with_incorrect_alpha.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png](bokehjs/test/baselines/linux/Bug__in_issue_#12430__doesn't_correctly_show_selected_indices_of_Step_glyph.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png](bokehjs/test/baselines/linux/Bug__in_issue_#14750__doesn't_allow_to_render_Block_glyph_with_reversed_axes.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_NaN.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_after.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before.png)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.blf)
- [bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png](bokehjs/test/baselines/linux/Glyph_models__should_support_Step_with_pad_before_and_pad_after.png)
- [bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png](bokehjs/test/baselines/linux/Icons__should_support_all_icons_defined_in_less_icons.less.png)
- [bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png](bokehjs/test/baselines/linux/Tools__should_support_SaveTool's_setup_menu.png)
- [bokehjs/test/integration/glyphs/glyphs.ts](bokehjs/test/integration/glyphs/glyphs.ts)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/enums.ts](bokehjs/test/unit/core/enums.ts)
- [bokehjs/test/unit/core/hittest.ts](bokehjs/test/unit/core/hittest.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts](bokehjs/test/unit/models/graphs/graph_hit_test_policy.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)
- [docs/bokeh/source/docs/reference/models/glyphs/ngon.rst](docs/bokeh/source/docs/reference/models/glyphs/ngon.rst)
- [docs/bokeh/source/docs/releases/3.9.0.rst](docs/bokeh/source/docs/releases/3.9.0.rst)
- [docs/bokeh/source/docs/user_guide/basic/areas.rst](docs/bokeh/source/docs/user_guide/basic/areas.rst)
- [src/bokeh/core/enums.py](src/bokeh/core/enums.py)
- [src/bokeh/models/glyphs.py](src/bokeh/models/glyphs.py)
- [src/bokeh/models/tools.py](src/bokeh/models/tools.py)
- [src/bokeh/plotting/glyph_api.py](src/bokeh/plotting/glyph_api.py)
- [tests/baselines/defaults.json5](tests/baselines/defaults.json5)
- [tests/unit/bokeh/core/test_enums.py](tests/unit/bokeh/core/test_enums.py)
- [tests/unit/bokeh/core/test_validation.py](tests/unit/bokeh/core/test_validation.py)
- [tests/unit/bokeh/models/test_glyphs.py](tests/unit/bokeh/models/test_glyphs.py)

</details>



This document describes the glyph rendering system in BokehJS, which is responsible for drawing visual marks (circles, lines, rectangles, etc.) on the plot canvas. It covers the `GlyphRenderer` architecture, how it integrates with data sources, the different visual states for selection and interaction, hit testing for user interactions, and the specialized `GraphRenderer` for network graphs. For information about the canvas system and rendering backends, see [2.2.1](#2.2.1). For information about coordinate transformations and the frame system, see [2.2](#2.2).

## GlyphRenderer Architecture

The `GlyphRenderer` is the primary mechanism for rendering data-driven visual marks. It acts as a bridge between data sources, glyph specifications, and the rendering canvas.

```mermaid
graph TB
    GlyphRenderer["GlyphRenderer<br/>(model)"]
    GlyphRendererView["GlyphRendererView<br/>(view)"]
    
    DataSource["ColumnDataSource<br/>(data container)"]
    CDSView["CDSView<br/>(filtering)"]
    
    BaseGlyph["glyph<br/>(base visual)"]
    SelectionGlyph["selection_glyph<br/>(selected visual)"]
    NonselectionGlyph["nonselection_glyph<br/>(non-selected visual)"]
    HoverGlyph["hover_glyph<br/>(inspected visual)"]
    MutedGlyph["muted_glyph<br/>(muted visual)"]
    DecimatedGlyph["decimated_glyph<br/>(LOD visual)"]
    
    GlyphView["GlyphView<br/>(drawing logic)"]
    
    GlyphRenderer --> GlyphRendererView
    GlyphRenderer --> DataSource
    GlyphRenderer --> CDSView
    GlyphRenderer --> BaseGlyph
    GlyphRenderer --> SelectionGlyph
    GlyphRenderer --> NonselectionGlyph
    GlyphRenderer --> HoverGlyph
    GlyphRenderer --> MutedGlyph
    
    GlyphRendererView --> GlyphView
    GlyphRendererView --> DecimatedGlyph
    
    DataSource --> CDSView
    CDSView --> GlyphView
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `GlyphRenderer` | Model | Configuration and properties for a glyph renderer |
| `GlyphRendererView` | View | Orchestrates rendering, manages glyph instances |
| `GlyphView` | View | Abstract base for specific glyph drawing logic |
| `ColumnDataSource` | Model | Contains the data to visualize |
| `CDSView` | Model | Filters and transforms data before rendering |

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:56-86]()

## Data Source Integration

The renderer reads data from a `ColumnDataSource` through an optional `CDSView` filter. The data flows through multiple stages before reaching the canvas.

```mermaid
graph LR
    CDS["ColumnDataSource<br/>data: Dict"]
    CDSView["CDSView<br/>indices/filter"]
    AllIndices["all_indices<br/>(visible data)"]
    MaskedIndices["masked indices<br/>(in-range data)"]
    Decimated["decimated<br/>(LOD subset)"]
    
    CDS --> CDSView
    CDSView --> AllIndices
    AllIndices --> MaskedIndices
    AllIndices --> Decimated
    
    MaskedIndices --> Render["render()"]
    Decimated --> LODRender["render()<br/>(when LOD active)"]
```

**Data Processing Pipeline:**

1. **Source Data**: `ColumnDataSource.data` contains column arrays
2. **View Filter**: `CDSView.indices` or `CDSView.filter` selects subset
3. **All Indices**: `GlyphRendererView.all_indices` = view-filtered indices
4. **Masking**: `glyph.mask_data()` removes out-of-range points
5. **Decimation**: For LOD, every Nth point from `all_indices`

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:238-276]()

## Glyph View Lifecycle

Each `GlyphRendererView` manages multiple `GlyphView` instances representing different visual states. The lifecycle involves initialization, data binding, and rendering.

### Initialization

```mermaid
graph TB
    LazyInit["lazy_initialize()"]
    BuildViews["build_glyph_view()"]
    
    BaseGlyph["Build base glyph"]
    MkSelection["Create selection glyph<br/>(auto or custom)"]
    MkNonselection["Create nonselection glyph<br/>(auto or custom)"]
    MkHover["Create hover glyph<br/>(if specified)"]
    MkMuted["Create muted glyph<br/>(auto or custom)"]
    MkDecimated["Create decimated glyph<br/>(auto)"]
    
    SetBase["set_base()<br/>Link to base glyph"]
    SetData["set_data()"]
    
    LazyInit --> BuildViews
    BuildViews --> BaseGlyph
    BuildViews --> MkSelection
    BuildViews --> MkNonselection
    BuildViews --> MkHover
    BuildViews --> MkMuted
    BuildViews --> MkDecimated
    
    BaseGlyph --> SetBase
    MkSelection --> SetBase
    MkNonselection --> SetBase
    MkHover --> SetBase
    MkMuted --> SetBase
    MkDecimated --> SetBase
    
    SetBase --> SetData
```

**Glyph Mode Creation:**

The renderer creates different glyph instances for visual states:

- **Base glyph**: Primary visual specification from `model.glyph`
- **Selection glyph**: Rendered for selected data points (default: same as base)
- **Nonselection glyph**: Rendered for non-selected points (default: 20% alpha)
- **Hover glyph**: Rendered when hovering (optional, requires `HoverTool`)
- **Muted glyph**: Rendered when renderer is muted (default: 20% alpha)
- **Decimated glyph**: Used during LOD (30% alpha gray)

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:87-146](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:36-54]()

### Data Setting

The `set_data()` method prepares all glyph views with data from the source:

```mermaid
graph TB
    SetData["set_data(source, all_indices, indices?)"]
    
    UpdateViews["Update all glyph views:<br/>glyph, decimated_glyph,<br/>selection_glyph, etc."]
    
    SetVisuals["set_visuals()"]
    UpdateMask["_update_masked_indices()"]
    CreateDecimated["Create decimated indices<br/>(every lod_factor points)"]
    InvalidateRanges["Invalidate data ranges"]
    
    SetData --> UpdateViews
    UpdateViews --> SetVisuals
    SetVisuals --> UpdateMask
    UpdateMask --> CreateDecimated
    CreateDecimated --> InvalidateRanges
```

**Parameters:**
- `source`: The `ColumnDataSource` to read from
- `all_indices`: The set of indices to consider (from view filter)
- `indices`: Optional specific indices for partial updates (patching)

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:251-276]()

### Rendering

The `render()` method selects which glyph view to use based on current state:

```mermaid
graph TB
    Render["render(ctx, indices)"]
    
    CheckVisible["visible?"]
    CheckLOD["LOD active?"]
    CheckMuted["muted?"]
    CheckSelection["has selection?"]
    CheckHover["inspected indices?"]
    
    RenderDecimated["Render decimated_glyph"]
    RenderMuted["Render muted_glyph"]
    RenderNonselection["Render nonselection_glyph<br/>(non-selected indices)"]
    RenderSelection["Render selection_glyph<br/>(selected indices)"]
    RenderBase["Render glyph<br/>(all indices)"]
    RenderHover["Render hover_glyph<br/>(over nonselection/selection)"]
    
    Render --> CheckVisible
    CheckVisible -->|no| End["return"]
    CheckVisible -->|yes| CheckLOD
    CheckLOD -->|yes| RenderDecimated
    CheckLOD -->|no| CheckMuted
    CheckMuted -->|yes| RenderMuted
    CheckMuted -->|no| CheckSelection
    CheckSelection -->|yes| RenderNonselection
    RenderNonselection --> RenderSelection
    RenderSelection --> CheckHover
    CheckSelection -->|no| RenderBase
    RenderBase --> CheckHover
    CheckHover -->|yes| RenderHover
    CheckHover -->|no| End
    RenderHover --> End
```

**Rendering Logic:**

1. **LOD (Level of Detail)**: When `lod_started` is true, render only `decimated` indices with `decimated_glyph`
2. **Muted**: If `model.muted`, render all with `muted_glyph`
3. **Selection**: If data source has selection:
   - Render non-selected indices with `nonselection_glyph`
   - Render selected indices with `selection_glyph`
4. **Hover**: If `hover_glyph` exists and indices are inspected, render those with `hover_glyph`
5. **Base**: Otherwise, render all indices with base `glyph`

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:327-430]()

## Selection States and Visual Modes

The glyph renderer supports five distinct visual states, each with its own glyph instance. This enables rich visual feedback during user interaction.

### Default Glyph Specifications

```mermaid
graph LR
    BaseGlyph["Base Glyph<br/>User specified"]
    
    Auto["'auto' mode"]
    Custom["Custom Glyph"]
    
    SelectionDefault["selection_defaults<br/>fill: {}, line: {}"]
    NonselectionDefault["nonselection_defaults<br/>fill: {fill_alpha: 0.2}<br/>line: {}"]
    MutedDefault["muted_defaults<br/>fill: {fill_alpha: 0.2}<br/>line: {}"]
    DecimatedDefault["decimated_defaults<br/>fill: {fill_alpha: 0.3, fill_color: 'grey'}<br/>line: {line_alpha: 0.3, line_color: 'grey'}"]
    
    BaseGlyph --> Auto
    BaseGlyph --> Custom
    
    Auto --> SelectionDefault
    Auto --> NonselectionDefault
    Auto --> MutedDefault
    Auto --> DecimatedDefault
```

**Glyph Mode Configuration:**

| Glyph Mode | Model Property | Default Behavior | Purpose |
|------------|---------------|------------------|---------|
| Base | `glyph` | User-specified | Normal rendering |
| Selection | `selection_glyph` | "auto" → same as base | Highlight selected data |
| Nonselection | `nonselection_glyph` | "auto" → 20% alpha | Dim non-selected data |
| Hover | `hover_glyph` | null (optional) | Highlight hovered data |
| Muted | `muted_glyph` | "auto" → 20% alpha | Show muted state |
| Decimated | (internal) | 30% alpha gray | LOD rendering |

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:31-54](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:101-136]()

### Selection Rendering Example

When a selection is active, the renderer must draw both selected and non-selected data:

```mermaid
graph TB
    HasSelection["Selection active?"]
    
    ComputeSelected["selected = all_indices ∩<br/>data_source.selected.indices"]
    ComputeNonselected["nonselected = all_indices -<br/>selected"]
    
    RenderNonselected["nonselection_glyph.render()<br/>with nonselected indices"]
    RenderSelected["selection_glyph.render()<br/>with selected indices"]
    
    HasSelection -->|yes| ComputeSelected
    ComputeSelected --> ComputeNonselected
    ComputeNonselected --> RenderNonselected
    RenderNonselected --> RenderSelected
    
    HasSelection -->|no| RenderBase["glyph.render()<br/>with all_indices"]
```

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:327-430]()

## Hit Testing and Geometry

Glyphs support hit testing to determine which data points are under a cursor position or within a selection geometry. This enables interactive tools like `HoverTool`, `TapTool`, and `BoxSelectTool`.

### Hit Test Flow

```mermaid
graph TB
    Tool["Tool generates geometry"]
    
    PointGeom["PointGeometry<br/>{type: 'point', sx, sy}"]
    SpanGeom["SpanGeometry<br/>{type: 'span', direction, sx, sy}"]
    RectGeom["RectGeometry<br/>{type: 'rect', sx0, sy0, sx1, sy1}"]
    PolyGeom["PolyGeometry<br/>{type: 'poly', sx, sy}"]
    
    HitTest["glyph.hit_test(geometry)"]
    
    Selection["Selection<br/>{indices: [...],<br/>line_indices: [...],<br/>multiline_indices: {...},<br/>image_indices: [...]}"]
    
    Tool --> PointGeom
    Tool --> SpanGeom
    Tool --> RectGeom
    Tool --> PolyGeom
    
    PointGeom --> HitTest
    SpanGeom --> HitTest
    RectGeom --> HitTest
    PolyGeom --> HitTest
    
    HitTest --> Selection
```

**Geometry Types:**

| Type | Fields | Used By |
|------|--------|---------|
| `point` | `sx, sy` | `HoverTool` (mouse mode), `TapTool` |
| `span` | `direction, sx, sy` | `HoverTool` (vline/hline mode) |
| `rect` | `sx0, sy0, sx1, sy1` | `BoxSelectTool`, `LassoSelectTool` |
| `poly` | `sx: number[], sy: number[]` | `PolySelectTool` |

**Selection Structure:**

- `indices`: Regular data point indices (for scatter, circle, etc.)
- `line_indices`: Segment indices for line/multi-line glyphs
- `multiline_indices`: Map of line index to segment indices
- `image_indices`: Array of `{index, i, j, flat_index}` for image glyphs

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:432-489](), [bokehjs/src/lib/core/geometry.ts]()

### Image Glyph Hit Testing

Image glyphs have specialized hit testing that returns pixel coordinates within the image:

```mermaid
graph TB
    PointGeom["Point Geometry<br/>(sx, sy)"]
    
    Transform["Transform screen → data<br/>using scales"]
    
    CheckBounds["Check if point inside<br/>image bounds"]
    
    ComputePixel["Compute pixel indices<br/>(i, j) and flat_index"]
    
    ImageIndex["ImageIndex:<br/>{index, i, j, flat_index}"]
    
    PointGeom --> Transform
    Transform --> CheckBounds
    CheckBounds -->|inside| ComputePixel
    CheckBounds -->|outside| NoHit["null"]
    ComputePixel --> ImageIndex
```

**ImageIndex Structure:**
- `index`: Which image in the data array (for multiple images)
- `i`: Column index within the image
- `j`: Row index within the image  
- `flat_index`: Flattened array index (for 1D representation)

Sources: [bokehjs/src/lib/models/glyphs/image_base.ts:133-236](), [bokehjs/src/lib/models/selections/selection.ts]()

## GraphRenderer Architecture

`GraphRenderer` is a specialized renderer for network graphs, composed of two separate `GlyphRenderer` instances for nodes and edges, with a `LayoutProvider` controlling positions.

```mermaid
graph TB
    GraphRenderer["GraphRenderer"]
    
    NodeRenderer["node_renderer<br/>GlyphRenderer"]
    EdgeRenderer["edge_renderer<br/>GlyphRenderer"]
    
    LayoutProvider["layout_provider"]
    StaticLayout["StaticLayoutProvider<br/>graph_layout: Map"]
    
    NodeGlyph["Node Glyph<br/>(e.g., Circle)"]
    EdgeGlyph["Edge Glyph<br/>(e.g., MultiLine)"]
    
    NodeSource["Node ColumnDataSource<br/>data.index = node IDs"]
    EdgeSource["Edge ColumnDataSource<br/>data.start = [...],<br/>data.end = [...]"]
    
    GraphRenderer --> NodeRenderer
    GraphRenderer --> EdgeRenderer
    GraphRenderer --> LayoutProvider
    
    LayoutProvider --> StaticLayout
    
    NodeRenderer --> NodeGlyph
    NodeRenderer --> NodeSource
    
    EdgeRenderer --> EdgeGlyph
    EdgeRenderer --> EdgeSource
    
    StaticLayout --> NodeSource
    StaticLayout --> EdgeSource
```

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `node_renderer` | Renders graph nodes (typically circles or markers) |
| `edge_renderer` | Renders graph edges (typically lines or multi-lines) |
| `layout_provider` | Computes x, y positions for nodes from graph structure |
| `selection_policy` | Controls how node/edge selections interact |
| `inspection_policy` | Controls how hover inspection works |

### Layout Provider

The layout provider translates graph structure (node IDs and edges) into spatial coordinates:

```mermaid
graph LR
    GraphLayout["graph_layout<br/>Map&lt;NodeID, [x, y]&gt;"]
    
    NodeX["node x positions"]
    NodeY["node y positions"]
    
    EdgeStart["edge start IDs"]
    EdgeEnd["edge end IDs"]
    
    EdgeX["edge xs: [[x0, x1], ...]"]
    EdgeY["edge ys: [[y0, y1], ...]"]
    
    GraphLayout --> NodeX
    GraphLayout --> NodeY
    GraphLayout --> EdgeStart
    GraphLayout --> EdgeEnd
    
    EdgeStart --> EdgeX
    EdgeEnd --> EdgeX
    EdgeStart --> EdgeY
    EdgeEnd --> EdgeY
```

Sources: [bokehjs/src/lib/models/renderers/graph_renderer.ts:1-148]()

### Graph Selection Policies

Graph selections can propagate between nodes and edges:

| Policy | Behavior |
|--------|----------|
| `NodesOnly` | Only nodes can be selected |
| `NodesAndLinkedEdges` | Selecting a node selects connected edges |
| `EdgesAndLinkedNodes` | Selecting an edge selects its endpoint nodes |

Sources: [bokehjs/src/lib/models/graphs/layout_provider.ts](), [bokehjs/src/lib/models/graphs/graph_hit_test_policy.ts]()

## Multi-Backend Support

Glyphs can render to three different backends: Canvas 2D, WebGL, and SVG. Each glyph view implements rendering for available backends.

```mermaid
graph TB
    GlyphView["GlyphView"]
    
    Render2D["_render(ctx, indices, data)"]
    RenderWebGL["_render_webgl?(ctx, indices, data)"]
    
    Canvas2D["Canvas 2D Context<br/>CanvasRenderingContext2D"]
    WebGLContext["WebGL Context<br/>regl_wrapper"]
    SVGContext["SVG Context<br/>SVGRenderingContext2D"]
    
    GlyphView --> Render2D
    GlyphView --> RenderWebGL
    
    Render2D --> Canvas2D
    Render2D --> SVGContext
    
    RenderWebGL --> WebGLContext
```

**Backend Characteristics:**

| Backend | Implementation | Use Case | Glyph Support |
|---------|---------------|----------|---------------|
| Canvas 2D | Standard HTML5 Canvas API | Default, universal | All glyphs |
| SVG | Custom SVG DOM generation | Vector export, print | Most glyphs |
| WebGL | REGL wrapper over WebGL | Large datasets (>10k points) | Markers, lines, limited |

**WebGL Rendering:**

Only certain glyphs have WebGL implementations for performance with large datasets:
- Markers (Circle, Scatter, etc.)
- Line, MultiLine
- Patches (limited)

Sources: [bokehjs/src/lib/models/glyphs/glyph.ts](), [bokehjs/src/lib/models/canvas/canvas.ts:30-62](), [bokehjs/src/lib/core/util/svg.ts]()

## View Conversion and Filtering

The renderer uses a `CDSView` to filter data before rendering. The view can be subset further at render time:

```mermaid
graph LR
    AllIndices["all_indices<br/>(from CDSView)"]
    
    ConvertFull["convert_indices_from_subset()"]
    ConvertSubset["convert_selection_to_subset()"]
    
    FullIndices["Indices in full dataset"]
    SubsetIndices["Indices in subset"]
    
    AllIndices --> ConvertFull
    AllIndices --> ConvertSubset
    
    ConvertFull --> FullIndices
    ConvertSubset --> SubsetIndices
```

**Index Conversion:**

When a `CDSView` filters data, indices must be converted:
- `convert_indices_from_subset()`: subset indices → full dataset indices
- `convert_selection_to_subset()`: selection in full dataset → subset indices

This ensures tools can select data in the full dataset while rendering only views the filtered subset.

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:491-505]()

## Performance Optimizations

The glyph renderer includes several optimizations for large datasets:

### Level of Detail (LOD)

When panning/zooming with many glyphs, LOD temporarily renders a decimated subset:

- **Trigger**: Set `lod_started = true` when interaction begins
- **Decimation**: Render every Nth point (controlled by `plot.lod_factor`)
- **Visual**: Uses `decimated_glyph` (gray, low alpha)
- **Reset**: Set `lod_started = false` when interaction ends

### Incremental Updates

The `set_data()` method accepts an optional `indices` parameter for partial updates:

```typescript
async set_data(source, all_indices, indices?: number[]): Promise<void>
```

When `indices` is provided (e.g., from patching), only those data points are updated, avoiding full re-computation.

### Masking

The `mask_data()` method removes out-of-range points before rendering:

```mermaid
graph LR
    AllIndices["all_indices"]
    
    MaskData["glyph.mask_data()<br/>Check against frame bounds"]
    
    MaskedIndices["masked indices<br/>(visible only)"]
    
    Render["render(ctx, masked)"]
    
    AllIndices --> MaskData
    MaskData --> MaskedIndices
    MaskedIndices --> Render
```

This prevents wasting effort on data points outside the visible frame.

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:238-242](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:268-273](), [bokehjs/src/lib/models/glyphs/glyph.ts]()

---

Sources: [bokehjs/src/lib/models/renderers/glyph_renderer.ts:1-595](), [bokehjs/src/lib/models/renderers/graph_renderer.ts:1-148](), [bokehjs/src/lib/models/glyphs/image_base.ts:1-300](), [bokehjs/src/lib/models/selections/selection.ts:1-200](), [bokehjs/test/integration/regressions.ts:1-1500](), [bokehjs/test/unit/regressions.ts:1-1000]()

---

