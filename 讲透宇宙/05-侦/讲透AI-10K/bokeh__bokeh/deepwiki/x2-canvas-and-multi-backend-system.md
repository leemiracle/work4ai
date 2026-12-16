<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · extra page Canvas and Multi-Backend System · fetched 2026-11-19 -->

# Canvas and Multi-Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/src/lib/core/dom.ts](bokehjs/src/lib/core/dom.ts)
- [bokehjs/src/lib/core/dom_view.ts](bokehjs/src/lib/core/dom_view.ts)
- [bokehjs/src/lib/core/util/canvas.ts](bokehjs/src/lib/core/util/canvas.ts)
- [bokehjs/src/lib/core/util/eq.ts](bokehjs/src/lib/core/util/eq.ts)
- [bokehjs/src/lib/core/util/svg.ts](bokehjs/src/lib/core/util/svg.ts)
- [bokehjs/src/lib/core/util/templating.ts](bokehjs/src/lib/core/util/templating.ts)
- [bokehjs/src/lib/core/view_manager.ts](bokehjs/src/lib/core/view_manager.ts)
- [bokehjs/src/lib/models/annotations/contour_color_bar.ts](bokehjs/src/lib/models/annotations/contour_color_bar.ts)
- [bokehjs/src/lib/models/callbacks/open_url.ts](bokehjs/src/lib/models/callbacks/open_url.ts)
- [bokehjs/src/lib/models/canvas/canvas.ts](bokehjs/src/lib/models/canvas/canvas.ts)
- [bokehjs/src/lib/models/dom/dom_element.ts](bokehjs/src/lib/models/dom/dom_element.ts)
- [bokehjs/src/lib/models/glyphs/image.ts](bokehjs/src/lib/models/glyphs/image.ts)
- [bokehjs/src/lib/models/glyphs/image_base.ts](bokehjs/src/lib/models/glyphs/image_base.ts)
- [bokehjs/src/lib/models/glyphs/image_rgba.ts](bokehjs/src/lib/models/glyphs/image_rgba.ts)
- [bokehjs/src/lib/models/glyphs/image_stack.ts](bokehjs/src/lib/models/glyphs/image_stack.ts)
- [bokehjs/src/lib/models/layouts/layout_dom.ts](bokehjs/src/lib/models/layouts/layout_dom.ts)
- [bokehjs/src/lib/models/plots/plot_canvas.ts](bokehjs/src/lib/models/plots/plot_canvas.ts)
- [bokehjs/src/lib/models/plots/range_manager.ts](bokehjs/src/lib/models/plots/range_manager.ts)
- [bokehjs/src/lib/models/renderers/composite_renderer.ts](bokehjs/src/lib/models/renderers/composite_renderer.ts)
- [bokehjs/src/lib/models/renderers/contour_renderer.ts](bokehjs/src/lib/models/renderers/contour_renderer.ts)
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts](bokehjs/src/lib/models/renderers/glyph_renderer.ts)
- [bokehjs/src/lib/models/renderers/graph_renderer.ts](bokehjs/src/lib/models/renderers/graph_renderer.ts)
- [bokehjs/src/lib/models/renderers/renderer.ts](bokehjs/src/lib/models/renderers/renderer.ts)
- [bokehjs/src/lib/models/selections/selection.ts](bokehjs/src/lib/models/selections/selection.ts)
- [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts](bokehjs/src/lib/models/tools/inspectors/hover_tool.ts)
- [bokehjs/src/lib/models/ui/icons/builtin_icon.ts](bokehjs/src/lib/models/ui/icons/builtin_icon.ts)
- [bokehjs/src/lib/models/ui/icons/svg_icon.ts](bokehjs/src/lib/models/ui/icons/svg_icon.ts)
- [bokehjs/src/lib/models/ui/icons/tabler_icon.ts](bokehjs/src/lib/models/ui/icons/tabler_icon.ts)
- [bokehjs/src/lib/models/ui/pane.ts](bokehjs/src/lib/models/ui/pane.ts)
- [bokehjs/src/lib/models/ui/styled_element.ts](bokehjs/src/lib/models/ui/styled_element.ts)
- [bokehjs/src/lib/models/ui/ui_element.ts](bokehjs/src/lib/models/ui/ui_element.ts)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)

</details>



## Purpose and Scope

The Canvas and Multi-Backend System provides the foundational rendering infrastructure for Bokeh plots. It manages multiple canvas layers, abstracts over different rendering backends (Canvas 2D, WebGL, and SVG), and handles pixel density scaling for HiDPI displays. This system enables Bokeh to render visualizations efficiently across different browsers and devices while supporting both interactive and exportable output.

For information about the plot rendering orchestration that uses this canvas system, see [2.2 Rendering Pipeline](#2.2). For details about glyph rendering that draws into these canvases, see [2.2.2 Glyph and Graph Rendering](#2.2.2).

## Canvas Architecture

The canvas system is built around the `Canvas` model and `CanvasView` class, which manages multiple rendering layers and coordinates between different output backends.

**Canvas View Structure**

```mermaid
graph TB
    CanvasView["CanvasView"]
    
    subgraph "DOM Structure"
        underlays_el["underlays_el<br/>(HTML layer)"]
        primary["primary<br/>(CanvasLayer)"]
        overlays["overlays<br/>(CanvasLayer)"]
        overlays_el["overlays_el<br/>(HTML layer)"]
        events_el["events_el<br/>(event capture)"]
    end
    
    subgraph "Backend Support"
        Canvas2D["Canvas 2D<br/>HTMLCanvasElement"]
        WebGL["WebGL<br/>Global shared context"]
        SVG["SVG<br/>SVGRenderingContext2D"]
    end
    
    subgraph "Related Components"
        UIEventBus["UIEventBus<br/>Event handling"]
        PlotViews["plot_views: PlotView[]<br/>Managed plots"]
    end
    
    CanvasView --> underlays_el
    CanvasView --> primary
    CanvasView --> overlays
    CanvasView --> overlays_el
    CanvasView --> events_el
    
    CanvasView --> UIEventBus
    CanvasView --> PlotViews
    
    primary -.uses.-> Canvas2D
    primary -.or.-> SVG
    CanvasView -.manages.-> WebGL
    
    overlays -.uses.-> Canvas2D
    overlays -.or.-> SVG
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:75-146]()
- [bokehjs/src/lib/core/util/canvas.ts:19-89]()

### Layer Management

The canvas system maintains five distinct layers stacked vertically, enabling efficient compositing and event handling:

| Layer | Type | Purpose |
|-------|------|---------|
| `underlays_el` | HTML div | Contains renderer overlay elements below the plot |
| `primary` | CanvasLayer | Main rendering surface for plot content |
| `overlays` | CanvasLayer | UI overlays (tooltips, selection boxes) |
| `overlays_el` | HTML div | Contains renderer overlay elements above the plot |
| `events_el` | HTML div | Captures user interaction events |

The layering strategy allows:
- **Separation of concerns**: Plot content renders to `primary`, interaction UI to `overlays`
- **Performance**: Only dirty layers need repainting
- **Event handling**: `events_el` captures all mouse/touch events without affecting rendering
- **HTML integration**: Annotations can be positioned in HTML layers

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:95-111]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:661-690]()

## Backend Abstraction

Bokeh supports three rendering backends through a unified API, allowing the same glyph code to target different output formats.

```mermaid
graph LR
    subgraph "Output Backend Selection"
        OutputBackend["model.output_backend<br/>Property"]
        canvas_value["'canvas'"]
        webgl_value["'webgl'"]
        svg_value["'svg'"]
        
        OutputBackend --> canvas_value
        OutputBackend --> webgl_value
        OutputBackend --> svg_value
    end
    
    subgraph "Backend Implementation"
        CanvasLayer["CanvasLayer<br/>core/util/canvas.ts"]
        Canvas2DCtx["HTMLCanvasElement<br/>ctx: CanvasRenderingContext2D"]
        SVGCtx["SVGRenderingContext2D<br/>core/util/svg.ts"]
    end
    
    subgraph "WebGL Path"
        WebGLState["WebGLState<br/>Shared global context"]
        ReglWrapper["ReglWrapper<br/>WebGL abstraction"]
        WebGLCanvas["canvas: HTMLCanvasElement<br/>WebGL rendering target"]
    end
    
    canvas_value --> Canvas2DCtx
    svg_value --> SVGCtx
    webgl_value --> WebGLState
    
    CanvasLayer -.contains.-> Canvas2DCtx
    CanvasLayer -.or contains.-> SVGCtx
    
    WebGLState --> ReglWrapper
    WebGLState --> WebGLCanvas
    
    Canvas2DCtx -.blits from.-> WebGLCanvas
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:30-62]()
- [bokehjs/src/lib/core/util/canvas.ts:20-89]()

### Canvas 2D Backend

The default backend uses HTML5 Canvas 2D API through the standard `CanvasRenderingContext2D`. The `CanvasLayer` class wraps canvas management:

**CanvasLayer Interface:**
```
class CanvasLayer {
  canvas: HTMLCanvasElement
  ctx: Context2d  // CanvasRenderingContext2D or SVGRenderingContext2D
  pixel_ratio: number
  
  resize(width: number, height: number): void
  prepare(): void  // Saves state, applies transforms
  clear(): void
  finish(): void   // Restores state
  
  to_blob(): Promise<Blob>
  to_data_url(): string
}
```

The Canvas 2D backend:
- Provides full feature support for all glyphs
- Supports anti-aliasing and alpha blending
- Efficient for moderate data sizes
- Default choice for compatibility

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:19-89]()
- [bokehjs/src/lib/models/canvas/canvas.ts:96-97]()

### SVG Backend

The SVG backend creates vector output using a custom `SVGRenderingContext2D` implementation that emulates the Canvas 2D API while generating SVG markup.

**SVG Context Architecture:**

```mermaid
graph TB
    SVGRenderingContext2D["SVGRenderingContext2D<br/>core/util/svg.ts"]
    
    subgraph "Canvas 2D API Emulation"
        fillRect["fillRect()"]
        strokeRect["strokeRect()"]
        beginPath["beginPath()"]
        moveTo["moveTo()"]
        lineTo["lineTo()"]
        arc["arc()"]
        fill["fill()"]
        stroke["stroke()"]
        drawImage["drawImage()"]
        fillText["fillText()"]
    end
    
    subgraph "SVG Generation"
        SVGElement["&lt;svg&gt; element"]
        PathElement["&lt;path&gt; elements"]
        ImageElement["&lt;image&gt; elements"]
        TextElement["&lt;text&gt; elements"]
        DefsElement["&lt;defs&gt; for patterns"]
    end
    
    subgraph "State Management"
        TransformStack["AffineTransform stack"]
        StyleStack["Style state stack"]
        ClipStack["Clipping paths"]
    end
    
    SVGRenderingContext2D --> fillRect
    SVGRenderingContext2D --> strokeRect
    SVGRenderingContext2D --> beginPath
    SVGRenderingContext2D --> moveTo
    SVGRenderingContext2D --> lineTo
    SVGRenderingContext2D --> arc
    SVGRenderingContext2D --> fill
    SVGRenderingContext2D --> stroke
    SVGRenderingContext2D --> drawImage
    SVGRenderingContext2D --> fillText
    
    fillRect --> PathElement
    stroke --> PathElement
    drawImage --> ImageElement
    fillText --> TextElement
    
    SVGRenderingContext2D --> TransformStack
    SVGRenderingContext2D --> StyleStack
    SVGRenderingContext2D --> ClipStack
    
    PathElement --> SVGElement
    ImageElement --> SVGElement
    TextElement --> SVGElement
    DefsElement --> SVGElement
```

**Key SVG Implementation Details:**

The `SVGRenderingContext2D` class maintains complete parity with Canvas 2D API:
- **Transform management**: Uses `AffineTransform` stack matching canvas `save()`/`restore()`
- **Path operations**: Converts Canvas path commands to SVG path `d` attribute syntax
- **Text rendering**: Maps Canvas text baseline/alignment to SVG attributes
- **Image handling**: Embeds images as data URLs in `<image>` elements
- **Patterns and gradients**: Converted to SVG `<defs>` definitions

The SVG backend provides:
- **Vector output**: Scales without quality loss
- **Export capability**: Direct SVG format output
- **Accessibility**: Text remains selectable
- **File size**: Efficient for simple plots, can grow large with many points

**Limitations:**
- No hatch patterns support
- Some performance overhead for path-heavy rendering
- Limited clipping compared to canvas

**Sources:**
- [bokehjs/src/lib/core/util/svg.ts:1-1534]()
- [bokehjs/src/lib/core/util/canvas.ts:20-89]()

## WebGL Backend

The WebGL backend provides high-performance rendering for large datasets by leveraging GPU acceleration through a shared global WebGL context.

### WebGL State Management

```mermaid
graph TB
    subgraph "Global WebGL Context"
        global_webgl["global_webgl()<br/>Singleton initializer"]
        WebGLState["WebGLState"]
        canvas["canvas: HTMLCanvasElement<br/>Shared rendering target"]
        regl_wrapper["regl_wrapper: ReglWrapper<br/>WebGL abstraction layer"]
    end
    
    subgraph "Canvas Integration"
        CanvasView["CanvasView"]
        webgl_field["webgl: WebGLState | null"]
        prepare_webgl["prepare_webgl(frame_box)"]
        blit_webgl["blit_webgl(ctx)"]
    end
    
    subgraph "Initialization Flow"
        init_webgl["init_webgl()"]
        createElement["document.createElement('canvas')"]
        getContext["canvas.getContext('webgl', options)"]
        load_webgl_module["load_module(import('../glyphs/webgl'))"]
        get_regl["get_regl(gl)"]
    end
    
    subgraph "Rendering Cycle"
        PlotView["PlotView.repaint()"]
        prepare["CanvasView.prepare_webgl()"]
        set_scissor["regl_wrapper.set_scissor()"]
        clear_webgl["_clear_webgl()"]
        glyph_render["Glyph WebGL rendering"]
        blit["CanvasView.blit_webgl()"]
        drawImage["ctx.drawImage(webgl.canvas)"]
    end
    
    global_webgl --> WebGLState
    WebGLState --> canvas
    WebGLState --> regl_wrapper
    
    CanvasView --> webgl_field
    webgl_field -.references.-> WebGLState
    
    init_webgl --> createElement
    createElement --> getContext
    getContext --> load_webgl_module
    load_webgl_module --> get_regl
    get_regl --> regl_wrapper
    
    PlotView --> prepare
    prepare --> set_scissor
    set_scissor --> clear_webgl
    clear_webgl --> glyph_render
    glyph_render --> blit
    blit --> drawImage
```

**WebGL Context Initialization:**

The WebGL backend uses a lazy-initialized global context to work around browser limitations on concurrent WebGL contexts (typically 16):

```
async function init_webgl(): Promise<WebGLState | null>
  1. Create offscreen canvas element
  2. Get WebGL context with configuration:
     - alpha: true (transparency support)
     - antialias: false (performance)
     - depth: false (2D rendering)
     - premultipliedAlpha: true (correct blending)
  3. Dynamically load WebGL module
  4. Initialize ReglWrapper with context
  5. Return WebGLState or null if unavailable
```

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:30-73]()
- [bokehjs/src/lib/models/canvas/canvas.ts:114-123]()

### WebGL Rendering Process

The WebGL rendering follows a prepare-render-blit cycle:

**Prepare Phase** (`prepare_webgl`):
1. Sync WebGL canvas size to match plot canvas (accounting for pixel ratio)
2. Set scissor rectangle to frame bounds for clipping
3. Clear WebGL canvas

**Render Phase** (in glyph views):
- Glyphs with WebGL support render directly to the shared WebGL canvas
- Uses ReglWrapper to manage WebGL state and draw calls
- Multiple glyphs can render to the same canvas

**Blit Phase** (`blit_webgl`):
1. Temporarily remove HiDPI transform from 2D context
2. Draw WebGL canvas to 2D canvas using `drawImage()`
3. Restore HiDPI transform

This architecture allows:
- **Shared resources**: All plots use one WebGL context
- **Compositing**: WebGL content blends with 2D canvas content
- **Fallback**: Glyphs without WebGL support render to 2D canvas
- **Export**: Final output is still a 2D canvas/PNG

**Sources:**
- [bokehjs/src/lib/models/canvas/canvas.ts:198-230]()
- [bokehjs/src/lib/models/renderers/glyph_renderer.ts:320-322]()

## Pixel Ratio and HiDPI Support

The canvas system automatically scales for high-density displays (Retina, etc.) through pixel ratio management.

**Pixel Ratio Strategy:**

```mermaid
graph TB
    subgraph "Pixel Ratio Detection"
        get_pixel_ratio["get_pixel_ratio()<br/>core/util/canvas.ts"]
        devicePixelRatio["window.devicePixelRatio"]
        settings_hidpi["settings.device_pixel_ratio"]
        computed_ratio["Computed pixel_ratio"]
    end
    
    subgraph "Canvas Sizing"
        logical_size["Logical size<br/>(CSS pixels)"]
        physical_size["Physical size<br/>(backing store)"]
        canvas_width["canvas.width = logical * ratio"]
        canvas_height["canvas.height = logical * ratio"]
        css_size["CSS: width/height in px"]
    end
    
    subgraph "Context Transform"
        ctx_scale["ctx.scale(ratio, ratio)"]
        drawing_coords["Drawing coordinates<br/>(logical space)"]
    end
    
    subgraph "Change Detection"
        pixel_ratio_changed["pixel_ratio_changed<br/>boolean flag"]
        resize_observer["ResizeObserver<br/>Detects ratio changes"]
    end
    
    get_pixel_ratio --> devicePixelRatio
    get_pixel_ratio --> settings_hidpi
    devicePixelRatio --> computed_ratio
    settings_hidpi --> computed_ratio
    
    computed_ratio --> canvas_width
    computed_ratio --> canvas_height
    logical_size --> canvas_width
    logical_size --> canvas_height
    
    canvas_width --> css_size
    canvas_height --> css_size
    
    computed_ratio --> ctx_scale
    ctx_scale --> drawing_coords
    
    resize_observer --> pixel_ratio_changed
    pixel_ratio_changed -.triggers.-> canvas_width
```

**HiDPI Implementation Details:**

The `CanvasLayer` class manages pixel ratio through these mechanisms:

1. **Ratio Calculation** ([core/util/canvas.ts:109-124]()):
   - Defaults to `window.devicePixelRatio` (typically 2.0 on Retina)
   - Can be overridden via `settings.device_pixel_ratio`
   - Falls back to 1.0 if unavailable

2. **Canvas Scaling** ([core/util/canvas.ts:133-141]()):
   - Backing store: `canvas.width = logical_width * pixel_ratio`
   - CSS display: `canvas.style.width = logical_width + "px"`
   - Context transform: `ctx.scale(pixel_ratio, pixel_ratio)`

3. **Change Detection** ([core/util/canvas.ts:126-131]()):
   - `pixel_ratio_changed` flag set when ratio changes
   - Triggers canvas resize and repaint
   - Typically occurs when dragging window between displays

4. **Coordinate Space**:
   - Drawing code uses logical coordinates
   - Transform automatically scales to physical pixels
   - Ensures crisp rendering on high-DPI displays

**WebGL Pixel Ratio:**

WebGL rendering also respects pixel ratio ([canvas.ts:203-205]()):
```
webgl.canvas.width = this.pixel_ratio * width
webgl.canvas.height = this.pixel_ratio * height
```

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:109-141]()
- [bokehjs/src/lib/models/canvas/canvas.ts:148-172]()
- [bokehjs/src/lib/models/canvas/canvas.ts:203-205]()

## Integration with Plot Rendering

The canvas system integrates with `PlotView` to provide the rendering surface for all plot content.

**Canvas-Plot Integration Flow:**

```mermaid
graph TB
    subgraph "Plot Initialization"
        PlotView_init["PlotView.initialize()"]
        create_canvas["new Canvas({hidpi, output_backend})"]
        canvas_view["await build_view(canvas)"]
        set_plot_views["canvas_view.plot_views = [this]"]
    end
    
    subgraph "Layout and Sizing"
        update_layout["PlotView._update_layout()"]
        compute_layout["compute_layout()"]
        resize["CanvasView.resize()"]
        update_bbox["update_bbox()"]
    end
    
    subgraph "Rendering Cycle"
        repaint["PlotView.repaint()"]
        prepare_webgl["canvas.prepare_webgl(frame_box)"]
        paint_frame["_paint_frame(primary.ctx)"]
        clear_canvas["primary.ctx.clearRect()"]
        paint_background["Paint background"]
        paint_renderers["Paint all renderers"]
        blit_webgl["canvas.blit_webgl(primary.ctx)"]
        paint_overlays["_paint_overlays(overlays.ctx)"]
    end
    
    subgraph "Event Handling"
        ui_event_bus["canvas.ui_event_bus"]
        mouse_events["Mouse/Touch events"]
        tool_interaction["Tool event handlers"]
    end
    
    PlotView_init --> create_canvas
    create_canvas --> canvas_view
    canvas_view --> set_plot_views
    
    update_layout --> compute_layout
    compute_layout --> resize
    resize --> update_bbox
    
    repaint --> prepare_webgl
    prepare_webgl --> paint_frame
    paint_frame --> clear_canvas
    clear_canvas --> paint_background
    paint_background --> paint_renderers
    paint_renderers --> blit_webgl
    blit_webgl --> paint_overlays
    
    ui_event_bus --> mouse_events
    mouse_events --> tool_interaction
```

**Canvas Creation and Setup:**

During plot initialization ([plot_canvas.ts:361-362]()):
```
const {hidpi, output_backend} = this.model
this._canvas = new Canvas({hidpi, output_backend})
```

The canvas view is built and configured ([plot_canvas.ts:422-423]()):
```
this.canvas_view = this._element_views.get(this._canvas)
this.canvas_view.plot_views = [this]
```

**Painting Protocol:**

The `PlotView` controls rendering to canvas layers:

1. **Primary Layer** - Plot content ([plot_canvas.ts:886-928]()):
   - Frame background and outlines
   - All renderers (glyphs, annotations, axes)
   - WebGL content (if enabled)

2. **Overlays Layer** - Interaction UI ([plot_canvas.ts:930-952]()):
   - Selection boxes
   - Active tool overlays
   - Temporary interaction indicators

**Repainting Strategy:**

The plot uses a smart repaint system:
- `_invalidate_all`: Full repaint of all renderers
- `_invalidated_painters`: Set of specific renderers needing repaint
- `request_paint()`: Throttled repaint requests (60 FPS max)
- Layer isolation: Only dirty layers repaint

**Sources:**
- [bokehjs/src/lib/models/plots/plot_canvas.ts:361-362]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:419-423]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:234-265]()
- [bokehjs/src/lib/models/plots/plot_canvas.ts:842-952]()

## Export Functionality

The canvas system provides export capabilities through the `CanvasLayer` class, supporting both PNG and SVG output formats.

**Export Architecture:**

| Format | Backend Used | Method | Output |
|--------|-------------|---------|--------|
| PNG | Canvas 2D or WebGL → Canvas 2D | `to_blob()` | Blob (image/png) |
| PNG | Canvas 2D | `to_data_url()` | Data URL string |
| SVG | SVG backend | Direct access | SVG markup |

**Export Implementation:**

The `CanvasLayer` provides two export methods ([canvas.ts:68-89]()):

```
async to_blob(): Promise<Blob>
  - canvas.toBlob() with "image/png" MIME type
  - Returns Promise<Blob> for download/upload

to_data_url(): string
  - canvas.toDataURL() 
  - Returns data URL for embedding
```

**Plot Export Process:**

When exporting a plot ([layout_dom.ts:581-606]()):
1. Create temporary `CanvasLayer` with target backend
2. Render all child views to the layer
3. For WebGL: blit to Canvas 2D before export
4. Call appropriate export method
5. Return `CanvasLayer` for further processing

**SVG Export Specifics:**

For SVG export, the `SVGRenderingContext2D` can directly return the `<svg>` element:
- No rasterization occurs
- Vector output preserves scalability
- Text remains editable
- File size depends on complexity

**Sources:**
- [bokehjs/src/lib/core/util/canvas.ts:68-89]()
- [bokehjs/src/lib/models/layouts/layout_dom.ts:581-606]()
- [bokehjs/src/lib/core/util/svg.ts:287-305]()

---

