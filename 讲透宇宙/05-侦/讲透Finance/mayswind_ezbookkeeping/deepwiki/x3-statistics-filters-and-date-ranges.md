<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Statistics Filters and Date Ranges · fetched 2026-11-12 -->

# Statistics Filters and Date Ranges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/base/MonthRangeSelectionBase.ts](src/components/base/MonthRangeSelectionBase.ts)
- [src/components/base/PieChartBase.ts](src/components/base/PieChartBase.ts)
- [src/components/desktop/AccountAndCategorySankeyChart.vue](src/components/desktop/AccountAndCategorySankeyChart.vue)
- [src/components/desktop/MonthRangeSelectionDialog.vue](src/components/desktop/MonthRangeSelectionDialog.vue)
- [src/components/desktop/MonthSelectionDialog.vue](src/components/desktop/MonthSelectionDialog.vue)
- [src/components/desktop/PieChart.vue](src/components/desktop/PieChart.vue)
- [src/components/desktop/RadarChart.vue](src/components/desktop/RadarChart.vue)
- [src/components/mobile/MonthRangeSelectionSheet.vue](src/components/mobile/MonthRangeSelectionSheet.vue)
- [src/components/mobile/MonthSelectionSheet.vue](src/components/mobile/MonthSelectionSheet.vue)
- [src/components/mobile/PieChart.vue](src/components/mobile/PieChart.vue)
- [src/stores/statistics.ts](src/stores/statistics.ts)
- [src/views/base/statistics/StatisticsTransactionPageBase.ts](src/views/base/statistics/StatisticsTransactionPageBase.ts)
- [src/views/desktop/statistics/TransactionPage.vue](src/views/desktop/statistics/TransactionPage.vue)
- [src/views/mobile/statistics/SettingsPage.vue](src/views/mobile/statistics/SettingsPage.vue)
- [src/views/mobile/statistics/TransactionPage.vue](src/views/mobile/statistics/TransactionPage.vue)

</details>



This page documents the filtering, date range selection, and data aggregation systems used in the statistics and analysis features of ezBookkeeping. These systems allow users to control which transactions are included in statistical analyses, how they are filtered by dimensions such as accounts, categories, tags, or amounts, and how they are grouped by time.

For information about the statistical analysis calculations themselves, see [3.4.1 Statistical Analysis Engine](). For chart rendering implementation, see [3.4.2 Chart Components and Visualization]().

---

## Overview

The statistics filtering system provides several primary dimensions of control over financial data:

1. **Analysis Type**: Categorical Analysis, Trend Analysis, or Asset Trends [src/views/desktop/statistics/TransactionPage.vue:5-9](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:69-74]().
2. **Date Ranges**: Define the time period for analysis (e.g., "This Month", "Last Year", custom ranges) [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-78]().
3. **Chart Data Type**: Specific data subsets like Income, Expense, Account Total Assets, etc [src/views/desktop/statistics/TransactionPage.vue:47-56](), [src/views/mobile/statistics/TransactionPage.vue:16-59]().
4. **Sorting & Aggregation**: Control how data is ordered (by amount or name) and grouped over time (by day, month, or year) [src/views/desktop/statistics/TransactionPage.vue:35-46](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:79-81]().

Sources: [src/views/desktop/statistics/TransactionPage.vue:5-46](), [src/views/mobile/statistics/TransactionPage.vue:16-59](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-81]()

---

## Date Range Types and Enumeration

### DateRange Enumeration and Selection State

The system defines predefined date range types and options managed through core datetime definitions and store filters. The `TransactionStatisticsFilter` interface in `src/stores/statistics.ts` [src/stores/statistics.ts:159-179]() tracks date type boundaries (`categoricalChartDateType`, `trendChartDateType`, `assetTrendsChartDateType`) and specific start/end timestamps or year-month identifiers.

Title: "Natural Language to Code Entity Mapping for Date Selection"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DateSelection["Date Selection"]
        TimeSelection["Time Selection"]
        RangeSelection["Range Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        StatisticsTransactionBase["useStatisticsTransactionPageBase"]
        MonthRangeSelectionDialog["MonthRangeSelectionDialog"]
        MonthRangeSelectionSheet["MonthRangeSelectionSheet"]
        StatisticsStore["useStatisticsStore"]
    end

    DateSelection --- StatisticsTransactionBase
    TimeSelection --- StatisticsStore
    RangeSelection --- MonthRangeSelectionDialog
    RangeSelection --- MonthRangeSelectionSheet
```

Sources: [src/stores/statistics.ts:159-179](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:68-133](), [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]()

### Desktop and Mobile Selection Implementation

The statistics UI provides platform-specific components backed by shared composables:
* **Desktop Selection**: Uses `MonthRangeSelectionDialog` [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]() and `MonthSelectionDialog` [src/components/desktop/MonthSelectionDialog.vue:2-23]() for year-month boundaries, interfacing with `useMonthRangeSelectionBase` [src/components/desktop/MonthRangeSelectionDialog.vue:58-59]() to validate and emit range changes.
* **Mobile Selection**: Mirrors month and date range selection logic via mobile dialogs/sheets while utilizing the unified `StatisticsTransactionFilter` state stored in `useStatisticsStore` [src/stores/statistics.ts:181-185]() and exposed through `useStatisticsTransactionPageBase` [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-56]().

Sources: [src/components/desktop/MonthRangeSelectionDialog.vue:2-30](), [src/components/desktop/MonthSelectionDialog.vue:2-23](), [src/stores/statistics.ts:181-185](), [src/views/base/statistics/StatisticsTransactionPageBase.ts:41-56]()

---

## Filter Settings and Component Architecture

Users can configure granular filter criteria across accounts, categories, tags, and amounts.

Title: "Natural Language to Code Entity Mapping for Filter Settings"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AccountFilter["Account Filtering"]
        CategoryFilter["Category Filtering"]
        StatisticsSettings["Statistics Settings"]
        DateRangeFilter["Date Range Filter Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SettingsPage["SettingsPage"]
        TransactionStatisticsFilter["TransactionStatisticsFilter"]
        MonthRangeSelectionDialog["MonthRangeSelectionDialog"]
        StatisticsStore["useStatisticsStore"]
    end

    AccountFilter --- StatisticsStore
    CategoryFilter --- StatisticsStore
    StatisticsSettings --- SettingsPage
    DateRangeFilter --- MonthRangeSelectionDialog
    DateRangeFilter --- TransactionStatisticsFilter
```

Sources: [src/views/mobile/statistics/SettingsPage.vue:1-137](), [src/stores/statistics.ts:137-179](), [src/components/desktop/MonthRangeSelectionDialog.vue:2-30]()

### Filter Management Components & Settings
* **Statistics Settings (`SettingsPage.vue`)**: Manages user defaults for statistics, including default chart data types, default timezone types used for date range boundaries, keyword search matching modes, and default account/category filters [src/views/mobile/statistics/SettingsPage.vue:5-137]().
* **Account and Category Filters**: Stored directly within `TransactionStatisticsFilter` as `filterAccountIds` (`Record<string, boolean>`) and `filterCategoryIds` (`Record<string, boolean>`) [src/stores/statistics.ts:173-174]() to restrict transaction aggregation scopes.
* **Keyword and Match Mode Filtering**: Supports keyword search criteria (`keyword`) and matching behavior (`matchMode`) defined in `src/stores/statistics.ts` [src/stores/statistics.ts:154-155]().

Sources: [src/views/mobile/statistics/SettingsPage.vue:5-137](), [src/stores/statistics.ts:137-179]()

---

## Data Aggregation and Sorting

### Aggregation Types
For Trend Analysis and Asset Trends, data is aggregated at different time granularities using `ChartDateAggregationType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:18-20]().

* **Day**: Granular tracking for daily asset balances and cash flow.
* **Week**: Grouping by calendar weeks.
* **Month**: Standard monthly aggregation for trend analysis.
* **Year**: Long-term financial tracking.

### Sorting Implementation
Categorical data sorting is managed via `ChartSortingType` [src/views/base/statistics/StatisticsTransactionPageBase.ts:17]() which includes ordering by transaction total values or alphabetical names.

Sources: [src/views/base/statistics/StatisticsTransactionPageBase.ts:17-20]()

---

