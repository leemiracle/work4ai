<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Helpers/Collector/Extensions/AccountCollection.php](app/Helpers/Collector/Extensions/AccountCollection.php)
- [app/Helpers/Collector/Extensions/AmountCollection.php](app/Helpers/Collector/Extensions/AmountCollection.php)
- [app/Helpers/Collector/Extensions/CollectorProperties.php](app/Helpers/Collector/Extensions/CollectorProperties.php)
- [app/Helpers/Collector/Extensions/MetaCollection.php](app/Helpers/Collector/Extensions/MetaCollection.php)
- [app/Helpers/Collector/Extensions/TimeCollection.php](app/Helpers/Collector/Extensions/TimeCollection.php)
- [app/Helpers/Collector/GroupCollector.php](app/Helpers/Collector/GroupCollector.php)
- [app/Helpers/Collector/GroupCollectorInterface.php](app/Helpers/Collector/GroupCollectorInterface.php)
- [app/Http/Controllers/Json/AutoCompleteController.php](app/Http/Controllers/Json/AutoCompleteController.php)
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
- [app/Support/Search/OperatorQuerySearch.php](app/Support/Search/OperatorQuerySearch.php)
- [app/User.php](app/User.php)
- [config/search.php](config/search.php)
- [resources/lang/en_US/auth.php](resources/lang/en_US/auth.php)
- [resources/lang/en_US/breadcrumbs.php](resources/lang/en_US/breadcrumbs.php)
- [resources/lang/en_US/components.php](resources/lang/en_US/components.php)
- [resources/lang/en_US/config.php](resources/lang/en_US/config.php)
- [resources/lang/en_US/demo.php](resources/lang/en_US/demo.php)
- [resources/lang/en_US/firefly.php](resources/lang/en_US/firefly.php)
- [resources/lang/en_US/form.php](resources/lang/en_US/form.php)
- [resources/lang/en_US/intro.php](resources/lang/en_US/intro.php)
- [resources/lang/en_US/list.php](resources/lang/en_US/list.php)
- [resources/lang/en_US/pagination.php](resources/lang/en_US/pagination.php)
- [resources/lang/en_US/passwords.php](resources/lang/en_US/passwords.php)
- [resources/lang/en_US/validation.php](resources/lang/en_US/validation.php)
- [routes/api.php](routes/api.php)
- [routes/breadcrumbs.php](routes/breadcrumbs.php)
- [routes/web.php](routes/web.php)

</details>



This wiki page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within Firefly III. It serves as a comprehensive reference for onboarding engineers to understand how financial concepts map directly to code entities.

## Purpose and Scope
The goal of this glossary is to bridge domain-specific personal finance terminology with the underlying PHP classes, database models, helper services, and architectural patterns implemented across the Firefly III codebase.

---

## Core Financial Entities

### Transaction Journal
The `TransactionJournal` is the central pivot for all financial records. While users see "transactions," the database stores a `TransactionJournal` to represent the event (date, description, type) and multiple `Transaction` entries to represent the movement of money between accounts (implementing double-entry bookkeeping).

*   **Implementation**: [app/Models/TransactionJournal.php:54-55]()
*   **Key Relationships**:
    *   `transactions()`: Returns the actual credit/debit rows [app/Models/TransactionJournal.php:212-215]().
    *   `transactionType()`: Defines if the event is a withdrawal, deposit, or transfer [app/Models/TransactionJournal.php:217-220]().
    *   `bill()`, `budgets()`, `categories()`, `tags()`: Metadata and organizational associations [app/Models/TransactionJournal.php:130-194]().

*Sources: [app/Models/TransactionJournal.php:54-220]()*

### Transaction Group
A container that groups one or more `TransactionJournal` objects together via a foreign key relationship. This is primarily used for complex "split" transactions where a single user action results in multiple distinct journal entries.

*   **Implementation**: [app/Models/TransactionJournal.php:202-205]()
*   **Source**: [app/Models/TransactionJournal.php:50-51]()

*Sources: [app/Models/TransactionJournal.php:50-205]()*

### Account Types
Firefly III categorizes user accounts using underlying database records and enums (`AccountTypeEnum`). The behavior of balance calculations, validations, and UI presentations depends heavily on this classification.

*   **Implementation**: [app/Models/Account.php:51-53]()
*   **Key Relationships**:
    *   `accountType()`: Links an account to its classification type [app/Models/Account.php:97-100]().
    *   `transactions()`: Associated transaction rows [app/Models/Account.php:147-150]().

*Sources: [app/Models/Account.php:51-150]()*

### Piggy Bank
A savings goal linked to one or more asset accounts. Piggy banks track accumulated savings over time using piggy bank events and repetitions, allowing users to allocate funds towards specific targets.

*   **Implementation**: [app/Models/PiggyBank.php:46-47]()
*   **Key Relationships**:
    *   `accounts()`: Belongs-to-many relationship with asset accounts, tracking current saved amounts via pivot data [app/Models/PiggyBank.php:98-101]().
    *   `piggyBankEvents()`: Tracks contributions and withdrawals [app/Models/PiggyBank.php:124-127]().

*Sources: [app/Models/PiggyBank.php:46-127]()*

---

## Technical Jargon & Systems

### Group Collector
A query builder extension helper (`GroupCollector`) used to construct complex SQL queries for transaction searches, reports, and charts. It handles the batch collection and joining of associated metadata (tags, categories, budgets, attachments) during query execution.

*   **Implementation**: [app/Helpers/Collector/GroupCollector.php:57-58]()
*   **Properties & Fields**: Initializes table selectors, sorting instructions, and field mappings for transaction journals and sources [app/Helpers/Collector/GroupCollector.php:70-161]().

*Sources: [app/Helpers/Collector/GroupCollector.php:57-161]()*

### Operator Query Search
The search parsing and execution engine (`OperatorQuerySearch`) responsible for interpreting search queries containing operators (e.g., `amount:>=50`, `tag:holiday`) and translating them into query builder constraints on the `GroupCollector`.

*   **Implementation**: [app/Support/Search/OperatorQuerySearch.php:62-63]()
*   **Key Methods**: `parseQuery()` processes raw query strings using the query parser interface [app/Support/Search/OperatorQuerySearch.php:175-184]().

*Sources: [app/Support/Search/OperatorQuerySearch.php:62-184]()*

---

## Data Flow Diagrams

### From Natural Language to Code: Transaction Creation
This diagram illustrates how a user's intent to record a financial event translates into the underlying data model classes.

```mermaid
graph TD
    User["User Input: 'Spend $50 at Store'"] --> Controller["TransactionController"]
    Controller --> Factory["TransactionFactory"]
    
    subgraph "Code Entity Space"
        Factory --> Journal["TransactionJournal (app/Models/TransactionJournal.php)"]
        Journal --> T1["Transaction (app/Models/Transaction.php): Source Asset Account (-50)"]
        Journal --> T2["Transaction (app/Models/Transaction.php): Expense Account (+50)"]
        Journal --> Type["TransactionType (Withdrawal)"]
    end
    
    Journal -.-> Metadata["Category / Budgets / Tags"]
```
*Sources: [app/Models/TransactionJournal.php:54-220](), [app/Models/Account.php:51-150]()*

### Query Collection Flow (GroupCollector)
How search queries and filters are processed into database queries via `GroupCollector`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["Search String: 'budget:Groceries amount:>10'"]
    end

    subgraph "Code Entity Space"
        Query --> Search["OperatorQuerySearch::parseQuery()"]
        Search --> Collector["GroupCollector (app/Helpers/Collector/GroupCollector.php)"]
        Collector --> Builder["Eloquent Builder Query Construction"]
        Builder --> DB[(Database Tables: transaction_journals & transactions)]
    end
```
*Sources: [app/Helpers/Collector/GroupCollector.php:57-161](), [app/Support/Search/OperatorQuerySearch.php:62-184]()*

---

## Abbreviations & Domain Terms

| Term | Meaning | Code Reference / Description |
| :--- | :--- | :--- |
| **PC** | **Primary Currency** | The user's main administration currency used for aggregate totals and conversions (`pc_amount`). |
| **Split** | **Split Transaction** | A single `TransactionJournal` container associated with multiple `Transaction` debit/credit rows. |
| **Auto-Budget** | **Automatic Budgeting** | A mechanism to automatically assign available funds to budgets based on previous period limits. |
| **Enrichment** | **API JSON Enrichment** | The pipeline that batch-hydrates balances, currency conversions, and notes for REST API responses. |
| **Magic Day** | **Recurrence Day Offset** | The specific day of the month used for monthly or yearly recurring transaction templates. |
| **MFA / 2FA** | **Multi-Factor Authentication** | Security verification layer managed via Google2FA integration. |
| **BIC / IBAN** | **Bank Identifiers** | International bank account and institution numbers validated during account management. |

*Sources: [resources/lang/en_US/firefly.php:34-37](), [resources/lang/en_US/validation.php:30-45]()*