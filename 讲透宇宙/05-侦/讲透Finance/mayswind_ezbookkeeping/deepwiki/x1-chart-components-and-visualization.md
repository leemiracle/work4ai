<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Chart Components and Visualization · fetched 2026-11-12 -->

# Chart Components and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/core/numeral.go](pkg/core/numeral.go)
- [src/components/base/AccountBalanceTrendsChartBase.ts](src/components/base/AccountBalanceTrendsChartBase.ts)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AccountBalanceTrendsChart.vue](src/components/desktop/AccountBalanceTrendsChart.vue)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/CalendarHeatMapChart.vue](src/components/desktop/CalendarHeatMapChart.vue)
- [src/components/desktop/HeatMapChart.vue](src/components/desktop/HeatMapChart.vue)
- [src/components/desktop/HierarchyChart.vue](src/components/desktop/HierarchyChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/AccountBalanceTrendsBarChart.vue](src/components/mobile/AccountBalanceTrendsBarChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/core/numeral.ts](src/core/numeral.ts)
- [src/lib/__tests__/numeral.test.ts](src/lib/__tests__/numeral.test.ts)
- [src/lib/numeral.ts](src/lib/numeral.ts)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)

</details>



This page documents the chart rendering system used in the Statistics subsystem, Insights Explorer, and Account Reconciliation. It covers chart component implementations, rendering techniques (Apache ECharts for desktop vs. SVG/Framework7 UI components for mobile), data transformation pipelines, and integration with the statistics store.

For the statistical analysis engine that generates data for these charts, see page 3.4.1.

---

## Chart Types and Analysis Modes

ezBookkeeping renders charts for multiple analysis types, including categorical analysis, trend analysis, asset trends, and account balance trends, as well as multi-dimensional analysis in the Insights Explorer.

| Analysis Type | Supported Chart Types | Desktop Implementation | Mobile Implementation |
|--------------|----------------------|------------------------|----------------------|
| **Categorical Analysis** | Pie, Bar, Radar, Sankey (Overview only) | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG + Framework7 lists [src/components/mobile/TrendsBarChart.vue:2-27]() |
| **Trend Analysis** | Line, Area, Column, Bubble | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG bars / F7 List [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Asset Trends** | Line, Area, Column | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | SVG bars / F7 List [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Account Balance Trends** | Line, Area, Column, Boxplot, Candlestick | ECharts via `v-chart` [src/components/desktop/AccountBalanceTrendsChart.vue:2-4]() | F7 List + Progress Bars [src/components/mobile/TrendsBarChart.vue:33-114]() |
| **Insights Explorer** | Pie, Radar, Line, Area, Column, Bubble, Heatmap | ECharts via `v-chart` [src/components/desktop/AxisChart.vue:2-4]() | N/A (Desktop only) |

### Chart Type Enum Values

*   `TrendChartType`: `Line` (0), `Area` (1), `Column` (2), `Bubble` (3) [src/components/desktop/TrendsChart.vue:65-68]().
*   `AccountBalanceTrendChartType`: `Line` (0), `Area` (1), `Column` (2), `Boxplot` (3), `Candlestick` (4) [src/components/desktop/AccountBalanceTrendsChart.vue:26-26]().
*   `HierarchyChartDisplayType`: `treemap`, `sunburst` [src/components/desktop/HierarchyChart.vue:27-27]().

Sources: [src/components/desktop/TrendsChart.vue:65-68](), [src/components/desktop/AccountBalanceTrendsChart.vue:26-26](), [src/components/desktop/HierarchyChart.vue:27-27]()

---

## Component Architecture

### Component File Structure

**Desktop Components (ECharts-based):**
*   `src/components/desktop/PieChart.vue` - Pie chart using Apache ECharts.
*   `src/components/desktop/AxisChart.vue` - Multi-purpose component for Line, Area, Column, and Bubble charts [src/components/desktop/AxisChart.vue:1-199]().
*   `src/components/desktop/HeatMapChart.vue` - Heatmap visualization for multi-dimensional data [src/components/desktop/HeatMapChart.vue:1-206]().
*   `src/components/desktop/AccountBalanceTrendsChart.vue` - Specialized trends chart for account balances supporting Boxplot and Candlestick modes [src/components/desktop/AccountBalanceTrendsChart.vue:1-178]().
*   `src/components/desktop/HierarchyChart.vue` - Hierarchical data visualization (Treemap and Sunburst) [src/components/desktop/HierarchyChart.vue:1-215]().
*   `src/components/desktop/TrendsChart.vue` - Wrapper component for `AxisChart` specifically for trends [src/components/desktop/TrendsChart.vue:1-24]().
*   `src/components/desktop/MonthlyIncomeAndExpenseChart.vue` - Chart for monthly income and expense trends [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]().

**Mobile Components (SVG/Native UI):**
*   `src/components/mobile/TrendsBarChart.vue` - Trend visualization using Framework7 lists and progress bars [src/components/mobile/TrendsBarChart.vue:1-128]().

**Shared Base Logic:**
*   `src/components/base/TrendsChartBase.ts` - Date range aggregation and trend processing.
*   `src/components/base/AccountBalanceTrendsChartBase.ts` - Balance history calculations and statistical summaries [src/components/base/AccountBalanceTrendsChartBase.ts:1-161]().

### System Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TrendChart["Trend Chart"]
        AccountBalanceChart["Account Balance Trends Chart"]
        HeatMap["Heat Map Chart"]
        HierarchyView["Hierarchy Chart"]
        MonthlyChart["Monthly Income & Expense Chart"]
    end

    subgraph "CodeEntitySpace"
        DesktopTrends["src/components/desktop/TrendsChart.vue"]
        AxisRenderer["src/components/desktop/AxisChart.vue"]
        AccountBalTrends["src/components/desktop/AccountBalanceTrendsChart.vue"]
        HeatMapComp["src/components/desktop/HeatMapChart.vue"]
        HierarchyComp["src/components/desktop/HierarchyChart.vue"]
        MonthlyComp["src/components/desktop/MonthlyIncomeAndExpenseChart.vue"]
        MobileTrends["src/components/mobile/TrendsBarChart.vue"]
    end

    TrendChart --> DesktopTrends
    DesktopTrends --> AxisRenderer
    TrendChart --> MobileTrends
    AccountBalanceChart --> AccountBalTrends
    HeatMap --> HeatMapComp
    HierarchyView --> HierarchyComp
    MonthlyChart --> MonthlyComp
```
Sources: [src/components/desktop/TrendsChart.vue:1-24](), [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/AccountBalanceTrendsChart.vue:1-178](), [src/components/desktop/HeatMapChart.vue:1-206](), [src/components/desktop/HierarchyChart.vue:1-215](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22](), [src/components/mobile/TrendsBarChart.vue:1-128]()

---

## Data Transformation Pipeline & Sorting

Chart components receive raw statistical data from stores and transform it into rendering-specific structures via base composables and numerical formatters implemented using `BigDecimal` (`[src/core/numeral.ts:1-36]()`, `[src/lib/numeral.ts:1-201]()`).

### Rendering Data Flow

```mermaid
sequenceDiagram
    participant Store as "StatisticsStore"
    participant View as "Desktop/Mobile Page"
    participant Comp as "AxisChart.vue"
    participant Renderer as "v-chart / ECharts Engine"

    Store->>View: "Provide statistics items and Series data"
    View->>Comp: "Pass items and props via Vue props"
    Comp->>Comp: "Normalize BigDecimal values & compute series map"
    Comp->>Renderer: "Bind chartOptions and trigger autoresize render"
```
Sources: [src/components/desktop/AxisChart.vue:1-199](), [src/lib/numeral.ts:1-201]()

### Statistical Data Sorting
The utility function `sortStatisticsItems` handles ordering logic based on `ChartSortingType` (DisplayOrder, Name, or Value) [src/lib/statistics.ts:29-70](). This is used by chart wrappers and list views to ensure consistent presentation across series.

Sources: [src/lib/statistics.ts:29-70]()

---

## Desktop Chart Implementation (ECharts)

Desktop charts leverage Apache ECharts for rich, interactive visualizations via `v-chart` [src/components/desktop/AxisChart.vue:2-4]().

### AxisChart (Line, Area, Column, Bubble)
The `AxisChart.vue` component acts as a multi-purpose wrapper for ECharts axis-based series [src/components/desktop/AxisChart.vue:1-199]().
*   **100% Stacking:** Calculates percentages per category index to normalize the Y-axis when `oneHundredPercentStacked` is enabled [src/components/desktop/AxisChart.vue:185-190]().
*   **Bubble Size:** For bubble charts, `symbolSize` uses dataset values relative to the maximum amount [src/components/desktop/AxisChart.vue:51-51]().
*   **Tooltip Customization:** Formatter functions provide detailed tooltips including period-over-period metrics and custom columns [src/components/desktop/AxisChart.vue:92-94]().

### HeatMap Chart
`HeatMapChart.vue` visualizes values across categories and series on a grid [src/components/desktop/HeatMapChart.vue:87-128]().
*   **Visual Map:** Utilizes continuous color gradients mapped from `minValue` to `maxValue` [src/components/desktop/HeatMapChart.vue:184-196]().
*   **Dynamic Height:** Adjusts container height dynamically based on the number of series [src/components/desktop/HeatMapChart.vue:77-85]().

### Monthly Income and Expense Chart
`MonthlyIncomeAndExpenseChart.vue` displays comparative monthly income and expense trends [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]().
*   **Data Aggregation:** Iterates through `props.data` to populate monthly totals and handle negative/positive scaling for stacked or grouped display [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:100-139]().
*   **Tooltip Formatting:** Formats multi-series tooltips with currency symbols and hidden amount masking [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:145-169]().

Sources: [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/HeatMapChart.vue:77-206](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-169]()

---

## Mobile Chart Implementation

Mobile charts prioritize touch-friendliness using Framework7 list components combined with responsive progress bars.

### TrendsBarChart
`TrendsBarChart.vue` provides categorical and chronological trend items using Framework7 list structures [src/components/mobile/TrendsBarChart.vue:33-114]().
*   **Virtual List Support:** Supports rendering large datasets efficiently via F7 virtual list bindings [src/components/mobile/TrendsBarChart.vue:49-52]().
*   **Multi-Percent Progress Bars:** Renders proportional breakdown bars for series items using `BigDecimal` division calculations [src/components/mobile/TrendsBarChart.vue:74-90]().

Sources: [src/components/mobile/TrendsBarChart.vue:1-128]()

---

## Summary Table: Visualization Components

| Component | Platform | Base Composable | Core Rendering Tech |
|-----------|----------|-----------------|---------------------|
| `TrendsChart` | Desktop | `useTrendsChartBase` | ECharts (line/area/column/bubble) [src/components/desktop/TrendsChart.vue:1-24]() |
| `AxisChart` | Desktop | N/A | ECharts (axis-based series) [src/components/desktop/AxisChart.vue:1-199]() |
| `HeatMapChart` | Desktop | N/A | ECharts (heatmap) [src/components/desktop/HeatMapChart.vue:1-206]() |
| `HierarchyChart` | Desktop | N/A | ECharts (treemap/sunburst) [src/components/desktop/HierarchyChart.vue:1-215]() |
| `MonthlyIncomeAndExpenseChart` | Desktop | N/A | ECharts (bar/line) [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22]() |
| `AccountBalanceTrendsChart` | Desktop | `useAccountBalanceTrendsChartBase` | ECharts (line/area/boxplot/candlestick) [src/components/desktop/AccountBalanceTrendsChart.vue:1-178]() |
| `TrendsBarChart` | Mobile | `useTrendsChartBase` | Framework7 List + Progress Bars [src/components/mobile/TrendsBarChart.vue:1-128]() |

Sources: [src/components/desktop/TrendsChart.vue:1-24](), [src/components/desktop/AxisChart.vue:1-199](), [src/components/desktop/HeatMapChart.vue:1-206](), [src/components/desktop/HierarchyChart.vue:1-215](), [src/components/desktop/MonthlyIncomeAndExpenseChart.vue:1-22](), [src/components/desktop/AccountBalanceTrendsChart.vue:1-178](), [src/components/mobile/TrendsBarChart.vue:1-128]()

---

