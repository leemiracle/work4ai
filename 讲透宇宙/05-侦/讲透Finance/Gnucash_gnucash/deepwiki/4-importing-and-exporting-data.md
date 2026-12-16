<!-- source: DeepWiki mcp.deepwiki.com · repo Gnucash/gnucash · page 4 Importing and Exporting Data · fetched 2026-11-12 -->

# Importing and Exporting Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/gnc-cell-renderer-label.c](gnucash/gnome-utils/gnc-cell-renderer-label.c)
- [gnucash/gnome-utils/gnc-cell-renderer-label.h](gnucash/gnome-utils/gnc-cell-renderer-label.h)
- [gnucash/gtkbuilder/assistant-acct-period.glade](gnucash/gtkbuilder/assistant-acct-period.glade)
- [gnucash/gtkbuilder/assistant-csv-account-import.glade](gnucash/gtkbuilder/assistant-csv-account-import.glade)
- [gnucash/gtkbuilder/assistant-csv-export.glade](gnucash/gtkbuilder/assistant-csv-export.glade)
- [gnucash/gtkbuilder/assistant-csv-price-import.glade](gnucash/gtkbuilder/assistant-csv-price-import.glade)
- [gnucash/gtkbuilder/assistant-csv-trans-import.glade](gnucash/gtkbuilder/assistant-csv-trans-import.glade)
- [gnucash/gtkbuilder/assistant-hierarchy.glade](gnucash/gtkbuilder/assistant-hierarchy.glade)
- [gnucash/gtkbuilder/assistant-loan.glade](gnucash/gtkbuilder/assistant-loan.glade)
- [gnucash/gtkbuilder/assistant-qif-import.glade](gnucash/gtkbuilder/assistant-qif-import.glade)
- [gnucash/gtkbuilder/assistant-stock-split.glade](gnucash/gtkbuilder/assistant-stock-split.glade)
- [gnucash/gtkbuilder/assistant-xml-encoding.glade](gnucash/gtkbuilder/assistant-xml-encoding.glade)
- [gnucash/import-export/CMakeLists.txt](gnucash/import-export/CMakeLists.txt)
- [gnucash/import-export/aqb/assistant-ab-initial.glade](gnucash/import-export/aqb/assistant-ab-initial.glade)
- [gnucash/import-export/csv-imp/assistant-csv-price-import.cpp](gnucash/import-export/csv-imp/assistant-csv-price-import.cpp)
- [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp](gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp)
- [gnucash/import-export/csv-imp/gnc-imp-props-price.cpp](gnucash/import-export/csv-imp/gnc-imp-props-price.cpp)
- [gnucash/import-export/csv-imp/gnc-imp-props-price.hpp](gnucash/import-export/csv-imp/gnc-imp-props-price.hpp)
- [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp](gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp)
- [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp](gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp)
- [gnucash/import-export/csv-imp/gnc-import-price.cpp](gnucash/import-export/csv-imp/gnc-import-price.cpp)
- [gnucash/import-export/csv-imp/gnc-import-price.hpp](gnucash/import-export/csv-imp/gnc-import-price.hpp)
- [gnucash/import-export/csv-imp/gnc-import-tx.cpp](gnucash/import-export/csv-imp/gnc-import-tx.cpp)
- [gnucash/import-export/csv-imp/gnc-import-tx.hpp](gnucash/import-export/csv-imp/gnc-import-tx.hpp)
- [gnucash/import-export/import-account-matcher.cpp](gnucash/import-export/import-account-matcher.cpp)
- [gnucash/import-export/import-backend.cpp](gnucash/import-export/import-backend.cpp)
- [gnucash/import-export/import-backend.h](gnucash/import-export/import-backend.h)
- [gnucash/import-export/import-main-matcher.cpp](gnucash/import-export/import-main-matcher.cpp)
- [gnucash/import-export/import-main-matcher.h](gnucash/import-export/import-main-matcher.h)
- [gnucash/import-export/import-utilities.h](gnucash/import-export/import-utilities.h)
- [gnucash/import-export/ofx/gnc-ofx-import.cpp](gnucash/import-export/ofx/gnc-ofx-import.cpp)
- [gnucash/import-export/qif-imp/assistant-qif-import.c](gnucash/import-export/qif-imp/assistant-qif-import.c)
- [gnucash/import-export/test/CMakeLists.txt](gnucash/import-export/test/CMakeLists.txt)
- [libgnucash/app-utils/gnc-ui-util.cpp](libgnucash/app-utils/gnc-ui-util.cpp)
- [libgnucash/app-utils/gnc-ui-util.h](libgnucash/app-utils/gnc-ui-util.h)

</details>



This page documents GnuCash's capabilities for importing financial data from external sources and exporting it to various formats. The import system allows users to bring in transaction data from banks, financial institutions, and other accounting software, while export functionality enables sharing GnuCash data with other systems.

For detailed information on importing and using price quotes, see [Price Quotes System](#5.2).

---

## Overview of the Import/Export Architecture

GnuCash employs a modular import/export architecture comprising a generic import framework that multiple format-specific handlers utilize. This framework centers around feeding parsed data into a transaction matching system, which helps detect duplicates and manage user review. The flexible architecture also includes import assistants that guide users through format-specific import workflows.

```mermaid
flowchart TD
    ImportSystem["Generic Import Framework"] --- ImportBackend["Import Backend"]
    ImportBackend --- Matchers["Matching System<br/>(Transaction/Account)"]

    ImportSystem --- FormatHandlers["Format-Specific Handlers"]
    FormatHandlers --- OFXImport["OFX Import"]
    FormatHandlers --- QIFImport["QIF Import"]
    FormatHandlers --- CSVImport["CSV Import"]
    FormatHandlers --- AqBankingImport["AqBanking (Online Banking)"]
    
    ImportSystem --- ImportUI["Import User Interface"]
    ImportUI --- TransactionMatcher["Transaction Matcher<br/>Dialog"]
    ImportUI --- CSVAssistant["CSV Import Assistant"]

    TransactionMatcher --- MatchActions["Match Actions<br/>(Add/Update/Skip)"]
    CSVAssistant --- MappingConfig["Column Mapping<br/>Configuration"]
```

- The **Generic Import Framework** serves as the core infrastructure managing import processing, transaction object handling, duplicate detection, and action resolution.
- **Format-specific handlers** parse input files or data streams in CSV, QIF, OFX, and AqBanking protocols.
- The **Import UI** presents guided interfaces for the user to confirm, adjust, and finalize import data.

_Sources: [gnucash/import-export/import-backend.cpp:45-72](), [gnucash/import-export/import-main-matcher.cpp:52-80](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:30-65]()_

---

## Supported Import Formats

GnuCash supports several popular import formats with specialized handling:

| Format    | Description                 | Module                   |
|-----------|-----------------------------|--------------------------|
| CSV       | Comma/character-separated values | `gnc-import-tx`          |
| QIF       | Quicken Interchange Format  | `assistant-qif-import.c`  |
| OFX       | Open Financial Exchange     | `gnc-ofx-import.cpp`      |
| AqBanking | Online banking (Europe especially) | `gncmod-aqbanking`       |

Each format parser converts its input into GnuCash transaction abstractions that then integrate with the generic transaction matcher.

_Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp]() (CSV), [gnucash/import-export/qif-imp/assistant-qif-import.c]() (QIF), [gnucash/import-export/ofx/gnc-ofx-import.cpp]() (OFX), [gnucash/import-export/aqb/CMakeLists.txt:6-21]() (AqBanking)_

---

## Generic Import Framework

At the framework's core is the generic import subsystem, composed mainly of the generic import backend and the transaction matcher.

```mermaid
classDiagram
    class GNCImportMainMatcher {
        +GtkWidget* main_widget
        +GtkTreeView* view
        +GNCImportSettings* user_settings
        +GNCImportPendingMatches* pending_matches
        +process_transactions()
        +resolve_conflicts()
        +update_all_balances()
    }

    class GNCImportTransInfo {
        +Transaction* trans
        +Split* first_split
        +GList* match_list
        +GNCImportAction action
        +Account* dest_acc
        +gnc_numeric lsplit_amount
        +bool append_text
    }

    class GNCImportMatchInfo {
        +Transaction* trans
        +Split* split
        +gint probability
        +bool update_proposed
    }

    GNCImportMainMatcher o-- "*" GNCImportTransInfo : manages
    GNCImportTransInfo o-- "*" GNCImportMatchInfo : contains potential matches
```

This framework handles:

- **Duplicate detection and matching** between imported transactions and existing ones.
- **User review and action selection** to add, update, clear, or skip transactions.
- **Data validation and conflict resolution** to ensure imported data integrity.

The `GNCImportMainMatcher` is the UI front-end for handling these import interactions, organizing transactions and their possible matches.

_Sources: [gnucash/import-export/import-backend.cpp:74-108](), [gnucash/import-export/import-main-matcher.cpp:52-110]()_

---

## Transaction Matching Process

The transaction matcher component orchestrates the comparison between imported transactions and those already in the database. Its process overview is:

```mermaid
flowchart TD
    ImportFile["Import File"] --> FormatHandler["Format-specific Handler"]
    FormatHandler --> Transactions["Parsed Transactions"]
    Transactions --> MatchEngine["Match Engine"]
    MatchEngine --> Matcher["Transaction Matcher UI"]

    ExistingTrans["Existing Transactions<br/>in Database"] --> MatchEngine

    Matcher --> UserReview{"User Review"}
    UserReview -->|"Add as New"| AddNew["Add New Transaction"]
    UserReview -->|"Update Existing"| UpdateExisting["Update Existing Transaction"]
    UserReview -->|"Clear Existing"| ClearExisting["Mark Existing as Cleared"]
    UserReview -->|"Skip"| Skip["Ignore Transaction"]

    AddNew --> GncDatabase["GnuCash Database"]
    UpdateExisting --> GncDatabase
    ClearExisting --> GncDatabase
```

**Key details:**

- Matching considers date proximity, amounts, description similarity, etc.
- The system ranks potential matches by probability.
- Users interact with the matcher UI to resolve conflicts by choosing the appropriate action per transaction.
- The selected actions are then committed to the GnuCash database.

_Sources: [gnucash/import-export/import-main-matcher.cpp:145-168](), [gnucash/import-export/import-main-matcher.cpp:404-451](), [gnucash/import-export/import-main-matcher.cpp:528-597]()_

---

## CSV Import Assistant

CSV file imports use a dedicated assistant that guides the user through file selection, data configuration, mapping, and import.

```mermaid
sequenceDiagram
    participant User
    participant CSVAssistant as "CSV Import Assistant"
    participant Parser as "CSV/FW Parser"
    participant Matcher as "Transaction Matcher"
    participant Database as "GnuCash Database"

    User->>CSVAssistant: Select CSV or Fixed-Width file
    CSVAssistant->>Parser: Load and Parse file
    Parser-->>CSVAssistant: Parsed structured data

    User->>CSVAssistant: Select encoding, delimiters, columns, mapping, base account
    CSVAssistant->>Parser: Reparse with updated settings
    Parser-->>CSVAssistant: Updated parsed data

    CSVAssistant->>Matcher: Provide transactions for matching
    Matcher->>User: Display potential matches and options
    User->>Matcher: Confirm actions for each transaction

    Matcher->>Database: Apply actions
```

Features include:

- Support for CSV and fixed-width formats
- Row skipping (head/trail/alternate)
- Encoding and delimiter configuration
- Column mapping to transaction properties, including multi-split support
- Account matching assistance
- Ability to save/load import settings presets

_Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:151-179](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:465-503]()_

---

## Transaction Property Mapping

Within CSV import, users map columns in the source file to specific GnuCash transaction properties. These properties fall into transaction-level and split-level categories:

```mermaid
classDiagram
    class GncTransPropType {
        <<enumeration>>
        NONE
        UNIQUE_ID
        DATE
        NUM
        DESCRIPTION
        NOTES
        COMMODITY
        VOID_REASON
        ACTION
        ACCOUNT
        AMOUNT
        AMOUNT_NEG
        VALUE
        VALUE_NEG
        PRICE
        MEMO
        REC_STATE
        REC_DATE
        TACTION
        TACCOUNT
        TAMOUNT
        TAMOUNT_NEG
        TMEMO
        TREC_STATE
        TREC_DATE
    }

    class GncPreTrans {
        +date_format
        +multi_split
        +differ()
        +date
        +num
        +desc
        +notes
        +currency
        +void_reason
        +set(prop_type, value)
        +verify_essentials()
        +create_trans()
    }

    class GncPreSplit {
        +date_format
        +currency_format
        +action
        +account
        +amount
        +amount_neg
        +value
        +value_neg
        +price
        +memo
        +rec_state
        +rec_date
        +set(prop_type, value)
        +create_split()
    }

    GncPreSplit --> GncPreTrans : references
```

- **Transaction properties** include date, unique ID, description, notes, commodity, and void reason.
- **Split properties** cover account, amounts, memo, and reconciliation flags.
- Multi-split mode allows multiple lines in the import file to represent splits of a single transaction.

_Sources: [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:49-78](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:56-82](), [gnucash/import-export/csv-imp/gnc-import-tx.cpp:144-166]()_

---

## OFX Import

The OFX import module handles Open Financial Exchange files, a widely supported format from banks and financial institutions.

Key points:

- Supports both banking and investment accounts
- Processes statement-level information including opening and closing balances, dates
- Can reconcile imported transactions against account statements
- Uses an integrated OFX library to parse and extract data

This module integrates with the generic import framework to present imported transactions for user matching and confirmation.

_Sources: [gnucash/import-export/ofx/gnc-ofx-import.cpp:70-85](), [gnucash/import-export/ofx/CMakeLists.txt:4-8]()_

---

## Online Banking Integration (AqBanking)

GnuCash integrates with AqBanking, providing direct online banking support especially popular in European markets.

Capabilities include:

- Direct bank connections via HBCI/FinTS, OFX Direct Connect, and others
- Downloading transactions and statements automatically
- Handling bank transfers and requests initiated from GnuCash
- Seamlessly plugs into the generic import framework for standard processing of transactions

_Sources: [gnucash/import-export/aqb/CMakeLists.txt:6-21]()_

---

## Export Functionality

Export in GnuCash is primarily supported through:

- **File Save As...** dialog to export in native or other GnuCash-compatible file formats.
- **Report generation** that can be saved or exported (HTML, PDF, CSV).
- **CSV Export** from register views or reports.

Unlike the import subsystem, export lacks a dedicated analogous framework but is incorporated into UI components and report modules.

---

## Account Matching

Matching imported account references to GnuCash accounts is an essential step to correctly assign transactions.

```mermaid
flowchart TD
    ImportedAccount["Imported Account<br/>Information"] --> AccountMatcher["Account Matcher"]
    GnuCashAccounts["GnuCash Account Hierarchy"] --> AccountMatcher

    AccountMatcher --> AutoMatch{"Automatic Match Found?"}
    AutoMatch -->|"Yes"| UseExisting["Use Existing Account"]
    AutoMatch -->|"No"| UserPrompt["Prompt User"]

    UserPrompt --> UserChoice{"User Choice"}
    UserChoice -->|"Select Existing"| UseExisting
    UserChoice -->|"Create New"| CreateNew["Create New Account"]

    UseExisting --> NameMap["Add to Account Name Map"]
    CreateNew --> NameMap

    NameMap --> FutureImports["Used for Future Imports"]
```

- Attempts automatic mapping of imported account names to existing accounts
- Prompts user to resolve ambiguities or create new accounts
- Maintains a persistent map for repeated imports

_Sources: [gnucash/import-export/import-account-matcher.h:40-50](), [gnucash/gtkbuilder/dialog-account-picker.glade:10-160]()_

---

## Import Settings Management

GnuCash allows users to save and reuse import settings for different formats and import scenarios.

- Supports user-defined and preset configurations
- CSV import settings include delimiters, encoding, column mappings, skipped rows, and file format choices
- Settings can be loaded, saved, and deleted via the import assistants

This enhances repeatability and streamlines recurring imports.

_Sources: [gnucash/import-export/csv-imp/gnc-imp-settings-csv-tx.cpp:46-101](), [gnucash/import-export/csv-imp/gnc-imp-settings-csv.hpp:40-50]()_

---

## Error Handling and Validation

Robust validation is integral to the import process, covering:

- **File parsing errors:** Invalid encodings, unsupported formats, malformed structure.
- **Data validation:** Type checks for dates, amounts, and account references.
- **Required fields validation:** Ensuring mandatory transaction properties are present.
- **Account validation:** Verifying accounts exist or can be created.
- **Balance checks:** Verifying split transactions balance to zero.

The UI surfaces errors and warnings, allowing users to correct issues before the final import.

_Sources: [gnucash/import-export/csv-imp/gnc-import-tx.cpp:427-494](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:123-183]()_

---

## Example: CSV Import Workflow

Typical CSV import steps in GnuCash:

1. Launch CSV Import Assistant (File → Import → Import Transactions from CSV)
2. Select the file to import
3. Configure import options:
   - Encoding (e.g. UTF-8)
   - File format (CSV or fixed-width)
   - Delimiters or column widths
   - Row skipping (head, tail, alternate rows)
4. Map columns to transaction properties
5. Match imported accounts to GnuCash accounts or set a base account
6. Review transactions in the transaction matcher dialog
7. Choose actions to add, update, clear, or skip transactions
8. Confirm and complete import
9. Optionally save import settings for future use

This workflow ensures flexible and accurate import handling for diverse CSV data sources.

_Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:468-684]()_

---

## Summary

GnuCash offers a flexible, modular import/export system focused on importing financial data from multiple popular formats through a unified generic framework. Key features include robust transaction matching, error handling, user-guided reconciliation, and persistent account mapping for repeated imports. The CSV import assistant exemplifies the sophisticated UI-driven workflows supported.

The export capabilities, while less centralized, cover essential use cases including native file export and report data extraction.

For developers, the principal components of interest include:

- The generic import framework (`import-backend`, `import-main-matcher`)
- Format-specific handlers for CSV, OFX, QIF, and AqBanking
- Transaction property models (`GncPreTrans`, `GncPreSplit`)
- Account matcher system and import settings management

Further technical details and specific format documentation are available in the child pages:

- [Generic Transaction Import Framework](#4.1)
- [CSV Import](#4.2)
- [QIF and OFX Import](#4.3)
- [Data Storage Backends](#4.4)

---

### Sources

- gnucash/import-export/import-backend.cpp:45-72,74-108
- gnucash/import-export/import-main-matcher.cpp:52-110,145-168,404-451,528-597
- gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:30-65,151-179,465-503,468-684
- gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:49-78
- gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:56-82,123-183
- gnucash/import-export/ofx/gnc-ofx-import.cpp:70-85
- gnucash/import-export/aqb/CMakeLists.txt:6-21
- gnucash/import-export/import-account-matcher.h:40-50
- gnucash/gtkbuilder/dialog-account-picker.glade:10-160
- gnucash/import-export/csv-imp/gnc-imp-settings-csv-tx.cpp:46-101
- gnucash/import-export/csv-imp/gnc-imp-settings-csv.hpp:40-50

---

