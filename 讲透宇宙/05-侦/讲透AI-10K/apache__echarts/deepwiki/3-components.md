<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 3 Components · fetched 2026-11-19 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/marker/MarkerView.ts](src/component/marker/MarkerView.ts)
- [src/component/timeline/SliderTimelineModel.ts](src/component/timeline/SliderTimelineModel.ts)
- [src/component/timeline/TimelineModel.ts](src/component/timeline/TimelineModel.ts)
- [src/component/title/install.ts](src/component/title/install.ts)
- [src/view/Component.ts](src/view/Component.ts)

</details>



Components in ECharts are interactive and visual elements that enhance chart functionality beyond basic data visualization. They include tooltips, legends, axes, data zoom controls, geographic visualizations, label systems, timelines, and UI toolboxes. These components integrate with the core ECharts instance and coordinate with chart types to provide rich user interactions and enhanced visual presentation.

For information about the core ECharts instance and data management, see [Core Systems](#2). For specific chart rendering implementations, see [Chart Types](#4).

## Component Architecture Overview

The component system in ECharts follows a model-view pattern where each component type has a corresponding model class (extending `ComponentModel`) for configuration and a view class (extending `ComponentView`) for rendering and interaction handling [src/view/Component.ts:64-142]().

Diagram: Component Model-View Architecture
```mermaid
graph TB
    subgraph "ECharts Core"
        EChartsInstance["EChartsInstance"]
        GlobalModel["GlobalModel"]
        ExtensionAPI["ExtensionAPI"]
    end
    
    subgraph "Component Models"
        TooltipModel["TooltipModel"]
        LegendModel["LegendModel"] 
        AxisModel["AxisBaseModel"]
        DataZoomModel["DataZoomModel"]
    end
    
    subgraph "Component Views"
        TooltipView["TooltipView"]
        LegendView["LegendView"]
        AxisView["AxisView"] 
        DataZoomView["DataZoomView"]
    end
    
    subgraph "Base Classes"
        ComponentModel["ComponentModel"]
        ComponentView["ComponentView"]
    end
    
    EChartsInstance --> GlobalModel
    GlobalModel --> TooltipModel
    GlobalModel --> LegendModel
    GlobalModel --> AxisModel
    GlobalModel --> DataZoomModel
    
    TooltipModel --> TooltipView
    LegendModel --> LegendView
    AxisModel --> AxisView
    DataZoomModel --> DataZoomView
    
    ComponentModel --> TooltipModel
    ComponentView --> TooltipView
    
    ExtensionAPI --> TooltipView
    ExtensionAPI --> AxisView
```

Sources: [src/view/Component.ts:64-142](), [src/model/Component.ts:36-38]()

## Component Lifecycle and Integration

Components integrate with the ECharts rendering pipeline through a standardized lifecycle managed by the `Scheduler`. The `ComponentView` class defines hooks such as `init`, `render`, `updateView`, `updateLayout`, `updateVisual`, and `dispose` [src/view/Component.ts:87-96]().

Diagram: Component Lifecycle Hooks
```mermaid
graph LR
    subgraph "ComponentView Lifecycle"
        Init["init(ecModel, api)"]
        Render["render(model, ecModel, api)"]
        UpdateView["updateView(model, ecModel, api)"]
        Dispose["dispose(ecModel, api)"]
    end
    
    subgraph "Runtime Environment"
        GlobalModel["GlobalModel"]
        ExtensionAPI["ExtensionAPI"]
        Group["ZRender Group"]
    end
    
    Init --> Render
    Render --> UpdateView
    UpdateView --> Dispose
    
    Render --> GlobalModel
    Render --> ExtensionAPI
    UpdateView --> Group
```

Sources: [src/view/Component.ts:87-100]()

## Major Component Systems

### 3.1. Tooltip System
The tooltip system provides contextual information display on hover or touch. It supports HTML/rich text rendering, axis pointers, and advanced positioning and confinement logic. 

For details, see [Tooltip System](#3.1).

### 3.2. Axis System
The axis system handles coordinate axis construction, scale hierarchies (Interval, Time, Ordinal, Log), tick generation, label formatting, and AxisBuilder rendering across cartesian, polar, and single axes.

For details, see [Axis System](#3.2).

### 3.3. Legend System
The legend component manages series visibility, scrollable legend viewports, and series-visual synchronization through `selectedMode` and `getLegendIcon`.

For details, see [Legend System](#3.3).

### 3.4. DataZoom
DataZoom components provide interactive zooming and panning controls via `SliderZoom` and `InsideZoom` implementations linked through `AxisProxy`.

For details, see [DataZoom](#3.4).

### 3.5. Geographic Visualization
The geographic system manages map components, coordinate systems using GeoJSON or SVG data, region handling, and `MapDraw` helpers.

For details, see [Geographic Visualization](#3.5).

### 3.6. Label and Annotation System
Labels are managed centrally via `LabelManager` for collision detection and layout, while marker components like `MarkPoint`, `MarkLine`, and `MarkArea` handle annotations (`MarkerView`) [src/component/marker/MarkerView.ts:38-100]().

For details, see [Label and Annotation System](#3.6).

### 3.7. Visual Map and Theming
The `VisualMap` component manages continuous and piecewise visual data mapping, color encodings, decal patterns, and accessibility support.

For details, see [Visual Map and Theming](#3.7).

### 3.8. Toolbox and Brush
The Toolbox provides interactive tools (DataView, SaveAsImage, MagicType, Restore), while the Brush controller enables spatial data selection.

For details, see [Toolbox and Brush](#3.8).

### 3.9. Timeline and Calendar
The Timeline component (`SliderTimelineModel`, `TimelineModel`) coordinates time-based option transitions and media queries [src/component/timeline/SliderTimelineModel.ts:30-147](), [src/component/timeline/TimelineModel.ts:173-237](), while the Calendar coordinate system manages calendar heatmaps.

For details, see [Timeline and Calendar](#3.9).

Sources: [src/view/Component.ts:64-142](), [src/component/marker/MarkerView.ts:38-100](), [src/component/timeline/SliderTimelineModel.ts:30-147](), [src/component/timeline/TimelineModel.ts:173-237]()

---

