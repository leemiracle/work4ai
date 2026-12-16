<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 2 Database Schema · fetched 2026-11-12 -->

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/database/tables.g.dart](budget/lib/database/tables.g.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



This wiki page provides a high-level overview of the persistent storage architecture in the Cashew budget app. The application utilizes [Drift](https://drift.simonbinder.eu/) (formerly Moor), a reactive persistence library built on top of SQLite, leveraging Dart code generation for type-safe database access [budget/pubspec.yaml:33-35](), [budget/lib/database/tables.dart:28-29]().

Below is the database initialization and startup architecture linking application entry points to the database engine:

Title: "Database Initialization and Drift Engine Architecture"
```mermaid
graph TD
    subgraph NaturalLanguage["System Initialization"]
        AppStart[""App Startup Entry""] --> DBInit[""Database Construction""]
        DBInit --> MigrationCheck[""Schema Version & Migrations""]
    end

    subgraph CodeSpace["Code Entities"]
        AppStart -->|calls| Main[""main() in lib/main.dart""]
        Main -->|invokes| ConstructDb[""constructDb('db') in lib/database/tables.dart""]
        ConstructDb -->|instantiates| FinanceDB[""FinanceDatabase (Drift Engine)""]
        FinanceDB -->|applies| SchemaVer[""schemaVersionGlobal (v46)""]
    end
```

Sources: [budget/lib/main.dart:44-54](), [budget/lib/database/tables.dart:28-29]()

---

## 2.1 Core Financial Entities

The foundational data models of Cashew center around accounts, classifications, ledger records, and spending limits. The primary tables include `Wallets` (`TransactionWallet`), `Transactions`, `Categories` (`TransactionCategory`), and `Budgets`. These entities handle user money flow, categorization, and period limits.

For complete data models, field definitions, and entity relationships, see [Core Financial Entities](#2.1).

Title: "Core Financial Entities Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Financial Concepts"]
        Account["Account/Wallet"] --> Ledger["Transaction Entry"]
        CategoryClass["Category Classification"] --> Ledger
        SpendingBudget["Budget Control"] --> CategoryClass
    end

    subgraph CodeEntitySpace["Drift Table Classes"]
        WalletTable[""$WalletsTable (TransactionWallet)""] --> TxTable[""$TransactionsTable (Transaction)""]
        CategoryTable[""$CategoriesTable (TransactionCategory)""] --> TxTable
        BudgetTable[""$BudgetsTable (Budget)""] --> CategoryLimitTable[""$CategoryBudgetLimitsTable""]
    end
```

Sources: [budget/lib/database/tables.dart:6-388]()

---

## 2.2 Secondary Entities

Beyond primary ledger records, Cashew maintains supplementary tables for financial goals, loan tracking, title autocomplete suggestions, receipt parsing templates, and change audit trails. These include `Objectives` (`Objective`), `AssociatedTitles`, scanner templates, and `DeleteLogs`.

For detailed descriptions of these records and their respective schemas, see [Secondary Entities](#2.2).

Sources: [budget/lib/database/tables.dart:214-248](), [budget/lib/database/tables.dart:394-408](), [budget/lib/database/tables.dart:514-539]()

---

## 2.3 Queries, Migrations & Preview Data

Cashew relies on reactive Drift query streams to update the UI instantly upon database mutations. Schema versioning is managed via `schemaVersionGlobal` [budget/lib/database/tables.dart:28-29]() along with migration paths defined in generated files and `tables.g.dart` [budget/lib/database/tables.g.dart:1-174](). Additionally, the app supports generating mock preview data for testing and onboarding.

For information on reactive query implementation, version migration scripts, and demo data generation, see [Queries, Migrations & Preview Data](#2.3).

Sources: [budget/lib/database/tables.dart:28-29](), [budget/lib/database/tables.g.dart:1-174]()

---

