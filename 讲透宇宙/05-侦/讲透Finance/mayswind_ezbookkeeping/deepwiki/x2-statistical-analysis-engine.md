<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Statistical Analysis Engine · fetched 2026-11-12 -->

# Statistical Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>



## Purpose and Scope

The Statistical Analysis Engine in ezBookkeeping aggregates and analyzes transaction data to generate financial reports and visualizations. It supports three primary analysis types:
- **Categorical Analysis**: Breaks down transactions by categories, accounts, or tags for a snapshot view over a specified date range [src/stores/statistics.ts:21-30]().
- **Trend Analysis**: Tracks financial flows over time by aggregating data across daily, weekly, monthly, or yearly intervals using `ChartDateAggregationType` [src/stores/statistics.ts:23-26]().
- **Asset Trends**: Monitors account balance histories and overall net worth changes over time using historical asset and liability snapshots via `useStatisticsStore` [src/stores/statistics.ts:24-30]().

This subsystem relies on a multi-layered design where backend aggregations feed into `useStatisticsStore`, which manages query state and data transformation, and platform-specific UI components (`PieChart.vue`, `TrendsBarChart.vue`, `RadarChart.vue`) render the results [src/components/mobile/PieChart.vue:2-40](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114](), [src/components/desktop/RadarChart.vue:1-4]().

Sources: [src/stores/statistics.ts:21-30](), [src/components/mobile/PieChart.vue:2-40](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114](), [src/components/desktop/RadarChart.vue:1-4]()

---

## Architecture and Data Flow

The Statistical Analysis Engine connects the Vue 3 frontend UI, Pinia stores, and backend RESTful APIs. Cross-logic utilities coordinate date calculations and item sorting [src/lib/statistics.ts:29-70](), [src/components/base/PieChartBase.ts:40-100]().

### Diagram: Analysis Engine Data Flow to Code Entities

Title: "Analysis Engine Data Flow to Code Entities"

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CategoricalUI["Categorical Analysis View"]
        TrendUI["Trend Analysis View"]
        AssetUI["Asset Trends Analysis View"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StatsStore["useStatisticsStore src/stores/statistics.ts"]
        PageBase["useStatisticsTransactionPageBase src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        PieBase["usePieChartBase src/components/base/PieChartBase.ts"]
        SortLib["sortStatisticsItems src/lib/statistics.ts"]
        DesktopPieComp["Desktop PieChart src/components/desktop/PieChart.vue"]
        MobileTrendsComp["TrendsBarChart src/components/mobile/TrendsBarChart.vue"]
    end

    CategoricalUI -->|"fetches/mutates"| StatsStore
    TrendUI -->|"uses"| StatsStore
    AssetUI -->|"uses"| StatsStore
    CategoricalUI -->|"uses"| PageBase
    PageBase -->|"uses"| PieBase
    PieBase -->|"computes valid items"| StatsStore
    StatsStore -->|"sorts items via"| SortLib
    StatsStore -->|"passes items to"| DesktopPieComp
    StatsStore -->|"passes items to"| MobileTrendsComp
```

Sources: [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/stores/statistics.ts:181-185](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-82](), [src/components/base/PieChartBase.ts:40-100](), [src/lib/statistics.ts:29-70](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

## Statistical Analysis Types and Calculation Methods

The engine organizes computations around the `StatisticsAnalysisType` enum [src/stores/statistics.ts:21-30](). Each analysis type utilizes specific data structures and aggregation parameters.

| Analysis Type | Enum Identifier | Core Implementation & Models |
| :--- | :--- | :--- |
| **Categorical Analysis** | `StatisticsAnalysisType.CategoricalAnalysis` | Aggregates absolute or relative distribution across categories/accounts [src/views/desktop/statistics/TransactionPage.vue:6](), using categorical overview models and data transformers [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-30](). |
| **Trend Analysis** | `StatisticsAnalysisType.TrendAnalysis` | Computes periodic time-series data grouped by `ChartDateAggregationType` [src/views/desktop/statistics/TransactionPage.vue:7](), using `TransactionTrendsAnalysisData` [src/views/base/statistics/StatisticsTransactionPageBase.ts:28](). |
| **Asset Trends** | `StatisticsAnalysisType.AssetTrends` | Evaluates balance trajectories and net worth changes over time [src/views/desktop/statistics/TransactionPage.vue:8](), using `TransactionAssetTrendsAnalysisData` [src/views/base/statistics/StatisticsTransactionPageBase.ts:29](). |

### 1. Categorical Analysis Calculation
Categorical analysis summarizes transaction records by category or account type within a designated time window. The frontend component (`useStatisticsTransactionPageBase`) and base helpers (`usePieChartBase`) process raw response items, calculate percentage ratios against totals, and apply sorting rules via `sortStatisticsItems` [src/components/base/PieChartBase.ts:52-100](), [src/lib/statistics.ts:29-70](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-82]().

The `useStatisticsStore` [src/stores/statistics.ts:181-185]() manages the state for statistical queries, including `TransactionStatisticsFilter` [src/stores/statistics.ts:159-179](). For categorical analysis, it uses `categoricalChartDateType`, `categoricalChartStartTime`, and `categoricalChartEndTime` to define the date range [src/stores/statistics.ts:162-164](). The `queryChartDataCategory` computed property [src/views/base/statistics/StatisticsTransactionPageBase.ts:84]() determines the specific data type for categorical analysis (e.g., income by primary category, expense by account).

### 2. Trend Analysis Calculation
Trend analysis aggregates amounts over time periods (such as daily, monthly, or yearly) via trend chart base modules. Date range arrays are constructed dynamically using aggregation type definitions, mapping each series value back to the corresponding ECharts or mobile list bucket [src/lib/statistics.ts:97-111](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:79-81]().

The `useStatisticsStore` [src/stores/statistics.ts:181-185]() uses `trendChartType`, `trendChartDateType`, `trendChartStartYearMonth`, and `trendChartEndYearMonth` for trend analysis queries [src/stores/statistics.ts:165-168](). The `trendDateAggregationType` ref [src/views/base/statistics/StatisticsTransactionPageBase.ts:60]() controls how data is aggregated (e.g., by month, quarter, year, or fiscal year) using `ChartDateAggregationType` [src/stores/statistics.ts:26-26]().

### 3. Asset Trends Calculation
Asset trends track the evolution of account balances and net assets over time. The calculation iterates through balance snapshots, adjusts for currency exchange rates, sums asset and liability balances, and feeds the resulting time-series array into visualization components [src/views/base/statistics/StatisticsTransactionPageBase.ts:73-74]().

For asset trends, the `useStatisticsStore` [src/stores/statistics.ts:181-185]() utilizes `assetTrendsChartType`, `assetTrendsChartDateType`, `assetTrendsChartStartTime`, and `assetTrendsChartEndTime` [src/stores/statistics.ts:169-172](). Similar to trend analysis, `assetTrendsDateAggregationType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:61]() determines the aggregation period.

Sources: [src/views/desktop/statistics/TransactionPage.vue:6-9](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/components/base/PieChartBase.ts:52-100](), [src/lib/statistics.ts:29-111](), [src/stores/statistics.ts:159-179](), [src/stores/statistics.ts:181-185]()

---

## Data Transformation and Processing Pipeline

### Diagram: Trend and Asset Processing Pipeline to Code Entities

Title: "Trend and Asset Processing Pipeline to Code Entities"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TrendProc["Trend Data Processing"]
        AssetProc["Asset Trends Processing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RawTrend["TransactionTrendsAnalysisData src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        RawAsset["TransactionAssetTrendsAnalysisData src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        PageBase["useStatisticsTransactionPageBase src/views/base/statistics/StatisticsTransactionPageBase.ts"]
        DateLib["getAllDateRangesByYearMonthRange src/lib/statistics.ts"]
        SortLib["sortStatisticsItems src/lib/statistics.ts"]
        DesktopPie["Desktop PieChart src/components/desktop/PieChart.vue"]
        MobileTrendsBar["TrendsBarChart src/components/mobile/TrendsBarChart.vue"]
    end

    TrendProc --> RawTrend
    AssetProc --> RawAsset
    RawTrend -->|"processed by"| PageBase
    RawAsset -->|"processed by"| PageBase
    PageBase -->|"uses"| DateLib
    PageBase -->|"uses"| SortLib
    PageBase -->|"supplies items"| DesktopPie
    PageBase -->|"supplies items"| MobileTrendsBar
```

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/lib/statistics.ts:29-111](), [src/components/base/PieChartBase.ts:40-100](), [src/components/desktop/PieChart.vue:2-5](), [src/components/mobile/TrendsBarChart.vue:33-114]()

### Core Processing Functions
- `sortStatisticsItems`: Sorts items based on `ChartSortingType` (DisplayOrder, Name, or Amount descending), tying breakers to display orders and localized names [src/lib/statistics.ts:29-70]().
- `getAllDateRangesByYearMonthRange`: Derives date range boundaries for trend and asset computations to establish continuous chart axes [src/lib/statistics.ts:97-111]().
- `usePieChartBase`: Computes valid items, paint percentages, and legend/display mappings for categorical breakdown charts [src/components/base/PieChartBase.ts:40-100]().

Sources: [src/lib/statistics.ts:29-111](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:25-82](), [src/components/base/PieChartBase.ts:40-100]()

---

## Visualization Integration

The presentation layer renders statistical analysis data using platform-specific components:
- **Desktop Pie/Axis Charts**: `PieChart.vue` and `RadarChart.vue` wrap Apache ECharts (`v-chart`), handling series configuration, tooltip formatters, color lookup using `getDisplayColor`, and dynamic layout transformations [src/components/desktop/PieChart.vue:2-194](), [src/components/desktop/RadarChart.vue:1-4]().
- **Mobile Pie & Trends Bar Charts**: Mobile components like `PieChart.vue` and `TrendsBarChart.vue` implement SVG calculations and Framework7 list items with custom CSS progress bars to visualize proportions on mobile devices [src/components/mobile/PieChart.vue:2-40](), [src/components/mobile/TrendsBarChart.vue:33-114]().

Sources: [src/components/desktop/PieChart.vue:2-194](), [src/components/desktop/RadarChart.vue:1-4](), [src/components/mobile/PieChart.vue:2-40](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

