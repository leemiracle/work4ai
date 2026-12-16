<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.lgtm.yml](.lgtm.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/build.js](build/build.js)
- [build/config.js](build/config.js)
- [build/pre-publish.js](build/pre-publish.js)
- [build/transform-dev.js](build/transform-dev.js)
- [dist/echarts.common.js](dist/echarts.common.js)
- [dist/echarts.common.js.map](dist/echarts.common.js.map)
- [dist/echarts.common.min.js](dist/echarts.common.min.js)
- [dist/echarts.js](dist/echarts.js)
- [dist/echarts.js.map](dist/echarts.js.map)
- [dist/echarts.min.js](dist/echarts.min.js)
- [dist/echarts.simple.js](dist/echarts.simple.js)
- [dist/echarts.simple.js.map](dist/echarts.simple.js.map)
- [dist/echarts.simple.min.js](dist/echarts.simple.min.js)
- [licenses/LICENSE-d3](licenses/LICENSE-d3)
- [package-lock.json](package-lock.json)
- [package.README.md](package.README.md)
- [package.json](package.json)
- [src/core/echarts.ts](src/core/echarts.ts)
- [src/export/all.ts](src/export/all.ts)
- [src/global.d.ts](src/global.d.ts)
- [test/lib/config.js](test/lib/config.js)

</details>



This document provides a high-level introduction to Apache ECharts, its purpose, architecture, and key systems. For detailed information about specific components and chart types, see the respective sections in this wiki and child pages: [Architecture](#1.1) and [Installation and Usage](#1.2).

## Purpose and Scope

Apache ECharts is a JavaScript data visualization library that enables developers to create interactive charts and visualizations in web browsers. This overview covers the library's core architecture, main systems, and how they work together to provide comprehensive charting capabilities.

Sources: [package.json:1-16](), [README.md:1-9]()

## What is Apache ECharts

Apache ECharts is a free, open-source charting library written in TypeScript/JavaScript that provides a declarative API for creating interactive data visualizations [README.md:7](). The library is built on top of **ZRender**, a lightweight 2D rendering engine that supports both Canvas and SVG output [README.md:7]().

**Core Characteristics:**
- **Declarative Configuration**: Charts are created through option objects rather than imperative drawing commands.
- **Multiple Renderers**: Supports Canvas and SVG rendering via ZRender.
- **Extensible Architecture**: Modular design allows for custom components and chart types via registration patterns [src/core/echarts.ts:139-141]().
- **Rich Interaction**: Built-in support for tooltips, zoom, brush selection, and state transitions (emphasis, blur, select) [src/core/echarts.ts:57-85]().
- **Responsive Design**: Automatic layout and responsive behavior via lifecycle methods.

Sources: [package.json:1-16](), [README.md:1-9](), [src/core/echarts.ts:19-53]()

## Key Features

| Feature Category | Capabilities |
|-----------------|-------------|
| **Chart Types** | Line, Bar, Pie, Scatter, Radar, Tree, Treemap, Graph, Gauge, Funnel, Sankey, Heatmap, and more [package.json:117-160]() |
| **Rendering** | Canvas and SVG output via ZRender engine [src/core/echarts.ts:128-129]() |
| **Interaction** | Tooltips, legends, zoom, brush selection, animation [src/core/echarts.ts:57-85]() |
| **Data Processing** | Built-in data transformation, filtering, and statistical processing [src/data/helper/transform.ts:1-50]() |
| **Customization** | Themes, custom styling, and extensible component system [src/core/echarts.ts:91-145]() |
| **Performance** | Streaming data updates, progressive rendering, and large-scale data handling [src/core/echarts.ts:156-177]() |

Sources: [package.json:6-16](), [README.md:7-8](), [src/core/echarts.ts:156-177]()

## Architecture Overview

Apache ECharts follows a layered architecture with clear separation between data processing, visual components, and rendering. For deep technical details, see the [Architecture](#1.1) child page.

### System Architecture

The following diagram maps high-level system responsibilities to core classes found in the codebase.

```mermaid
graph TB
    subgraph "ApplicationLayer"
        EChartsAPI[""ECharts Instance<br/>src/core/echarts.ts""]
    end
    
    subgraph "CoreModelsAndCoordination"
        GlobalModel[""GlobalModel<br/>src/model/Global.ts""]
        Scheduler[""Scheduler<br/>src/core/Scheduler.ts""]
        ExtensionAPI[""ExtensionAPI<br/>src/core/ExtensionAPI.ts""]
    end
    
    subgraph "ComponentAndSeriesSystem"
        ComponentModel[""ComponentModel<br/>src/model/Component.ts""]
        ComponentView[""ComponentView<br/>src/view/Component.ts""]
        SeriesModel[""SeriesModel<br/>src/model/Series.ts""]
        ChartView[""ChartView<br/>src/view/Chart.ts""]
    end
    
    subgraph "DataAndVisualPipeline"
        SeriesData[""SeriesData<br/>src/data/SeriesData.ts""]
        DataStore[""DataStore<br/>src/data/DataStore.ts""]
        VisualStyle[""Visual Style Tasks<br/>src/visual/style.ts""]
    end
    
    subgraph "RenderingZRender"
        ZRender[""zrender/src/zrender.ts""]
        CanvasPainter[""CanvasPainter<br/>zrender/src/canvas/Painter.ts""]
        SVGPainter[""SVGPainter<br/>zrender/src/svg/Painter.ts""]
    end
    
    EChartsAPI --> GlobalModel
    EChartsAPI --> Scheduler
    EChartsAPI --> ExtensionAPI
    
    GlobalModel --> ComponentModel
    GlobalModel --> SeriesModel
    ComponentModel --> ComponentView
    SeriesModel --> ChartView
    
    Scheduler --> SeriesData
    SeriesData --> DataStore
    SeriesData --> VisualStyle
    
    ComponentView --> ZRender
    ChartView --> ZRender
    ZRender --> CanvasPainter
    ZRender --> SVGPainter
```

Sources: [src/core/echarts.ts:44-53](), [src/core/Scheduler.ts:1-50](), [src/model/Global.ts:1-50](), [src/util/types.ts:28-52]()

### Data Flow Pipeline

The pipeline transforms raw user options into rendered graphic elements through a structured update loop.

```mermaid
graph LR
    subgraph "Input"
        Option[""ECUnitOption<br/>src/util/types.ts""]
    end
    
    subgraph "ModelConstruction"
        OptionMgr[""OptionManager<br/>src/model/OptionManager.ts""]
        GModel[""GlobalModel<br/>src/model/Global.ts""]
    end
    
    subgraph "DataProcessing"
        Source[""Source<br/>src/data/Source.ts""]
        SData[""SeriesData<br/>src/data/SeriesData.ts""]
        Tasks[""Scheduler Tasks<br/>src/core/Scheduler.ts""]
    end
    
    subgraph "VisualEncodingAndView"
        Visuals[""Visual Tasks<br/>src/visual/style.ts""]
        CView[""ChartView<br/>src/view/Chart.ts""]
        GUtil[""Graphic Utils<br/>src/util/graphic.ts""]
    end
    
    Option --> OptionMgr
    OptionMgr --> GModel
    GModel --> Source
    Source --> SData
    SData --> Tasks
    Tasks --> Visuals
    Visuals --> CView
    CView --> GUtil
```

Sources: [src/core/echarts.ts:44-53](), [src/data/SeriesData.ts:1-50](), [src/util/graphic.ts:1-100](), [src/util/types.ts:102-106]()

## Distribution Formats

Apache ECharts is distributed in multiple formats via the `dist` directory to support different environments and bundle sizes [package.json:17-42]().

| Format | Main File | Use Case |
|--------|-----------|----------|
| **Full Build** | `dist/echarts.js` | Complete library with all components and charts [package.json:17]() |
| **Common Build** | `dist/echarts.common.js` | Includes common charts and components [package.json:139]() |
| **Simple Build** | `dist/echarts.simple.js` | Minimal build with basic chart types only [package.json:141]() |
| **ESM Build** | `index.js` | ES Module format for modern bundlers [package.json:123]() |
| **Minified** | `dist/echarts.min.js` | Production-optimized full build [package.json:19]() |

Sources: [package.json:17-42](), [package.json:116-160]()

## Installation and Usage

**Installation:**
```bash
npm install echarts --save
```

**CDN Usage:**
```html
<script src="https://cdn.jsdelivr.net/npm/echarts@6.1.0/dist/echarts.min.js"></script>
```

For detailed setup instructions, module exports, bundle variant selection, and basic usage examples, see the [Installation and Usage](#1.2) child page.

Sources: [README.md:15-22](), [package.json:1-4](), [src/core/echarts.ts:639-722]()

## Dependencies

Apache ECharts is built on a lean dependency stack:
- **ZRender (`6.1.0`)**: The underlying 2D drawing engine [package.json:77]().
- **tslib (`2.3.0`)**: Runtime library for TypeScript helpers [package.json:76]().

Sources: [package.json:75-78](), [src/core/echarts.ts:150-154]()

---

