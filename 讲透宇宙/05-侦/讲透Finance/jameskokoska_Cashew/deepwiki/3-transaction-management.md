<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 3 Transaction Management · fetched 2026-11-12 -->

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/transactionsListPage.dart](budget/lib/pages/transactionsListPage.dart)
- [budget/lib/widgets/transactionEntries.dart](budget/lib/widgets/transactionEntries.dart)

</details>



This document provides a high-level overview of the transaction management system in the Cashew budget tracking application. It covers the core transaction data model and summarizes how transactions are created, edited, displayed, filtered, and managed across the application.

For detailed information, refer to the child pages:
- [Adding & Editing Transactions](#3.1) — Details on the transaction creation and modification flow in `AddTransactionPage`, amount selection, category selection, and attachments.
- [Special Transaction Types](#3.2) — Covers subscriptions, repetitive, upcoming/overdue, and credit/debt (loan) transactions and their paid-state workflows.
- [Transaction Lists, Search & Filters](#3.3) — Explains the transactions list page, search page, filter system, selection app bar, and entry widgets.

---

## Transaction Data Model

The backbone of transaction management is the `Transaction` table and its associated Drift entity classes defined in the database schema. Each transaction records financial properties such as amount, date, wallet reference, category/subcategory, and specific special types.

```mermaid
classDiagram
    class Transaction {
        +String transactionPk
        +String pairedTransactionFk
        +String name
        +double amount
        +String note
        +String categoryFk
        +String subCategoryFk
        +String walletFk
        +DateTime dateCreated
        +DateTime dateTimeModified
        +bool income
        +TransactionSpecialType type
        +bool paid
    }
```
*Figure: The `Transaction` table entity structure.*

Sources: [budget/lib/database/tables.dart:251-340]()

---

## 3.1 Adding & Editing Transactions

The creation and modification of individual transactions are handled primarily through `AddTransactionPage`. Users input financial amounts, assign categories and subcategories, choose accounts (wallets), attach notes, and manage attachments or related metadata. 

For deep technical details on form state, decimal handling, amount input workflows, and attachment handling, see [Adding & Editing Transactions](#3.1).

Sources: [budget/lib/pages/addTransactionPage.dart:1-100]()

---

## 3.2 Special Transaction Types

Cashew supports specialized financial entries beyond standard income and expenses. These include recurring subscriptions, repetitive transactions, scheduled upcoming/overdue items, and debt/credit loan records. Each type triggers specific recurring workflows and paid-state transitions.

For comprehensive coverage of subscription scheduling, loan tracking, and recurrence logic, see [Special Transaction Types](#3.2).

Sources: [budget/lib/database/tables.dart:44-50]()

---

## 3.3 Transaction Lists, Search & Filters

Transactions are displayed using dynamic container widgets like `TransactionEntries` and rendered within `TransactionsListPage`. Users can perform deep filtering by date, wallet, category, or custom query strings via `TransactionsSearchPage`, and manage multi-selection batch operations using `SelectedTransactionsAppBar`.

```mermaid
graph TD
    A["TransactionsListPage"] --> B["MonthSelector"]
    A --> C["TransactionEntries"]
    C --> D["TransactionEntry"]
    A --> E["TransactionsSearchPage"]
    A --> F["SelectedTransactionsAppBar"]
```
*Figure: Transaction list navigation and display components.*

For full details on list slivers, search mechanics, filter rules, and selection widgets, see [Transaction Lists, Search & Filters](#3.3).

Sources: [budget/lib/pages/transactionsListPage.dart:28-185](), [budget/lib/widgets/transactionEntries.dart:42-127]()

---

