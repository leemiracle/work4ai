<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 5 Account Management · fetched 2026-11-12 -->

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/accountsPage.dart](budget/lib/pages/accountsPage.dart)
- [budget/lib/widgets/settingsContainers.dart](budget/lib/widgets/settingsContainers.dart)
- [budget/lib/widgets/walletEntry.dart](budget/lib/widgets/walletEntry.dart)

</details>



Account management in Cashew handles financial accounts (referred to in code and UI as wallets) that serve as containers for all financial transactions, balances, and currency configurations. This page provides a high-level overview of how accounts are created, viewed, managed, and converted across currencies.

This is a parent page. For detailed implementation and operation specifics, refer to the child pages:
- [Account Creation & Editing](#5.1) — Account creation, initial balances, decimal precision, balance correction, transfers, and merging.
- [Account Details & History](#5.2) — Wallet details page, summary views, date-range selections, and transaction histories.
- [Currencies & Exchange Rates](#5.3) — Currency data assets, picker logic, conversion utilities, and exchange rates.

---

## Overview of Account Architecture

Accounts are represented in the database as `TransactionWallet` entities (`[budget/lib/database/tables.dart]()`). Each account maintains attributes such as a unique primary key (`walletPk`), name, color, currency code, decimal precision, and custom ordering index.

```mermaid
---
title: "Account Entity Relationship to System Components"
---
classDiagram
    direction LR
    class TransactionWallet {
        +String walletPk
        +String name
        +String colour
        +String currency
        +int decimals
        +int order
    }
    class AddWalletPage {
        +createOrUpdateWallet()
    }
    class WalletDetailsPage {
        +WatchedWalletDetailsPage
    }
    class AllWallets {
        +list
        +watchAllWalletsWithDetails()
    }
    AddWalletPage --> TransactionWallet : "creates/updates"
    WalletDetailsPage --> TransactionWallet : "displays details"
    AllWallets --> TransactionWallet : "manages state"
```
Sources:
- [budget/lib/database/tables.dart:1-50](budget/lib/database/tables.dart:1-50)
- [budget/lib/pages/addWalletPage.dart:113-131](budget/lib/pages/addWalletPage.dart:113-131)

---

## 5.1 Account Creation & Editing

The creation and modification of accounts are handled through dedicated forms and database routines. Users can set initial balances, choose custom color identifiers, define custom decimal precision, and manage account transfers or merges. 

For complete details on creating accounts, setting initial balances, handling balance corrections, and merging wallets, see [Account Creation & Editing](#5.1).

```mermaid
---
title: "Account Creation Flow to Code Entities"
---
flowchart TD
    A["User Input\n(Name, Currency, Color)"] --> B["AddWalletPage\n[budget/lib/pages/addWalletPage.dart]"]
    B --> C["createTransactionWallet()\n[budget/lib/pages/addWalletPage.dart]"]
    C --> D["database.createOrUpdateWallet()\n[budget/lib/database/tables.dart]"]
    D --> E["correctWalletBalance()\n(if initial balance set)"]
```
Sources:
- [budget/lib/pages/addWalletPage.dart:92-131](budget/lib/pages/addWalletPage.dart:92-131)
- [budget/lib/pages/addWalletPage.dart:264-296](budget/lib/pages/addWalletPage.dart:264-296)

---

## 5.2 Account Details & History

The account details view provides a comprehensive summary of an individual wallet's financial standing, including net totals, income/expense breakdowns, and transaction history filtered specifically to that wallet or a group of wallets sharing the same currency.

For detailed breakdowns of the wallet details page, all-spending summaries, date-range filtering, and transaction lists, see [Account Details & History](#5.2).

```mermaid
---
title: "Wallet Details Component Structure"
---
flowchart TD
    subgraph "UI Layer"
        A["WalletDetailsPage\n[budget/lib/pages/walletDetailsPage.dart]"]
        B["WatchedWalletDetailsPage\n[budget/lib/widgets/walletEntry.dart]"]
    end
    subgraph "Data Layer"
        C["SearchFilters\n[budget/lib/pages/transactionFilters.dart]"]
        D["AllWallets Provider\n[budget/lib/widgets/watchAllWallets.dart]"]
    end
    A --> C
    B --> A
    D --> A
```
Sources:
- [budget/lib/widgets/walletEntry.dart:157-172](budget/lib/widgets/walletEntry.dart:157-172)
- [budget/lib/pages/walletDetailsPage.dart:58-110](budget/lib/pages/walletDetailsPage.dart:58-110)

---

## 5.3 Currencies & Exchange Rates

Cashew supports multi-currency environments by tying each wallet to a specific currency code. The application includes currency data assets, currency picker components, conversion utilities, and dedicated exchange rate management screens.

For details on currency data structures, currency pickers, exchange rate tables, and conversion logic, see [Currencies & Exchange Rates](#5.3).

Sources:
- [budget/lib/pages/addWalletPage.dart:224-263](budget/lib/pages/addWalletPage.dart:224-263)

---

