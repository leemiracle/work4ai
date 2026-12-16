<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 5 Core Features · fetched 2026-11-12 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/images/any-bank.png](.github/images/any-bank.png)
- [.github/images/cashflow.png](.github/images/cashflow.png)
- [.github/images/global.png](.github/images/global.png)
- [.github/images/header.png](.github/images/header.png)
- [.github/images/private-sync.png](.github/images/private-sync.png)
- [.github/images/self-host.png](.github/images/self-host.png)
- [.github/images/tagging.png](.github/images/tagging.png)
- [README.md](README.md)
- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [resources/js/Pages/Accounts/Index.vue](resources/js/Pages/Accounts/Index.vue)
- [resources/js/Pages/Accounts/Partials/AccountSummary.vue](resources/js/Pages/Accounts/Partials/AccountSummary.vue)
- [resources/js/Pages/Accounts/Partials/NetWorth.vue](resources/js/Pages/Accounts/Partials/NetWorth.vue)
- [resources/js/Pages/Transactions/Index.vue](resources/js/Pages/Transactions/Index.vue)

</details>



This page provides an overview of the main features and functionality of Financial Freedom, the open-source personal finance management application. It documents the key capabilities that allow users to track their finances, manage accounts, record transactions, and gain financial insights.

For installation instructions, see [Installation Guide](#2), and for technical architecture details, see [Architecture Overview](#3).

## Feature Overview

Financial Freedom offers a comprehensive set of features for personal finance management, designed to give users complete control over their financial data while maintaining privacy and flexibility.

```mermaid
graph TD
    subgraph "Core Features"
        AM["Account Management"]
        TS["Transaction System"]
        CR["Categories & Rules"]
        RE["Reporting & Analysis"]
    end

    AM --> |"contains"| AA["Account Types"]
    AA --> |"includes"| CA["Cash Accounts"]
    AA --> |"includes"| CC["Credit Cards"]
    AA --> |"includes"| LA["Loans"]

    TS --> |"enables"| TT["Transaction Tracking"]
    TS --> |"supports"| TI["Transaction Import"]

    CR --> |"allows"| TC["Transaction Categorization"]
    CR --> |"supports"| TA["Transaction Tags"]

    RE --> |"calculates"| NW["Net Worth"]
    RE --> |"shows"| AS["Account Summary"]

    TT --> CR
    AM --> NW
    AM --> AS
```

Sources: [README.md:28-36](), [resources/js/Pages/Accounts/Index.vue](), [resources/js/Pages/Transactions/Index.vue]()

## Account Management

Financial Freedom supports multiple account types to give users a complete view of their financial situation. Each account type has its own specialized attributes and display format.

### Account Types

The system supports three primary account types:

| Account Type | Description | Balance Type | Key Properties |
|-------------|-------------|--------------|----------------|
| Cash Accounts | Regular bank accounts, savings, investments | Asset | Balance, institution |
| Credit Cards | Credit card accounts | Liability | Balance, credit limit, institution |
| Loans | Mortgages, personal loans, etc. | Liability | Remaining balance, interest rate, payment schedule |

Accounts are categorized as either assets (positive contribution to net worth) or liabilities (negative contribution to net worth).

```mermaid
classDiagram
    class Account {
        id
        name
        type
        balance
        currency
        institution_id
        created_at
        updated_at
    }
    
    class CashAccount {
        account_number
        routing_number
    }
    
    class CreditCard {
        last_four
        credit_limit
        due_date
    }
    
    class Loan {
        interest_rate
        term_months
        remaining_balance
        monthly_payment
    }
    
    Account <|-- CashAccount
    Account <|-- CreditCard
    Account <|-- Loan
```

Sources: [resources/js/Pages/Accounts/Index.vue:24-29](), [resources/js/Pages/Accounts/Partials/CashAccountsTable.vue](), [resources/js/Pages/Accounts/Partials/CreditCardsTable.vue](), [resources/js/Pages/Accounts/Partials/LoansTable.vue]()

### Account Creation and Management

Users can add new accounts through an intuitive interface that adapts based on the selected account type. The account creation process involves:

1. Selecting the account type
2. Entering basic account information (name, institution)
3. Providing account-specific details (balance, credit limit, etc.)
4. Adding the account to the system

```mermaid
sequenceDiagram
    participant User
    participant UI as "Account Interface"
    participant Modal as "AddAccountModal"
    participant Controller as "AccountController"
    participant DB as "Database"
    
    User->>UI: Click "Add Account"
    UI->>Modal: Open modal with event bus
    Note right of UI: promptBus.emit('prompt-add-account')
    User->>Modal: Enter account details
    Modal->>Controller: Submit account data
    Controller->>DB: Store new account
    DB-->>Controller: Confirm storage
    Controller-->>UI: Return updated account list
    UI-->>User: Display updated accounts
```

Sources: [resources/js/Pages/Accounts/Index.vue:67-74](), [resources/js/Pages/Accounts/Partials/AddAccountModal.vue]()

## Transaction System

The transaction system is the central feature for tracking financial activity across accounts. It allows users to record, categorize, and analyze their spending and income.

### Transaction Management

Users can view transactions in a tabular format with filtering options. The transaction interface provides:

1. A comprehensive list view of transactions
2. Filtering by date, account, category, and amount
3. Adding new transactions manually
4. Importing transactions from external sources

```mermaid
graph TD
    subgraph "Transaction System Components"
        TI["Transaction Interface"]
        TT["TransactionsTable"]
        F["Filters"]
        ATM["AddTransactionModal"]
        ITI["Import Transactions Interface"]
    end
    
    TI --> TT
    TI --> F
    TI --> ATM
    TI --> ITI
    
    TT --> |"displays"| TR["Transaction Records"]
    F --> |"filters"| TR
    ATM --> |"creates"| TR
    ITI --> |"imports"| TR
    
    TR --> |"stored in"| DB[(Database)]
```

Sources: [resources/js/Pages/Transactions/Index.vue:1-38](), [resources/js/Pages/Transactions/Partials/TransactionsTable.vue](), [resources/js/Pages/Transactions/Partials/Filters.vue](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

### Transaction Creation

The application provides a modal interface for adding new transactions with these key features:

- Selection of account
- Transaction date picker
- Amount input with automatic detection of expense or income
- Category assignment
- Description field
- Optional tagging for more detailed categorization

```mermaid
sequenceDiagram
    participant User
    participant TI as "Transaction Interface"
    participant Modal as "AddTransactionModal"
    participant Controller as "TransactionController"
    participant DB as "Database"
    
    User->>TI: Click "Add Transaction"
    TI->>Modal: Open modal with event bus
    Note right of TI: promptBus.emit('prompt-add-transaction')
    User->>Modal: Enter transaction details
    Modal->>Controller: Submit transaction data
    Controller->>DB: Store new transaction
    DB-->>Controller: Confirm storage
    Controller-->>TI: Return updated transaction list
    TI-->>User: Display updated transactions
```

Sources: [resources/js/Pages/Transactions/Index.vue:56-59](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

### Transaction Import

Financial Freedom allows users to import transactions from external sources, supporting various file formats. The import process involves:

1. Uploading transaction data files
2. Mapping fields from the file to the application's data structure
3. Reviewing and confirming transactions before import
4. Managing duplicates automatically

This functionality makes it easier to maintain a complete financial record without manual data entry.

Sources: [resources/js/Pages/Transactions/Index.vue:8-16]()

## Categories and Rules

The categorization system helps users organize their financial data for better analysis and understanding of spending patterns.

### Transaction Categories

Categories allow transactions to be grouped by purpose. The application includes:

- Default category set covering common expense and income types
- Ability to create custom categories
- Hierarchical category structure (main categories and subcategories)
- Color-coding for visual identification

```mermaid
graph TD
    subgraph "Category System"
        MC["Main Categories"]
        SC["Subcategories"]
        T["Transactions"]
    end
    
    MC --> |"contains"| SC
    SC --> |"applied to"| T
    
    MC --> |"examples"| E1["Housing"]
    MC --> |"examples"| E2["Food"]
    MC --> |"examples"| E3["Transportation"]
    MC --> |"examples"| E4["Income"]
    
    E1 --> |"contains"| S1["Rent"]
    E1 --> |"contains"| S2["Utilities"]
    E2 --> |"contains"| S3["Groceries"]
    E2 --> |"contains"| S4["Dining Out"]
```

### Tagging System

Beyond primary categorization, Financial Freedom includes a tagging system for more granular organization:

- Multiple tags per transaction
- Tag-based filtering and reporting
- Custom tag creation
- Ability to create transaction splits with different tags

Tags provide a flexible way to track spending across categories, such as separating business expenses from personal ones, or tracking project-specific costs.

Sources: [.github/images/tagging.png](), [resources/js/Pages/Transactions/Partials/AddTransactionModal.vue]()

## Financial Analysis and Reporting

Financial Freedom provides tools for analyzing financial data and generating insights.

### Net Worth Calculation

The application automatically calculates net worth based on all accounts:

```mermaid
graph LR
    subgraph "Net Worth Calculation"
        A["Assets"] --> |"sum of"| CA["Cash Accounts"]
        L["Liabilities"] --> |"sum of"| CC["Credit Cards"]
        L --> |"sum of"| LO["Loans"]
        NW["Net Worth"] --> |"equals"| D["Assets - Liabilities"]
    end
```

The Net Worth component displays a snapshot of the user's financial health by subtracting total liabilities from total assets.

Sources: [resources/js/Pages/Accounts/Partials/NetWorth.vue:1-20](), [resources/js/Pages/Accounts/Index.vue:76-96]()

### Account Summary

The Account Summary provides a consolidated view of financial information:

- Total assets across all cash accounts
- Total liabilities combining credit cards and loans
- Breakdown of accounts by type
- Currency formatting according to user preferences

```mermaid
sequenceDiagram
    participant A as "Accounts Page"
    participant NW as "NetWorth Component"
    participant AS as "AccountSummary Component"
    participant CA as "CashAccountsTable"
    participant CC as "CreditCardsTable"
    participant L as "LoansTable"
    
    A->>A: Compute assets/liabilities
    A->>NW: Pass assets/liabilities
    A->>AS: Pass assets/liabilities
    A->>CA: Render cash accounts
    A->>CC: Render credit cards
    A->>L: Render loans
    
    NW-->>A: Display net worth
    AS-->>A: Display summary
```

Sources: [resources/js/Pages/Accounts/Partials/AccountSummary.vue:1-29](), [resources/js/Pages/Accounts/Index.vue:33-36]()

## Global Currency Support

Financial Freedom supports multiple currencies throughout the application:

- Account balances in various currencies
- Transaction recording in the native currency of the account
- Automatic currency formatting based on locale
- Currency conversion for consolidated reporting

This global currency support allows users to manage accounts across different countries and financial systems while maintaining a unified view of their finances.

Sources: [.github/images/global.png](), [resources/js/Composables/useFormatters.js]()

## Self-Hosting and Privacy

As a privacy-focused application, Financial Freedom is designed to be self-hosted, giving users full control over their financial data:

- Docker-based deployment for easy self-hosting
- No external data sharing or third-party tracking
- Complete data ownership and privacy
- Ability to run on a local network without internet access

This focus on privacy and self-hosting distinguishes Financial Freedom from commercial alternatives that might share or use financial data for other purposes.

Sources: [.github/images/self-host.png](), [README.md:15-16]()

---

