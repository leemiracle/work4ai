<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 5 Banking and Financial Management · fetched 2026-11-17 -->

# Banking and Financial Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Banking/Accounts.php](app/Http/Controllers/Banking/Accounts.php)
- [app/Http/Controllers/Settings/Currencies.php](app/Http/Controllers/Settings/Currencies.php)
- [app/Http/Controllers/Settings/Taxes.php](app/Http/Controllers/Settings/Taxes.php)
- [app/Models/Banking/Account.php](app/Models/Banking/Account.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Models/Setting/Currency.php](app/Models/Setting/Currency.php)
- [app/Models/Setting/Tax.php](app/Models/Setting/Tax.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [resources/assets/js/views/banking/accounts.js](resources/assets/js/views/banking/accounts.js)
- [resources/assets/js/views/settings/currencies.js](resources/assets/js/views/settings/currencies.js)
- [resources/assets/js/views/settings/taxes.js](resources/assets/js/views/settings/taxes.js)
- [resources/lang/en-GB/accounts.php](resources/lang/en-GB/accounts.php)
- [resources/lang/en-GB/categories.php](resources/lang/en-GB/categories.php)
- [resources/lang/en-GB/messages.php](resources/lang/en-GB/messages.php)
- [resources/lang/en-GB/taxes.php](resources/lang/en-GB/taxes.php)
- [resources/views/banking/accounts/show.blade.php](resources/views/banking/accounts/show.blade.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [resources/views/settings/currencies/create.blade.php](resources/views/settings/currencies/create.blade.php)
- [resources/views/settings/currencies/edit.blade.php](resources/views/settings/currencies/edit.blade.php)
- [resources/views/settings/taxes/create.blade.php](resources/views/settings/taxes/create.blade.php)
- [resources/views/settings/taxes/edit.blade.php](resources/views/settings/taxes/edit.blade.php)

</details>



## Purpose and Scope

The Banking and Financial Management system in Akaunting provides high-level tools for tracking financial accounts, processing income and expense transactions, executing account transfers, reconciling statements, and handling multi-currency conversions. 

As a parent page, this document provides a high-level overview of the banking subsystem. For deep technical details, implementation specifics, and form workflows, please refer to the child pages:
- [Transaction Management](#5.1)
- [Transfer Management and Controllers](#5.2)
- [Accounts, Reconciliation, and Currencies](#5.3)

Sources:
- [app/Models/Banking/Account.php:11-235]()
- [app/Models/Banking/Transaction.php:18-30]()

## Banking Subsystem Architecture

The banking subsystem centers around financial `Account` entities, which accumulate money movements via `Transaction` models and `Transfer` pairings. These entities interact with `Currency` definitions and link to external `Document` records (such as invoices and bills) for payment tracking.

```mermaid
flowchart TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Account["App\\Models\\Banking\\Account"]
        Transaction["App\\Models\\Banking\\Transaction"]
        Transfer["App\\Models\\Banking\\Transfer"]
        Currency["App\\Models\\Setting\\Currency"]
        Document["App\\Models\\Document\\Document"]
        Controller["App\\Http\\Controllers\\Banking\\Accounts"]
    end

    Controller -->|"manages"| Account
    Account -->|"hasMany"| Transaction
    Account -->|"uses"| Currency
    Transaction -->|"links via document_id"| Document
    Transfer -->|"contains l/r transactions"| Transaction
```
Sources:
- [app/Models/Banking/Account.php:49-67]()
- [app/Models/Banking/Transaction.php:38-57]()
- [app/Http/Controllers/Banking/Accounts.php:17-178]()

## Transaction Management

Transactions represent individual financial movements, encompassing standard incomes, expenses, splits, transfers, and recurring schedules. The `Transaction` model defines eight distinct core types and handles integration with taxes and documents.

For a comprehensive breakdown of the `Transaction` model, its eight transaction variants, document-transaction linkage for payments, `TransactionTax` mechanics, split transactions, and recurring templates, see [Transaction Management](#5.1).

Sources:
- [app/Models/Banking/Transaction.php:18-30]()
- [app/Traits/Transactions.php:10-123]()

## Transfer Management and Controllers

Transfers allow users to move funds between different accounts. The system models a transfer as a paired set of transactions (`expense-transfer` and `income-transfer`) coordinated through the `Transfer` model and handled by dedicated banking controllers and routes.

For details on transfer workflows, multi-currency transfer calculations, controller patterns, and banking routes, see [Transfer Management and Controllers](#5.2).

Sources:
- [app/Models/Banking/Transfer.php]()
- [app/Http/Controllers/Banking/Accounts.php:17-112]()

## Accounts, Reconciliation, and Currencies

Bank and cash accounts maintain balances derived from opening balances and associated transactions. Reconciliations allow users to match system records against bank statements, while the currency system manages exchange rates and formatting rules across all financial calculations.

For details on account balance calculations, the reconciliation workflow view, and currency conversion helpers, see [Accounts, Reconciliation, and Currencies](#5.3).

Sources:
- [app/Models/Banking/Account.php:123-147]()
- [app/Models/Setting/Currency.php:11-46]()

---

