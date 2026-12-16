# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/echarts.common.js](dist/echarts.common.js)
- [dist/echarts.common.js.map](dist/echarts.common.js.map)
- [dist/echarts.common.min.js](dist/echarts.common.min.js)
- [dist/echarts.js](dist/echarts.js)
- [dist/echarts.js.map](dist/echarts.js.map)
- [dist/echarts.min.js](dist/echarts.min.js)
- [dist/echarts.simple.js](dist/echarts.simple.js)
- [dist/echarts.simple.js.map](dist/echarts.simple.js.map)
- [dist/echarts.simple.min.js](dist/echarts.simple.min.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/chart/bar/BarView.ts](src/chart/bar/BarView.ts)
- [src/component/thumbnail/ThumbnailBridgeImpl.ts](src/component/thumbnail/ThumbnailBridgeImpl.ts)
- [src/component/thumbnail/ThumbnailView.ts](src/component/thumbnail/ThumbnailView.ts)
- [src/core/ExtensionAPI.ts](src/core/ExtensionAPI.ts)
- [src/core/Scheduler.ts](src/core/Scheduler.ts)
- [src/core/echarts.ts](src/core/echarts.ts)
- [src/core/task.ts](src/core/task.ts)
- [src/echarts.ts](src/echarts.ts)
- [src/model/Global.ts](src/model/Global.ts)
- [src/model/OptionManager.ts](src/model/OptionManager.ts)
- [src/util/cycleCache.ts](src/util/cycleCache.ts)
- [src/util/graphic.ts](src/util/graphic.ts)
- [src/util/model.ts](src/util/model.ts)
- [src/util/states.ts](src/util/states.ts)
- [src/util/types.ts](src/util/types.ts)
- [test/bar-race.html](test/bar-race.html)
- [test/option-replaceMerge.html](test/option-replaceMerge.html)

</details>



This document provides a high-level architectural overview showing how core systems, components, and chart types work together in Apache ECharts. It covers the `ECharts` class, `GlobalModel`, `Scheduler`, `ExtensionAPI`, and the rendering pipeline stages.

## Overview

Apache ECharts is a declarative framework for rapidly creating interactive data visualizations. The architecture follows a strict separation of concerns with distinct layers handling different phases of the visualization lifecycle—translating raw user configurations and interaction events into high-performance visual elements rendered via `zrender`.

Title: "EChartsSystemOverview"
```mermaid
graph TB
    subgraph "User Interface"
        Option["OptionConfiguration"]
        Events["EventHandling"]
        API["PublicAPI"]
    end
    
    subgraph "Core Systems"
        ECharts["EChartsInstance<br/>src/core/echarts.ts"]
        GlobalModel["GlobalModel<br/>src/model/Global.ts"]
        Scheduler["Scheduler<br/>src/core/Scheduler.ts"]
        ZRender["ZRenderEngine<br/>zrender/src/zrender.ts"]
    end
    
    subgraph "Data Processing"
        DataStore["DataStore<br/>src/data/DataStore.ts"]
        DataTransform["DataTransform<br/>src/data/helper/transform.js"]
        VisualMapping["VisualMapping<br/>src/visual/style.ts"]
    end
    
    subgraph "Components"
        Tooltip["TooltipComponent"]
        Legend["LegendComponent"]
        Axis["AxisComponent"]
        DataZoom["DataZoomComponent"]
    end
    
    subgraph "Chart Types"
        LineChart["LineChartView"]
        BarChart["BarView<br/>src/chart/bar/BarView.ts"]
        PieChart["PieChartView"]
        CustomChart["CustomView"]
    end
    
    Option --> GlobalModel
    Events --> ECharts
    API --> ECharts
    
    ECharts --> GlobalModel
    ECharts --> Scheduler
    ECharts --> ZRender
    
    GlobalModel --> DataStore
    Scheduler --> DataTransform
    Scheduler --> VisualMapping
    
    GlobalModel --> Tooltip
    GlobalModel --> Legend
    GlobalModel --> Axis
    GlobalModel --> DataZoom
    
    Tooltip --> ZRender
    Legend --> ZRender
    Axis --> ZRender
    DataZoom --> ZRender
    
    GlobalModel --> LineChart
    GlobalModel --> BarChart
    GlobalModel --> PieChart
    GlobalModel --> CustomChart
    
    LineChart --> ZRender
    BarChart --> ZRender
    PieChart --> ZRender
    CustomChart --> ZRender
    
    DataTransform --> DataStore
    VisualMapping --> BarChart
```

Sources: [src/core/echarts.ts:1-146](), [package.json:1-30](), [src/util/types.ts:1-60]()

## Core Architecture and MVC Pattern

ECharts implements a customized Model-View-Controller (MVC) design pattern tailored for data visualization. The `ECharts` controller coordinates between the global model state (`GlobalModel`) and view renderers (`ChartView` and `ComponentView`), which project state into graphical primitives via ZRender.

Title: "CodeEntitySpaceMVCImplementation"
```mermaid
graph TB
    subgraph "Controller Layer"
        EChartsInstance["ECharts<br/>src/core/echarts.ts"]
        ExtensionAPI["ExtensionAPI<br/>src/core/ExtensionAPI.ts"]
        Scheduler["Scheduler<br/>src/core/Scheduler.ts"]
    end
    
    subgraph "Model Layer"
        GlobalModel["GlobalModel<br/>src/model/Global.ts"]
        SeriesModel["SeriesModel<br/>src/model/Series.ts"]
        ComponentModel["ComponentModel<br/>src/model/Component.ts"]
        OptionManager["OptionManager<br/>src/model/OptionManager.ts"]
    end
    
    subgraph "View Layer"
        ChartView["ChartView<br/>src/view/Chart.ts"]
        ComponentView["ComponentView<br/>src/view/Component.ts"]
        ZRender["ZRenderInstance<br/>zrender/src/zrender.ts"]
    end
    
    subgraph "Data Layer"
        SeriesData["SeriesData<br/>src/data/SeriesData.ts"]
        DataStore["DataStore<br/>src/data/DataStore.ts"]
    end
    
    EChartsInstance --> GlobalModel
    EChartsInstance --> Scheduler
    EChartsInstance --> ExtensionAPI
    
    GlobalModel --> SeriesModel
    GlobalModel --> ComponentModel
    GlobalModel --> OptionManager
    
    SeriesModel --> SeriesData
    SeriesData --> DataStore
    
    Scheduler --> ChartView
    Scheduler --> ComponentView
    
    ChartView --> ZRender
    ComponentView --> ZRender
    
    ExtensionAPI --> ChartView
    ExtensionAPI --> ComponentView
```

Sources: [src/core/echarts.ts:366-606](), [src/model/Global.ts:1-50](), [src/model/Series.ts:1-50](), [src/view/Chart.ts:1-50]()

### The ECharts Instance

The `ECharts` class (defined in `[src/core/echarts.ts]()`) is the central orchestrator. It manages DOM container binding, event handling, instance lifecycle (`init`, `resize`, `dispose`), and dispatches option updates (`setOption`) or actions (`dispatchAction`).

Title: "EChartsClassStructure"
```mermaid
classDiagram
    class ECharts {
        +id: string
        +group: string
        -_dom: HTMLElement
        -_zr: ZRenderType
        -_model: GlobalModel
        -_chartsViews: ChartView[]
        -_componentsViews: ComponentView[]
        -_coordSysMgr: CoordinateSystemManager
        -_api: ExtensionAPI
        -_scheduler: Scheduler
        +init()
        +setOption(option, opts)
        +dispatchAction(payload, opt)
        +on(eventName, handler, context)
        +resize(opts)
        +dispose()
    }
```

Sources: [src/core/echarts.ts:366-526](), [src/core/echarts.ts:607-624]()

### ExtensionAPI

`ExtensionAPI` (defined in `[src/core/ExtensionAPI.ts]`) provides a curated, secure interface exposed to chart views, component views, and extensions. It abstracts internal methods for coordinate system lookups, data querying, width/height measurement, and action dispatching.

Sources: [src/core/ExtensionAPI.ts:1-60]()

## Data Flow and Rendering Pipeline

The rendering pipeline is coordinated by `Scheduler` (`[src/core/Scheduler.ts]()`) through prioritized execution stages. Tasks are scheduled to run in deterministic order to handle data filtering, aggregation, coordinate mapping, and visual encoding.

| Stage | Priority Range | Description |
| :--- | :--- | :--- |
| **Processor** | 800 - 5000 | Data filtering, stacking (`dataStackStageHandler`), and statistical summaries. |
| **Visual Layout** | 1000 - 1100 | Coordinate system calculations and initial layout positioning. |
| **Visual Encoding** | 2000 - 4000 | Mapping data attributes to visual tokens (color, symbol, size, style). |
| **Post-Layout / Label** | 4600+ | Label collision detection, layout adjustments, and final refinement. |

Sources: [src/core/echarts.ts:154-180](), [src/core/Scheduler.ts:1-100]()

Title: "PipelineTaskFlow"
```mermaid
graph LR
    subgraph "PipelineExecution"
        Filter["PRIORITY_PROCESSOR_FILTER<br/>(1000)"]
        Stack["PRIORITY_PROCESSOR_DATASTACK<br/>(900)"]
        Layout["PRIORITY_VISUAL_LAYOUT<br/>(1000)"]
        Visual["PRIORITY_VISUAL_CHART<br/>(3000)"]
    end
    
    Filter --> Stack
    Stack --> Layout
    Layout --> Visual
```

Sources: [src/core/echarts.ts:154-199](), [src/core/Scheduler.ts:1-50]()

## Key Subsystems

### Model System

The model system manages configuration cascading and state hierarchy:
- `GlobalModel`: Root model holding global options, theme definitions, and mappings to all component and series instances (`[src/model/Global.ts]()`).
- `SeriesModel`: Manages series-specific properties and data bindings (`[src/model/Series.ts]()`).
- `ComponentModel`: Base class for non-chart elements like axes, legends, and tooltip (`[src/model/Component.ts]()`).

Sources: [src/model/Global.ts:1-50](), [src/model/Series.ts:1-50]()

### Task Scheduling System

The `Scheduler` (`[src/core/Scheduler.ts]()`) manages task dependencies and frame-based execution using `requestAnimationFrame`. It supports progressive rendering (`incrementalPrepareRender`, `incrementalRender`) to maintain high UI responsiveness when processing large datasets.

Sources: [src/core/Scheduler.ts:1-100](), [src/core/task.ts:1-50]()

### Graphic and Rendering System

ECharts abstracts rendering primitives through `zrender` (`package.json`). Views create extended ZRender elements (`ECElement`) using utilities from `[src/util/graphic.ts]()` and manage interactive states (`emphasis`, `blur`, `select`) via `[src/util/states.ts]()`.

Title: "GraphicEntityAssociation"
```mermaid
graph TD
    subgraph "EChartsViewSpace"
        BarView["BarView<br/>src/chart/bar/BarView.ts"]
    end
    
    subgraph "GraphicEntitySpace"
        Rect["graphic.Rect<br/>src/util/graphic.ts"]
        Group["zrender.Group<br/>zrender/src/graphic/Group.ts"]
    end
    
    BarView -->|creates| Rect
    Rect -->|added to| Group
```

Sources: [src/util/graphic.ts:23-48](), [src/chart/bar/BarView.ts:118-136](), [package.json:71-78]()

## Component and Chart Types Integration

Chart implementations (such as `BarView` in `[src/chart/bar/BarView.ts]()`) and interactive components register with ECharts upon initialization (`[src/core/echarts.ts]()`). During an update cycle, the `ECharts` instance runs the scheduler pipeline, updates coordinate systems (`CoordinateSystemManager`), and invokes `render()` on active views to synchronize the model state with the ZRender scene graph.

Sources: [src/core/echarts.ts:130-141](), [src/chart/bar/BarView.ts:98-144]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/template/charts.d.ts](build/template/charts.d.ts)
- [build/template/components.d.ts](build/template/components.d.ts)
- [build/template/core.d.ts](build/template/core.d.ts)
- [build/template/features.d.ts](build/template/features.d.ts)
- [build/template/option.d.ts](build/template/option.d.ts)
- [build/template/renderers.d.ts](build/template/renderers.d.ts)
- [build/template/ssr/client/index.d.ts](build/template/ssr/client/index.d.ts)
- [build/testDts.js](build/testDts.js)
- [dist/echarts.esm.js](dist/echarts.esm.js)
- [dist/echarts.esm.js.map](dist/echarts.esm.js.map)
- [dist/echarts.esm.min.js](dist/echarts.esm.min.js)
- [index.d.ts](index.d.ts)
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



This page covers the installation methods, basic usage patterns, distribution variants, and extension mechanics for Apache ECharts. It details how source entry points are configured into specific bundle variants (`all`, `common`, `simple`) using the `use()` registration system.

For details on the core ECharts architecture and instance lifecycle, see page 2.1. For information about the build system, see page 6.1.

## Installation Methods

ECharts provides multiple installation methods to support modern ES module bundlers, legacy environments, and direct script inclusions.

### Package Manager Installation

The standard method for modern web applications is via npm:

```bash
npm install echarts --save
```

This installs the complete package, exposing multiple entry points for full, common, or modular imports [src/export/core.ts:22-30]().

### CDN Distribution

For quick prototyping or non-bundler environments, pre-built UMD bundles can be loaded via CDN:

```html
<script src="https://cdn.jsdelivr.net/npm/echarts@6.0.0/dist/echarts.min.js"></script>
```

Sources: [src/export/core.ts:22-30]()

## Bundle Variant Selection and Modular Architecture

ECharts offers different bundle variants to balance feature completeness and bundle size. These variants are defined via entry point files that invoke the module registration system.

| Variant Source File | Target Bundle | Included Modules |
| :--- | :--- | :--- |
| `src/echarts.all.ts` | `dist/echarts.js` | All charts, components, renderers, and features [src/echarts.all.ts:31-100]() |
| `src/echarts.common.ts` | `dist/echarts.common.js` | Common charts (Line, Bar, Pie, Scatter) and standard components [src/echarts.common.ts:24-46]() |
| `src/echarts.simple.ts` | `dist/echarts.simple.ts` | Basic charts (Line, Bar, Pie) and minimal components [src/echarts.simple.ts:24-32]() |

### Bundle Configuration and Registration Flow

The following diagram illustrates how entry point files bridge into the extension registration system (`use`) to build specific bundle variants:

```mermaid
graph TD
    subgraph "Entry Point Space"
        AllTs["src/echarts.all.ts"]
        CommonTs["src/echarts.common.ts"]
        SimpleTs["src/echarts.simple.ts"]
    end

    subgraph "Registration Engine (src/extension.ts)"
        UseFn["use(ext)"]
        Registers["extensionRegisters"]
    end

    subgraph "Core Core (src/core/echarts.ts)"
        EChartsCore["echarts core systems"]
    end

    AllTs -->|registers all charts/components| UseFn
    CommonTs -->|registers common subset| UseFn
    SimpleTs -->|registers minimal subset| UseFn
    
    UseFn -->|invokes install| Registers
    Registers -->|registers actions/components| EChartsCore
```

Sources: [src/echarts.all.ts:20-100](), [src/echarts.common.ts:20-47](), [src/echarts.simple.ts:20-33](), [src/extension.ts:49-123]()

## Extension and Registration Mechanism

Modular builds rely on `use()` from `src/extension.ts` to register required features dynamically. When an entry file imports a chart or component, it calls `use()` to bind the component's model, view, and actions to the global ECharts registry.

### Extension Registration Flow

```mermaid
graph LR
    subgraph "Module Definition"
        InstallFn["install(registers: EChartsExtensionInstallRegisters)"]
    end

    subgraph "Extension Manager (src/extension.ts)"
        Use["use(ext)"]
        RegObj["extensionRegisters"]
    end

    subgraph "Core Registry (src/core/echarts.ts)"
        RegisterAction["registerAction"]
        RegisterCoord["registerCoordinateSystem"]
        RegisterVisual["registerVisual"]
    end

    Use -->|calls extension installer| InstallFn
    InstallFn -->|calls methods on| RegObj
    RegObj -->|delegates to| RegisterAction
    RegObj -->|delegates to| RegisterCoord
    RegObj -->|delegates to| RegisterVisual
```

Sources: [src/extension.ts:49-123](), [src/core/echarts.ts:20-34]()

## Basic Usage Examples

### UMD Global Usage
When using the UMD bundle, the library attaches to the global scope as `echarts`:

```javascript
var myChart = echarts.init(document.getElementById('main'));
var option = {
  title: { text: 'Basic Example' },
  tooltip: {},
  xAxis: { data: ['A', 'B', 'C', 'D'] },
  yAxis: {},
  series: [{
    type: 'bar',
    data: [10, 22, 28, 43]
  }]
};
myChart.setOption(option);
```

### Modular ESM Usage with Tree-Shaking
For custom builds in an ESM environment, import only the required modules and register them using `use`:

```javascript
import * as echarts from 'echarts/core';
import { BarChart } from 'echarts/charts';
import { GridComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';

echarts.use([BarChart, GridComponent, CanvasRenderer]);

var myChart = echarts.init(document.getElementById('main'));
myChart.setOption({
  xAxis: { data: ['Mon', 'Tue', 'Wed'] },
  yAxis: {},
  series: [{ type: 'bar', data: [120, 200, 150] }]
});
```

Sources: [src/echarts.common.ts:20-57](), [src/extension.ts:101-123]()

## TypeScript Integration and Option Types

ECharts provides robust TypeScript definition support. Developers can use `ComposeOption` from `src/export/core.ts` to construct strongly typed option objects containing only the modules imported in their application:

```typescript
import { ComposeOption } from 'echarts/core';
import { BarSeriesOption } from 'echarts/charts';
import { GridComponentOption } from 'echarts/components';

type ECOption = ComposeOption<BarSeriesOption | GridComponentOption>;

const option: ECOption = {
  xAxis: { type: 'category', data: ['A', 'B', 'C'] },
  yAxis: { type: 'value' },
  series: [{ type: 'bar', data: [1, 2, 3] }]
};
```

The build and test pipeline validates these type declarations across multiple TypeScript versions using `build/testDts.js`.

Sources: [src/export/core.ts:130-134](), [build/testDts.js:36-78]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/echarts.common.js](dist/echarts.common.js)
- [dist/echarts.common.js.map](dist/echarts.common.js.map)
- [dist/echarts.common.min.js](dist/echarts.common.min.js)
- [dist/echarts.js](dist/echarts.js)
- [dist/echarts.js.map](dist/echarts.js.map)
- [dist/echarts.min.js](dist/echarts.min.js)
- [dist/echarts.simple.js](dist/echarts.simple.js)
- [dist/echarts.simple.js.map](dist/echarts.simple.js.map)
- [dist/echarts.simple.min.js](dist/echarts.simple.min.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/echarts.ts](src/core/echarts.ts)

</details>



This document provides an overview of the fundamental systems that power Apache ECharts, focusing on the core architecture, type definitions, data management, and key utilities that serve as the foundation for all charting functionality. These systems provide the infrastructure upon which chart types, components, and user interactions are built.

For detailed information about specific chart implementations, see [Chart Types](#4). For UI components like tooltips and legends, see [Components](#3). For graphics utilities and visual customization, see [Visual Customization](#5).

## Architecture Overview

The ECharts core systems form a layered architecture where each system has distinct responsibilities but works together to provide the complete charting functionality.

### Core Systems Architecture
```mermaid
graph TB
    subgraph "Core_Infrastructure"
        ECHARTS["ECharts Class src/core/echarts.ts"]
        TYPES["Type System src/util/types.ts"]
        API["ExtensionAPI src/core/ExtensionAPI.ts"]
    end
    
    subgraph "Data_Layer"
        SOURCE["Data Source src/data/Source.ts"]
        SERIESDATA["SeriesData src/data/SeriesData.ts"]
        DATASTORE["DataStore src/data/DataStore.ts"]
    end
    
    subgraph "Graphics_Utilities"
        GRAPHIC["Graphics src/util/graphic.ts"]
        STATES["States src/util/states.ts"]
        ZRENDER["ZRender zrender/src/zrender"]
    end
    
    subgraph "Model_System"
        GLOBAL["GlobalModel src/model/Global.ts"]
        SERIES["SeriesModel src/model/Series.ts"]
        COMPONENT["ComponentModel src/model/Component.ts"]
    end
    
    subgraph "Scheduler_Tasks"
        SCHEDULER["Scheduler src/core/Scheduler.ts"]
        TASKS["Task src/core/task.ts"]
    end
    
    ECHARTS --> API
    ECHARTS --> SCHEDULER
    ECHARTS --> ZRENDER
    
    API --> GLOBAL
    GLOBAL --> SERIES
    GLOBAL --> COMPONENT
    
    SCHEDULER --> TASKS
    TASKS --> SERIESDATA
    
    SERIESDATA --> DATASTORE
    SOURCE --> SERIESDATA
    
    GRAPHIC --> ZRENDER
    STATES --> GRAPHIC
    
    TYPES -.-> ECHARTS
    TYPES -.-> SERIESDATA
    TYPES -.-> GRAPHIC
```

Sources: [src/core/echarts.ts:19-137](), [src/util/types.ts:28-52](), [package.json:69-72]()

## Package Structure and Distribution

ECharts provides multiple distribution formats to support different use cases and environments. The versioning and dependencies are strictly managed within the core.

| Distribution File | Purpose | Environment |
|-------------------|---------|-------------|
| `dist/echarts.js` | Full build with all features | Browser (UMD) [dist/echarts.js:21-25]() |
| `dist/echarts.min.js` | Minified full build | Production browser [package.json:19-20]() |
| `dist/echarts.common.js` | Common charts only | Standard use cases [package.json:132-133]() |
| `dist/echarts.simple.js` | Basic charts only | Minimal applications [package.json:134-135]() |
| `index.js` | ES Module entry | Modern bundlers [package.json:18]() |

The build system is configured through `package.json` with scripts for different build targets, supporting tree-shaking through explicit export maps [package.json:109-180]().

### Build and Distribution System
```mermaid
graph LR
    subgraph "Source_Code"
        SRC["src/core/echarts.ts"]
        EXPORT["src/export/core.ts"]
        CHARTS["src/chart/"]
    end
    
    subgraph "Build_Process"
        SCRIPTS["package.json"]
        ROLLUP["Rollup Bundler"]
    end
    
    subgraph "Distribution_Space"
        DIST_FULL["dist/echarts.js"]
        DIST_COMMON["dist/echarts.common.js"]
        DIST_SIMPLE["dist/echarts.simple.js"]
    end
    
    SRC --> SCRIPTS
    EXPORT --> SCRIPTS
    CHARTS --> SCRIPTS
    SCRIPTS --> ROLLUP
    ROLLUP --> DIST_FULL
    ROLLUP --> DIST_COMMON
    ROLLUP --> DIST_SIMPLE
```

Sources: [package.json:43-68](), [package.json:109-180](), [src/core/echarts.ts:20-22]()

## Core Dependencies and External Integration

ECharts is built on top of **ZRender** for graphics rendering and utilizes **tslib** for TypeScript runtime helpers [package.json:70-78]().

*   **ZRender**: The underlying 2D graphics library providing Canvas and SVG rendering engines.
*   **tslib**: Provides helper functions for compiled TypeScript code.
*   **Platform API**: Abstracted via ZRender to support cross-platform environments (Node.js, Web Workers, WeChat) [dist/echarts.js:84-140]().

The core instance manages the lifecycle of the ZRender instance and coordinates between the model and the view.

Sources: [package.json:69-72](), [src/core/echarts.ts:19-42](), [dist/echarts.js:58-84]()

## System Modules

### ECharts Core Instance
The `ECharts` class defined in `src/core/echarts.ts` is the primary entry point for chart instantiation, configuration updates, and lifecycle management [src/core/echarts.ts:118-180](). It orchestrates the `GlobalModel`, processes user events via `ECEventProcessor`, and manages updates through the main render loop.

For details, see [ECharts Core Instance](#2.1).

Sources: [src/core/echarts.ts:118-180](), [src/util/ECEventProcessor.ts]()

### Types System and Graphics
Centralized type definitions such as `ECUnitOption` and `ECElement` ensure consistency across option parsing and rendering [src/util/types.ts:93-144](). The graphics subsystem wraps ZRender primitives to provide high-level shape creation, element lifecycle management, and visual state proxies.

For details, see [Types System and Graphics](#2.2).

Sources: [src/util/types.ts:93-144](), [src/util/graphic.ts:103-131]()

### Data Management
Data management handles tabular and hierarchical inputs through `SeriesData`, performance-optimized internal storage via `DataStore`, and data pipelines supporting transformations like filtering and sorting [src/data/SeriesData.ts](), [src/data/DataStore.ts]().

For details, see [Data Management](#2.3).

Sources: [src/data/SeriesData.ts](), [src/data/DataStore.ts](), [src/core/echarts.ts:122-123]()

### Streaming and Scheduling
The `Scheduler` system coordinates task execution phases, enabling incremental rendering and progressive data processing for large datasets to maintain UI responsiveness during heavy rendering workloads [src/core/Scheduler.ts]().

For details, see [Streaming and Scheduling](#2.4).

Sources: [src/core/Scheduler.ts](), [src/core/echarts.ts:90]()

## Visual State Management

ECharts implements a sophisticated state system for interactive elements, located in `src/util/states.ts`. This manages states like hover (`emphasis`), `blur`, and `select` [src/util/states.ts:58-85]().

### State Management Mapping
```mermaid
graph TB
    subgraph "Code_Entities_src_util_states_ts"
        NORMAL["HOVER_STATE_NORMAL: 0"]
        BLUR["HOVER_STATE_BLUR: 1"]
        EMPHASIS["HOVER_STATE_EMPHASIS: 2"]
        
        FN_EMPHASIS["enterEmphasis()"]
        FN_BLUR["enterBlur()"]
        FN_SELECT["enterSelect()"]
    end
    
    subgraph "Visual_Logic"
        STATE_MAP["DisplayState normal | emphasis | blur | select"]
        LIFT["z2EmphasisLift / z2SelectLift"]
    end
    
    NORMAL --> STATE_MAP
    BLUR --> STATE_MAP
    EMPHASIS --> STATE_MAP
    
    FN_EMPHASIS --> LIFT
    FN_SELECT --> LIFT
```

Sources: [src/util/states.ts:58-85](), [src/util/types.ts:107-144]()

---

# Page: ECharts Core Instance

# ECharts Core Instance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/echarts.common.js](dist/echarts.common.js)
- [dist/echarts.common.js.map](dist/echarts.common.js.map)
- [dist/echarts.common.min.js](dist/echarts.common.min.js)
- [dist/echarts.js](dist/echarts.js)
- [dist/echarts.js.map](dist/echarts.js.map)
- [dist/echarts.min.js](dist/echarts.min.js)
- [dist/echarts.simple.js](dist/echarts.simple.js)
- [dist/echarts.simple.js.map](dist/echarts.simple.js.map)
- [dist/echarts.simple.min.js](dist/echarts.simple.min.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/chart/bar/BarView.ts](src/chart/bar/BarView.ts)
- [src/chart/map.ts](src/chart/map.ts)
- [src/chart/pie.ts](src/chart/pie.ts)
- [src/core/echarts.ts](src/core/echarts.ts)
- [src/echarts.ts](src/echarts.ts)
- [src/model/Global.ts](src/model/Global.ts)
- [src/model/OptionManager.ts](src/model/OptionManager.ts)
- [src/preprocessor/backwardCompat.ts](src/preprocessor/backwardCompat.ts)
- [src/preprocessor/helper/compatStyle.ts](src/preprocessor/helper/compatStyle.ts)
- [src/util/graphic.ts](src/util/graphic.ts)
- [src/util/model.ts](src/util/model.ts)
- [src/util/states.ts](src/util/states.ts)
- [src/util/types.ts](src/util/types.ts)
- [test/bar-race.html](test/bar-race.html)
- [test/option-replaceMerge.html](test/option-replaceMerge.html)

</details>



The ECharts Core Instance represents the main entry point and central orchestrator of the Apache ECharts library. This document covers the `ECharts` class definition, its initialization process, option management, lifecycle methods (`setOption`, `dispatchAction`, `resize`, `dispose`), event processing, and the main update loop.

For information about data management and processing, see [Data Management](#2.3). For details about the rendering pipeline and task scheduling, see [Streaming and Scheduling](#2.4).

## Overview

The `ECharts` class serves as the primary interface between user code and the internal ECharts architecture [src/core/echarts.ts:366-429](). Each chart instance manages its own rendering context, data models, coordinate systems, and event handling while coordinating the interaction between these subsystems.

### Core Instance Architecture

Title: "Core Instance Architecture"
```mermaid
graph TB
    EChartsInstance["EChartsInstance"]
    
    subgraph CoreDependencies
        ZRender["ZRender"]
        GlobalModel["GlobalModel"]
        ExtensionAPI["ExtensionAPI"]
        Scheduler["Scheduler"]
    end
    
    subgraph ManagementSystems
        CoordSysMgr["CoordinateSystemManager"]
        MessageCenter["MessageCenter"]
        ChartsViews["ChartView[]"]
        ComponentsViews["ComponentView[]"]
    end
    
    EChartsInstance --> ZRender
    EChartsInstance --> GlobalModel
    EChartsInstance --> ExtensionAPI
    EChartsInstance --> Scheduler
    EChartsInstance --> CoordSysMgr
    EChartsInstance --> MessageCenter
    EChartsInstance --> ChartsViews
    EChartsInstance --> ComponentsViews
```

Sources: [src/core/echarts.ts:366-429]()

## Class Structure

### Core Properties

The `ECharts` class maintains several critical private properties that coordinate the chart's functionality:

| Property | Type | Purpose |
|----------|------|---------|
| `_zr` | `zrender.ZRenderType` | Canvas/SVG rendering engine |
| `_model` | `GlobalModel` | Chart configuration and data model |
| `_api` | `ExtensionAPI` | Public API methods |
| `_scheduler` | `Scheduler` | Task execution pipeline |
| `_coordSysMgr` | `CoordinateSystemManager` | Coordinate system management |
| `_messageCenter` | `MessageCenter` | Event communication hub |
| `_chartsViews` | `ChartView[]` | Series rendering views |
| `_componentsViews` | `ComponentView[]` | Component rendering views |

Sources: [src/core/echarts.ts:381-407]()

### State Management Keys

The instance uses several internal keys to manage processing states and version control:
- `IN_MAIN_PROCESS_KEY` [src/core/echarts.ts:206-211]()
- `MAIN_PROCESS_VERSION_KEY` [src/core/echarts.ts:212-218]()
- `PENDING_UPDATE` [src/core/echarts.ts:219-228]()
- `CONNECT_STATUS_KEY` [src/core/echarts.ts:425-428]()

Sources: [src/core/echarts.ts:206-228](), [src/core/echarts.ts:425-428]()

## Initialization Process

### Constructor Flow

Title: "Constructor Initialization Flow"
```mermaid
sequenceDiagram
    participant User
    participant ECharts as "ECharts Constructor"
    participant ZRender
    participant Scheduler
    participant API as "ExtensionAPI"
    
    User ->> ECharts: new ECharts(dom, theme, opts)
    ECharts ->> ECharts: Initialize theme and locale
    ECharts ->> ZRender: zrender.init(dom, options)
    ZRender -->> ECharts: ZRender instance
    ECharts ->> ECharts: Create CoordinateSystemManager
    ECharts ->> API: createExtensionAPI(this)
    API -->> ECharts: ExtensionAPI instance
    ECharts ->> Scheduler: new Scheduler(this, api, processors, visuals)
    Scheduler -->> ECharts: Scheduler instance
    ECharts ->> ECharts: Initialize event handlers
    ECharts -->> User: ECharts instance
```

The constructor performs several critical initialization steps:
1. **Theme and Locale Setup**: Processes theme options and establishes localization using `createLocaleObject` [src/core/echarts.ts:454-464]().
2. **ZRender Initialization**: Creates the underlying rendering engine with specified options [src/core/echarts.ts:477-486]().
3. **Coordinate System Manager**: Instantiates `CoordinateSystemManager` [src/core/echarts.ts:503]().
4. **Extension API Creation**: Builds the public API interface via `new ExtensionAPI(this)` [src/core/echarts.ts:505]().
5. **Scheduler Setup**: Configures the task processing pipeline [src/core/echarts.ts:507]().
6. **Event System**: Establishes event handling and message passing [src/core/echarts.ts:517-522]().

Sources: [src/core/echarts.ts:430-525]()

## Core Methods

### setOption

The `setOption` method is the primary interface for configuring charts. It manages the `GlobalModel` and `OptionManager` lifecycle [src/core/echarts.ts:640-722]().

Title: "setOption Processing Flow"
```mermaid
flowchart TD
    Start["setOption() called"] --> InProcess{"In main process?"}
    InProcess -->|Yes| Error["Throw error"]
    InProcess -->|No| Disposed{"Instance disposed?"}
    Disposed -->|Yes| Warning["Log warning & return"]
    Disposed -->|No| ParseOpts["Parse options"]
    
    ParseOpts --> CreateModel{"Model exists & !notMerge?"}
    CreateModel -->|No| NewModel["Create new GlobalModel & OptionManager"]
    CreateModel -->|Yes| UpdateModel["Update existing model"]
    
    NewModel --> SetModel["model.setOption()"]
    UpdateModel --> SetModel
    
    SetModel --> LazyUpdate{"Lazy update?"}
    LazyUpdate -->|Yes| PendingUpdate["Set PENDING_UPDATE"]
    LazyUpdate -->|No| ImmediateUpdate["Call update methods"]
    
    PendingUpdate --> WakeZRender["zr.wakeUp()"]
    ImmediateUpdate --> Flush["zr.flush()"]
    
    WakeZRender --> End["Complete"]
    Flush --> TriggerEvents["Trigger updated events"]
    TriggerEvents --> End
```

Sources: [src/core/echarts.ts:640-722](), [src/model/Global.ts:201-250]()

### Frame Processing

The `_onframe` method handles both lazy updates and streaming progress. It ensures that visual states are synchronized before rendering [src/core/echarts.ts:527-606]().

Sources: [src/core/echarts.ts:527-606](), [src/core/Scheduler.ts:1-50]()

## Event System Integration

### Event Hierarchy

The `ECharts` class extends `Eventful` and integrates with multiple event systems using `ECEventProcessor` to normalize interaction data [src/core/echarts.ts:346-354](), [src/util/ECEventProcessor.ts:1-40]().

Title: "Event System Hierarchy"
```mermaid
graph TB
    EChartsEvents["ECharts Events"]
    
    subgraph ZRenderEvents
        MouseEvents["Mouse Events"]
        ElementEvents["Element Events"]
    end
    
    subgraph ChartEvents
        RenderedEvent["rendered"]
        FinishedEvent["finished"]
        ActionEvents["Action Events"]
    end
    
    subgraph InternalEvents
        MessageCenter["MessageCenter"]
        ProcessorEvents["ECEventProcessor"]
    end
    
    EChartsEvents --> MouseEvents
    EChartsEvents --> ElementEvents
    EChartsEvents --> RenderedEvent
    EChartsEvents --> FinishedEvent
    EChartsEvents --> ActionEvents
    EChartsEvents --> MessageCenter
    EChartsEvents --> ProcessorEvents
```

Sources: [src/core/echarts.ts:346-354](), [src/core/echarts.ts:275-278](), [src/util/ECEventProcessor.ts:1-40]()

## Lifecycle Management

### Main Process Control

The ECharts instance maintains strict control over main process execution to prevent nested updates and race conditions:
- Only one main process (`setOption`, `dispatchAction`, `resize`) can execute at a time [src/core/echarts.ts:201-211]().
- Exception: `dispatchAction` with `updateMethod: "none"` may be called during main process [src/core/echarts.ts:1005]().

Sources: [src/core/echarts.ts:201-211]()

### Update Methods

The instance provides several update methods with different scopes to optimize performance:
- `prepareAndUpdate`: Full preparation and update cycle [src/core/echarts.ts:1210]().
- `update`: Standard update with data processing [src/core/echarts.ts:1240]().
- `updateTransform`: Transform-only updates for coordinate systems [src/core/echarts.ts:1334]().
- `updateView`: View rendering updates without data processing [src/core/echarts.ts:1347]().
- `updateVisual`: Visual encoding updates [src/core/echarts.ts:1316]().
- `updateLayout`: Layout calculation updates [src/core/echarts.ts:1300]().

Sources: [src/core/echarts.ts:289-296](), [src/core/echarts.ts:1210-1350]()

## Integration Points

### Scheduler Integration

The ECharts instance delegates task processing to the `Scheduler`, which manages the execution of data processors and visual encoders [src/core/echarts.ts:507](), [src/core/Scheduler.ts:1-100]().

Sources: [src/core/echarts.ts:507](), [src/core/echarts.ts:574-597](), [src/core/Scheduler.ts:1-100]()

### ZRender Coordination

The instance manages `ZRender` lifecycle and coordinates rendering operations through throttled flushing and frame event bindings [src/core/echarts.ts:477-486](), [src/core/echarts.ts:517-521]().

Sources: [src/core/echarts.ts:477-486](), [src/core/echarts.ts:490](), [src/core/echarts.ts:517-521]()

---

# Page: Types System and Graphics

# Types System and Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/bar/BarView.ts](src/chart/bar/BarView.ts)
- [src/chart/helper/createGraphFromNodeEdge.ts](src/chart/helper/createGraphFromNodeEdge.ts)
- [src/chart/helper/createSeriesDataSimply.ts](src/chart/helper/createSeriesDataSimply.ts)
- [src/component/marker/MarkerView.ts](src/component/marker/MarkerView.ts)
- [src/component/timeline/SliderTimelineModel.ts](src/component/timeline/SliderTimelineModel.ts)
- [src/component/timeline/TimelineModel.ts](src/component/timeline/TimelineModel.ts)
- [src/component/title/install.ts](src/component/title/install.ts)
- [src/data/Graph.ts](src/data/Graph.ts)
- [src/data/Tree.ts](src/data/Tree.ts)
- [src/echarts.ts](src/echarts.ts)
- [src/model/Global.ts](src/model/Global.ts)
- [src/model/Model.ts](src/model/Model.ts)
- [src/model/OptionManager.ts](src/model/OptionManager.ts)
- [src/util/graphic.ts](src/util/graphic.ts)
- [src/util/model.ts](src/util/model.ts)
- [src/util/states.ts](src/util/states.ts)
- [src/util/types.ts](src/util/types.ts)
- [src/view/Component.ts](src/view/Component.ts)
- [test/bar-race.html](test/bar-race.html)
- [test/option-replaceMerge.html](test/option-replaceMerge.html)
- [test/sankey-emphasis.html](test/sankey-emphasis.html)

</details>



This document covers the foundational type definitions, graphic utilities, and visual state management systems that underpin ECharts' rendering capabilities. These systems provide the common interfaces, graphic primitives, and state management mechanisms used throughout the library.

For information about data processing and series management, see [Data Management](#2.3). For animation and transitions, see [Visual States and Animation](#5.2).

## Purpose and Scope

The Types System and Graphics layer provides:

- **Common Type Definitions**: Standardized interfaces and types used across all ECharts components [src/util/types.ts:20-26]().
- **Graphic Utilities**: Low-level graphic primitives, shape creation, and element manipulation functions wrapping ZRender [src/util/graphic.ts:114-142]().
- **State Management**: Visual state transitions for interactive behaviors (hover, selection, blur) and the state proxy system [src/util/states.ts:111-147]().
- **ZRender Integration**: Bridging between ECharts concepts and the underlying ZRender rendering engine [src/util/types.ts:28-56]().

Sources: [src/util/types.ts:20-26](), [src/util/types.ts:28-56](), [src/util/graphic.ts:114-142](), [src/util/states.ts:111-147]()

## Core Type System Architecture

The type system establishes the foundational contracts that all ECharts components must follow. It defines how elements, payloads, and component options are structured.

### Core Type Hierarchy

```mermaid
graph TB
    subgraph "CoreTypesLayer"
        ECElement[""ECElement<br/>src/util/types.ts""]
        DisplayState[""DisplayState<br/>normal | emphasis | blur | select""]
        ZRColor[""ZRColor<br/>ColorString | Gradient | Pattern""]
        ComponentOption[""ComponentOption<br/>Base component configuration""]
    end
    
    subgraph "DataTypes"
        OptionDataValue[""OptionDataValue<br/>string | number | Date | null""]
        ParsedValue[""ParsedValue<br/>ParsedValueNumeric | OrdinalRawValue""]
        SeriesDataType[""SeriesDataType<br/>main | node | edge""]
        CallbackDataParams[""CallbackDataParams<br/>src/util/types.ts""]
    end
    
    subgraph "LayoutAndPositionTypes"
        BoxLayoutOptionMixin[""BoxLayoutOptionMixin<br/>width, height, top, right, bottom, left""]
        AnimationOptionMixin[""AnimationOptionMixin<br/>Animation configuration""]
    end
    
    subgraph "EventSystemTypes"
        Payload[""Payload<br/>src/util/types.ts""]
        ECActionEvent[""ECActionEvent<br/>User-facing events""]
    end
    
    ECElement --> DisplayState
    ECElement --> ZRColor
    CallbackDataParams --> OptionDataValue
    ECActionEvent --> Payload
```

**Key Type Definitions**

| Type | Description | Source |
|:---|:---|:---|
| `ECElement` | Extension of ZRender `Element` adding `hoverState`, `selected`, and animation flags. | [src/util/types.ts:121-158]() |
| `Payload` | Interface for action objects dispatched via `dispatchAction`. | [src/util/types.ts:170-177]() |
| `CallbackDataParams` | The object passed to formatters and event listeners (contains `data`, `value`, `seriesName`, etc.). | [src/util/types.ts:164-166]() |
| `ZRColor` | Union type for all valid ECharts colors (string, gradients, or patterns). | [src/util/types.ts:82-82]() |

Sources: [src/util/types.ts:82-82](), [src/util/types.ts:121-158](), [src/util/types.ts:164-166](), [src/util/types.ts:170-177]()

## Graphic Utilities System

The graphic utilities provide the building blocks for creating and manipulating visual elements. These utilities wrap ZRender classes to provide ECharts-specific functionality like automatic state management and animation integration.

### Shape Creation and Registration

```mermaid
graph TB
    subgraph "ShapeCreationAPI"
        extendShape[""extendShape()<br/>src/util/graphic.ts""]
        extendPath[""extendPath()<br/>src/util/graphic.ts""]
        registerShape[""registerShape()<br/>src/util/graphic.ts""]
    end
    
    subgraph "BuiltInGraphicEntities"
        Circle[""Circle (zrender)""]
        Rect[""Rect (zrender)""]
        Sector[""Sector (zrender)""]
        Polyline[""Polyline (zrender)""]
    end
    
    subgraph "UtilityFunctions"
        subPixelOptimize[""subPixelOptimize()""]
        getShapeClass[""getShapeClass()""]
    end
    
    extendShape --> Rect
    registerShape --> "_customShapeMap"
    getShapeClass --> "_customShapeMap"
```

**Key Graphic Functions**

| Function | Role | Source |
|:---|:---|:---|
| `extendShape` | Creates a new shape class by extending ZRender `Path`. | [src/util/graphic.ts:114-116]() |
| `registerShape` | Registers a shape class so it can be used by name in `custom` series or `graphic` components. | [src/util/graphic.ts:140-142]() |
| `getShapeClass` | Retrieves a registered shape class from the internal `_customShapeMap`. | [src/util/graphic.ts:171-175]() |

Sources: [src/util/graphic.ts:114-116](), [src/util/graphic.ts:140-142](), [src/util/graphic.ts:171-175]()

## Element State Management

The state system manages visual transitions for interactive behaviors. ECharts elements support four primary states: `normal`, `emphasis` (hover), `blur`, and `select`.

### State Transitions and Z-Index

ECharts uses a "lift" mechanism to bring interactive elements to the front.

| State | Constant / Flag | Z-Index Lift | Source |
|:---|:---|:---|:---|
| **Normal** | `HOVER_STATE_NORMAL: 0` | 0 | [src/util/states.ts:78-78]() |
| **Blur** | `HOVER_STATE_BLUR: 1` | 0 | [src/util/states.ts:79-79]() |
| **Emphasis** | `HOVER_STATE_EMPHASIS: 2` | `Z2_EMPHASIS_LIFT: 10` | [src/util/states.ts:80-85]() |
| **Select** | `el.selected = true` | `Z2_SELECT_LIFT: 9` | [src/util/states.ts:86-86]() |

Sources: [src/util/states.ts:78-86]()

### Visual State Processing Pipeline

```mermaid
graph TD
    subgraph "InputTriggers"
        MouseEvent[""Mouse Over/Out""]
        ActionDispatch[""dispatchAction('highlight')""]
    end
    
    subgraph "StateLogic"
        doChangeHoverState[""doChangeHoverState()<br/>src/util/states.ts""]
        singleEnterEmphasis[""singleEnterEmphasis()<br/>src/util/states.ts""]
    end
    
    subgraph "VisualApplication"
        applyStates[""el.useStates()""]
        ZIndexUpdate[""Z-Index Lifting""]
    end
    
    MouseEvent --> doChangeHoverState
    ActionDispatch --> doChangeHoverState
    doChangeHoverState --> singleEnterEmphasis
    singleEnterEmphasis --> applyStates
```

**State Functions**

- `doChangeHoverState`: Updates the hover state flag and fires `onHoverStateChange` callbacks on elements [src/util/states.ts:111-116]().
- `singleEnterEmphasis`: Marks an element for emphasis state processing [src/util/states.ts:118-122]().
- `clearStates`: Recursively clears all states from an element and its children [src/util/states.ts:189-198]().

Sources: [src/util/states.ts:111-116](), [src/util/states.ts:118-122](), [src/util/states.ts:189-198]()

## Integration with Chart Components

The types and graphics systems provide the foundation for all chart implementations.

### Example: BarView Implementation

The `BarView` class demonstrates how these systems converge to render a chart:

```mermaid
graph TB
    subgraph "BarViewImplementation"
        render[""render()""]
        renderNormal[""_renderNormal()""]
    end
    
    subgraph "GraphicUtilitiesUsage"
        Rect[""new graphic.Rect()""]
        Sector[""new graphic.Sector()""]
        updateProps[""graphic.updateProps()""]
    end
    
    subgraph "StateAndLabelUsage"
        setStates[""setStatesStylesFromModel()""]
        setLabel[""setLabelStyle()""]
        toggleHover[""toggleHoverEmphasis()""]
    end
    
    render --> renderNormal
    renderNormal --> Rect
    renderNormal --> setStates
    renderNormal --> setLabel
    renderNormal --> toggleHover
    renderNormal --> updateProps
```

- **Graphic Elements**: Uses `Rect` for Cartesian bars and `Sector` for polar bars [src/chart/bar/BarView.ts:27-28]().
- **Style Mapping**: Uses `setStatesStylesFromModel` to sync visual states [src/chart/bar/BarView.ts:35-35]().
- **Animation**: Triggers entry and update animations via `updateProps` and `initProps` [src/chart/bar/BarView.ts:29-30]().

Sources: [src/chart/bar/BarView.ts:27-35](), [src/chart/bar/BarView.ts:122-144]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/helper/createSeriesData.ts](src/chart/helper/createSeriesData.ts)
- [src/chart/helper/labelHelper.ts](src/chart/helper/labelHelper.ts)
- [src/component/transform/filterTransform.ts](src/component/transform/filterTransform.ts)
- [src/component/transform/sortTransform.ts](src/component/transform/sortTransform.ts)
- [src/data/DataStore.ts](src/data/DataStore.ts)
- [src/data/SeriesData.ts](src/data/SeriesData.ts)
- [src/data/Source.ts](src/data/Source.ts)
- [src/data/helper/SeriesDataSchema.ts](src/data/helper/SeriesDataSchema.ts)
- [src/data/helper/createDimensions.ts](src/data/helper/createDimensions.ts)
- [src/data/helper/dataProvider.ts](src/data/helper/dataProvider.ts)
- [src/data/helper/dataStackHelper.ts](src/data/helper/dataStackHelper.ts)
- [src/data/helper/dataValueHelper.ts](src/data/helper/dataValueHelper.ts)
- [src/data/helper/dimensionHelper.ts](src/data/helper/dimensionHelper.ts)
- [src/data/helper/sourceHelper.ts](src/data/helper/sourceHelper.ts)
- [src/data/helper/sourceManager.ts](src/data/helper/sourceManager.ts)
- [src/data/helper/transform.ts](src/data/helper/transform.ts)
- [src/model/mixin/dataFormat.ts](src/model/mixin/dataFormat.ts)
- [src/processor/dataSample.ts](src/processor/dataSample.ts)
- [src/processor/dataStack.ts](src/processor/dataStack.ts)
- [test/area-stack.html](test/area-stack.html)
- [test/bar-stack-reverse.html](test/bar-stack-reverse.html)
- [test/data-transform.html](test/data-transform.html)
- [test/data/large-data.json](test/data/large-data.json)
- [test/line-sampling.html](test/line-sampling.html)
- [test/runTest/actions/line-sampling.json](test/runTest/actions/line-sampling.json)
- [test/sample-compare.html](test/sample-compare.html)
- [test/ut/spec/data/SeriesData.test.ts](test/ut/spec/data/SeriesData.test.ts)
- [test/ut/spec/data/createDimensions.test.ts](test/ut/spec/data/createDimensions.test.ts)
- [test/ut/spec/series/bar.test.ts](test/ut/spec/series/bar.test.ts)

</details>



The purpose and scope of this page is to document ECharts' data management architecture, detailing how raw data is ingested, stored, dimensioned, transformed, stacked, and prepared for visualization. The pipeline transitions raw configurations into high-performance `DataStore` chunks and `SeriesData` structures.

## Dataset Configuration and Source Management

The ingestion layer utilizes the `Source` class (`[src/data/Source.ts:94-187]()`) and `SourceManager` (`[src/data/helper/sourceManager.ts:133-152]()`) to manage raw datasets and data headers. ECharts supports multiple source formats including row-oriented arrays, object rows, keyed columns, and typed arrays (`[src/data/Source.ts:50-83]()`).

### Source Management Architecture

The following diagram bridges the natural language concepts of raw input handling and source coordination with their exact code entities.

```mermaid
graph TD
    Raw["OptionSourceData"] -->|"detectSourceFormat()"| Det["detectSourceFormat() [Source.ts]"]
    Det -->|"new SourceImpl()"| Src["Source Instance [Source.ts]"]
    Src -->|"metaRawOption"| SM["SourceManager [sourceManager.ts]"]
    SM -->|"prepareSource()"| Up["_getUpstreamSourceManagers()"]
    Up -->|"applyDataTransform()"| Trans["Data Transforms [transform.ts]"]
    Trans -->|"DataProvider"| Store["DataStore [DataStore.ts]"]
```
Sources: [src/data/Source.ts:50-209](), [src/data/helper/sourceManager.ts:133-203](), [src/data/helper/transform.ts:20-57]()

## DataStore Internals

`DataStore` (`[src/data/DataStore.ts:162-188]()`) is the high-performance multi-dimensional storage engine in ECharts. It avoids overhead by allocating chunks of typed or standard arrays (`[src/data/DataStore.ts:50-57](), [src/data/DataStore.ts:163]()`) for each dimension.

### Storage Layout and Chunks

```mermaid
classDiagram
    class DataStore {
        -_chunks: DataValueChunk[]
        -_indices: ArrayLike
        -_rawCount: number
        -_count: number
        +initData(provider, inputDimensions, dimValueGetter)
        +get(dimIndex, dataIndex)
        +filter(dimensions, callback)
        +modify(dimensions, callback)
    }
    class DefaultDataProvider {
        -_source: Source
        -_data: OptionSourceData
        +getItem(idx, out)
        +count()
    }
    DataStore --> DefaultDataProvider : uses provider
    DataStore *-- DataValueChunk : stores typed arrays
```
- **Dimension Types**: Supports `float`, `int`, `ordinal`, `number`, and `time` via `dataCtors` (`[src/data/DataStore.ts:50-57]()`).
- **Filtered Indices**: Maintains `_indices` as `CtorUint32Array` or `CtorUint16Array` to track active data subsets post-filtering or sorting without mutating raw data chunks (`[src/data/DataStore.ts:119-122](), [src/data/DataStore.ts:174-176]()`).
- **DimValueGetter**: Handles extraction of properties from complex data objects (`[src/data/DataStore.ts:79-85]()`).

Sources: [src/data/DataStore.ts:40-188](), [src/data/helper/dataProvider.ts:84-183]()

## SeriesData and Dimension Creation

`SeriesData` (`[src/data/SeriesData.ts:152-155]()`) wraps `DataStore` and provides high-level APIs for visual encoding, data iteration, and filtering used by series and components.

### Dimension Creation and Schema Pipeline

```mermaid
graph LR
    CD["coordDimensions [createDimensions.ts]"] --> P["prepareSeriesDataSchema()"]
    DD["dimensionsDefine"] --> P
    ED["encodeDefine"] --> P
    P -->|"SeriesDataSchema"| SDS["SeriesDataSchema [SeriesDataSchema.ts]"]
    SDS -->|"Dimensions Map"| SD["SeriesData [SeriesData.ts]"]
```
- **Schema Mapping**: `prepareSeriesDataSchema` (`[src/data/helper/createDimensions.ts:100-104]`) maps coordinate system requirements against user-defined `encode` and `dimensions`.
- **Dimension Omission**: For datasets with over 30 dimensions, unused dimensions can be omitted to optimize memory footprint (`[src/data/helper/createDimensions.ts:117-124]()`).
- **Ordinal Guessing**: `guessOrdinal` (`[src/data/Source.ts:178-184]()`) automatically detects categorical string dimensions.

Sources: [src/data/SeriesData.ts:151-174](), [src/data/helper/createDimensions.ts:81-158](), [src/data/helper/SeriesDataSchema.ts:1-41]()

## Data Processing Pipeline: Transforms, Sampling, and Stacking

ECharts executes data processing stages through registered stage handlers before rendering occurs.

### Processing Stages Flow

```mermaid
sequenceDiagram
    participant Sched as Scheduler
    participant Trans as applyDataTransform
    participant Samp as dataSample
    participant Stack as dataStack
    
    Sched->>Trans: Execute dataset transforms
    Trans->>Samp: Perform downsampling (lttb, minmax, average)
    Samp->>Stack: Execute stack calculations (dataStack.ts)
```
- **Transforms**: Piped or single transforms (`[src/data/helper/transform.ts:39-48]`, `[src/data/helper/sourceManager.ts:114-118]()`) modify dataset sources via external providers (`[src/data/helper/transform.ts:50-57]()`).
- **Downsampling**: `dataSample` (`[src/processor/dataSample.ts:75-121]()`) applies sampling algorithms such as `lttb`, `minmax`, `average`, `sum`, `max`, and `min` based on coordinate system extents and device pixel ratios (`[src/processor/dataSample.ts:98-116]()`).
- **Stacking**: `dataStack` (`[src/processor/dataStack.ts:40-47]()`) groups series by stack identifiers and computes cumulative values using strategies like `samesign`, `positive`, `negative`, and `all` (`[src/processor/dataStack.ts:110-158]()`), avoiding precision issues via `addSafe` (`[src/processor/dataStack.ts:25]()`).

Sources: [src/data/helper/transform.ts:39-160](), [src/processor/dataSample.ts:75-122](), [src/processor/dataStack.ts:40-160](), [src/data/helper/dataStackHelper.ts:59-150]()

## Data Formatting and Value Retrieval

Value parsing and formatting are handled by helper utilities that convert raw inputs into inner representation values.

- **parseDataValue**: Converts raw values according to dimension types (`number`, `time`, `ordinal`) (`[src/data/helper/dataValueHelper.ts:36-73]()`).
- **DataFormatMixin**: Provides methods like `getDataParams` and `getFormattedLabel` to generate template variables (`a`, `b`, `c`, `d`, `e`) and resolve template strings such as `{@dim}` for tooltips and labels (`[src/model/mixin/dataFormat.ts:53-175]()`).

Sources: [src/data/helper/dataValueHelper.ts:36-98](), [src/model/mixin/dataFormat.ts:43-185]()

---

# Page: Streaming and Scheduling

# Streaming and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/animation/basicTransition.ts](src/animation/basicTransition.ts)
- [src/chart/effectScatter/EffectScatterView.ts](src/chart/effectScatter/EffectScatterView.ts)
- [src/chart/helper/LargeLineDraw.ts](src/chart/helper/LargeLineDraw.ts)
- [src/chart/helper/LargeSymbolDraw.ts](src/chart/helper/LargeSymbolDraw.ts)
- [src/chart/lines/LinesView.ts](src/chart/lines/LinesView.ts)
- [src/chart/scatter/ScatterView.ts](src/chart/scatter/ScatterView.ts)
- [src/component/thumbnail/ThumbnailBridgeImpl.ts](src/component/thumbnail/ThumbnailBridgeImpl.ts)
- [src/component/thumbnail/ThumbnailView.ts](src/component/thumbnail/ThumbnailView.ts)
- [src/core/ExtensionAPI.ts](src/core/ExtensionAPI.ts)
- [src/core/Scheduler.ts](src/core/Scheduler.ts)
- [src/core/task.ts](src/core/task.ts)
- [src/layout/points.ts](src/layout/points.ts)
- [src/util/cycleCache.ts](src/util/cycleCache.ts)
- [test/bar-stream-large.html](test/bar-stream-large.html)
- [test/build/mktest-tpl-canvas-debug.html](test/build/mktest-tpl-canvas-debug.html)
- [test/build/mktest.js](test/build/mktest.js)
- [test/runTest/actions/stream-basic5.json](test/runTest/actions/stream-basic5.json)
- [test/stream-basic1.html](test/stream-basic1.html)
- [test/stream-basic2.html](test/stream-basic2.html)
- [test/stream-basic3.html](test/stream-basic3.html)
- [test/stream-basic4.html](test/stream-basic4.html)
- [test/stream-basic5.html](test/stream-basic5.html)

</details>



This wiki page documents Apache ECharts' task scheduling system, incremental data processing, progressive rendering pipelines, and large-scale visual optimization mechanisms. It details how the engine manages expensive data transformations and rendering cycles using frame-based execution to keep the UI thread responsive.

## 1. Overview of Task Scheduling & Streaming Architecture

The streaming and scheduling subsystem orchestrates data loading, processor execution (filtering, sorting, transforms), layout computation, and visual encoding. At its center are the `Scheduler` [src/core/Scheduler.ts:114-149]() and `Task` [src/core/task.ts:92-115]() classes, which organize work into discrete pipelines [src/core/Scheduler.ts:48-62]() capable of incremental chunking and frame-budgeted execution.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["PipelineManagement"] --> B["TaskExecution"]
        B --> C["IncrementalChunking"]
    end
    subgraph "CodeEntitySpace"
        D["Scheduler src/core/Scheduler.ts"] --> E["Task src/core/task.ts"]
        E --> F["pointsLayout src/layout/points.ts"]
    end
```
Sources: [src/core/Scheduler.ts:48-74](), [src/core/task.ts:86-115](), [src/layout/points.ts:29-40]()

## 2. The Scheduler and Task Lifecycle

The `Scheduler` instance manages data processors and visual stages across an ECharts instance [src/core/Scheduler.ts:114-149](). Tasks are created using `createTask` [src/core/task.ts:86-90]() and executed iteratively via their `perform()` method [src/core/task.ts:139-199]().

```mermaid
sequenceDiagram
    participant SCH as "Scheduler src/core/Scheduler.ts"
    participant T as "Task src/core/task.ts"
    participant P as "Progress src/layout/points.ts"
    
    SCH->>T: perform(performArgs)
    T->>T: check _dirty or planResult
    loop Progressive Data Chunks
        T->>P: progress(params, data)
        P-->>T: compute points / update layout
    end
    T-->>SCH: return unfinished status
```
Sources: [src/core/Scheduler.ts:114-149](), [src/core/task.ts:139-199](), [src/layout/points.ts:63-99]()

## 3. Progressive Rendering and Large Mode Optimizations

When rendering datasets with tens or hundreds of thousands of items, ECharts switches to large mode and progressive chunking. This is controlled via `PipelineContext` flags [src/core/Scheduler.ts:63-73]() and specialized renderers such as `LargeSymbolDraw` [src/chart/helper/LargeSymbolDraw.ts:54-136]() and `LargeLineDraw` [src/chart/helper/LargeLineDraw.ts:59-132]().

### Large Optimization & Streaming Reference

| Configuration / Class | File Location | Description |
|-----------------------|---------------|-------------|
| `PipelineContext` | `src/core/Scheduler.ts:63-73` | Defines flags like `progressiveRender` and `large` mode optimizations for current cycle. |
| `pointsLayout` | `src/layout/points.ts:29-40` | Computes coordinate mapping and allocates TypedArrays (`Float32Array`) when `large` is enabled. |
| `LargeSymbolPath` | `src/chart/helper/LargeSymbolDraw.ts:54-136` | Bypasses individual ZRender element overhead by batching symbol paths and utilizing `ctx.fillRect`. |
| `LargeLinesPath` | `src/chart/helper/LargeLineDraw.ts:59-132` | Batched line path construction for polyline or segment rendering in large series. |

Sources: [src/core/Scheduler.ts:63-73](), [src/layout/points.ts:29-65](), [src/chart/helper/LargeSymbolDraw.ts:54-136](), [src/chart/helper/LargeLineDraw.ts:59-132]()

```mermaid
graph TB
    subgraph "LargeModeAndStreaming"
        LS["PipelineContext large=true src/core/Scheduler.ts"] --> PL["pointsLayout src/layout/points.ts"]
        PL --> TA["Create Float32Array src/layout/points.ts"]
        TA --> LSD["LargeSymbolDraw src/chart/helper/LargeSymbolDraw.ts"]
        TA --> LLD["LargeLineDraw src/chart/helper/LargeLineDraw.ts"]
    end
```
Sources: [src/core/Scheduler.ts:63-73](), [src/layout/points.ts:39-65](), [src/chart/helper/LargeSymbolDraw.ts:54-136](), [src/chart/helper/LargeLineDraw.ts:59-132]()

## 4. Incremental View Rendering

Views implement incremental render methods to handle progressive data chunks sent by the scheduler. For example, `ScatterView` and `LinesView` handle incremental preparation and updates via `incrementalPrepareRender` and `incrementalRender` [src/chart/scatter/ScatterView.ts:55-70](), [src/chart/lines/LinesView.ts:107-127]().

Sources: [src/chart/scatter/ScatterView.ts:55-70](), [src/chart/lines/LinesView.ts:107-127]()

---

# Page: Components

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

# Page: Tooltip System

# Tooltip System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/axisPointer/AxisPointerModel.ts](src/component/axisPointer/AxisPointerModel.ts)
- [src/component/axisPointer/BaseAxisPointer.ts](src/component/axisPointer/BaseAxisPointer.ts)
- [src/component/axisPointer/CartesianAxisPointer.ts](src/component/axisPointer/CartesianAxisPointer.ts)
- [src/component/axisPointer/PolarAxisPointer.ts](src/component/axisPointer/PolarAxisPointer.ts)
- [src/component/axisPointer/SingleAxisPointer.ts](src/component/axisPointer/SingleAxisPointer.ts)
- [src/component/axisPointer/viewHelper.ts](src/component/axisPointer/viewHelper.ts)
- [src/component/brush/BrushModel.ts](src/component/brush/BrushModel.ts)
- [src/component/helper/BrushController.ts](src/component/helper/BrushController.ts)
- [src/component/parallel/ParallelView.ts](src/component/parallel/ParallelView.ts)
- [src/component/title.ts](src/component/title.ts)
- [src/component/tooltip/TooltipHTMLContent.ts](src/component/tooltip/TooltipHTMLContent.ts)
- [src/component/tooltip/TooltipModel.ts](src/component/tooltip/TooltipModel.ts)
- [src/component/tooltip/TooltipRichContent.ts](src/component/tooltip/TooltipRichContent.ts)
- [src/component/tooltip/TooltipView.ts](src/component/tooltip/TooltipView.ts)
- [src/component/tooltip/helper.ts](src/component/tooltip/helper.ts)
- [src/component/tooltip/seriesFormatTooltip.ts](src/component/tooltip/seriesFormatTooltip.ts)
- [src/component/tooltip/tooltipMarkup.ts](src/component/tooltip/tooltipMarkup.ts)
- [src/coord/single/singleAxisHelper.ts](src/coord/single/singleAxisHelper.ts)
- [src/model/Series.ts](src/model/Series.ts)
- [src/util/throttle.ts](src/util/throttle.ts)
- [test/data/iphone.png](test/data/iphone.png)
- [test/line-style.html](test/line-style.html)
- [test/runTest/actions/tooltip-domnode.json](test/runTest/actions/tooltip-domnode.json)
- [test/scatter-single-axis.html](test/scatter-single-axis.html)
- [test/tooltip-action.html](test/tooltip-action.html)
- [test/tooltip-alwaysShowContent.html](test/tooltip-alwaysShowContent.html)
- [test/tooltip-axisPointer.html](test/tooltip-axisPointer.html)
- [test/tooltip-cascade.html](test/tooltip-cascade.html)
- [test/tooltip-domnode.html](test/tooltip-domnode.html)
- [test/tooltip-lag-glitch.html](test/tooltip-lag-glitch.html)
- [test/tooltip-textStyle.html](test/tooltip-textStyle.html)
- [test/tooltip-touch.html](test/tooltip-touch.html)
- [test/tooltip-valueFormatter.html](test/tooltip-valueFormatter.html)
- [test/tooltip.html](test/tooltip.html)
- [test/tooltipTestHelper.js](test/tooltipTestHelper.js)
- [test/ut/spec/component/helper/BrushController.test.ts](test/ut/spec/component/helper/BrushController.test.ts)

</details>



## Purpose and Scope

The tooltip system provides interactive data display functionality that appears when users hover over or click on chart elements. It supports two rendering modes (HTML DOM-based and Canvas/SVG rich text), handles content formatting from various data sources, manages positioning and animations, and integrates with axis pointers for cross-reference displays.

For information about axis pointer functionality specifically, see [Axis System](#3.2). For data formatting utilities, see [Data Management](#2.3).

## Architecture Overview

The tooltip system consists of several key components that work together to provide comprehensive tooltip functionality:

### Tooltip System Architecture
```mermaid
graph TD
    TooltipView["TooltipView<br/>(Main Controller)"] --> TooltipModel["TooltipModel<br/>(Configuration)"]
    TooltipView --> HTMLContent["TooltipHTMLContent<br/>(HTML Renderer)"]
    TooltipView --> RichContent["TooltipRichContent<br/>(Canvas/SVG Renderer)"]
    TooltipView --> MarkupBuilder["TooltipMarkupStyleCreator<br/>(Content Builder)"]
    
    TooltipView --> SeriesIntegration["Series Integration"]
    SeriesIntegration --> SeriesModel["SeriesModel.formatTooltip()"]
    SeriesIntegration --> DefaultFormatter["defaultSeriesFormatTooltip()"]
    
    TooltipView --> AxisIntegration["Axis Pointer Integration"]
    AxisIntegration --> GlobalListener["globalListener"]
    AxisIntegration --> AxisHelper["axisHelper"]
    
    MarkupBuilder --> TooltipMarkup["tooltipMarkup utilities"]
    TooltipMarkup --> FragmentBuilder["buildTooltipMarkup()"]
    TooltipMarkup --> StyleCreator["TooltipMarkupStyleCreator"]
```
Sources: [src/component/tooltip/TooltipView.ts:138-217](), [src/component/tooltip/TooltipHTMLContent.ts:270-369](), [src/component/tooltip/TooltipRichContent.ts:30-218](), [src/component/tooltip/TooltipModel.ts:88-190]()

### Core Classes and Responsibilities

| Class | Primary Responsibility | Key Methods |
|-------|----------------------|-------------|
| `TooltipView` | Main controller, event handling, content coordination | `render()`, `manuallyShowTip()`, `manuallyHideTip()` |
| `TooltipHTMLContent` | HTML DOM-based tooltip rendering | `setContent()`, `show()`, `hide()`, `moveTo()` |
| `TooltipRichContent` | Canvas/SVG-based tooltip rendering | `setContent()`, `show()`, `hide()`, `moveTo()` |
| `TooltipModel` | Configuration management and option parsing | `get()`, default options |
| `TooltipMarkupStyleCreator` | Content markup generation for both render modes | `makeTooltipMarker()`, `wrapRichTextStyle()` |

Sources: [src/component/tooltip/TooltipView.ts:138-141](), [src/component/tooltip/TooltipHTMLContent.ts:270-273](), [src/component/tooltip/TooltipRichContent.ts:30-48](), [src/component/tooltip/tooltipMarkup.ts:515-578]()

## Rendering Modes

The tooltip system supports two distinct rendering approaches, selected via the `renderMode` option:

### Tooltip Rendering Modes
```mermaid
graph LR
    Config["tooltip.renderMode"] --> HTMLMode["'html'"]
    Config --> RichTextMode["'richText'"]
    Config --> AutoMode["'auto'"]
    
    HTMLMode --> HTMLContent["TooltipHTMLContent"]
    RichTextMode --> RichContent["TooltipRichContent"] 
    AutoMode --> Detection["Environment Detection"]
    Detection --> HTMLContent
    Detection --> RichContent
    
    HTMLContent --> DOMElement["HTML DOM Element"]
    HTMLContent --> CSSStyles["CSS Styling"]
    HTMLContent --> BrowserEvents["Browser Events"]
    
    RichContent --> ZRenderText["ZRender Text Element"]
    RichContent --> CanvasRender["Canvas/SVG Rendering"]
    RichContent --> ConstrainedLayout["Viewport Constrained"]
```
Sources: [src/component/tooltip/TooltipView.ts:169-176](), [src/component/tooltip/TooltipHTMLContent.ts:270-369](), [src/component/tooltip/TooltipRichContent.ts:50-121]()

### HTML Mode Features
- **Full CSS styling**: Support for transitions and transforms using vendor prefixes [src/component/tooltip/helper.ts:47-65]().
- **DOM-based positioning**: Calculations for `top` and `left` or CSS `transform` [src/component/tooltip/TooltipHTMLContent.ts:126-143]().
- **Interactive content**: Support for `enterable` mode where users can hover the tooltip itself [src/component/tooltip/TooltipHTMLContent.ts:233-252]().
- **Flexible attachment**: Tooltip can be appended to the body or a specific container via `appendTo` [src/component/tooltip/TooltipView.ts:174-176]().
- **Visual Arrows**: Support for border-colored arrows relative to the target [src/component/tooltip/TooltipHTMLContent.ts:61-104]().

### Rich Text Mode Features
- **Integrated Rendering**: Uses `zrender/src/graphic/Text` for Canvas/SVG compatibility [src/component/tooltip/TooltipRichContent.ts:94-108]().
- **Automatic Containment**: Default `confine: true` to prevent clipping [src/component/tooltip/helper.ts:27-33]().
- **Rich Text Markup**: Uses ECharts' rich text system to handle styling and markers [src/component/tooltip/TooltipRichContent.ts:96-103]().
- **Better performance**: Reduces DOM manipulation in complex visualization scenarios.

Sources: [src/component/tooltip/TooltipHTMLContent.ts:182-226](), [src/component/tooltip/TooltipRichContent.ts:78-139](), [src/component/tooltip/helper.ts:27-33]()

## Content Generation Pipeline

The tooltip content generation follows a structured pipeline that creates consistent formatting across different data sources:

### Data Flow for Tooltip Content
```mermaid
graph TD
    TriggerEvent["Mouse/Touch Event"] --> EventDispatcher["findEventDispatcher()"]
    EventDispatcher --> ContentSource["Determine Content Source"]
    
    ContentSource --> SeriesItem["Series Data Item"]
    ContentSource --> AxisData["Axis Coordinate Data"]
    ContentSource --> ComponentItem["Component Tooltip"]
    
    SeriesItem --> SeriesFormatter["SeriesModel.formatTooltip()"]
    SeriesFormatter --> DefaultFormat["defaultSeriesFormatTooltip()"]
    
    AxisData --> AxisFormatter["_showAxisTooltip()"]
    AxisFormatter --> MultiSeriesFormat["Multiple Series Processing"]
    
    ComponentItem --> ComponentFormat["Component Specific Formatter"]
    
    DefaultFormat --> MarkupFragment["TooltipMarkupBlockFragment"]
    MultiSeriesFormat --> MarkupFragment
    ComponentFormat --> MarkupFragment
    
    MarkupFragment --> MarkupBuilder["buildTooltipMarkup()"]
    MarkupBuilder --> StyledContent["Styled Content String"]
    
    StyledContent --> Renderer["Content Renderer"]
    Renderer --> Display["Tooltip Display"]
```
Sources: [src/component/tooltip/TooltipView.ts:446-506](), [src/component/tooltip/TooltipView.ts:524-646](), [src/component/tooltip/seriesFormatTooltip.ts:33-101](), [src/component/tooltip/tooltipMarkup.ts:390-411]()

### Markup System Architecture

The tooltip system uses a structured markup approach that abstracts away rendering mode differences:

### Tooltip Markup Abstraction
```mermaid
graph TB
    MarkupTypes["Tooltip Markup Types"]
    MarkupTypes --> SectionType["TooltipMarkupSection<br/>(header + blocks)"]
    MarkupTypes --> NameValueType["TooltipMarkupNameValueBlock<br/>(marker + name + value)"]
    
    Creation["createTooltipMarkup()"] --> SectionType
    Creation --> NameValueType
    
    SectionType --> SectionBuilder["buildSection()"]
    NameValueType --> NameValueBuilder["buildNameValue()"]
    
    SectionBuilder --> OrderingLogic["Block Sorting Logic"]
    OrderingLogic --> GapCalculation["Gap Level Calculation"]
    
    NameValueBuilder --> MarkerCreation["Tooltip Marker Generation"]
    MarkerCreation --> ValueFormatting["Value Formatting"]
    
    GapCalculation --> HTMLGaps["HTML_GAPS[0,10,20,30]"]
    GapCalculation --> RichGaps["RICH_TEXT_GAPS['','\n','\n\n','\n\n\n']"]
    
    ValueFormatting --> FinalContent["Final Rendered Content"]
```
Sources: [src/component/tooltip/tooltipMarkup.ts:185-193](), [src/component/tooltip/tooltipMarkup.ts:243-313](), [src/component/tooltip/tooltipMarkup.ts:315-376](), [src/component/tooltip/tooltipMarkup.ts:103-104]()

## Display and Positioning

The tooltip positioning system handles complex scenarios including viewport constraints, element-relative positioning, and dynamic repositioning:

### Positioning Logic
```mermaid
graph TD
    ShowRequest["Show Tooltip Request"] --> PositionCalc["Position Calculation"]
    PositionCalc --> PositionType["Determine Position Type"]
    
    PositionType --> FunctionPos["Function Position<br/>positionExpr(point, params, el, rect)"]
    PositionType --> ArrayPos["Array Position<br/>[x, y] coordinates"]
    PositionType --> ObjectPos["Object Position<br/>BoxLayoutOptionMixin"]
    PositionType --> StringPos["String Position<br/>'top'|'bottom'|'left'|'right'"]
    
    FunctionPos --> CustomCalc["Custom Position Logic"]
    ArrayPos --> PercentCalc["parsePercent() conversion"]
    ObjectPos --> LayoutCalc["getLayoutRect() calculation"]
    StringPos --> RelativeCalc["calcTooltipPosition()"]
    
    CustomCalc --> ConstraintCheck["Constraint Application"]
    PercentCalc --> ConstraintCheck
    LayoutCalc --> ConstraintCheck
    RelativeCalc --> ConstraintCheck
    
    ConstraintCheck --> ShouldConfine["shouldTooltipConfine()"]
    ShouldConfine --> ViewportClamp["confineTooltipPosition()"]
    ViewportClamp --> FinalPosition["Final Position"]
    
    FinalPosition --> ContentRenderer["Content Renderer"]
    ContentRenderer --> MoveTo["moveTo() call"]
```
Sources: [src/component/tooltip/TooltipView.ts:894-968](), [src/component/tooltip/helper.ts:27-33]()

### Position Configuration Options

| Position Type | Format | Description |
|---------------|--------|-------------|
| Function | `(point, params, dom, rect, size) => [x, y]` | Dynamic positioning with context [src/component/tooltip/TooltipView.ts:914-922]() |
| Array | `[x, y]` or `['50%', 100]` | Absolute or percentage coordinates [src/component/tooltip/TooltipView.ts:934-937]() |
| Object | `{left, top, ...}` | Layout box positioning using `BoxLayoutOptionMixin` [src/component/tooltip/TooltipView.ts:939-943]() |
| String | `'inside'` \| `'top'` \| ... | Relative to target element [src/component/tooltip/TooltipView.ts:945-947]() |

## Event Handling and Lifecycle

The tooltip system integrates with ECharts' global event handling to provide responsive interactions:

### Interaction Pipeline
```mermaid
graph TD
    GlobalEvents["Global Event System"] --> GlobalListener["globalListener.register()"]
    GlobalListener --> TriggerFilter["Trigger Mode Filter"]
    
    TriggerFilter --> MouseMove["'mousemove' events"]
    TriggerFilter --> Click["'click' events"]
    TriggerFilter --> None["'none' (API only)"]
    
    MouseMove --> TryShow["_tryShow()"]
    Click --> TryShow
    
    TryShow --> TargetAnalysis["Target Element Analysis"]
    TargetAnalysis --> SeriesDispatcher["Series Element"]
    TargetAnalysis --> ComponentDispatcher["Component Element"]
    TargetAnalysis --> AxisTrigger["Axis Coordinate Data"]
    
    SeriesDispatcher --> ShowSeriesItem["_showSeriesItemTooltip()"]
    ComponentDispatcher --> ShowComponent["_showComponentItemTooltip()"]
    AxisTrigger --> ShowAxis["_showAxisTooltip()"]
    
    ShowSeriesItem --> ShowOrMove["_showOrMove()"]
    ShowComponent --> ShowOrMove
    ShowAxis --> ShowOrMove
    
    ShowOrMove --> DelayLogic["Show Delay Logic"]
    DelayLogic --> ContentDisplay["Tooltip Display"]
    
    HideEvents["Hide Events"] --> HideLater["hideLater()"]
    HideLater --> HideDelay["Hide Delay Logic"]
    HideDelay --> Hide["hide()"]
```
Sources: [src/component/tooltip/TooltipView.ts:219-238](), [src/component/tooltip/TooltipView.ts:446-506](), [src/component/tooltip/TooltipView.ts:508-522]()

### Manual Control API

The tooltip system provides programmatic control through dispatch actions:

| Action Type | Parameters | Purpose |
|-------------|------------|---------|
| `showTip` | `{x, y}` \| `{seriesIndex, dataIndex}` | Show tooltip at coordinate or data point [src/component/tooltip/TooltipView.ts:286-381]() |
| `hideTip` | `{}` | Hide currently displayed tooltip [src/component/tooltip/TooltipView.ts:383-400]() |

## Integration with Components

### Axis Pointer Integration

The tooltip system closely integrates with axis pointers to provide coordinated cross-reference displays:

### Axis Pointer Connection
```mermaid
graph LR
    TooltipTrigger["tooltip.trigger: 'axis'"] --> AxisPointerSystem["Axis Pointer System"]
    AxisPointerSystem --> CoordSystemData["DataByCoordSys[]"]
    CoordSystemData --> AxisData["DataByAxis[]"]
    
    AxisData --> SeriesDataIndices["seriesDataIndices[]"]
    SeriesDataIndices --> TooltipContent["Axis Tooltip Content"]
    
    AxisPointerSystem --> VisualIndicator["Axis Pointer Visual"]
    VisualIndicator --> LinePointer["type: 'line'"]
    VisualIndicator --> ShadowPointer["type: 'shadow'"]
    VisualIndicator --> CrossPointer["type: 'cross'"]
    
    TooltipContent --> MultiSeriesDisplay["Multiple Series Display"]
```
Sources: [src/component/tooltip/TooltipView.ts:524-646](), [src/component/tooltip/TooltipView.ts:405-444]()

### Series Integration

Each series type can customize its tooltip formatting through the `formatTooltip()` method [src/model/Series.ts:101-106](). The default implementation `defaultSeriesFormatTooltip` inspects data dimensions and creates appropriate markup blocks [src/component/tooltip/seriesFormatTooltip.ts:33-101]().

## Configuration Options

The tooltip system provides extensive configuration through the `TooltipModel`:

### Core Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `show` | boolean | `true` | Enable/disable tooltip |
| `trigger` | `'item'` \| `'axis'` \| `'none'` | `'item'` | Trigger mode [src/component/tooltip/TooltipModel.ts:106]() |
| `renderMode` | `'auto'` \| `'html'` \| `'richText'` | `'auto'` | Rendering mode [src/component/tooltip/TooltipModel.ts:113]() |
| `confine` | boolean | `null` | Restrain content inside viewRect [src/component/tooltip/TooltipModel.ts:118]() |
| `transitionDuration` | number | `0.4` | Animation transition time in seconds [src/component/tooltip/TooltipModel.ts:125]() |
| `enterable` | boolean | `false` | Whether tooltip is mouse-interactive [src/component/tooltip/TooltipModel.ts:129]() |

Sources: [src/component/tooltip/TooltipModel.ts:94-187]()

---

# Page: Axis System

# Axis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/axis/AngleAxisView.ts](src/component/axis/AngleAxisView.ts)
- [src/component/axis/AxisBuilder.ts](src/component/axis/AxisBuilder.ts)
- [src/component/axis/CartesianAxisView.ts](src/component/axis/CartesianAxisView.ts)
- [src/component/axis/ParallelAxisView.ts](src/component/axis/ParallelAxisView.ts)
- [src/component/axis/RadiusAxisView.ts](src/component/axis/RadiusAxisView.ts)
- [src/component/axis/SingleAxisView.ts](src/component/axis/SingleAxisView.ts)
- [src/component/axis/axisAction.ts](src/component/axis/axisAction.ts)
- [src/component/axis/axisBreakHelper.ts](src/component/axis/axisBreakHelper.ts)
- [src/component/axis/axisBreakHelperImpl.ts](src/component/axis/axisBreakHelperImpl.ts)
- [src/component/dataZoom/AxisProxy.ts](src/component/dataZoom/AxisProxy.ts)
- [src/component/helper/BrushTargetManager.ts](src/component/helper/BrushTargetManager.ts)
- [src/component/marker/MarkerModel.ts](src/component/marker/MarkerModel.ts)
- [src/component/radar/RadarView.ts](src/component/radar/RadarView.ts)
- [src/coord/Axis.ts](src/coord/Axis.ts)
- [src/coord/CoordinateSystem.ts](src/coord/CoordinateSystem.ts)
- [src/coord/axisAlignTicks.ts](src/coord/axisAlignTicks.ts)
- [src/coord/axisCommonTypes.ts](src/coord/axisCommonTypes.ts)
- [src/coord/axisDefault.ts](src/coord/axisDefault.ts)
- [src/coord/axisHelper.ts](src/coord/axisHelper.ts)
- [src/coord/axisNiceTicks.ts](src/coord/axisNiceTicks.ts)
- [src/coord/axisTickLabelBuilder.ts](src/coord/axisTickLabelBuilder.ts)
- [src/coord/cartesian/Cartesian2D.ts](src/coord/cartesian/Cartesian2D.ts)
- [src/coord/cartesian/Grid.ts](src/coord/cartesian/Grid.ts)
- [src/coord/parallel/Parallel.ts](src/coord/parallel/Parallel.ts)
- [src/coord/polar/polarCreator.ts](src/coord/polar/polarCreator.ts)
- [src/coord/radar/Radar.ts](src/coord/radar/Radar.ts)
- [src/coord/radar/RadarModel.ts](src/coord/radar/RadarModel.ts)
- [src/coord/scaleRawExtentInfo.ts](src/coord/scaleRawExtentInfo.ts)
- [src/coord/single/AxisModel.ts](src/coord/single/AxisModel.ts)
- [src/coord/single/Single.ts](src/coord/single/Single.ts)
- [src/coord/single/singleCreator.ts](src/coord/single/singleCreator.ts)
- [src/layout/barGrid.ts](src/layout/barGrid.ts)
- [src/layout/barPolar.ts](src/layout/barPolar.ts)
- [src/scale/Interval.ts](src/scale/Interval.ts)
- [src/scale/Log.ts](src/scale/Log.ts)
- [src/scale/Ordinal.ts](src/scale/Ordinal.ts)
- [src/scale/Scale.ts](src/scale/Scale.ts)
- [src/scale/Time.ts](src/scale/Time.ts)
- [src/scale/break.ts](src/scale/break.ts)
- [src/scale/breakImpl.ts](src/scale/breakImpl.ts)
- [src/scale/helper.ts](src/scale/helper.ts)
- [src/scale/scaleMapper.ts](src/scale/scaleMapper.ts)
- [src/util/format.ts](src/util/format.ts)
- [src/util/time.ts](src/util/time.ts)
- [test/axis-break.html](test/axis-break.html)
- [test/axis-customTicks.html](test/axis-customTicks.html)
- [test/bar-startValue.html](test/bar-startValue.html)
- [test/logScale.html](test/logScale.html)
- [test/runTest/actions/logScale.json](test/runTest/actions/logScale.json)
- [test/timeScale.html](test/timeScale.html)
- [test/timeZone.html](test/timeZone.html)
- [test/ut/spec/util/time.test.ts](test/ut/spec/util/time.test.ts)

</details>



The axis system in Apache ECharts provides the foundational infrastructure for creating, configuring, and rendering chart axes. This system handles scale management, tick generation, label formatting, visual element construction, and coordinate transformations across different chart types and coordinate systems.

For information about specific chart types that use axes, see [Chart Types](#4). For tooltip and interaction features that work with axes, see [Tooltip System](#3.1).

## Overview

The axis system is built around several core abstractions that work together to transform data values into visual coordinate spaces:

```mermaid
graph TB
    subgraph "Data Layer"
        RawData["Raw Data Values"]
        ScaleInput["Scale Input"]
    end
    
    subgraph "Scale Layer"
        Scale["Scale<br/>src/scale/Scale.ts"]
        TimeScale["TimeScale<br/>src/scale/Time.ts"]
        OrdinalScale["OrdinalScale<br/>src/scale/Ordinal.ts"]
        IntervalScale["IntervalScale<br/>src/scale/Interval.ts"]
        LogScale["LogScale<br/>src/scale/Log.ts"]
    end
    
    subgraph "Axis Core"
        Axis["Axis<br/>src/coord/Axis.ts"]
        AxisModel["AxisBaseModel<br/>src/coord/AxisBaseModel.ts"]
    end
    
    subgraph "Coordinate Systems"
        Grid["Grid<br/>src/coord/cartesian/Grid.ts"]
        Cartesian2D["Cartesian2D"]
        Axis2D["Axis2D<br/>src/coord/cartesian/Axis2D.ts"]
    end
    
    subgraph "Visual Construction"
        AxisBuilder["AxisBuilder<br/>src/component/axis/AxisBuilder.ts"]
        AxisView["CartesianAxisView<br/>src/component/axis/CartesianAxisView.ts"]
    end
    
    RawData --> ScaleInput
    ScaleInput --> Scale
    Scale --> TimeScale
    Scale --> OrdinalScale
    Scale --> IntervalScale
    Scale --> LogScale
    
    Scale --> Axis
    AxisModel --> Axis
    Axis --> Axis2D
    
    Grid --> Cartesian2D
    Cartesian2D --> Axis2D
    
    Axis --> AxisBuilder
    AxisModel --> AxisBuilder
    AxisBuilder --> AxisView
```

**Core Architecture Components**

Sources: [src/component/axis/AxisBuilder.ts:129-218](), [src/coord/Axis.ts:54-88](), [src/scale/Scale.ts:55-87]()

## Scale Management

Scales are responsible for transforming data values into normalized coordinates and generating tick positions. Each scale type handles different data characteristics:

```mermaid
graph LR
    subgraph "Scale Types"
        IntervalScale["IntervalScale<br/>Continuous numeric data"]
        TimeScale["TimeScale<br/>Time series data"]
        OrdinalScale["OrdinalScale<br/>Categorical data"]  
        LogScale["LogScale<br/>Logarithmic scaling"]
    end
    
    subgraph "Core Methods"
        Parse["parse(val)<br/>Data input validation"]
        Normalize["normalize(val)<br/>[0,1] mapping"]
        Scale_Method["scale(val)<br/>Coordinate output"]
        GetTicks["getTicks()<br/>Tick generation"]
        CalcExtent["calcNiceExtent()<br/>Range optimization"]
    end
    
    IntervalScale --> Parse
    TimeScale --> Parse
    OrdinalScale --> Parse
    LogScale --> Parse
    
    Parse --> Normalize
    Normalize --> Scale_Method
    Scale_Method --> GetTicks
    GetTicks --> CalcExtent
```

### Scale Selection and Creation

The system automatically selects appropriate scales based on axis configuration:

```mermaid
flowchart TD
    AxisType{axis.type}
    AxisType -->|"category"| CreateOrdinal["new OrdinalScale()"]
    AxisType -->|"time"| CreateTime["new TimeScale()"]
    AxisType -->|"value"| CreateInterval["new IntervalScale()"]
    AxisType -->|"log"| CreateLog["new LogScale()"]
    
    CreateOrdinal --> ConfigureOrdinal["Configure ordinalMeta<br/>Category mappings"]
    CreateTime --> ConfigureTime["Configure locale, UTC<br/>Time formatting"]
    CreateInterval --> ConfigureInterval["Configure splitNumber<br/>Nice extent calculation"]
    CreateLog --> ConfigureLog["Configure logBase<br/>Logarithmic transformation"]
```

**Time Scale Tick Generation**

The `TimeScale` implements sophisticated tick generation for temporal data, using a hierarchy of units defined in `primaryTimeUnits` [src/util/time.ts:74-75]().

| Method | Purpose | Implementation |
|----------|---------------|----------------|
| `getTicks()` | Main entry point for temporal tick calculation | [src/scale/Time.ts:173-208]() |
| `getIntervalTicks()` | Generates ticks based on calculated interval units | [src/scale/Time.ts:240-300]() |
| `getFormattedLabel()` | Formats time labels using leveled dictionaries | [src/scale/Time.ts:165-171]() |

Sources: [src/coord/axisHelper.ts:82-133](), [src/scale/Time.ts:124-208](), [src/coord/axisCommonTypes.ts:34-38]()

## Axis Core Functionality

The `Axis` class provides the fundamental coordinate transformation and data mapping capabilities:

```mermaid
graph TB
    subgraph "Axis Interface"
        DataToCoord["dataToCoord(data)<br/>Data → Pixel coordinates"]
        CoordToData["coordToData(coord)<br/>Pixel → Data values"]
        GetTicksCoords["getTicksCoords()<br/>Tick positioning"]
        GetExtent["getExtent()<br/>Axis range bounds"]
    end
    
    subgraph "Internal State"
        Scale_Ref["scale: Scale<br/>Data transformation"]
        Extent["_extent: [number, number]<br/>Pixel coordinates"]
        OnBand["onBand: boolean<br/>Category spacing mode"]
        Inverse["inverse: boolean<br/>Direction control"]
    end
    
    subgraph "Coordinate Conversion"
        LinearMap["linearMap()<br/>src/util/number.ts"]
        Normalize["scale.normalize()"]
        ScaleMethod["scale.scale()"]
    end
    
    DataToCoord --> Normalize
    Normalize --> LinearMap
    LinearMap --> DataToCoord
    
    CoordToData --> LinearMap
    LinearMap --> ScaleMethod
    ScaleMethod --> CoordToData
    
    Scale_Ref --> Normalize
    Scale_Ref --> ScaleMethod
    Extent --> LinearMap
    OnBand --> DataToCoord
    Inverse --> GetExtent
```

**Key Transformation Methods**

| Method | Purpose | Implementation Location |
|--------|---------|------------------------|
| `dataToCoord()` | Convert data value to pixel position | [src/coord/Axis.ts:139-144]() |
| `coordToData()` | Convert pixel position to data value | [src/coord/Axis.ts:148-151]() |
| `getTicksCoords()` | Generate positioned tick coordinates | [src/coord/Axis.ts:167-200]() |
| `getBandWidth()` | Calculate category band spacing | [src/coord/Axis.ts:202-218]() |

Sources: [src/coord/Axis.ts:60-218](), [src/coord/cartesian/Axis2D.ts:37-86]()

## Axis Visual Construction

The `AxisBuilder` class orchestrates the creation of all visual axis elements through a modular building system:

```mermaid
graph TD
    subgraph "AxisBuilder Build Process"
        BuildCall["build(axisPartNameMap)"]
        
        BuildCall --> AxisLine["axisLine<br/>Main axis line + arrows"]
        BuildCall --> TickEstimate["axisTickLabelEstimate<br/>Size measurement phase"]  
        BuildCall --> TickDetermine["axisTickLabelDetermine<br/>Final positioning phase"]
        BuildCall --> AxisName["axisName<br/>Axis title positioning"]
    end
    
    subgraph "Builder Components"
        LineBuilder["Line + Symbol creation"]
        TickBuilder["Major/Minor tick generation"]
        LabelBuilder["Text positioning & formatting"]
        NameBuilder["Title placement & collision"]
    end
    
    subgraph "Shared Context"
        SharedCtx["AxisBuilderSharedContext<br/>Cross-axis overlap resolution"]
        LabelLayout["LabelLayoutWithGeometry<br/>Collision detection data"]
        NameOverlap["resolveAxisNameOverlap<br/>Title positioning strategy"]
    end
    
    AxisLine --> LineBuilder
    TickEstimate --> LabelBuilder
    TickDetermine --> TickBuilder
    TickDetermine --> LabelBuilder
    AxisName --> NameBuilder
    
    LabelBuilder --> SharedCtx
    NameBuilder --> SharedCtx
    SharedCtx --> LabelLayout
    SharedCtx --> NameOverlap
```

**Axis Breaks and Rendering**

Axis breaks allow skipping ranges in the data. The system handles these through:
- **Visual Mapping**: `getAxisBreakHelper` [src/component/axis/AxisBuilder.ts:67]() provides tools to render zigzag lines or gap areas.
- **Action Handling**: `AXIS_BREAK_EXPAND_ACTION_TYPE` [src/component/axis/AxisBuilder.ts:68]() manages interactive expansion of broken ranges.
- **Scale Integration**: `getScaleBreakHelper` [src/component/axis/AxisBuilder.ts:69]() coordinates the data transformation through broken segments.

Sources: [src/component/axis/AxisBuilder.ts:66-70]()

## Tick and Label Management

The system provides sophisticated tick generation and label formatting capabilities:

```mermaid
flowchart LR
    subgraph "Tick Generation"
        AxisTicks["createAxisTicks()<br/>src/coord/axisTickLabelBuilder.ts"]
        TickCoords["getTicksCoords()<br/>Position calculation"]
        MinorTicks["getMinorTicksCoords()<br/>Sub-interval ticks"]
    end
    
    subgraph "Label Processing"
        AxisLabels["createAxisLabels()<br/>Text creation"]
        LabelFormatter["makeLabelFormatter()<br/>Value → String conversion"]
        HideOverlap["hideOverlap()<br/>Collision resolution"]
    end
    
    subgraph "Layout Resolution"
        CategoryInterval["calculateCategoryInterval()<br/>Category spacing optimization"]
        FixMinMax["fixMinMaxLabelShow()<br/>Boundary label enforcement"]
        LabelGeometry["computeLabelGeometry()<br/>Bounding box calculation"]
    end
    
    AxisTicks --> TickCoords
    TickCoords --> MinorTicks
    
    AxisLabels --> LabelFormatter
    LabelFormatter --> HideOverlap
    
    HideOverlap --> CategoryInterval
    CategoryInterval --> FixMinMax
    FixMinMax --> LabelGeometry
```

**Label Formatting System**

The `makeValueReadable` function [src/util/format.ts:64-107]() ensures data is user-friendly for labels. Different axis types use specialized formatting strategies:

| Axis Type | Formatter Strategy | Key Features |
|-----------|-----------|--------------|
| `category` | `AxisLabelCategoryFormatter` | Index-based lookup, custom intervals [src/coord/axisCommonTypes.ts:34-36]() |
| `value` | `AxisLabelValueFormatter` | Numeric precision handling, `addCommas` [src/util/format.ts:32-39]() |
| `time` | `leveledFormat` | Hierarchical time formatting based on `PrimaryTimeUnit` [src/util/time.ts:50-55]() |
| `log` | `AxisLabelValueFormatter` | Exponential notation via `LogScale` [src/scale/Log.ts:156-161]() |

Sources: [src/coord/axisHelper.ts:179-186](), [src/util/format.ts:64-107]()

## Integration with Coordinate Systems

Axes integrate tightly with coordinate systems like `Grid` [src/coord/cartesian/Grid.ts:103]() to provide complete spatial mapping:

```mermaid
graph TB
    subgraph "Grid Coordinate System"
        Grid["Grid<br/>src/coord/cartesian/Grid.ts"]
        GridModel["GridModel<br/>Configuration container"]
        
        Grid --> XAxes["X Axes<br/>Horizontal positioning"]
        Grid --> YAxes["Y Axes<br/>Vertical positioning"] 
        Grid --> Cartesian["Cartesian2D<br/>Combined coordinate space"]
    end
    
    subgraph "Axis Integration"
        AxisModel["CartesianAxisModel<br/>src/coord/cartesian/AxisModel.ts"]
        Axis2D["Axis2D<br/>src/coord/cartesian/Axis2D.ts"]
        AxisView["CartesianAxisView<br/>src/component/axis/CartesianAxisView.ts"]
    end
    
    subgraph "Layout Process"
        UpdateScale["_updateScale()<br/>Data extent calculation"]
        Resize["resize()<br/>Pixel space allocation"]
        AxisBuilders["createAxisBuilders()<br/>Visual element creation"]
    end
    
    GridModel --> Grid
    AxisModel --> Axis2D
    Axis2D --> XAxes
    Axis2D --> YAxes
    
    Grid --> UpdateScale
    UpdateScale --> Resize
    Resize --> AxisBuilders
    AxisBuilders --> AxisView
```

**Grid Layout Coordination**

The grid system manages multiple axes through coordination mechanisms:
- **Tick Alignment**: `scaleCalcAlign` [src/coord/cartesian/Grid.ts:165-168]() synchronizes intervals between multiple value axes.
- **OnZero Positioning**: `fixAxisOnZero` [src/coord/cartesian/Grid.ts:180-183]() handles axes intersection.
- **Label Containment**: Grid layout logic in `Grid.ts` [src/coord/cartesian/Grid.ts:130-132]() adjusts the grid rect to prevent label overflow.

Sources: [src/coord/cartesian/Grid.ts:103-184]()

## Configuration and Defaults

The axis system provides extensive configuration through a hierarchical option system:

| Configuration Level | File | Purpose |
|-------------------|------|---------|
| Base Defaults | [src/coord/axisDefault.ts:24-143]() | Universal axis settings (z-index, axisLine, splitLine) |  
| Type Overrides | [src/coord/axisDefault.ts:146-231]() | Scale-specific defaults for category, value, time, and log |
| Model Configuration | [src/coord/axisCommonTypes.ts:40-150]() | Option interface definitions (min/max, breaks, silent) |
| Builder Parameters | [src/component/axis/AxisBuilder.ts:131-195]() | Visual construction settings (rotation, direction, offset) |

**Default Configurations by Type**

```mermaid
graph LR
    BaseDefault["defaultOption<br/>Universal settings"]
    
    BaseDefault --> CategoryAxis["categoryAxis<br/>boundaryGap: true<br/>splitLine.show: false"]
    BaseDefault --> ValueAxis["valueAxis<br/>boundaryGap: [0,0]<br/>splitNumber: 5"]
    BaseDefault --> TimeAxis["timeAxis<br/>splitNumber: 6<br/>showMinLabel: false"]
    BaseDefault --> LogAxis["logAxis<br/>logBase: 10"]
    
    CategoryAxis --> AlignWithLabel["axisTick.alignWithLabel<br/>interval: 'auto'"]
    ValueAxis --> MinorTicks["minorTick config<br/>minorSplitLine setup"]
    TimeAxis --> RichLabels["Rich text formatting<br/>Primary style emphasis"]
```

Sources: [src/coord/axisDefault.ts:24-231](), [src/coord/axisCommonTypes.ts:40-150]()

---

# Page: Legend System

# Legend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/source-release/prepareReleaseMaterials.js](build/source-release/prepareReleaseMaterials.js)
- [build/source-release/template/announce-release.tpl](build/source-release/template/announce-release.tpl)
- [build/source-release/template/vote-release.tpl](build/source-release/template/vote-release.tpl)
- [build/source-release/template/vote-result.tpl](build/source-release/template/vote-result.tpl)
- [src/chart/custom/install.ts](src/chart/custom/install.ts)
- [src/chart/line/LineSeries.ts](src/chart/line/LineSeries.ts)
- [src/chart/line/LineView.ts](src/chart/line/LineView.ts)
- [src/chart/line/helper.ts](src/chart/line/helper.ts)
- [src/chart/line/install.ts](src/chart/line/install.ts)
- [src/chart/line/poly.ts](src/chart/line/poly.ts)
- [src/component/legend/LegendModel.ts](src/component/legend/LegendModel.ts)
- [src/component/legend/LegendView.ts](src/component/legend/LegendView.ts)
- [src/component/radar/install.ts](src/component/radar/install.ts)
- [src/util/symbol.ts](src/util/symbol.ts)
- [test/legend-style.html](test/legend-style.html)
- [test/legend.html](test/legend.html)
- [test/polyline-gon-event.html](test/polyline-gon-event.html)
- [test/runTest/actions/polyline-gon-event.json](test/runTest/actions/polyline-gon-event.json)
- [test/touch-test.html](test/touch-test.html)

</details>



The Legend System manages the rendering, interaction, and state management of chart legends in Apache ECharts. It provides visual indicators for series data, handles user interactions for toggling series visibility, and supports both static and scrollable legend layouts. The system coordinates between legend configuration, visual presentation, and series data to create interactive legend components.

## System Architecture

The Legend System follows a Model-View architecture with specialized components for plain and scrollable legend behaviors.

Title: Legend System Component Architecture
```mermaid
graph TB
    subgraph "Legend_Core"
        Model["LegendModel src/component/legend/LegendModel.ts"] --> View["LegendView src/component/legend/LegendView.ts"]
        Model --> ScrollView["ScrollableLegendView src/component/legend/ScrollableLegendView.ts"]
    end
    
    subgraph "Rendering_Components"
        View --> ContentGrp["_contentGroup"]
        View --> SelectorGrp["_selectorGroup"]
        ScrollView --> ControllerGrp["_controllerGroup"]
    end
    
    subgraph "Series_Integration"
        Series["SeriesModel src/model/Series.ts"] --> Model
        LineSeries["LineSeriesModel src/chart/line/LineSeries.ts"] --> GetIcon["getLegendIcon"]
    end
```
Sources: [src/component/legend/LegendModel.ts:245-250](), [src/component/legend/LegendView.ts:61-92](), [src/chart/line/LineSeries.ts:137-146]()

## Core Components

### LegendModel

The `LegendModel` class (`src/component/legend/LegendModel.ts`) manages legend configuration, data processing, and state management. It extends `ComponentModel` and handles legend item data, selection states, and layout properties.

Title: LegendModel Data Flow and State Management
```mermaid
graph TB
    subgraph "LegendModel_Internals"
        Init["init"] --> UpdateData["_updateData"]
        UpdateData --> ScanSeries["ecModel.eachRawSeries"]
        Select["select"] --> UpdateOption["this.option.selected"]
        IsSelected["isSelected"] --> CheckOption["this.option.selected"]
    end

    subgraph "Code_Entities"
        Option["LegendOption"]
        SelectorOpt["LegendSelectorButtonOption"]
    end

    LegendModelClz["LegendModel"] --> Option
    LegendModelClz --> SelectorOpt
```
Sources: [src/component/legend/LegendModel.ts:162-243](), [src/component/legend/LegendModel.ts:64-67]()

### LegendView

The `LegendView` class (`src/component/legend/LegendView.ts`) handles the visual rendering of legend items, event handling, and layout management for basic legends.

| Method | Purpose | Key Functionality |
|--------|---------|------------------|
| `render()` | Main entry point | Orchestrates `renderInner` and `layoutInner` [src/component/legend/LegendView.ts:104-166]() |
| `renderInner()` | Create legend items | Iterates over `legendModel.getData()` to create symbols and labels [src/component/legend/LegendView.ts:174-326]() |
| `_createItem()` | Build individual item | Constructs `graphic.Group` containing icon and text [src/component/legend/LegendView.ts:385-517]() |
| `layoutInner()` | Position elements | Calculates `mainRect` using `layoutUtil.box` [src/component/legend/LegendView.ts:519-588]() |

Sources: [src/component/legend/LegendView.ts:61-166](), [src/component/legend/LegendView.ts:174-326]()

## Legend Item Creation and Rendering

The legend item creation process transforms series data into interactive visual elements with icons, labels, and event handlers.

### Icon Generation and getLegendIcon

Legend icons are generated via the `getLegendIcon` interface. Series types like `line` or `radar` can override this to provide specialized visual representations (e.g., a line with a symbol in the middle).

*   **Line Series Implementation**: `LineSeriesModel.getLegendIcon` creates a `Group` containing both a horizontal line and a central symbol [src/chart/line/LineSeries.ts:236-266]().
*   **Symbol Factory**: The `createSymbol` utility in `src/util/symbol.ts` provides standard shapes like `circle`, `rect`, `roundRect`, `triangle`, etc. [src/util/symbol.ts:178-196]().

Sources: [src/chart/line/LineSeries.ts:236-266](), [src/util/symbol.ts:178-196]()

## Selection Management

The legend system provides selection management with support for `single` or `multiple` modes.

*   **selectedMode**: Defined in `LegendOption`, it can be `boolean`, `'single'`, or `'multiple'` [src/component/legend/LegendModel.ts:201]().
*   **Interaction**: When a legend item is clicked, `LegendView` dispatches a `legendToggleSelect` action [src/component/legend/LegendView.ts:725-730]().
*   **Visual Syncing**: Legend items use an `inactiveColor` when the associated series is deselected [src/component/legend/LegendModel.ts:99](), [src/component/legend/LegendView.ts:613-616]().

Sources: [src/component/legend/LegendModel.ts:99](), [src/component/legend/LegendModel.ts:201](), [src/component/legend/LegendView.ts:613-616]()

## Scrollable Legend Support

`ScrollableLegendView` extends `LegendView` to handle large numbers of legend items by adding pagination controls.

Title: Scrollable Legend Pagination Flow
```mermaid
graph TD
    subgraph "Pagination_Logic"
        LayoutContent["_layoutContentAndController"] --> PageInfo["PageInfo"]
        PageGo["_pageGo"] --> CurrIndex["_currentIndex"]
        UpdatePage["_updatePageInfoView"] --> PageText["pageText"]
    end

    subgraph "Visual_Elements"
        ControllerGroup["_controllerGroup"] --> PagePrev["pagePrev"]
        ControllerGroup --> PageNext["pageNext"]
        ControllerGroup --> PageTextNode["pageText"]
    end
```
Sources: [src/component/legend/ScrollableLegendView.ts:72-94](), [src/component/legend/ScrollableLegendView.ts:508-531]()

## Legend-Series Visual Syncing

Visual properties like colors and line styles are synced from series to legend items during the visual encoding phase.

*   **Line Series Syncing**: In `src/chart/line/install.ts`, a visual task is registered to set `legendLineStyle` on the data, which the legend then consumes [src/chart/line/install.ts:37-50]().
*   **Inheritance**: Legend items can set `itemStyle.color` or `lineStyle.width` to `'inherit'`, forcing them to follow the series visual properties [src/component/legend/LegendModel.ts:78-84]().

Sources: [src/chart/line/install.ts:37-50](), [src/component/legend/LegendModel.ts:78-84](), [src/component/legend/LegendView.ts:600-610]()

---

# Page: DataZoom

# DataZoom

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/dataZoom/DataZoomModel.ts](src/component/dataZoom/DataZoomModel.ts)
- [src/component/dataZoom/InsideZoomModel.ts](src/component/dataZoom/InsideZoomModel.ts)
- [src/component/dataZoom/SliderZoomModel.ts](src/component/dataZoom/SliderZoomModel.ts)
- [src/component/dataZoom/SliderZoomView.ts](src/component/dataZoom/SliderZoomView.ts)
- [src/component/dataZoom/dataZoomProcessor.ts](src/component/dataZoom/dataZoomProcessor.ts)
- [src/component/dataZoom/helper.ts](src/component/dataZoom/helper.ts)
- [src/component/dataZoom/roams.ts](src/component/dataZoom/roams.ts)
- [src/component/helper/RoamController.ts](src/component/helper/RoamController.ts)
- [src/component/legend/ScrollableLegendModel.ts](src/component/legend/ScrollableLegendModel.ts)
- [src/component/toolbox/ToolboxModel.ts](src/component/toolbox/ToolboxModel.ts)
- [src/coord/cartesian/GridModel.ts](src/coord/cartesian/GridModel.ts)
- [src/core/locale.ts](src/core/locale.ts)
- [src/model/globalDefault.ts](src/model/globalDefault.ts)
- [src/theme/dark.ts](src/theme/dark.ts)
- [src/visual/tokens.ts](src/visual/tokens.ts)
- [test/axis-layout-0.html](test/axis-layout-0.html)
- [test/candlestick-cursor.html](test/candlestick-cursor.html)
- [test/dataZoom-cartesian-h.html](test/dataZoom-cartesian-h.html)
- [test/dataZoom-feature.html](test/dataZoom-feature.html)
- [test/dataZoom-rainfall-inside.html](test/dataZoom-rainfall-inside.html)
- [test/dynamicData.html](test/dynamicData.html)
- [test/effectScatter.html](test/effectScatter.html)
- [test/geoLine.html](test/geoLine.html)
- [test/hover-layer.html](test/hover-layer.html)
- [test/map-projection-animation.html](test/map-projection-animation.html)
- [test/map-projection-d3.html](test/map-projection-d3.html)
- [test/map-projection.html](test/map-projection.html)
- [test/runTest/actions/axis-layout-0.json](test/runTest/actions/axis-layout-0.json)
- [test/runTest/actions/hover-layer.json](test/runTest/actions/hover-layer.json)
- [test/runTest/actions/markArea.json](test/runTest/actions/markArea.json)
- [test/runTest/marks/scatter-random-stream-fix-axis.json](test/runTest/marks/scatter-random-stream-fix-axis.json)
- [test/theme-list.html](test/theme-list.html)
- [test/treemap-simple.html](test/treemap-simple.html)
- [theme/v5.js](theme/v5.js)

</details>



DataZoom provides interactive zooming and panning controls for data exploration in ECharts. It allows users to focus on specific data ranges through visual controls like sliders and brush selection areas, enabling detailed analysis of large datasets.

For information about axis systems that DataZoom interacts with, see [Axis System](#3.2). For details on the core rendering pipeline that processes DataZoom outputs, see [Streaming and Scheduling](#2.4).

## Architecture Overview

DataZoom follows ECharts' Model-View-Controller pattern, with specialized implementations for different interaction types. The system integrates with the axis system to filter data ranges and trigger chart updates via the `AxisProxy`.

**DataZoom Component Architecture**
```mermaid
graph TB
    DataZoomModel["DataZoomModel"]
    DataZoomView["DataZoomView"]
    
    SliderZoomModel["SliderZoomModel"]
    SliderZoomView["SliderZoomView"]
    
    InsideZoomModel["InsideZoomModel"]
    InsideZoomView["InsideZoomView"]
    
    AxisProxy["AxisProxy"]
    GlobalModel["GlobalModel"]
    
    DataZoomModel --> SliderZoomModel
    DataZoomModel --> InsideZoomModel
    DataZoomView --> SliderZoomView
    DataZoomView --> InsideZoomView
    
    SliderZoomModel --> SliderZoomView
    SliderZoomView --> AxisProxy
    AxisProxy --> GlobalModel
    
    SliderZoomView -.-> SeriesData["SeriesData"]
```
Sources: [src/component/dataZoom/SliderZoomModel.ts:148-154](), [src/component/dataZoom/SliderZoomView.ts:89-95](), [src/component/dataZoom/DataZoomModel.ts:149-156]()

## DataZoom Types

ECharts implements two primary DataZoom types, each serving different interaction paradigms:

| Type | Implementation | Interaction Method | Visual Presence |
|------|----------------|-------------------|-----------------|
| `slider` | `SliderZoomView` | Draggable slider controls | Visible UI controls |
| `inside` | `InsideZoomView` | Mouse/touch gestures | Invisible overlay |

**Slider DataZoom Components**
```mermaid
graph TB
    SliderZoomView["SliderZoomView"]
    
    Background["background"]
    DataShadow["dataShadow"]
    Handles["handles[2]"]
    Filler["filler"]
    MoveHandle["moveHandle"]
    Labels["handleLabels[2]"]
    
    SliderZoomView --> Background
    SliderZoomView --> DataShadow
    SliderZoomView --> Handles
    SliderZoomView --> Filler
    SliderZoomView --> MoveHandle
    SliderZoomView --> Labels
    
    DataShadow --> DataShadowSegs["dataShadowSegs"]
    Handles --> HandleIcons["handleIcon"]
    MoveHandle --> MoveHandleIcon["moveHandleIcon"]
```
Sources: [src/component/dataZoom/SliderZoomView.ts:75-88](), [src/component/dataZoom/SliderZoomView.ts:214-230]()

## Core Model Configuration

`SliderZoomModel` extends the base `DataZoomModel` with slider-specific configuration options. The model defines styling, behavior, and interaction parameters.

### Visual Styling
- `backgroundColor`, `borderColor`, `borderRadius`: Container appearance. [src/component/dataZoom/SliderZoomModel.ts:50-67]()
- `fillerColor`: Selected range highlight color. [src/component/dataZoom/SliderZoomModel.ts:82]()
- `dataBackground`, `selectedDataBackground`: Data shadow styling. [src/component/dataZoom/SliderZoomModel.ts:69-77]()
- `handleStyle`, `moveHandleStyle`: Control element appearance. [src/component/dataZoom/SliderZoomModel.ts:99-105]()

### Interaction Behavior
- `brushSelect`: Enable brush selection mode. [src/component/dataZoom/SliderZoomModel.ts:126]()
- `zoomLock`: Disable zooming, allow only panning. [src/component/dataZoom/SliderZoomModel.ts:123]()
- `realtime`: Update chart during interaction vs on interaction end. [src/component/dataZoom/DataZoomModel.ts:127]()
- `throttle`: Rate limiting for real-time updates. [src/component/dataZoom/DataZoomModel.ts:93]()

### Label Configuration
- `showDetail`: Display value labels on handles. [src/component/dataZoom/SliderZoomModel.ts:119]()
- `labelFormatter`: Custom label formatting function. [src/component/dataZoom/SliderZoomModel.ts:117]()
- `labelPrecision`: Decimal precision for numeric labels. [src/component/dataZoom/SliderZoomModel.ts:115]()

Sources: [src/component/dataZoom/SliderZoomModel.ts:38-145](), [src/component/dataZoom/DataZoomModel.ts:39-131]()

## Slider View Implementation

`SliderZoomView` handles the visual rendering and user interaction logic for slider-type DataZoom controls.

**Core Rendering Methods**
```mermaid
graph TB
    render["SliderZoomView.render"]
    
    buildView["SliderZoomView._buildView"]
    updateView["SliderZoomView._updateView"]
    
    renderBackground["_renderBackground"]
    renderHandle["_renderHandle"]
    renderDataShadow["_renderDataShadow"]
    
    render --> buildView
    render --> updateView
    
    buildView --> renderBackground
    buildView --> renderHandle  
    buildView --> renderDataShadow
    
    updateView --> updateInterval["_updateInterval"]
    updateView --> updateDataInfo["_updateDataInfo"]
```
Sources: [src/component/dataZoom/SliderZoomView.ts:89-188](), [src/component/dataZoom/SliderZoomView.ts:203-230]()

**Interaction Event Flow**
```mermaid
graph TB
    MouseEvent["ZRElementEvent"]
    
    DragMove["_onDragMove"]
    DragEnd["_onDragEnd"]
    ClickPanel["_onClickPanel"]
    BrushStart["_onBrushStart"]
    
    UpdateInterval["_updateInterval"]
    DispatchAction["_dispatchZoomAction"]
    
    MouseEvent --> DragMove
    MouseEvent --> ClickPanel
    MouseEvent --> BrushStart
    
    DragMove --> UpdateInterval
    DragEnd --> UpdateInterval
    ClickPanel --> UpdateInterval
    
    UpdateInterval --> DispatchAction
```
Sources: [src/component/dataZoom/SliderZoomView.ts:143-147](), [src/component/dataZoom/SliderZoomView.ts:925-971]()

## Data Shadow Rendering

The data shadow provides visual context by showing a simplified representation of the dataset within the DataZoom control.

**Data Shadow Pipeline**
```mermaid
graph TB
    prepareDataShadowInfo["_prepareDataShadowInfo"]
    
    SeriesModel["SeriesModel"]
    AxisModel["AxisBaseModel"]
    
    DataExtent["Data Extent Calculation"]
    PointGeneration["Generate Shadow Points"]
    
    PolygonPts["_shadowPolygonPts"]
    PolylinePts["_shadowPolylinePts"]
    
    DataShadowSegs["dataShadowSegs"]
    
    prepareDataShadowInfo --> SeriesModel
    prepareDataShadowInfo --> AxisModel
    
    SeriesModel --> DataExtent
    DataExtent --> PointGeneration
    
    PointGeneration --> PolygonPts
    PointGeneration --> PolylinePts
    
    PolygonPts --> DataShadowSegs
    PolylinePts --> DataShadowSegs
```
Sources: [src/component/dataZoom/SliderZoomView.ts:126-140](), [src/component/dataZoom/SliderZoomView.ts:351-538]()

## Range Calculation and Updates

DataZoom maintains data ranges as percentages (0-100) and converts between percentage space, view coordinates, and data values.

**Range Management Flow**
```mermaid
graph TB
    PercentRange["Percent Range [0-100]<br/>_range"]
    ViewExtent["View Extent<br/>Pixel Coordinates"]
    HandleEnds["Handle Ends<br/>_handleEnds"]
    
    DataWindow["Data Window<br/>Values"]
    AxisProxy["AxisProxy"]
    
    linearMap["linearMap"]
    sliderMove["sliderMove"]
    
    PercentRange --> linearMap
    linearMap --> ViewExtent
    ViewExtent --> HandleEnds
    
    HandleEnds --> sliderMove
    sliderMove --> PercentRange
    
    PercentRange --> AxisProxy
    AxisProxy --> DataWindow
```
Sources: [src/component/dataZoom/SliderZoomView.ts:99-114](), [src/component/dataZoom/AxisProxy.ts:52-87]()

**Key Methods**
- `_updateInterval()`: Converts handle positions to percentage ranges. [src/component/dataZoom/SliderZoomView.ts:714-749]()
- `_resetInterval()`: Initializes handle positions from percentage ranges. [src/component/dataZoom/SliderZoomView.ts:724-748]()
- `sliderMove()`: Helper for constrained handle movement with min/max span limits. [src/component/helper/sliderMove.ts:27]()

Sources: [src/component/dataZoom/SliderZoomView.ts:714-749](), [src/component/helper/sliderMove.ts:22-50]()

## Brush Selection Mode

When `brushSelect` is enabled, users can select ranges by brushing directly on the DataZoom control.

**Brush Interaction Sequence**
```mermaid
graph TB
    BrushStart["_onBrushStart"]
    BrushMove["_onBrush"]  
    BrushEnd["_onBrushEnd"]
    
    BrushRect["brushRect"]
    BrushTime["_brushStartTime"]
    
    RangeUpdate["Range Update"]
    DispatchAction["_dispatchZoomAction"]
    
    BrushStart --> BrushRect
    BrushStart --> BrushTime
    
    BrushMove --> BrushRect
    BrushEnd --> BrushTime
    
    BrushEnd --> RangeUpdate
    RangeUpdate --> DispatchAction
```
Sources: [src/component/dataZoom/SliderZoomView.ts:117-124](), [src/component/dataZoom/SliderZoomView.ts:974-1029]()

## Styling and Theming

DataZoom integrates with ECharts' token-based theming system for consistent visual appearance.

**Default Theme Integration**
```mermaid
graph TB
    tokens["tokens.color"]
    
    SliderDefaults["SliderZoomModel.defaultOption"]
    DarkTheme["dark.ts theme overrides"]
    
    BorderColor["borderColor"]
    FillerColor["fillerColor"]
    HandleStyle["handleStyle"]
    
    tokens --> SliderDefaults
    tokens --> DarkTheme
    
    SliderDefaults --> BorderColor
    SliderDefaults --> FillerColor  
    SliderDefaults --> HandleStyle
```
Sources: [src/component/dataZoom/SliderZoomModel.ts:154-219](), [src/theme/dark.ts:125-161](), [src/visual/tokens.ts:105-197]()

## Integration with Chart Updates

DataZoom communicates range changes through ECharts' action dispatch system, triggering coordinated updates across the chart via `RoamController` and `AxisProxy`.

**Update Propagation**
```mermaid
graph TB
    UserInteraction["RoamController / User Interaction"]
    
    ZoomAction["dataZoom action"]
    ActionDispatch["ExtensionAPI.dispatchAction"]
    
    AxisProxy["AxisProxy.setTargetWindow"]
    SeriesUpdate["Data Filtering & Processing"]
    ChartRerender["Chart Rerender"]
    
    UserInteraction --> ZoomAction
    ZoomAction --> ActionDispatch
    
    ActionDispatch --> AxisProxy
    AxisProxy --> SeriesUpdate
    SeriesUpdate --> ChartRerender
```
Sources: [src/component/dataZoom/roams.ts:120-153](), [src/component/dataZoom/AxisProxy.ts:137-142](), [src/component/dataZoom/DataZoomModel.ts:209-235]()

---

# Page: Geographic Visualization

# Geographic Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/graph/createView.ts](src/chart/graph/createView.ts)
- [src/chart/graph/install.ts](src/chart/graph/install.ts)
- [src/chart/map/MapSeries.ts](src/chart/map/MapSeries.ts)
- [src/chart/map/MapView.ts](src/chart/map/MapView.ts)
- [src/chart/map/mapDataStatistic.ts](src/chart/map/mapDataStatistic.ts)
- [src/chart/map/mapSymbolLayout.ts](src/chart/map/mapSymbolLayout.ts)
- [src/chart/tree/treeAction.ts](src/chart/tree/treeAction.ts)
- [src/component/geo/GeoView.ts](src/component/geo/GeoView.ts)
- [src/component/geo/install.ts](src/component/geo/install.ts)
- [src/component/helper/MapDraw.ts](src/component/helper/MapDraw.ts)
- [src/coord/View.ts](src/coord/View.ts)
- [src/coord/geo/Geo.ts](src/coord/geo/Geo.ts)
- [src/coord/geo/GeoJSONResource.ts](src/coord/geo/GeoJSONResource.ts)
- [src/coord/geo/GeoModel.ts](src/coord/geo/GeoModel.ts)
- [src/coord/geo/GeoSVGResource.ts](src/coord/geo/GeoSVGResource.ts)
- [src/coord/geo/Region.ts](src/coord/geo/Region.ts)
- [src/coord/geo/geoCreator.ts](src/coord/geo/geoCreator.ts)
- [src/coord/geo/geoSourceManager.ts](src/coord/geo/geoSourceManager.ts)
- [src/coord/geo/geoTypes.ts](src/coord/geo/geoTypes.ts)
- [test/geo-map.html](test/geo-map.html)
- [test/geo-svg.html](test/geo-svg.html)
- [test/geoScatter.html](test/geoScatter.html)
- [test/map-nested.html](test/map-nested.html)
- [test/map.html](test/map.html)
- [test/mapWorld.html](test/mapWorld.html)
- [test/themeRiver2.html](test/themeRiver2.html)
- [test/touch-slide.html](test/touch-slide.html)

</details>



This document covers ECharts' geographic visualization system, including map components, geographic coordinate systems (GeoJSON and SVG), region handling, model configuration, and the internal rendering pipeline. The system provides both map series for choropleth visualizations and geo components for coordinate-based overlays.

## Geographic Visualization Architecture

ECharts separates geographic logic into coordinate system management (`Geo`), model configuration (`GeoModel`), and visual rendering (`MapDraw`). The following diagram bridges natural language descriptions to exact code entities across the codebase:

```mermaid
graph TD
    subgraph "Model Space"
        GeoModel["GeoModel<br/>src/coord/geo/GeoModel.ts"]
        MapSeries["MapSeries<br/>src/chart/map/MapSeries.ts"]
    end

    subgraph "Coordinate System Space"
        Geo["Geo<br/>src/coord/geo/Geo.ts"]
        View["View<br/>src/coord/View.ts"]
        GeoSource["geoSourceManager<br/>src/coord/geo/geoSourceManager.ts"]
    end

    subgraph "View & Rendering Space"
        MapView["MapView<br/>src/chart/map/MapView.ts"]
        GeoView["GeoView<br/>src/component/geo/GeoView.ts"]
        MapDraw["MapDraw<br/>src/component/helper/MapDraw.ts"]
    end

    MapSeries -->|uses| GeoModel
    GeoModel -->|instantiates| Geo
    Geo -->|extends| View
    Geo -->|loads via| GeoSource
    MapView -->|delegates to| MapDraw
    GeoView -->|delegates to| MapDraw
    MapDraw -->|renders on| Geo
```

Sources: [src/coord/geo/GeoModel.ts:154-162](), [src/chart/map/MapSeries.ts:117-126](), [src/component/helper/MapDraw.ts:120-162](), [src/coord/geo/Geo.ts:58-75](), [src/coord/View.ts:20-30]()

## Geographic Models and Data Management

### GeoModel
`GeoModel` stores the configuration for a geographic component, including map name, layout parameters (center, zoom), and region-specific styles [src/coord/geo/GeoModel.ts:154-210](). It initializes by loading resources from the `geoSourceManager`.

### MapSeries
`MapSeries` is a series type specifically for choropleth maps (`series.map`). It can either create its own internal geographic coordinate system or refer to an external `geo` component via `geoIndex` [src/chart/map/MapSeries.ts:117-184]().
- **Data Completion**: During initialization, `MapSeries` automatically appends data items for regions defined in the map source but missing in the user-provided data [src/chart/map/MapSeries.ts:134-171]().
- **Value Calculation**: It supports aggregating values from multiple series on the same map using `mapValueCalculation` (`sum`, `average`, `min`, `max`) [src/chart/map/MapSeries.ts:67-102]().

Sources: [src/coord/geo/GeoModel.ts:154-234](), [src/chart/map/MapSeries.ts:117-184]()

## Coordinate System: Geo and View

The `Geo` class extends `Transformable` and implements `CoordinateSystemMaster` to map geographic coordinates (longitude/latitude or SVG local coordinates) to canvas pixels [src/coord/geo/Geo.ts:58-65]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Bounding Rect** | Calculated from GeoJSON features or SVG viewport | [src/coord/geo/Geo.ts:145-160]() |
| **Projection** | Supports custom projection functions (`project`/`unproject`) | [src/coord/geo/Geo.ts:103-144]() |
| **Transformation** | Handles aspect ratio scaling and longitude inversion | [src/coord/geo/Geo.ts:115-166]() |
| **Roam** | Manages pan and zoom via `RoamController` | [src/component/helper/MapDraw.ts:158-160]() |

### Layout Logic
The `resizeGeo` function in `src/coord/geo/geoCreator.ts` determines the final `viewRect` on the canvas based on `layoutCenter`, `layoutSize`, or box layout parameters (`left`, `top`, `width`, `height`) [src/coord/geo/geoCreator.ts:50-165]().

Sources: [src/coord/geo/Geo.ts:58-166](), [src/coord/View.ts:54-128](), [src/coord/geo/geoCreator.ts:50-165]()

## Map Resources: GeoJSON and SVG

ECharts supports two primary geographic data formats through `geoSourceManager`.

### GeoJSON
- **Regions**: Represented as `GeoJSONRegion`, containing polygon or linestring geometries [src/coord/geo/Region.ts:132-153]().
- **Centroid**: Calculated using polygon area weighting for label placement [src/coord/geo/Region.ts:155-180]().

### SVG
- **Graphic Record**: Parses XML and converts it into ZRender graphic elements [src/coord/geo/GeoSVGResource.ts:1-50]().
- **Named Elements**: Elements with a `name` attribute in the SVG are treated as interactive regions.
- **Styling**: Only specific tags like `path`, `rect`, and `circle` are eligible for `itemStyle` overrides [src/component/helper/MapDraw.ts:80-91]().

Sources: [src/coord/geo/Region.ts:132-180](), [src/coord/geo/GeoSVGResource.ts:1-50](), [src/component/helper/MapDraw.ts:80-91]()

## Rendering Pipeline: MapDraw

`MapDraw` is a shared utility used by both `MapView` and `GeoView` to perform the actual drawing of geographic elements [src/component/helper/MapDraw.ts:120-173]().

```mermaid
graph TD
    subgraph "Execution Flow"
        DrawCall["MapDraw.draw()"]
        CheckModel["isGeoModel() or MapSeries"]
        BuildRegions["_buildRegions() / GeoJSON"]
        BuildSVG["_buildSVG() / SVG"]
        ApplyStates["toggleHoverEmphasis()"]
    end

    subgraph "ZRender Element Hierarchy"
        RootGroup["MapDraw.group"]
        TransformGroup["_transformGroup"]
        RegionsGroup["_regionsGroup"]
        SVGGroup["_svgGroup"]
    end

    DrawCall --> CheckModel
    CheckModel --> BuildRegions
    CheckModel --> BuildSVG
    BuildRegions --> RegionsGroup
    BuildSVG --> SVGGroup
    RegionsGroup --> TransformGroup
    SVGGroup --> TransformGroup
    TransformGroup --> RootGroup
    DrawCall --> ApplyStates
```

### Key Rendering Steps
1. **Coordinate Sync**: Retrieves the `Geo` coordinate system from the model [src/component/helper/MapDraw.ts:164-190]().
2. **Region Construction**:
   - For **GeoJSON**: Iterates through `geo.regions` and creates paths for each region polygon [src/component/helper/MapDraw.ts:474-510]().
   - For **SVG**: Clones the parsed SVG graphic records and applies coordinate transforms [src/component/helper/MapDraw.ts:413-435]().
3. **Visual Encoding**: Applies styles from `itemStyle`, `label`, and `VisualMap` [src/component/helper/MapDraw.ts:544-585]().
4. **Interaction Setup**: Initializes `RoamController` to handle mouse wheel and pan events [src/component/helper/MapDraw.ts:158-160]().

Sources: [src/component/helper/MapDraw.ts:120-173](), [src/component/helper/MapDraw.ts:413-585]()

## Interactive Features

### Region Selection and Highlighting
Interaction is managed through state utilities. `MapDraw` enables component high-down features, allowing regions to respond to `emphasis`, `blur`, and `select` states [src/component/helper/MapDraw.ts:23-27]().

### Symbol Rendering in Map Series
If `showLegendSymbol` is enabled, `MapView` renders small circles (symbols) at the center of regions to represent different series sharing the same map [src/chart/map/MapView.ts:116-154](). These symbols are positioned using layout points and offsets to avoid overlapping [src/chart/map/MapView.ts:132-153]().

Sources: [src/component/helper/MapDraw.ts:23-27](), [src/chart/map/MapView.ts:116-154]()

---

# Page: Label and Annotation System

# Label and Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/bar/BaseBarSeries.ts](src/chart/bar/BaseBarSeries.ts)
- [src/chart/pie/labelLayout.ts](src/chart/pie/labelLayout.ts)
- [src/chart/treemap/Breadcrumb.ts](src/chart/treemap/Breadcrumb.ts)
- [src/component/marker/MarkAreaModel.ts](src/component/marker/MarkAreaModel.ts)
- [src/component/marker/MarkAreaView.ts](src/component/marker/MarkAreaView.ts)
- [src/component/marker/MarkLineModel.ts](src/component/marker/MarkLineModel.ts)
- [src/component/marker/MarkLineView.ts](src/component/marker/MarkLineView.ts)
- [src/component/marker/MarkPointModel.ts](src/component/marker/MarkPointModel.ts)
- [src/component/marker/MarkPointView.ts](src/component/marker/MarkPointView.ts)
- [src/component/marker/markerHelper.ts](src/component/marker/markerHelper.ts)
- [src/coord/polar/Polar.ts](src/coord/polar/Polar.ts)
- [src/data/SeriesDimensionDefine.ts](src/data/SeriesDimensionDefine.ts)
- [src/label/LabelManager.ts](src/label/LabelManager.ts)
- [src/label/labelGuideHelper.ts](src/label/labelGuideHelper.ts)
- [src/label/labelLayoutHelper.ts](src/label/labelLayoutHelper.ts)
- [src/label/labelStyle.ts](src/label/labelStyle.ts)
- [src/util/layout.ts](src/util/layout.ts)
- [test/bar-markArea.html](test/bar-markArea.html)
- [test/label-layout.html](test/label-layout.html)
- [test/markPoint-stock.html](test/markPoint-stock.html)
- [test/marker-case.html](test/marker-case.html)
- [test/matrix3.html](test/matrix3.html)
- [test/pie-label-alignTo-adjust.html](test/pie-label-alignTo-adjust.html)
- [test/pie-label-alignTo.html](test/pie-label-alignTo.html)
- [test/pie-label-rotate.html](test/pie-label-rotate.html)
- [test/pie-label.html](test/pie-label.html)
- [test/pie-labelLine-smooth.html](test/pie-labelLine-smooth.html)
- [test/rich-inherit-plain-label.html](test/rich-inherit-plain-label.html)
- [test/richText.html](test/richText.html)
- [test/runTest/actions/graph-thumbnail.json](test/runTest/actions/graph-thumbnail.json)
- [test/runTest/actions/marker-case.json](test/runTest/actions/marker-case.json)
- [test/runTest/actions/matrix3.json](test/runTest/actions/matrix3.json)
- [test/runTest/actions/pie-label.json](test/runTest/actions/pie-label.json)
- [test/runTest/actions/rich-inherit-plain-label.json](test/runTest/actions/rich-inherit-plain-label.json)
- [test/runTest/actions/series-omitUnusedDimensions.json](test/runTest/actions/series-omitUnusedDimensions.json)
- [test/series-omitUnusedDimensions.html](test/series-omitUnusedDimensions.html)

</details>



The Label and Annotation System provides comprehensive text styling, layout management, and marker components for chart annotations. This system handles all text rendering aspects including rich text formatting, state-based styling, animation support, and collision detection across different chart types.

For tooltip-specific text rendering, see [Tooltip System](#3.1). For axis-specific labeling, see [Axis System](#3.2).

## Core Label System Architecture

The label system is built around a central styling engine that manages text content, appearance, and behavior. It bridges the gap between high-level options and low-level `zrender` text properties via helper functions defined in `src/label/labelStyle.ts` and managed globally by `LabelManager`.

```mermaid
graph TD
    subgraph "Core Label System [src/label/labelStyle.ts]"
        setLabelStyle["setLabelStyle()"]
        setLabelText["src/label/labelStyle.ts:setLabelText()"]
        getLabelStatesModels["src/label/labelStyle.ts:getLabelStatesModels()"]
    end
    
    subgraph "Layout Management [src/label/LabelManager.ts]"
        LabelManager["Class: LabelManager"]
        addLabel["src/label/LabelManager.ts:_addLabel()"]
        hideOverlap["src/label/labelLayoutHelper.ts:hideOverlap()"]
    end
    
    subgraph "State Management [src/util/states.ts]"
        DISPLAY_STATES["DISPLAY_STATES"]
        SPECIAL_STATES["SPECIAL_STATES"]
        setStatesStyles["src/util/states.ts:setStatesStylesFromModel()"]
    end
    
    subgraph "ZRender Integration"
        ZRText["ZRText [zrender/src/graphic/Text]"]
        ElementTextConfig["ElementTextConfig [zrender/src/Element]"]
    end
    
    setLabelStyle --> getLabelStatesModels
    setLabelStyle --> ZRText
    LabelManager --> addLabel
    addLabel --> hideOverlap
    setStatesStyles --> setLabelStyle
```

Sources: [src/label/labelStyle.ts:130-190](), [src/label/LabelManager.ts:197-222](), [src/util/states.ts:82-84]()

## Label Styling and Configuration

The system provides extensive styling capabilities through a hierarchical configuration model.

### Style Application Pipeline
Key styling functions include:
- **`setLabelStyle`**: The entry point for attaching labels to graphic elements. It manages the lifecycle of `ZRText` instances and applies normal/emphasis/select styles [src/label/labelStyle.ts:200-250]().
- **`setLabelText`**: Updates text states across normal, emphasis, and other display states [src/label/labelStyle.ts:130-143]().
- **`getLabelText`**: Formatures text using `labelFetcher.getFormattedLabel` or fallback options [src/label/labelStyle.ts:145-190]().

### Rich Text and Inheritance
The system supports a `{styleName|text}` format for rich text. 
- **Inheritance Control**: Determines if rich text tokens inherit properties from the parent label.
- **Margins**: Handles `minMargin` and `textMargin` using utility functions for consistent spacing [src/label/labelStyle.ts:464-478]().

Sources: [src/label/labelStyle.ts:130-250](), [src/util/types.ts:47-52]()

## LabelManager and Collision Detection

`LabelManager` is responsible for the overall layout of labels after the initial chart rendering. It handles collision detection (avoiding overlap) and the placement of label guide lines.

| Function | Role | Source |
| :--- | :--- | :--- |
| `_addLabel` | Collects all labels from a series view into the manager | [src/label/LabelManager.ts:212-250]() |
| `updateLayout` | Main loop for calculating label positions and resolving overlaps | [src/label/LabelManager.ts:265-290]() |
| `hideOverlap` | Algorithm to hide labels that collide based on priority | [src/label/labelLayoutHelper.ts:55-60]() |
| `updateLabelLinePoints` | Calculates the anchor points for the lines connecting labels to elements | [src/label/labelGuideHelper.ts:48-60]() |

```mermaid
graph TD
    subgraph "Layout Pipeline [src/label/LabelManager.ts]"
        init["src/label/LabelManager.ts:clearLabels()"]
        collect["src/label/LabelManager.ts:_addLabel()"]
        process["src/label/LabelManager.ts:updateLayout()"]
    end

    subgraph "Collision Resolution [src/label/labelLayoutHelper.ts]"
        overlap["src/label/labelLayoutHelper.ts:hideOverlap()"]
        shift["src/label/labelLayoutHelper.ts:shiftLayoutOnXY()"]
    end

    subgraph "Guide Lines [src/label/labelGuideHelper.ts]"
        guide["src/label/labelGuideHelper.ts:updateLabelLinePoints()"]
    end

    collect --> process
    process --> overlap
    process --> shift
    process --> guide
```

Sources: [src/label/LabelManager.ts:197-350](), [src/label/labelGuideHelper.ts:48-60](), [src/label/labelLayoutHelper.ts:1-70]()

## Marker Components (MarkPoint, MarkLine, MarkArea)

Markers provide annotations that are calculated based on data statistics (min, max, average) or fixed coordinates.

### Data Transformation
Markers use `markerHelper.dataTransform` to convert abstract types (e.g., `type: 'max'`) into concrete screen coordinates [src/component/marker/markerHelper.ts:105-174]().

- **`MarkPoint`**: Represents a single point using `SymbolDraw` [src/component/marker/MarkPointView.ts]()
- **`MarkLine`**: Represents a line between two points or a constant value line via `markLineTransform` [src/component/marker/MarkLineView.ts:66-155]()
- **`MarkArea`**: Highlights a rectangular or polar area between two boundary points via `markAreaTransform` [src/component/marker/MarkAreaView.ts:64-100]()

### Coordinate Calculation
Markers can resolve positions using:
1.  **`xAxis`/`yAxis`**: Values on specific axes.
2.  **`coord`**: An array of `[x, y]` data values.
3.  **`type`**: Statistical values like `'average'` calculated via `markerTypeCalculator` [src/component/marker/markerHelper.ts:54-98]()

Specialized series views like `BaseBarSeriesModel` implement `getMarkerPosition` to handle category ticks and offsets correctly [src/chart/bar/BaseBarSeries.ts:97-168]().

Sources: [src/component/marker/markerHelper.ts:54-174](), [src/component/marker/MarkAreaView.ts:64-100](), [src/component/marker/MarkLineView.ts:66-155](), [src/chart/bar/BaseBarSeries.ts:97-168]()

## Sector Labels and Animation

Specialized logic exists for labels on sectors (e.g., Pie charts) and for animating label values.

### Sector Labels and Layout
- **`adjustSingleSide` / `avoidOverlap`**: Used in pie label layout to align tight labels along an ellipse curve and prevent overlaps [src/chart/pie/labelLayout.ts:62-193]().
- **`ensureLabelLayoutWithGeometry`**: Caches and computes bounding rectangles and transforms for precise collision checks in `LabelGeometry` [src/label/labelLayoutHelper.ts:78-147]().

### Label Animation
The system supports animating label numeric values and guide lines.
- **`animateLabelValue`**: Called during the transition loop to interpolate values and update text content dynamically [src/label/labelStyle.ts:762-812]().
- **`labelLineAnimationStore`**: Manages interpolation points for guide lines during state changes [src/label/LabelManager.ts:175-179]().

Sources: [src/chart/pie/labelLayout.ts:62-193](), [src/label/labelLayoutHelper.ts:78-147](), [src/label/labelStyle.ts:762-812](), [src/label/LabelManager.ts:175-179]()

---

# Page: Visual Map and Theming

# Visual Map and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/helper/enableAriaDecalForTree.ts](src/chart/helper/enableAriaDecalForTree.ts)
- [src/chart/sankey/sankeyVisual.ts](src/chart/sankey/sankeyVisual.ts)
- [src/component/aria.ts](src/component/aria.ts)
- [src/component/aria/preprocessor.ts](src/component/aria/preprocessor.ts)
- [src/component/helper/sliderMove.ts](src/component/helper/sliderMove.ts)
- [src/component/visualMap/ContinuousModel.ts](src/component/visualMap/ContinuousModel.ts)
- [src/component/visualMap/ContinuousView.ts](src/component/visualMap/ContinuousView.ts)
- [src/component/visualMap/PiecewiseModel.ts](src/component/visualMap/PiecewiseModel.ts)
- [src/component/visualMap/PiecewiseView.ts](src/component/visualMap/PiecewiseView.ts)
- [src/component/visualMap/VisualMapModel.ts](src/component/visualMap/VisualMapModel.ts)
- [src/component/visualMap/VisualMapView.ts](src/component/visualMap/VisualMapView.ts)
- [src/component/visualMap/preprocessor.ts](src/component/visualMap/preprocessor.ts)
- [src/component/visualMap/visualEncoding.ts](src/component/visualMap/visualEncoding.ts)
- [src/data/OrdinalMeta.ts](src/data/OrdinalMeta.ts)
- [src/model/mixin/areaStyle.ts](src/model/mixin/areaStyle.ts)
- [src/model/mixin/itemStyle.ts](src/model/mixin/itemStyle.ts)
- [src/model/mixin/lineStyle.ts](src/model/mixin/lineStyle.ts)
- [src/model/mixin/makeStyleMapper.ts](src/model/mixin/makeStyleMapper.ts)
- [src/model/mixin/palette.ts](src/model/mixin/palette.ts)
- [src/model/mixin/textStyle.ts](src/model/mixin/textStyle.ts)
- [src/util/decal.ts](src/util/decal.ts)
- [src/visual/aria.ts](src/visual/aria.ts)
- [src/visual/decal.ts](src/visual/decal.ts)
- [src/visual/style.ts](src/visual/style.ts)
- [test/aria-line-bar.html](test/aria-line-bar.html)
- [test/aria-pie.html](test/aria-pie.html)
- [test/calendar-effectScater.html](test/calendar-effectScater.html)
- [test/custom-hexbin.html](test/custom-hexbin.html)
- [test/custom-shape-morphing.html](test/custom-shape-morphing.html)
- [test/data/usa.json](test/data/usa.json)
- [test/decal.html](test/decal.html)
- [test/line-area-empty-dimension-name.html](test/line-area-empty-dimension-name.html)
- [test/map-nameProperty.html](test/map-nameProperty.html)
- [test/runTest/actions/visualMap-continuous.json](test/runTest/actions/visualMap-continuous.json)
- [test/visualMap-continuous.html](test/visualMap-continuous.html)
- [test/visualMap-pieces.html](test/visualMap-pieces.html)
- [test/visualmap-seriesTargets.html](test/visualmap-seriesTargets.html)

</details>



The VisualMap component and the global theming system form the core of ECharts' visual encoding pipeline. VisualMap provides interactive controls for mapping data values to visual attributes (color, size, opacity), while the theming system establishes the baseline aesthetic through tokens and style mixins.

## VisualMap Component

VisualMap is responsible for mapping data dimensions to visual channels. It supports two primary modes: continuous (gradient-based) and piecewise (split into discrete ranges or categories).

### Architecture and Data Flow

The VisualMap system follows the standard Model-View-Controller pattern, integrated into the global rendering pipeline. `VisualMapModel` [src/component/visualMap/VisualMapModel.ts:179-182]() acts as the base class, extended by `ContinuousModel` [src/component/visualMap/ContinuousModel.ts:106-110]() and `PiecewiseModel` [src/component/visualMap/PiecewiseModel.ts:117-121]().

**VisualMap Component Structure**
```mermaid
graph TB
    subgraph "ModelLayer"
        VMModel["VisualMapModel"]
        CModel["ContinuousModel"]
        PModel["PiecewiseModel"]
    end

    subgraph "ViewLayer"
        VMView["VisualMapView"]
        CView["ContinuousView"]
        PView["PiecewiseView"]
    end

    subgraph "LogicLayer"
        VMapping["VisualMapping"]
        VSolution["visualSolution"]
    end

    VMModel --> CModel
    VMModel --> PModel
    VMView --> CView
    VMView --> PView
    
    VSolution --> VMapping
    CModel --> VMapping
```

Sources: [src/component/visualMap/VisualMapModel.ts:179-182](), [src/component/visualMap/ContinuousModel.ts:106-110](), [src/component/visualMap/PiecewiseModel.ts:117-121]()

### Visual Encoding Pipeline

Visual encoding occurs during the data processing stage. The visual mapping task iterates through series and applies mappings defined in the `VisualMapModel`.

1.  **Preprocessing**: Ensures visualMap options are compatible (e.g., converting old color arrays to `inRange` mappings).
2.  **Mapping Creation**: `visualSolution.createVisualMappings` generates `VisualMapping` instances for different states (`inRange`, `outOfRange`).
3.  **Data Application**: The pipeline applies these mappings to `SeriesData`, setting visual properties like `color`, `symbolSize`, or `opacity` on individual data items.

Sources: [src/component/visualMap/VisualMapModel.ts:235-247](), [src/component/visualMap/ContinuousModel.ts:119-122](), [src/component/visualMap/PiecewiseModel.ts:144-162]()

### Continuous vs. Piecewise Mapping

| Feature | Continuous (`visualMap.continuous`) | Piecewise (`visualMap.piecewise`) |
| :--- | :--- | :--- |
| **Data Type** | Numerical (linear) | Categorical or Range-based |
| **Visuals** | Color gradients, size interpolation | Discrete colors/symbols per piece |
| **Interaction** | Dual-handle slider for range selection | Clickable list of items/ranges |
| **Implementation** | `ContinuousView.ts` [src/component/visualMap/ContinuousView.ts:92-96]() | `PiecewiseModel.ts` [src/component/visualMap/PiecewiseModel.ts:117-121]() |

Sources: [src/component/visualMap/ContinuousModel.ts:106-110](), [src/component/visualMap/PiecewiseModel.ts:117-121](), [src/component/visualMap/ContinuousView.ts:92-96]()

## Theming System

ECharts uses a hierarchical theme system where a global default theme is merged with user-provided themes and component-specific defaults.

### Theme Tokens and Style Mixins

The system relies on a central token system to maintain consistency across light and dark modes.

**Theme Token Hierarchy**
```mermaid
graph TD
    Tokens["tokens.ts"]
    GlobalDefault["globalDefault.ts"]
    
    Tokens --> GlobalDefault
    
    StyleMixin["StyleMixins<br/>itemStyle.ts"]
    StyleMapper["makeStyleMapper.ts"]
    
    GlobalDefault --> StyleMixin
    StyleMixin --> StyleMapper
```

Sources: [src/component/visualMap/VisualMapModel.ts:45](), [src/component/visualMap/ContinuousModel.ts:26](), [src/model/mixin/itemStyle.ts:20-23]()

### Style Mixins Implementation
Styles are processed using mixins that map option paths to ZRender graphic properties via `makeStyleMapper`.
*   **itemStyle**: Maps `color`, `borderColor`, `borderWidth`, etc., to `fill` and `stroke` [src/model/mixin/itemStyle.ts:25-41]().
*   **lineStyle**: Specifically handles polyline and stroke path properties [src/model/mixin/lineStyle.ts:25-40]().

Sources: [src/model/mixin/itemStyle.ts:25-70](), [src/model/mixin/lineStyle.ts:25-66]()

## Decal Patterns and ARIA

ECharts provides built-in accessibility support through the ARIA system and visual decal patterns.

### Decal Generation
Decals are generated as patterns (Canvas or SVG) to help visually impaired or color-blind users distinguish between series.

**Decal Pipeline**
```mermaid
graph LR
    AriaVisual["aria.ts<br/>ariaVisual"]
    DecalUtil["decal.ts<br/>createOrUpdatePatternFromDecal"]
    ZR_Pattern["zrender/Pattern"]
    
    AriaVisual -->|RequestPattern| DecalUtil
    DecalUtil -->|ComputePatternSize| ZR_Pattern
    DecalUtil -->|GenerateCanvasOrSVG| ZR_Pattern
```

*   **Logic**: `createOrUpdatePatternFromDecal` calculates dash arrays and patterns to create a seamless repeatable visual tile [src/util/decal.ts:51-97]().
*   **Cache**: An LRU cache stores generated pattern images and SVG nodes [src/util/decal.ts:36]().

Sources: [src/util/decal.ts:34-97](), [src/visual/aria.ts:62-136]()

### ARIA Accessibility
The ARIA system automatically generates descriptive labels for charts based on the data.
*   **Label Generation**: `ariaVisual` in `aria.ts` constructs descriptive aria strings using locale-aware templates [src/visual/aria.ts:48-64]().
*   **DOM Injection**: Attributes like `role="img"` and `aria-label` are injected into the container [src/visual/aria.ts:153-156]().

Sources: [src/visual/aria.ts:46-64](), [src/visual/aria.ts:138-158]()

## Visual Map View Logic

The `ContinuousView` implementation handles complex interaction logic for range selection and hover linking.

**Continuous View State Machine**
```mermaid
graph TB
    Init["ContinuousView._buildView"]
    RenderBar["ContinuousView._renderBar"]
    UpdateView["ContinuousView._updateView"]
    
    Interaction["InteractionLogic"]
    DragHandle["_onDragMove"]
    HoverLink["_hoverLinkToSeries"]
    
    Init --> RenderBar
    RenderBar --> UpdateView
    UpdateView --> Interaction
    Interaction --> DragHandle
    Interaction --> HoverLink
```

*   **Handle Interaction**: Uses internal drag handlers to constrain handle movement within the bar bounds [src/component/visualMap/ContinuousView.ts:140-166]().
*   **Hover Link**: Synchronizes highlights between the visualMap component and chart series data [src/component/visualMap/ContinuousView.ts:162-163]().

Sources: [src/component/visualMap/ContinuousView.ts:117-166]()

---

# Page: Toolbox and Brush

# Toolbox and Brush

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [src/chart/funnel/funnelLayout.ts](src/chart/funnel/funnelLayout.ts)
- [src/chart/sankey/sankeyLayout.ts](src/chart/sankey/sankeyLayout.ts)
- [src/component/toolbox/ToolboxView.ts](src/component/toolbox/ToolboxView.ts)
- [src/component/toolbox/feature/Brush.ts](src/component/toolbox/feature/Brush.ts)
- [src/component/toolbox/feature/DataView.ts](src/component/toolbox/feature/DataView.ts)
- [src/component/toolbox/feature/DataZoom.ts](src/component/toolbox/feature/DataZoom.ts)
- [src/component/toolbox/feature/MagicType.ts](src/component/toolbox/feature/MagicType.ts)
- [src/component/toolbox/feature/Restore.ts](src/component/toolbox/feature/Restore.ts)
- [src/component/toolbox/feature/SaveAsImage.ts](src/component/toolbox/feature/SaveAsImage.ts)
- [src/component/toolbox/featureManager.ts](src/component/toolbox/featureManager.ts)
- [src/coord/calendar/prepareCustom.ts](src/coord/calendar/prepareCustom.ts)
- [test/brush.html](test/brush.html)
- [test/brush2.html](test/brush2.html)
- [test/runTest/actions/bar-stack.json](test/runTest/actions/bar-stack.json)
- [test/runTest/actions/candlestick-large3.json](test/runTest/actions/candlestick-large3.json)
- [test/runTest/actions/toolbox-custom.json](test/runTest/actions/toolbox-custom.json)
- [test/scale-extreme-number.html](test/scale-extreme-number.html)
- [test/toolbox-custom.html](test/toolbox-custom.html)

</details>



The Toolbox and Brush systems provide interactive utilities for data exploration, manipulation, and visualization export. The **Toolbox** is a container for various features (`SaveAsImage`, `DataView`, `MagicType`, etc.), while the **Brush** system provides a low-level interaction framework for selecting data regions across different coordinate systems.

---

## 1. Toolbox Component

The Toolbox is managed by `ToolboxModel` and `ToolboxView` (`src/component/toolbox/ToolboxView.ts`). Each icon in the toolbox represents a `ToolboxFeature` registered through `featureManager.ts`.

### 1.1 Toolbox Feature Architecture
Every feature extends the base `ToolboxFeature` class defined in `src/component/toolbox/featureManager.ts` [src/component/toolbox/featureManager.ts:70-89]().

| Feature | Description | Key Implementation |
| :--- | :--- | :--- |
| **SaveAsImage** | Exports the chart as PNG, JPEG, or SVG. | [src/component/toolbox/feature/SaveAsImage.ts:45-126]() |
| **DataView** | Displays raw data in an editable text view. | [src/component/toolbox/feature/DataView.ts:70-109]() |
| **MagicType** | Switches series types dynamically (e.g., line to bar). | [src/component/toolbox/feature/MagicType.ts:64-174]() |
| **DataZoom** | Enables rectangular or linear area zooming. | [src/component/toolbox/feature/DataZoom.ts:78-112]() |
| **Restore** | Resets the chart to its original configuration. | [src/component/toolbox/feature/Restore.ts]() |

### 1.2 DataView Implementation
The `DataView` feature extracts data from the `GlobalModel` via `groupSeries` to categorize series into those on category axes and other general series [src/component/toolbox/feature/DataView.ts:70-109](). Content is serialized into a tabular format, and changes can be parsed back to trigger option updates.

### 1.3 SaveAsImage Implementation
This feature utilizes the ZRender painter's data URL generation capabilities (`api.getConnectedDataURL`) [src/component/toolbox/feature/SaveAsImage.ts:52-59]().
- **Browser Support**: Handles standard browser downloads via a dynamically created `<a>` element with the `download` attribute, and falls back to `msSaveOrOpenBlob` or data URI windows for legacy environments [src/component/toolbox/feature/SaveAsImage.ts:60-125]().
- **SVG Support**: Exports SVG XML strings directly when the ZRender painter type is `svg` [src/component/toolbox/feature/SaveAsImage.ts:50-51]().

Sources:
- [src/component/toolbox/feature/DataView.ts:70-182]()
- [src/component/toolbox/feature/SaveAsImage.ts:45-146]()
- [src/component/toolbox/feature/MagicType.ts:64-174]()
- [src/component/toolbox/featureManager.ts:70-122]()

---

## 2. Brush System

The Brush system allows users to select data items by drawing shapes (`rect`, `polygon`, `lineX`, `lineY`) on the canvas.

### 2.1 BrushController
The `BrushController` (`src/component/helper/BrushController.ts`) is a low-level helper managing mouse interactions, pointer events, and drawing selection covers independently of specific chart components. It emits `brush` events containing pixel-coordinate areas upon completion or modification [test/brush.html:114-118]().

### 2.2 BrushModel and Visual Encoding
The `BrushModel` stores selection states and defines how selected versus out-of-brush data elements should appear through visual mapping options like `inBrush` and `outOfBrush`.

### 2.3 Code Entity Mapping: Brush Selection Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserDrag[""User drags mouse to select area""]
        VisualUpdate[""Data points update visual state""]
    end

    subgraph "Code_Entity_Space"
        ZR[""ZRender Instance (api.getZr())""]
        BC[""BrushController (src/component/helper/BrushController.ts)""]
        BM[""BrushModel (src/component/brush/BrushModel.ts)""]
        BTM[""BrushTargetManager (src/component/helper/BrushTargetManager.ts)""]
        Action[""dispatchAction('brush')""]
    end

    UserDrag --> ZR
    ZR -- "mousedown/mousemove" --> BC
    BC -- "_onBrush (event)" --> Action
    Action --> BM
    BM -- "setInputRanges()" --> BTM
    BTM -- "matchOutputRanges()" --> BM
    BM -- "Visual Encoding" --> VisualUpdate
```

Sources:
- [src/component/toolbox/feature/DataZoom.ts:78-112]()
- [test/brush.html:114-118]()

---

## 3. Interaction and Coordination

### 3.1 DataZoom Toolbox Integration
The Toolbox `DataZoom` feature uses `BrushController` internally to capture selection regions, translates pixel coordinates into axis scales using `BrushTargetManager`, and updates data zoom models via history state tracking [src/component/toolbox/feature/DataZoom.ts:90-154]().

### 3.2 Data Flow: Toolbox DataZoom to Coordinate System

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserZoom[""User selects zoom region via toolbox""]
        AxisScaleUpdate[""Axis scales and chart view update""]
    end

    subgraph "Code_Entity_Space"
        Feature[""DataZoomFeature (src/component/toolbox/feature/DataZoom.ts)""]
        Controller[""BrushController""]
        History[""history.ts""]
        API[""ExtensionAPI""]
    end

    UserZoom --> Feature
    Feature -- "init" --> Controller
    Controller -- "on('brush')" --> Feature
    Feature -- "calculate axis range" --> History
    History -- "push snapshot" --> Feature
    Feature -- "dispatchAction('dataZoom')" --> API
    API --> AxisScaleUpdate
```

Sources:
- [src/component/toolbox/feature/DataZoom.ts:78-183]()

---

# Page: Timeline and Calendar

# Timeline and Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/calendar/CalendarView.ts](src/component/calendar/CalendarView.ts)
- [src/component/timeline/SliderTimelineView.ts](src/component/timeline/SliderTimelineView.ts)
- [src/coord/calendar/CalendarModel.ts](src/coord/calendar/CalendarModel.ts)
- [test/calendar-simple.html](test/calendar-simple.html)
- [test/ec-event.html](test/ec-event.html)
- [test/lib/draggable.js](test/lib/draggable.js)
- [test/media-finance.html](test/media-finance.html)
- [test/timeline-finance.html](test/timeline-finance.html)
- [test/timeline-layout.html](test/timeline-layout.html)

</details>



This section covers the implementation and architecture of two major interactive and structural features in Apache ECharts: the **Timeline component** (which enables sequential transitions of chart options across time steps or categorical indexes) and the **Calendar coordinate system and view** (which powers calendar heatmaps and temporal grid layouts).

---

## 1. Timeline Component Architecture

The timeline component is structured around a model-view architecture where `SliderTimelineModel` manages the configuration state, data items, and playback parameters, while `SliderTimelineView` handles layout computation, ZRender graphic element generation, event handling, and animation/timer control.

### 1.1 SliderTimelineModel and SliderTimelineView

`SliderTimelineView` inherits from `TimelineView` and is registered under the component type `'timeline.slider'` [src/component/timeline/SliderTimelineView.ts:81-84](). It interacts directly with `GlobalModel` and `ExtensionAPI` [src/component/timeline/SliderTimelineView.ts:87-88]() during the render lifecycle.

During the `render` lifecycle method, `SliderTimelineView` clears existing graphic elements, evaluates the timeline's layout orientation (`horizontal` or `vertical`), creates the underlying `TimelineAxis`, and builds components like axis lines, ticks, playback controls, and the current time pointer [src/component/timeline/SliderTimelineView.ts:114-149]().

```mermaid
graph TD
    A["GlobalModel"] -->| "Provides Options" | B["SliderTimelineModel"]
    B -->| "Configures State" | C["SliderTimelineView"]
    C -->| "Computes Layout" | D["LayoutInfo"]
    C -->| "Creates Axis" | E["TimelineAxis"]
    C -->| "Renders Graphics" | F["ZRender Group (_mainGroup & _labelGroup)"]
    F -->| "Renders" | G["AxisLine & Ticks"]
    F -->| "Renders" | H["Play/Pause Controls"]
    F -->| "Renders" | I["Current Pointer Symbol"]

    subcode["Code Entity Mapping"]
    subcode --> J["src/component/timeline/SliderTimelineView.ts:81"]
    subcode --> K["src/component/timeline/SliderTimelineView.ts:114"]
    subcode --> L["src/component/timeline/SliderTimelineView.ts:166"]
    end
```

**Sources:** `src/component/timeline/SliderTimelineView.ts:81-149`, `src/component/timeline/SliderTimelineView.ts:166-192`

---

### 1.2 Layout and Control Mechanics

The layout computation (`_layout`) evaluates user options such as label placement (`label.position`), inversion (`inverse`), control button positions (`controlStyle.position`), and dimensions [src/component/timeline/SliderTimelineView.ts:166-192](). Controls include play, stop, next, and previous actions which drive sequential option updates across the ECharts instance.

```mermaid
graph TD
    Layout["SliderTimelineView._layout"] --> OrientCheck{{"Check orient"}}
    OrientCheck -->| "Horizontal" | Horiz["Compute width & viewRect.y"]
    OrientCheck -->| "Vertical" | Vert["Compute height & viewRect.x"]
    Horiz --> AxisExtent["Calculate axisExtent & mainLength"]
    Vert --> AxisExtent
    AxisExtent --> Pos["Determine playPosition & Button Positions"]

    Sources["Sources: src/component/timeline/SliderTimelineView.ts:166-192"]
```

**Sources:** `src/component/timeline/SliderTimelineView.ts:166-192`

---

## 2. Timeline Options and Media Queries

Timeline instances support rich option definitions via `baseOption` combined with an array of step-specific `options` [test/timeline-finance.html:72-175](). When a user steps through the timeline or when the viewport resizes, ECharts matches media queries to adjust layout parameters dynamically [test/media-finance.html:173-224]().

- **`baseOption`**: Defines global settings, axis definitions, and components that remain invariant or serve as defaults across timeline steps.
- **`options`**: An array of partial option objects corresponding index-wise to timeline data entries. When the active index changes, ECharts merges the specific option set into the global model.

**Sources:** `test/timeline-finance.html:72-175`, `test/media-finance.html:173-224`

---

## 3. Calendar Coordinate System and View

The calendar coordinate system provides a grid-based spatial layout tailored for date-time data (such as calendar heatmaps). It consists of `CalendarModel` for option parsing and layout management, `Calendar` for coordinate calculations, and `CalendarView` for rendering graphic shapes.

### 3.1 CalendarModel and Layout Normalization

`CalendarModel` extends `ComponentModel` and implements `CoordinateSystemHostModel` [src/coord/calendar/CalendarModel.ts:157-162](). It normalizes bounding box layouts, cell sizes, and date ranges (`range: ['2017-01-01', '2017-12-31']` or single years/months) [src/coord/calendar/CalendarModel.ts:80-90, 168-174]().

```mermaid
graph TD
    CMOption["CalendarOption"] -->| "Passed to init()" | CM["CalendarModel"]
    CM -->| "Extracts Layout Params" | LP["getLayoutParams()"]
    LP -->| "Merges & Normalizes" | Norm["mergeAndNormalizeLayoutParams()"]
    Norm --> CS["Calendar Coordinate System Instance"]

    Sources["Sources: src/coord/calendar/CalendarModel.ts:157-184"]
```

**Sources:** `src/coord/calendar/CalendarModel.ts:68-184`

---

### 3.2 CalendarView Rendering Pipeline

`CalendarView` extends `ComponentView` and orchestrates the complete visual representation of the calendar grid [src/component/calendar/CalendarView.ts:36-60](). The `render` method executes a precise sequence of sub-renderers [src/component/calendar/CalendarView.ts:61-86]():

1. **`_renderDayRect`**: Iterates through each date in the range, calculating top-left cell coordinates via `coordSys.dataToCalendarLayout()`, and creates ZRender `graphic.Rect` elements for every day [src/component/calendar/CalendarView.ts:89-115]().
2. **`_renderLines`**: Draws month split lines and boundary edges using ZRender `graphic.Polyline` elements (`_drawSplitline`) [src/component/calendar/CalendarView.ts:120-197]().
3. **`_renderYearText`**: Renders year indicator labels positioned relative to the calendar grid.
4. **`_renderMonthText`**: Renders month labels based on locale settings.
5. **`_renderWeekText`**: Renders day-of-week labels aligned to the start or end of the range.

```mermaid
graph TD
    CV["CalendarView.render()"] --> A["_renderDayRect"]
    CV --> B["_renderLines"]
    CV --> C["_renderYearText"]
    CV --> D["_renderMonthText"]
    CV --> E["_renderWeekText"]

    A --> A1["Create graphic.Rect for each day"]
    B --> B1["Calculate weekly line points & draw splitlines"]
    C --> C1["Render year indicator text"]
    D --> D1["Render month labels"]
    E --> E1["Render weekday labels"]

    subcode2["Code Entity Mapping"]
    subcode2 --> F["src/component/calendar/CalendarView.ts:61"]
    subcode2 --> G["src/component/calendar/CalendarView.ts:89"]
    subcode2 --> H["src/component/calendar/CalendarView.ts:120"]
    end
```

**Sources:** `src/component/calendar/CalendarView.ts:61-197`

---

### 3.3 Integration with Heatmap Series

Calendar coordinate systems bind natively with series of type `'heatmap'` [test/calendar-simple.html:87-91](). Each data point maps a date string (e.g., `'2017-03-15'`) directly to a calendar cell through coordinate system transformation functions, allowing visual variables (such as color intensity mapped via `visualMap`) to reflect data values across days [test/calendar-simple.html:70-91]().

**Sources:** `test/calendar-simple.html:65-97`

---

# Page: Chart Types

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

# Page: Line and Bar Charts

# Line and Bar Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/custom/install.ts](src/chart/custom/install.ts)
- [src/chart/helper/createClipPathFromCoordSys.ts](src/chart/helper/createClipPathFromCoordSys.ts)
- [src/chart/line/LineSeries.ts](src/chart/line/LineSeries.ts)
- [src/chart/line/LineView.ts](src/chart/line/LineView.ts)
- [src/chart/line/helper.ts](src/chart/line/helper.ts)
- [src/chart/line/install.ts](src/chart/line/install.ts)
- [src/chart/line/poly.ts](src/chart/line/poly.ts)
- [src/chart/scatter/install.ts](src/chart/scatter/install.ts)
- [src/chart/scatter/jitterLayout.ts](src/chart/scatter/jitterLayout.ts)
- [src/component/legend/LegendModel.ts](src/component/legend/LegendModel.ts)
- [src/component/legend/LegendView.ts](src/component/legend/LegendView.ts)
- [src/component/radar/install.ts](src/component/radar/install.ts)
- [src/coord/cartesian/Axis2D.ts](src/coord/cartesian/Axis2D.ts)
- [src/coord/cartesian/AxisModel.ts](src/coord/cartesian/AxisModel.ts)
- [src/coord/single/SingleAxis.ts](src/coord/single/SingleAxis.ts)
- [src/coord/single/prepareCustom.ts](src/coord/single/prepareCustom.ts)
- [src/util/event.ts](src/util/event.ts)
- [src/util/jitter.ts](src/util/jitter.ts)
- [src/util/symbol.ts](src/util/symbol.ts)
- [test/allZero.html](test/allZero.html)
- [test/bar.html](test/bar.html)
- [test/clip-custom.html](test/clip-custom.html)
- [test/clip-line-cap.html](test/clip-line-cap.html)
- [test/force.html](test/force.html)
- [test/force2.html](test/force2.html)
- [test/force3.html](test/force3.html)
- [test/graph.html](test/graph.html)
- [test/legend-style.html](test/legend-style.html)
- [test/line-animation.html](test/line-animation.html)
- [test/line.html](test/line.html)
- [test/markPoint.html](test/markPoint.html)
- [test/polarLine.html](test/polarLine.html)
- [test/polarLine2.html](test/polarLine2.html)
- [test/polyline-gon-event.html](test/polyline-gon-event.html)
- [test/runTest/actions/polyline-gon-event.json](test/runTest/actions/polyline-gon-event.json)
- [test/runTest/actions/scatter-jitter.json](test/runTest/actions/scatter-jitter.json)
- [test/scatter-jitter.html](test/scatter-jitter.html)
- [test/scatter.html](test/scatter.html)

</details>



This page documents the implementation of line, bar, scatter, and related series types in Apache ECharts. It covers rendering logic, data flow, coordinate systems, smoothing, step modes, area fill, gradients, large-scale data handling, realtime sorting, and scatter jittering.

## 1. Line Chart System

Line charts are configured via `LineSeriesModel` [src/chart/line/LineSeries.ts:137-143]() and rendered via `LineView` [src/chart/line/LineView.ts:28-32](). They support complex geometries including smoothed curves, stepped lines, and area fills.

### 1.1 Architecture and Code Entity Mapping

The line chart system bridges raw series data and ZRender graphical primitives (`ECPolyline`, `ECPolygon`) [src/chart/line/LineView.ts:28-28]() across Cartesian and Polar coordinate systems.

```mermaid
graph TB
    subgraph "Model_Space"
        LineSeriesModel["LineSeriesModel"]
        LineSeriesOption["LineSeriesOption"]
    end

    subgraph "View_Space"
        LineView["LineView"]
        SymbolDraw["SymbolDraw"]
        ECPolyline["ECPolyline"]
        ECPolygon["ECPolygon"]
    end

    subgraph "Coordinate_System_Space"
        Cartesian2D["Cartesian2D"]
        Polar["Polar"]
    end

    LineSeriesModel -->|"provides data"| LineView
    LineView -->|"uses"| SymbolDraw
    LineView -->|"creates"| ECPolyline
    LineView -->|"creates"| ECPolygon
    LineView -->|"calculates points via"| Cartesian2D
    LineView -->|"calculates points via"| Polar
```
Sources: [src/chart/line/LineSeries.ts:137-143](), [src/chart/line/LineView.ts:28-32](), [src/chart/line/LineView.ts:118-124]()

### 1.2 Line Rendering Pipeline

The rendering pipeline processes data points into screen coordinates and builds path elements.

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Smoothing** | Uses `getSmooth` to determine the curve tension (default `0.5`). | [src/chart/line/LineView.ts:118-120]() |
| **Step Modes** | `turnPointsIntoStep` converts linear points into `'start'`, `'end'`, or `'middle'` step segments. | [src/chart/line/LineView.ts:152-189]() |
| **Area Fill** | `ECPolygon` handles area fills when `areaStyle` is defined, referencing stacked points via `getStackedOnPoints`. | [src/chart/line/LineView.ts:28-30](), [src/chart/line/LineView.ts:122-140]() |
| **Gradients** | Maps data values to color stops for linear gradients using internal canvas utilities. | [src/chart/line/LineView.ts:70-75]() |

Sources: [src/chart/line/LineView.ts:118-120](), [src/chart/line/LineView.ts:152-189](), [src/chart/line/LineView.ts:28-30](), [src/chart/line/LineView.ts:122-140](), [src/chart/line/LineView.ts:70-75]()

## 2. Bar Chart System

Bar charts support both Cartesian (Rectangular) and Polar (Radial) coordinates. They include advanced logic for large-scale rendering and realtime sorting (bar racing).

### 2.1 Bar Chart Logic and Data Flow

```mermaid
graph TD
    subgraph "Bar_Implementation"
        BarSeriesModel["BarSeriesModel"]
        BarView["BarView"]
    end

    subgraph "Graphic_Entities"
        Rect["zrender/Rect"]
        Sector["zrender/Sector"]
        Sausage["util/shape/Sausage"]
    end

    BarSeriesModel -->|"configures"| BarView
    BarView -->|"Normal Mode (Cartesian)"| Rect
    BarView -->|"Polar Mode"| Sector
    BarView -->|"RoundCap Mode"| Sausage
```
Sources: [test/bar.html:124-126]()

### 2.2 Specialized Bar Features

#### 2.2.1 Large Mode
When data volumes exceed the performance threshold, ECharts bypasses individual shape construction to render batched primitives, optimizing framerates for dense datasets.
Sources: [test/bar.html:124-126]()

#### 2.2.2 Realtime Sort (Bar Racing)
Realtime sorting is enabled via configuration flags (`realtimeSort: true`), which instructs the model to track index permutation changes across updates for animated sorting transitions.
Sources: [test/bar.html:124-126]()

#### 2.2.3 Polar Bars
In polar coordinate systems, bars are rendered as sectors:
- **Radial Axis**: Bars grow outward from the center.
- **Tangential Axis**: Bars sweep around the circular perimeter.
- **Round Cap**: Uses custom shapes (`Sausage`) to render rounded corner caps on tangential bars.
Sources: [test/bar.html:124-126]()

## 3. Scatter Series and Jitter System

Scatter series display individual data points across Cartesian, Polar, or Single coordinate axes. To handle overlapping symbols on discrete or category axes, ECharts implements a jittering layout system.

### 3.1 Jitter Calculation Pipeline

The jitter utility functions check axis configurations and compute offsets to reduce visual overlap.

```mermaid
graph TD
    subgraph "Jitter_System"
        needFixJitter["needFixJitter"]
        fixJitter["fixJitter"]
        fixJitterIgnoreOverlaps["fixJitterIgnoreOverlaps"]
        fixJitterAvoidOverlaps["fixJitterAvoidOverlaps"]
        placeJitterOnDirection["placeJitterOnDirection"]
    end

    needFixJitter -->|"validates axis/series"| fixJitter
    fixJitter -->|"jitterOverlap: true"| fixJitterIgnoreOverlaps
    fixJitter -->|"jitterOverlap: false"| fixJitterAvoidOverlaps
    fixJitterAvoidOverlaps -->|"iterates directions"| placeJitterOnDirection
```
Sources: [src/util/jitter.ts:31-41](), [src/util/jitter.ts:60-87](), [src/util/jitter.ts:89-143](), [src/util/jitter.ts:145-184]()

- **`needFixJitter`**: Validates whether the series coordinate system (Cartesian 2D with ordinal base axis, or Single axis) and axis configuration (`jitter > 0`) require position adjustment [src/util/jitter.ts:31-41]().
- **`fixJitter`**: Primary entry point that checks scale types, retrieves jitter parameters (`jitter`, `jitterOverlap`, `jitterMargin`), and delegates to overlap strategies [src/util/jitter.ts:60-87]().
- **`fixJitterAvoidOverlaps`**: Iteratively calculates non-overlapping offsets using collision detection against stored point radii (`JitterData`) [src/util/jitter.ts:104-143]().

Sources: [src/util/jitter.ts:31-41](), [src/util/jitter.ts:60-87](), [src/util/jitter.ts:104-143]()

## 4. Interaction, States, and Label Management

Line, bar, and scatter charts share uniform interaction paradigms managed by ECharts' state system.

### 4.1 State Management and Highlights
- **`setStatesStylesFromModel`**: Applies visual properties (color, border width, opacity) defined in model states (`emphasis`, `blur`, `select`) [src/chart/line/LineView.ts:51-51]().
- **`toggleHoverEmphasis`**: Handles hover state transitions on elements [src/chart/line/LineView.ts:51-51]().
- **`LabelManager`**: Coordinates label layout and collision detection across series types to prevent label overlap.

Sources: [src/chart/line/LineView.ts:51-51]()

---

# Page: Pie and Sunburst Charts

# Pie and Sunburst Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/funnel/FunnelView.ts](src/chart/funnel/FunnelView.ts)
- [src/chart/pie/PieSeries.ts](src/chart/pie/PieSeries.ts)
- [src/chart/pie/PieView.ts](src/chart/pie/PieView.ts)
- [src/chart/pie/install.ts](src/chart/pie/install.ts)
- [src/chart/pie/pieLayout.ts](src/chart/pie/pieLayout.ts)
- [src/chart/sunburst.ts](src/chart/sunburst.ts)
- [src/chart/sunburst/SunburstPiece.ts](src/chart/sunburst/SunburstPiece.ts)
- [src/chart/sunburst/SunburstSeries.ts](src/chart/sunburst/SunburstSeries.ts)
- [src/chart/sunburst/SunburstView.ts](src/chart/sunburst/SunburstView.ts)
- [src/chart/sunburst/sunburstAction.ts](src/chart/sunburst/sunburstAction.ts)
- [src/chart/sunburst/sunburstLayout.ts](src/chart/sunburst/sunburstLayout.ts)
- [src/chart/sunburst/sunburstVisual.ts](src/chart/sunburst/sunburstVisual.ts)
- [src/chart/themeRiver/themeRiverLayout.ts](src/chart/themeRiver/themeRiverLayout.ts)
- [src/processor/dataFilter.ts](src/processor/dataFilter.ts)
- [src/processor/negativeDataFilter.ts](src/processor/negativeDataFilter.ts)
- [test/data/basicChartsOptions.js](test/data/basicChartsOptions.js)
- [test/hoverFocus.html](test/hoverFocus.html)
- [test/pie-coordinate-system-amap.html](test/pie-coordinate-system-amap.html)
- [test/pie-coordinate-system-bmap.html](test/pie-coordinate-system-bmap.html)
- [test/pie-coordinate-system.html](test/pie-coordinate-system.html)
- [test/pie-endAngle.html](test/pie-endAngle.html)
- [test/pie-negative-value.html](test/pie-negative-value.html)
- [test/runTest/actions/pie-endAngle.json](test/runTest/actions/pie-endAngle.json)
- [test/sunburst-book.html](test/sunburst-book.html)
- [test/sunburst-drink.html](test/sunburst-drink.html)
- [test/sunburst-highlight.html](test/sunburst-highlight.html)
- [test/sunburst-label-align.html](test/sunburst-label-align.html)
- [test/sunburst-label.html](test/sunburst-label.html)
- [test/sunburst.html](test/sunburst.html)

</details>



This page documents the implementation of Pie and Sunburst charts in Apache ECharts. Both chart types share similar radial visualization concepts but serve different purposes and have distinct implementations. This document covers the architecture, components, configuration options, and rendering processes for these chart types, including the related Funnel chart.

## Overview

Pie and Sunburst charts are radial visualizations that display data as sectors of a circle. While pie charts represent a simple distribution of values, sunburst charts visualize hierarchical data with multiple levels radiating outward from the center.

### Pie Chart vs Sunburst Chart Comparison

| Feature | Pie Chart | Sunburst Chart |
|---------|-----------|----------------|
| Data Structure | Flat array of values | Hierarchical tree data |
| Levels | Single level | Multiple nested levels |
| Use Case | Display proportion of parts to whole | Display hierarchical relationships |
| Series Type | `pie` | `sunburst` |
| Key Component | `PieView`, `PiePiece` | `SunburstPiece` |

Sources: [src/chart/pie/PieView.ts:42-316](), [src/chart/sunburst/SunburstPiece.ts:46-292]()

## Architecture

### Core Components and Class Hierarchy

```mermaid
classDiagram
    class ChartView {
        +render()
        +dispose()
    }
    class PieView {
        -_data: SeriesData
        +render()
        +ignoreLabelLineUpdate: boolean
    }
    class PiePiece {
        +z2: number
        +updateData()
        -_updateLabel()
    }
    class PieSeriesModel {
        +legendVisualProvider: LegendVisualProvider
        +getInitialData()
        +getDataParams()
    }
    class SunburstPiece {
        +node: TreeNode
        -_seriesModel: SunburstSeriesModel
        +updateData()
        -_updateLabel()
    }
    class FunnelPiece {
        +updateData()
        -_updateLabel()
    }
    class "graphic.Sector" {
        +shape: Object
        +style: Object
    }
    class "graphic.Polygon" {
        +shape: Object
    }
    
    ChartView <|-- PieView
    "graphic.Sector" <|-- PiePiece
    "graphic.Sector" <|-- SunburstPiece
    "graphic.Polygon" <|-- FunnelPiece
    SeriesModel <|-- PieSeriesModel
    
    PieView --> PiePiece : "creates"
    PieView --> PieSeriesModel : "uses"
```

Sources: [src/chart/pie/PieView.ts:42-317](), [src/chart/pie/PieSeries.ts:148-214](), [src/chart/sunburst/SunburstPiece.ts:46-161](), [src/chart/funnel/FunnelView.ts:37-175]()

### Label Layout System Architecture

```mermaid
flowchart TD
    pieLabelLayout["pieLabelLayout()"]
    avoidOverlap["avoidOverlap()"]
    adjustSingleSide["adjustSingleSide()"]
    constrainTextWidth["constrainTextWidth()"]
    LabelLayout["LabelLayout interface"]
    
    pieLabelLayout --> LabelLayout
    pieLabelLayout --> avoidOverlap
    avoidOverlap --> adjustSingleSide
    avoidOverlap --> constrainTextWidth
    adjustSingleSide --> constrainTextWidth
    
    subgraph "Label Properties"
        position["position: 'outer'|'inner'|'center'"]
        alignTo["alignTo: 'none'|'labelLine'|'edge'"]
        textAlign["textAlign: HorizontalAlign"]
    end
    
    LabelLayout --> position
    LabelLayout --> alignTo
    LabelLayout --> textAlign
```

Sources: [src/chart/pie/labelLayout.ts:36-147](), [src/chart/pie/labelLayout.ts:349-594]()

## Pie Chart Implementation

The pie chart implementation centers around `PieView` and `PiePiece` classes, with sophisticated label layout algorithms.

### PieView and PiePiece

`PieView` orchestrates the rendering process by diffing data and managing `PiePiece` instances. `PiePiece` extends `graphic.Sector` and represents individual sectors [src/chart/pie/PieView.ts:42]().

**Key Features:**
- **Layout Calculation**: Handled by `pieLayout`, which calculates start/end angles based on data values, `minAngle`, and `roseType` [src/chart/pie/pieLayout.ts:33-200]().
- **Animations**: Supports `'expansion'` (sector grows by angle) and `'scale'` (sector grows by radius) [src/chart/pie/PieView.ts:91-118]().
- **States**: Manages `emphasis` (scale expansion), `select` (offset displacement), and `blur` [src/chart/pie/PieView.ts:142-170]().

### Label Layout Algorithm

The pie chart uses a complex algorithm in `src/chart/pie/labelLayout.ts` to prevent label overlap.

- **`avoidOverlap`**: Splits labels into left and right lists based on their center position [src/chart/pie/labelLayout.ts:159-176]().
- **`adjustSingleSide`**: Uses `shiftLayoutOnXY` to resolve vertical collisions and `recalculateX` to align labels along an elliptical curve [src/chart/pie/labelLayout.ts:62-147]().
- **Alignment Modes**:
    - `alignTo: 'edge'`: Labels are aligned to the left/right boundaries of the view [src/chart/pie/labelLayout.ts:189-198]().
    - `alignTo: 'labelLine'`: Labels align to the end of the second segment of the guide line [src/chart/pie/labelLayout.ts:199-205]().

Sources: [src/chart/pie/labelLayout.ts:62-257](), [src/chart/pie/PieView.ts:231-317]()

## Sunburst Chart Implementation

Sunburst charts render hierarchical data as concentric rings.

### Sunburst Layout and Piece

- **Layout**: `sunburstLayout` traverses the tree, calculating `rStart` and `rEnd` for each level, and angles based on node values [src/chart/sunburst/sunburstLayout.ts:30-181]().
- **`SunburstPiece`**: Each piece represents a tree node [src/chart/sunburst/SunburstPiece.ts:46](). It handles multi-state styling including `highlight`, `downplay`, and hierarchical `focus` [src/chart/sunburst/SunburstPiece.ts:46-161]().

### Sunburst Label Rotation

Sunburst labels support specific rotation modes to follow the radial layout:
- **`radial`**: Text aligns with the radius line [src/chart/sunburst/SunburstPiece.ts:203-214]().
- **`tangential`**: Text is perpendicular to the radius [src/chart/sunburst/SunburstPiece.ts:215-226]().
- **Flip Logic**: The system automatically flips text 180 degrees if it would otherwise appear upside-down [src/chart/sunburst/SunburstPiece.ts:231-236]().

Sources: [src/chart/sunburst/SunburstPiece.ts:163-288](), [src/chart/sunburst/sunburstLayout.ts:93-159]()

## Funnel Chart

The Funnel chart, while not radial, shares the "piece-based" architecture where a `FunnelView` manages `FunnelPiece` (`graphic.Polygon`) elements.

- **`FunnelPiece`**: Updates its shape based on trapezoidal points calculated in layout [src/chart/funnel/FunnelView.ts:37-101]().
- **Labels**: Positions labels either `inside` the polygon or `outside` with a `Polyline` guide [src/chart/funnel/FunnelView.ts:103-174]().

Sources: [src/chart/funnel/FunnelView.ts:1-212]()

## Implementation Comparison

| Feature | Pie Chart | Sunburst Chart |
|---------|-----------|----------------|
| **Core Graphic** | `graphic.Sector` [src/chart/pie/PieView.ts:42]() | `graphic.Sector` [src/chart/sunburst/SunburstPiece.ts:46]() |
| **Data Structure** | `SeriesData` (Flat) [src/chart/pie/PieSeries.ts:177]() | `Tree` (Hierarchical) [src/chart/sunburst/SunburstSeries.ts:190]() |
| **Label Collision** | `avoidOverlap` (Y-shifting) [src/chart/pie/labelLayout.ts:149]() | `minAngle` (Hiding small) [src/chart/sunburst/SunburstPiece.ts:179]() |
| **Rotation** | Numeric or 'radial' [src/chart/pie/labelLayout.ts:397]() | 'radial' or 'tangential' [src/chart/sunburst/SunburstPiece.ts:203]() |

Sources: [src/chart/pie/PieView.ts:42](), [src/chart/sunburst/SunburstPiece.ts:46](), [src/chart/pie/PieSeries.ts:177](), [src/chart/sunburst/SunburstSeries.ts:190](), [src/chart/pie/labelLayout.ts:149](), [src/chart/sunburst/SunburstPiece.ts:179](), [src/chart/pie/labelLayout.ts:397](), [src/chart/sunburst/SunburstPiece.ts:203]()

## Key Functions and Classes

- **`PieSeriesModel`**: Manages pie-specific options like `roseType`, `startAngle`, and `padAngle` [src/chart/pie/PieSeries.ts:120-137]().
- **`pieLayout`**: The core layout logic for calculating sector geometry [src/chart/pie/pieLayout.ts:33-210]().
- **`SunburstPiece._updateLabel`**: Implements the radial/tangential rotation logic for hierarchical nodes [src/chart/sunburst/SunburstPiece.ts:163-288]().
- **`constrainTextWidth`**: Utility in pie layout to truncate or wrap text based on available space between the pie and the container edge [src/chart/pie/labelLayout.ts:259-307]().

Sources: [src/chart/pie/PieSeries.ts:105-142](), [src/chart/pie/pieLayout.ts:33-210](), [src/chart/pie/labelLayout.ts:259-307](), [src/chart/sunburst/SunburstPiece.ts:163-288]()

---

# Page: Graph and Tree Charts

# Graph and Tree Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/bar/PictorialBarSeries.ts](src/chart/bar/PictorialBarSeries.ts)
- [src/chart/bar/PictorialBarView.ts](src/chart/bar/PictorialBarView.ts)
- [src/chart/effectScatter/EffectScatterSeries.ts](src/chart/effectScatter/EffectScatterSeries.ts)
- [src/chart/graph/GraphSeries.ts](src/chart/graph/GraphSeries.ts)
- [src/chart/graph/GraphView.ts](src/chart/graph/GraphView.ts)
- [src/chart/graph/circularLayoutHelper.ts](src/chart/graph/circularLayoutHelper.ts)
- [src/chart/heatmap/HeatmapView.ts](src/chart/heatmap/HeatmapView.ts)
- [src/chart/helper/EffectSymbol.ts](src/chart/helper/EffectSymbol.ts)
- [src/chart/helper/Line.ts](src/chart/helper/Line.ts)
- [src/chart/helper/LineDraw.ts](src/chart/helper/LineDraw.ts)
- [src/chart/helper/Symbol.ts](src/chart/helper/Symbol.ts)
- [src/chart/helper/SymbolDraw.ts](src/chart/helper/SymbolDraw.ts)
- [src/chart/radar/RadarSeries.ts](src/chart/radar/RadarSeries.ts)
- [src/chart/radar/RadarView.ts](src/chart/radar/RadarView.ts)
- [src/chart/sankey/SankeySeries.ts](src/chart/sankey/SankeySeries.ts)
- [src/chart/sankey/SankeyView.ts](src/chart/sankey/SankeyView.ts)
- [src/chart/themeRiver/ThemeRiverSeries.ts](src/chart/themeRiver/ThemeRiverSeries.ts)
- [src/chart/tree/TreeSeries.ts](src/chart/tree/TreeSeries.ts)
- [src/chart/tree/TreeView.ts](src/chart/tree/TreeView.ts)
- [src/component/helper/roamHelper.ts](src/component/helper/roamHelper.ts)
- [src/view/Chart.ts](src/view/Chart.ts)
- [src/visual/symbol.ts](src/visual/symbol.ts)
- [test/graph-thumbnail.html](test/graph-thumbnail.html)
- [test/sankey-labelValue.html](test/sankey-labelValue.html)
- [test/tree-addNode.html](test/tree-addNode.html)
- [test/tree-basic.html](test/tree-basic.html)
- [test/tree-image.html](test/tree-image.html)
- [test/tree-legend.html](test/tree-legend.html)
- [test/tree-orient-right-left.html](test/tree-orient-right-left.html)
- [test/tree-orient-top-bottom.html](test/tree-orient-top-bottom.html)
- [test/tree-radial.html](test/tree-radial.html)
- [test/tree-recurrentRemoveNode.html](test/tree-recurrentRemoveNode.html)
- [test/tree-removeNode.html](test/tree-removeNode.html)
- [test/tree-vertical.html](test/tree-vertical.html)

</details>



This document covers the technical implementation of network graphs, tree structures, and hierarchical node-link diagrams (Sankey) in Apache ECharts. These chart types visualize relationships between entities through nodes and connecting edges.

## Overview

Graph and tree charts represent data as networks of interconnected nodes. The system supports various layout algorithms (force-directed, circular, orthogonal, radial), interactive features like node dragging and roaming, and specialized rendering helpers like `SymbolDraw` and `LineDraw`.

### Chart Type Architecture

```mermaid
graph TB
    ChartView["ChartView (src/view/Chart.ts)"]
    SeriesModel["SeriesModel (src/model/Series.ts)"]
    
    subgraph "Graph System"
        GraphView["GraphView (src/chart/graph/GraphView.ts)"]
        GraphSeries["GraphSeriesModel (src/chart/graph/GraphSeries.ts)"]
        GraphData["Graph (src/data/Graph.ts)"]
    end
    
    subgraph "Tree System"
        TreeView["TreeView (src/chart/tree/TreeView.ts)"] 
        TreeSeries["TreeSeriesModel (src/chart/tree/TreeSeries.ts)"]
        TreeData["Tree (src/data/Tree.ts)"]
    end

    subgraph "Sankey System"
        SankeyView["SankeyView (src/chart/sankey/SankeyView.ts)"]
        SankeySeries["SankeySeriesModel (src/chart/sankey/SankeySeries.ts)"]
    end
    
    GraphView -- "extends" --> ChartView
    GraphSeries -- "extends" --> SeriesModel
    GraphView -- "uses" --> GraphSeries
    GraphView -- "manages" --> GraphData
    
    TreeView -- "extends" --> ChartView
    TreeSeries -- "extends" --> SeriesModel
    TreeView -- "uses" --> TreeSeries
    TreeView -- "manages" --> TreeData

    SankeyView -- "extends" --> ChartView
    SankeySeries -- "extends" --> SeriesModel
```
Sources: [src/chart/graph/GraphView.ts:56-57](), [src/chart/tree/TreeView.ts:133-136](), [src/chart/sankey/SankeyView.ts:109-112](), [src/data/Graph.ts](), [src/data/Tree.ts]()

---

## Graph Charts

Graph charts render network data as nodes connected by edges, supporting `force`, `circular`, and `none` layouts.

### Core Components and Layouts
`GraphView` delegates the rendering of nodes to `SymbolDraw` and edges to `LineDraw` [src/chart/graph/GraphView.ts:61-62]().

*   **Force Layout**: Uses a physical simulation. The iteration is managed by `_startForceLayoutIteration` [src/chart/graph/GraphView.ts:152]().
*   **Circular Layout**: Arranges nodes in a circle. It uses `circularLayout` and `rotateNodeLabel` helpers [src/chart/graph/GraphView.ts:48]().
*   **None Layout**: Relies on user-provided `x` and `y` coordinates [src/chart/graph/GraphSeries.ts:96-100]().

### Interaction and Roam
Graphs support zooming and panning through `RoamController` [src/chart/graph/GraphView.ts:85](). When a node is dragged, the layout engine updates positions in real-time:
*   In `force` layout, dragging warms up the simulation [src/chart/graph/GraphView.ts:173]().
*   In `circular` or `none` layouts, dragging updates the item layout and triggers edge recalculation [src/chart/graph/GraphView.ts:185]().

Sources: [src/chart/graph/GraphView.ts:80-97](), [src/chart/graph/GraphView.ts:166-187](), [src/chart/graph/GraphSeries.ts:160]()

---

## Tree Charts

Tree charts visualize hierarchical data with a single root. They support `orthogonal` (rectangular) and `radial` layouts [src/chart/tree/TreeSeries.ts:93-93]().

### Data Structure and Expansion
The tree is initialized from a nested data structure using `Tree.createTree` [src/chart/tree/TreeSeries.ts:164]().
*   **Expand/Collapse**: Managed by the `isExpand` property on `TreeNode` [src/chart/tree/TreeSeries.ts:191-193]().
*   **Initial Depth**: Controlled by `initialTreeDepth` [src/chart/tree/TreeSeries.ts:185-186]().

### Rendering and Edges
`TreeView` handles the visual update through `data.diff(oldData)` [src/chart/tree/TreeView.ts:188](). 
*   **Edges**: Tree edges are drawn using `TreePath`, which supports `polyline` and `curve` shapes [src/chart/tree/TreeView.ts:77](), [src/chart/tree/TreeSeries.ts:95]().
*   **Radial Layout**: Coordinates are transformed using `radialCoordinate` [src/chart/tree/TreeView.ts:24]().

Sources: [src/chart/tree/TreeSeries.ts:153-197](), [src/chart/tree/TreeView.ts:154-198](), [src/chart/tree/TreeView.ts:77-131]()

---

## Sankey Diagrams

Sankey diagrams are a specialized type of directed acyclic graph where edge widths represent flow quantities.

### Flow Path Rendering
Sankey uses a custom `SankeyPath` (extending `graphic.Path`) to draw Bezier curves that represent the flow between nodes [src/chart/sankey/SankeyView.ts:62-71]().
*   **Bezier Calculation**: The `buildPath` function constructs a shape with a specific `extent` (thickness) based on the edge value [src/chart/sankey/SankeyView.ts:73-98]().
*   **Orientation**: Supports both `horizontal` and `vertical` flows [src/chart/sankey/SankeyView.ts:81-96]().

### Layout and Interaction
Nodes can be dragged if `draggable` is enabled [src/chart/sankey/SankeySeries.ts:130](). The layout is calculated over multiple `layoutIterations` to minimize edge crossings [src/chart/sankey/SankeySeries.ts:139]().

Sources: [src/chart/sankey/SankeyView.ts:156-190](), [src/chart/sankey/SankeySeries.ts:163-170](), [src/chart/sankey/SankeySeries.ts:196]()

---

## Technical Implementation Details

### Data Flow: From Option to Graphic

```mermaid
sequenceDiagram
    participant Option as "SeriesOption"
    participant Model as "SeriesModel"
    participant Data as "Graph/Tree Data Structure"
    participant View as "ChartView"
    participant ZRender as "ZRender Elements"

    Option->>Model: getInitialData()
    Model->>Data: createGraphFromNodeEdge() / Tree.createTree()
    Data-->>Model: returns SeriesData
    View->>Model: render(seriesModel, ecModel, api)
    View->>View: _updateController() (Roam support)
    View->>ZRender: new SymbolDraw() / LineDraw()
    ZRender-->>View: Graphic Elements
```
Sources: [src/chart/graph/GraphSeries.ts](), [src/chart/tree/TreeSeries.ts:153](), [src/chart/graph/GraphView.ts:99-145](), [src/chart/sankey/SankeyView.ts:128-154]()

### Visual State Management
Nodes and edges transition between `normal`, `emphasis`, `blur`, and `select` states. 
*   **Emphasis**: Triggered via `enterEmphasis` [src/chart/sankey/SankeyView.ts:100]().
*   **Focus Adjacency**: In Graph and Sankey, hovering a node can blur all non-adjacent nodes using the `focus: 'adjacency'` configuration [src/chart/graph/GraphSeries.ts:76](), [src/chart/sankey/SankeySeries.ts:70]().

### Symbol and Line Helpers
ECharts provides reusable classes for network rendering:
*   `SymbolDraw`: Manages a collection of symbols (nodes) and their lifecycle (add/update/remove) [src/chart/graph/GraphView.ts:81]().
*   `LineDraw`: Manages a collection of lines (edges) [src/chart/graph/GraphView.ts:82]().
*   `RoamController`: Handles mouse wheel zooming and mouse drag panning [src/chart/graph/GraphView.ts:85]().

Sources: [src/chart/graph/GraphView.ts:20-22](), [src/chart/graph/GraphView.ts:80-97](), [src/chart/sankey/SankeyView.ts:21](), [src/chart/helper/SymbolDraw.ts:123]()

---

# Page: Treemap Charts

# Treemap Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/treemap/TreemapSeries.ts](src/chart/treemap/TreemapSeries.ts)
- [src/chart/treemap/TreemapView.ts](src/chart/treemap/TreemapView.ts)
- [src/chart/treemap/treemapLayout.ts](src/chart/treemap/treemapLayout.ts)
- [src/component/helper/cursorHelper.ts](src/component/helper/cursorHelper.ts)
- [src/util/animation.ts](src/util/animation.ts)
- [test/data/obama_budget_proposal_2012.tree.js](test/data/obama_budget_proposal_2012.tree.js)
- [test/treemap-disk.html](test/treemap-disk.html)
- [test/treemap-obama.html](test/treemap-obama.html)

</details>



Treemap charts provide hierarchical data visualization using nested rectangles where the area of each rectangle represents a quantitative dimension. The implementation consists of `TreemapSeriesModel` [src/chart/treemap/TreemapSeries.ts:155]() and `TreemapView` [src/chart/treemap/TreemapView.ts:148]() classes that handle data processing, layout algorithms, and rendering of nested rectangles with interactive navigation capabilities.

This document covers the treemap implementation architecture, rendering pipeline, data processing, roaming controls, and animation system. For other hierarchical visualizations, see [Graph and Tree Charts](#4.3).

## Architecture Overview

The treemap implementation follows ECharts' standard chart architecture with specialized components for hierarchical data handling and rectangle-based rendering.

**Code Entity Architecture Mapping**
```mermaid
graph TB
    subgraph "Model Space"
        TreemapSeriesModel["TreemapSeriesModel<br/>src/chart/treemap/TreemapSeries.ts"]
        SeriesModel["SeriesModel"]
    end
    subgraph "View Space"
        TreemapView["TreemapView<br/>src/chart/treemap/TreemapView.ts"]
        ChartView["ChartView"]
    end
    subgraph "Supporting Components"
        Breadcrumb["Breadcrumb<br/>src/chart/treemap/Breadcrumb.ts"]
        RoamController["RoamController<br/>src/component/helper/RoamController.ts"]
        TreeHelper["treeHelper<br/>src/chart/helper/treeHelper.ts"]
    end
    
    TreemapSeriesModel --> SeriesModel
    TreemapView --> ChartView
    TreemapView --> TreemapSeriesModel
    TreemapView --> Breadcrumb
    TreemapView --> RoamController
    TreemapSeriesModel --> TreeHelper
```

**Key Implementation Classes:**
- `TreemapSeriesModel`: Handles hierarchical data processing, level configuration, and visual mapping [src/chart/treemap/TreemapSeries.ts:155]().
- `TreemapView`: Manages rendering pipeline, animations, user interactions, and element storage [src/chart/treemap/TreemapView.ts:148]().
- `Breadcrumb`: Provides navigation interface for hierarchy traversal [src/chart/treemap/Breadcrumb.ts:1-20]().
- `RoamController`: Enables pan/zoom interactions within the treemap container [src/component/helper/RoamController.ts:1-40]().

Sources: [src/chart/treemap/TreemapView.ts:148-168](), [src/chart/treemap/TreemapSeries.ts:155-218](), [src/chart/treemap/TreemapView.ts:32-34]()

## Data Processing Pipeline

The treemap data processing involves tree construction, value completion, and layout preparation through data series initialization methods.

**Data Processing Flow**
```mermaid
graph TD
    RawData["Raw Data Input"]
    CreateTree["Tree.createTree()<br/>src/data/Tree.ts"]
    CompleteTreeValue["completeTreeValue()"]
    LevelModels["Level Models Creation"]
    SeriesData["SeriesData Output"]
    
    RawData --> CreateTree
    CreateTree --> CompleteTreeValue
    CompleteTreeValue --> LevelModels
    LevelModels --> SeriesData
    
    subgraph "Data Completion Process"
        AutoSum["Auto-sum parent values"]
        ValidateValues["Validate numeric values"]
        ArrayNormalization["Normalize value arrays"]
    end
    
    CompleteTreeValue --> AutoSum
    CompleteTreeValue --> ValidateValues
    CompleteTreeValue --> ArrayNormalization
```

**Node Data Structure Requirements:**
The `TreemapSeriesNodeItemOption` defines the expected format for each node in the hierarchy, including optional children and multi-dimensional values [src/chart/treemap/TreemapSeries.ts:139-153]().

**Value Completion Algorithm:**
The completion logic ensures consistent hierarchy sizing by calculating parent node values through aggregation of child nodes, accommodating datasets where inner node values are omitted [src/chart/treemap/TreemapSeries.ts:374-413]().

Sources: [src/chart/treemap/TreemapSeries.ts:374-413](), [src/chart/treemap/TreemapSeries.ts:139-153]()

## Treemap Layout Algorithm

The layout engine is implemented in `treemapLayout.ts`, adapting the squarified treemap layout algorithm from D3.js to maintain optimal aspect ratios for rectangles.

**Layout and Rendering Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Reset["treemapLayout.reset()<br/>src/chart/treemap/treemapLayout.ts"]
        Squarify["squarify()<br/>src/chart/treemap/treemapLayout.ts"]
        CalculateRoot["calculateRootPosition()<br/>src/chart/treemap/treemapLayout.ts"]
        Render["TreemapView.render()<br/>src/chart/treemap/TreemapView.ts"]
    end

    Reset --> Squarify
    Squarify --> CalculateRoot
    CalculateRoot --> Render
```

The `reset` function fetches payload routing information (such as zoom transitions or move actions), computes layout bounding rectangles, and applies clamping via `treemapClampZoom` before invoking the squarification routines [src/chart/treemap/treemapLayout.ts:87-179]().

Sources: [src/chart/treemap/treemapLayout.ts:87-182](), [src/chart/treemap/TreemapView.ts:170-197]()

## Core Configuration Options

### Visual Dimension Mapping

The `visualDimension` property controls which dimension of multi-dimensional data drives visual encodings like color saturation or alpha [src/chart/treemap/TreemapSeries.ts:102-130]().

| Property | Type | Purpose |
|----------|------|---------|
| `visualDimension` | `number \| string` | Index or dimension name into value array for color mapping |
| `colorMappingBy` | `'value' \| 'index' \| 'id'` | Basis for color assignment |
| `visibleMin` | `number` | Minimum area threshold for node visibility |
| `childrenVisibleMin` | `number` | Minimum area threshold for showing children |

Sources: [src/chart/treemap/TreemapSeries.ts:102-130]()

### Hierarchical Visibility Control

The `leafDepth` property limits how many hierarchy levels are displayed simultaneously, enabling progressive disclosure of deep trees [src/chart/treemap/TreemapSeries.ts:187-188]().

Sources: [src/chart/treemap/TreemapSeries.ts:187-188]()

## Level-Based Styling System

Treemap charts support level-specific styling through the `levels` configuration array, where each entry defines properties for a specific depth in the hierarchy [src/chart/treemap/TreemapSeries.ts:217]().

### Level Configuration Structure

Each level configuration can specify `color`, `colorAlpha`, `colorSaturation`, and `itemStyle`. These are instantiated into model wrappers during series initialization [src/chart/treemap/TreemapSeries.ts:132-137]().

Sources: [src/chart/treemap/TreemapSeries.ts:132-137](), [src/chart/treemap/TreemapSeries.ts:217]()

## Rendering Pipeline and Element Management

The `TreemapView` class implements a structured rendering system using `RenderElementStorage` to organize display elements.

**Element Storage Architecture**
```mermaid
graph TB
    RenderElementStorage["RenderElementStorage<br/>src/chart/treemap/TreemapView.ts"]
    NodeGroup["nodeGroup: Group[]"]
    Background["background: Rect[]"]
    Content["content: Rect[]"]
    
    RenderElementStorage --> NodeGroup
    RenderElementStorage --> Background
    RenderElementStorage --> Content
    
    subgraph "Rendering Process"
        DualTravel["dualTravel() Function"]
        RenderNode["renderNode() Function"]
    end
    
    NodeGroup --> DualTravel
    Background --> RenderNode
    Content --> RenderNode
```

**Element Types:**
- **nodeGroup**: Container elements (`graphic.Group`) for positioning and structural transformation [src/chart/treemap/TreemapView.ts:95-98]().
- **background**: Border and title rectangles for parent nodes carrying upper labels [src/chart/treemap/TreemapView.ts:96]().
- **content**: Fill rectangles representing leaf nodes or content areas [src/chart/treemap/TreemapView.ts:97]().

Sources: [src/chart/treemap/TreemapView.ts:94-115](), [src/chart/treemap/TreemapView.ts:148-168]()

## Roaming and Interaction System

The treemap integrates `RoamController` to handle pan and zoom gestures with specialized constraints and event hooks [src/chart/treemap/TreemapView.ts:33]().

**Interaction Architecture**
```mermaid
graph TD
    RoamController["RoamController<br/>src/component/helper/RoamController.ts"]
    OnPan["_onPan()<br/>src/chart/treemap/TreemapView.ts"]
    OnZoom["_onZoom()<br/>src/chart/treemap/TreemapView.ts"]
    
    RoamController --> OnPan
    RoamController --> OnZoom
```

**Key Interaction Methods:**
- `_onPan()`: Manages drag translations with threshold verification (`DRAG_THRESHOLD`) [src/chart/treemap/TreemapView.ts:65]().
- `_onZoom()`: Handles scaling operations and updates matrix transformations.
- Hit testing (`_initEvents()`) determines node clicks and coordinates drill-down / roll-up actions [src/chart/treemap/TreemapView.ts:481-624]().

Sources: [src/chart/treemap/TreemapView.ts:33](), [src/chart/treemap/TreemapView.ts:481-624]()

## Animation and Transition System

Animations for drill-down and roll-up transitions coordinate multiple graphic elements using `animation.createWrap()` [src/util/animation.ts:120-122](). When a user clicks a node to change the view root, old and new element states are diffed and transitioned using configurable easing and duration properties.

Sources: [src/util/animation.ts:120-122](), [src/chart/treemap/TreemapView.ts:36-36]()

## Tooltip Integration

Treemap tooltips supply hierarchical context for elements. The model exposes `formatTooltip` to construct rich text or HTML markup reflecting the tree path information (`treePathInfo`) from the root down to the targeted node [src/chart/treemap/TreemapSeries.ts:457-488]().

Sources: [src/chart/treemap/TreemapSeries.ts:457-488]()

---

# Page: Custom Charts

# Custom Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jshintrc-dist](.jshintrc-dist)
- [extension-src/bmap/README.md](extension-src/bmap/README.md)
- [src/animation/customGraphicKeyframeAnimation.ts](src/animation/customGraphicKeyframeAnimation.ts)
- [src/animation/customGraphicTransition.ts](src/animation/customGraphicTransition.ts)
- [src/chart/boxplot.ts](src/chart/boxplot.ts)
- [src/chart/custom.ts](src/chart/custom.ts)
- [src/chart/custom/CustomSeries.ts](src/chart/custom/CustomSeries.ts)
- [src/chart/custom/CustomView.ts](src/chart/custom/CustomView.ts)
- [src/component/graphic/GraphicModel.ts](src/component/graphic/GraphicModel.ts)
- [src/component/graphic/GraphicView.ts](src/component/graphic/GraphicView.ts)
- [src/data/DataDiffer.ts](src/data/DataDiffer.ts)
- [test/bar-t.html](test/bar-t.html)
- [test/check-build.html](test/check-build.html)
- [test/custom-children-remove.html](test/custom-children-remove.html)
- [test/custom-register.html](test/custom-register.html)
- [test/custom-shape-morphing2.html](test/custom-shape-morphing2.html)
- [test/custom-shape-morphing3.html](test/custom-shape-morphing3.html)
- [test/custom-transition.html](test/custom-transition.html)
- [test/custom-transition2.html](test/custom-transition2.html)
- [test/custom.html](test/custom.html)
- [test/data-transform-ecStat.html](test/data-transform-ecStat.html)
- [test/dataZoom-axes.html](test/dataZoom-axes.html)
- [test/dataZoom-axis-type.html](test/dataZoom-axis-type.html)
- [test/encode.html](test/encode.html)
- [test/getOption.html](test/getOption.html)
- [test/graphic-animation-wave.html](test/graphic-animation-wave.html)
- [test/graphic-animation.html](test/graphic-animation.html)
- [test/graphic-transition.html](test/graphic-transition.html)
- [test/graphicOption.html](test/graphicOption.html)
- [test/graphicRemove.html](test/graphicRemove.html)
- [test/lib/ecStat-1.1.1.min.js](test/lib/ecStat-1.1.1.min.js)
- [test/lines-ny-appendData.html](test/lines-ny-appendData.html)
- [test/runTest/actions/custom.json](test/runTest/actions/custom.json)

</details>



Custom Charts provide a flexible mechanism for creating user-defined chart types in Apache ECharts. This system allows developers to implement completely custom visualizations by defining a `renderItem` function that returns graphic elements. The custom chart architecture provides full control over data-driven rendering while leveraging ECharts' coordinate systems, animation framework, and interaction capabilities.

For information about built-in chart types like line, bar, and pie charts, see [Line and Bar Charts](#4.1) and [Pie and Sunburst Charts](#4.2). For lower-level graphic primitives used in the rendering system, see [Graphic Utilities](#5.1).

## Architecture Overview

The Custom Charts system consists of three main components that work together to transform data into custom visual elements:

```mermaid
graph TD
    CustomSeriesModel["CustomSeriesModel<br/>Data & Configuration Management"]
    CustomChartView["CustomChartView<br/>Rendering Controller"]
    RenderItemFunction["renderItem Function<br/>User-Defined Logic"]
    
    CustomSeriesModel --> CustomChartView
    CustomChartView --> RenderItemFunction
    RenderItemFunction --> GraphicElements["Custom Graphic Elements<br/>path, image, text, group"]
    
    CoordSys["Coordinate Systems<br/>cartesian2d, polar, geo"] --> RenderItemFunction
    AnimationSystem["Animation System<br/>Transitions & Keyframes"] --> GraphicElements
    
    UserData["User Data"] --> CustomSeriesModel
    UserConfig["Series Configuration"] --> CustomSeriesModel
```

**Key Components:**
- `CustomSeriesModel`: Manages series data and configuration options.
- `CustomChartView`: Controls the rendering lifecycle and element management.
- `renderItem`: User-defined function that transforms data into visual elements.
- Custom graphic elements: The actual rendered shapes, images, and text.

Sources: [src/chart/custom/CustomView.ts:202-325](), [src/chart/custom/CustomSeries.ts:413-463]()

## Core Classes and Data Flow

The custom chart system follows a clear data flow from user input to rendered graphics:

```mermaid
graph LR
    subgraph "Data Layer"
        UserData["User Data Array"]
        SeriesData["SeriesData<CustomSeriesModel>"]
    end
    
    subgraph "Model Layer" 
        CustomSeriesModel["CustomSeriesModel"]
        renderItem["renderItem Function"]
    end
    
    subgraph "View Layer"
        CustomChartView["CustomChartView"]
        makeRenderItem["makeRenderItem"]
        createOrUpdateItem["createOrUpdateItem"]
    end
    
    subgraph "Element Layer"
        CustomElements["Custom Elements"]
        ZRenderElements["ZRender Graphics"]
    end
    
    UserData --> SeriesData
    SeriesData --> CustomSeriesModel
    CustomSeriesModel --> CustomChartView
    CustomChartView --> makeRenderItem
    makeRenderItem --> renderItem
    renderItem --> createOrUpdateItem
    createOrUpdateItem --> CustomElements
    CustomElements --> ZRenderElements
```

The `CustomChartView.render()` method orchestrates the entire rendering process by calling `makeRenderItem()` to create a render function, then using `data.diff()` to efficiently update only changed elements.

Sources: [src/chart/custom/CustomView.ts:210-264](), [src/chart/custom/CustomView.ts:622-748]()

## Universal Transition and Morphing

ECharts introduced Universal Transitions, allowing custom series to animate between different chart types or data groups through shape morphing.

```mermaid
graph TD
    UniversalTransition["universalTransition.ts<br/>applyMorphAnimation()"]
    MorphHelper["morphTransitionHelper.ts<br/>prepareMorphBatches()"]
    ZRenderMorph["zrender/morphPath<br/>morphPath(), separateMorph()"]
    
    UniversalTransition --> MorphHelper
    MorphHelper --> ZRenderMorph
    
    subgraph "Transition Logic"
        OneToMany["One-to-Many<br/>separateMorph()"]
        ManyToOne["Many-to-One<br/>combineMorph()"]
        OneToOne["One-to-One<br/>morphPath()"]
    end
    
    ZRenderMorph --> OneToMany
    ZRenderMorph --> ManyToOne
    ZRenderMorph --> OneToOne
```

### Morphing Configuration
Universal transitions are enabled via the `universalTransition` option in the series. Key properties include:
- `divideShape`: Determines how a shape is split during 1-to-N transitions (`'split'` or `'clone'`).
- `groupId` / `childGroupId`: Used to track data identity across different views for drill-down/up animations.

Sources: [src/animation/universalTransition.ts:20-55](), [src/animation/morphTransitionHelper.ts:110-153](), [src/animation/universalTransition.ts:96-116]()

## RenderItem Function System

The `renderItem` function is the core user-facing API that transforms individual data items into graphic elements:

```mermaid
graph TD
    subgraph "RenderItem API"
        CustomSeriesRenderItemParams["CustomSeriesRenderItemParams<br/>context, dataIndex, coordSys"]
        CustomSeriesRenderItemAPI["CustomSeriesRenderItemAPI<br/>value(), coord(), size(), style()"]
    end
    
    subgraph "User Implementation"
        renderItemFunction["renderItem(params, api)"]
        ElementDefinition["CustomElementOption<br/>type, shape, style"]
    end
    
    subgraph "Element Types"
        PathElement["path: SVG paths"]
        ImageElement["image: Images"] 
        TextElement["text: Text labels"]
        GroupElement["group: Container"]
        CompoundPathElement["compoundPath: Complex shapes"]
    end
    
    CustomSeriesRenderItemParams --> renderItemFunction
    CustomSeriesRenderItemAPI --> renderItemFunction
    renderItemFunction --> ElementDefinition
    ElementDefinition --> PathElement
    ElementDefinition --> ImageElement  
    ElementDefinition --> TextElement
    ElementDefinition --> GroupElement
    ElementDefinition --> CompoundPathElement
```

### Available Element Types

| Element Type | Purpose | Key Properties |
|-------------|---------|----------------|
| `path` | SVG paths and basic shapes | `shape.pathData`, `shape.d` |
| `image` | Images and bitmaps | `style.image` |
| `text` | Text labels | `style` (TextStyleProps) |
| `group` | Container for multiple elements | `children` array |
| `compoundPath` | Complex composite shapes | `shape.paths` array |

Sources: [src/chart/custom/CustomSeries.ts:354-357](), [src/chart/custom/CustomSeries.ts:212-259](), [src/chart/custom/CustomView.ts:328-412]()

## Element Creation and Management

The system creates and manages custom elements through a sophisticated lifecycle:

```mermaid
graph TD
    subgraph "Element Creation Flow"
        createEl["createEl(elOption)"]
        ElementType{"elOption.type"}
        
        PathCreation["graphicUtil.makePath()"]
        ImageCreation["new graphicUtil.Image()"]
        TextCreation["new graphicUtil.Text()"]
        GroupCreation["new graphicUtil.Group()"]
        CompoundPathCreation["new graphicUtil.CompoundPath()"]
        ShapeClass["graphicUtil.getShapeClass()"]
    end
    
    subgraph "Element Updates"
        updateElNormal["updateElNormal()"]
        stopKeyframeAnimation["stopPreviousKeyframeAnimationAndRestore()"]
        applyUpdateTransition["applyUpdateTransition()"]
        applyKeyframeAnimation["applyKeyframeAnimation()"]
    end
    
    createEl --> ElementType
    ElementType -->|"path"| PathCreation
    ElementType -->|"image"| ImageCreation
    ElementType -->|"text"| TextCreation
    ElementType -->|"group"| GroupCreation
    ElementType -->|"compoundPath"| CompoundPathCreation
    ElementType -->|"built-in shapes"| ShapeClass
    
    createEl --> updateElNormal
    updateElNormal --> stopKeyframeAnimation
    updateElNormal --> applyUpdateTransition
    updateElNormal --> applyKeyframeAnimation
```

The `customInnerStore` function provides internal element metadata storage for custom properties like `customPathData`, `customGraphicType`, and animation options.

Sources: [src/chart/custom/CustomView.ts:328-412](), [src/chart/custom/CustomView.ts:472-539](), [src/chart/custom/CustomSeries.ts:88-94]()

## Coordinate System Integration

Custom charts integrate with all ECharts coordinate systems through the `prepareCustoms` registry:

```mermaid
graph LR
    subgraph "Coordinate Systems"
        Cartesian2D["prepareCartesian2d"]
        Geo["prepareGeo"] 
        SingleAxis["prepareSingleAxis"]
        Polar["preparePolar"]
        Calendar["prepareCalendar"]
        Matrix["prepareMatrix"]
    end
    
    subgraph "API Methods"
        coord["coord(data) -> [x, y]"]
        size["size(dataSize) -> [width, height]"]
        layout["layout(data) -> coordinates"]
    end
    
    subgraph "PrepareCustoms Registry"
        prepareCustoms["prepareCustoms<br/>{cartesian2d, geo, single, polar, calendar, matrix}"]
    end
    
    Cartesian2D --> prepareCustoms
    Geo --> prepareCustoms
    SingleAxis --> prepareCustoms
    Polar --> prepareCustoms
    Calendar --> prepareCustoms
    Matrix --> prepareCustoms
    
    prepareCustoms --> coord
    prepareCustoms --> size
    prepareCustoms --> layout
```

Each coordinate system preparation function returns an API object that provides coordinate transformation methods to the `renderItem` function.

Sources: [src/chart/custom/CustomView.ts:171-178](), [src/chart/custom/CustomView.ts:49-54](), [src/chart/custom/CustomView.ts:640-656]()

## Animation and Transitions

The custom chart system supports comprehensive animation capabilities including standard transitions and keyframe animations:

```mermaid
graph TD
    subgraph "Animation Types"
        EnterAnimation["Enter Animation<br/>enterFrom, enterAnimation"]
        UpdateAnimation["Update Animation<br/>transition, updateAnimation"] 
        LeaveAnimation["Leave Animation<br/>leaveTo, leaveAnimation"]
        KeyframeAnimation["Keyframe Animation<br/>keyframes, loop"]
    end
    
    subgraph "Animation System"
        customGraphicTransition["customGraphicTransition.ts<br/>applyUpdateTransition()"]
        customGraphicKeyframeAnimation["customGraphicKeyframeAnimation.ts<br/>applyKeyframeAnimation()"]
        TransitionDuringAPI["TransitionDuringAPI<br/>setShape(), setStyle(), setTransform()"]
    end
    
    subgraph "Element Properties"
        RootProps["Root: x, y, scaleX, scaleY"]
        StyleProps["Style: fill, stroke, opacity"]
        ShapeProps["Shape: cx, cy, r, width, height"]
        ExtraProps["Extra: custom properties"]
    end
    
    EnterAnimation --> customGraphicTransition
    UpdateAnimation --> customGraphicTransition
    LeaveAnimation --> customGraphicTransition
    KeyframeAnimation --> customGraphicKeyframeAnimation
    
    customGraphicTransition --> TransitionDuringAPI
    customGraphicKeyframeAnimation --> TransitionDuringAPI
    
    TransitionDuringAPI --> RootProps
    TransitionDuringAPI --> StyleProps
    TransitionDuringAPI --> ShapeProps  
    TransitionDuringAPI --> ExtraProps
```

### Keyframe Animation
Custom elements can define `keyframeAnimation`, which allows for complex, multi-stage animations. The `applyKeyframeAnimation` function handles sorting keyframes by percent and applying them to the ZRender element.

Sources: [src/animation/customGraphicTransition.ts:55-64](), [src/animation/customGraphicKeyframeAnimation.ts:42-46](), [src/animation/customGraphicKeyframeAnimation.ts:59-102](), [src/chart/custom/CustomView.ts:97-104]()

## Graphic Component

While `custom` series are data-driven, the `graphic` component allows for manual placement of graphic elements. It shares much of the same underlying logic as custom charts for element creation and animation.

```mermaid
graph TD
    GraphicModel["GraphicModel.ts<br/>Element Options"]
    GraphicView["GraphicView.ts<br/>_updateElements()"]
    TransitionHelper["customGraphicTransition.ts"]
    KeyframeHelper["customGraphicKeyframeAnimation.ts"]
    
    GraphicModel --> GraphicView
    GraphicView --> TransitionHelper
    GraphicView --> KeyframeHelper
```

Sources: [src/component/graphic/GraphicModel.ts:46-113](), [src/component/graphic/GraphicView.ts:111-170](), [src/component/graphic/GraphicView.ts:41-51]()

## Render Item API Methods

The `CustomSeriesRenderItemAPI` provides essential methods for accessing data and coordinate transformations:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `value(dim, dataIndex?)` | Get raw data value | `ParsedValue` |
| `coord(data, opt?)` | Transform data to pixel coordinates | `number[]` |
| `size(dataSize, dataItem?)` | Calculate size in coordinate system | `number \| number[]` |
| `style(userProps?, dataIndex?)` | Get computed style (deprecated) | `ZRStyleProps` |
| `visual(visualType, dataIndex?)` | Get visual mapping values | Various types |
| `barLayout(opt)` | Calculate bar layout positions | `BarGridLayoutResult` |

Sources: [src/chart/custom/CustomSeries.ts:272-301](), [src/chart/custom/CustomView.ts:755-943]()

## Integration with Chart Lifecycle

Custom charts integrate seamlessly with ECharts' standard chart lifecycle:

```mermaid
stateDiagram-v2
    [*] --> SeriesCreation
    SeriesCreation --> DataProcessing: CustomSeriesModel.getInitialData()
    DataProcessing --> ViewRender: CustomChartView.render()
    ViewRender --> ElementCreation: createOrUpdateItem()
    ElementCreation --> UserRenderItem: renderItem(params, api)
    UserRenderItem --> ElementUpdates: Custom elements returned
    ElementUpdates --> IncrementalRender: For large datasets
    IncrementalRender --> ViewRender: Data changes
    ViewRender --> [*]: Chart disposed
    
    ElementUpdates --> AnimationApply: Transitions enabled
    AnimationApply --> ElementUpdates: Animation complete
```

The system handles incremental rendering for performance with large datasets through `incrementalPrepareRender()` and `incrementalRender()` methods.

Sources: [src/chart/custom/CustomView.ts:266-301](), [src/chart/custom/CustomSeries.ts:452-454]()

---

# Page: Sankey, Chord, and Flow Charts

# Sankey, Chord, and Flow Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [src/chart/chord/ChordEdge.ts](src/chart/chord/ChordEdge.ts)
- [src/chart/chord/ChordPiece.ts](src/chart/chord/ChordPiece.ts)
- [src/chart/chord/ChordSeries.ts](src/chart/chord/ChordSeries.ts)
- [src/chart/chord/ChordView.ts](src/chart/chord/ChordView.ts)
- [src/chart/chord/chordLayout.ts](src/chart/chord/chordLayout.ts)
- [src/chart/chord/install.ts](src/chart/chord/install.ts)
- [src/chart/custom/customSeriesRegister.ts](src/chart/custom/customSeriesRegister.ts)
- [src/chart/graph/GraphSeries.ts](src/chart/graph/GraphSeries.ts)
- [src/chart/graph/GraphView.ts](src/chart/graph/GraphView.ts)
- [src/chart/graph/circularLayoutHelper.ts](src/chart/graph/circularLayoutHelper.ts)
- [src/chart/radar/RadarSeries.ts](src/chart/radar/RadarSeries.ts)
- [src/chart/sankey/SankeySeries.ts](src/chart/sankey/SankeySeries.ts)
- [src/chart/sankey/SankeyView.ts](src/chart/sankey/SankeyView.ts)
- [src/chart/themeRiver/ThemeRiverSeries.ts](src/chart/themeRiver/ThemeRiverSeries.ts)
- [src/chart/tree/TreeSeries.ts](src/chart/tree/TreeSeries.ts)
- [src/chart/tree/TreeView.ts](src/chart/tree/TreeView.ts)
- [src/component/helper/roamHelper.ts](src/component/helper/roamHelper.ts)
- [src/export/charts.ts](src/export/charts.ts)
- [test/chord.html](test/chord.html)
- [test/dataZoom-scatter-hv.html](test/dataZoom-scatter-hv.html)
- [test/graph-circular.html](test/graph-circular.html)
- [test/graph-thumbnail.html](test/graph-thumbnail.html)
- [test/pie.html](test/pie.html)
- [test/runTest/actions/pie.json](test/runTest/actions/pie.json)
- [test/sankey-labelValue.html](test/sankey-labelValue.html)
- [test/sankey-node-sorting.html](test/sankey-node-sorting.html)
- [test/sankey.html](test/sankey.html)

</details>



This page documents the implementation of flow-oriented visualizations in Apache ECharts, specifically Sankey diagrams (`SankeySeriesModel`, `SankeyView`), Chord diagrams (`ChordSeriesModel`, `ChordView`, `chordLayout`), and ThemeRiver charts (`ThemeRiverSeriesModel`). These visualizations focus on the relationships and transitions between entities (nodes) via weighted links (edges) or temporal flows.

## Sankey Diagrams

Sankey diagrams visualize flows between nodes where the width of the flow is proportional to the quantity. The implementation relies on a directed acyclic graph (DAG) structure and iterative layout algorithms to minimize edge crossings.

### Layout and Node Alignment
The Sankey layout is managed by layout helper logic associated with `SankeySeriesModel`. It calculates node positions based on the `nodeAlign` property (`'justify'`, `'left'`, or `'right'`) [src/chart/sankey/SankeySeries.ts:146-146]().

The layout process involves:
1.  **Iterative Positioning**: The system performs multiple iterations (defined by `layoutIterations`) to optimize node placement and reduce overlapping flows [src/chart/sankey/SankeySeries.ts:138-139]().
2.  **Depth Calculation**: Nodes are assigned to columns (depths) based on their connectivity and explicit depth configurations [src/chart/sankey/SankeySeries.ts:81-83]().
3.  **Collision Resolution**: Within each column, nodes are sorted (optionally via `sort: 'desc'`) to maintain order and resolve overlaps [src/chart/sankey/SankeySeries.ts:143-144]().

### Path Rendering
Sankey flows are rendered using `SankeyPath`, a specialized graphic element that extends `graphic.Path`.

| Class / Entity | Purpose | Key Property / Method |
| :--- | :--- | :--- |
| `SankeyPath` | Custom shape for flow ribbons | `buildPath` uses `bezierCurveTo` [src/chart/sankey/SankeyView.ts:62-98]() |
| `SankeyPathShape` | Data structure for curve coordinates | `x1, y1, x2, y2, cpx1, cpy1, cpx2, cpy2` [src/chart/sankey/SankeyView.ts:41-56]() |

The `SankeyPath::buildPath` method constructs Bezier curves to form a ribbon-like shape with a specific `extent` (thickness) [src/chart/sankey/SankeyView.ts:73-98]().

### Sankey Logic Flow
The following diagram illustrates the flow from data processing to rendering.

**Sankey Data to Graphics Pipeline**
```mermaid
graph TD
    A["SankeySeriesModel::getInitialData"] -- "createGraphFromNodeEdge" --> B["Graph Data Structure"]
    B -- "layoutIterations" --> C["Node/Edge Layout (x, y, dx, dy)"]
    C -- "SankeyView::render" --> D["SankeyPath (Graphic Element)"]
    D -- "buildPath" --> E["Canvas Rendering (Bezier Curves)"]
    
    subgraph "Code Entity Space"
        B["Graph (src/data/Graph.ts)"]
        A["SankeySeriesModel (src/chart/sankey/SankeySeries.ts)"]
        D["SankeyPath (src/chart/sankey/SankeyView.ts)"]
    end
```
Sources: [src/chart/sankey/SankeySeries.ts:175-197](), [src/chart/sankey/SankeyView.ts:62-184]()

## Chord Diagrams

Chord diagrams represent inter-relationships between entities in a circular layout. Data is represented as a series of nodes arranged in a circle, with arcs (chords) connecting them.

### Chord Layout Algorithm
The layout is handled in `chordLayout.ts` via `chordLayout` [src/chart/chord/chordLayout.ts:39-163]() and registered as an overall stage handler `chordCircularLayoutStageHandler` [src/chart/chord/chordLayout.ts:31-31](). It calculates the angular span for each node and the starting/ending angles for each edge.

1.  **Circle Geometry**: Uses `getCircleLayout` to determine center `(cx, cy)` and radii `(r, r0)` [src/chart/chord/chordLayout.ts:49-52]().
2.  **Angle Normalization**: Adjusts `startAngle` and `endAngle` based on whether the layout is `clockwise` using `normalizeArcAngles` [src/chart/chord/chordLayout.ts:20-20], [src/chart/chord/chordLayout.ts:55-64]().
3.  **MinAngle & PadAngle**: Ensures small values are visible by enforcing a `minAngle` and adds spacing between nodes via `padAngle` [src/chart/chord/chordLayout.ts:54-55]().
4.  **Angle Deficit Management**: If the sum of `minAngle` and `padAngle` exceeds the available angular span, the system scales them down proportionally [src/chart/chord/chordLayout.ts:104-111]().

### Graphics Components
Chord diagrams use two primary graphic entities managed by `ChordView`:
*   `ChordPiece`: Represents the outer sector (the node) [src/chart/chord/ChordView.ts:26-26]().
*   `ChordEdge`: Represents the inner ribbon (the link) connecting two sectors [src/chart/chord/ChordView.ts:27-27]().

**Chord Layout Coordination**
```mermaid
graph TD
    A["ChordSeriesModel (src/chart/chord/ChordSeries.ts)"] -- "getData / getEdgeData" --> B["chordLayout (src/chart/chord/chordLayout.ts)"]
    B -- "setItemLayout" --> C["ChordView::render (src/chart/chord/ChordView.ts)"]
    C -- "instantiates" --> D["ChordPiece (src/chart/chord/ChordPiece.ts)"]
    C -- "renderEdges" --> E["ChordEdge (src/chart/chord/ChordEdge.ts)"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
    end
```
Sources: [src/chart/chord/chordLayout.ts:31-42](), [src/chart/chord/ChordSeries.ts:177-204](), [src/chart/chord/ChordView.ts:44-145]()

## ThemeRiver Charts

ThemeRiver is a specialized flow graph that visualizes changes over time across multiple categories. Categories are stacked around a central horizontal axis.

### Implementation Details
*   **Model**: `ThemeRiverSeriesModel` manages the temporal data, series initialization, and category mapping [src/chart/themeRiver/ThemeRiverSeries.ts]().
*   **Layout**: The layout calculates the "baseline" of the river to keep it centered, differing from standard stacked area charts that use a zero baseline.
*   **Coordinate System**: Typically operates within a Cartesian coordinate system but requires custom series stacking logic to handle the symmetrical distribution.

Sources: [src/chart/themeRiver/ThemeRiverSeries.ts]()

## Common Features

### Roam and Interaction
Both Sankey and Chord diagrams support roaming (pan and zoom). This is implemented via `RoamController` [src/chart/sankey/SankeyView.ts:123-123](). The `updateRoamControllerSimply` utility updates the view transformation matrix when the user interacts with the chart [src/chart/sankey/SankeyView.ts:147-153]().

### Adjacency Highlighting
Interactive focus on related nodes and edges is a core feature:
*   **Focus Adjacency**: When a node is hovered, ECharts can blur unrelated elements and highlight connected edges using `focusNodeAdjacency` [src/chart/sankey/SankeySeries.ts:135-135]().
*   **Trajectory Emphasis**: Sankey diagrams support a `trajectory` focus mode in `emphasis.focus`, which highlights the entire path through the graph rather than just immediate neighbors [src/chart/sankey/SankeySeries.ts:68-71]().

### Configuration Summary

| Feature | Sankey | Chord |
| :--- | :--- | :--- |
| **Orientation** | `horizontal` or `vertical` [src/chart/sankey/SankeySeries.ts:117-117]() | Circular |
| **Layout Iterations** | Configurable via `layoutIterations` [src/chart/sankey/SankeySeries.ts:138-139]() | N/A |
| **Edge Curvature** | Configurable via `lineStyle.curveness` [src/chart/sankey/SankeyView.ts:163-164]() | Configurable via `lineStyle.curveness` [src/chart/chord/ChordSeries.ts:96-98]() |
| **Draggable** | Supported for nodes via `draggable` [src/chart/sankey/SankeySeries.ts:130-130]() | N/A |

Sources: [src/chart/sankey/SankeySeries.ts:101-158](), [src/chart/sankey/SankeyView.ts:122-164](), [src/chart/chord/ChordSeries.ts:117-150]()

---

# Page: Statistical and Specialized Charts

# Statistical and Specialized Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension-src/dataTool/prepareBoxplotData.ts](extension-src/dataTool/prepareBoxplotData.ts)
- [src/chart/bar/BarSeries.ts](src/chart/bar/BarSeries.ts)
- [src/chart/boxplot/BoxplotSeries.ts](src/chart/boxplot/BoxplotSeries.ts)
- [src/chart/boxplot/BoxplotView.ts](src/chart/boxplot/BoxplotView.ts)
- [src/chart/boxplot/boxplotLayout.ts](src/chart/boxplot/boxplotLayout.ts)
- [src/chart/boxplot/boxplotTransform.ts](src/chart/boxplot/boxplotTransform.ts)
- [src/chart/boxplot/prepareBoxplotData.ts](src/chart/boxplot/prepareBoxplotData.ts)
- [src/chart/candlestick/CandlestickSeries.ts](src/chart/candlestick/CandlestickSeries.ts)
- [src/chart/candlestick/CandlestickView.ts](src/chart/candlestick/CandlestickView.ts)
- [src/chart/candlestick/candlestickLayout.ts](src/chart/candlestick/candlestickLayout.ts)
- [src/chart/candlestick/candlestickVisual.ts](src/chart/candlestick/candlestickVisual.ts)
- [src/chart/funnel/FunnelSeries.ts](src/chart/funnel/FunnelSeries.ts)
- [src/chart/gauge/GaugeSeries.ts](src/chart/gauge/GaugeSeries.ts)
- [src/chart/gauge/GaugeView.ts](src/chart/gauge/GaugeView.ts)
- [src/chart/heatmap/HeatmapSeries.ts](src/chart/heatmap/HeatmapSeries.ts)
- [src/chart/helper/EffectLine.ts](src/chart/helper/EffectLine.ts)
- [src/chart/helper/EffectPolyline.ts](src/chart/helper/EffectPolyline.ts)
- [src/chart/helper/axisSnippets.ts](src/chart/helper/axisSnippets.ts)
- [src/chart/helper/whiskerBoxCommon.ts](src/chart/helper/whiskerBoxCommon.ts)
- [src/chart/parallel/ParallelView.ts](src/chart/parallel/ParallelView.ts)
- [src/chart/themeRiver/ThemeRiverView.ts](src/chart/themeRiver/ThemeRiverView.ts)
- [src/component/brush/BrushView.ts](src/component/brush/BrushView.ts)
- [src/component/brush/visualEncoding.ts](src/component/brush/visualEncoding.ts)
- [src/coord/axisBand.ts](src/coord/axisBand.ts)
- [src/coord/axisModelCreator.ts](src/coord/axisModelCreator.ts)
- [src/coord/axisStatistics.ts](src/coord/axisStatistics.ts)
- [src/coord/axisStatisticsMetricsImpl.ts](src/coord/axisStatisticsMetricsImpl.ts)
- [src/coord/parallel/AxisModel.ts](src/coord/parallel/AxisModel.ts)
- [src/coord/polar/AxisModel.ts](src/coord/polar/AxisModel.ts)
- [src/label/sectorLabel.ts](src/label/sectorLabel.ts)
- [src/layout/barCommon.ts](src/layout/barCommon.ts)
- [test/appendData.html](test/appendData.html)
- [test/bar-polar-label.html](test/bar-polar-label.html)
- [test/bmap.html](test/bmap.html)
- [test/boxplot-multi.html](test/boxplot-multi.html)
- [test/boxplot.html](test/boxplot.html)
- [test/candlestick-horizontal.html](test/candlestick-horizontal.html)
- [test/candlestick.html](test/candlestick.html)
- [test/custom-bmap-grid.html](test/custom-bmap-grid.html)
- [test/custom-bmap-polygon.html](test/custom-bmap-polygon.html)
- [test/custom-large.html](test/custom-large.html)
- [test/data/hangzhou-tracks.json](test/data/hangzhou-tracks.json)
- [test/data/option-view2.json](test/data/option-view2.json)
- [test/data/symbols.js](test/data/symbols.js)
- [test/dataZoom-scatter-category.html](test/dataZoom-scatter-category.html)
- [test/finished.html](test/finished.html)
- [test/gauge-case.html](test/gauge-case.html)
- [test/gauge-distance.html](test/gauge-distance.html)
- [test/gauge-group-title-detail.html](test/gauge-group-title-detail.html)
- [test/gauge-pointer.html](test/gauge-pointer.html)
- [test/gauge-simple.html](test/gauge-simple.html)
- [test/gauge.html](test/gauge.html)
- [test/graph-grid.html](test/graph-grid.html)
- [test/heatmap.html](test/heatmap.html)
- [test/lines-bus.html](test/lines-bus.html)
- [test/lines-remove.html](test/lines-remove.html)
- [test/lines-symbol.html](test/lines-symbol.html)
- [test/lines-track.html](test/lines-track.html)
- [test/map-grid.html](test/map-grid.html)
- [test/map-parallel.html](test/map-parallel.html)
- [test/marker-dataset-encode.html](test/marker-dataset-encode.html)
- [test/parallel-aqi.html](test/parallel-aqi.html)
- [test/parallel-nutrients.html](test/parallel-nutrients.html)
- [test/pictorial-repeat.html](test/pictorial-repeat.html)
- [test/pictorial-single.html](test/pictorial-single.html)
- [test/radar.html](test/radar.html)
- [test/runTest/actions/bar2.json](test/runTest/actions/bar2.json)
- [test/runTest/actions/candlestick.json](test/runTest/actions/candlestick.json)
- [test/runTest/actions/custom-bmap-grid.json](test/runTest/actions/custom-bmap-grid.json)
- [test/runTest/actions/custom-large.json](test/runTest/actions/custom-large.json)
- [test/runTest/actions/dataZoom-axes.json](test/runTest/actions/dataZoom-axes.json)
- [test/runTest/actions/drag-out.json](test/runTest/actions/drag-out.json)
- [test/runTest/actions/gauge-distance.json](test/runTest/actions/gauge-distance.json)
- [test/runTest/actions/gauge-group-title-detail.json](test/runTest/actions/gauge-group-title-detail.json)
- [test/runTest/actions/gauge-pointer.json](test/runTest/actions/gauge-pointer.json)
- [test/runTest/actions/gauge-progress.json](test/runTest/actions/gauge-progress.json)
- [test/runTest/actions/gauge.json](test/runTest/actions/gauge.json)
- [test/runTest/actions/heatmap.json](test/runTest/actions/heatmap.json)
- [test/runTest/actions/lines-bus.json](test/runTest/actions/lines-bus.json)
- [test/runTest/actions/radar.json](test/runTest/actions/radar.json)
- [test/runTest/actions/stackBar-dataZoom.json](test/runTest/actions/stackBar-dataZoom.json)
- [test/runTest/marks/radar.json](test/runTest/marks/radar.json)
- [test/scatter-stream-not-large.html](test/scatter-stream-not-large.html)
- [test/theme.html](test/theme.html)
- [test/tooltip-link.html](test/tooltip-link.html)
- [test/treemap-option.html](test/treemap-option.html)
- [test/treemap-option2.html](test/treemap-option2.html)
- [test/visualMap-layout.html](test/visualMap-layout.html)

</details>



This page documents the implementation of statistical chart types (Candlestick, Boxplot) and specialized series (Heatmap, Parallel Coordinates, Radar, Gauge, Pictorial Bar, Effect Scatter, Lines Series, and Calendar Heatmap) in Apache ECharts.

Sources: `[src/chart/candlestick/CandlestickSeries.ts:1-170]()`, `[src/chart/gauge/GaugeSeries.ts:1-252](), [src/chart/helper/whiskerBoxCommon.ts:1-166]()`

---

## Statistical Charts: Candlestick and Boxplot

Both Candlestick and Boxplot charts share a common data processing logic via the `WhiskerBoxCommonMixin`. They typically represent a distribution or range of values (e.g., OHLC in finance or quartiles in statistics).

### WhiskerBox Common Logic
The `WhiskerBoxCommonMixin` provides shared functionality for initializing data and determining layout orientation (horizontal vs. vertical) based on the axis types.

*   **Layout Determination**: If the X-axis is `category`, the layout is set to `horizontal`. If the Y-axis is `category`, it is `vertical` `[src/chart/helper/whiskerBoxCommon.ts:90-99]()`.
*   **Data Transformation**: It automatically handles the addition of ordinal data if not explicitly encoded `[src/chart/helper/whiskerBoxCommon.ts:119-140]()`.
*   **Dimensions**: It defines default value dimensions (e.g., `open`, `close`, `lowest`, `highest` for candlesticks) `[src/chart/candlestick/CandlestickSeries.ts:96-104]()`.

### Candlestick Implementation
Candlestick charts visualize stock price movements.

*   **Model**: `CandlestickSeriesModel` extends `WhiskerBoxCommonMixin` `[src/chart/candlestick/CandlestickSeries.ts:165-168]()`.
*   **Rendering**: `CandlestickView` supports both "Normal" and "Large" rendering modes. Large mode is triggered when the data count exceeds `largeThreshold` (default 600) to optimize performance `[src/chart/candlestick/CandlestickSeries.ts:140-141]()`.
*   **Visuals**: Colors are determined by the relationship between `open` and `close` values (e.g., `color` for rising/positive and `color0` for falling/negative) `[src/chart/candlestick/CandlestickSeries.ts:119-128]()`.

### Boxplot Implementation
Boxplot charts visualize statistical distributions.

*   **Model**: `BoxplotSeriesModel` uses the same whisker-box mixin to handle quartile data (min, Q1, median, Q3, max) `[src/chart/boxplot/BoxplotSeries.ts:1-24]()`.
*   **Layout**: `boxplotLayout.ts` calculates the specific screen coordinates for the five-number summary points `[src/chart/boxplot/BoxplotView.ts:1-45]()`.

Sources: `[src/chart/candlestick/CandlestickSeries.ts:86-170](), [src/chart/helper/whiskerBoxCommon.ts:50-166]()`

---

## Gauge and Radar Charts

These charts use circular or polar coordinate systems but implement custom rendering logic for needles and webs.

### Gauge Chart
The Gauge chart represents a single value on a radial scale, resembling a speedometer.

*   **View Logic**: `GaugeView` renders the axis line, ticks, labels, and the pointer `[src/chart/gauge/GaugeView.ts:86-194]()`.
*   **Pointer Path**: Uses a custom `PointerPath` to draw the needle `[src/chart/gauge/GaugeView.ts:20-20]()`.
*   **Value Animation**: Supports animating the label value as the gauge needle moves `[src/chart/gauge/GaugeView.ts:23-23]()`.

### Radar Chart
Radar charts (spider charts) compare multiple quantitative variables across multiple indicators.

*   **Data Handling**: Each data item in a Radar chart is a polyline/polygon that spans multiple dimensions defined by radar indicator configuration `[test/radar.html:62-70]()`.
*   **Symbol Rendering**: Symbols are created for each dimension vertex using radar view rendering pipelines `[test/radar.html:120-124]()`.

Sources: `[src/chart/gauge/GaugeView.ts:20-194](), [src/chart/gauge/GaugeSeries.ts:191-252](), [test/radar.html:54-124]()`

---

## Specialized Visualizations and Series

### Heatmap
Heatmaps represent matrix or coordinate-based density and magnitude using color gradients.
*   **Model**: `HeatmapSeriesModel` handles data binding for grid, geo, or calendar coordinate systems `[src/chart/heatmap/HeatmapSeries.ts:1-30]()`.

### Parallel Coordinates
Parallel coordinates enable the comparison of multivariate data across multiple parallel axes.
*   **View**: `ParallelView` manages line rendering across parallel axes `[src/chart/parallel/ParallelView.ts:1-40]()`.
*   **Axis Selection**: Supports axis brushing and filtering via `axisAreaSelected` events `[test/parallel-aqi.html:134-192]()`.

### Pictorial Bar
A variation of the bar chart that uses images or vector shapes instead of standard rectangles.
*   **Symbol Repeat**: Supports repeating symbols to represent values `[test/pictorial-repeat.html:1-30]()`.
*   **Clipping**: Can clip a single large image based on the data value to create a filling effect `[test/pictorial-single.html:1-30]()`.

### Effect Scatter & Lines Series
*   **Effect Scatter**: Extends standard scatter plots with animated visual effects (e.g., ripple effects) using `EffectSymbol` `[src/chart/helper/EffectSymbol.ts:1-30]()`.
*   **Lines Series**: Used for drawing directed or undirected lines, routes, or flows with support for line animations and `EffectLine` `[src/chart/helper/EffectLine.ts:1-30]()`.

### Calendar Heatmap
Visualizes temporal data density using a calendar grid layout.
*   **Coordinate System**: Integrates with the calendar coordinate system to map date strings to cell coordinates.

Sources: `[src/chart/heatmap/HeatmapSeries.ts:1-30](), [src/chart/parallel/ParallelView.ts:1-40](), [src/chart/helper/EffectLine.ts:1-30](), [test/parallel-aqi.html:134-192]()`

---

## Technical Architecture Diagrams

### Statistical Data Flow
The following diagram illustrates how raw data is transformed into statistical shapes through the WhiskerBox system, bridging natural language concepts to code entities.

**Title: WhiskerBox Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "StockPrices"
        "StatisticalQuartiles"
    end

    subgraph "CodeEntitySpace"
        A["CandlestickSeriesOption.data"] --> B["WhiskerBoxCommonMixin.getInitialData"]
        B --> C["createSeriesDataSimply"]
        C --> D["CandlestickSeriesModel"]
        D --> E["candlestickLayout"]
        E --> F["CandlestickView"]
        F --> G["NormalBoxPath"]
    end

    "StockPrices" -.-> A
    "StatisticalQuartiles" -.-> A
```
Sources: `[src/chart/helper/whiskerBoxCommon.ts:75-145](), [src/chart/candlestick/CandlestickSeries.ts:88-163](), [src/chart/candlestick/CandlestickView.ts:44-66]()`

### Gauge Rendering Components
This diagram maps the visual parts of a Gauge chart to their corresponding implementation classes and methods, bridging design concepts to code entities.

**Title: Gauge Component Mapping**
```mermaid
graph LR
    subgraph "VisualElements"
        "Needle"
        "BackgroundArc"
        "Ticks"
        "Labels"
    end

    subgraph "CodeEntitySpace"
        "Needle" --> PointerPath["PointerPath.ts"]
        "BackgroundArc" --> Sausage["sausage.ts"]
        "Ticks" --> RenderTicks["GaugeView._renderTicks"]
        "Labels" --> LabelStyle["labelStyle.ts"]
        
        PointerPath --> GV["GaugeView._renderPointer"]
        Sausage --> GV
        RenderTicks --> GV
        LabelStyle --> GV
    end
```
Sources: `[src/chart/gauge/GaugeView.ts:20-35](), [src/chart/gauge/GaugeView.ts:115-187]()`

---

## Summary of Specialized Chart Helpers & Progressive Rendering

| Helper Class | Purpose | Key Files |
| :--- | :--- | :--- |
| `SymbolDraw` | Manages a collection of symbols (scatter, radar vertices) | `[src/chart/helper/SymbolDraw.ts]()` |
| `LineDraw` | Manages a collection of lines (parallel coordinates, edges) | `[src/chart/helper/LineDraw.ts]()` |
| `EffectSymbol` | Adds ripple animations to scatter points | `[src/chart/helper/EffectSymbol.ts]()` |
| `createSymbol` | Factory for generating various symbol shapes | `[src/util/symbol.ts]()` |

### Progressive Rendering
For charts like `candlestick` and `scatter`, ECharts uses progressive rendering to maintain UI responsiveness when handling large datasets. This is controlled by `progressiveThreshold` and `progressive` options in the Series Model `[src/chart/candlestick/CandlestickSeries.ts:140-144]()`.

Sources:
- `[src/chart/gauge/GaugeView.ts:1-194]()`
- `[src/chart/gauge/GaugeSeries.ts:1-252]()`
- `[src/chart/helper/whiskerBoxCommon.ts:1-166]()`
- `[src/chart/candlestick/CandlestickView.ts:1-169]()`
- `[src/chart/candlestick/CandlestickSeries.ts:1-170]()`
- `[src/chart/bar/BarSeries.ts:1-177]()`

---

# Page: Matrix Coordinate System

# Matrix Coordinate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/component/matrix/MatrixView.ts](src/component/matrix/MatrixView.ts)
- [src/coord/matrix/Matrix.ts](src/coord/matrix/Matrix.ts)
- [src/coord/matrix/MatrixBodyCorner.ts](src/coord/matrix/MatrixBodyCorner.ts)
- [src/coord/matrix/MatrixDim.ts](src/coord/matrix/MatrixDim.ts)
- [src/coord/matrix/MatrixModel.ts](src/coord/matrix/MatrixModel.ts)
- [src/coord/matrix/matrixCoordHelper.ts](src/coord/matrix/matrixCoordHelper.ts)
- [test/matrix-label-formatter.html](test/matrix-label-formatter.html)
- [test/matrix.html](test/matrix.html)
- [test/ut/spec/component/matrix/event.test.ts](test/ut/spec/component/matrix/event.test.ts)

</details>



The **Matrix Coordinate System** is a specialized coordinate system designed for grid-based visualizations, such as heatmaps or pivot-table-like displays. Unlike the Cartesian coordinate system which relies on linear axes, the Matrix system is built around hierarchical dimensions and discrete cells, supporting features like cell merging, multi-level headers, and specialized layout computations.

---

## 1. Overview and Architecture

The Matrix coordinate system is managed by core internal classes and helpers that translate structural configuration into layout and view elements:
1. **`MatrixModel`**: Manages configuration options, component settings, and background/border properties [src/coord/matrix/MatrixModel.ts:36-49]().
2. **`Matrix`**: The master coordinate system runtime instance implementing coordinate transformations (`dataToPoint`, `dataToLayout`) and resize/layout logic [src/coord/matrix/Matrix.ts:55-73]().
3. **`MatrixDim`**: Represents individual dimensions (X or Y), building a hierarchical tree of dimension cells and generating layout metrics [src/coord/matrix/MatrixDim.ts:116-143]().

Title: Matrix Coordinate System Architecture and Code Entities
```mermaid
graph TD
    MatrixModel["MatrixModel"] --> MatrixDimensionModel["MatrixDimensionModel"]
    MatrixModel --> MatrixBodyOption["MatrixBodyOption"]
    MatrixModel --> MatrixCornerOption["MatrixCornerOption"]
    
    Matrix["Matrix"] --> MatrixDimX["MatrixDim (x)"]
    Matrix --> MatrixDimY["MatrixDim (y)"]
    Matrix --> MatrixBodyCorner["MatrixBodyCorner"]
    
    MatrixDimensionModel -- "Initializes" --> MatrixDimX
    MatrixDimensionModel -- "Initializes" --> MatrixDimY
    
    MatrixView["MatrixView"] --> Matrix
    HeatmapView["HeatmapView"] -- "uses coordinateSystem: 'matrix'" --> Matrix
```
Sources: [src/coord/matrix/MatrixModel.ts:36-49](), [src/coord/matrix/Matrix.ts:55-105](), [src/coord/matrix/MatrixDim.ts:144-172](), [src/component/matrix/MatrixView.ts:51-54]()

---

## 2. Dimensional Logic and Locators

The Matrix system uses an addressing scheme based on **Locators** and **Ordinal Numbers**.

### MatrixXYLocator
A `MatrixXYLocator` is an integer used to reference cells across dimensions:
- **Non-negative integers**: Point to the "Body" area, starting from `0` at the top-left origin [src/coord/matrix/MatrixModel.ts:73-82]().
- **Negative integers**: Point to the "Header" or "Corner" area (e.g., `-1`, `-2`) [src/coord/matrix/MatrixModel.ts:73-82]().

### Hierarchical Dimensions (`MatrixDim`)
Matrix dimensions can be hierarchical trees defined by nested `children` structures. `MatrixDim` flattens these into leaf cells while preserving tree depth, spans, and ordinal meta mapping [src/coord/matrix/MatrixDim.ts:116-172]().

| Entity | Role | Key Properties |
| :--- | :--- | :--- |
| `MatrixDimensionCell` | Represents a single cell in the header tree. | `id` (locator point), `span` (subtree leaf count), `level`, `ordinal` [src/coord/matrix/MatrixDim.ts:79-97]() |
| `MatrixDimensionLevelInfo` | Describes computed properties of a tree level. | `xy`, `wh` (pixel measurements) [src/coord/matrix/MatrixDim.ts:103-106]() |

Sources: [src/coord/matrix/MatrixDim.ts:44-106](), [src/coord/matrix/MatrixModel.ts:51-107]()

---

## 3. Cell Merging and Layout

Cell merging in the body and corner areas is managed via `MatrixBodyCorner` and processed during the coordinate system's resize and layout cycle [src/coord/matrix/MatrixBodyCorner.ts:76-97](), [src/coord/matrix/Matrix.ts:125-142]().

### Merging and Range Parsing Workflow
1. **Range Parsing**: User-defined `coord` arrays are evaluated via `parseCoordRangeOption` to yield a `MatrixXYLocatorRange` [src/coord/matrix/matrixCoordHelper.ts:92-105]().
2. **Intersection Resolution**: `MatrixBodyCorner` tracks merge definitions and computes bounding boundaries for merged rectangles [src/coord/matrix/MatrixBodyCorner.ts:166-180]().
3. **Layout Computation**: `Matrix._resize` computes absolute pixel layouts (`spanRect`) for all cells and merged areas [src/coord/matrix/Matrix.ts:125-142]().

Title: Matrix Cell Merging Code Mapping
```mermaid
graph TD
    UserCoord["coordOption"] --> ParseHelper["parseCoordRangeOption"]
    ParseHelper --> LocatorRange["MatrixXYLocatorRange"]
    LocatorRange --> BodyCorner["MatrixBodyCorner"]
    BodyCorner --> CellMap["MatrixModelBodyCornerCellMap"]
    CellMap --> MatrixResize["Matrix._resize"]
    MatrixResize --> SpanRect["RectLike_spanRect"]
```
Sources: [src/coord/matrix/MatrixModel.ts:138-142](), [src/coord/matrix/MatrixBodyCorner.ts:76-180](), [src/coord/matrix/Matrix.ts:125-142](), [src/coord/matrix/matrixCoordHelper.ts:92-105]()

---

## 4. Rendering Pipeline (`MatrixView`)

`MatrixView` renders the visual representation of the matrix component, assembling headers, body cells, background layers, and divider lines [src/component/matrix/MatrixView.ts:52-140]().

### Rendering Stages
1. **Dimension Cells**: `renderDimensionCells` iterates through the X and Y `MatrixDim` structures to render header cells with configured label and item styles [src/component/matrix/MatrixView.ts:142-167]().
2. **Body and Corner**: `createBodyAndCorner` draws grid body cells and corner cells, incorporating `spanRect` data for merged elements [src/component/matrix/MatrixView.ts:78-84]().
3. **Background and Borders**: Constructs background rectangles and divider lines using explicit `z2` layering [src/component/matrix/MatrixView.ts:86-138]().

### Z-Order Layering
- `Z2_BACKGROUND`: `0` (overall background) [src/component/matrix/MatrixView.ts:47-48]()
- `Z2_BODY_CORNER_CELL_DEFAULT`: `25` (normal body/corner cells) [src/component/matrix/MatrixView.ts:49]()
- `Z2_DIMENSION_CELL_DEFAULT`: `50` (normal dimension cells) [src/component/matrix/MatrixView.ts:50]()
- `Z2_OUTER_BORDER`: `99` (outer boundary frame) [src/component/matrix/MatrixView.ts:48]()

Sources: [src/component/matrix/MatrixView.ts:46-140]()

---

## 5. Heatmap Integration and Event Processing

The Matrix coordinate system integrates with series types such as `heatmap` and supports interactive event dispatching [test/matrix.html:103-106](), [test/ut/spec/component/matrix/event.test.ts:35-92]().

### Heatmap Binding
Heatmap series specify `coordinateSystem: 'matrix'`. During layout, the series calls `coordSys.dataToLayout` to map categorical coordinates (e.g., `['A1', 'U', 10]`) directly to matrix cell bounding rectangles [test/matrix.html:103-112](), [src/coord/matrix/Matrix.ts:152-164]().

### Event Processing
When `triggerEvent: true` is set on the matrix component, interaction events (like clicks) attach `eventData` containing component metadata, target types (`body`), coordinates, and cell values to rendered graphic elements [test/ut/spec/component/matrix/event.test.ts:35-92]().

Sources: [test/matrix.html:103-116](), [src/coord/matrix/Matrix.ts:152-164](), [test/ut/spec/component/matrix/event.test.ts:35-92]()

---

# Page: Visual Customization

# Visual Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/helper/enableAriaDecalForTree.ts](src/chart/helper/enableAriaDecalForTree.ts)
- [src/chart/sankey/sankeyVisual.ts](src/chart/sankey/sankeyVisual.ts)
- [src/component/aria.ts](src/component/aria.ts)
- [src/component/aria/preprocessor.ts](src/component/aria/preprocessor.ts)
- [src/model/mixin/areaStyle.ts](src/model/mixin/areaStyle.ts)
- [src/model/mixin/itemStyle.ts](src/model/mixin/itemStyle.ts)
- [src/model/mixin/lineStyle.ts](src/model/mixin/lineStyle.ts)
- [src/model/mixin/makeStyleMapper.ts](src/model/mixin/makeStyleMapper.ts)
- [src/model/mixin/palette.ts](src/model/mixin/palette.ts)
- [src/util/decal.ts](src/util/decal.ts)
- [src/visual/aria.ts](src/visual/aria.ts)
- [src/visual/decal.ts](src/visual/decal.ts)
- [src/visual/style.ts](src/visual/style.ts)
- [test/decal.html](test/decal.html)

</details>



This document covers ECharts' visual customization system, focusing on styling, theming, and visual effects. The system provides comprehensive control over colors, fonts, states, animations, and custom visual elements across all chart components.

For component-specific styling, see [Components](#3). For chart-specific visual options, see [Chart Types](#4).

## Visual Styling System

ECharts provides a comprehensive visual styling system that supports colors, gradients, patterns, and complex visual effects. The system is built around flexible type definitions and utility functions that ensure consistent styling across all chart elements. Visual tasks like `seriesStyleTask` and `dataStyleTask` process these styles during the rendering pipeline [src/visual/style.ts:67-171]().

### Color and Visual Types

The core visual types define the foundation for all styling operations in ECharts. 

Title: "Visual Styling and Mapping Architecture"
```mermaid
graph TB
    subgraph "Color and Style Types"
        ColorString["ColorString"]
        ZRColor["ZRColor"]
        LinearGradientObject["LinearGradientObject"]
        RadialGradientObject["RadialGradientObject"]
        PatternObject["PatternObject"]
    end
    
    subgraph "Mapping Utilities"
        ITEM_STYLE_KEY_MAP["ITEM_STYLE_KEY_MAP"]
        LINE_STYLE_KEY_MAP["LINE_STYLE_KEY_MAP"]
        makeStyleMapper["makeStyleMapper()"]
    end
    
    subgraph "Visual Task Handlers"
        seriesStyleTask["seriesStyleTask"]
        dataStyleTask["dataStyleTask"]
    end
    
    ColorString --> ZRColor
    LinearGradientObject --> ZRColor
    RadialGradientObject --> ZRColor
    PatternObject --> ZRColor
    
    ZRColor --> ITEM_STYLE_KEY_MAP
    ZRColor --> LINE_STYLE_KEY_MAP
    
    ITEM_STYLE_KEY_MAP --> makeStyleMapper
    LINE_STYLE_KEY_MAP --> makeStyleMapper
    
    makeStyleMapper --> seriesStyleTask
    makeStyleMapper --> dataStyleTask
```
Sources: [src/util/types.ts:69-86](), [src/visual/style.ts:32-40](), [src/visual/style.ts:67-131](), [src/model/mixin/itemStyle.ts:25-41]()

| Type | Purpose | Examples |
|------|---------|----------|
| `ColorString` | Basic color values | `'#ff0000'`, `'red'`, `'rgba(255,0,0,0.5)'` |
| `LinearGradientObject` | Linear gradients | Directional color transitions |
| `RadialGradientObject` | Radial gradients | Circular color transitions |
| `PatternObject` | Image patterns | Texture fills and backgrounds |

### Visual Properties and Style Mappers

ECharts uses style mappers to translate user options (like `borderColor`) into ZRender-compatible properties (like `stroke`). This logic is encapsulated in `makeStyleMapper` defined in `src/model/mixin/makeStyleMapper.ts` [src/model/mixin/makeStyleMapper.ts:27-53]().

Sources: [src/model/mixin/itemStyle.ts:25-41](), [src/model/mixin/lineStyle.ts:25-37](), [src/visual/style.ts:32-35](), [src/model/mixin/makeStyleMapper.ts:27-53]()

## Graphic Utilities

Low-level primitives for creating and manipulating shapes, paths, symbol factories, and coordinate transformations are handled by graphic utilities wrapping ZRender integration.

For details, see [Graphic Utilities](#5.1).

Sources: [src/util/decal.ts:26](), [src/animation/universalTransition.ts:28]()

## Visual States and Animation

ECharts implements a sophisticated visual states system (`emphasis`, `blur`, `select`) and a universal transition system (`universalTransition`) for complex shape morphing and keyframe animations.

For details, see [Visual States and Animation](#5.2).

### Display States Management

The core states system defines primary display states that trigger visual changes. Styles for these states are often generated automatically via color lifting or opacity adjustments.

| State | Purpose | Trigger |
|-------|---------|---------|
| `normal` | Default appearance | Always active |
| `emphasis` | Hover/highlight state | Mouse hover |
| `blur` | Dimmed appearance | Other elements emphasized |
| `select` | Selection state | Click / API calls |

Sources: [src/model/globalDefault.ts:103-106](), [src/animation/universalTransition.ts:179-191]()

### Universal Transition System

The `universalTransition` system allows for animating between different series types or data levels via ZRender path morphing (`morphPath`).

Sources: [src/animation/universalTransition.ts:20-43](), [src/animation/morphTransitionHelper.ts:110-153]()

## Themes and Internationalization

The theming system manages global defaults, color palettes, accessibility features, and internationalization (i18n).

For details, see [Themes and Internationalization](#5.3).

### ARIA and Decal System

The `ariaVisual` handler applies accessibility labels and decal patterns [src/visual/aria.ts:46-48](). Decals are textures used to distinguish data points without relying solely on color.

Title: "ARIA and Decal Generation Pipeline"
```mermaid
graph TB
    subgraph "Option Source"
        AriaOption["AriaOption"]
        DecalObject["DecalObject"]
    end
    
    subgraph "Visual Handlers"
        ariaVisual["ariaVisual()"]
        decalVisual["decalVisual()"]
        getDecalFromPalette["getDecalFromPalette()"]
    end
    
    subgraph "Pattern Generation"
        createOrUpdatePatternFromDecal["createOrUpdatePatternFromDecal()"]
        decalCache["decalCache (LRU)"]
        brushDecal["brushDecal()"]
    end
    
    AriaOption --> ariaVisual
    ariaVisual --> getDecalFromPalette
    getDecalFromPalette --> createOrUpdatePatternFromDecal
    decalVisual --> createOrUpdatePatternFromDecal
    
    createOrUpdatePatternFromDecal --> decalCache
    createOrUpdatePatternFromDecal --> brushDecal
```
Sources: [src/visual/aria.ts:46-60](), [src/visual/decal.ts:26-51](), [src/util/decal.ts:51-97](), [src/util/decal.ts:146-149]()

---

# Page: Graphic Utilities

# Graphic Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/bar/PictorialBarSeries.ts](src/chart/bar/PictorialBarSeries.ts)
- [src/chart/bar/PictorialBarView.ts](src/chart/bar/PictorialBarView.ts)
- [src/chart/effectScatter/EffectScatterSeries.ts](src/chart/effectScatter/EffectScatterSeries.ts)
- [src/chart/heatmap/HeatmapView.ts](src/chart/heatmap/HeatmapView.ts)
- [src/chart/helper/EffectSymbol.ts](src/chart/helper/EffectSymbol.ts)
- [src/chart/helper/Line.ts](src/chart/helper/Line.ts)
- [src/chart/helper/LineDraw.ts](src/chart/helper/LineDraw.ts)
- [src/chart/helper/Symbol.ts](src/chart/helper/Symbol.ts)
- [src/chart/helper/SymbolDraw.ts](src/chart/helper/SymbolDraw.ts)
- [src/chart/radar/RadarView.ts](src/chart/radar/RadarView.ts)
- [src/chart/treemap/Breadcrumb.ts](src/chart/treemap/Breadcrumb.ts)
- [src/util/layout.ts](src/util/layout.ts)
- [src/util/number.ts](src/util/number.ts)
- [src/view/Chart.ts](src/view/Chart.ts)
- [src/visual/symbol.ts](src/visual/symbol.ts)
- [test/clip.html](test/clip.html)
- [test/matrix3.html](test/matrix3.html)
- [test/runTest/actions/graph-thumbnail.json](test/runTest/actions/graph-thumbnail.json)
- [test/runTest/actions/matrix3.json](test/runTest/actions/matrix3.json)
- [test/ut/spec/scale/interval.test.ts](test/ut/spec/scale/interval.test.ts)
- [test/ut/spec/util/number.test.ts](test/ut/spec/util/number.test.ts)

</details>



This document covers the low-level graphic primitives, shape creation, and element manipulation utilities that form the foundation of ECharts' rendering system. These utilities provide the building blocks for creating visual elements, managing their states, and optimizing their rendering performance via ZRender integration.

## Core Architecture

The graphic utilities system is built around several key components that work together to provide comprehensive graphic element management. It bridges the gap between ECharts' high-level model system and ZRender's low-level scene graph.

### Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Core Graphic System"
        GraphicUtils["src/util/graphic.ts<br/>Main Utilities"]
        Types["src/util/types.ts<br/>Type Definitions"]
        States["src/util/states.ts<br/>State Management"]
    end
    
    subgraph "Shape System"
        ShapeRegistry["Shape Registry<br/>_customShapeMap"]
        BuiltinShapes["Built-in Shapes<br/>Circle, Rect, Line, etc."]
        CustomShapes["Custom Shapes<br/>User-defined"]
    end
    
    subgraph "Element Operations"
        Transform["Transform Operations<br/>getTransform, applyTransform"]
        Geometry["Geometric Operations<br/>clipRectByRect, lineIntersect"]
        SubPixel["Sub-pixel Optimization<br/>subPixelOptimize*"]
        ZOrder["Z-order Management<br/>calcZ2Range, traverseUpdateZ"]
    end
    
    subgraph "ZRender Integration"
        ZRPath["zrender/Path"]
        ZRGroup["zrender/Group"]
        ZRElement["zrender/Element"]
        ZRDisplayable["zrender/Displayable"]
    end
    
    GraphicUtils --> ShapeRegistry
    GraphicUtils --> Transform
    GraphicUtils --> Geometry
    GraphicUtils --> SubPixel
    GraphicUtils --> ZOrder
    
    States --> ZRDisplayable
    Types --> ZRElement
    
    ShapeRegistry --> BuiltinShapes
    ShapeRegistry --> CustomShapes
    
    BuiltinShapes --> ZRPath
    Transform --> ZRElement
    Geometry --> ZRPath
```

**Sources:** [src/util/graphic.ts:20-84](), [src/util/types.ts:107-144](), [src/util/states.ts:21-58]()

---

## Shape Creation and Registration

The graphic utilities provide a comprehensive system for creating and managing shapes, both built-in and user-defined.

### Shape Workflow Diagram

```mermaid
graph LR
    subgraph "Shape Creation Flow"
        PathData["SVG Path Data<br/>or Shape Definition"]
        ExtendShape["extendShape()<br/>Path.extend()"]
        ExtendPath["extendPath()<br/>pathTool.extendFromString()"]
        RegisterShape["registerShape()<br/>_customShapeMap[name]"]
        GetShapeClass["getShapeClass()<br/>Retrieve by name"]
    end
    
    subgraph "Built-in Shapes"
        Circle["Circle"]
        Rect["Rect"] 
        Line["Line"]
        Polygon["Polygon"]
        Sector["Sector"]
        Arc["Arc"]
        BezierCurve["BezierCurve"]
    end
    
    subgraph "Utility Functions"
        MakePath["makePath()<br/>Create from SVG data"]
        MakeImage["makeImage()<br/>Create image element"]
        CreateIcon["createIcon()<br/>Support image:// and path://"]
    end
    
    PathData --> ExtendShape
    PathData --> ExtendPath
    ExtendShape --> RegisterShape
    ExtendPath --> RegisterShape
    RegisterShape --> GetShapeClass
    
    MakePath --> PathData
    CreateIcon --> MakePath
    CreateIcon --> MakeImage
    
    RegisterShape -.-> Circle
    RegisterShape -.-> Rect
    RegisterShape -.-> Line
    RegisterShape -.-> Polygon
    RegisterShape -.-> Sector
    RegisterShape -.-> Arc
    RegisterShape -.-> BezierCurve
```

**Key Functions:**

| Function | Purpose | Implementation Detail |
|----------|---------|----------|
| `extendShape` | Create new shape class from definition | Calls `Path.extend` [src/util/graphic.ts:103-105]() |
| `extendPath` | Create shape class from SVG path data | Calls `pathTool.extendFromString` [src/util/graphic.ts:114-116]() |
| `registerShape` | Register shape class by name | Stores in `_customShapeMap` [src/util/graphic.ts:129-131]() |
| `getShapeClass` | Retrieve registered shape class | Returns from `_customShapeMap` [src/util/graphic.ts:160-164]() |
| `makePath` | Create path instance from SVG data | Uses `pathTool.createFromString` [src/util/graphic.ts:173-187]() |
| `createIcon` | Create icon supporting multiple formats | Handles `image://` and `path://` prefixes [src/util/graphic.ts:473-498]() |

**Sources:** [src/util/graphic.ts:92-187](), [src/util/graphic.ts:473-498]()

---

## Element Transformation and Geometry

The system provides geometric operations for transforming and manipulating graphic elements within various coordinate systems.

### Transform Operations

| Function | Description | Source |
|----------|-------------|--------|
| `getTransform` | Calculate cumulative transform matrix from target to ancestor | [src/util/graphic.ts:314-343]() |
| `applyTransform` | Apply transformation matrix to coordinate point | [src/util/graphic.ts:345-365]() |
| `transformDirection` | Transform directional vectors (left/right/top/bottom) | [src/util/graphic.ts:403-431]() |
| `clipRectByRect` | Calculate intersection of two rectangles | [src/util/graphic.ts:438-456]() |
| `expandOrShrinkRect` | Adjust rectangle by padding/margin values | [src/util/graphic.ts:458-471]() |

**Sources:** [src/util/graphic.ts:314-471]()

---

## Visual States and Element Management

The `ECElement` interface extends ZRender's `Element` to include ECharts-specific state flags like `hoverState`, `selected`, and animation overrides.

### Element State Constants

State management is primarily handled in `src/util/states.ts`.

| Constant | Value | Purpose |
|----------|-------|---------|
| `HOVER_STATE_NORMAL` | 0 | Default state [src/util/states.ts:78]() |
| `HOVER_STATE_BLUR` | 1 | Dimmed appearance [src/util/states.ts:79]() |
| `HOVER_STATE_EMPHASIS` | 2 | Highlighted appearance [src/util/states.ts:80]() |
| `Z2_EMPHASIS_LIFT` | 10 | Z-index increment for emphasis [src/util/states.ts:85]() |
| `Z2_SELECT_LIFT` | 9 | Z-index increment for selection [src/util/states.ts:86]() |

### State Transitions

The `setStatesFlag` function updates an element's internal state markers:
- `emphasis`: Sets `hoverState` to `HOVER_STATE_EMPHASIS`.
- `blur`: Sets `hoverState` to `HOVER_STATE_BLUR`.
- `select`: Sets `selected` to `true`.

**Sources:** [src/util/states.ts:78-181](), [src/util/types.ts:107-144]()

---

## Specialized Graphic Factories

ECharts provides factory classes to manage complex graphic groups commonly used in series rendering.

### Symbol Factory
The `Symbol` class (`src/chart/helper/Symbol.ts`) manages the lifecycle of a single symbol element, including its type changes and animations.
- `_createSymbol`: Instantiates the actual `ECSymbol` using `createSymbol` utility [src/chart/helper/Symbol.ts:62-95]().
- `updateData`: Syncs symbol properties with `SeriesData` [src/chart/helper/Symbol.ts:154-205]().

### EffectSymbol
The `EffectSymbol` class (`src/chart/helper/EffectScatter.ts` / `src/chart/helper/EffectSymbol.ts`) handles animated ripple rings around symbols for `effectScatter` series.
- `startEffectAnimation`: Manages periodic ripple scaling and opacity fading [src/chart/helper/EffectSymbol.ts:77-119]().
- `updateData`: Synchronizes visual attributes with data items [src/chart/helper/EffectSymbol.ts:164-197]().

### SymbolDraw and LineDraw
These helpers manage collections of elements:
- `SymbolDraw`: Efficiently manages a `Group` of symbols, handling data diffing via `data.diff(oldData)` [src/chart/helper/SymbolDraw.ts:169-189]().
- `Line`: Wraps `ECLinePath` and symbols for "from" and "to" endpoints [src/chart/helper/Line.ts:156-190]().

**Sources:** [src/chart/helper/Symbol.ts:45-205](), [src/chart/helper/SymbolDraw.ts:123-189](), [src/chart/helper/Line.ts:156-190](), [src/chart/helper/EffectSymbol.ts:57-197]()

---

## Sub-pixel Optimization

To ensure crisp rendering on low-DPI screens (Canvas renderer), the system provides sub-pixel optimization utilities.

```mermaid
graph LR
    subgraph "Sub-pixel System"
        SubPixelOptimize["subPixelOptimize(position, lineWidth)<br/>General optimization"]
        SubPixelLine["subPixelOptimizeLine(shape, lineWidth)<br/>Line optimization"]
        SubPixelRect["subPixelOptimizeRect(shape, style)<br/>Rectangle optimization"]
    end
    
    subgraph "Z-order Management" 
        RetrieveZInfo["retrieveZInfo(model)<br/>Get z/zlevel from model"]
        CalcZ2Range["calcZ2Range(element)<br/>Calculate z2 min/max"]
        TraverseUpdateZ["traverseUpdateZ(element, z, zlevel)<br/>Update element z-order"]
    end
    
    SubPixelOptimize --> SubPixelLine
    SubPixelOptimize --> SubPixelRect
    RetrieveZInfo --> CalcZ2Range
    CalcZ2Range --> TraverseUpdateZ
```

| Function | Purpose |
|----------|---------|
| `subPixelOptimize` | Adjusts position to align with pixel grid [src/util/graphic.ts:277-285]() |
| `calcZ2Range` | Calculates the min/max `z2` for a group of elements [src/util/graphic.ts:775-794]() |
| `traverseUpdateZ` | Recursively updates `z` and `zlevel` for an element tree [src/util/graphic.ts:802-818]() |

**Sources:** [src/util/graphic.ts:277-285](), [src/util/graphic.ts:775-818]()

---

# Page: Visual States and Animation

# Visual States and Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/animation/morphTransitionHelper.ts](src/animation/morphTransitionHelper.ts)
- [src/animation/universalTransition.ts](src/animation/universalTransition.ts)
- [src/chart/bar/BarView.ts](src/chart/bar/BarView.ts)
- [src/core/lifecycle.ts](src/core/lifecycle.ts)
- [src/echarts.ts](src/echarts.ts)
- [src/model/Global.ts](src/model/Global.ts)
- [src/model/OptionManager.ts](src/model/OptionManager.ts)
- [src/util/graphic.ts](src/util/graphic.ts)
- [src/util/model.ts](src/util/model.ts)
- [src/util/states.ts](src/util/states.ts)
- [src/util/types.ts](src/util/types.ts)
- [test/bar-race.html](test/bar-race.html)
- [test/candlestick-large.html](test/candlestick-large.html)
- [test/candlestick-large3.html](test/candlestick-large3.html)
- [test/hoverStyle.html](test/hoverStyle.html)
- [test/lib/frameInsight.js](test/lib/frameInsight.js)
- [test/lib/simpleRequire.js](test/lib/simpleRequire.js)
- [test/line-endLabel.html](test/line-endLabel.html)
- [test/new-tooltip.html](test/new-tooltip.html)
- [test/option-replaceMerge.html](test/option-replaceMerge.html)
- [test/runTest/actions/universalTransition.json](test/runTest/actions/universalTransition.json)
- [test/runTest/actions/universalTransition2.json](test/runTest/actions/universalTransition2.json)
- [test/runTest/actions/universalTransition3.json](test/runTest/actions/universalTransition3.json)
- [test/runTest/runtime/timeline.js](test/runTest/runtime/timeline.js)
- [test/universalTransition-multiLevelDrillDown.html](test/universalTransition-multiLevelDrillDown.html)
- [test/universalTransition.html](test/universalTransition.html)
- [test/universalTransition2.html](test/universalTransition2.html)
- [test/universalTransition3.html](test/universalTransition3.html)

</details>



This page covers ECharts' visual states system and animation framework, which manages interactive visual feedback and smooth transitions for chart elements. The system handles core display states (normal, emphasis, blur, select), the universal transition system for morphing between different chart types, and keyframe animations.

## Core Visual States System

ECharts implements a four-state visual system (`normal`, `emphasis`, `blur`, `select`) [src/util/states.ts:83](). Each `ECElement` (an extension of ZRender's `Element`) maintains state flags and can respond to state changes via the `onHoverStateChange` callback [src/util/types.ts:121-128]().

```mermaid
graph TB
    subgraph "Display States src/util/states.ts"
        Normal[""normal""]
        Emphasis[""emphasis""]
        Blur[""blur""]  
        Select[""select""]
    end
    
    subgraph "State Constants src/util/states.ts"
        HOVER_NORMAL[""HOVER_STATE_NORMAL: 0""]
        HOVER_BLUR[""HOVER_STATE_BLUR: 1""] 
        HOVER_EMPHASIS[""HOVER_STATE_EMPHASIS: 2""]
    end
    
    subgraph "ECElement Interface src/util/types.ts"
        EL[""ECElement""]
        EL --> |"hoverState"| HOVER_NORMAL
        EL --> |"selected"| B[""boolean""]
        EL --> |"z2EmphasisLift"| L1[""number""]
        EL --> |"z2SelectLift"| L2[""number""]
    end
    
    Normal --> Emphasis
    Normal --> Blur
    Normal --> Select
```

**State Management Architecture**
The system uses `setStatesFlag` to mark elements [src/util/states.ts:168]() and `doChangeHoverState` to trigger callbacks [src/util/states.ts:111](). Emphasis and Select states often include a "lift" in the `z2` coordinate to ensure the active element is rendered on top of others.
*   **Emphasis Lift:** `Z2_EMPHASIS_LIFT` defaults to 10 [src/util/states.ts:85]().
*   **Select Lift:** `Z2_SELECT_LIFT` defaults to 9 [src/util/states.ts:86]().

Sources: [src/util/states.ts:78-87](), [src/util/states.ts:110-116](), [src/util/states.ts:168-182](), [src/util/types.ts:121-158]()

## Universal Transition and Morphing

The Universal Transition system allows for smooth animations between different series, even those with different types or data counts [src/animation/universalTransition.ts:20-21](). It powers "morphing" effects where shapes transform into one another.

```mermaid
graph TD
    subgraph "Universal Transition src/animation/universalTransition.ts"
        UT[""universalTransition""]
        FD[""flattenDataDiffItems""]
        DD[""DataDiffer""]
        AM[""applyMorphAnimation""]
    end

    subgraph "Morphing Helpers src/animation/morphTransitionHelper.ts"
        PMB[""prepareMorphBatches""]
        CM[""combineMorph Many-to-One""]
        SM[""separateMorph One-to-Many""]
        MP[""morphPath One-to-One""]
    end

    UT --> FD
    FD --> DD
    DD --> AM
    AM --> PMB
    PMB --> CM
    PMB --> SM
    PMB --> MP
```

**Morphing Logic**
*   **Data Matching:** `DataDiffer` is used to track data items across updates based on `groupId` or `childGroupId` [src/animation/universalTransition.ts:29-38](), [src/animation/universalTransition.ts:119-144]().
*   **Shape Division:** When morphing between different numbers of elements, the system uses `divideShape` strategies like `split` or `clone` [src/animation/morphTransitionHelper.ts:94-108]().
*   **Batching:** `prepareMorphBatches` organizes paths into groups to handle many-to-one or one-to-many transitions [src/animation/morphTransitionHelper.ts:50-92]().

Sources: [src/animation/universalTransition.ts:20-55](), [src/animation/universalTransition.ts:119-144](), [src/animation/morphTransitionHelper.ts:50-108](), [src/animation/morphTransitionHelper.ts:154-197]()

## Animation Framework

ECharts supports several layers of animation, from basic property updates to complex keyframe sequences.

### Basic Transitions
Basic transitions are handled by `basicTransition.ts`, providing functions like `initProps`, `updateProps`, and `removeElementWithFadeOut` [src/util/graphic.ts:78-83](). These are the workhorses for standard chart updates.
*   **initProps:** Animates an element from a starting state [src/util/graphic.ts:79]().
*   **updateProps:** Transitions properties from current to new values [src/util/graphic.ts:78]().

Sources: [src/util/graphic.ts:77-83]()

## State Styling and Visual Effects

The system provides automatic styling enhancements for different states, including color lifting for emphasis and opacity changes for blur.

```mermaid
graph TB
    subgraph "Style Enhancement src/util/states.ts"
        ColorLift[""liftColor Brighten colors""]
        OpacityBlur[""Opacity Dim elements""]
    end
    
    subgraph "Saved State Management"
        SavedStates[""getSavedStates normalFill, normalStroke""]
        FromStateStyle[""getFromStateStyle Retrieve original values""]
    end
    
    subgraph "Proxy System src/util/states.ts"
        StateProxy[""elementStateProxy Dynamic state resolution""]
    end
    
    StateProxy --> ColorLift
    StateProxy --> OpacityBlur
    SavedStates --> FromStateStyle
```

**Automatic State Styling System**
*   **Color Lifting:** Uses `liftColor` from ZRender to automatically highlight elements when no specific emphasis style is provided [src/util/states.ts:50]().
*   **State Proxy:** Manages state resolution and style transitions between states [src/util/states.ts:342-357]().

Sources: [src/util/states.ts:50](), [src/util/states.ts:199-222](), [src/util/states.ts:342-357]()

## Implementation in Chart Components

Chart views integrate the state system through standardized patterns.

*   **BarView:** Uses `setStatesStylesFromModel` and `toggleHoverEmphasis` to handle bar highlighting. It also supports `realtimeSort` animations for bar racing charts [src/chart/bar/BarView.ts:35-36](), [src/chart/bar/BarView.ts:90-93]().

Sources: [src/chart/bar/BarView.ts:35-36](), [src/chart/bar/BarView.ts:90-93]()

---

# Page: Themes and Internationalization

# Themes and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build-i18n.js](build/build-i18n.js)
- [i18n/langEN-obj.js](i18n/langEN-obj.js)
- [i18n/langEN.js](i18n/langEN.js)
- [i18n/langES-obj.js](i18n/langES-obj.js)
- [i18n/langES.js](i18n/langES.js)
- [i18n/langFI-obj.js](i18n/langFI-obj.js)
- [i18n/langFI.js](i18n/langFI.js)
- [i18n/langTH-obj.js](i18n/langTH-obj.js)
- [i18n/langTH.js](i18n/langTH.js)
- [i18n/langZH-obj.js](i18n/langZH-obj.js)
- [i18n/langZH.js](i18n/langZH.js)
- [src/component/dataZoom/SliderZoomModel.ts](src/component/dataZoom/SliderZoomModel.ts)
- [src/component/dataZoom/SliderZoomView.ts](src/component/dataZoom/SliderZoomView.ts)
- [src/component/toolbox/ToolboxModel.ts](src/component/toolbox/ToolboxModel.ts)
- [src/coord/cartesian/GridModel.ts](src/coord/cartesian/GridModel.ts)
- [src/core/locale.ts](src/core/locale.ts)
- [src/i18n/langCS.ts](src/i18n/langCS.ts)
- [src/i18n/langDE.ts](src/i18n/langDE.ts)
- [src/i18n/langEL.ts](src/i18n/langEL.ts)
- [src/i18n/langEN.ts](src/i18n/langEN.ts)
- [src/i18n/langFR.ts](src/i18n/langFR.ts)
- [src/i18n/langHU.ts](src/i18n/langHU.ts)
- [src/i18n/langIT.ts](src/i18n/langIT.ts)
- [src/i18n/langJA.ts](src/i18n/langJA.ts)
- [src/i18n/langKO.ts](src/i18n/langKO.ts)
- [src/i18n/langPL.ts](src/i18n/langPL.ts)
- [src/i18n/langPT-br.ts](src/i18n/langPT-br.ts)
- [src/i18n/langRO.ts](src/i18n/langRO.ts)
- [src/i18n/langZH.ts](src/i18n/langZH.ts)
- [src/model/globalDefault.ts](src/model/globalDefault.ts)
- [src/theme/dark.ts](src/theme/dark.ts)
- [src/visual/tokens.ts](src/visual/tokens.ts)
- [test/axis-layout-0.html](test/axis-layout-0.html)
- [test/lang.html](test/lang.html)
- [test/runTest/actions/axis-layout-0.json](test/runTest/actions/axis-layout-0.json)
- [test/theme-list.html](test/theme-list.html)
- [theme/dark.js](theme/dark.js)
- [theme/infographic.js](theme/infographic.js)
- [theme/macarons.js](theme/macarons.js)
- [theme/macarons2.js](theme/macarons2.js)
- [theme/roma.js](theme/roma.js)
- [theme/shine.js](theme/shine.js)
- [theme/tech-blue.js](theme/tech-blue.js)
- [theme/tool/option/area.js](theme/tool/option/area.js)
- [theme/tool/option/bar.js](theme/tool/option/bar.js)
- [theme/tool/option/graph.js](theme/tool/option/graph.js)
- [theme/tool/option/map.js](theme/tool/option/map.js)
- [theme/tool/option/pie.js](theme/tool/option/pie.js)
- [theme/tool/option/scatter.js](theme/tool/option/scatter.js)
- [theme/tool/thumb.html](theme/tool/thumb.html)
- [theme/tool/thumb.js](theme/tool/thumb.js)
- [theme/v5.js](theme/v5.js)
- [theme/vintage.js](theme/vintage.js)

</details>



The Apache ECharts visual system is built upon a flexible token-based theme engine and a robust internationalization (i18n) framework. The theme architecture abstracts raw color values and typographic definitions into centralized semantic tokens, automatically handling variations such as dark mode. Concurrently, the i18n framework manages localized strings across over 26 languages, handling everything from calendar month names to accessibility descriptions.

---

## 1. Theme System Architecture

ECharts employs a hierarchical theme system where visual styling properties flow from global token sets down to component-level default options and user overrides.

### 1.1. Visual Tokens and Global Defaults
The core visual tokens are defined in `src/visual/tokens.ts`, establishing a palette of neutral shades (`neutral00` through `neutral99`) and accent scales (`accent05` through `accent95`) [src/visual/tokens.ts:124-165](). These tokens are consumed by semantic maps and global configurations in `src/model/globalDefault.ts`.

*   **Semantic Token Aliasing**: Tokens map raw color identifiers to functional roles such as `axisLine`, `axisSplitLine`, and `border` [src/visual/tokens.ts:171-197]().
*   **Dark Mode Generation**: The token system automatically computes dark mode counterparts (`tokens.darkColor`) by desaturating accent values and scaling lightness curves using `modifyHSL` [src/visual/tokens.ts:199-219]().
*   **Global Defaults**: `src/model/globalDefault.ts` applies these tokens to global properties like `color`, `textStyle`, and `aria` decals [src/model/globalDefault.ts:34-128]().

Sources: [src/visual/tokens.ts:105-233](), [src/model/globalDefault.ts:34-128]()

### 1.2. Built-in Themes and Registration
Built-in themes override component defaults uniformly. For instance, `src/theme/dark.ts` configures specific colors for `axisPointer`, `legend`, `toolbox`, `tooltip`, and various chart types by referencing dark color tokens [src/theme/dark.ts:68-329](). Legacy or standalone distributions like `theme/dark.js` wrap these configurations in UMD wrappers and register them directly via `echarts.registerTheme()` [theme/dark.js:20-224]().

Sources: [src/theme/dark.ts:68-329](), [theme/dark.js:20-224]()

### 1.3. Theme Data Flow and Code Mapping
The following diagram illustrates how visual tokens propagate through component models during theme resolution, mapping abstract concepts to actual code symbols (`tokens.ts`, `dark.ts`, `SliderZoomModel`).

**Title: Theme Token Distribution Flow**
```mermaid
graph TD
    subgraph "Token Space"
        T_TOK["src/visual/tokens.ts"]
    end

    subgraph "Theme Definitions"
        T_DEF["src/theme/dark.ts"]
        G_DEF["src/model/globalDefault.ts"]
    end

    subgraph "Component Models"
        SZ_MDL["src/component/dataZoom/SliderZoomModel.ts"]
        TB_MDL["src/component/toolbox/ToolboxModel.ts"]
    end

    subgraph "Views"
        SZ_VIEW["src/component/dataZoom/SliderZoomView.ts"]
    end

    T_TOK --> T_DEF
    T_TOK --> G_DEF
    T_DEF --> SZ_MDL
    T_TOK -- "Fallback Token" --> TB_MDL
    SZ_MDL --> SZ_VIEW

    style T_TOK stroke-width:2px
    style SZ_MDL stroke-width:2px
```
Sources: [src/visual/tokens.ts:105-233](), [src/theme/dark.ts:68-161](), [src/component/dataZoom/SliderZoomModel.ts:150-235](), [src/component/toolbox/ToolboxModel.ts:143-194]()

---

## 2. Internationalization (i18n)

The i18n subsystem supplies localized strings for UI components, time-related labels (months, days of the week), chart series type names, and screen-reader accessibility templates.

### 2.1. Locale Structure
Locale definitions (e.g., German in `src/i18n/langDE.ts` or Brazilian Portuguese in `src/i18n/langPT-br.ts`) export nested structural objects containing:
*   **Time Labels**: Full and abbreviated month and weekday arrays [src/i18n/langDE.ts:25-40](), [src/i18n/langPT-br.ts:25-41]().
*   **Toolbox Tooltips**: Localized titles for brush controls, data views, and magic type toggles [src/i18n/langDE.ts:47-83](), [src/i18n/langPT-br.ts:48-84]().
*   **Series Type Names**: Mappings for chart types like `pie`, `bar`, and `candlestick` [src/i18n/langDE.ts:84-111](), [src/i18n/langPT-br.ts:85-112]().
*   **ARIA Accessibility Strings**: Structured templates for screen readers [src/i18n/langDE.ts:112-144](), [src/i18n/langPT-br.ts:113-144]().

Sources: [src/i18n/langDE.ts:24-144](), [src/i18n/langPT-br.ts:24-145]()

### 2.2. Locale Registration and Usage
Engineers can register language packs globally or pass them during chart initialization via the initialization options object, as demonstrated in test suites [test/lang.html:148-179]().

| Method / API | Target Code Entity | Description |
| :--- | :--- | :--- |
| `echarts.registerLocale()` | `src/core/locale.ts` | Registers a locale object under a specified string identifier. |
| `echarts.init(dom, theme, { locale })` | `src/core/echarts.ts` | Binds the target locale configuration directly to the chart instance. |

Sources: [test/lang.html:148-179](), [src/core/locale.ts]()

### 2.3. The Build Pipeline (`build-i18n.js`)
To support diverse consumption methods (ESM, CJS, UMD, and script tags), the build script `build/build-i18n.js` reads TypeScript locale source files from `src/i18n/`, strips comments, attaches UMD headers, and writes out two output variants per language into the `i18n/` directory:
1.  **Full Bundle (`lang*.js`)**: Automatically registers the locale with `echarts.registerLocale` [build/build-i18n.js:104]().
2.  **Object-Only Bundle (`lang*-obj.js`)**: Exports raw locale dictionaries for manual registration [build/build-i18n.js:105]().

Sources: [build/build-i18n.js:21-114]()

### 2.4. i18n Resolution Data Flow
The following diagram maps how raw language files are built and queried by core registry functions during runtime rendering.

**Title: i18n Compilation and Resolution Flow**
```mermaid
graph LR
    subgraph "Source Space"
        LANG_SRC["src/i18n/langDE.ts"]
    end

    subgraph "Build System"
        BUILD_SCRIPT["build/build-i18n.js"]
    end

    subgraph "Distribution Space"
        DIST_JS["i18n/langDE.js"]
        OBJ_JS["i18n/langDE-obj.js"]
    end

    subgraph "Runtime Registry"
        REG_LOC["src/core/locale.ts"]
    end

    LANG_SRC --> BUILD_SCRIPT
    BUILD_SCRIPT --> DIST_JS
    BUILD_SCRIPT --> OBJ_JS
    DIST_JS -- "echarts.registerLocale()" --> REG_LOC
    OBJ_JS -- "echarts.registerLocale()" --> REG_LOC

    style BUILD_SCRIPT stroke-width:2px
    style REG_LOC stroke-width:2px
```
Sources: [build/build-i18n.js:21-114](), [src/core/locale.ts](), [src/i18n/langDE.ts:24-144]()

---

## 3. Component Integration Details

### 3.1. DataZoom Component Theming
The `SliderZoomModel` applies token constants directly to configure visual properties such as handles, data shadows, and background frames [src/component/dataZoom/SliderZoomModel.ts:154-218]().
*   **Handles**: Uses `tokens.color.neutral00` for background fill and `tokens.color.accent20` for border definition [src/component/dataZoom/SliderZoomModel.ts:199-202]().
*   **Data Background**: Line style defaults to `tokens.color.accent30` and area style to `tokens.color.accent20` with low opacity [src/component/dataZoom/SliderZoomModel.ts:171-179]().

Sources: [src/component/dataZoom/SliderZoomModel.ts:148-235](), [src/component/dataZoom/SliderZoomView.ts:89-188]()

### 3.2. Toolbox Component Theming
`ToolboxModel` merges theme-specific feature configurations during initialization, falling back to design tokens for default borders, spacing, and icon colors [src/component/toolbox/ToolboxModel.ts:100-141]().
*   **Border Styling**: Defaults to `tokens.color.border` [src/component/toolbox/ToolboxModel.ts:162]().
*   **Padding**: Standardized using `tokens.size.m` [src/component/toolbox/ToolboxModel.ts:168]().
*   **Icon Border**: Initialized with `tokens.color.accent50` and shifts to `accent70` on emphasis [src/component/toolbox/ToolboxModel.ts:176-184]().

Sources: [src/component/toolbox/ToolboxModel.ts:88-194]()

---

# Page: Development and Testing

# Development and Testing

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
- [licenses/LICENSE-d3](licenses/LICENSE-d3)
- [package.README.md](package.README.md)
- [src/export/all.ts](src/export/all.ts)
- [src/global.d.ts](src/global.d.ts)
- [test/lib/config.js](test/lib/config.js)

</details>



This page provides a high-level overview of ECharts' development infrastructure, build processes, testing frameworks, and extension packages. Detailed technical documentation for specific subsystems is organized into child pages:
- [Build System](#6.1) covers TypeScript compilation, Rollup-based module bundling, and distribution packaging.
- [Testing Framework](#6.2) details the visual regression testing system and unit test execution.
- [Extensions and SSR](#6.3) documents coordinate system extensions like BMap, data utilities, and Server-Side Rendering (SSR).

Sources: [README.md:36-61](), [build/build.js:1-142]()

## Build System

The ECharts build pipeline compiles TypeScript sources into distribution-ready JavaScript bundles and type definitions [build/pre-publish.js:92-134](). It utilizes Rollup for module bundling [build/build.js:192](), Babel for environment-specific code transforms (such as eliminating `__DEV__` blocks) [build/transform-dev.js:40-50](), and custom pre-publish scripts to generate CommonJS, ES Module, and UMD formats [build/pre-publish.js:20-29]().

```mermaid
graph TB
    subgraph "SourceFiles"
        TS["TypeScript Sources<br/>src/**/*.ts"]
    end
    
    subgraph "BuildPipeline"
        TSC["TypeScript Compiler<br/>checktype"]
        Bundle["Rollup Bundler<br/>rollup.rollup()"]
    end
    
    subgraph "OutputArtifacts"
        UMD["UMD Bundles<br/>dist/echarts.js"]
        ESM["ES Modules<br/>lib/"]
    end
    
    TS --> TSC
    TSC --> Bundle
    Bundle --> UMD
    Bundle --> ESM
```
Sources: [build/build.js:1-195](), [build/config.js:91-119](), [build/pre-publish.js:56-134]()

For comprehensive details on TypeScript compilation, Rollup configuration, license injection, and minification pipelines, see [Build System](#6.1).

## Testing Framework

ECharts relies on an automated testing infrastructure combining Puppeteer-based visual regression testing and Jest-based unit tests. The visual testing system captures screenshots from deterministic test runners, compares them against expected baselines using pixel/diff metrics, and manages test suites through a web interface and CLI runners [test/runTest/server.js:1-242](), [test/runTest/cli.js:22-150]().

```mermaid
graph TB
    subgraph "TestExecution"
        CLI["CLI Runner<br/>cli.js"]
        Server["Test Server<br/>server.js"]
        Puppeteer["Browser Automation"]
    end
    
    subgraph "TestData"
        Screenshots["Screenshots Storage<br/>__screenshot__/*.png"]
        Results["Test Results"]
    end
    
    CLI --> Puppeteer
    Server --> CLI
    Puppeteer --> Screenshots
    Screenshots --> Results
```
Sources: [test/runTest/server.js:1-242](), [test/runTest/cli.js:22-150]()

For details on test case execution, action playback, blacklisting, and screenshot comparison logic, see [Testing Framework](#6.2).

## Extensions and SSR

ECharts provides native extension packages and server-side rendering support [build/config.js:121-193](). These include integration wrappers such as Baidu Map (`bmap`) coordinate systems, data manipulation utilities (`dataTool`) [build/config.js:121-161](), and an SSR client architecture enabling server-side layout calculation with client-side hydration [build/config.js:179-193]().

```mermaid
graph LR
    subgraph "Extensions"
        BMap["Baidu Map Extension<br/>extension/bmap"]
        DataTool["Data Utilities<br/>extension/dataTool"]
    end
    
    subgraph "SSR"
        SSRClient["SSR Client Hydration<br/>ssr/client"]
    end
    
    BMap --> Dist["dist/extension/"]
    DataTool --> Dist
    SSRClient --> SSRDist["ssr/client/dist/"]
```
Sources: [build/config.js:121-193](), [build/pre-publish.js:62-86]()

For complete documentation on extension architecture and server-side rendering workflows, see [Extensions and SSR](#6.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.eslintrc-common-production.yaml](.eslintrc-common-production.yaml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/.scripts/update-notice-year.js](.github/workflows/.scripts/update-notice-year.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-next.yml](.github/workflows/nightly-next.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/source-release.yml](.github/workflows/source-release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-notice-year.yml](.github/workflows/update-notice-year.yml)
- [.gitignore](.gitignore)
- [.headerignore](.headerignore)
- [.lgtm.yml](.lgtm.yml)
- [.npmignore](.npmignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/addHeader.js](build/addHeader.js)
- [build/build.js](build/build.js)
- [build/checkHeader.js](build/checkHeader.js)
- [build/config.js](build/config.js)
- [build/dev-fast.js](build/dev-fast.js)
- [build/eslint/eslint-plugin-ec/index.cjs](build/eslint/eslint-plugin-ec/index.cjs)
- [build/eslint/eslint-plugin-ec/package.json](build/eslint/eslint-plugin-ec/package.json)
- [build/headerUtil.js](build/headerUtil.js)
- [build/nightly/post.js](build/nightly/post.js)
- [build/nightly/prepare.js](build/nightly/prepare.js)
- [build/pre-publish.js](build/pre-publish.js)
- [build/preamble.js](build/preamble.js)
- [build/template/charts.d.ts](build/template/charts.d.ts)
- [build/template/components.d.ts](build/template/components.d.ts)
- [build/template/core.d.ts](build/template/core.d.ts)
- [build/template/features.d.ts](build/template/features.d.ts)
- [build/template/option.d.ts](build/template/option.d.ts)
- [build/template/renderers.d.ts](build/template/renderers.d.ts)
- [build/template/ssr/client/index.d.ts](build/template/ssr/client/index.d.ts)
- [build/testDts.js](build/testDts.js)
- [build/transform-dev.js](build/transform-dev.js)
- [extension-src/bmap/.eslintrc.yaml](extension-src/bmap/.eslintrc.yaml)
- [extension-src/dataTool/.eslintrc.yaml](extension-src/dataTool/.eslintrc.yaml)
- [index.d.ts](index.d.ts)
- [licenses/LICENSE-d3](licenses/LICENSE-d3)
- [package.README.md](package.README.md)
- [src/.eslintrc.yaml](src/.eslintrc.yaml)
- [src/export/all.ts](src/export/all.ts)
- [src/global.d.ts](src/global.d.ts)
- [ssr/client/src/.eslintrc.yaml](ssr/client/src/.eslintrc.yaml)
- [test/lib/config.js](test/lib/config.js)
- [test/types/cjs/main.ts](test/types/cjs/main.ts)
- [test/types/cjs/package.json](test/types/cjs/package.json)
- [test/types/esm/basic.ts](test/types/esm/basic.ts)
- [test/types/esm/event.ts](test/types/esm/event.ts)
- [test/types/esm/importPartial.ts](test/types/esm/importPartial.ts)
- [test/types/no-module/main.ts](test/types/no-module/main.ts)
- [test/types/package.json](test/types/package.json)

</details>



The Apache ECharts build system is a comprehensive TypeScript-based compilation and bundling infrastructure that transforms source code into multiple distribution formats. It handles TypeScript compilation, code transformation, bundling with Rollup, and generates both CommonJS and ES Module outputs along with type definitions.

For information about testing infrastructure, see [Testing Framework](#6.2). For details on the core library architecture that this build system compiles, see [ECharts Core Instance](#2.1).

## Build Pipeline Architecture

The build system follows a multi-stage pipeline that processes TypeScript sources into various distribution formats:

```mermaid
flowchart TD
    subgraph SourceFiles["Source Files"]
        TS["src/**/*.ts"]
        ExtSrc["extension-src/**/*.ts"]
        SSRSrc["ssr/client/src/**/*.ts"]
    end
    
    subgraph BuildScripts["Build Scripts"]
        PrePublish["build/pre-publish.js"]
        BuildScript["build/build.js"]
        ConfigScript["build/config.js"]
    end
    
    subgraph CompilationStage["Compilation Stage"]
        TSCompile["tsCompile()"]
        CodeTransform["transformCode()"]
        DevTransform["transformDEV"]
    end
    
    subgraph DistributionOutputs["Distribution Outputs"]
        ESMLib["lib/"]
        Types["types/"]
        Extensions["extension/"]
        SSRClient["ssr/client/lib/"]
        DistBundles["dist/"]
    end
    
    TS --> PrePublish
    ExtSrc --> PrePublish
    SSRSrc --> PrePublish
    
    PrePublish --> TSCompile
    TSCompile --> CodeTransform
    CodeTransform --> DevTransform
    
    DevTransform --> ESMLib
    DevTransform --> Types
    DevTransform --> Extensions
    DevTransform --> SSRClient
    
    BuildScript --> ConfigScript
    ConfigScript --> DistBundles
    
    ESMLib --> DistBundles
```

Sources: [build/pre-publish.js:84-177](), [build/build.js:30-141](), [build/config.js:91-119]()

## Core Build Components & Code Mapping

The build system consists of primary scripts handling compilation and bundling. The following diagrams bridge natural language concepts to concrete code entities in the codebase.

```mermaid
flowchart LR
    subgraph NL["Natural Language Space"]
        Orchestration["Pre-Publish Orchestrator"]
        BundlingEngine["Rollup Bundler"]
        OutputConfig["Output Generator"]
    end
    
    subgraph CE["Code Entity Space"]
        PrePub["build/pre-publish.js:prePublish()"]
        BuildJs["build/build.js:build()"]
        ConfigJs["build/config.js:createOutputs()"]
    end
    
    Orchestration --> PrePub
    BundlingEngine --> BuildJs
    OutputConfig --> ConfigJs
```

Sources: [build/pre-publish.js:84-177](), [build/build.js:176-195](), [build/config.js:41-80]()

```mermaid
flowchart TD
    subgraph PrePublishFunctions["build/pre-publish.js Functions"]
        MainExport["module.exports()"]
        TSCompile["tsCompile()"]
        TransformCode["transformCode()"]
    end
    
    subgraph BuildFunctions["build/build.js Functions"]
        RunFunc["run()"]
        BuildFunc["build()"]
        CheckBundle["checkBundleCode()"]
    end
    
    subgraph ConfigFactories["build/config.js Factories"]
        CreateECharts["createECharts()"]
        CreateBMap["createBMap()"]
        CreateDataTool["createDataTool()"]
        CreateSSRClient["createSSRClient()"]
    end
    
    MainExport --> TSCompile
    MainExport --> TransformCode
    
    RunFunc --> BuildFunc
    BuildFunc --> CheckBundle
    
    CreateECharts --> CreateBMap
    CreateBMap --> CreateDataTool
    CreateDataTool --> CreateSSRClient
```

Sources: [build/pre-publish.js:84-177](), [build/build.js:30-141](), [build/config.js:91-193]()

## Compilation Workflow

The build system processes different source categories through specialized compilation workflows defined in the `compileWorkList` [build/pre-publish.js:92-177]().

| Compilation Target | Source Pattern | Output Directory | TypeScript Module | Declarations |
|-------------------|----------------|------------------|-------------------|--------------|
| Main Library | `src/**/*.ts` | `lib/` | ES2015 | Yes [build/pre-publish.js:99-101]() |
| Extensions | `extension-src/**/*.ts` | `extension/` | ES2015 | No [build/pre-publish.js:139-141]() |
| SSR Client | `ssr/client/src/**/*.ts` | `ssr/client/lib/` | ES2015 | Yes [build/pre-publish.js:160-164]() |

### Compilation Process

Each compilation target follows this standardized process:

1. **Pre-compilation Setup**: Cleanup existing output directories (e.g., removing `tmpDir` and `types`) [build/pre-publish.js:110-116]().
2. **TypeScript Compilation**: Executed via the TypeScript compiler API with `compilerOptionsOverride` [build/pre-publish.js:95-102]().
3. **Code Transformation**: Handled via `transformDEV` and custom transform steps [build/pre-publish.js:38-38]().
4. **Post-compilation Processing**: Rename entry files (e.g., `echarts.all.js` to `index.js`) and transform root folder paths [build/pre-publish.js:118-133]().

Sources: [build/pre-publish.js:84-177]()

## Output Distribution Structure

The build system generates multiple distribution formats to support different usage scenarios. Since version 5.5.0, ECharts provides both `.js` and `.mjs` files for ESM bundles to ensure compatibility with Webpack 5 and Node.js [build/build.js:117-125]().

```mermaid
flowchart TD
    subgraph LibraryOutputs["Library Outputs (ESM)"]
        IndexJS["index.js"]
        IndexBlank["index.blank.js"]
        IndexCommon["index.common.js"]
        IndexSimple["index.simple.js"]
        LibDir["lib/"]
        TypesDir["types/"]
    end
    
    subgraph DistributionBundles["Distribution Bundles (dist/)"]
        UMDBundle["echarts.js"]
        MinBundle["echarts.min.js"]
        ESMBundle["echarts.esm.js"]
        ESMBundleMJS["echarts.esm.mjs"]
    end
    
    subgraph Specialized["Extensions & Specialized"]
        BMapExt["extension/bmap/bmap.js"]
        DataToolExt["extension/dataTool/index.js"]
        SSRDist["ssr/client/dist/index.js"]
    end
    
    LibDir --> UMDBundle
    LibDir --> ESMBundle
    LibDir --> ESMBundleMJS
    IndexJS --> UMDBundle
    
    BMapExt --> BMapDist["dist/extension/bmap.js"]
    DataToolExt --> DTDist["dist/extension/dataTool.js"]
```

Sources: [build/pre-publish.js:110-133](), [build/config.js:91-119](), [build/build.js:117-125]()

## Rollup Bundle Configuration

The `build/config.js` file defines Rollup configurations for distribution bundles [build/config.js:91-193]().

### Output Processing Pipeline

Each bundle goes through standardized processing in `createOutputs()` [build/config.js:41-80]():

1. **Environment Variable Replacement**: Uses `@rollup/plugin-replace` to set `process.env.NODE_ENV` to 'development' or 'production' [build/config.js:46-53]().
2. **License Injection**: The `createAddLicensePlugin` uses `MagicString` to prepend the license preamble [build/config.js:28-39]().
3. **Minification**: Optional `terser()` compression for `.min.js` files [build/config.js:73-73]().
4. **Source Map Generation**: Enabled for standard builds, disabled for minified builds [build/config.js:57-70]().

Sources: [build/config.js:28-80](), [build/config.js:91-119]()

## CI/CD and Release Workflow

Apache ECharts uses GitHub Actions for continuous integration and release automation.

### Node CI Workflow
The `Node CI` workflow runs on pull requests [`.github/workflows/ci.yml:1-12`]():
- **Linting**: Checks changed files using ESLint [`.github/workflows/ci.yml:54-55`]().
- **Type Checking**: Executes `npm run checktype` [`.github/workflows/ci.yml:58-61`]().
- **Unit Testing**: Runs the test suite via `npm run test` [`.github/workflows/ci.yml:89-90`]().
- **Release Verification**: Runs `npm run release` and `npm run test:dts` to ensure build integrity [`.github/workflows/ci.yml:92-96`]().

### Nightly and Source Releases
- **Nightly Builds**: Automated daily releases to NPM for `latest` and `next` tags [`.github/workflows/nightly-next.yml:1-44`]().
- **Source Release**: Prepares official Apache source release materials, including license checks and archiving [`.github/workflows/source-release.yml:1-138`]().

Sources: [README.md:13-13](), [.github/workflows/ci.yml:1-96](), [.github/workflows/source-release.yml:1-138]()

## Command Line Interface

The `build/build.js` script uses the `commander` library to provide a CLI for developers [build/build.js:24-79]().

| Command | Purpose |
|---------|---------|
| `npm run dev` | Rebuilds source in watch mode for local testing [README.md:51-51](). |
| `npm run checktype` | Validates TypeScript code correctness [README.md:54-54](). |
| `npm run release` | Builds all production files and type definitions [README.md:57-57](). |
| `node build/build.js --type extension` | Builds BMap and DataTool extensions [build/build.js:94-100](). |
| `node build/build.js --type ssr` | Builds the SSR client [build/build.js:101-106](). |

Sources: [README.md:43-60](), [build/build.js:45-141]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/lines/LinesSeries.ts](src/chart/lines/LinesSeries.ts)
- [src/chart/parallel/ParallelSeries.ts](src/chart/parallel/ParallelSeries.ts)
- [src/chart/scatter/ScatterSeries.ts](src/chart/scatter/ScatterSeries.ts)
- [src/model/Component.ts](src/model/Component.ts)
- [test/area-smooth.html](test/area-smooth.html)
- [test/axis-boundaryGap.html](test/axis-boundaryGap.html)
- [test/axis-extrema.html](test/axis-extrema.html)
- [test/axis-interval.html](test/axis-interval.html)
- [test/bar-others.html](test/bar-others.html)
- [test/build/mktest-tpl.html](test/build/mktest-tpl.html)
- [test/build/mktest-tpl3.html](test/build/mktest-tpl3.html)
- [test/css-transform.html](test/css-transform.html)
- [test/custom-feature.html](test/custom-feature.html)
- [test/dataZoom-clip.html](test/dataZoom-clip.html)
- [test/dataZoom-rainfall.html](test/dataZoom-rainfall.html)
- [test/dataset-category.html](test/dataset-category.html)
- [test/dataset-charts.html](test/dataset-charts.html)
- [test/dataset-layout.html](test/dataset-layout.html)
- [test/dataset-pivot.html](test/dataset-pivot.html)
- [test/drag-out.html](test/drag-out.html)
- [test/gauge-progress.html](test/gauge-progress.html)
- [test/geo-lines.html](test/geo-lines.html)
- [test/graph-grid-life.html](test/graph-grid-life.html)
- [test/graph-simple.html](test/graph-simple.html)
- [test/hoverFocus2.html](test/hoverFocus2.html)
- [test/lib/facePrint.js](test/lib/facePrint.js)
- [test/lib/reset.css](test/lib/reset.css)
- [test/lib/testHelper.js](test/lib/testHelper.js)
- [test/min-max-function.html](test/min-max-function.html)
- [test/runTest/actions/__meta__.json](test/runTest/actions/__meta__.json)
- [test/runTest/blacklist.js](test/runTest/blacklist.js)
- [test/runTest/cli.js](test/runTest/cli.js)
- [test/runTest/client/client.css](test/runTest/client/client.css)
- [test/runTest/client/client.js](test/runTest/client/client.js)
- [test/runTest/client/index.html](test/runTest/client/index.html)
- [test/runTest/compareScreenshot.js](test/runTest/compareScreenshot.js)
- [test/runTest/package-lock.json](test/runTest/package-lock.json)
- [test/runTest/package.json](test/runTest/package.json)
- [test/runTest/recorder/index.html](test/runTest/recorder/index.html)
- [test/runTest/recorder/recorder.css](test/runTest/recorder/recorder.css)
- [test/runTest/recorder/recorder.js](test/runTest/recorder/recorder.js)
- [test/runTest/runtime/ActionPlayback.js](test/runTest/runtime/ActionPlayback.js)
- [test/runTest/runtime/main.js](test/runTest/runtime/main.js)
- [test/runTest/server.js](test/runTest/server.js)
- [test/runTest/store.js](test/runTest/store.js)
- [test/runTest/util.js](test/runTest/util.js)
- [test/scatter-stream-large.html](test/scatter-stream-large.html)
- [test/tmp-base.html](test/tmp-base.html)

</details>



The Testing Framework provides comprehensive visual regression testing and unit testing capabilities for Apache ECharts. It enables automated verification of chart rendering across different versions, configurations, and environments by orchestrating Puppeteer-based screenshot comparisons, interaction recording/playback, and Jest-based unit tests.

## Visual Regression Testing Architecture

The visual testing system is designed to detect rendering regressions by comparing screenshots of test cases generated by different ECharts versions (e.g., comparing a local build against the latest NPM release).

### Test Execution Pipeline

The execution flow involves a Node.js server orchestrating multiple CLI worker processes that control Puppeteer instances.

Title: Visual Regression Testing Orchestration Pipeline
```mermaid
graph TB
    server["server.js:startTests()"] --> thread["Thread:fork()"]
    thread --> cli["cli.js:runTestPage()"]
    cli --> puppeteer["puppeteer.Browser"]
    
    puppeteer --> testPage["TestPage (.html)"]
    testPage --> runtime["runtime/main.js"]
    runtime --> playback["ActionPlayback.js"]
    
    cli --> screenshot["cli.js:takeScreenshot()"]
    screenshot --> comparison["compareScreenshot.js"]
    comparison --> pixelmatch["pixelmatch (Diff Logic)"]
```
Sources: [test/runTest/server.js:142-223](), [test/runTest/cli.js:175-203](), [test/runTest/runtime/main.js:78-121]()

### Version Management and Preparation

The framework can fetch and prepare various ECharts versions for comparison via `prepareEChartsLib()`, supporting local workspace builds, NPM releases, nightly builds, and PR artifacts.

| Source Type | Resolution Logic |
| :--- | :--- |
| **local** | Copies `dist/echarts.js` from the current workspace (`[test/runTest/util.js:94-99]()`). |
| **release** | Downloads from NPM/Unpkg based on version tag (`[test/runTest/util.js:118-123]()`). |
| **nightly** | Downloads from `echarts-nightly` package (`[test/runTest/util.js:118-123]()`). |
| **PR** | Fetches build artifacts from Surge (e.g., `echarts-pr-123.surge.sh`, `[test/runTest/util.js:109-116]()`). |

Sources: [test/runTest/util.js:85-151](), [test/runTest/util.js:45-54]()

## Test Creation and Helper System

The `testHelper.js` utility is the primary tool for creating test cases. It wraps the ECharts initialization and provides standardized UI components for interaction.

### Core Test Utilities

The `testHelper.create()` function initializes a chart and attaches testing metadata.

Title: Test Helper Initialization and DOM Structuring
```mermaid
graph LR
    helper["testHelper.js:testHelper.create()"] --> dom["DOM Construction"]
    helper --> echarts["echarts.init()"]
    helper --> inputs["Interactive Inputs"]
    
    inputs --> btn["Button (onclick)"]
    inputs --> range["Range (onchange)"]
    inputs --> select["Select (onchange)"]
    
    dom --> title["test-title"]
    dom --> chartArea["test-chart-block"]
    dom --> controlArea["test-inputs"]
```
Sources: [test/lib/testHelper.js:58-142]()

### Deterministic Testing

To ensure consistent screenshots, the framework overrides non-deterministic browser behaviors:
*   **Randomness**: `Math.random` is overridden using `seedrandom` with a fixed seed (`'echarts-random'`, `[test/lib/testHelper.js:45-53]()`).
*   **Animations**: CSS animations and transitions are disabled via injected styles.
*   **Time**: Injected code modifies ECharts internals via `modifyEChartsCode()` to prevent infinite loops when date precision is reduced (`[test/runTest/util.js:29-35]()`).

Sources: [test/lib/testHelper.js:45-53](), [test/runTest/util.js:29-35]()

## Interaction Recording and Playback

For complex test cases involving user interaction (hover, click, drag), the framework provides an `ActionPlayback` system.

### Action Storage and Structure

Recorded actions are stored in `test/runTest/actions/{testName}.json` (`[test/runTest/util.js:56-58]()`). Each action contains metadata such as `type`, relative timestamp (`time`), and mouse coordinates (`x`, `y`).

Sources: [test/runTest/util.js:56-58]()

### Playback Logic

The `ActionPlayback` class executes these actions using Puppeteer's CDPSession or simulated events.

Title: Action Playback Execution Pipeline
```mermaid
graph TD
    vrt["__VRT_RUN_ACTIONS__"] --> playback["ActionPlayback.js:ActionPlayback"]
    playback --> loop["ActionPlayback.js:_loop()"]
    loop --> mouse["ActionPlayback.js:mouseOperation()"]
    loop --> shot["ActionPlayback.js:screenshotOperation()"]
    
    mouse --> puppeteerMouse["puppeteer.Page.mouse"]
    shot --> takeShot["cli.js:takeScreenshot()"]
```
Sources: [test/runTest/runtime/main.js:78-121](), [test/runTest/runtime/ActionPlayback.js:141-190]()

## Result Management and Storage

Test results are managed by `store.js` (`[test/runTest/store.js:1-546]()`), which handles the file system structure for screenshots and metadata.

### Data Storage Layout

Results are organized by a "Run Hash" that uniquely identifies the test configuration (`[test/runTest/store.js:80-98]()`).

Title: Result Directory and Storage Structure
```mermaid
graph TD
    root["store.js:RESULTS_ROOT_DIR (tmp/result/)"] --> hashDir["store.js:getRunHash() (RunHashDir)"]
    hashDir --> resultJson["store.js:RESULT_FILE_NAME (__result__.json)"]
    hashDir --> screenshotsDir["cli.js:getScreenshotDir() (__screenshot__/)"]
    
    screenshotsDir --> actualPng["{test}-actual.png"]
    screenshotsDir --> expectedPng["{test}-expected.png"]
    screenshotsDir --> diffPng["{test}-diff.png"]
```
Sources: [test/runTest/store.js:32-38](), [test/runTest/store.js:80-98](), [test/runTest/cli.js:72-74]()

### Summary Status Calculation

The client interface (`client.js`, `[test/runTest/client/client.js:1-1093]`) processes raw test outcomes to establish overall test suite health.

| Status | Condition |
| :--- | :--- |
| **Success** | All screenshots have `diffRatio < 0.0001` (`[test/runTest/client/client.js:80-84]()`). |
| **MarkedAsExpected** | User has manually flagged the difference as acceptable (`[test/runTest/client/client.js:58-74]()`). |
| **Warning** | Pass percentage is between 50% and 99% (`[test/runTest/client/client.js:97-102]()`). |
| **Exception** | Pass percentage is below 50% or actual errors occurred (`[test/runTest/client/client.js:97-99]()`). |

Sources: [test/runTest/client/client.js:58-102]()

## Unit Testing (Jest-based)

While visual tests cover rendering, Jest-based unit tests cover core logic, data processing, and API behavior.

### Test Environment

*   **Configuration**: Defined in `test/ut/tsconfig.json`.
*   **Setup**: `test/ut/core/setup.ts` initializes the environment, including canvas polyfills if necessary.
*   **Helpers**: `utHelper.ts` provides utilities for creating chart instances within the Jest environment and simulating ticks.

Sources: [test/ut/core/utHelper.ts:1-20](), [test/ut/core/setup.ts:1-20]()

### Coverage Areas

Unit tests are located in `test/ut/spec/` and cover:
*   **Core Logic**: Model initialization (`Global.test.ts`), layout algorithms (`layout.test.ts`).
*   **Data Management**: Data transforms (`dataTransform.test.ts`), value helpers (`dataValueHelper.test.ts`).
*   **Components**: Graphic element updates (`graphic/setOption.test.ts`), axis scaling (`scale/interval.test.ts`).

Sources: [test/ut/spec/model/Global.test.ts:1-20](), [test/ut/spec/data/dataTransform.test.ts:1-20](), [test/ut/spec/scale/interval.test.ts:1-20]()

---

# Page: Extensions and SSR

# Extensions and SSR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/template/ssr/client/index.js](build/template/ssr/client/index.js)
- [dist/extension/bmap.js](dist/extension/bmap.js)
- [dist/extension/bmap.js.map](dist/extension/bmap.js.map)
- [dist/extension/bmap.min.js](dist/extension/bmap.min.js)
- [dist/extension/dataTool.js](dist/extension/dataTool.js)
- [dist/extension/dataTool.js.map](dist/extension/dataTool.js.map)
- [extension-src/bmap/BMapCoordSys.ts](extension-src/bmap/BMapCoordSys.ts)
- [extension-src/bmap/BMapModel.ts](extension-src/bmap/BMapModel.ts)
- [extension-src/bmap/BMapView.ts](extension-src/bmap/BMapView.ts)
- [extension-src/bmap/bmap.ts](extension-src/bmap/bmap.ts)
- [extension-src/bmap/tsconfig.json](extension-src/bmap/tsconfig.json)
- [extension-src/dataTool/gexf.ts](extension-src/dataTool/gexf.ts)
- [extension-src/dataTool/index.ts](extension-src/dataTool/index.ts)
- [src/coord/radar/IndicatorAxis.ts](src/coord/radar/IndicatorAxis.ts)
- [src/label/installLabelLayout.ts](src/label/installLabelLayout.ts)
- [src/util/clazz.ts](src/util/clazz.ts)
- [src/util/innerStore.ts](src/util/innerStore.ts)
- [ssr/client/dist/index.js](ssr/client/dist/index.js)
- [ssr/client/dist/index.js.map](ssr/client/dist/index.js.map)
- [ssr/client/src/index.ts](ssr/client/src/index.ts)
- [test/runTest/actions/svg-ssr.json](test/runTest/actions/svg-ssr.json)
- [test/ssr.html](test/ssr.html)
- [test/svg-ssr.html](test/svg-ssr.html)
- [tsconfig.json](tsconfig.json)

</details>



Apache ECharts provides a robust extension system for integrating external coordinate systems and specialized data utilities, alongside a Server-Side Rendering (SSR) capability that enables high-performance initial loads with client-side interactivity through hydration.

## 1. Baidu Map (BMap) Integration

The BMap extension allows ECharts to use Baidu Maps as a coordinate system, enabling the visualization of scatter, lines, and heatmap series over geographic map tiles.

### 1.1 Implementation Architecture
The integration is built upon three core classes:
*   **`BMapModel`**: Manages the configuration for the map, such as `center`, `zoom`, and `mapStyle` [extension-src/bmap/BMapModel.ts:30-41]().
*   **`BMapCoordSys`**: The coordinate system implementation. It handles the conversion between geographic coordinates (`lng`, `lat`) and screen pixels using the BMap `MercatorProjection` [extension-src/bmap/BMapCoordSys.ts:106-125]().
*   **`BMapView`**: Manages the lifecycle of the BMap instance and synchronizes ECharts view updates with map interactions like dragging and zooming [extension-src/bmap/BMapView.ts:34-147]().

### 1.2 Coordinate Conversion and Sync
`BMapCoordSys` implements `dataToPoint` by leveraging the BMap `pointToOverlayPixel` method and accounting for the current map offset [extension-src/bmap/BMapCoordSys.ts:142-157]().

**BMap Integration Data Flow**
```mermaid
graph TD
    subgraph "ECharts Space"
        BMapModel["BMapModel"] -- "holds" --> option["option"]
        BMapView["BMapView"] -- "dispatches" --> bmapRoam["bmapRoam"]
    end

    subgraph "BMap API Space"
        BMapMap["BMap.Map"] -- "renders" --> Tiles["Tiles"]
        BMapOverlay["BMap.Overlay"] -- "contains" --> viewportRoot["viewportRoot"]
    end

    BMapCoordSys["BMapCoordSys"] -- "uses" --> Mercator["BMap.MercatorProjection"]
    BMapCoordSys -- "converts" --> dataToPoint["dataToPoint"]
    BMapView -- "listens" --> moving["moving/zoomend"]
    moving -- "triggers" --> dispatchAction["api.dispatchAction"]
```
Sources: [extension-src/bmap/BMapCoordSys.ts:106-125](), [extension-src/bmap/BMapView.ts:78-88](), [extension-src/bmap/BMapModel.ts:50-59]()

## 2. DataTool Utilities

The `dataTool` extension provides specialized utilities for data preparation and parsing that are not included in the core bundle to keep the library lightweight.

### 2.1 GEXF Parser
The GEXF (Graph Exchange XML Format) parser processes XML-based graph data into a format compatible with ECharts `graph` series.
*   **`parse()`**: The entry point that takes an XML string or DOM and returns an object containing `nodes` and `links` [dist/extension/dataTool.js:109-134]().
*   **Attribute Mapping**: Supports mapping GEXF attributes (integer, float, boolean) to node attributes [dist/extension/dataTool.js:181-198]().
*   **Visual Mapping**: Parses `viz:color`, `viz:size`, and `viz:position` tags to populate `itemStyle`, `symbolSize`, and spatial coordinates [dist/extension/dataTool.js:160-170]().

### 2.2 Boxplot Preparation
`prepareBoxplotData` is a helper function that transforms a raw array of numbers into the statistical values required for a boxplot (lower, Q1, median, Q3, upper) and identifies outliers.

Sources: [dist/extension/dataTool.js:109-134](), [dist/extension/dataTool.js.map:1]()

## 3. Server-Side Rendering (SSR)

ECharts supports SSR by rendering charts to SVG strings on the server. To maintain interactivity (tooltips, legend toggling) on the client, a hydration process is used [test/ssr.html:66-74]().

### 3.1 Server-Side Generation
To enable SSR, the chart must be initialized with the `ssr: true` option and use the `svg` renderer [test/ssr.html:69-74]().
*   **`renderToSVGString()`**: This method produces the final SVG markup.
*   **Metadata Injection**: During rendering, ECharts injects metadata into SVG elements via attributes like `ecmeta_series_index`, `ecmeta_data_index`, and `ecmeta_ssr_type` [src/util/innerStore.ts:32-57]().

### 3.2 Client-Side Hydration
The `ssrClient` library provides the `hydrate` function to attach event listeners to the static SVG.

**SSR Hydration Process**
```mermaid
sequenceDiagram
    participant S as Server (Node.js)
    participant C as Client (Browser)
    participant L as ssrClient.hydrate

    S->>S: echarts.init(..., {ssr: true})
    S->>S: chart.setOption(opt)
    S->>C: Send chart.renderToSVGString()
    C->>C: Set innerHTML = svgString
    C->>L: hydrate(dom, { on: { click: ... } })
    Note over L: Scans SVG for ecmeta_* attributes
    L->>C: Attach delegated event listeners
    C->>C: User clicks SVG element
    L->>C: Execute callback with seriesIndex/dataIndex
```
Sources: [test/ssr.html:116-152](), [ssr/client/dist/index.js]()

### 3.3 Metadata Schema
The following attributes are used by the `ssrClient` to reconstruct the context of an interaction:

| Attribute | Description | Code Reference |
| :--- | :--- | :--- |
| `ecmeta_ssr_type` | Type of item ('chart' or 'legend') | [src/util/innerStore.ts:32-40]() |
| `ecmeta_series_index` | Index of the series in the model | [src/util/innerStore.ts:32-36]() |
| `ecmeta_data_index` | Index of the data point within the series | [src/util/innerStore.ts:32-33]() |

Sources: [src/util/innerStore.ts:32-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/echarts.common.js](dist/echarts.common.js)
- [dist/echarts.common.js.map](dist/echarts.common.js.map)
- [dist/echarts.common.min.js](dist/echarts.common.min.js)
- [dist/echarts.js](dist/echarts.js)
- [dist/echarts.js.map](dist/echarts.js.map)
- [dist/echarts.min.js](dist/echarts.min.js)
- [dist/echarts.simple.js](dist/echarts.simple.js)
- [dist/echarts.simple.js.map](dist/echarts.simple.js.map)
- [dist/echarts.simple.min.js](dist/echarts.simple.min.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/chart/bar/BarView.ts](src/chart/bar/BarView.ts)
- [src/chart/helper/createSeriesData.ts](src/chart/helper/createSeriesData.ts)
- [src/chart/helper/labelHelper.ts](src/chart/helper/labelHelper.ts)
- [src/core/echarts.ts](src/core/echarts.ts)
- [src/data/DataStore.ts](src/data/DataStore.ts)
- [src/data/SeriesData.ts](src/data/SeriesData.ts)
- [src/data/helper/SeriesDataSchema.ts](src/data/helper/SeriesDataSchema.ts)
- [src/data/helper/createDimensions.ts](src/data/helper/createDimensions.ts)
- [src/data/helper/dataProvider.ts](src/data/helper/dataProvider.ts)
- [src/data/helper/dataStackHelper.ts](src/data/helper/dataStackHelper.ts)
- [src/data/helper/dimensionHelper.ts](src/data/helper/dimensionHelper.ts)
- [src/data/helper/sourceManager.ts](src/data/helper/sourceManager.ts)
- [src/echarts.ts](src/echarts.ts)
- [src/model/Global.ts](src/model/Global.ts)
- [src/model/OptionManager.ts](src/model/OptionManager.ts)
- [src/model/mixin/dataFormat.ts](src/model/mixin/dataFormat.ts)
- [src/util/graphic.ts](src/util/graphic.ts)
- [src/util/model.ts](src/util/model.ts)
- [src/util/states.ts](src/util/states.ts)
- [src/util/types.ts](src/util/types.ts)
- [test/bar-race.html](test/bar-race.html)
- [test/line-sampling.html](test/line-sampling.html)
- [test/option-replaceMerge.html](test/option-replaceMerge.html)
- [test/runTest/actions/line-sampling.json](test/runTest/actions/line-sampling.json)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts essential for navigating the Apache ECharts repository.

## Core Architectural Entities

### GlobalModel
The `GlobalModel` is the central state container for an ECharts instance. It holds the entire configuration tree and provides methods to query components and series. It acts as the "Source of Truth" for the chart's state at any given point in time.
*   **Implementation:** Referenced in [src/core/echarts.ts:44-44]().
*   **Key Role:** Manages the lifecycle of component and series instances.

### SeriesModel
A specialized model representing a single data series (e.g., one line in a line chart, one set of bars). It encapsulates series-specific data, visual properties, and coordinate system references.
*   **Implementation:** Referenced in [src/util/types.ts:33-33]().

### ExtensionAPI
A restricted API surface provided to components and charts to interact with the core engine without exposing internal private methods of the ECharts instance.
*   **Implementation:** Defined in [src/core/echarts.ts:45-45]().
*   **Usage:** Used by views to dispatch actions or query the current state.

### Scheduler
The coordination engine that manages the execution of data processing and visual encoding tasks. It handles the pipeline of "Processors" and "Visuals" across multiple frames to maintain UI responsiveness.
*   **Implementation:** [src/core/echarts.ts:90-90]().

Sources: [src/core/echarts.ts:44-90](), [src/util/types.ts:33-33]()

---

## Data and Visualization Terms

### SeriesData
The primary data structure used within ECharts to hold processed data for a series. It provides high-performance access to dimensions and handles data-to-visual mapping.
*   **Implementation:** [src/util/types.ts:36-36]().

### Payload
An object describing a user interaction or an API call (e.g., `highlight`, `select`, `zoom`). It is passed to `dispatchAction` to trigger state changes.
*   **Structure:** [src/util/types.ts:170-177]().

### ECElement
An extension of the ZRender `Element` class. It includes ECharts-specific properties for interaction states like `hoverState` (normal, blur, emphasis) and `selected`.
*   **Definition:** [src/util/types.ts:121-158]().

### ZRender
The underlying 2D canvas/SVG graphic library developed by the same team. ECharts uses ZRender for all low-level rendering, event handling, and animation.
*   **Dependency:** [package.json:77-77]().

Sources: [package.json:77-77](), [src/util/types.ts:36-177]()

---

## System State Diagram: Data to Code Mapping

The following diagram illustrates how natural language chart concepts map to specific classes and data structures in the ECharts source code.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Option"]
        B["Chart Data"]
        C["Interaction"]
    end

    subgraph "Code Entity Space"
        A --> D["ECUnitOption [src/util/types.ts]"]
        D --> E["GlobalModel [src/core/echarts.ts]"]
        B --> F["SeriesData [src/util/types.ts]"]
        C --> G["Payload [src/util/types.ts]"]
        
        E --> H["SeriesModel [src/util/types.ts]"]
        H --> F
        G --> I["ActionHandler [src/core/echarts.ts]"]
    end

    I --> E
    E --> J["ChartView [src/core/echarts.ts]"]
    J --> K["ECElement [src/util/types.ts]"]
```
Sources: [src/util/types.ts:33-177](), [src/core/echarts.ts:44-97]()

---

## Pipeline Priorities

ECharts uses a priority-based system for scheduling tasks. Lower numbers execute first.

| Constant Name | Value | Purpose |
| :--- | :--- | :--- |
| `PRIORITY_PROCESSOR_FILTER` | 1000 | Data filtering (must happen early). |
| `PRIORITY_PROCESSOR_DEFAULT` | 2000 | Standard data processing. |
| `PRIORITY_VISUAL_LAYOUT` | 1000 | Coordinate system and basic layout. |
| `PRIORITY_VISUAL_CHART` | 3000 | Series-specific visual encoding. |
| `PRIORITY_VISUAL_COMPONENT` | 4000 | Component-specific visual encoding. |

Sources: [src/core/echarts.ts:168-177]()

---

## Interaction and States

### Emphasis / Blur / Select
These are the three primary interactive states for any graphic element (`ECElement`).
*   **Emphasis:** Triggered on hover (default).
*   **Blur:** Triggered on other elements when one is emphasized (fade out).
*   **Select:** A persistent state triggered by clicking or API calls.
*   **Implementation:** Managed via [src/core/echarts.ts:58-85]().

### HighDown
A jargon term referring to "Highlight" (Emphasis) and "Downplay" (Normal) actions.
*   **Code Pointers:** `isHighDownPayload` [src/core/echarts.ts:66-66](), `handleGlobalMouseOverForHighDown` [src/core/echarts.ts:82-82]().

Sources: [src/core/echarts.ts:58-85]()

---

## Rendering Pipeline Flow

The diagram below shows the data flow from a `setOption` call through the internal models to the final ZRender elements.

**ECharts Update Lifecycle**
```mermaid
sequenceDiagram
    participant U as User
    participant E as ECharts Instance
    participant M as GlobalModel
    participant S as Scheduler
    participant V as ChartView

    U->>E: setOption(option)
    E->>M: reset(option)
    M->>M: create Components & Series
    E->>S: update(ecModel)
    loop Data Pipeline
        S->>S: Run Processors (Filter, Statistic)
        S->>S: Run Visuals (Layout, Encoding)
    end
    S->>V: render(seriesModel, ecModel, api)
    V->>V: Create/Update ECElement
    V->>E: addToZRender(group)
```
Sources: [src/core/echarts.ts:44-90]()

---

## Build and Environment Jargon

### Universal Transition
A system that allows elements to morph between different series types (e.g., a Bar morphing into a Pie piece).
*   **Implementation:** Referenced across transition handlers in [src/core/echarts.ts:58-85]().

### Large Mode
An optimization mode triggered when data volume exceeds a threshold (e.g., `largeThreshold`). It disables individual element interactions to boost performance.
*   **Implementation:** Checked via `pipelineContext.large` in views [src/chart/bar/BarView.ts:166-166]().

### SSR (Server-Side Rendering)
Generating chart snapshots or SVG strings on the server (Node.js) without a full DOM.
*   **Code Pointer:** [package.json:49-49]().

Sources: [package.json:49-49](), [src/chart/bar/BarView.ts:166-166](), [src/core/echarts.ts:58-85]()