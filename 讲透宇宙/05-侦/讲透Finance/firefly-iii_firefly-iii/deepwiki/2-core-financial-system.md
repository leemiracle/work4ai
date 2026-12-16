<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 2 Core Financial System · fetched 2026-11-12 -->

# Core Financial System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Chart/CategoryController.php](app/Http/Controllers/Chart/CategoryController.php)
- [app/Http/Controllers/TagController.php](app/Http/Controllers/TagController.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Models/Attachment.php](app/Models/Attachment.php)
- [app/Models/Bill.php](app/Models/Bill.php)
- [app/Models/Budget.php](app/Models/Budget.php)
- [app/Models/BudgetLimit.php](app/Models/BudgetLimit.php)
- [app/Models/Category.php](app/Models/Category.php)
- [app/Models/PiggyBank.php](app/Models/PiggyBank.php)
- [app/Models/PiggyBankEvent.php](app/Models/PiggyBankEvent.php)
- [app/Models/PiggyBankRepetition.php](app/Models/PiggyBankRepetition.php)
- [app/Models/Preference.php](app/Models/Preference.php)
- [app/Models/Rule.php](app/Models/Rule.php)
- [app/Models/RuleGroup.php](app/Models/RuleGroup.php)
- [app/Models/Tag.php](app/Models/Tag.php)
- [app/Models/Transaction.php](app/Models/Transaction.php)
- [app/Models/TransactionCurrency.php](app/Models/TransactionCurrency.php)
- [app/Models/TransactionGroup.php](app/Models/TransactionGroup.php)
- [app/Models/TransactionJournal.php](app/Models/TransactionJournal.php)
- [app/Repositories/Account/AccountRepository.php](app/Repositories/Account/AccountRepository.php)
- [app/Repositories/Account/AccountRepositoryInterface.php](app/Repositories/Account/AccountRepositoryInterface.php)
- [app/Repositories/Bill/BillRepository.php](app/Repositories/Bill/BillRepository.php)
- [app/Repositories/Bill/BillRepositoryInterface.php](app/Repositories/Bill/BillRepositoryInterface.php)
- [app/Repositories/Budget/BudgetRepository.php](app/Repositories/Budget/BudgetRepository.php)
- [app/Repositories/Budget/BudgetRepositoryInterface.php](app/Repositories/Budget/BudgetRepositoryInterface.php)
- [app/Repositories/Category/CategoryRepository.php](app/Repositories/Category/CategoryRepository.php)
- [app/Repositories/Category/CategoryRepositoryInterface.php](app/Repositories/Category/CategoryRepositoryInterface.php)
- [app/Repositories/Journal/JournalRepository.php](app/Repositories/Journal/JournalRepository.php)
- [app/Repositories/Journal/JournalRepositoryInterface.php](app/Repositories/Journal/JournalRepositoryInterface.php)
- [app/Repositories/PiggyBank/PiggyBankRepository.php](app/Repositories/PiggyBank/PiggyBankRepository.php)
- [app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php](app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php)
- [app/Repositories/Tag/TagRepository.php](app/Repositories/Tag/TagRepository.php)
- [app/Repositories/Tag/TagRepositoryInterface.php](app/Repositories/Tag/TagRepositoryInterface.php)
- [app/User.php](app/User.php)

</details>



This page provides an overview of the core financial data model and double-entry bookkeeping implementation in Firefly III. It introduces key financial entities, data flow, and links to the detailed child pages.

For specific details on account types, balance calculations, and services, see [Accounts and Their Types](#2.1). For transaction journal structures, groups, and validation, see [Transactions and Journals](#2.2). For budgets, categories, tags, and spending calculations, see [Budgets, Categories, and Tags](#2.3). For multi-currency support, exchange rates, and amount formatting, see [Currencies, Exchange Rates and Amount Handling](#2.4).

## Double-Entry Bookkeeping Implementation

Firefly III implements a double-entry bookkeeping system where each financial transaction is recorded across at least two transactions to ensure accountability and balance. 

### Bridge: Natural Language to Code Entity Space (Transactions)

The following diagram maps high-level financial concepts to the concrete Eloquent models used in the codebase.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        TG["TransactionGroup"] -- "groups" --> TJ["TransactionJournal"]
        TJ -- "has many" --> T["Transaction"]
        T -- "belongs to" --> A["Account"]
        TJ -- "defines" --> TT["TransactionType"]
    end
    
    subgraph "Natural Language Space"
        Concept1[""A single transfer""] --- TG
        Concept2[""The record of the event""] --- TJ
        Concept3[""The money movement""] --- T
        Concept4[""Where money sits""] --- A
    end
```

Sources:
- [app/Models/TransactionJournal.php:197-220]()
- [app/Models/Transaction.php:1-40]()
- [app/Models/TransactionGroup.php:1-30]()

### Key Financial Entities

The core financial data model revolves around these primary database models:

| Entity | Purpose | Primary Relationships |
|--------|---------|----------------------|
| `TransactionGroup` | Container for related transaction journals (e.g., split transactions) | Has many `TransactionJournal` [app/Models/TransactionGroup.php:1-30]() |
| `TransactionJournal` | Records metadata of a single financial event (description, date, type) | Belongs to `TransactionGroup`, has many `Transaction` [app/Models/TransactionJournal.php:202-215]() |
| `Transaction` | Records specific movement of money (debit/credit) for an account | Belongs to `TransactionJournal` and `Account` [app/Models/Transaction.php:1-40]() |
| `Account` | Represents a financial source or destination (Asset, Expense, Revenue, Liability) | Has many `Transaction` [app/Models/Account.php:147-150]() |
| `TransactionType` | Defines the nature of the journal (Withdrawal, Deposit, Transfer) | Linked via `transaction_type_id` [app/Models/TransactionJournal.php:217-220]() |

Sources:
- [app/Models/Account.php:42-150]()
- [app/Models/TransactionJournal.php:61-220]()

## Core Data Model Architecture

The data model diagram below illustrates how core entities relate to each other, with `TransactionJournal` acting as the central hub linking metadata such as categories, budgets, and tags.

```mermaid
classDiagram
    User "1" -- "*" Account
    User "1" -- "*" TransactionJournal
    User "1" -- "*" TransactionGroup
    TransactionGroup "1" -- "*" TransactionJournal
    TransactionJournal "1" -- "2..*" Transaction
    Account "1" -- "*" Transaction
    TransactionJournal -- "1" TransactionType
    Transaction -- "1" TransactionCurrency
    
    TransactionJournal "*" -- "*" Budget
    TransactionJournal "*" -- "*" Category
    TransactionJournal "*" -- "*" Tag
    TransactionJournal "*" -- "0..1" Bill
    
    class Account {
        +string name
        +int account_type_id
        +bool active
        +string virtual_balance
        +string iban
    }
    
    class Transaction {
        +string amount
        +int account_id
        +int transaction_journal_id
    }
    
    class TransactionJournal {
        +string description
        +Carbon date
        +int transaction_type_id
        +bool completed
    }
```

Sources:
- [app/Models/TransactionJournal.php:61-220]()
- [app/Models/Account.php:52-150]()
- [app/Models/Transaction.php:1-40]()

## Currency Handling

Firefly III supports multi-currency bookkeeping. Every `Transaction` is linked to a `TransactionCurrency` model. 

- **Primary Currency**: Defined globally per user/system preference.
- **Account Currency**: Asset and liability accounts can be restricted to specific currencies [app/Repositories/Account/AccountRepository.php:185-192]().
- **Exchange Rates**: The `ExchangeRateConverter` service handles currency conversion for reporting and budget calculations [app/Repositories/Budget/BudgetRepository.php:76-88]().

For details, see [Currencies, Exchange Rates and Amount Handling](#2.4).

Sources:
- [app/Repositories/Account/AccountRepository.php:185-192]()
- [app/Repositories/Budget/BudgetRepository.php:75-88]()

## Budgeting, Categories, and Tags

Budgets, categories, and tags provide dimensional organization for transaction journals.

### Bridge: Natural Language to Code Entity Space (Categorization)

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        B["Budget"] -- "has" --> BL["BudgetLimit"]
        C["Category"]
        T["Tag"]
    end
    
    subgraph "Natural Language Space"
        L1[""I want to spend $500 on Food""] --- B
        L2[""Specific limit for June""] --- BL
        L3[""Grouped as Groceries""] --- C
        L4[""Marked as #vacation""] --- T
    end
```

- **Budgets & BudgetLimits**: Track spending limits over time [app/Repositories/Budget/BudgetRepository.php:66-136]()
- **Categories**: Classify transaction journals hierarchically or flatly [app/Repositories/Category/CategoryRepository.php:189-193]()
- **Tags**: Apply flexible, many-to-many labels to journals [app/Repositories/Tag/TagRepository.php:111-114]()

For details, see [Budgets, Categories, and Tags](#2.3).

Sources:
- [app/Repositories/Budget/BudgetRepository.php:66-136]()
- [app/Repositories/Category/CategoryRepository.php:189-193]()
- [app/Repositories/Tag/TagRepository.php:111-114]()

## File Attachments and Notes

The system uses Laravel's polymorphic relations (`MorphMany`) to attach notes and file attachments across core financial entities.

- **Attachments**: Managed via the `Attachment` model linked polymorphically to accounts, journals, budgets, bills, categories, and tags [app/Models/TransactionJournal.php:120-123]().
- **Notes**: Managed via the `Note` model, providing long-form text annotations [app/Models/TransactionJournal.php:167-170]().

Sources:
- [app/Models/TransactionJournal.php:120-170]()
- [app/Repositories/Category/CategoryRepository.php:163-176]()
- [app/Repositories/Tag/TagRepository.php:116-128]()

---

