<!-- source: DeepWiki mcp.deepwiki.com · repo ledger/ledger · page 2 Core Data Model · fetched 2026-11-12 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ledger.1](doc/ledger.1)
- [doc/ledger3.texi](doc/ledger3.texi)
- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/global.cc](src/global.cc)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/journal.cc](src/journal.cc)
- [src/journal.h](src/journal.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/precmd.cc](src/precmd.cc)
- [src/session.cc](src/session.cc)
- [src/session.h](src/session.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)

</details>



The Core Data Model represents the fundamental data structures that store and manipulate financial information in Ledger. It implements the double-entry accounting principles through a hierarchy of interconnected C++ classes that model journals, accounts, transactions, and postings.

This page explains the primary data structures in Ledger and how they interact. For information on how these structures are created from text input, see [Parsing System](#3).

## Core Entities and Relationships

The Ledger Core Data Model comprises four primary entity types that form the backbone of the accounting system:

```mermaid
classDiagram
    class "journal_t" {
        account_t* master
        account_t* bucket
        xacts_list xacts
        auto_xacts_list auto_xacts
        period_xacts_list period_xacts
        bool was_loaded
        string value_expr
        read(context)
        add_xact(xact)
        expand_aliases(name)
    }
    
    class "account_t" {
        account_t* parent
        string name
        accounts_map accounts
        posts_list posts
        find_account(name)
        fullname()
        add_post(post)
        remove_post(post)
        self_details
        family_details
    }
    
    class "xact_t" {
        journal_t* journal
        posts_list posts
        string code
        string payee
        add_post(post)
        finalize()
        verify()
    }
    
    class "post_t" {
        xact_t* xact
        account_t* account
        amount_t amount
        optional~amount_t~ cost
        date()
        payee()
        magnitude()
    }
    
    "journal_t" *-- "account_t" : contains
    "journal_t" *-- "xact_t" : contains
    "xact_t" *-- "post_t" : contains
    "account_t" o-- "post_t" : contains
    "post_t" --> "account_t" : references
    "post_t" --> "xact_t" : belongs to
```

Sources: [src/journal.h:72-135](), [src/account.h:58-107](), [src/xact.h:55-133](), [src/post.h:51-109]()

## Class Hierarchy

The Core Data Model follows an inheritance hierarchy that supports shared functionality while allowing for specialization:

```mermaid
classDiagram
    class "scope_t" {
        virtual lookup()
        virtual description()
    }
    
    class "item_t" {
        state_t _state
        optional~date_t~ _date
        optional~date_t~ _date_aux
        optional~string~ note
        optional~position_t~ pos
        optional~string_map~ metadata
        has_tag()
        get_tag()
        set_tag()
    }
    
    class "xact_base_t" {
        journal_t* journal
        posts_list posts
        add_post()
        remove_post()
        finalize()
        verify()
    }
    
    class "xact_t" {
        string code
        string payee
        add_post()
        hash()
    }
    
    class "auto_xact_t" {
        predicate_t predicate
        expr_t::check_expr_list check_exprs
        add_post()
        check_application()
    }
    
    class "period_xact_t" {
        string period_string
        date_interval_t period
        period_xacts_list periods
        post_to_journal()
    }
    
    class "post_t" {
        xact_t* xact
        account_t* account
        amount_t amount
        optional~expr_t~ amount_expr
        optional~amount_t~ cost
        date()
        payee()
    }
    
    scope_t <|-- item_t
    scope_t <|-- account_t
    item_t <|-- xact_base_t
    item_t <|-- post_t
    xact_base_t <|-- xact_t
    xact_base_t <|-- auto_xact_t
    xact_base_t <|-- period_xact_t
```

Sources: [src/item.h:82-193](), [src/xact.h:55-253](), [src/post.h:51-211]()

## Core Components

### Journal (journal_t)

The journal is the central repository of all financial data in Ledger. It acts as the container for accounts, transactions and other financial entities.

Key responsibilities:
- Maintains the master account (root of the account hierarchy)
- Stores all transactions, automated transactions, and periodic transactions
- Manages account aliases and mapping between payees and accounts
- Tracks a set of known payees and tags
- Handles journal reading and parsing

```cpp
class journal_t {
  account_t *         master;          // root of account hierarchy
  account_t *         bucket;          // default account for unbalanced posts
  xacts_list          xacts;           // all regular transactions
  auto_xacts_list     auto_xacts;      // automated transactions
  period_xacts_list   period_xacts;    // periodic transactions
};
```

Sources: [src/journal.h:74-135](), [src/journal.cc:45-83]()

### Accounts (account_t)

Accounts represent the hierarchical structure of financial categories in Ledger. Each account can have child accounts and contains a list of postings.

Key responsibilities:
- Maintains parent-child relationships between accounts
- Tracks postings assigned to the account
- Provides methods for calculating balances
- Supports account name resolution and lookups

```cpp
class account_t {
  account_t *    parent;       // parent account or NULL for root
  string         name;         // name of this account
  accounts_map   accounts;     // child accounts
  posts_list     posts;        // postings to this account
};
```

Sources: [src/account.h:58-107](), [src/account.cc:40-182]()

### Transactions (xact_t)

Transactions represent financial events in Ledger. Each transaction consists of multiple postings and must balance according to double-entry accounting principles.

Key responsibilities:
- Contains multiple postings that must balance to zero
- Connects postings to accounts
- Verifies double-entry accounting integrity
- Stores transaction metadata like payee, date, etc.

```cpp
class xact_t : public xact_base_t {
  optional<string> code;     // transaction code/number
  string           payee;    // payee/description
};
```

Sources: [src/xact.h:91-132](), [src/xact.cc:44-636]()

### Postings (post_t)

Postings are the individual entries within transactions that record the movement of money between accounts.

Key responsibilities:
- Links a transaction to an account
- Stores the amount and optional cost basis
- Maintains posting-specific metadata
- Handles virtual postings and special posting types

```cpp
class post_t : public item_t {
  xact_t *    xact;        // transaction this posting belongs to
  account_t * account;     // account this posting affects
  amount_t    amount;      // amount of the posting
  optional<amount_t> cost; // cost basis information
};
```

Sources: [src/post.h:51-109](), [src/post.cc:43-144]()

## Data Flow and Double-Entry Accounting

The following diagram illustrates how data flows through the Core Data Model, emphasizing the double-entry nature of the accounting system:

```mermaid
flowchart TB
    subgraph "Journal"
        J["journal_t"]
    end
    
    subgraph "Transactions"
        X1["xact_t (Transaction 1)"]
        X2["xact_t (Transaction 2)"]
    end
    
    subgraph "Accounts"
        A1["account_t (Assets:Checking)"]
        A2["account_t (Expenses:Food)"]
        A3["account_t (Income:Salary)"]
    end
    
    subgraph "Postings"
        P1["post_t ($-50)"]
        P2["post_t ($50)"]
        P3["post_t ($1000)"]
        P4["post_t ($-1000)"]
    end
    
    J -->|"contains"| X1
    J -->|"contains"| X2
    J -->|"master account"| A1
    J -->|"master account"| A2
    J -->|"master account"| A3
    
    X1 -->|"contains"| P1
    X1 -->|"contains"| P2
    X2 -->|"contains"| P3
    X2 -->|"contains"| P4
    
    P1 -->|"belongs to"| A1
    P2 -->|"belongs to"| A2
    P3 -->|"belongs to"| A1
    P4 -->|"belongs to"| A3
    
    classDef transaction fill:#f9f,stroke:#333,stroke-width:1px;
    classDef posting fill:#fff,stroke:#333,stroke-width:1px;
    classDef account fill:#fff,stroke:#333,stroke-width:1px;
    
    class X1,X2 transaction;
    class P1,P2,P3,P4 posting;
    class A1,A2,A3 account;
```

The above diagram shows:
1. A journal containing transactions and accounts
2. Each transaction consisting of multiple postings
3. Postings connecting transactions to accounts
4. Double-entry principle: Transaction 1 has matching $-50 and $50 postings, Transaction 2 has matching $1000 and $-1000 postings

Sources: [src/xact.cc:158-423](), [src/post.cc:198-265]()

## Transaction Balancing

One of the most important functions in the Core Data Model is ensuring that transactions balance according to double-entry accounting principles. This is primarily handled in the `finalize()` method of `xact_base_t`.

Key aspects of transaction balancing:
1. Computed balances: If a posting has no amount, Ledger calculates it automatically
2. Cost handling: Ledger can track cost basis and perform currency conversions
3. Balance verification: Every transaction must have debits equal to credits

```mermaid
flowchart TB
    Start["Begin finalize()"] --> Sum["Sum all posting amounts"]
    Sum --> Check{"Is there a null posting?"}
    Check -->|"Yes"| Calculate["Calculate amount needed to balance"]
    Check -->|"No"| Verify["Verify that sum is zero"]
    Calculate --> Add["Add calculated amount to null posting"]
    Add --> Commodities{"Multiple commodities?"}
    Commodities -->|"Yes"| ConversionRate["Determine conversion rate"]
    Commodities -->|"No"| Done["Transaction balanced"]
    ConversionRate --> ApplyConversion["Apply conversion to postings"]
    ApplyConversion --> Done
    Verify --> IsZero{"Is sum zero?"}
    IsZero -->|"No"| Error["Throw balance error"]
    IsZero -->|"Yes"| Done
    Done --> LinkAccounts["Link postings to accounts"]
    LinkAccounts --> End["End finalize()"]
```

Sources: [src/xact.cc:158-423](), [src/xact.cc:425-472]()

## Metadata and Annotations

The Core Data Model provides a robust system for attaching metadata to financial objects and annotating amounts with additional information.

Key metadata features:
1. Notes and tags on transactions and postings
2. Price and date annotations on amounts
3. Cost basis tracking for commodities
4. Inheritance of metadata from transactions to postings

```mermaid
classDiagram
    class "item_t" {
        optional~string~ note
        optional~string_map~ metadata
        has_tag()
        get_tag()
        set_tag()
    }
    
    class "annotation_t" {
        optional~amount_t~ price
        optional~date_t~ date
        optional~string~ tag
        optional~expr_t~ value_expr
        price()
        tag()
        format()
    }
    
    class "amount_t" {
        number_t quantity
        commodity_t* commodity
        annotation_t annotation
        has_annotation()
        strip_annotations()
        price()
    }
    
    item_t <|-- post_t
    item_t <|-- xact_t
    amount_t *-- annotation_t : contains
    post_t *-- amount_t : contains
```

Sources: [src/item.h:82-193](), [src/item.cc:40-108](), [src/post.cc:43-70]()

## Common Operations

### Account Lookup and Creation

When Ledger encounters an account name, it needs to either find an existing account or create a new one. This is handled by the `find_account()` method in `account_t`.

```cpp
// Locating an account "Expenses:Food:Dining"
account_t* acct = journal->find_account("Expenses:Food:Dining", true);
```

The second parameter specifies whether to auto-create the account if it doesn't exist.

Sources: [src/account.cc:52-107](), [src/journal.cc:108-117]()

### Transaction Balancing

After parsing a transaction, Ledger ensures it follows double-entry accounting principles by calling `finalize()`.

```cpp
// Add a posting with a null amount - will be calculated automatically
post_t* post = new post_t(account);
xact->add_post(post);

// Finalize the transaction - calculates missing amounts and verifies balance
xact->finalize();
```

Sources: [src/xact.cc:158-423]()

### Accessing Posting Data

Postings maintain links to both their parent transaction and their account, allowing for bidirectional navigation:

```cpp
post_t* post = /* some posting */;
account_t* account = post->account;   // The account this posting affects
xact_t* xact = post->xact;            // The transaction this posting belongs to
amount_t amount = post->amount;       // The amount of the posting
```

Sources: [src/post.h:51-126]()

## Conclusion

The Core Data Model in Ledger provides a robust foundation for implementing double-entry accounting. By separating concerns into distinct classes (journal, accounts, transactions, and postings), the system achieves flexibility while enforcing accounting integrity.

This data model enables Ledger to support complex financial operations including:
- Hierarchical account structures
- Multi-commodity transactions
- Cost basis tracking
- Automated transactions
- Periodic transactions
- Metadata and tagging

The careful design of these interrelated components ensures that all transactions maintain consistency with double-entry accounting principles, where every debit must have a corresponding credit.

---

