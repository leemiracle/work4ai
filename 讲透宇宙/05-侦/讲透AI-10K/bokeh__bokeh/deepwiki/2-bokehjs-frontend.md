<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 2 BokehJS Frontend · fetched 2026-11-19 -->

# BokehJS Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bokehjs/make/main.ts](bokehjs/make/main.ts)
- [bokehjs/make/package.json](bokehjs/make/package.json)
- [bokehjs/make/paths.ts](bokehjs/make/paths.ts)
- [bokehjs/make/task.ts](bokehjs/make/task.ts)
- [bokehjs/make/tasks/_util.ts](bokehjs/make/tasks/_util.ts)
- [bokehjs/make/tasks/clean.ts](bokehjs/make/tasks/clean.ts)
- [bokehjs/make/tasks/compiler.ts](bokehjs/make/tasks/compiler.ts)
- [bokehjs/make/tasks/default.ts](bokehjs/make/tasks/default.ts)
- [bokehjs/make/tasks/examples.ts](bokehjs/make/tasks/examples.ts)
- [bokehjs/make/tasks/index.ts](bokehjs/make/tasks/index.ts)
- [bokehjs/make/tasks/lint.ts](bokehjs/make/tasks/lint.ts)
- [bokehjs/make/tasks/scripts.ts](bokehjs/make/tasks/scripts.ts)
- [bokehjs/make/tasks/styles.ts](bokehjs/make/tasks/styles.ts)
- [bokehjs/make/tasks/test.ts](bokehjs/make/tasks/test.ts)
- [bokehjs/make/tasks/watch.ts](bokehjs/make/tasks/watch.ts)
- [bokehjs/package-lock.json](bokehjs/package-lock.json)
- [bokehjs/package.json](bokehjs/package.json)
- [bokehjs/src/compiler/build.ts](bokehjs/src/compiler/build.ts)
- [bokehjs/src/compiler/compile.ts](bokehjs/src/compiler/compile.ts)
- [bokehjs/src/compiler/compiler.ts](bokehjs/src/compiler/compiler.ts)
- [bokehjs/src/compiler/linker.ts](bokehjs/src/compiler/linker.ts)
- [bokehjs/src/compiler/main.ts](bokehjs/src/compiler/main.ts)
- [bokehjs/src/compiler/package.json](bokehjs/src/compiler/package.json)
- [bokehjs/src/compiler/styles.ts](bokehjs/src/compiler/styles.ts)
- [bokehjs/src/compiler/transforms.ts](bokehjs/src/compiler/transforms.ts)
- [bokehjs/src/compiler/tsconfig.ext.json](bokehjs/src/compiler/tsconfig.ext.json)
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
- [bokehjs/src/lib/package.json](bokehjs/src/lib/package.json)
- [bokehjs/src/server/package.json](bokehjs/src/server/package.json)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png](bokehjs/test/baselines/linux/Bug__in_issue_#14168__doesn't_allow_to_add_multiple_TileRenderer_instances_to_a_plot.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png](bokehjs/test/baselines/linux/Bug__in_issue_#14422__doesn't_allow_to_correctly_export_image_with_Legend_annotation_with_scaling.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png](bokehjs/test/baselines/linux/Bug__in_issue_#14458__doesn't_allow_to_update_layout_children_without_removing_them_from_DOM.png)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.blf)
- [bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png](bokehjs/test/baselines/linux/Bug__in_issue_#14602__doesn't_allow_to_correctly_export_plots_with_inner_plots.png)
- [bokehjs/test/devtools/baselines.ts](bokehjs/test/devtools/baselines.ts)
- [bokehjs/test/devtools/devtools.ts](bokehjs/test/devtools/devtools.ts)
- [bokehjs/test/devtools/index.js](bokehjs/test/devtools/index.js)
- [bokehjs/test/devtools/server.ts](bokehjs/test/devtools/server.ts)
- [bokehjs/test/devtools/server_home.html](bokehjs/test/devtools/server_home.html)
- [bokehjs/test/framework.ts](bokehjs/test/framework.ts)
- [bokehjs/test/globals.d.ts](bokehjs/test/globals.d.ts)
- [bokehjs/test/integration/regressions.ts](bokehjs/test/integration/regressions.ts)
- [bokehjs/test/package.json](bokehjs/test/package.json)
- [bokehjs/test/unit/core/dom.ts](bokehjs/test/unit/core/dom.ts)
- [bokehjs/test/unit/core/util/eq.ts](bokehjs/test/unit/core/util/eq.ts)
- [bokehjs/test/unit/core/util/templating.ts](bokehjs/test/unit/core/util/templating.ts)
- [bokehjs/test/unit/core/view.ts](bokehjs/test/unit/core/view.ts)
- [bokehjs/test/unit/models/callbacks/openurl.ts](bokehjs/test/unit/models/callbacks/openurl.ts)
- [bokehjs/test/unit/models/renderers/glyph_renderer.ts](bokehjs/test/unit/models/renderers/glyph_renderer.ts)
- [bokehjs/test/unit/models/ui/ui_element.ts](bokehjs/test/unit/models/ui/ui_element.ts)
- [bokehjs/test/unit/regressions.ts](bokehjs/test/unit/regressions.ts)
- [docs/CHANGELOG](docs/CHANGELOG)
- [src/bokeh/_sri/3.6.0.json](src/bokeh/_sri/3.6.0.json)
- [src/bokeh/_sri/3.8.0.json](src/bokeh/_sri/3.8.0.json)

</details>



**Purpose**: This document provides an overview of the BokehJS frontend library—the TypeScript/JavaScript component that renders interactive visualizations in web browsers. It covers the package structure, architecture patterns, core subsystems, and the connection to the Python backend.

**Scope**: This page focuses on the high-level architecture and organization of BokehJS. For detailed information about specific subsystems, see:
- Build system and compilation: [Build System](#2.1)
- Rendering pipeline and canvas management: [Rendering Pipeline](#2.2)
- Interactive tools and event handling: [Interaction and Tool System](#2.3)
- Layout engine and DOM management: [Layout System](#2.4)
- Testing infrastructure: [Testing Infrastructure](#2.5)

For information about the Python-JavaScript synchronization protocol, see [Architecture](#1.1).

## Package Structure

BokehJS is organized as an npm workspace with multiple internal packages that handle different concerns.

### Workspace Organization

```mermaid
graph TB
    Root["@bokeh/bokehjs<br/>(bokehjs/package.json)"]
    
    subgraph "Internal Packages"
        Make["@bokeh/make<br/>(make/package.json)<br/>Build orchestration"]
        Compiler["@bokeh/compiler<br/>(src/compiler/package.json)<br/>TS compilation & bundling"]
        Lib["@bokeh/lib<br/>(src/lib/package.json)<br/>Core implementation"]
        Server["@bokeh/server<br/>(src/server/package.json)<br/>Dev server"]
        Test["@bokeh/test<br/>(test/package.json)<br/>Test framework"]
    end
    
    subgraph "Runtime Dependencies"
        Preact["preact<br/>Reactive UI"]
        SlickGrid["@bokeh/slickgrid<br/>Table widget"]
        Numbro["@bokeh/numbro<br/>Number formatting"]
        Flatpickr["flatpickr<br/>Date picker"]
        Regl["regl<br/>WebGL wrapper"]
        MathJax["mathjax-full<br/>Math rendering"]
        Marked["marked<br/>Markdown"]
    end
    
    Root --> Make
    Root --> Compiler
    Root --> Lib
    Root --> Server
    Root --> Test
    
    Lib --> Preact
    Lib --> SlickGrid
    Lib --> Numbro
    Lib --> Flatpickr
    Lib --> Regl
    Lib --> MathJax
    Lib --> Marked
```

**Sources**: [bokehjs/package.json:1-69](), [bokehjs/make/package.json:1-36](), [bokehjs/src/compiler/package.json:1-27](), [bokehjs/src/lib/package.json:1-11](), [bokehjs/src/server/package.json:1-20](), [bokehjs/test/package.json:1-39]()

### Main Package Configuration

The root `package.json` defines BokehJS as version `3.9.0-dev.9` with the following key characteristics:

| Property | Value | Description |
|----------|-------|-------------|
| `main` | `build/js/lib/bokeh.js` | CommonJS entry point |
| `types` | `build/js/lib/bokeh.d.ts` | TypeScript definitions |
| `files` | `build/js/bokeh*.min.js`, `build/js/lib/**/*` | Published artifacts |
| `engines` | `node>=16.0`, `npm>=8.0` | Runtime requirements |

**Build Scripts**:
- `prepare`: Pre-build setup via [bokehjs/prepare.mjs]()
- `build`: Production build via `node make build`
- `dev-build`: Development build via `node make dev-build`

**Sources**: [bokehjs/package.json:1-69]()

## Architecture Overview

BokehJS follows a Model-View architecture where models define visualization structure and views handle rendering and interaction.

### Model-View Pattern

```mermaid
graph TB
    subgraph "Python Backend"
        PyModel["Python Model<br/>(HasProps)"]
        PyProperties["Properties<br/>(bokeh.core.properties)"]
        PyModel --> PyProperties
    end
    
    subgraph "JSON Protocol"
        Serialize["Serialization<br/>(util/serialization.py)"]
        DocJSON["Document JSON<br/>{defs, roots, version}"]
        PyModel --> Serialize
        Serialize --> DocJSON
    end
    
    subgraph "JavaScript Frontend"
        JSModel["Model<br/>(model.ts)<br/>HasProps subclass"]
        JSProperties["Properties<br/>(core/properties.ts)"]
        JSView["View<br/>(view.ts)<br/>Rendering logic"]
        
        DocJSON --> JSModel
        JSModel --> JSProperties
        JSModel --> JSView
    end
    
    subgraph "View Hierarchy"
        DOMView["DOMView<br/>(core/dom_view.ts)<br/>DOM management"]
        UIElementView["UIElementView<br/>(models/ui/ui_element.ts)<br/>UI components"]
        LayoutDOMView["LayoutDOMView<br/>(models/layouts/layout_dom.ts)<br/>Layout container"]
        RendererView["RendererView<br/>(models/renderers/renderer.ts)<br/>Canvas rendering"]
        
        JSView --> DOMView
        DOMView --> UIElementView
        UIElementView --> LayoutDOMView
        UIElementView --> RendererView
    end
    
    style JSModel fill:#ffcccc
    style JSView fill:#ccffcc
    style JSProperties fill:#ccccff
```

**Sources**: [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463](), [bokehjs/src/lib/models/renderers/renderer.ts:1-200](), [bokehjs/src/lib/core/dom_view.ts:1-150]()

### Core Class Hierarchy

The key base classes that define BokehJS's architecture:

**Model** ([model.ts]()):
- Base class for all model objects
- Manages properties and change events
- Handles serialization/deserialization

**View** ([core/view.ts]()):
- Base class for all view objects
- Manages lifecycle (initialize, render, remove)
- Connects to model signals

**DOMView** ([core/dom_view.ts:1-150]()):
- Extends `View` with DOM element management
- Handles CSS styles and classes
- Provides shadow DOM support

**UIElementView** ([models/ui/ui_element.ts]()):
- Base for user-facing UI components
- Manages bounding boxes and layout
- Provides resize observation

**LayoutDOMView** ([models/layouts/layout_dom.ts:29-463]()):
- Container for child elements
- Implements CSS-based layout
- Manages child view lifecycle

**RendererView** ([models/renderers/renderer.ts:1-200]()):
- Base for canvas-based rendering
- Integrates with coordinate systems
- Handles render levels (image, underlay, glyph, annotation, overlay)

**Sources**: [bokehjs/src/lib/core/view.ts](), [bokehjs/src/lib/core/dom_view.ts:1-150](), [bokehjs/src/lib/models/ui/ui_element.ts](), [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463](), [bokehjs/src/lib/models/renderers/renderer.ts:1-200]()

## Main Subsystems

BokehJS is organized into five major subsystems that work together to provide interactive visualizations.

### Subsystem Overview Diagram

```mermaid
graph TB
    subgraph "1. Build System"
        TSCompiler["TypeScript Compiler<br/>(compiler/compiler.ts)"]
        Linker["Module Linker<br/>(compiler/linker.ts)"]
        Transforms["AST Transforms<br/>(compiler/transforms.ts)"]
        
        TSCompiler --> Transforms
        Transforms --> Linker
    end
    
    subgraph "2. Rendering Pipeline"
        PlotView["PlotView<br/>(models/plots/plot_canvas.ts)<br/>Main orchestrator"]
        CanvasView["CanvasView<br/>(models/canvas/canvas.ts)<br/>Multi-backend canvas"]
        FrameView["CartesianFrameView<br/>(models/canvas/cartesian_frame.ts)<br/>Coordinate transforms"]
        GlyphRendererView["GlyphRendererView<br/>(models/renderers/glyph_renderer.ts)<br/>Data visualization"]
        
        PlotView --> CanvasView
        PlotView --> FrameView
        PlotView --> GlyphRendererView
    end
    
    subgraph "3. Interaction System"
        UIEvents["UIEventBus<br/>(core/ui_events.ts)<br/>Event routing"]
        HoverTool["HoverToolView<br/>(models/tools/inspectors/hover_tool.ts)<br/>Tooltip inspection"]
        PanTool["PanTool<br/>Pan navigation"]
        BoxSelectTool["BoxSelectTool<br/>Selection tool"]
        
        UIEvents --> HoverTool
        UIEvents --> PanTool
        UIEvents --> BoxSelectTool
    end
    
    subgraph "4. Layout System"
        LayoutEngine["Layout Engine<br/>(core/layout/*)<br/>Size computation"]
        BorderLayout["BorderLayout<br/>Plot panel arrangement"]
        GridLayout["Grid/Row/Column<br/>Container layouts"]
        
        LayoutEngine --> BorderLayout
        LayoutEngine --> GridLayout
    end
    
    subgraph "5. Testing Infrastructure"
        DevTools["DevTools Protocol Client<br/>(test/devtools/devtools.ts)<br/>Chrome control"]
        TestServer["Express Server<br/>(test/devtools/server.ts)<br/>Test page serving"]
        Baselines["Baseline System<br/>(test/devtools/baselines.ts)<br/>Visual regression"]
        
        DevTools --> TestServer
        DevTools --> Baselines
    end
    
    Linker --> PlotView
    GlyphRendererView --> HoverTool
    PlotView --> LayoutEngine
```

**Sources**: [bokehjs/src/lib/models/plots/plot_canvas.ts:85-1000](), [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:1-400](), [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts:1-800](), [bokehjs/test/devtools/devtools.ts:1-500]()

### Build System (Details in [Build System](#2.1))

The build system compiles TypeScript to JavaScript, applies AST transformations, and produces multiple bundle formats.

**Key Components**:
- `TypeScript Compiler` ([compiler/compiler.ts]()): Compiles `.ts` files to `.js`
- `AST Transforms` ([compiler/transforms.ts:1-400]()): `insert_class_name`, `relativize_modules`, `rename_exports`, `rewrite_deps`
- `Module Linker` ([compiler/linker.ts:1-900]()): Resolves dependencies, builds bundles, generates source maps
- `Task System` ([make/tasks/scripts.ts:1-200]()): Orchestrates build steps

**Output Artifacts**:
- `bokeh.esm.js` / `bokeh.esm.min.js`: ES module bundles
- `bokeh.js` / `bokeh.min.js`: CommonJS bundles
- `bokeh-widgets.js`, `bokeh-tables.js`, `bokeh-api.js`, `bokeh-gl.js`: Sub-bundles

**Sources**: [bokehjs/src/compiler/linker.ts:1-900](), [bokehjs/src/compiler/transforms.ts:1-400](), [bokehjs/make/tasks/scripts.ts:1-200]()

### Rendering Pipeline (Details in [Rendering Pipeline](#2.2))

The rendering pipeline manages canvas-based drawing with multiple backend support (Canvas 2D, WebGL, SVG).

**Key Components**:
- `PlotView` ([models/plots/plot_canvas.ts:85-1000]()): Main plot orchestrator, manages subviews and paint cycles
- `CanvasView` ([models/canvas/canvas.ts:1-200]()): Multi-backend canvas abstraction
- `CartesianFrameView`: Coordinate system and range management
- `GlyphRendererView` ([models/renderers/glyph_renderer.ts:56-400]()): Renders data glyphs with selection states

**Render Levels**:
1. `image`: Background images/tiles
2. `underlay`: Underlay renderers
3. `glyph`: Data glyphs
4. `annotation`: Annotations
5. `overlay`: Interactive overlays

**Sources**: [bokehjs/src/lib/models/plots/plot_canvas.ts:85-1000](), [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/models/renderers/glyph_renderer.ts:56-400]()

### Interaction System (Details in [Interaction and Tool System](#2.3))

Interactive tools handle user input and provide features like tooltips, panning, zooming, and selection.

**Key Components**:
- `UIEventBus` ([core/ui_events.ts]()): Routes DOM events to tools
- `HoverTool` ([models/tools/inspectors/hover_tool.ts:129-800]()): Implements tooltip inspection with hit-testing
- `PanTool`, `BoxZoomTool`, `WheelZoomTool`: Navigation tools
- `TapTool`, `BoxSelectTool`, `LassoSelectTool`: Selection tools

**Tooltip System**:
- Template parsing with `@field{format}` syntax
- Formatter system ([core/util/templating.ts:1-300]()): `basic`, `numeral`, `datetime`, `printf`, `raw`
- Custom formatters via `CustomJSHover`

**Sources**: [bokehjs/src/lib/models/tools/inspectors/hover_tool.ts:129-800](), [bokehjs/src/lib/core/util/templating.ts:1-300]()

### Layout System (Details in [Layout System](#2.4))

The layout system manages element sizing and positioning using a hybrid CSS/canvas approach.

**Key Components**:
- `LayoutDOMView` ([models/layouts/layout_dom.ts:29-463]()): Base class for layouts, manages child views
- `BorderLayout`: Arranges plot panels (above, below, left, right, center)
- `Row`, `Column`, `Grid`: Container layouts
- Sizing policies: `auto`, `fixed`, `fit`, `min`, `max`

**Layout Flow**:
1. `update_layout()`: Compute CSS styles from sizing policies
2. `measure_layout()`: Measure actual DOM sizes
3. `compute_layout()`: Run canvas layout algorithm
4. `after_layout()`: Apply computed sizes to DOM

**Sources**: [bokehjs/src/lib/models/layouts/layout_dom.ts:29-463]()

### Testing Infrastructure (Details in [Testing Infrastructure](#2.5))

BokehJS uses Chrome DevTools Protocol for integration testing with visual regression.

**Key Components**:
- `DevTools Client` ([test/devtools/devtools.ts:1-500]()): Controls headless Chrome via CDP
- `Test Server` ([test/devtools/server.ts:1-200]()): Serves test pages on port 5777
- `Baseline System` ([test/devtools/baselines.ts]()): Captures and compares `.blf` (state) and `.png` (screenshots)

**Test Flow**:
1. Start headless Chrome on port 9222
2. Start Express server on port 5777
3. Navigate to test pages
4. Execute tests via JavaScript evaluation
5. Capture state and screenshots
6. Compare against reference baselines

**Sources**: [bokehjs/test/devtools/devtools.ts:1-500](), [bokehjs/test/devtools/server.ts:1-200](), [bokehjs/make/tasks/test.ts:1-400]()

## Connection to Python Backend

BokehJS communicates with the Python backend through a JSON serialization protocol that maintains model synchronization.

### Serialization Protocol

```mermaid
graph LR
    subgraph "Python Side"
        PyDocument["Document<br/>(document.py)"]
        PyModel["Model<br/>(model.py)"]
        PyProp["Property<br/>(core/properties.py)"]
        Serializer["Serializer<br/>(util/serialization.py)"]
        
        PyDocument --> PyModel
        PyModel --> PyProp
        PyModel --> Serializer
    end
    
    subgraph "JSON Format"
        DocJSON["Document JSON"]
        ModelDef["Model Definition<br/>{type, name, id, attributes}"]
        PropertyRef["Property Reference<br/>{id: ref_id}"]
        
        Serializer --> DocJSON
        DocJSON --> ModelDef
        ModelDef --> PropertyRef
    end
    
    subgraph "JavaScript Side"
        Deserializer["Document.from_json<br/>(document/defs.ts)"]
        JSDocument["Document<br/>(document.ts)"]
        JSModel["Model<br/>(model.ts)"]
        JSProp["Property<br/>(core/properties.ts)"]
        
        DocJSON --> Deserializer
        Deserializer --> JSDocument
        JSDocument --> JSModel
        JSModel --> JSProp
    end
    
    style DocJSON fill:#ffcccc
```

**Document JSON Structure**:
```json
{
  "defs": [],
  "roots": [
    {
      "type": "object",
      "name": "Plot",
      "id": "1002",
      "attributes": {
        "renderers": [{id: "1005"}],
        "x_range": {id: "1008"},
        "x_scale": {id: "1010"}
      }
    }
  ],
  "title": "Bokeh Application",
  "version": "3.9.0"
}
```

**Property Synchronization**:
- Property types must match exactly between Python and JavaScript
- Default values must be identical
- Changes trigger events that propagate through the system
- The `defaults.json5` baseline ensures synchronization

**Sources**: [bokehjs/test/unit/regressions.ts:308-448]()

## Canvas Backends

BokehJS supports three rendering backends, abstracted through the `CanvasView` class.

### Backend Architecture

```mermaid
graph TB
    CanvasView["CanvasView<br/>(models/canvas/canvas.ts)"]
    
    subgraph "Backends"
        Canvas2D["Canvas 2D<br/>ctx.getContext('2d')"]
        WebGL["WebGL<br/>regl_wrapper"]
        SVG["SVG<br/>SVGRenderingContext2D"]
    end
    
    subgraph "Layers"
        PrimaryLayer["Primary Layer<br/>Plot content"]
        OverlayLayer["Overlay Layer<br/>Interaction UI"]
    end
    
    CanvasView --> Canvas2D
    CanvasView --> WebGL
    CanvasView --> SVG
    
    CanvasView --> PrimaryLayer
    CanvasView --> OverlayLayer
    
    Canvas2D --> PrimaryLayer
    WebGL --> PrimaryLayer
    SVG --> PrimaryLayer
```

**Backend Selection**:
- Controlled by `output_backend` property: `"canvas"`, `"webgl"`, or `"svg"`
- Canvas 2D: Standard HTML5 canvas, broadest compatibility
- WebGL: High-performance rendering via `regl` wrapper, limited to supported glyphs
- SVG: Vector output for export, exact pixel rendering

**WebGL Initialization** ([models/canvas/canvas.ts:35-62]()):
```
async function init_webgl(): Promise<WebGLState | null>
- Creates hidden global WebGL canvas
- Initializes regl wrapper with extensions check
- Returns {canvas, regl_wrapper} or null if unavailable
```

**Layer System**:
- Each canvas maintains multiple `CanvasLayer` instances
- Layers composite final output
- Separate layers for content and overlay prevent full repaints

**Sources**: [bokehjs/src/lib/models/canvas/canvas.ts:1-200](), [bokehjs/src/lib/core/util/svg.ts:1-1000]()

## DOM and Style Management

BokehJS uses a shadow DOM approach with CSS-in-JS for style isolation.

### Style System

```mermaid
graph TB
    subgraph "Style Sources"
        GlobalCSS["Global CSS<br/>(styles/*.css)"]
        InlineSheet["InlineStyleSheet<br/>(core/dom.ts)"]
        ComputedSheet["Computed Styles<br/>Generated at runtime"]
    end
    
    subgraph "View Styling"
        DOMView["DOMView<br/>Base view class"]
        StyleSheets["stylesheets()<br/>Returns StyleSheetLike[]"]
        ShadowRoot["Shadow DOM<br/>this.shadow_el"]
        
        DOMView --> StyleSheets
        StyleSheets --> ShadowRoot
    end
    
    GlobalCSS --> StyleSheets
    InlineSheet --> StyleSheets
    ComputedSheet --> StyleSheets
    
    subgraph "CSS Application"
        ClassList["ClassList<br/>CSS class management"]
        ApplyStyles["apply_styles<br/>(core/css.ts)"]
        
        ShadowRoot --> ClassList
        ShadowRoot --> ApplyStyles
    end
```

**DOM Creation Utilities** ([core/dom.ts:34-119]()):
- `div()`, `span()`, `canvas()`, etc.: Create typed DOM elements
- `create_element()`: Generic element factory
- Attribute handling: `class`, `style`, `data`, `aria-*`, `role`

**Style Isolation**:
- Each view has a shadow root via `attachShadow({mode: "open"})`
- Styles scoped to shadow root don't leak to parent document
- Global stylesheets loaded once per view

**CSS-in-JS Pattern**:
- TypeScript CSS modules compiled to JavaScript objects
- Runtime injection into shadow DOM
- Type-safe CSS property access

**Sources**: [bokehjs/src/lib/core/dom.ts:1-600](), [bokehjs/src/lib/core/dom_view.ts:1-150]()

## Development Workflow

### Building BokehJS

```bash
# Full production build
npm run build

# Development build (faster, no minification)
npm run dev-build

# Watch mode for incremental compilation
node make watch
```

### Task System

The custom `make` system ([make/main.ts]()) provides granular control:

```bash
# Compile TypeScript only
node make scripts:compile

# Bundle JavaScript
node make scripts:bundle

# Run tests
node make test:unit
node make test:integration

# Lint code
node make lint
```

**Common Tasks**:
- `scripts:compile`: TypeScript → JavaScript
- `scripts:bundle`: Link modules → bundles
- `styles:compile`: LESS → CSS
- `test:codebase`: Code quality checks
- `test:unit`: Unit tests
- `test:integration`: Browser integration tests

**Sources**: [bokehjs/make/tasks/scripts.ts:1-200](), [bokehjs/make/tasks/test.ts:1-400]()

### Key File Locations

| Path | Purpose |
|------|---------|
| `bokehjs/src/lib/` | Core library implementation |
| `bokehjs/src/lib/models/` | Model definitions (plots, glyphs, tools) |
| `bokehjs/src/lib/core/` | Core utilities (properties, layout, DOM) |
| `bokehjs/src/compiler/` | Build system compiler |
| `bokehjs/make/` | Build orchestration |
| `bokehjs/test/` | Test framework and suites |
| `bokehjs/build/js/` | Compiled JavaScript output |
| `bokehjs/build/css/` | Compiled CSS output |

**Sources**: [bokehjs/package.json:23-34]()

## Extension Points

BokehJS provides several mechanisms for extending functionality without modifying core code.

### Custom Models

Developers can create custom models by:
1. Subclassing existing model classes in TypeScript
2. Compiling with the BokehJS compiler
3. Loading via `bokeh.models.register` in Python

**Example Pattern**:
```typescript
// my_extension.ts
import {UIElement, UIElementView} from "@bokehjs/models/ui/ui_element"

export class MyCustomView extends UIElementView {
  // Implementation
}

export namespace MyCustom {
  export type Attrs = p.AttrsOf<Props>
  export type Props = UIElement.Props & {
    custom_prop: p.Property<string>
  }
}

export class MyCustom extends UIElement {
  properties: MyCustom.Props
  __view_type__: MyCustomView
  
  static __module__ = "my_extension"
  
  static {
    this.prototype.default_view = MyCustomView
    this.define<MyCustom.Props>({
      custom_prop: [String, "default"],
    })
  }
}
```

**Sources**: [bokehjs/test/unit/regressions.ts:95-104]()

### Custom Formatters

The tooltip system supports custom formatters via `CustomJSHover`:

```python
from bokeh.models import CustomJSHover

formatter = CustomJSHover(code="""
    return value.toFixed(2) + " units"
""")
```

**Built-in Formatters** ([core/util/templating.ts:28-34]()):
- `raw`: ToString without formatting
- `basic`: Automatic number formatting
- `numeral`: Numbro.js formatting
- `datetime`: Timezone-aware date formatting
- `printf`: C-style printf formatting

**Sources**: [bokehjs/src/lib/core/util/templating.ts:1-300]()

### WebGL Glyphs

High-performance glyphs can use WebGL via the `regl` wrapper:

**Requirements**:
- Implement `_render()` method using REGL commands
- Declare support via `use_regl` property
- Handle data transformations for GPU

**Sources**: [bokehjs/src/lib/models/canvas/canvas.ts:35-62]()

---

