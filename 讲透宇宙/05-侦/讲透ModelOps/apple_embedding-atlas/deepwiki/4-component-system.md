<!-- source: DeepWiki mcp.deepwiki.com · repo apple/embedding-atlas · page 4 Component System · fetched 2026-11-28 -->

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte](packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte)
- [packages/component/src/lib/embedding_view/labels.ts](packages/component/src/lib/embedding_view/labels.ts)
- [packages/component/src/lib/viewport_utils.ts](packages/component/src/lib/viewport_utils.ts)
- [packages/viewer/src/charts/basic/types.ts](packages/viewer/src/charts/basic/types.ts)
- [packages/viewer/src/charts/chart_types.ts](packages/viewer/src/charts/chart_types.ts)

</details>



The Component System provides the visualization component library that powers Embedding Atlas. It consists of reusable Svelte components organized into a registry-based architecture, with the core `EmbeddingViewImpl` component handling GPU-accelerated rendering of embedding visualizations. This system includes chart types, layout managers, viewport controls, and label placement algorithms.

For information about the rendering pipeline and GPU shaders, see [Rendering Pipeline](#3.6). For data integration patterns, see [Data Integration with Mosaic](#4.5). For the application-level structure, see [Viewer Application](#4.4).

## Component Architecture

The component system is organized into distinct layers that work together to provide a complete visualization experience. Components are registered in a centralized registry and instantiated based on specification objects.

### Component Layer Hierarchy

```mermaid
graph TB
    subgraph "Application Container"
        Viewer["Viewer.svelte<br/>Application root"]
    end
    
    subgraph "Layout Layer"
        Dashboard["Dashboard Layout<br/>Grid-based panels"]
        ListLayout["List Layout<br/>Vertical stacking"]
    end
    
    subgraph "Chart Type Layer"
        ChartRegistry["Chart Registry<br/>chartTypes: Record<string, Component>"]
        Embedding["Embedding<br/>type: 'embedding'"]
        CountPlot["CountPlot<br/>type: 'count-plot'"]
        ChartSpec["Chart<br/>Mosaic-based charts"]
        Table["Table<br/>type: 'table'"]
        Builder["Builder<br/>type: 'builder'"]
    end
    
    subgraph "Core Visualization"
        EmbeddingViewImpl["EmbeddingViewImpl.svelte<br/>Props<Selection> interface"]
        ViewportMgmt["Viewport<br/>viewport_utils.ts"]
        LabelSystem["Label Layout<br/>labels.ts"]
        TooltipContainer["TooltipContainer<br/>Tooltip positioning"]
    end
    
    subgraph "Renderer Interface"
        RendererInterface["EmbeddingRenderer<br/>interface"]
        WebGPU["EmbeddingRendererWebGPU"]
        WebGL2["EmbeddingRendererWebGL2"]
    end
    
    Viewer --> Dashboard
    Viewer --> ListLayout
    Dashboard --> ChartRegistry
    ListLayout --> ChartRegistry
    ChartRegistry --> Embedding
    ChartRegistry --> CountPlot
    ChartRegistry --> ChartSpec
    ChartRegistry --> Table
    ChartRegistry --> Builder
    Embedding --> EmbeddingViewImpl
    EmbeddingViewImpl --> ViewportMgmt
    EmbeddingViewImpl --> LabelSystem
    EmbeddingViewImpl --> TooltipContainer
    EmbeddingViewImpl --> RendererInterface
    RendererInterface --> WebGPU
    RendererInterface --> WebGL2
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:1-839](), [packages/viewer/src/charts/chart_types.ts:1-382]()

## Chart Type Registry

The chart system uses a centralized registry pattern where chart components are registered with string identifiers. The registry maps chart type strings to Svelte component implementations and configuration options.

### Registry Implementation

The registry maintains three data structures:

| Data Structure | Type | Purpose |
|---|---|---|
| `chartTypes` | `Record<string, ChartComponent>` | Maps type strings to component classes |
| `chartTypeOptions` | `Record<string, ChartTypeOptions>` | Stores per-type configuration options |
| `chartBuilders` | `ChartBuilderDescription[]` | Array of builder definitions for chart creation UI |

```mermaid
graph LR
    subgraph "Registration Functions"
        RegisterType["registerChartType()<br/>chart_types.ts:38-41"]
        RegisterBuilder["registerChartBuilder()<br/>chart_types.ts:43-45"]
    end
    
    subgraph "Registry Storage"
        TypesMap["chartTypes<br/>Record<string, ChartComponent>"]
        OptionsMap["chartTypeOptions<br/>Record<string, ChartTypeOptions>"]
        BuildersArray["chartBuilders<br/>ChartBuilderDescription[]"]
    end
    
    subgraph "Lookup Functions"
        FindComponent["findChartComponent()<br/>chart_types.ts:47-59"]
        FindOptions["findChartTypeOptions()<br/>chart_types.ts:61-73"]
        GetBuilders["chartBuilderDescriptions()<br/>chart_types.ts:75-77"]
    end
    
    RegisterType --> TypesMap
    RegisterType --> OptionsMap
    RegisterBuilder --> BuildersArray
    TypesMap --> FindComponent
    OptionsMap --> FindOptions
    BuildersArray --> GetBuilders
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:34-77]()

### Registered Chart Types

The system includes eight built-in chart types registered at module initialization:

| Type String | Component | Supports Edit Mode | Description |
|---|---|---|---|
| `"builder"` | `Builder` | No | Interactive chart creation UI |
| `"count-plot"` | `CountPlot` | No | Categorical frequency distribution |
| `"embedding"` | `Embedding` | No | 2D embedding scatter plot |
| `"predicates"` | `Predicates` | No | SQL predicate filter editor |
| `"table"` | `Table` | No | Tabular data display |
| `"markdown"` | `Markdown` | Yes | Markdown content renderer |
| `"content-viewer"` | `ContentViewer` | No | Field content display for selected point |
| (no type) | `Chart` | No | Generic Mosaic-based chart (default) |

**Sources:** [packages/viewer/src/charts/chart_types.ts:80-88]()

### Chart Type Specifications

Each chart type defines a TypeScript interface for its specification:

```mermaid
graph TB
    subgraph "Specification Types"
        CountPlotSpec["CountPlotSpec<br/>basic/types.ts:5-31"]
        EmbeddingSpec["EmbeddingSpec<br/>embedding/types.ts"]
        PredicatesSpec["PredicatesSpec<br/>basic/types.ts:33-37"]
        MarkdownSpec["MarkdownSpec<br/>basic/types.ts:39-43"]
        ContentViewerSpec["ContentViewerSpec<br/>basic/types.ts:45-49"]
        TableSpec["TableSpec<br/>table/types.ts"]
        ChartSpec["ChartSpec<br/>spec/spec.ts"]
    end
    
    subgraph "Spec Fields"
        Type["type: string<br/>Chart type identifier"]
        Title["title?: string<br/>Display title"]
        Data["data: object<br/>Data field mappings"]
        Config["...type-specific config"]
    end
    
    CountPlotSpec --> Type
    CountPlotSpec --> Title
    CountPlotSpec --> Data
    CountPlotSpec --> Config
```

**Sources:** [packages/viewer/src/charts/basic/types.ts:1-50]()

#### CountPlotSpec Structure

```typescript
interface CountPlotSpec {
  type: "count-plot";
  title?: string;
  data: {
    field: SQLField;        // The data field to plot
    isList?: boolean;       // If field contains list[str] data
  };
  limit?: number;           // Max categories to show (default 10)
  labels?: "%" | "#" | "#/#";  // Labeling method
  order?: "total-descending" | "total-ascending" | 
          "selected-descending" | "selected-ascending" | 
          "alphabetical" | string[];
}
```

**Sources:** [packages/viewer/src/charts/basic/types.ts:5-31]()

## Core Visualization Component

The `EmbeddingViewImpl` component serves as the primary visualization component for embedding scatter plots. It handles rendering, interaction, viewport management, label placement, and selection state.

### Component Interface

The component accepts a generic `Props<Selection>` interface where `Selection` extends `SelectionBase`:

```mermaid
graph TB
    subgraph "Props Interface"
        Data["data<br/>x, y: Float32Array<br/>category: Uint8Array | null"]
        Display["Display Properties<br/>width, height, pixelRatio<br/>theme, config"]
        Interaction["Interaction State<br/>tooltip, selection<br/>rangeSelection"]
        Viewport["Viewport State<br/>defaultViewportState<br/>viewportState"]
        Queries["Query Functions<br/>querySelection<br/>queryClusterLabels"]
        Callbacks["Event Callbacks<br/>onViewportState<br/>onTooltip, onSelection"]
        Custom["Custom Components<br/>customTooltip<br/>customOverlay"]
    end
    
    subgraph "Component State"
        Renderer["renderer: EmbeddingRenderer | null"]
        ClusterLabels["clusterLabels: LabelWithPlacement[]"]
        SelectionMode["selectionMode: 'marquee' | 'lasso' | 'none'"]
        Canvas["canvas: HTMLCanvasElement | null"]
    end
    
    Data --> Renderer
    Display --> Renderer
    Viewport --> Renderer
    Interaction --> ClusterLabels
    Queries --> ClusterLabels
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:3-33]()

### Props Interface Definition

The `Props<Selection>` interface defines 26 parameters:

| Category | Props | Type |
|---|---|---|
| **Data** | `data` | `{ x: Float32Array, y: Float32Array, category: Uint8Array \| null }` |
| | `categoryCount` | `number` |
| | `categoryColors` | `string[] \| null` |
| | `totalCount` | `number \| null` |
| | `maxDensity` | `number \| null` |
| **Display** | `width`, `height` | `number` |
| | `pixelRatio` | `number` |
| | `theme` | `ThemeConfig \| null` |
| | `config` | `EmbeddingViewConfig \| null` |
| **Labels** | `labels` | `Label[] \| null` |
| | `queryClusterLabels` | `(clusters: Rectangle[][]) => Promise<(string \| null)[]> \| null` |
| **Interaction** | `tooltip` | `Selection \| null` |
| | `selection` | `Selection[] \| null` |
| | `rangeSelection` | `Rectangle \| Point[] \| null` |
| | `querySelection` | `(x: number, y: number, unitDistance: number) => Promise<Selection \| null> \| null` |
| **Viewport** | `defaultViewportState` | `ViewportState \| null` |
| | `viewportState` | `ViewportState \| null` |
| **Callbacks** | `onViewportState` | `(value: ViewportState) => void \| null` |
| | `onTooltip` | `(value: Selection \| null) => void \| null` |
| | `onSelection` | `(value: Selection[] \| null) => void \| null` |
| | `onRangeSelection` | `(value: Rectangle \| Point[] \| null) => void \| null` |
| **Customization** | `customTooltip` | `CustomComponent<HTMLDivElement, { tooltip: Selection }> \| null` |
| | `customOverlay` | `CustomComponent<HTMLDivElement, { proxy: OverlayProxy }> \| null` |
| **Cache** | `cache` | `Cache \| null` |

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:3-33]()

### Renderer Initialization

The component initializes either a WebGPU or WebGL2 renderer based on browser capabilities:

```mermaid
graph TB
    OnMount["onMount()<br/>line 383"]
    CheckWebGPU["isWebGPUAvailable()<br/>line 387"]
    SetupWebGPU["setupWebGPURenderer()<br/>line 325-373"]
    SetupWebGL["setupWebGLRenderer()<br/>line 301-323"]
    
    CreateWebGPU["Create WebGPU Context<br/>navigator.gpu.requestAdapter()<br/>line 333-336"]
    RequestDevice["Request Device<br/>adapter.requestDevice()<br/>line 350"]
    ConfigureCanvas["Configure Canvas<br/>context.configure()<br/>line 363-367"]
    RendererWebGPU["new EmbeddingRendererWebGPU<br/>line 369"]
    
    CreateWebGL["Create WebGL2 Context<br/>canvas.getContext('webgl2')<br/>line 305"]
    EnableExtensions["Enable Extensions<br/>EXT_color_buffer_float<br/>EXT_float_blend<br/>line 306-308"]
    RendererWebGL["new EmbeddingRendererWebGL2<br/>line 309"]
    
    OnMount --> CheckWebGPU
    CheckWebGPU -->|Available| SetupWebGPU
    CheckWebGPU -->|Unavailable| SetupWebGL
    SetupWebGPU --> CreateWebGPU
    CreateWebGPU --> RequestDevice
    RequestDevice --> ConfigureCanvas
    ConfigureCanvas --> RendererWebGPU
    SetupWebGL --> CreateWebGL
    CreateWebGL --> EnableExtensions
    EnableExtensions --> RendererWebGL
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:301-393]()

### Interaction Handling

The component implements three interaction modes:

```mermaid
graph TB
    InteractionHandler["interactionHandler<br/>@embedding-atlas/utils<br/>line 718-722"]
    
    OnClick["onClick()<br/>line 503-530"]
    OnDrag["onDrag()<br/>line 431-501"]
    OnHover["onHover()<br/>line 547-555"]
    OnWheel["onWheel()<br/>line 405-410"]
    
    InteractionHandler --> OnClick
    InteractionHandler --> OnDrag
    InteractionHandler --> OnHover
    InteractionHandler --> OnWheel
    
    subgraph "Drag Modes"
        Pan["Pan Mode<br/>Update viewport position<br/>line 483-499"]
        Marquee["Marquee Mode<br/>Rectangle selection<br/>line 448-465"]
        Lasso["Lasso Mode<br/>Polygon selection<br/>line 467-481"]
    end
    
    subgraph "Click Actions"
        ToggleSelection["Toggle Selection<br/>Shift/Ctrl/Meta modifier<br/>line 512-523"]
        SetSingleSelection["Set Single Selection<br/>No modifier<br/>line 524-527"]
        ClearSelection["Clear Selection<br/>Click empty space<br/>line 509-510"]
    end
    
    OnDrag --> Pan
    OnDrag --> Marquee
    OnDrag --> Lasso
    OnClick --> ToggleSelection
    OnClick --> SetSingleSelection
    OnClick --> ClearSelection
    OnWheel --> ZoomAtPoint["onZoom()<br/>Scale viewport<br/>line 412-429"]
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:405-570]()

### Viewing Parameter Calculation

The `viewingParameters` function computes rendering parameters based on density and zoom level:

```mermaid
graph LR
    subgraph "Inputs"
        MaxDensity["maxDensity<br/>Total point density"]
        MinDensity["minimumDensity<br/>Threshold value"]
        Scale["scale<br/>Current zoom level"]
        ViewDimensions["pixelWidth<br/>pixelHeight<br/>pixelRatio"]
        UserPointSize["userPointSize<br/>Manual override"]
    end
    
    subgraph "Calculations"
        PointDensity["maxPointDensity<br/>Density per CSS pixel<br/>line 54-56"]
        ThresholdCalc["threshold<br/>Scale where density = minDensity<br/>line 61"]
        Factor["factor<br/>Interpolation value [-1, 1]<br/>line 65"]
        PointSizeCalc["pointSize<br/>Automatic or manual<br/>line 67-75"]
    end
    
    subgraph "Outputs"
        DensityScaler["densityScaler<br/>line 58"]
        DensityAlpha["densityAlpha<br/>line 77"]
        PointsAlpha["pointsAlpha<br/>line 78"]
        PointSize["pointSize<br/>line 84"]
        PointAlpha["pointAlpha: 0.7<br/>line 85"]
        ContoursAlpha["contoursAlpha<br/>line 83"]
        DensityBandwidth["densityBandwidth: 20<br/>line 87"]
    end
    
    MaxDensity --> PointDensity
    Scale --> PointDensity
    ViewDimensions --> PointDensity
    PointDensity --> ThresholdCalc
    MinDensity --> ThresholdCalc
    ThresholdCalc --> Factor
    Scale --> Factor
    Factor --> DensityAlpha
    Factor --> PointsAlpha
    UserPointSize --> PointSizeCalc
    PointDensity --> PointSizeCalc
    ViewDimensions --> PointSizeCalc
    PointSizeCalc --> PointSize
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:44-89]()

## Viewport Management

The `Viewport` class handles coordinate system transformations between data coordinates and screen pixels. It maintains an affine transformation matrix and provides efficient conversion functions.

### Viewport Class Structure

```mermaid
graph TB
    subgraph "Viewport Class"
        Constructor["constructor()<br/>viewport_utils.ts:17-22"]
        UpdateCoeffs["updateCoefficients()<br/>line 31-45"]
    end
    
    subgraph "State"
        ViewportState["viewport: ViewportState<br/>x, y, scale"]
        Dimensions["width, height: number"]
        Matrix["_matrix: Matrix3<br/>Affine transform"]
        Coefficients["_pixel_kx, _pixel_bx<br/>_pixel_ky, _pixel_by<br/>Linear coefficients"]
    end
    
    subgraph "Methods"
        GetMatrix["matrix(): Matrix3<br/>line 47-49"]
        GetScale["scale(): number<br/>line 51-53"]
        PixelLocation["pixelLocation(x, y)<br/>line 55-57"]
        CoordinateAtPixel["coordinateAtPixel(px, py)<br/>line 59-61"]
        PixelLocationFunction["pixelLocationFunction()<br/>line 63-69"]
        CoordinateAtPixelFunction["coordinateAtPixelFunction()<br/>line 71-77"]
    end
    
    Constructor --> UpdateCoeffs
    ViewportState --> UpdateCoeffs
    Dimensions --> UpdateCoeffs
    UpdateCoeffs --> Matrix
    UpdateCoeffs --> Coefficients
    Matrix --> GetMatrix
    Coefficients --> GetScale
    Coefficients --> PixelLocation
    Coefficients --> CoordinateAtPixel
    Coefficients --> PixelLocationFunction
    Coefficients --> CoordinateAtPixelFunction
```

**Sources:** [packages/component/src/lib/viewport_utils.ts:1-79]()

### Coordinate Transformation

The viewport implements aspect-ratio-aware coordinate transformations:

| Operation | Formula | Line Reference |
|---|---|---|
| **Matrix Coefficients** | `sx = scale * (height/width if width < height else 1)` | [viewport_utils.ts:33-38]() |
| | `sy = scale * (width/height if height < width else 1)` | |
| **Pixel X** | `px = x * _pixel_kx + _pixel_bx` | [viewport_utils.ts:56]() |
| | `where _pixel_kx = (sx * width) / 2` | [viewport_utils.ts:41]() |
| | `_pixel_bx = ((−x*sx + 1) * width) / 2` | [viewport_utils.ts:42]() |
| **Pixel Y** | `py = y * _pixel_ky + _pixel_by` | [viewport_utils.ts:56]() |
| | `where _pixel_ky = (−sy * height) / 2` | [viewport_utils.ts:43]() |
| | `_pixel_by = ((−y*sy + 1) * height) / 2` | [viewport_utils.ts:44]() |
| **Inverse X** | `x = (px − _pixel_bx) / _pixel_kx` | [viewport_utils.ts:60]() |
| **Inverse Y** | `y = (py − _pixel_by) / _pixel_ky` | [viewport_utils.ts:60]() |

**Sources:** [packages/component/src/lib/viewport_utils.ts:31-77]()

### ViewportState Type

The `ViewportState` type represents the canonical viewport configuration:

```typescript
interface ViewportState {
  x: number;      // X coordinate of viewport center
  y: number;      // Y coordinate of viewport center
  scale: number;  // Zoom scale factor
}
```

This state is used throughout the system for viewport synchronization and is passed to renderers, label layout algorithms, and cluster generation functions.

**Sources:** [packages/component/src/lib/utils.ts](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:24]()

## Label System

The label system generates, layouts, and displays text labels for clusters in the embedding space. It implements hierarchical visibility based on zoom level to prevent label overcrowding.

### Label Generation Pipeline

```mermaid
graph TB
    subgraph "Cluster Detection"
        GenerateClusters["generateClusters()<br/>line 572-604"]
        DensityMap["renderer.densityMap()<br/>1000x1000 resolution<br/>line 578"]
        FindClusters["findClusters()<br/>worker/index.js<br/>line 579"]
        FilterClusters["Filter by density threshold<br/>default: 0.005<br/>line 603"]
    end
    
    subgraph "Label Assignment"
        QueryLabels["queryClusterLabels()<br/>User-provided function<br/>line 631"]
        AssignLabels["Assign labels to clusters<br/>line 632-635"]
    end
    
    subgraph "Label Layout"
        LayoutLabels["layoutLabels()<br/>labels.ts:17-65"]
        MeasureText["measureText()<br/>Calculate bounds<br/>line 31-37"]
        DynamicPlacement["dynamicLabelPlacement()<br/>worker/index.js<br/>line 55"]
    end
    
    subgraph "Label Structure"
        InputLabel["Label<br/>x, y, text<br/>priority, level"]
        LabelWithPlacement["LabelWithPlacement<br/>fontSize, bounds<br/>coordinate, placement<br/>minScale, maxScale"]
    end
    
    GenerateClusters --> DensityMap
    DensityMap --> FindClusters
    FindClusters --> FilterClusters
    FilterClusters --> QueryLabels
    QueryLabels --> AssignLabels
    AssignLabels --> LayoutLabels
    LayoutLabels --> MeasureText
    MeasureText --> DynamicPlacement
    InputLabel --> LayoutLabels
    LayoutLabels --> LabelWithPlacement
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-667](), [packages/component/src/lib/embedding_view/labels.ts:1-66]()

### Label Type Definitions

```typescript
// Input label specification
interface Label {
  x: number;              // X coordinate in data space
  y: number;              // Y coordinate in data space
  text: string;           // Label text (may contain \n)
  priority: number;       // Higher priority labels shown first
  level?: number;         // Hierarchy level (0 = top level)
}

// Label with computed placement
interface LabelWithPlacement {
  text: string;
  fontSize: number;       // 14 for level 0, 12 for level 1+
  bounds: Rectangle;      // Bounding box in data coordinates
  locationAtZero: Point;
  coordinate: Point;
  placement: {
    minScale: number;     // Minimum zoom to show label
    maxScale: number;     // Maximum zoom to show label
  } | null;
}
```

**Sources:** [packages/component/src/lib/embedding_view/types.ts](), [packages/component/src/lib/embedding_view/labels.ts:8-15]()

### Cluster Generation

The `generateClusters` function performs density-based cluster detection:

| Step | Operation | Code Reference |
|---|---|---|
| 1. Render density map | Render 1000×1000 density map at specified bandwidth | [EmbeddingViewImpl.svelte:578]() |
| 2. Find connected regions | Call `findClusters()` to detect connected regions | [EmbeddingViewImpl.svelte:579]() |
| 3. Extract cluster properties | Compute mean position, sum density, boundary rectangles | [EmbeddingViewImpl.svelte:581-600]() |
| 4. Filter by threshold | Keep clusters with `sumDensity / maxDensity > threshold` | [EmbeddingViewImpl.svelte:603]() |

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:572-604]()

### Hierarchical Label Placement

Labels are assigned scale-dependent visibility ranges:

```mermaid
graph LR
    subgraph "Label Levels"
        Level0["Level 0<br/>fontSize: 14<br/>Top-level clusters"]
        Level1["Level 1<br/>fontSize: 12<br/>Sub-clusters"]
    end
    
    subgraph "Scale Ranges"
        MinScale["minScale = 1 / (threshold * 2^level * 1.2)<br/>level < maxLevel<br/>line 49"]
        MaxScale["maxScale = 1 / (threshold * 2^(level-1))<br/>level > minLevel<br/>line 50"]
        NoConstraint["null if level = minLevel or maxLevel<br/>line 49-50"]
    end
    
    subgraph "Visibility"
        Visible["Visible when:<br/>minScale ≤ currentScale ≤ maxScale<br/>EmbeddingViewImpl.svelte:764-765"]
    end
    
    Level0 --> MaxScale
    Level1 --> MinScale
    Level1 --> MaxScale
    MinScale --> Visible
    MaxScale --> Visible
```

**Sources:** [packages/component/src/lib/embedding_view/labels.ts:22-53](), [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:764-765]()

## Chart Builder System

The chart builder system provides an interactive UI for creating charts through a declarative description format. Builders define input fields and a creation function that generates chart specifications.

### ChartBuilderDescription Interface

```typescript
interface ChartBuilderDescription<Spec, T extends readonly UIElement[]> {
  icon: string;                    // Icon identifier
  description: string;             // User-facing description
  ui: T;                          // Array of UI element descriptions
  preview?: boolean;              // Show preview (default true)
  create: (                       // Chart creation function
    values: UIValues<T>,
    context: BuilderContext
  ) => Spec | undefined;
}
```

**Sources:** [packages/viewer/src/charts/builder/builder_description.ts]()

### Registered Chart Builders

The system includes 11 pre-registered chart builders:

```mermaid
graph TB
    subgraph "Statistical Charts"
        CountPlot["Count Plot Builder<br/>icon: 'chart-h-bar'<br/>Field → CountPlotSpec<br/>line 102-123"]
        Histogram["Histogram Builder<br/>icon: 'chart-stacked'<br/>Field + GroupField → ChartSpec<br/>line 125-133"]
        ECDF["eCDF Builder<br/>icon: 'chart-ecdf'<br/>Field → ChartSpec<br/>line 164-187"]
        BoxPlot["Box Plot Builder<br/>icon: 'chart-boxplot'<br/>XField + YField → ChartSpec<br/>line 228-280"]
    end
    
    subgraph "Relational Charts"
        LineChart["Line Chart Builder<br/>icon: 'chart-line'<br/>XField + YField → ChartSpec<br/>line 135-162"]
        Heatmap["Heatmap Builder<br/>icon: 'chart-heatmap'<br/>XField + YField → ChartSpec<br/>line 189-226"]
        Bubble["Bubble Chart Builder<br/>icon: 'chart-bubble'<br/>XField + YField + Color → ChartSpec<br/>line 282-317"]
    end
    
    subgraph "Specialized"
        EmbeddingBuilder["Embedding Builder<br/>icon: 'chart-embedding'<br/>XField + YField + Text → EmbeddingSpec<br/>line 319-339"]
        Predicates["Predicates Builder<br/>icon: 'chart-predicates'<br/>No fields → PredicatesSpec<br/>line 341-349"]
        Markdown["Markdown Builder<br/>icon: 'chart-markdown'<br/>Code → MarkdownSpec<br/>line 351-361"]
        ContentViewer["Content Viewer Builder<br/>icon: 'chart-content-viewer'<br/>Field → ContentViewerSpec<br/>line 363-373"]
    end
    
    subgraph "Advanced"
        CustomSpec["Custom Spec Builder<br/>icon: 'chart-spec'<br/>JSON → ChartSpec<br/>line 375-381"]
    end
```

**Sources:** [packages/viewer/src/charts/chart_types.ts:102-382]()

### Builder UI Element Types

Builders specify UI elements in the `ui` array:

| UI Element Type | Key | Description | Example |
|---|---|---|---|
| `field` | Field selector | Dropdown to select a data field with type constraints | `{ field: { key: "x", label: "Field", types: ["number"], required: true } }` |
| `code` | Code editor | Multi-line code input with syntax highlighting | `{ code: { key: "content", language: "markdown" } }` |
| `spec` | Spec editor | JSON editor for chart specifications | `{ spec: { key: "spec" } }` |

**Sources:** [packages/viewer/src/charts/builder/builder_description.ts]()

### Example: Histogram Builder

```typescript
registerChartBuilder({
  icon: "chart-stacked",
  description: "Create a histogram of a field",
  ui: [
    { field: { key: "x", label: "Field", types: ["number", "string"], required: true } },
    { field: { key: "color", label: "Group Field", types: ["number", "string"] } },
  ] as const,
  create: ({ x, color }): ChartSpec | undefined => histogramSpec(x.name, color?.name),
});
```

This builder:
1. Presents two field selectors (x required, color optional)
2. Constrains field types to numeric or string
3. Calls `histogramSpec()` to generate the chart specification

**Sources:** [packages/viewer/src/charts/chart_types.ts:125-133]()

## Component Lifecycle and Rendering

The component uses Svelte's reactive system to manage rendering lifecycle and state synchronization.

### Reactive Render Pipeline

```mermaid
graph TB
    subgraph "Props Changes"
        PropsChange["Props updated<br/>data, viewport, config, etc."]
    end
    
    subgraph "Effect Processing"
        EffectPre["$effect.pre(() => ...)<br/>line 247-280"]
        SetProps["renderer.setProps()<br/>line 248-264"]
        NeedsRender["needsRender flag<br/>returned by setProps()"]
        CheckLabels["Check if labels need update<br/>line 268-278"]
        UpdateLabels["updateLabels()<br/>line 276"]
    end
    
    subgraph "Render Scheduling"
        SetNeedsRender["setNeedsRender()<br/>line 295-299"]
        RequestFrame["requestAnimationFrame(render)<br/>line 297"]
        RenderFunc["render()<br/>line 282-292"]
    end
    
    subgraph "Render Execution"
        UpdateCanvas["Update canvas dimensions<br/>line 287-290"]
        RendererRender["renderer.render()<br/>line 291"]
    end
    
    PropsChange --> EffectPre
    EffectPre --> SetProps
    SetProps --> NeedsRender
    NeedsRender -->|true| CheckLabels
    CheckLabels --> UpdateLabels
    NeedsRender --> SetNeedsRender
    SetNeedsRender --> RequestFrame
    RequestFrame --> RenderFunc
    RenderFunc --> UpdateCanvas
    UpdateCanvas --> RendererRender
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:247-299]()

### State Synchronization

The component implements shallow equality checks to prevent unnecessary updates:

| State | Setter Function | Comparison | Line Reference |
|---|---|---|---|
| `viewportState` | `setViewportState()` | `deepEquals(viewportState, state)` | [EmbeddingViewImpl.svelte:180-186]() |
| `tooltip` | `setTooltip()` | `deepEquals(tooltip, newValue)` | [EmbeddingViewImpl.svelte:188-194]() |
| `selection` | `setSelection()` | `deepEquals(selection, newValue)` | [EmbeddingViewImpl.svelte:196-202]() |
| `rangeSelection` | `setRangeSelection()` | `deepEquals(rangeSelection, newValue)` | [EmbeddingViewImpl.svelte:204-210]() |

Each setter checks for equality before updating and invokes the corresponding `on*` callback.

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:180-210]()

## Tooltip System

The tooltip system manages hover popups with positioning logic to keep tooltips visible within the viewport.

### Tooltip Components

```mermaid
graph TB
    subgraph "Tooltip Container"
        TooltipContainer["TooltipContainer.svelte"]
        LocationProp["location: Point<br/>Screen coordinates"]
        AllowInteraction["allowInteraction: boolean<br/>Enable pointer events"]
        TargetHeight["targetHeight: number<br/>Hover target size"]
    end
    
    subgraph "Tooltip Content"
        CustomTooltip["customTooltip: CustomComponent<br/>User-provided renderer"]
        DefaultTooltip["DefaultTooltipRenderer<br/>Built-in renderer<br/>line 669-696"]
        TooltipData["tooltip: Selection<br/>Data to display"]
    end
    
    subgraph "Rendering"
        Position["Calculate position<br/>Keep within viewport"]
        RenderContent["Render content<br/>via CustomComponent"]
    end
    
    LocationProp --> Position
    TargetHeight --> Position
    Position --> TooltipContainer
    CustomTooltip --> RenderContent
    DefaultTooltip --> RenderContent
    TooltipData --> RenderContent
    RenderContent --> TooltipContainer
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:669-696](), [packages/component/src/lib/embedding_view/TooltipContainer.svelte]()

### Default Tooltip Renderer

The built-in tooltip renderer displays selection data:

```typescript
class DefaultTooltipRenderer {
  content: HTMLElement;
  
  constructor(target: HTMLElement, props: { 
    tooltip: Selection; 
    colorScheme: "light" | "dark"; 
    fontFamily: string 
  }) {
    // Create and style content div
    let content = document.createElement("div");
    this.content = content;
    this.update(props);
    target.appendChild(content);
  }

  update(props) {
    // Apply theme-specific styling
    // Display tooltip.text or JSON.stringify(tooltip)
  }
}
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:669-696]()

### Tooltip Throttling

Hover events are throttled to prevent excessive queries:

```typescript
let onHoverThrottle = throttleTooltip(
  async (pointer: CursorValue | null) => {
    let position = pointer ? localCoordinates(pointer) : null;
    if (selection != null && selection.length == 1) {
      // Show selection tooltip if hovering near selected point
      let cSelection = pointLocation(selection[0].x, selection[0].y);
      if (position != null && pointDistance(position, cSelection) < 10) {
        setTooltip(selection[0]);
      }
    } else {
      // Query for tooltip at hover position
      setTooltip(await selectionFromPoint(position));
    }
  },
  () => tooltip != null,  // Keep alive condition
);
```

**Sources:** [packages/component/src/lib/embedding_view/EmbeddingViewImpl.svelte:532-545]()

---

