<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 8 Reports & Dashboard · fetched 2026-11-12 -->

# Reports & Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/index.html](packages/desktop-client/index.html)
- [packages/desktop-client/src/components/reports/ChooseGraph.tsx](packages/desktop-client/src/components/reports/ChooseGraph.tsx)
- [packages/desktop-client/src/components/reports/Overview.tsx](packages/desktop-client/src/components/reports/Overview.tsx)
- [packages/desktop-client/src/components/reports/ReportRouter.tsx](packages/desktop-client/src/components/reports/ReportRouter.tsx)
- [packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx](packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx](packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/LineGraph.tsx](packages/desktop-client/src/components/reports/graphs/LineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx](packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx](packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/showActivity.test.ts](packages/desktop-client/src/components/reports/graphs/showActivity.test.ts)
- [packages/desktop-client/src/components/reports/graphs/showActivity.ts](packages/desktop-client/src/components/reports/graphs/showActivity.ts)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx)
- [packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts](packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts)
- [packages/desktop-client/src/components/settings/Experimental.tsx](packages/desktop-client/src/components/settings/Experimental.tsx)
- [packages/desktop-client/src/hooks/useFeatureFlag.ts](packages/desktop-client/src/hooks/useFeatureFlag.ts)
- [packages/loot-core/src/server/dashboard/app.test.ts](packages/loot-core/src/server/dashboard/app.test.ts)
- [packages/loot-core/src/server/dashboard/app.ts](packages/loot-core/src/server/dashboard/app.ts)
- [packages/loot-core/src/types/models/dashboard.ts](packages/loot-core/src/types/models/dashboard.ts)
- [packages/loot-core/src/types/prefs.ts](packages/loot-core/src/types/prefs.ts)

</details>



Actual Budget provides a robust reporting and visualization system designed to give users deep insights into their financial health. This system is composed of a highly customizable dashboard and a flexible reporting engine that supports both standard financial statements and user-defined custom reports.

The reporting architecture relies on a specialized spreadsheet data layer that executes complex queries against the SQLite database using Actual Query Language (AQL) to generate time-series and grouped data for visualization.

## Dashboard & Widget System

The Dashboard is the primary entry point for financial overview, featuring a customizable grid layout. It uses `react-grid-layout` to allow users to arrange, resize, and configure various "cards" or widgets [packages/desktop-client/src/components/reports/Overview.tsx:4-5]().

*   **Customizable Layout**: Users can create multiple dashboard pages and arrange widgets in a responsive grid. The system calculates layouts for both `desktop` and `mobile` breakpoints [packages/desktop-client/src/components/reports/Overview.tsx:191-207]().
*   **Widget Types**: Supports standard report cards (Net Worth, Cash Flow), specialized cards (Age of Money, Balance Forecast), and utility cards like `MarkdownCard` or `FormulaCard` [packages/desktop-client/src/components/reports/Overview.tsx:57-71]().
*   **Data Persistence**: Dashboard configurations and widget positions are managed via specialized mutations such as `useUpdateDashboardWidgetsMutation` [packages/desktop-client/src/components/reports/Overview.tsx:44-50]().

For details, see [Dashboard & Widget System](#8.1).

## Built-in Reports

Actual includes a suite of standard financial reports that provide immediate value without configuration. These reports are often accessible as full-page views or as summarized cards on the dashboard.

| Report | Purpose |
| :--- | :--- |
| **Net Worth** | Tracks total assets vs. liabilities over time [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx:48-98](). |
| **Cash Flow** | Visualizes income vs. expenses [packages/desktop-client/src/components/reports/reports/CashFlowCard.tsx:1-10](). |
| **Spending** | Breaks down expenditures by category or group [packages/desktop-client/src/components/reports/reports/SpendingCard.tsx:1-10](). |
| **Age of Money** | Calculates how long money stays in your accounts before being spent [packages/desktop-client/src/components/reports/reports/AgeOfMoneyCard.tsx:1-10](). |
| **Balance Forecast** | Projects future account balances based on scheduled transactions [packages/desktop-client/src/components/reports/reports/BalanceForecastCard.tsx:1-10](). |
| **Sankey** | Visualizes the flow of money from income sources through categories [packages/desktop-client/src/components/reports/reports/SankeyCard.tsx:1-10](). |
| **Monte Carlo** | Experimental analysis for retirement and long-term projection [packages/desktop-client/src/components/reports/reports/monte-carlo/MonteCarloCard.tsx:1-10](). |

Many of these reports are currently governed by feature flags in `FeatureFlag` type [packages/loot-core/src/types/prefs.ts:1-15]() and managed via the `useFeatureFlag` hook [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27]().

For details, see [Built-in Reports](#8.2).

## Custom Reports & Data Visualization

The Custom Report builder allows users to create bespoke visualizations by selecting specific date ranges, filtering by categories/accounts, and choosing different grouping methods.

*   **Flexible Querying**: Reports can be grouped by Category, Group, Payee, Account, or Interval [packages/desktop-client/src/components/reports/ChooseGraph.tsx:25-26]().
*   **Visualization Engine**: The `ChooseGraph` component acts as a factory for various graph types including `BarGraph`, `LineGraph`, `DonutGraph`, `AreaGraph`, and `StackedBarGraph` [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-188]().
*   **Tabular Data**: Includes a `ReportTable` for detailed row-by-row analysis of report data [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx:1-20]().
*   **Interactive Drilldown**: Graphs support "show activity" functionality, allowing users to click a data point to see the underlying transactions [packages/desktop-client/src/components/reports/graphs/showActivity.ts:1-20]().

For details, see [Custom Reports & Data Visualization](#8.3).

## System Architecture Diagrams

### Data Flow: From Database to Visualization
The following diagram illustrates how the reporting system bridges the gap between raw SQLite data and the React UI components.

```mermaid
graph TD
    subgraph "Data Layer (loot-core)"
        [sqlite_db] --> [AQL_Engine]
        [dashboard_schema] --> [DashboardHandlers]
    end

    subgraph "Logic Layer (desktop-client)"
        [useReports_Hook] --> [CustomSpreadsheet]
        [useFeatureFlag] --> [ExperimentalFeatures]
    end

    subgraph "UI Layer (React)"
        [ReportRouter] --> [Overview_Dashboard]
        [Overview_Dashboard] --> [ChooseGraph_Factory]
        [ChooseGraph_Factory] --> [Recharts_Components]
    end

    [AQL_Engine] -- "Raw Data" --> [CustomSpreadsheet]
    [CustomSpreadsheet] -- "Transformed Data" --> [ChooseGraph_Factory]
    [DashboardHandlers] -- "Layout State" --> [Overview_Dashboard]
```
**Sources:** [packages/desktop-client/src/components/reports/ReportRouter.tsx:35-271](), [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-213](), [packages/loot-core/src/server/dashboard/app.ts:1-50]()

### Reporting State Management
This diagram shows how user configurations (filters, dates, graph types) and feature flags are managed.

```mermaid
graph LR
    subgraph "Persistence (loot-core)"
        [MetadataPrefs]
        [SyncedPrefs]
        [ServerPrefs]
    end

    subgraph "Hooks (desktop-client)"
        [useSyncedPref] --> [useFeatureFlag]
        [useReports] --> [ReportState]
    end

    subgraph "Components"
        [Experimental.tsx] -- "Toggle Flags" --> [useSyncedPref]
        [ReportRouter] -- "Route Params" --> [useReports]
        [Overview.tsx] -- "Widget Meta" --> [DashboardPageEntity]
    end
```
**Sources:** [packages/loot-core/src/types/prefs.ts:1-179](), [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27](), [packages/desktop-client/src/components/settings/Experimental.tsx:153-225]()

## Technical Components Reference

| Component/File | Role |
| :--- | :--- |
| `Overview.tsx` | Main dashboard controller; manages `react-grid-layout` and widget mapping [packages/desktop-client/src/components/reports/Overview.tsx:111-207](). |
| `ChooseGraph.tsx` | Component factory that renders the appropriate chart based on `graphType` [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-213](). |
| `ReportRouter.tsx` | Handles navigation between different report types and dashboard IDs [packages/desktop-client/src/components/reports/ReportRouter.tsx:35-271](). |
| `NetWorthGraph.tsx` | Specialized implementation for Net Worth visualization using Recharts `Area` [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx:238-255](). |
| `ReportTableRow.tsx` | Renders individual rows in the `ReportTable`, including average calculations and drilldown links [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx:48-96](). |
| `prefs.ts` | Defines `FeatureFlag` and `SyncedPrefs` used to enable/disable specific reports [packages/loot-core/src/types/prefs.ts:1-71](). |

**Sources:**
- [packages/desktop-client/src/components/reports/Overview.tsx]()
- [packages/desktop-client/src/components/reports/ChooseGraph.tsx]()
- [packages/desktop-client/src/components/reports/ReportRouter.tsx]()
- [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx]()
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx]()
- [packages/loot-core/src/types/prefs.ts]()

---

