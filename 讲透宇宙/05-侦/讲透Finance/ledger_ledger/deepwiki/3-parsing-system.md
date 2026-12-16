<!-- source: DeepWiki mcp.deepwiki.com · repo ledger/ledger · page 3 Parsing System · fetched 2026-11-12 -->

# Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/grammar.y](doc/grammar.y)
- [src/account.cc](src/account.cc)
- [src/account.h](src/account.h)
- [src/item.cc](src/item.cc)
- [src/item.h](src/item.h)
- [src/post.cc](src/post.cc)
- [src/post.h](src/post.h)
- [src/textual.cc](src/textual.cc)
- [src/xact.cc](src/xact.cc)
- [src/xact.h](src/xact.h)
- [tools/rename.sh](tools/rename.sh)

</details>



The Parsing System in Ledger is responsible for reading and interpreting journal files, converting text entries into structured data objects that can be used for reporting and analysis. This system sits between the raw text input and the core data model, serving as the bridge that populates the journal with accounts, transactions, postings, and metadata.

For information about how expressions are evaluated after parsing, see the [Expression System](#3.1).

## Architecture Overview

The Parsing System is built around a recursive descent parser that processes input line-by-line and translates it into the core data structures. It provides flexible syntax handling with support for various directives, transaction formats, and metadata annotations.

```mermaid
flowchart TD
    TextFile["Journal Text File"] --> TextualParser
    TextualParser["`instance_t (in textual.cc)`"] --> ReadLine
    ReadLine["read_line()"] --> ReadNextDirective
    ReadNextDirective["read_next_directive()"] --> DirectiveHandlers
    
    subgraph "Directive Handlers"
        DirectiveHandlers["Line Type Detection"] --> TransactionParser
        DirectiveHandlers --> AccountDirective["account_directive()"]
        DirectiveHandlers --> IncludeDirective["include_directive()"]
        DirectiveHandlers --> CommodityDirective["commodity_directive()"]
        DirectiveHandlers --> AutomatedXact["automated_xact_directive()"]
        DirectiveHandlers --> PeriodXact["period_xact_directive()"]
        DirectiveHandlers --> OptionDirective["option_directive()"]
        DirectiveHandlers --> OtherDirectives["Other Directives..."]
    end
    
    TransactionParser["xact_directive()"] --> ParseXact["parse_xact()"]
    ParseXact --> ParsePosts["parse_posts()"]
    ParsePosts --> ParsePost["parse_post()"]
    
    ParsePost --> JournalAddXact["journal->add_xact()"]
    AccountDirective --> JournalRegisterAccount["journal->register_account()"]
    
    JournalAddXact --> Journal["`journal_t`"]
    JournalRegisterAccount --> Journal
    
    Journal --> DataModel["Core Data Model"]
```

Sources: [src/textual.cc:243-312](), [src/textual.cc:361-463]()

## Parsing Process

The parsing process begins with the `parse()` method, which reads and processes the journal file line by line. Each line is analyzed to determine its type, and then handled by the appropriate directive processor.

### Line Reading

The parser reads lines from the input stream using the `read_line()` method, which handles line length validation, whitespace trimming, and BOM detection.

```mermaid
sequenceDiagram
    participant IA as "instance_t::parse()"
    participant RL as "read_line()"
    participant RND as "read_next_directive()"
    participant DH as "Directive Handlers"
    
    IA->>RL: Read next line
    RL-->>IA: Return line content and length
    IA->>RND: Process line
    RND->>RND: Determine line type
    RND->>DH: Call appropriate handler
    DH-->>IA: Return parsed data structure
```

Sources: [src/textual.cc:314-359]()

### Transaction Parsing

When the parser encounters a line starting with a date (typically digits 0-9), it begins transaction parsing through the `xact_directive()` method:

```mermaid
flowchart TD
    XactDirective["xact_directive()"] --> ParseXact["parse_xact()"]
    ParseXact --> CreateXact["Create xact_t object"]
    CreateXact --> ParsePostings["Parse postings"]
    ParsePostings --> ParsePost["parse_post()"]
    ParsePost --> ProcessAmount["Process amount/expr"]
    ParsePost --> ProcessAccount["Process account"]
    ParsePost --> ProcessMetadata["Process metadata"]
    ParsePostings --> FinalizeXact["xact->finalize()"]
    FinalizeXact --> BalanceCheck["Check balance"]
    BalanceXact["xact_base_t::finalize()"] --> AddToJournal["journal->add_xact()"]
```

Sources: [src/textual.cc:729-751](), [src/xact.cc:158-423]()

## Core Parser Components

### Instance Class

The `instance_t` class forms the backbone of the parsing system. It maintains the current parsing context and provides methods for processing different types of directives.

Key components of `instance_t`:

- **Context Management**: Tracks the current file, line number, and position
- **Directive Handlers**: Contains methods for each directive type
- **Application Stack**: Manages context-specific settings like current account, year, etc.
- **Error Handling**: Provides detailed error reporting

Sources: [src/textual.cc:74-220]()

### Parse Context

The `parse_context_t` and `parse_context_stack_t` structures maintain information about the current parsing state, including:

- File path and location
- Line buffer
- Position tracking
- Error count and messages
- Journal reference

The context stack allows recursive parsing through includes while maintaining the proper context.

Sources: [src/textual.cc:77-96]()

## Journal File Grammar

Ledger's journal file format follows a flexible, human-readable grammar. The parsing system supports this format through specialized handling of different line types.

### Basic Elements

```mermaid
classDiagram
    class Journal {
        Multiple entries
        Multiple directives
        Comments
        Blank lines
    }
    
    class Transaction {
        date
        status (optional)
        code (optional)
        payee (description)
        note (optional)
        multiple postings
    }
    
    class Posting {
        account
        amount (optional)
        cost (optional)
        note (optional)
        metadata (optional)
    }
    
    class Directive {
        Various command modifiers
        Configuration settings
        Special instructions
    }
    
    Journal --> Transaction: contains
    Journal --> Directive: contains
    Transaction --> Posting: contains
```

Sources: [doc/grammar.y:42-64](), [doc/grammar.y:114-126](), [doc/grammar.y:200-207]()

### Directive Types

The parser handles various directives including:

- **Account Directives**: Define account properties and metadata
- **Include Directives**: Include other journal files
- **Commodity Directives**: Define commodity properties and conversions
- **Automated Transactions**: Rules for auto-generating transactions
- **Periodic Transactions**: Recurring transactions
- **Option Directives**: Set program options within the journal

Sources: [src/textual.cc:153-202](), [src/textual.cc:582-842]()

## Data Construction

As the parser processes the input file, it constructs a hierarchical data model with these main entity types:

```mermaid
erDiagram
    JOURNAL ||--o{ ACCOUNT : contains
    JOURNAL ||--o{ TRANSACTION : contains
    TRANSACTION ||--o{ POSTING : contains
    ACCOUNT ||--o{ POSTING : contains
    
    JOURNAL {
        accounts_map accounts
        xacts_list xacts
        auto_xacts_list auto_xacts
        period_xacts_list period_xacts
    }
    
    TRANSACTION {
        date date
        optional_date aux_date
        string payee
        optional_string code
        optional_string note
        posts_list posts
    }
    
    POSTING {
        account_t account
        amount_t amount
        optional_amount cost
        optional_string note
        flags_t flags
    }
    
    ACCOUNT {
        string name
        accounts_map accounts
        posts_list posts
        optional_string note
        depth depth
    }
```

The parser converts text entries to these structured objects, which can then be queried, filtered, and reported on.

Sources: [src/account.h:58-293](), [src/xact.h:55-89](), [src/xact.h:91-132](), [src/post.h:51-263]()

## Special Parsing Features

### Metadata Handling

The parser can extract metadata from notes and tag lines, storing them with their respective items. This metadata is accessible through the expression system.

```mermaid
flowchart TD
    Note["Note/Comment Line"] --> ParseTags["parse_tags()"]
    ParseTags --> CheckTag["Check for metadata tag"]
    CheckTag -- "Tag found" --> ExtractValue["Extract tag value"]
    ExtractValue --> StoreMetadata["Store in item's metadata map"]
    StoreMetadata --> AccessViaExpr["Accessible via tag/meta functions"]
```

Sources: [src/item.cc:153-235]()

### Account Resolution

The parser handles account names hierarchically, resolving full account paths and maintaining the account tree structure:

```mermaid
flowchart TD
    PostingAccount["Account name in posting"] --> FindAccount["find_account()"]
    FindAccount --> CheckExists["Check if account exists"]
    CheckExists -- "Exists" --> ReturnAccount["Return existing account"]
    CheckExists -- "Not found" --> CreateAccount["Create new account"]
    CreateAccount --> ParseSubAccounts["Parse sub-accounts"]
    ParseSubAccounts --> ReturnNewAccount["Return created account"]
```

Sources: [src/account.cc:52-107]()

### Transaction Balancing

A key aspect of the parsing system is transaction balancing, which ensures accounting integrity:

```mermaid
flowchart TB
    ParseTransaction["Parse Transaction"] --> CompleteTransaction["Complete all postings"]
    CompleteTransaction --> Finalize["xact_base_t::finalize()"]
    Finalize --> ComputeBalance["Compute transaction balance"]
    ComputeBalance --> CheckNullPost["Check for null-amount posting"]
    CheckNullPost -- "Has null post" --> AssignBalancingAmount["Assign balancing amount"]
    CheckNullPost -- "No null post" --> CheckBalance["Check if balanced"]
    CheckBalance -- "Not balanced" --> Error["Throw balance_error"]
    CheckBalance -- "Balanced" --> ValidTransaction["Valid transaction"]
    AssignBalancingAmount --> ValidTransaction
```

Sources: [src/xact.cc:158-423]()

## Error Handling

The parsing system provides detailed error messages with context, line numbers, and descriptive explanations. Error handling includes:

- Syntax error detection
- Balance validation
- Circular reference prevention
- Context-sensitive error messages

Sources: [src/textual.cc:243-312]()

## Integration with Other Systems

The parsing system connects to other parts of Ledger:

- **Core Data Model**: Populates the journal, accounts, transactions, and postings
- **Expression System**: Provides context for evaluating expressions
- **Value System**: Handles amounts, costs, and balances
- **Reporting System**: Provides the data structure for report generation

The parser is designed to be flexible and extensible, allowing for future syntax enhancements while maintaining backward compatibility.

---

