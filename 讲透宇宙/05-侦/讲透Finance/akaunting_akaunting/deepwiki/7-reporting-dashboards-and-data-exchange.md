<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 7 Reporting, Dashboards, and Data Exchange · fetched 2026-11-12 -->

# Reporting, Dashboards, and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Import.php](app/Abstracts/Import.php)
- [app/Abstracts/Listeners/Report.php](app/Abstracts/Listeners/Report.php)
- [app/Abstracts/Report.php](app/Abstracts/Report.php)
- [app/Abstracts/Widget.php](app/Abstracts/Widget.php)
- [app/Events/Import/RowPreparing.php](app/Events/Import/RowPreparing.php)
- [app/Exports/Banking/Transactions.php](app/Exports/Banking/Transactions.php)
- [app/Exports/Common/Items.php](app/Exports/Common/Items.php)
- [app/Exports/Purchases/Vendors.php](app/Exports/Purchases/Vendors.php)
- [app/Exports/Settings/Categories.php](app/Exports/Settings/Categories.php)
- [app/Exports/Settings/Taxes.php](app/Exports/Settings/Taxes.php)
- [app/Http/Controllers/Common/Widgets.php](app/Http/Controllers/Common/Widgets.php)
- [app/Http/Requests/Common/ItemTax.php](app/Http/Requests/Common/ItemTax.php)
- [app/Http/Requests/Common/Widget.php](app/Http/Requests/Common/Widget.php)
- [app/Imports/Banking/Transactions.php](app/Imports/Banking/Transactions.php)
- [app/Imports/Banking/Transfers.php](app/Imports/Banking/Transfers.php)
- [app/Imports/Common/Items.php](app/Imports/Common/Items.php)
- [app/Imports/Common/Sheets/ItemTaxes.php](app/Imports/Common/Sheets/ItemTaxes.php)
- [app/Imports/Common/Sheets/Items.php](app/Imports/Common/Sheets/Items.php)
- [app/Imports/Purchases/Vendors.php](app/Imports/Purchases/Vendors.php)
- [app/Imports/Settings/Categories.php](app/Imports/Settings/Categories.php)
- [app/Imports/Settings/Taxes.php](app/Imports/Settings/Taxes.php)
- [app/Listeners/Report/AddContacts.php](app/Listeners/Report/AddContacts.php)
- [app/Listeners/Update/V31/Version315.php](app/Listeners/Update/V31/Version315.php)
- [app/Reports/ExpenseSummary.php](app/Reports/ExpenseSummary.php)
- [app/Reports/IncomeExpenseSummary.php](app/Reports/IncomeExpenseSummary.php)
- [app/Reports/IncomeSummary.php](app/Reports/IncomeSummary.php)
- [app/Reports/ProfitLoss.php](app/Reports/ProfitLoss.php)
- [app/Reports/TaxSummary.php](app/Reports/TaxSummary.php)
- [app/Traits/Charts.php](app/Traits/Charts.php)
- [app/Traits/DateTime.php](app/Traits/DateTime.php)
- [app/Traits/Import.php](app/Traits/Import.php)
- [app/Traits/SearchString.php](app/Traits/SearchString.php)
- [app/Widgets/AccountBalance.php](app/Widgets/AccountBalance.php)
- [app/Widgets/CashFlow.php](app/Widgets/CashFlow.php)
- [app/Widgets/Currencies.php](app/Widgets/Currencies.php)
- [app/Widgets/ExpensesByCategory.php](app/Widgets/ExpensesByCategory.php)
- [app/Widgets/Payables.php](app/Widgets/Payables.php)
- [app/Widgets/ProfitLoss.php](app/Widgets/ProfitLoss.php)
- [app/Widgets/Receivables.php](app/Widgets/Receivables.php)
- [resources/assets/js/components/AkauntingWidget.vue](resources/assets/js/components/AkauntingWidget.vue)
- [resources/assets/js/views/common/dashboards.js](resources/assets/js/views/common/dashboards.js)
- [resources/lang/en-GB/widgets.php](resources/lang/en-GB/widgets.php)
- [resources/views/common/dashboards/show.blade.php](resources/views/common/dashboards/show.blade.php)
- [resources/views/livewire/menu/notifications.blade.php](resources/views/livewire/menu/notifications.blade.php)
- [resources/views/reports/tax_summary/content/footer.blade.php](resources/views/reports/tax_summary/content/footer.blade.php)
- [resources/views/vendor/apexcharts/script.blade.php](resources/views/vendor/apexcharts/script.blade.php)
- [resources/views/widgets/currencies.blade.php](resources/views/widgets/currencies.blade.php)
- [resources/views/widgets/receivables_payables.blade.php](resources/views/widgets/receivables_payables.blade.php)

</details>



## Purpose and Scope

This section provides a high-level architectural overview of Akaunting's analytics, dashboard visualization, and data exchange subsystems. These components enable users to generate financial statements, monitor business metrics through interactive widgets via Apexcharts, and perform bulk data movement through Excel-based import and export pipelines.

The architecture relies on abstract base classes, event listeners for dynamic filtering, and integration with third-party packages such as `Maatwebsite\Excel` and `akaunting/apexcharts`. 

For deep technical details, refer to the following child pages:
- [Report Engine](#7.1)
- [Dashboards and Widgets](#7.2)
- [Import and Export Pipelines](#7.3)
- [REST API Layer](#7.4)

---

## 7.1 Report Engine

The Report Engine serves as the core analytical framework for generating financial statements, tax summaries, and income/expense breakdowns. At its foundation is the abstract `App\Abstracts\Report` class [app/Abstracts/Report.php:29-30](), which establishes standard properties for financial data aggregation, chart generation (`bar` and `donut`), view resolution, and date range handling.

Concrete report implementations, such as `App\Reports\ProfitLoss` [app/Reports/ProfitLoss.php:14-15]() and `App\Reports\TaxSummary` [app/Reports/TaxSummary.php:14-15](), extend this base class to define specific data queries, table layouts, and custom calculation routines (e.g., gross and net profit computations). Report listeners (`App\Abstracts\Listeners\Report`) [app/Abstracts/Listeners\Report.php:13-14]() subscribe to framework events (`FilterShowing`, `FilterApplying`, `GroupShowing`) to dynamically populate dropdown selections like accounts, categories, and customer lists.

```mermaid
graph TD
    A["Request"] --> B["App\Abstracts\Report"]
    B --> C["App\Reports\ProfitLoss"]
    B --> D["App\Reports\TaxSummary"]
    B --> E["App\Abstracts\Listeners\Report"]
    E --> F["FilterShowing / FilterApplying"]
    C --> G["Data Aggregation & Set Totals"]
    D --> G
```
*Sources: [app/Abstracts/Report.php:29-115](), [app/Reports/ProfitLoss.php:14-48](), [app/Abstracts/Listeners/Report.php:13-38]()*

For complete documentation on report customization, Blade tables, and export options, see [Report Engine](#7.1).

---

## 7.2 Dashboards and Widgets

Akaunting features a customizable dashboard and widget layout system managed by the `Dashboard` and `Widget` Eloquent models. The widget architecture is anchored by the abstract `App\Abstracts\Widget` base class, which standardizes data fetching, setting overrides, and view rendering.

Built-in analytical widgets include `App\Widgets\CashFlow` [app/Widgets/CashFlow.php:13-15]() and `App\Widgets\ExpensesByCategory` [app/Widgets/ExpensesByCategory.php:8-9](), both of which utilize the `App\Traits\Charts` trait [app/Traits/Charts.php:8-9]() to compile dataset values for rendering. On the presentation layer, the Vue component `akaunting-widget` [resources/assets/js/components/AkauntingWidget.vue:101-102]() handles widget creation, inline setting modifications, and modal form validation.

```mermaid
graph TD
    A["Dashboard Model"] --> B["App\Abstracts\Widget"]
    B --> C["App\Widgets\CashFlow"]
    B --> D["App\Widgets\ExpensesByCategory"]
    C --> E["App\Traits\Charts"]
    D --> E
    B --> F["akaunting-widget Vue Component"]
```
*Sources: [app/Abstracts/Widget.php](), [app/Widgets/CashFlow.php:13-38](), [app/Widgets/ExpensesByCategory.php:8-27](), [app/Traits/Charts.php:8-27](), [resources/assets/js/components/AkauntingWidget.vue:1-90]*

For details on configuring widgets, creating custom classes, and handling chart formatters, see [Dashboards and Widgets](#7.2).

---

## 7.3 Import and Export Pipelines

Data exchange functionality relies on robust import and export pipelines built on top of `Maatwebsite\Excel`. The abstract `App\Import` class [app/Abstracts/Import.php:27-28]() implements chunk reading, heading row detection, and row mapping interfaces (`WithChunkReading`, `WithHeadingRow`, `WithMapping`, `ToModel`) [app/Abstracts/Import.php:27-28]().

During imports, the `map()` method [app/Abstracts/Import.php:48-93]() sanitizes row encoding, assigns tenant `company_id` values, resolves creator IDs, and normalizes date formats [app/Abstracts/Import.php:71-86](). Helper traits such as `App\Traits\Import` [app/Traits/Import.php:34-36]() handle complex relational lookups, resolving foreign keys like `account_id`, `category_id`, and `contact_id` from names, emails, or account numbers.

```mermaid
graph TD
    A["Excel Upload File"] --> B["App\Abstracts\Import"]
    B --> C["Maatwebsite\Excel Batching"]
    C --> D["App\Traits\Import Lookup Helpers"]
    D --> E["Database Insertion / Validation"]
```
*Sources: [app/Abstracts/Import.php:27-93](), [app/Traits/Import.php:34-82]*

For deep dives into per-entity importers, sample XLSX generation, date/money normalisation, and background queue notifications, see [Import and Export Pipelines](#7.3).

---

## 7.4 REST API Layer

Akaunting provides a secure REST API layer enabling external applications to interact with core entities such as documents, transactions, contacts, companies, and system settings. Authentication is handled via Laravel Sanctum tokens, ensuring secure multi-tenant request isolation.

Controller endpoints process incoming JSON payloads, validated via dedicated FormRequests, and return transformed data using Eloquent API Resources.

For route definitions, authentication middleware, and resource schemas, see [REST API Layer](#7.4).

---

