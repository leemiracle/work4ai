<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · extra page ECharts Plugin Family · fetched 2026-11-19 -->

# ECharts Plugin Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/buildQuery.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/controlPanel.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/controlPanel.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/controlPanel.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/controlPanel.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberTotal/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/constants.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/constants.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/sharedControls.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/sharedControls.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/utils.ts](superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/utils.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/BoxPlot/EchartsBoxPlot.tsx](superset-frontend/plugins/plugin-chart-echarts/src/BoxPlot/EchartsBoxPlot.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Funnel/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Funnel/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gantt/EchartsGantt.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Gantt/EchartsGantt.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gantt/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Gantt/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gauge/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Gauge/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Graph/EchartsGraph.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Graph/EchartsGraph.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Heatmap/Heatmap.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Heatmap/Heatmap.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Histogram/Histogram.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Histogram/Histogram.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/EchartsMixedTimeseries.tsx](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/EchartsMixedTimeseries.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Pie/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Pie/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Pie/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sankey/Sankey.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sankey/Sankey.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/EchartsSunburst.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/EchartsSunburst.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/buildQuery.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst1.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst1.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst2.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/Sunburst2.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/thumbnail.png](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/images/thumbnail.png)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/index.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/index.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Area/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Line/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Scatter/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/SmoothLine/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Step/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/TimeseriesLegend.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Tree/EchartsTree.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Tree/EchartsTree.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/EchartsTreemap.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/EchartsTreemap.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/controlPanel.tsx](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/Treemap/types.ts](superset-frontend/plugins/plugin-chart-echarts/src/Treemap/types.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/constants.ts](superset-frontend/plugins/plugin-chart-echarts/src/constants.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx](superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts)
- [superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts](superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/BigNumberPeriodOverPeriod/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/BigNumberPeriodOverPeriod/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/BigNumber/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Funnel/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Funnel/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Gantt/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Gantt/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Gauge/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Gauge/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/EchartsMixedTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/EchartsMixedTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/MixedTimeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Pie/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Pie/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Sunburst/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Sunburst/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/Bar/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/EchartsTimeseries.test.tsx)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Timeseries/transformers.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/Treemap/transformProps.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/Treemap/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/eventHandlers.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/eventHandlers.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/series.test.ts)
- [superset-frontend/plugins/plugin-chart-echarts/test/utils/treeBuilder.test.ts](superset-frontend/plugins/plugin-chart-echarts/test/utils/treeBuilder.test.ts)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigConstants.test.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigConstants.test.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigItem.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/ColumnConfigItem.tsx)
- [superset-frontend/src/explore/components/controls/ColumnConfigControl/constants.tsx](superset-frontend/src/explore/components/controls/ColumnConfigControl/constants.tsx)
- [superset/migrations/versions/2023-12-15_17-58_06dd9ff00fe8_add_percent_calculation_type_funnel_.py](superset/migrations/versions/2023-12-15_17-58_06dd9ff00fe8_add_percent_calculation_type_funnel_.py)

</details>



## Purpose and Scope
This page provides a deep technical dive into `plugin-chart-echarts`, the core family of Apache ECharts-based visualization plugins within Apache Superset (`superset-frontend/plugins/plugin-chart-echarts`). It details the architecture of data transformation pipelines (`transformProps`), data series transformers, BigNumber KPIs, categorical/hierarchical plugins (Pie, Sunburst, Funnel, Treemap, Gauge), event handling for cross-filtering and context menus, and control panel configurations.

---

## 1. Timeseries and Mixed Timeseries Architecture

The timeseries visualization subsystem handles regular, area, step, scatter, and bar timeseries charts, alongside multi-query mixed timeseries (`plugin-chart-echarts/src/Timeseries/` and `plugin-chart-echarts/src/MixedTimeseries/`). 

### Data Transformation Pipeline: `transformProps`
The data transformation pipeline converts raw Superset query responses (`ChartDataResponseResult[]`) and form configuration data (`QueryFormData`) into fully typed ECharts options objects (`EChartsCoreOption`).

```
┌────────────────────────┐       ┌────────────────────────┐
│ ChartProps (FormData,  │       │ Raw Query Data &       │
│ Datasource, QueriesData│──────>│ Label Maps             │
└────────────────────────┘       └────────────────────────>
                                              │
                                              ▼
                                 ┌────────────────────────┐
                                 │ transformProps()       │
                                 │ - Extracts series      │
                                 │ - Resolves axis types  │
                                 │ - Applies formatting   │
                                 └────────────────────────>
                                              │
                                              ▼
                                 ┌────────────────────────┐
                                 │ ECharts Option Object  │
                                 │ (xAxis, yAxis, series) │
                                 └────────────────────────┘
```

The core function `transformProps` coordinates series extraction, metric formattings, forecast processing, annotation overlay mapping, and custom legend generation:
- **Timeseries transformProps:** `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts:1-1751`
- **Mixed Timeseries transformProps:** `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts:140-1071`

### Series Extraction & Transformers
Series extraction utilizes utilities under `superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts` to parse records, sort rows by metric or dimension name, handle temporal dimensions (`DTTM_ALIAS`), and build distinct series identifiers.

Individual series are generated and styled via `transformSeries` (`superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`), which handles:
- Color assignment via `CategoricalColorScale` or time-shift comparison colors (`transformSeries` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`).
- Stacking logic and baseline series allocation (`getBaselineSeriesForStream` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:1-1078`).
- Bar/Line data label positioning and automatic collision prevention layouts (`getAutoBarLabelLayout` in `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts:155-176`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformers.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/series.ts`

---

## 2. BigNumber KPIs

The BigNumber family comprises multiple specialized KPI plugins (`BigNumberViz`, `BigNumberTotal`, `BigNumberWithTrendline`, and `BigNumberPeriodOverPeriod`).

```
┌────────────────────────┐
│ Query Data (Metric,    │
│ Previous Period / Base)│
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ transformProps         │
│ - Format primary value │
│ - Compute delta/ratio  │
│ - Build sparkline data │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ PopKPI / BigNumberViz  │
└────────────────────────>
```

- **BigNumber Single Value & Total:** Calculates scalar metric results, formats them utilizing currency/number formatters, and optionally renders sparklines.
- **Period over Period (`BigNumberPeriodOverPeriod`):** Computes difference ratios between primary metrics and baseline temporal windows, feeding structured delta values into `PopKPI` components (`superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx`).
- **Trendline Integration (`BigNumberWithTrendline`):** Transforms secondary temporal query arrays into lightweight ECharts line/area sparklines bound beneath the primary numeric header.

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberViz.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberWithTrendline/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/BigNumber/BigNumberPeriodOverPeriod/PopKPI.tsx`

---

## 3. Categorical and Hierarchical Plugins

The ECharts plugin family includes specialized visualizations for part-to-whole, hierarchical, and multi-variable structures:

```
                  ┌────────────────────────┐
                  │ Categorical / Tree     │
                  │ Transforms             │
                  └───────────┬────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ Pie / Funnel    │  │ Sunburst /      │  │ Gauge           │
│ Transforms      │  │ Treemap         │  │ Transforms      │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

- **Pie / Donut:** Maps group-by dimensions and metric values into ECharts `pie` series configurations, supporting inner radius configurations for donut variants (`superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts`).
- **Sunburst & Treemap:** Consumes hierarchical tree builders (`superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts`) to structure multi-level grouping arrays into nested ECharts node dictionaries (`superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts`, `superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts`).
- **Funnel:** Formats sequential stage-based datasets into proportional decreasing trapezoidal segments (`superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts`).
- **Gauge:** Transforms single-value metrics against min/max bounds and configured axis split intervals into radial gauge pointer options (`superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/Pie/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Sunburst/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Treemap/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Funnel/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Gauge/transformProps.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/treeBuilder.ts`

---

## 4. Event Handlers and Interactivity

Interactivity within ECharts plugins is handled through registered event callbacks (`superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts`) that bridge native ECharts events (`click`, `contextmenu`, `legendselectchanged`) with Superset's dashboard and cross-filtering layers.

```
┌────────────────────────┐
│ ECharts Instance       │
│ (User Click / Context) │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ eventHandlers.ts       │
│ - parse ECElementEvent │
│ - extract filters      │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ setDataMask /          │
│ onContextMenu Hooks    │
└────────────────────────┘
```

- **Cross-Filtering:** Click events on chart series or category axes extract dimension keys and values, constructing native filter payloads dispatched via `setDataMask`.
- **Context Menus:** Right-click (`contextmenu`) events invoke `onContextMenu` handlers, opening drill-to-detail modals, external URL actions, or cross-filter scoped actions.
- **Legend State Syncing:** Legend toggle actions update internal component state or trigger dashboard-level visibility persistence via `onLegendStateChanged`.

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/utils/eventHandlers.ts`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/EchartsTimeseries.tsx`

---

## 5. Control Panels

Each ECharts plugin defines a modular control panel configuration (`controlPanel.ts` or `controlPanel.tsx`) that dictates the layout of the Explore control sidebar.

```
┌────────────────────────┐
│ Control Panel Schema   │
│ (Sections, Rows, Items)│
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Shared Controls        │
│ (Metrics, Groupby,     │
│ Axis, Legend, Colors)  │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Explore Control        │
│ Container Render       │
└────────────────────────┘
```

- **Section Layouts:** Reusable control sections (`legendSection`, `richTooltipSection`, `seriesOrderSection`) are imported from `superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx` and standard chart-control packages.
- **Conditional Visibility:** Controls utilize runtime inspection functions against `ControlPanelsContainerProps` (e.g., hiding or showing axis title margins based on `orientation` selectors like `OrientationType.Vertical` vs `OrientationType.Horizontal`) (`superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx`).

Sources:
- `superset-frontend/plugins/plugin-chart-echarts/src/controls.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/Regular/Bar/controlPanel.tsx`
- `superset-frontend/plugins/plugin-chart-echarts/src/MixedTimeseries/controlPanel.tsx`

---

