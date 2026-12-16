<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 3 Core Features · fetched 2026-11-12 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stores/transaction.ts](src/stores/transaction.ts)
- [src/views/base/transactions/TransactionEditPageBase.ts](src/views/base/transactions/TransactionEditPageBase.ts)
- [src/views/base/transactions/TransactionListPageBase.ts](src/views/base/transactions/TransactionListPageBase.ts)
- [src/views/desktop/transactions/ListPage.vue](src/views/desktop/transactions/ListPage.vue)
- [src/views/desktop/transactions/list/dialogs/EditDialog.vue](src/views/desktop/transactions/list/dialogs/EditDialog.vue)
- [src/views/mobile/settings/TextSizeSettingsPage.vue](src/views/mobile/settings/TextSizeSettingsPage.vue)
- [src/views/mobile/transactions/EditPage.vue](src/views/mobile/transactions/EditPage.vue)
- [src/views/mobile/transactions/ListPage.vue](src/views/mobile/transactions/ListPage.vue)

</details>



This page provides a high-level overview of ezBookkeeping's main functional areas: transaction management, account management, category and tag organization, statistics and reporting, the Insights Explorer, and the Overview Dashboard. Each section introduces core concepts and key code entities, with detailed technical documentation available in their respective child pages.

---

## Overview of Core Functional Areas

The application architecture coordinates several primary functional domains to process user input, maintain database states, and deliver financial insights through backend services and frontend views.

Title: "Core Functional Domains to Code Entities Mapping"
```mermaid
graph TB
    subgraph "Core Functional Areas"
        Transactions["TransactionManagement<br/>(TransactionService / TransactionsApi)"]
        Accounts["AccountManagement<br/>(AccountService / AccountsApi)"]
        CategoriesTags["CategoryAndTagManagement<br/>(TransactionCategoryService / TransactionTagService)"]
        Statistics["StatisticsAndReporting<br/>(StatisticsTransactionPageBase.ts)"]
        Insights["InsightsExplorer<br/>(TransactionService custom query)"]
        Dashboard["OverviewDashboard<br/>(OverviewStore / HomePageBase.ts)"]
    end
    
    subgraph "Backend Code Entity Space"
        TxSvc["pkg/services/transactions.go<br/>[TransactionService]"]
        AccSvc["pkg/services/accounts.go<br/>[AccountService]"]
        CatSvc["pkg/services/transaction_categories.go<br/>[TransactionCategoryService]"]
        TagSvc["pkg/services/transaction_tags.go<br/>[TransactionTagService]"]
    end
    
    Transactions --> TxSvc
    Accounts --> AccSvc
    CategoriesTags --> CatSvc
    CategoriesTags --> TagSvc
    Statistics --> TxSvc
    Insights --> TxSvc
```
Sources: [pkg/services/transactions.go:24-40](), [pkg/services/accounts.go:19-35](), [pkg/services/transaction_categories.go:17-50](), [pkg/services/transaction_tags.go:19-50]()

---

## Transaction Management

Transaction management is the central feature of ezBookkeeping, allowing users to record, filter, import, and export financial movements. The subsystem supports four fundamental transaction types: Income, Expense, Transfer, and Modify Balance (`TransactionType`) [pkg/models/transaction.go:19-28](). Business logic is coordinated through `TransactionService` [pkg/services/transactions.go:24-40]() and exposed via REST APIs.

Cross-platform UI components such as desktop list views [src/views/desktop/transactions/ListPage.vue:1-48]() and mobile views [src/views/mobile/transactions/ListPage.vue:1-34]() utilize shared base logic (`TransactionListPageBase.ts`) to manage search queries, date ranges, and pagination [src/views/base/transactions/TransactionListPageBase.ts:81-122](). State management is centralized in `useTransactionsStore` [src/stores/transaction.ts:121-146](). Transaction editing is handled by `EditDialog.vue` for desktop [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89]() and `EditPage.vue` for mobile [src/views/mobile/transactions/EditPage.vue:1-86](), both leveraging `TransactionEditPageBase.ts` [src/views/base/transactions/TransactionEditPageBase.ts:77-114]() for common logic.

For comprehensive documentation on the transaction subsystem, validation rules, the `DoTransaction` pattern, receipt recognition, and templates, see [Transaction Management](#3.1).

Sources: [pkg/services/transactions.go:24-40](), [pkg/models/transaction.go:19-28](), [src/views/desktop/transactions/ListPage.vue:1-48](), [src/views/mobile/transactions/ListPage.vue:1-34](), [src/views/base/transactions/TransactionListPageBase.ts:81-122](), [src/stores/transaction.ts:121-146](), [src/views/desktop/transactions/list/dialogs/EditDialog.vue:1-89](), [src/views/mobile/transactions/EditPage.vue:1-86](), [src/views/base/transactions/TransactionEditPageBase.ts:77-114]()

---

## Account Management

The account subsystem handles multi-currency assets and liabilities, supporting nested hierarchies, balance calculation, and reconciliation statements. Account data persistence and validation are managed by `AccountService` [pkg/services/accounts.go:19-35]().

Users can view account totals, hide accounts, and configure which accounts contribute to net assets via desktop views and mobile views.

For details on account types, balance tracking algorithms, and reconciliation, see [Account Management](#3.2).

Sources: [pkg/services/accounts.go:19-35]()

---

## Category and Tag Management

ezBookkeeping structures transactions using hierarchical categories and multi-valued tags:
- **Categories:** Managed via `TransactionCategoryService`, categories provide parent-child nesting for income, expense, and transfer categorization [pkg/services/transaction_categories.go:17-50](). Desktop and mobile views handle category organization and switching.
- **Tags:** Managed via `TransactionTagService` and organized into tag groups, tags allow flexible multi-label assignment to transactions [pkg/services/transaction_tags.go:19-50](). Tag list and editing features are supported by desktop and mobile components.

For detailed information on category trees, tag indexing, and UI display components, see [Category and Tag Management](#3.3).

Sources: [pkg/services/transaction_categories.go:17-50](), [pkg/services/transaction_tags.go:19-50]()

---

## Statistics and Reporting

Title: "Statistics Engine and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Frontend Code Entity Space"
        PageBase["StatisticsTransactionPageBase.ts"]
        DesktopPie["PieChart.vue / TrendsChart.vue"]
    end
    
    subgraph "Backend Code Entity Space"
        Api["pkg/api/transactions.go<br/>[TransactionsApi]"]
        Svc["pkg/services/transactions.go<br/>[TransactionService]"]
    end
    
    DesktopPie --> PageBase
    PageBase --> Api
    Api --> Svc
```
Sources: [pkg/services/transactions.go:24-40]()

The statistics subsystem aggregates transaction data to deliver categorical analysis, trends, and asset tracking. Calculations are driven by backend query services (`TransactionService`) and rendered using charting libraries across platforms. The `useStatisticsStore` manages the state for statistical data.

For full technical specifications on analysis types, date filters, and chart visualizations, see [Statistics and Reporting](#3.4).

Sources: [pkg/services/transactions.go:24-40]()

---

## Insights Explorer

The Insights Explorer feature empowers users to perform advanced, multi-dimensional transaction analysis using custom query filters, pivot tables, and interactive visualizations. It interfaces directly with `TransactionService` queries (`GetAllSpecifiedTransactions`) to fetch slice-and-dice data sets [pkg/services/transactions.go:79-104](). The `useExplorersStore` manages the state for explorer-related data [src/stores/transaction.ts:10-10]().

For query parameter definitions and data exploration patterns, see [Insights Explorer](#3.5).

Sources: [pkg/services/transactions.go:79-104](), [src/stores/transaction.ts:10-10]()

---

## Overview Dashboard and Widgets

The home dashboard features a customizable widget layout editor supporting account balance summaries, net asset trends, expense rankings, and transaction calendars. Layout configurations are stored persistently in user settings. The `useOverviewStore` manages the state for the overview dashboard [src/stores/transaction.ts:8-8]().

For details on widget catalogs, data requirements, and layout persistence, see [Overview Dashboard and Widgets](#3.6).

Sources: [src/stores/transaction.ts:8-8]()

---

## Summary of Child Pages

For comprehensive technical details, see the following child pages:
- [Transaction Management](#3.1) — Comprehensive documentation of the transaction subsystem, the most important feature of the application
- [Account Management](#3.2) — Document the account system including account types, hierarchies, balance tracking, and reconciliation statements
- [Category and Tag Management](#3.3) — Explain the category hierarchy system, tag/tag-group management, and their use in transaction organization
- [Statistics and Reporting](#3.4) — Overview of the statistics subsystem including categorical analysis, trends, and asset tracking
- [Insights Explorer](#3.5) — Document the Insights Explorer feature for advanced multi-dimensional transaction analysis with custom queries, pivot tables, and chart visualizations
- [Overview Dashboard and Widgets](#3.6) — Document the home/overview dashboard: widget layout editor, widget catalog, and layout persistence

---

