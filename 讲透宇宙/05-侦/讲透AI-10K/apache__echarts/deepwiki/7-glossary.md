<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 7 Glossary · fetched 2026-11-19 -->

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