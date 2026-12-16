<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · extra page Table, AG Grid, and Pivot Table Plugins · fetched 2026-11-19 -->

# Table, AG Grid, and Pivot Table Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using-superset/creating-your-first-dashboard.mdx](docs/docs/using-superset/creating-your-first-dashboard.mdx)
- [superset-frontend/packages/superset-ui-chart-controls/src/types.ts](superset-frontend/packages/superset-ui-chart-controls/src/types.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getColorFormatters.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.test.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.test.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/getTotalsMetrics.ts)
- [superset-frontend/packages/superset-ui-chart-controls/src/utils/index.ts](superset-frontend/packages/superset-ui-chart-controls/src/utils/index.ts)
- [superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts](superset-frontend/packages/superset-ui-chart-controls/test/utils/getColorFormatters.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTable/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/consts.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/src/styles/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/externalAPIs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getCellStyle.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getColumnStateSignature.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/getRowBasicColorFormatter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/htmlTextFilterValueGetter.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/reconcileColumnState.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/src/utils/useColDefs.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx](superset-frontend/plugins/plugin-chart-ag-grid-table/test/AgGridTableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getCellStyle.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getColumnStateSignature.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/getRowBasicColorFormatter.test.ts)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts](superset-frontend/plugins/plugin-chart-ag-grid-table/test/utils/useColDefs.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/controlPanel.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/transformProps.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/utilities.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/plugin/utilities.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/PivotTable.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/PivotTable.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/TableRenderers.tsx](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/TableRenderers.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/utilities.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/react-pivottable/utilities.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/src/types.ts](superset-frontend/plugins/plugin-chart-pivot-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/transformProps.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/transformProps.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/utilities.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/plugin/utilities.test.ts)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/tableRenders.test.tsx](superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/tableRenders.test.tsx)
- [superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/utilities.test.ts](superset-frontend/plugins/plugin-chart-pivot-table/test/react-pivottable/utilities.test.ts)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx](superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/hooks/useSticky.tsx](superset-frontend/plugins/plugin-chart-table/src/DataTable/hooks/useSticky.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/DataTable/utils/getScrollBarSize.ts](superset-frontend/plugins/plugin-chart-table/src/DataTable/utils/getScrollBarSize.ts)
- [superset-frontend/plugins/plugin-chart-table/src/Styles.tsx](superset-frontend/plugins/plugin-chart-table/src/Styles.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx](superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts](superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts)
- [superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx](superset-frontend/plugins/plugin-chart-table/src/controlPanel.tsx)
- [superset-frontend/plugins/plugin-chart-table/src/transformProps.ts](superset-frontend/plugins/plugin-chart-table/src/transformProps.ts)
- [superset-frontend/plugins/plugin-chart-table/src/types.ts](superset-frontend/plugins/plugin-chart-table/src/types.ts)
- [superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts](superset-frontend/plugins/plugin-chart-table/src/utils/isEqualColumns.ts)
- [superset-frontend/plugins/plugin-chart-table/test/DataTable/utils/getScrollBarSize.test.ts](superset-frontend/plugins/plugin-chart-table/test/DataTable/utils/getScrollBarSize.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx](superset-frontend/plugins/plugin-chart-table/test/TableChart.test.tsx)
- [superset-frontend/plugins/plugin-chart-table/test/buildQuery.test.ts](superset-frontend/plugins/plugin-chart-table/test/buildQuery.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts](superset-frontend/plugins/plugin-chart-table/test/controlPanel.test.ts)
- [superset-frontend/plugins/plugin-chart-table/test/testData.ts](superset-frontend/plugins/plugin-chart-table/test/testData.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/ConditionalFormattingControl.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopover.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.test.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/FormattingPopoverContent.tsx)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/constants.ts)
- [superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts](superset-frontend/src/explore/components/controls/ConditionalFormattingControl/types.ts)
- [superset/migrations/versions/2026-08-05_00-00_1a27941d5352_restore_pivot_table_percent_display.py](superset/migrations/versions/2026-08-05_00-00_1a27941d5352_restore_pivot_table_percent_display.py)
- [tests/integration_tests/non_additive_totals_tests.py](tests/integration_tests/non_additive_totals_tests.py)

</details>



This page documents the tabular chart visualization plugins in Apache Superset: `plugin-chart-table`, `plugin-chart-ag-grid-table`, and `plugin-chart-pivot-table`. It covers component structure, data transformation pipelines, query construction (`buildQuery`), advanced rendering via `react-table` and AG Grid, and conditional formatting controls.

---

## 1. Standard Table Plugin (`plugin-chart-table`)

The standard table plugin renders tabular data using `react-table` combined with a custom wrapper component `DataTable` supporting client-side pagination, global filtering, column reordering, and sticky headers.

### Core Components and Rendering Pipeline
- **`TableChart.tsx`**: The top-level component that receives transformed properties (`TableChartTransformedProps`), sets up event handlers (such as cross-filtering and sorting), and manages table own state [`superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()`]().
- **`DataTable.tsx`**: Wraps `useTable`, `usePagination`, `useSortBy`, `useGlobalFilter`, `useColumnOrder`, and the custom sticky header hook `useSticky` [`superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()`]().
- **`transformProps.ts`**: Processes raw query responses, handles time formatting via `DateWithFormatter`, computes comparison columns (Main, Comparison, Delta, Percent Difference), and maps number/currency formatters [`superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()`]().

```mermaid
graph TD
    A["TableChartProps"] --> B["transformProps.ts"]
    B --> C["TableChart.tsx"]
    C --> D["DataTable.tsx"]
    D --> E["react-table hooks"]
    E --> F["useSticky.tsx"]
    
    subnames1["Entity Mappings"]
    style A fill:none,stroke:none
    style F fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()`, `superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()`, `superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()`*

---

## 2. AG Grid Table Plugin (`plugin-chart-ag-grid-table`)

The AG Grid table plugin (`plugin-chart-ag-grid-table`) integrates AG Grid enterprise/community features into Superset for high-performance rendering of large datasets, advanced filtering models, and complex column state management.

### Implementation Details
- **`AgGridTableChart.tsx`**: Main component mounting the AG Grid React wrapper.
- **`transformProps.ts`**: Normalizes data records, calculates comparison metrics, and formats values similarly to the standard table plugin but tailored for AG Grid row data models [`superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()`]().
- **`useColDefs.ts`**: Generates column definitions, applying header sanitization, sorting configuration, and conditional cell styles.

```mermaid
graph TD
    A["QueryResponse"] --> B["transformProps.ts"]
    B --> C["AgGridTableChart.tsx"]
    C --> D["useColDefs.ts"]
    D --> E["AG Grid Instance"]
    
    subnames2["Code Entities"]
    style A fill:none,stroke:none
    style E fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()`, `superset-frontend/plugins/plugin-chart-ag-grid-table/src/AgGridTableChart.tsx`*

---

## 3. Pivot Table Plugin (`plugin-chart-pivot-table`)

The pivot table plugin (`plugin-chart-pivot-table`) uses a customized version of `react-pivottable` to construct multidimensional cross-tabulations.

### Key Architectural Elements
- **`PivotTableChart.tsx`**: Manages layout properties, dimensions, aggregators, and container sizing [`superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()`]().
- **Currency-Aware Formatters**: `createCurrencyAwareFormatter` handles `AUTO` currency mode by inspecting aggregator metadata or falling back to API-detected currencies [`superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:122-177()`]().

```mermaid
graph TD
    A["PivotTableProps"] --> B["PivotTableChart.tsx"]
    B --> C["createCurrencyAwareFormatter"]
    C --> D["react-pivottable PivotTable"]
    
    subnames3["Pivot Mapping"]
    style A fill:none,stroke:none
    style D fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()`*

---

## 4. Query Construction Logic (`buildQuery`)

Both table plugins implement a custom `buildQuery` function leveraging `buildQueryContext` from `@superset-ui/core`.

### Query Modes and Post-Processing
- **`QueryMode.Raw`**: Disables time inclusion, querying physical columns directly via `all_columns` [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:49-79()`]().
- **`QueryMode.Aggregate`**: Applies Group By dimensions, metrics, time comparisons, and the percent-metric contribution post-processing rule [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:68-181()`]().
- **Contribution Rule**: `contributionPostProcessing` computes percentage of total values across specified metrics and renames columns with a `%` prefix [`superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:168-175()`]().

```mermaid
graph TD
    A["TableChartFormData"] --> B["buildQuery.ts"]
    B --> C{"QueryMode"}
    C -->|Raw| D["all_columns query"]
    C -->|Aggregate| E["groupby & metrics query"]
    E --> F["contributionPostProcessing"]
    E --> G["timeCompareOperator"]
    
    subnames4["Query Flow"]
    style A fill:none,stroke:none
    style G fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
*Sources: `superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:1-189()`, `superset-frontend/plugins/plugin-chart-ag-grid-table/src/buildQuery.ts:1-183()`*

---

## 5. Conditional Formatting Controls

Conditional formatting configuration is managed through the chart controls subsystem and rendered via popover controls.

### Implementation Summary
- **`getColorFormatters.ts`**: Parses user-defined rules (operators like `None`, `<`, `>`, `==`, etc., bounds, and color schemes) to generate cell-level color formatters.
- **`FormattingPopover.tsx`**: Provides the UI interface in Explore view for specifying thresholds, color gradients, and text styles.

```sources
Sources: 
- superset-frontend/plugins/plugin-chart-table/src/TableChart.tsx:1-242()
- superset-frontend/plugins/plugin-chart-table/src/DataTable/DataTable.tsx:1-149()
- superset-frontend/plugins/plugin-chart-table/src/transformProps.ts:1-210()
- superset-frontend/plugins/plugin-chart-table/src/buildQuery.ts:1-189()
- superset-frontend/plugins/plugin-chart-ag-grid-table/src/transformProps.ts:1-200()
- superset-frontend/plugins/plugin-chart-pivot-table/src/PivotTableChart.tsx:1-227()
```

---

