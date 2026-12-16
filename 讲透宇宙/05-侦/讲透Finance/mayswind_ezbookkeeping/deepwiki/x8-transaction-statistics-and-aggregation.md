<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Statistics and Aggregation · fetched 2026-11-12 -->

# Transaction Statistics and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/components/base/TrendsChartBase.ts](src/components/base/TrendsChartBase.ts)
- [src/components/desktop/AxisChart.vue](src/components/desktop/AxisChart.vue)
- [src/components/desktop/MonthlyIncomeAndExpenseChart.vue](src/components/desktop/MonthlyIncomeAndExpenseChart.vue)
- [src/components/desktop/TrendsChart.vue](src/components/desktop/TrendsChart.vue)
- [src/components/mobile/TrendsBarChart.vue](src/components/mobile/TrendsBarChart.vue)
- [src/lib/statistics.ts](src/lib/statistics.ts)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue](src/views/desktop/overview/widgets/NetAssetsTrendWidget.vue)

</details>



## Purpose and Scope

This page documents the technical implementation of transaction statistics calculation, data aggregation, and balance tracking in ezBookkeeping. It covers the backend service logic for database-level aggregation, the frontend store logic for computing monthly and daily totals, and the visualization components that transform raw transaction data into insights such as monthly trends and account balance histories.

For documentation on the general statistics analysis engine, see [3.4.1 Statistical Analysis Engine](). For details on the underlying transaction data structures, see [3.1.2 Transaction Types and Structure]().

Sources: [pkg/services/transactions.go:1-40](), [pkg/api/transactions.go:1-63]()

---

## Overview

Transaction statistics are computed through a multi-layered approach involving database-level filtering, service-layer aggregation, and frontend-side grouping. The system supports three primary types of aggregation:

1. **Total/Count Aggregation**: Simple counts and sums based on filters.
2. **Time-based Aggregation**: Grouping transactions by day or month for list views and calendars.
3. **Balance Reconciliation**: Calculating running balances for specific accounts over time.

### System Data Flow

The diagram below depicts the movement and processing of transaction data between backend and frontend modules, emphasizing the roles of APIs, services, and frontend stores in statistics and aggregation.

```mermaid
graph TD
    subgraph "Backend_Entity_Space"
        TA["api.TransactionsApi"]
        TSER["services.TransactionService"]
    end

    subgraph "Frontend_Entity_Space"
        TSTORE["stores.TransactionStore"]
        SSTORE["stores.StatisticsStore"]
        TCB["components.base.TrendsChartBase"]
        DTC["components.mobile.TrendsBarChart"]
    end

    TA -->|"GetTransactionCount, GetTransactionsByMaxTime, GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"| TSER
    TSER -->|"SQL Aggregation & Retrieval"| TA
    TA -->|"Data Transfer"| TSTORE
    SSTORE -->|"Aggregates Trends & Categoricals"| TCB
    TCB -->|"Provides Chart Data"| DTC
```

Sources: [pkg/api/transactions.go:31-61](), [pkg/services/transactions.go:25-40](), [src/components/base/TrendsChartBase.ts:29-30]()

---

## Transaction Aggregation Logic

### Backend Statistics Calculation

The primary backend aggregation logic resides in `TransactionService` within `pkg/services/transactions.go`.

#### Key Methods:

- **`GetTotalTransactionCountByUid`**: Returns the total count of active transactions for a given user ID by querying the database (`Transaction` table) for non-deleted records. Ensures `uid` validity and applies filters. [pkg/services/transactions.go:43-51]()

- **`GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime`**: Provides an account statement view with running balances tracked. Iterates through transactions in reverse chronological order, modifying an `accumulatedBalance` according to transaction types:
  - `ModifyBalance`: Adjusts `accumulatedBalance` by `RelatedAccountAmount`. [pkg/services/transactions.go:146-147]()
  - `Income`: Adds `Amount`. [pkg/services/transactions.go:148-149]()
  - `Expense`: Subtracts `Amount`. [pkg/services/transactions.go:150-151]()
  - `TransferOut`: Subtracts `Amount`. [pkg/services/transactions.go:152-153]()
  - `TransferIn`: Adds `Amount`. [pkg/services/transactions.go:154-155]()
  Tracks `totalInflows`, `totalOutflows`, and assigns opening and closing balances for transactions inside the specified time range. Returns a list of `TransactionWithAccountBalance` objects, each coupling a transaction with its associated balances. [pkg/services/transactions.go:107-163]()

- **Balance Modification Logic**: Special handling of transactions with type `TRANSACTION_DB_TYPE_MODIFY_BALANCE` as manual balance adjustments, differentially accounted for asset or liability categories while tallying inflows/outflows. [pkg/services/transactions.go:146-147]()

- **Transaction Count Handler (API)**: The `TransactionCountHandler` in `TransactionsApi` receives REST requests, resolves account/category filters with hierarchy expansion, parses tag filters, and calls service layer methods to return counts. [pkg/api/transactions.go:65-114]()

#### Transaction Types and Constants
- The database transaction types (`TransactionDbType`) determine aggregation directions and balance operation logic, including `TRANSACTION_DB_TYPE_INCOME`, `TRANSACTION_DB_TYPE_EXPENSE`, `TRANSACTION_DB_TYPE_TRANSFER_IN`, and `TRANSACTION_DB_TYPE_TRANSFER_OUT`. [pkg/models/transaction.go:54-64]()
- Amount boundaries are enforced using constants like `MinimumTransactionAmount` and `MaximumTransactionAmount`. [pkg/models/transaction.go:14-15]()

Sources: [pkg/services/transactions.go:25-176](), [pkg/api/transactions.go:65-114](), [pkg/models/transaction.go:14-15, 54-64]()

### Frontend Data Aggregation

On the frontend, complex aggregation and presentation logic resides in associated helper libraries like `src/lib/statistics.ts`.

- **Trends Analysis Data Model**: Uses data structures to represent grouped data across aggregated date ranges (year, month, quarter, day), supporting flexible date aggregation types. [src/lib/statistics.ts:72-111]()
- **Aggregation Modes Supported**: Yearly, quarterly, monthly, daily grouping enabled through enumerations like `ChartDateAggregationType` and aggregate types via `ChartDataAggregationType`. [src/lib/statistics.ts:102-110]()
- **Sorting and Filtering**: Sorting logic handles display orders, names, and aggregate values via `sortStatisticsItems`. [src/lib/statistics.ts:29-70]()

Sources: [src/lib/statistics.ts:29-111](), [src/components/base/TrendsChartBase.ts:114-137]()

---

## Statistical Visualization

### Trends and Comparison

Visualization components enable advanced insights into completed statistics:

- **Period-over-Period Comparisons**: Chart components support enhanced visualization by computing relative data across corresponding past periods using utility `getDateRangeKeyWithYearOffset` for key mapping. [src/lib/statistics.ts:113-127]()
- **Chart Display Options**: Supports multiple chart types and aggregation parameters. The charts support stacking, sorting, and display of additional tooltip information for deeper analysis. [src/components/base/TrendsChartBase.ts:49-66]()
- **Mobile Visualization**: The mobile version uses `TrendsBarChart.vue` which renders progress bar style summaries and supports stacked/non-stacked representations along with legend toggling for detailed data breakdown by period. [src/components/mobile/TrendsBarChart.vue:33-114]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TRENDS["TrendsAndHistory"]
        COMPARISON["YearOverYearComparison"]
        BAL_RECON["BalanceReconciliation"]
    end

    subgraph "Code_Entity_Space"
        WTAD["models.YearMonthItems"]
        YOY["lib.statistics.getDateRangeKeyWithYearOffset"]
        TS_RECON["services.TransactionService.GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime"]
    end

    TRENDS -->|"modeled by"| WTAD
    COMPARISON -->|"controlled by"| YOY
    BAL_RECON -->|"calculated by"| TS_RECON
```

Sources: [src/lib/statistics.ts:113-127](), [src/components/base/TrendsChartBase.ts:49-66](), [src/components/mobile/TrendsBarChart.vue:33-114](), [pkg/services/transactions.go:107-129]()

---

## Technical Implementation Details

### Key Entities and Models

| Entity | Location | Description |
| --- | --- | --- |
| `TransactionService` | `pkg/services/transactions.go` | Core backend service handling filtering, aggregation, and balance calculations for transactions. Provides high-level methods to retrieve counts and detailed statements. [pkg/services/transactions.go:25-40]() |
| `TransactionWithAccountBalance` | `pkg/models/transaction.go` | An extension of the `Transaction` model; adds fields `AccountOpeningBalance` and `AccountClosingBalance` representing the account running balance at each transaction time point. [pkg/models/transaction.go:151-156]() |
| `TransactionsApi` | `pkg/api/transactions.go` | HTTP API layer exposing endpoints for transaction counts and listings with filtering criteria to the frontend and external clients. Coordinates with services and data stores to aggregate information. [pkg/api/transactions.go:32-63]() |

Sources: [pkg/services/transactions.go:25-40](), [pkg/models/transaction.go:151-156](), [pkg/api/transactions.go:32-63]()

### Aggregation Constants and Utilities

- **Pagination Management**: Backend logic paginates transaction queries using constants like `pageCountForLoadTransactionAmounts = 1000` [pkg/services/transactions.go:22]() and `pageCountForAccountStatement = 1000` [pkg/api/transactions.go:29]() to optimize memory usage and performance when iterating over large transaction datasets.
- **Transaction Type Constants**: Transaction types such as `TRANSACTION_DB_TYPE_INCOME` and `TRANSACTION_DB_TYPE_EXPENSE` control the direction (+/-) of changes in balances and aggregations. [pkg/models/transaction.go:59-64]()
- **Amount Limits**: The system enforces bounds on transaction amounts using `MinimumTransactionAmount` and `MaximumTransactionAmount` constants to safeguard arithmetic operations. [pkg/models/transaction.go:14-15]()

Sources: [pkg/services/transactions.go:22](), [pkg/api/transactions.go:29-30](), [pkg/models/transaction.go:14-15, 59-64]()

### Error Handling in Statistics and Aggregation

The system defines several specialized error codes to ensure validity of transaction aggregation and integrity:

- **`ErrTransactionTypeInvalid`**: Raised when an invalid or unrecognized transaction type appears during balance calculations, preventing invalid arithmetic. [pkg/errs/transaction.go:9]()
- **`ErrBalanceModificationTransactionCannotModifyTime`**: Prevents users from changing the time of manual balance adjustment transactions, which would invalidate temporal aggregations and cumulative balances. [pkg/errs/transaction.go:36]()
- **`ErrTransactionIdInvalid`**: Used when transaction IDs passed for aggregation or filtering are malformed or missing. [pkg/errs/transaction.go:7]()

These errors are propagated through service methods and returned to API handlers for frontend consumption and user notification.

Sources: [pkg/errs/transaction.go:7-40]()

---

# Summary

The Transaction Statistics and Aggregation functionality in ezBookkeeping is a sophisticated system combining backend database queries and aggregation logic with frontend stores and visualization components. The backend provides high-fidelity balance tracking and transaction summarization via `TransactionService`. The frontend computes categorized and time-trended aggregates and renders them with advanced charting components, enabling users to visualize their financial behaviors over different periods and categories precisely and interactively.

---

# Additional Mermaid Diagram Mapping Natural Language Terms to Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AGG["AggregationAndSummaries"]
        BAL["BalanceTracking"]
        FILTER["FilteringByCategoryOrAccount"]
        VISUAL["VisualizationAndCharts"]
    end

    subgraph "Code_Entity_Space"
        TS["services.TransactionService"]
        TAPI["api.TransactionsApi"]
        TRANSMOD["models.TransactionWithAccountBalance"]
        TRENDCHART["components.mobile.TrendsBarChart"]
    end

    AGG -->|"Implemented by"| TS
    BAL -->|"Modeled by"| TRANSMOD
    FILTER -->|"Handled in"| TAPI
    VISUAL -->|"Rendered by"| TRENDCHART
```

Sources: [pkg/services/transactions.go:25-40](), [pkg/api/transactions.go:32-63](), [pkg/models/transaction.go:151-156](), [src/components/mobile/TrendsBarChart.vue:33-114]()

---

# Key References Summary

- `TransactionService` backend methods manage SQL aggregation and balance reconciliation. [pkg/services/transactions.go:25-40]()
- `TransactionsApi` processes API requests and coordinates service calls. [pkg/api/transactions.go:32-63]()
- Frontend chart components like `TrendsBarChart.vue` visualize processed data with configurable aggregation and comparison features. [src/components/mobile/TrendsBarChart.vue:33-114]()
- Data models in `pkg/models/transaction.go` define transaction types and enriched structures including balance calculations. [pkg/models/transaction.go:54-64]()

Sources: [pkg/services/transactions.go:25-40](), [pkg/api/transactions.go:32-63](), [src/components/mobile/TrendsBarChart.vue:33-114](), [pkg/models/transaction.go:54-64]()

---

