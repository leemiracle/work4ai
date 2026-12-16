<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 4 Chart Types · fetched 2026-11-19 -->

# Chart Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/radar/install.ts](src/chart/radar/install.ts)
- [src/echarts.all.ts](src/echarts.all.ts)
- [src/echarts.blank.ts](src/echarts.blank.ts)
- [src/echarts.common.ts](src/echarts.common.ts)
- [src/echarts.simple.ts](src/echarts.simple.ts)
- [src/export/components.ts](src/export/components.ts)
- [src/export/core.ts](src/export/core.ts)
- [src/export/features.ts](src/export/features.ts)
- [src/export/renderers.ts](src/export/renderers.ts)
- [src/extension.ts](src/extension.ts)

</details>



This document covers the chart type system in Apache ECharts, focusing on the implementation of specific chart visualizations and their rendering logic. Chart types define how data is visually represented and include line charts, bar charts, pie charts, and specialized visualizations.

For information about the core component system that supports these charts, see [Components](#3). For details about the data management that feeds these charts, see [Data Management](#2.3).

## Architecture Overview

ECharts implements chart types using a consistent Model-View-Controller pattern where each chart type consists of a `SeriesModel` for data and configuration management, and a `ChartView` for rendering logic.

### Chart Type Base Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        SeriesModel["SeriesModel"]
        ChartView["ChartView"]
    end
    
    subgraph "Bar Chart"
        BarSeriesModel["BarSeriesModel"]
        BarView["BarView"]
    end
    
    subgraph "Radar Chart"
        RadarSeriesModel["RadarSeriesModel"]
        RadarView["RadarView"]
    end
    
    subgraph "Custom Chart"
        CustomSeriesModel["CustomSeriesModel"]
        CustomChartView["CustomChartView"]
    end
    
    BarSeriesModel --> SeriesModel
    RadarSeriesModel --> SeriesModel
    CustomSeriesModel --> SeriesModel
    
    BarView --> ChartView
    RadarView --> ChartView
    CustomChartView --> ChartView
```

Sources: [src/chart/bar/BarView.ts:118-121](), [src/chart/radar/RadarView.ts:39-41](), [src/util/types.ts:33-36]()

### Common Rendering Helpers
Many chart types share rendering utilities to maintain consistency and performance:
*   **SymbolDraw**: Manages a collection of symbols (circles, rects, etc.) for scatter, line, and radar charts. [src/chart/helper/SymbolDraw.ts:158-163]()
*   **LineDraw**: Handles the drawing of lines and edges, often used in graph and lines series. [src/chart/helper/Line.ts:155-163]()
*   **LabelManager**: A global manager for label layout, collision detection, and overlap avoidance. [src/label/LabelManager.ts:197-202]()

Sources: [src/chart/helper/SymbolDraw.ts:158-163](), [src/chart/helper/Line.ts:155-163](), [src/label/LabelManager.ts:197-202]()

## Bar and Pictorial Bar Charts

Bar charts support multiple coordinate systems (Cartesian, Polar) and advanced features like "Large Mode" for high-performance rendering and "Realtime Sort" for bar racing animations.

### Bar Rendering Logic

```mermaid
graph TD
    subgraph "BarView Entity Space"
        BarView["BarView"]
        Render["render"]
        RenderNormal["_renderNormal"]
        RenderLarge["_renderLarge"]
        RealtimeSort["_updateRealtimeSort"]
    end

    subgraph "Code Entities"
        Rect["graphic.Rect"]
        Sector["graphic.Sector"]
        Sausage["SausageShape"]
        LargeDraw["LargeModeLogic"]
    end

    BarView --> Render
    Render --> RenderNormal
    Render --> RenderLarge
    Render --> RealtimeSort
    
    RenderNormal --> Rect
    RenderNormal --> Sector
    RenderNormal --> Sausage
    RenderLarge --> LargeDraw
```

The `BarView` class adapts its rendering based on the coordinate system:
- **Cartesian**: Uses `graphic.Rect` for standard bars. [src/chart/bar/BarView.ts:25-27]()
- **Polar**: Uses `graphic.Sector` or specialized `Sausage` shapes for radial bars. [src/chart/bar/BarView.ts:28-39]()
- **Large Mode**: When `large: true` is set in the series model, `BarView` switches to a simplified rendering path for performance. [src/chart/bar/BarView.ts:157-159]()

**Pictorial Bar Charts** extend the bar concept by using symbols (images or vector paths) to represent data values, supporting repeats and clipping. [src/chart/bar/PictorialBarView.ts:129-132]()

Sources: [src/chart/bar/BarView.ts:118-179](), [src/chart/bar/PictorialBarView.ts:162-208]()

## Radar Charts

Radar charts visualize multidimensional data on a polar coordinate system, connecting points into polygons.

### Radar Implementation

```mermaid
graph LR
    subgraph "RadarView Logic"
        RadarView["RadarView"]
        Diff["data.diff"]
        Add["add"]
        Update["update"]
    end

    subgraph "Graphic Entities"
        Polygon["graphic.Polygon"]
        Polyline["graphic.Polyline"]
        Symbol["symbolUtil.createSymbol"]
    end

    RadarView --> Diff
    Diff --> Add
    Diff --> Update
    Add --> Polygon
    Add --> Polyline
    Update --> Symbol
```

Radar charts utilize a `graphic.Polygon` for the filled area and a `graphic.Polyline` for the border. Symbols are generated for each dimension point using `symbolUtil.createSymbol`. [src/chart/radar/RadarView.ts:52-74]()

Sources: [src/chart/radar/RadarView.ts:39-178]()

## Child Pages

The chart system is divided into specialized categories covered in detail in the following pages:

*   **[Line and Bar Charts](#4.1)** — Detailed rendering for line (smoothing, step, area) and bar (large mode, racing) charts.
*   **[Pie and Sunburst Charts](#4.2)** — Sector-based rendering and complex label layout algorithms for hierarchical circular charts.
*   **[Graph and Tree Charts](#4.3)** — Network topologies, tree structures, and force-directed layouts.
*   **[Treemap Charts](#4.4)** — Rectangular space-filling hierarchies and drill-down interactions.
*   **[Custom Charts](#4.5)** — The `renderItem` API for developer-defined custom visualizations.
*   **[Sankey, Chord, and Flow Charts](#4.6)** — Visualizing relationships and flows using Bezier curves and ribbon diagrams.
*   **[Statistical and Specialized Charts](#4.7)** — Candlestick, Boxplot, Heatmap, Gauge, and other domain-specific charts.
*   **[Matrix Coordinate System](#4.8)** — Specialized grid-based coordinate system for matrix-style visualizations.

## Chart Lifecycle and State Management

Every chart type participates in the ECharts state system (Normal, Emphasis, Blur, Select).

| State | Constant | Description |
| :--- | :--- | :--- |
| **Normal** | `HOVER_STATE_NORMAL` | The default visual state. [src/util/states.ts:78]() |
| **Blur** | `HOVER_STATE_BLUR` | Applied to non-focused elements when another is emphasized. [src/util/states.ts:79]() |
| **Emphasis** | `HOVER_STATE_EMPHASIS` | Triggered on hover or via API. [src/util/states.ts:80]() |
| **Select** | `N/A` | Persistent state for selected data points. [src/util/states.ts:141-143]() |

Chart views use `setStatesStylesFromModel` and `toggleHoverEmphasis` to apply these visual changes during interaction. [src/util/states.ts:23-25]()

Sources: [src/util/states.ts:78-95](), [src/chart/bar/BarView.ts:34-35]()

---

