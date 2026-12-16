<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/translations/generated/ar.json](budget/assets/translations/generated/ar.json)
- [budget/assets/translations/generated/bn.json](budget/assets/translations/generated/bn.json)
- [budget/assets/translations/generated/en.json](budget/assets/translations/generated/en.json)
- [budget/assets/translations/generated/fil.json](budget/assets/translations/generated/fil.json)
- [budget/assets/translations/generated/he.json](budget/assets/translations/generated/he.json)
- [budget/assets/translations/generated/id.json](budget/assets/translations/generated/id.json)
- [budget/assets/translations/generated/ja.json](budget/assets/translations/generated/ja.json)
- [budget/assets/translations/generated/ro.json](budget/assets/translations/generated/ro.json)
- [budget/assets/translations/generated/ta.json](budget/assets/translations/generated/ta.json)
- [budget/assets/translations/generated/tr.json](budget/assets/translations/generated/tr.json)
- [budget/assets/translations/generated/uk.json](budget/assets/translations/generated/uk.json)
- [budget/assets/translations/generated/ur.json](budget/assets/translations/generated/ur.json)
- [budget/lib/database/tables.dart](budget/lib/database/tables.dart)
- [budget/lib/functions.dart](budget/lib/functions.dart)
- [budget/lib/main.dart](budget/lib/main.dart)
- [budget/lib/pages/addTransactionPage.dart](budget/lib/pages/addTransactionPage.dart)
- [budget/lib/pages/debugPage.dart](budget/lib/pages/debugPage.dart)
- [budget/lib/pages/settingsPage.dart](budget/lib/pages/settingsPage.dart)
- [budget/lib/struct/defaultPreferences.dart](budget/lib/struct/defaultPreferences.dart)
- [budget/lib/widgets/accountAndBackup.dart](budget/lib/widgets/accountAndBackup.dart)
- [budget/lib/widgets/framework/pageFramework.dart](budget/lib/widgets/framework/pageFramework.dart)
- [budget/lib/widgets/navigationFramework.dart](budget/lib/widgets/navigationFramework.dart)
- [budget/lib/widgets/navigationSidebar.dart](budget/lib/widgets/navigationSidebar.dart)
- [budget/lib/widgets/showChangelog.dart](budget/lib/widgets/showChangelog.dart)
- [budget/pubspec.lock](budget/pubspec.lock)
- [budget/pubspec.yaml](budget/pubspec.yaml)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts utilized across the Cashew budgeting application. It serves as a technical reference linking high-level business logic and user-facing terminology to their precise implementations, database schemas, and class definitions within the codebase.

Sources: [`budget/lib/database/tables.dart:1-50`]()

---

## Core Domain Entities

### Wallet (`TransactionWallet`)
A `TransactionWallet` represents a distinct financial account or container holding funds (e.g., checking account, credit card, cash wallet). Wallets manage individual currencies, decimal precision, and initial balances.
- **Code Entity:** `TransactionWallet` table defined in `budget/lib/database/tables.dart`.
- **Related Classes:** Managed via `AccountsPage` and visualized in `WalletDetailsPage`.

Sources: [`budget/lib/database/tables.dart:1-20`]()

### Objective (`Objective`)
An `Objective` represents a financial target or loan tracked by the user. Objectives are categorized by `ObjectiveType`, supporting savings goals (`ObjectiveType.goal`) and debts/loans (`ObjectiveType.loan`).
- **Code Entity:** `Objective` table and `ObjectiveType` enum.
- **Related Classes:** `AddObjectivePage`, `ObjectivesListPage`.

Sources: [`budget/lib/database/tables.dart:52-56`]()

### Associated Title (`TransactionAssociatedTitle`)
An associated title maps a transaction title string to a specific category or subcategory, enabling automated categorization and matching when new transactions are parsed or entered.
- **Code Entity:** `TransactionAssociatedTitle` table.
- **Related Classes:** `EditAssociatedTitlesPage`.

Sources: [`budget/lib/database/tables.dart:220-225`]()

### Transaction Special Types (`TransactionSpecialType`)
An enum defining specialized behavioral behaviors for transactions beyond standard income and expenses.
- **Values:** `upcoming`, `subscription`, `repetitive`, `credit` (lent/owed), `debt` (borrowed/owe).
- **Code Entity:** `TransactionSpecialType` enum.

Sources: [`budget/lib/database/tables.dart:44-50`]()

### Paid Status (`PaidStatus`)
Tracks whether a scheduled, recurring, or upcoming transaction has been realized or skipped.
- **Values:** `paid`, `notPaid`, `skipped`.
- **Code Entity:** `PaidStatus` enum.

Sources: [`budget/lib/database/tables.dart:67-71`]()

```mermaid
graph TD
    A["NaturalLanguage:Wallet"] --> B["CodeClass:TransactionWallet"]
    C["NaturalLanguage:Goal/Loan"] --> D["CodeClass:Objective"]
    E["NaturalLanguage:Auto-Categorization"] --> F["CodeClass:TransactionAssociatedTitle"]
    G["NaturalLanguage:Recurring/Debt"] --> H["CodeEnum:TransactionSpecialType"]
    
    subgraph "Database Schema Layer"
        B
        D
        F
    end
```
Sources: [`budget/lib/database/tables.dart:44-71`]()

---

## Financial & Budgeting Concepts

### Budget Transaction Filters (`BudgetTransactionFilters`)
Rules that determine which transactions contribute to a budget's calculated spending limit. Filters include exclusions or inclusions for income, debt, balance corrections, and nesting within other budgets or objectives.
- **Code Entity:** `BudgetTransactionFilters` enum and `isFilterSelectedWithDefaults()` utility.

Sources: [`budget/lib/database/tables.dart:76-118`]()

### Balance Correction
A transaction or adjustment mechanism used to reconcile wallet balances with actual bank statements without skewing normal category spending totals. Controlled via `includeBalanceCorrection`.
- **Code Entity:** `BudgetTransactionFilters.includeBalanceCorrection`.

Sources: [`budget/lib/database/tables.dart:83-106`]()

```mermaid
graph TD
    A["Budget Evaluation Logic"] --> B["isFilterSelectedWithDefaults"]
    B --> C["BudgetTransactionFilters.includeIncome"]
    B --> D["BudgetTransactionFilters.includeDebtAndCredit"]
    B --> E["BudgetTransactionFilters.includeBalanceCorrection"]
    
    subgraph "Filtering Rules"
        C
        D
        E
    end
```
Sources: [`budget/lib/database/tables.dart:99-118`]()

---

## Configuration & Architecture Infrastructure

### `appStateSettings`
A global runtime configuration map storing user preferences loaded from local persistence (`SharedPreferences`), controlling themes, feature flags, default wallets, and UI toggles.
- **Code Entity:** `appStateSettings` global variable initialized in `main.dart` with defaults from `getDefaultPreferences()`.

Sources: [`budget/lib/struct/defaultPreferences.dart:16-30`]() [`budget/lib/main.dart:51-57`](), [`budget/lib/struct/settings.dart:1-20`]()

### Drift
The reactive persistence library and Object-Relational Mapping (ORM) framework used for managing the underlying SQLite database, schema migrations, and type-safe query streams.
- **Code Entity:** `drift` package dependency and database instance.

Sources: [`budget/pubspec.yaml:34-37`]() [`budget/lib/database/tables.dart:17-27`]()

### Material You
Google's dynamic color-theming engine (`dynamic_color` / `system_theme`) that extracts color palettes from the host operating system's wallpaper to style the application UI.
- **Code Entity:** `materialYou` configuration flag in `getDefaultPreferences()`.

Sources: [`budget/lib/struct/defaultPreferences.dart:155-156`]() [`budget/lib/main.dart:117-120`]()

```mermaid
graph TD
    A["User Preferences & Flags"] --> B["appStateSettings"]
    C["SQLite Database & ORM"] --> D["Drift Framework"]
    E["Dynamic OS Theming"] --> F["Material You / system_theme"]
    
    subgraph "Infrastructure Layer"
        B
        D
        F
    end
```
Sources: [`budget/pubspec.yaml:34-37`](), [`budget/lib/struct/defaultPreferences.dart:16-30`](), [`budget/lib/main.dart:51-57`]()