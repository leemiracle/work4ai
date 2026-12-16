<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 2 Core Systems · fetched 2026-11-19 -->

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

