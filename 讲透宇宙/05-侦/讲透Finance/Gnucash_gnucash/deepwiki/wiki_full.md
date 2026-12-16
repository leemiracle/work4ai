# Page: GnuCash Overview

# GnuCash Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.2018](ChangeLog.2018)
- [ChangeLog.2024](ChangeLog.2024)
- [DOCUMENTERS](DOCUMENTERS)
- [HACKING](HACKING)
- [LICENSE](LICENSE)
- [NEWS](NEWS)
- [README](README)
- [README.dependencies](README.dependencies)
- [README.git](README.git)
- [bindings/guile/test/CMakeLists.txt](bindings/guile/test/CMakeLists.txt)
- [bindings/python/example_scripts/get_quotes.pl](bindings/python/example_scripts/get_quotes.pl)
- [bindings/python/example_scripts/invoice_export_doxygen.txt](bindings/python/example_scripts/invoice_export_doxygen.txt)
- [borrowed/README](borrowed/README)
- [common/config.h.cmake.in](common/config.h.cmake.in)
- [common/test-core/CMakeLists.txt](common/test-core/CMakeLists.txt)
- [gnucash/CMakeLists.txt](gnucash/CMakeLists.txt)
- [gnucash/environment.in](gnucash/environment.in)
- [gnucash/generate-gnc-script](gnucash/generate-gnc-script)
- [gnucash/gnome-utils/CMakeLists.txt](gnucash/gnome-utils/CMakeLists.txt)
- [gnucash/gnome-utils/test/CMakeLists.txt](gnucash/gnome-utils/test/CMakeLists.txt)
- [gnucash/gnome/CMakeLists.txt](gnucash/gnome/CMakeLists.txt)
- [gnucash/html/CMakeLists.txt](gnucash/html/CMakeLists.txt)
- [gnucash/import-export/qif-imp/CMakeLists.txt](gnucash/import-export/qif-imp/CMakeLists.txt)
- [gnucash/report/CMakeLists.txt](gnucash/report/CMakeLists.txt)
- [gnucash/report/reports/CMakeLists.txt](gnucash/report/reports/CMakeLists.txt)
- [gnucash/report/reports/support/CMakeLists.txt](gnucash/report/reports/support/CMakeLists.txt)
- [gnucash/report/stylesheets/CMakeLists.txt](gnucash/report/stylesheets/CMakeLists.txt)
- [gnucash/report/test/CMakeLists.txt](gnucash/report/test/CMakeLists.txt)
- [libgnucash/app-utils/CMakeLists.txt](libgnucash/app-utils/CMakeLists.txt)
- [libgnucash/app-utils/test/CMakeLists.txt](libgnucash/app-utils/test/CMakeLists.txt)
- [libgnucash/core-utils/CMakeLists.txt](libgnucash/core-utils/CMakeLists.txt)
- [libgnucash/core-utils/gnc-environment.c](libgnucash/core-utils/gnc-environment.c)
- [libgnucash/core-utils/gnc-filepath-utils.cpp](libgnucash/core-utils/gnc-filepath-utils.cpp)
- [libgnucash/core-utils/gnc-filepath-utils.h](libgnucash/core-utils/gnc-filepath-utils.h)
- [libgnucash/core-utils/gnc-path.c](libgnucash/core-utils/gnc-path.c)
- [libgnucash/core-utils/gnc-path.h](libgnucash/core-utils/gnc-path.h)
- [libgnucash/core-utils/gncla-dir.h.in](libgnucash/core-utils/gncla-dir.h.in)
- [libgnucash/core-utils/test/CMakeLists.txt](libgnucash/core-utils/test/CMakeLists.txt)
- [libgnucash/core-utils/test/gtest-path-utilities.cpp](libgnucash/core-utils/test/gtest-path-utilities.cpp)
- [libgnucash/core-utils/test/test-userdata-dir-invalid-home.c](libgnucash/core-utils/test/test-userdata-dir-invalid-home.c)
- [libgnucash/core-utils/test/test-userdata-dir.c](libgnucash/core-utils/test/test-userdata-dir.c)
- [libgnucash/engine/CMakeLists.txt](libgnucash/engine/CMakeLists.txt)
- [libgnucash/engine/qoflog.cpp](libgnucash/engine/qoflog.cpp)
- [libgnucash/engine/test/CMakeLists.txt](libgnucash/engine/test/CMakeLists.txt)
- [libgnucash/engine/test/test-guid.cpp](libgnucash/engine/test/test-guid.cpp)
- [libgnucash/tax/CMakeLists.txt](libgnucash/tax/CMakeLists.txt)
- [po/POTFILES.in](po/POTFILES.in)

</details>





GnuCash is a comprehensive personal and small-business financial accounting software that implements double-entry bookkeeping for tracking bank accounts, stocks, income, expenses, and investments. This page provides a technical overview of the GnuCash codebase architecture, its key components, and how they interact to form a complete accounting system.

For information about building GnuCash from source, see [Project Structure and Development](#1.1). For details on the build system, see [Build System](#1.2).

## System Architecture Overview

GnuCash is designed with a modular architecture that separates the financial engine core from the user interface and other components.

```mermaid
graph TD
    CoreEngine["Financial Engine Core"] -->|"provides data"| GUIFramework["GUI Framework"]
    CoreEngine -->|"used by"| ImportSystem["Import Systems"]
    CoreEngine -->|"used by"| ReportSystem["Report System"]
    CoreEngine -->|"used by"| QuotesSystem["Quotes System"]
    
    GUIFramework -->|"contains"| RegisterDisplay["Register Display"]
    GUIFramework -->|"contains"| AccountTree["Account Tree"]
    GUIFramework -->|"contains"| ReportWindow["Report Window"]
    
    ImportSystem -->|"interacts with"| GUIFramework
    ReportSystem -->|"renders to"| GUIFramework
    
    CoreEngine -->|"stored in"| BackendSystem["Backend System"]
    BackendSystem -->|"implements"| XMLBackend["XML Backend"]
    BackendSystem -->|"implements"| SQLBackend["SQL Backend"]
```

Sources: [CMakeLists.txt:1-100](), [libgnucash/engine/Account.cpp:1-50](), [libgnucash/engine/Transaction.cpp:1-50]()

## Core Financial Engine

The core financial engine implements a double-entry accounting model where every transaction must balance (debits equal credits). It is built around several fundamental data structures:

### Key Data Model

```mermaid
classDiagram
    QofInstance <|-- Account
    QofInstance <|-- Transaction
    QofInstance <|-- Split
    
    QofBook "1" *-- "*" Account : contains
    QofBook "1" *-- "*" Transaction : contains
    
    Account "1" *-- "*" Split : contains
    Transaction "1" *-- "*" Split : contains
    
    Split "1" --> "1" Account : references
    Split "1" --> "1" Transaction : part of
    
    class QofInstance {
        +GncGUID guid
        +KvpFrame* kvp
        +QofBook* book
    }
    
    class QofBook {
        +hash_of_collections
        +data_tables
        +bool book_open
        +bool session_dirty
    }
    
    class Account {
        +string name
        +string code
        +GNCAccountType type
        +Account* parent
        +SplitsVec splits
        +AccountVec children
        +gnc_commodity* commodity
    }
    
    class Transaction {
        +string num
        +string description
        +time64 date_posted
        +SplitsVec splits
        +gnc_commodity* currency
    }
    
    class Split {
        +Account* account
        +Transaction* parent
        +string memo
        +string action
        +gnc_numeric amount
        +gnc_numeric value
    }
```

Sources: [libgnucash/engine/Account.cpp:285-414](), [libgnucash/engine/Transaction.cpp:60-200](), [libgnucash/engine/Split.cpp:1-100](), [libgnucash/engine/qofbook.cpp:90-175]()

### QofBook (Dataset Container)

`QofBook` is the top-level container that holds all financial data for a GnuCash file. It manages collections of accounts, transactions, and other entities, and tracks whether the dataset has unsaved changes. Every entity in GnuCash belongs to exactly one `QofBook`.

```cpp
typedef struct _QofBook QofBook;
```

Key features:
- Maintains collections of all objects (accounts, transactions, etc.)
- Tracks dirty state (unsaved changes)
- Handles backend connections for data storage
- Supports book options through KVP (Key-Value Pair) frames

Sources: [libgnucash/engine/qofbook.cpp:289-301](), [libgnucash/engine/qofbook.cpp:374-408]()

### Account Hierarchy

Accounts represent categories for financial data and can be arranged in a hierarchical tree structure. Each account has a type that determines how it's used and displayed.

Account types in GnuCash:

| Account Type | Description |
|--------------|-------------|
| BANK         | Savings or checking accounts held at a bank |
| CASH         | Physical cash holdings |
| CREDIT       | Credit card accounts |
| ASSET        | General assets |
| LIABILITY    | General liabilities |
| STOCK        | Stock and equity investments |
| MUTUAL       | Mutual fund investments |
| INCOME       | Income sources |
| EXPENSE      | Expense categories |
| EQUITY       | Equity accounts (balances the balance sheet) |
| RECEIVABLE   | Accounts receivable (business) |
| PAYABLE      | Accounts payable (business) |
| TRADING      | Used for multi-currency transactions |

Sources: [libgnucash/engine/Account.h:104-173](), [libgnucash/engine/Account.cpp:148-186]()

### Transactions and Splits

Transactions represent financial events (like purchases, deposits, or transfers) and consist of two or more splits that must balance to zero. Each transaction has attributes like date, description, and number.

Splits are the fundamental accounting units, representing individual entries in accounts. Each split belongs to exactly one transaction and one account, and has an amount and value (which may differ when currencies are involved).

Sources: [libgnucash/engine/Transaction.cpp:633-700](), [libgnucash/engine/Split.cpp:1-100]()

### Transaction Editing Workflow

GnuCash implements a two-phase commit pattern for editing transactions:

1. **Begin Edit**: Call `xaccTransBeginEdit()` to start editing a transaction
2. **Make Changes**: Modify the transaction and its splits
3. **Commit or Rollback**: Call `xaccTransCommitEdit()` to save changes or `xaccTransRollbackEdit()` to discard them

This pattern ensures that transactions always remain balanced and that all necessary event notifications are sent.

Sources: [libgnucash/engine/Transaction.cpp:763-893]()

### Key-Value Pair (KVP) System

The KVP system allows attaching arbitrary data to accounts, transactions, and other entities. It's implemented through `KvpFrame` and `KvpValue` classes and supports various value types including strings, numeric values, time values, GUIDs, lists, and nested frames.

```mermaid
classDiagram
    KvpFrame "1" *-- "*" KvpValue : contains
    KvpValue "0..1" *-- "1" KvpFrame : may contain
    
    class KvpFrame {
        +map_type m_valuemap
        +set(string key, KvpValue* value)
        +get(string key)
        +get_path(Path path)
    }
    
    class KvpValue {
        +Type type
        +union data
        +get~T~()
    }
```

The KVP system is used extensively for storing metadata such as:
- Transaction notes
- Online banking information
- Import details
- Business data

Sources: [libgnucash/engine/kvp-frame.cpp:42-130](), [libgnucash/engine/kvp-value.cpp:1-50]()

## User Interface Architecture

GnuCash's user interface is built using the GTK framework and follows a plugin-based architecture.

### Main Window and Plugin System

```mermaid
graph TD
    MainWindow["GncMainWindow<br>(GTK Application Window)"] --> PluginManager["Plugin Manager"]
    
    PluginManager --> BasicPlugin["Basic Commands Plugin"]
    PluginManager --> BusinessPlugin["Business Plugin"]
    PluginManager --> BudgetPlugin["Budget Plugin"]
    PluginManager --> ReportPlugin["Report Plugin"]
    
    MainWindow --> PageNotebook["Notebook<br>(holds pages)"]
    
    PageNotebook --> RegisterPage["Register Page"]
    PageNotebook --> AccountTreePage["Account Tree Page"]
    PageNotebook --> ReportPage["Report Page"]
    
    RegisterPage --> GnucashSheet["GnucashSheet<br>(Transaction Display)"]
```

The main window serves as a container for various plugin-provided interface elements. The plugin system allows extending GnuCash's functionality in a modular way. Each plugin can add:
- New page types
- Menu items
- Toolbar actions
- Preferences panels

Sources: [gnucash/gnome-utils/gnc-file.c:1-100]()

### Register Display

The register display (`GnucashSheet`) provides a spreadsheet-like interface for viewing and editing transactions. It's one of the primary ways users interact with their financial data and supports:
- In-place editing
- Transaction auto-completion
- Sorting and filtering
- Multi-line transactions

Sources: [gnucash/gnome/gnc-split-reg.c:1-50]()

## Data Storage and Backend

GnuCash supports multiple storage backends:

1. **XML**: The default format using libxml2
2. **SQL**: Support for MySQL, PostgreSQL, and SQLite through libdbi

The backend system is designed to be pluggable, allowing different storage mechanisms to be used with the same financial engine. Each backend implements the `QofBackend` interface, providing methods for loading, saving, and querying data.

Sources: [libgnucash/engine/qofbook.cpp:439-445]()

## Import/Export Systems

GnuCash provides mechanisms to import and export financial data in various formats.

### Import Framework

```mermaid
flowchart TD
    ImportSystem["Generic Import Framework"] --> ImportBackend["Import Backend"]
    ImportBackend --> Matchers["Matching System<br>(Transaction/Account)"]
    
    ImportSystem --> FormatHandlers["Format-Specific Handlers"]
    FormatHandlers --> OFXImport["OFX Import"]
    FormatHandlers --> QIFImport["QIF Import"]
    FormatHandlers --> CSVImport["CSV Import"]
    
    ImportSystem --> ImportUI["Import User Interface"]
    ImportUI --> TransactionMatcher["Transaction Matcher<br>Dialog"]
    ImportUI --> CSVAssistant["CSV Import<br>Assistant"]
```

The import system includes a Bayesian transaction matcher (found in the Import Map Editor) that helps identify duplicate transactions and can automatically assign accounts based on transaction descriptions and other attributes.

Sources: [gnucash/gnome/dialog-imap-editor.c:42-92]()

## Technology Stack

GnuCash is built using the following key technologies:

- **C/C++**: Core implementation language
- **GTK**: Graphical user interface toolkit
- **Guile (Scheme)**: Used for reports and extensibility
- **XML/libxml2**: For XML file storage
- **SQL/libdbi**: For database storage
- **Boost**: For various C++ utilities
- **ICU**: For internationalization

The codebase requires various dependencies as specified in the `README.dependencies` file, including:
- `gcc` or `clang` (C++17 compiler) [README.dependencies:56]()
- `cmake` (3.14.5 or later) [README.dependencies:57]()
- `glib2` (2.68.1 or later) [README.dependencies:58]()
- `gtk+3` (3.22.30 or later) [README.dependencies:59]()
- `guile` (3.0, 2.2, or 2.0.9 with regex support) [README.dependencies:60-62]()
- `libxml2` (2.9.4 or later) [README.dependencies:63]()
- `gettext` (0.20 or later) [README.dependencies:64-66]()
- `libxslt`, including `xsltproc` [README.dependencies:67]()
- `ICU` (International Components for Unicode) [README.dependencies:68-69]()
- `boost` (1.67.0 or later, including `date_time`, `filesystem`, `locale`, `program_options`, `regex` libraries) [README.dependencies:70-74]()
- `swig` (3.0.12 or later) [README.dependencies:75]()
- `webkit` (2.4.11 for Windows, 2.14.1 for others) [README.dependencies:76-77]()
- `googletest` (1.8.0 or later, including `googlemock`) [README.dependencies:78-81]()
- `libdbi` (0.8.3 or later, with `libdbd-sqlite3`, `libdbd-mysql`, or `libdbd-pgsql`) [README.dependencies:83-85]()
- `zlib` [README.dependencies:87]()

Optional dependencies include `aqbanking`, `gwenhywfar`, `python` bindings, `libofx`, `libsecret`, and `gtk-mac-integration` [README.dependencies:90-101]().

Sources: [README.dependencies:56-101]()

## Additional Features

### Business Accounting

GnuCash includes a business module with features for:
- Customer and vendor management
- Invoicing and bill payment
- Accounts receivable and accounts payable
- Tax and billing terms

Sources: [AUTHORS:86-94]()

### Reports

GnuCash provides a rich reporting system implemented in Scheme (Guile), supporting:
- Standard financial reports (Balance Sheet, Income Statement, Cash Flow)
- Budget reports
- Investment reports
- Tax reports
- Custom report creation

Sources: [AUTHORS:73-75]()

### Investment Tracking

For investment accounts, GnuCash offers specialized features:
- Stock/mutual fund price tracking
- Dividend and interest handling
- Capital gains calculation
- Online price quotes via Finance::Quote
- Lot management for investments

Sources: [AUTHORS:11-11](), [NEWS:36-36]()

This overview provides a high-level understanding of GnuCash's architecture and main components. For more detailed information on specific aspects, refer to the relevant wiki pages linked throughout this document.

---

# Page: Project Structure and Development

# Project Structure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-docker.yml](.github/workflows/ci-docker.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/mac-tests.yaml](.github/workflows/mac-tests.yaml)
- [AUTHORS](AUTHORS)
- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.2018](ChangeLog.2018)
- [ChangeLog.2024](ChangeLog.2024)
- [ChangeLog.2025](ChangeLog.2025)
- [DOCUMENTERS](DOCUMENTERS)
- [HACKING](HACKING)
- [LICENSE](LICENSE)
- [NEWS](NEWS)
- [README](README)
- [README.dependencies](README.dependencies)
- [README.git](README.git)
- [bindings/python/example_scripts/get_quotes.pl](bindings/python/example_scripts/get_quotes.pl)
- [bindings/python/example_scripts/invoice_export_doxygen.txt](bindings/python/example_scripts/invoice_export_doxygen.txt)
- [borrowed/README](borrowed/README)
- [common/cmake_modules/CMakeLists.txt](common/cmake_modules/CMakeLists.txt)
- [common/cmake_modules/GncAddGSchemaTargets.cmake](common/cmake_modules/GncAddGSchemaTargets.cmake)
- [common/cmake_modules/GncAddSchemeTargets.cmake](common/cmake_modules/GncAddSchemeTargets.cmake)
- [common/cmake_modules/GncAddTest.cmake](common/cmake_modules/GncAddTest.cmake)
- [common/cmake_modules/GncFindLibm.cmake](common/cmake_modules/GncFindLibm.cmake)
- [common/cmake_modules/MakeDist.cmake](common/cmake_modules/MakeDist.cmake)
- [common/cmake_modules/MakeDistCheck.cmake](common/cmake_modules/MakeDistCheck.cmake)
- [common/config.h.cmake.in](common/config.h.cmake.in)
- [libgnucash/backend/xml/test/CMakeLists.txt](libgnucash/backend/xml/test/CMakeLists.txt)
- [libgnucash/backend/xml/test/README](libgnucash/backend/xml/test/README)
- [libgnucash/backend/xml/test/gtest-load-save-files.cpp](libgnucash/backend/xml/test/gtest-load-save-files.cpp)
- [libgnucash/backend/xml/test/gtest-xml-contents.cpp](libgnucash/backend/xml/test/gtest-xml-contents.cpp)
- [libgnucash/backend/xml/test/test-files/CMakeLists.txt](libgnucash/backend/xml/test/test-files/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/load-save/CMakeLists.txt](libgnucash/backend/xml/test/test-files/load-save/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/load-save/README](libgnucash/backend/xml/test/test-files/load-save/README)
- [libgnucash/backend/xml/test/test-files/load-save/bug-746937-sx-split-order.gnucash](libgnucash/backend/xml/test/test-files/load-save/bug-746937-sx-split-order.gnucash)
- [libgnucash/backend/xml/test/test-files/load-save/sample1.gnucash](libgnucash/backend/xml/test/test-files/load-save/sample1.gnucash)
- [libgnucash/backend/xml/test/test-files/xml-contents/CMakeLists.txt](libgnucash/backend/xml/test/test-files/xml-contents/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/xml-contents/xml-datafile.gnucash](libgnucash/backend/xml/test/test-files/xml-contents/xml-datafile.gnucash)
- [libgnucash/backend/xml/test/test-load-xml2.cpp](libgnucash/backend/xml/test/test-load-xml2.cpp)
- [libgnucash/quotes/CMakeLists.txt](libgnucash/quotes/CMakeLists.txt)
- [libgnucash/quotes/README](libgnucash/quotes/README)
- [util/ci/actions/archlinux-test/Dockerfile](util/ci/actions/archlinux-test/Dockerfile)
- [util/ci/actions/archlinux-test/action.yaml](util/ci/actions/archlinux-test/action.yaml)
- [util/ci/actions/archlinux-test/entrypoint.sh](util/ci/actions/archlinux-test/entrypoint.sh)

</details>



This page provides an overview of the GnuCash repository structure, organization of code, and development practices. It's intended for developers who want to understand how the codebase is structured and how to contribute to the project. For information about the build system specifically, see [Build System](#1.2).

## Repository Organization

GnuCash is organized into several major directories, each with a specific purpose in the overall architecture.

```mermaid
graph TD
    root["GnuCash Repository"] --> borrowed["borrowed/"]
    root --> bindings["bindings/"]
    root --> common["common/"]
    root --> data["data/"]
    root --> doc["doc/"]
    root --> gnucash["gnucash/"]
    root --> libgnucash["libgnucash/"]
    root --> po["po/"]
    root --> test-templates["test-templates/"]
    root --> util["util/"]
    
    borrowed --> |"External dependencies"| b_code["External Code"]
    bindings --> |"Language bindings"| python["Python"]
    
    libgnucash --> |"Core financial engine"| core["core/"]
    libgnucash --> |"Backend storage"| backend["backend/"]
    libgnucash --> |"Engine utilities"| engine["engine/"]
    libgnucash --> |"Module system"| module["module/"]
    libgnucash --> |"Application utilities"| app_utils["app-utils/"]
    
    gnucash --> |"Main application"| g_src["src/"]
    gnucash --> |"Reports"| report["report/"]
    gnucash --> |"Plugins"| plugins["plugins/"]
    gnucash --> |"GUI components"| gnome["gnome/"]
    
    data --> |"Default account templates"| accounts["accounts/"]
    data --> |"UI definitions"| ui["ui/"]
    
    po --> |"Translations"| lang["Language files (.po)"]
```
Sources: [CMakeLists.txt:854-868]()

### Directory Descriptions

- **borrowed/**: External code needed to build GnuCash but not widely available [borrowed/README]()
- **bindings/**: Language bindings, primarily Python [bindings/python/example_scripts/invoice_export_doxygen.txt](), [bindings/python/example_scripts/get_quotes.pl]()
- **common/**: Shared utilities and common code, including CMake modules [common/cmake_modules/CMakeLists.txt]()
- **data/**: Configuration files, account templates, UI definitions
- **doc/**: Documentation files
- **gnucash/**: Main application code including GUI, reports, and plugins
- **libgnucash/**: Core libraries containing the financial engine, backend storage, and module system [libgnucash/backend/xml/test/README]()
- **po/**: Translation files for internationalization
- **test-templates/**: Templates for tests
- **util/**: Utility scripts for development and maintenance, including CI scripts [util/ci/actions/archlinux-test/action.yaml]()

## Core Subsystems

GnuCash consists of several subsystems that work together to provide financial management functionality.

```mermaid
graph TD
    subgraph "Financial Engine Core"
        QofInstance["QofInstance"] --> Account["Account"]
        QofInstance --> Transaction["Transaction"]
        QofInstance --> Split["Split"]
        QofBook["QofBook"] --- QofInstance
        KvpFrame["KvpFrame"] --- QofInstance
        Account --- Split
        Transaction --- Split
    end
    
    subgraph "User Interface"
        GncMainWindow["GncMainWindow"] --- PageNotebook["PageNotebook"]
        GncMainWindow --- PluginManager["PluginManager"]
        PageNotebook --- RegisterPage["RegisterPage"]
        PageNotebook --- AccountTreePage["AccountTreePage"]
        PageNotebook --- ReportPage["ReportPage"]
        RegisterPage --- GnucashSheet["GnucashSheet"]
    end
    
    subgraph "Import/Export"
        ImportSystem["ImportSystem"] --- FormatHandlers["FormatHandlers"]
        FormatHandlers --- OFXImport["OFXImport"]
        FormatHandlers --- QIFImport["QIFImport"]
        FormatHandlers --- CSVImport["CSVImport"]
    end
    
    subgraph "Reports"
        ReportSystem["ReportSystem"] --- StandardReports["StandardReports"]
        ReportSystem --- BusinessReports["BusinessReports"]
        ReportSystem --- CustomReports["CustomReports"]
    end
    
    "Financial Engine Core" --> "User Interface"
    "Financial Engine Core" --> "Import/Export"
    "Financial Engine Core" --> "Reports"
```
Sources: [NEWS:99-104](), [NEWS:45-46]()

## Build System

GnuCash uses CMake as its build system. The main configuration file is in the root directory, with additional configuration in subdirectories.

```mermaid
graph TD
    CMakeLists["CMakeLists.txt"] --> CommonCMake["common/cmake_modules/"]
    CMakeLists --> SubdirCMake["Subdirectory CMakeLists.txt"]
    CommonCMake --> |"Includes"| MacroAppend["MacroAppendForeach"]
    CommonCMake --> |"Includes"| GncAddSwigCommand["GncAddSwigCommand"]
    CommonCMake --> |"Includes"| GncAddSchemeTargets["GncAddSchemeTargets"]
    CommonCMake --> |"Includes"| GncAddGSchemaTargets["GncAddGSchemaTargets"]
    CommonCMake --> |"Includes"| GncAddTest["GncAddTest"]
    CommonCMake --> |"Includes"| MakeDistFiles["MakeDistFiles"]
    CommonCMake --> |"Includes"| MakeDistCheck["MakeDistCheck"]
    CMakeLists --> |"Configures"| ConfigH["common/config.h.cmake.in"]
    CMakeLists --> |"Sets"| BuildOptions["Build Options"]
    BuildOptions --> WITH_SQL["WITH_SQL (libdbi)"]
    BuildOptions --> WITH_AQBANKING["WITH_AQBANKING"]
    BuildOptions --> WITH_OFX["WITH_OFX (LibOFX)"]
    BuildOptions --> WITH_PYTHON["WITH_PYTHON"]
    BuildOptions --> ENABLE_BINRELOC["ENABLE_BINRELOC"]
    BuildOptions --> DISABLE_NLS["DISABLE_NLS"]
    BuildOptions --> COVERAGE["COVERAGE"]
    BuildOptions --> GUILE_COVERAGE["GUILE_COVERAGE"]
    BuildOptions --> LEAKS["LEAKS"]
    BuildOptions --> ODR["ODR"]
    BuildOptions --> COMPILE_GSCHEMAS["COMPILE_GSCHEMAS"]
    BuildOptions --> GNUCASH_BUILD_ID["GNUCASH_BUILD_ID"]
```
Sources: [CMakeLists.txt:1-58](), [CMakeLists.txt:60-80](), [CMakeLists.txt:83-84](), [common/config.h.cmake.in]()

Key build options, configurable via `cmake -D <OPTION>=<VALUE>`:
- `WITH_SQL`: Build with SQL (libdbi) support (default: ON) [CMakeLists.txt:64]()
- `WITH_AQBANKING`: Build with AQBanking (online banking and file import formats) support (default: ON) [CMakeLists.txt:65]()
- `WITH_OFX`: Compile with OFX support (needs LibOFX) (default: ON) [CMakeLists.txt:67]()
- `WITH_PYTHON`: Enable Python plugin and bindings (default: OFF) [CMakeLists.txt:68]()
- `ENABLE_BINRELOC`: Compile with binary relocation support (default: ON) [CMakeLists.txt:69]()
- `DISABLE_NLS`: Do not use Native Language Support (default: OFF) [CMakeLists.txt:70]()
- `COVERAGE`: Instrument a Debug or Asan build for coverage reporting (default: OFF) [CMakeLists.txt:71]()
- `GUILE_COVERAGE`: Compute testing coverage of Scheme code (default: OFF) [CMakeLists.txt:72]()
- `LEAKS`: Report leaks for tests in a non-Apple Asan build (default: OFF) [CMakeLists.txt:73]()
- `ODR`: Report One Definition Rule violations in tests in a non-Apple Asan build (default: OFF) [CMakeLists.txt:74]()
- `COMPILE_GSCHEMAS`: Compile the GSettings schema (default: ON) [CMakeLists.txt:80]()
- `GNUCASH_BUILD_ID`: Overrides the GnuCash build identification (default: VCS commit description) [CMakeLists.txt:84]()

## Development Workflow

The GnuCash development workflow follows standard Git-based open source practices with some project-specific considerations.

```mermaid
flowchart TD
    Clone["Clone Repository (git clone)"] --> SetupBuildEnv["Setup Build Environment (cmake, make)"]
    SetupBuildEnv --> CreateFeatureBranch["Create Feature Branch (git checkout -b)"]
    CreateFeatureBranch --> MakeCodeChanges["Make Code Changes"]
    MakeCodeChanges --> BuildLocal["Build Locally (make)"]
    BuildLocal --> RunTests["Run Tests (make check)"]
    RunTests -- "Passes" --> CommitChanges["Commit Changes (git commit)"]
    RunTests -- "Fails" --> MakeCodeChanges
    CommitChanges --> PushBranch["Push Branch (git push)"]
    PushBranch --> CreatePR["Create Pull Request (GitHub)"]
    CreatePR --> CodeReview["Code Review"]
    CodeReview -- "Approved" --> MergeToMain["Merge to Main (git merge/rebase)"]
    CodeReview -- "Needs changes" --> MakeCodeChanges
    MergeToMain --> ReleaseInclude["Included in Release"]
```
Sources: [README:185-190](), [HACKING:28-32](), [HACKING:34-36]()

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/Gnucash/gnucash.git
   cd gnucash
   ```
   Sources: [README:185-190]()

2. Configure build with CMake. It is recommended to use a separate build directory, preferably outside the source directory [HACKING:21-26]().
   ```bash
   mkdir build
   cd build
   cmake -D CMAKE_BUILD_TYPE=Debug ..
   ```
   Sources: [README:100]()

3. Build the project:
   ```bash
   make
   ```
   Sources: [README:137]()

### Making Changes

1. Create a feature branch:
   ```bash
   git checkout -b feature/my-feature
   ```

2. Make your changes, following coding standards [HACKING:15]().

3. Test your changes:
   ```bash
   make check
   ```
   Sources: [HACKING:70]()

4. Verify that the build still works with your changes:
   ```bash
   ninja distcheck
   ```
   Sources: [.github/workflows/ci-tests.yml:33]()

### Submitting Changes

As outlined in [README.git]():
1. For major changes, discuss them first on the mailing list (gnucash-devel@gnucash.org).
2. Ensure your changes do not break the build.
3. Consider working in a branch for major changes.
4. Add new developers to the `AUTHORS` file and appropriate documentation.
5. Submit changes as a patch to gnucash-devel@gnucash.org or as a pull request on GitHub.

## Release Process

GnuCash follows a time-based release process with version numbering following the format MAJOR.MINOR.PATCH.

```mermaid
graph LR
    Development["Development Phase"] --> FeatureFreeze["Feature Freeze"]
    FeatureFreeze --> BetaRelease["Beta Release"]
    BetaRelease --> BugFixes["Bug Fixing Phase"]
    BugFixes --> RCRelease["Release Candidate"]
    RCRelease --> FinalRelease["Final Release (e.g., 5.16)"]
    FinalRelease --> Maintenance["Maintenance"]
    Maintenance --> |"New cycle"| Development
```
Sources: [NEWS:3](), [CMakeLists.txt:24-25]()

The current version information is maintained in [CMakeLists.txt:24-25](), where the version is defined as part of the project configuration. For example, `VERSION 5.16` indicates the current version. The `GNUCASH_RESAVE_VERSION` is also set in [CMakeLists.txt:37]() and indicates changes affecting stored data structures.

## Continuous Integration (CI/CD)

GnuCash uses GitHub Actions for its Continuous Integration (CI) workflows. These workflows automatically build and test the codebase on various platforms and configurations upon every push and pull request.

```mermaid
graph TD
    PR_Push["Pull Request / Push to Repository"] --> GitHubActions["GitHub Actions"]
    GitHubActions --> Ubuntu22_CI["ci_tests_ubuntu-22 (Ubuntu 22.04)"]
    GitHubActions --> ASAN_CI["ci_tests_ASAN (Address Sanitizer)"]
    GitHubActions --> MacOS_CI["mac_tests (macOS-latest)"]
    GitHubActions --> Docker_CI["ci_docker (Arch Linux Docker)"]
    GitHubActions --> Coverage_CI["coverage (Code Coverage)"]

    Ubuntu22_CI --> Build_Ubuntu["Build GnuCash"]
    Ubuntu22_CI --> Test_Ubuntu["Run Tests (ninja distcheck)"]

    ASAN_CI --> Build_ASAN["Build with ASan"]
    ASAN_CI --> Test_ASAN["Run Tests with ASan (ninja check)"]

    MacOS_CI --> Build_MacOS["Build GnuCash"]
    MacOS_CI --> Test_MacOS["Run Tests (ninja check)"]

    Docker_CI --> Build_Docker["Build in Arch Linux Docker"]
    Docker_CI --> Test_Docker["Run Tests in Docker"]

    Coverage_CI --> Build_Coverage["Build with Coverage"]
    Coverage_CI --> Test_Coverage["Run Tests & Generate Coverage Report"]

    Test_Ubuntu -- "Failure" --> UploadArtifact_Ubuntu["Upload TestLog"]
    Test_ASAN -- "Failure" --> UploadArtifact_ASAN["Upload TestLog"]
    Test_MacOS -- "Failure" --> UploadArtifact_MacOS["Upload TestLog"]
```
Sources: [.github/workflows/ci-tests.yml](), [.github/workflows/mac-tests.yaml](), [.github/workflows/ci-docker.yml](), [.github/workflows/coverage.yml]()

The CI workflows include:
- **Ubuntu-22.04 CI Tests**: Builds and runs `ninja distcheck` on Ubuntu 22.04 [.github/workflows/ci-tests.yml:5-36]().
- **Address Sanitizer CI Tests**: Builds with Address Sanitizer (`-DCMAKE_BUILD_TYPE=Asan`) and runs `ninja check` to detect memory errors [.github/workflows/ci-tests.yml:41-72]().
- **macOS CI Tests**: Builds and runs `ninja check` on macOS, using pre-built dependencies [.github/workflows/mac-tests.yaml:5-52]().
- **Arch Linux Docker CI**: Builds and tests within an Arch Linux Docker container, installing dependencies via `pacman` [util/ci/actions/archlinux-test/Dockerfile]().
- **Code Coverage**: Builds with coverage instrumentation and generates a coverage report [common/cmake_modules/GncAddTest.cmake:131-154]().

## Contributing Guidelines

### Code Contribution Process

1. Discuss significant changes on the mailing list before implementation.
2. Follow the existing code style, as detailed in the GnuCash Wiki's CodingStandard [HACKING:15]().
3. Include appropriate tests for new functionality. Unit tests are implemented using Google Test [README.dependencies:78-81](), and Scheme tests are supported [common/cmake_modules/GncAddTest.cmake:130-183]().
4. Update documentation when necessary.
5. Add yourself to `AUTHORS` file for significant contributions [AUTHORS]().
6. Make sure your changes build and pass all tests before submitting.

### Documentation

Documentation contributors are listed in the [DOCUMENTERS]() file. If you contribute significant documentation, your name should be added here.

### Testing

All changes should include appropriate tests. The test suite can be run with `make check` from the build directory.
- C++ tests use Google Test [README.dependencies:78-81]().
- Scheme tests are added using `gnc_add_scheme_test` or `gnc_add_scheme_tests` CMake functions [common/cmake_modules/GncAddTest.cmake:130-183]().
- Test environment variables, such as `GNC_UNINSTALLED` and `GNC_BUILDDIR`, are set for tests [common/cmake_modules/GncAddTest.cmake:101]().
- Guile environment variables like `GUILE_LOAD_PATH` and `GUILE_LOAD_COMPILED_PATH` are configured for Scheme tests [common/cmake_modules/GncAddTest.cmake:78-81]().

## `data/` Directory Contents

The `data/` directory contains various configuration files and templates used by GnuCash.

```mermaid
graph TD
    DataDir["data/"] --> AccountsDir["accounts/"]
    DataDir --> UiDir["ui/"]
    DataDir --> CheckFormatsDir["check-formats/"]
    DataDir --> ReportStylesDir["report-styles/"]
    DataDir --> OtherDataFiles["Other Data Files"]

    AccountsDir --> AccountTemplates["Account Chart Templates (.gnucash)"]
    AccountsDir --> SampleAccounts["Sample Account Files (.gnucash)"]

    UiDir --> GtkUiFiles["GTK UI Definition Files (.ui)"]

    CheckFormatsDir --> CheckLayouts["Check Layout Definitions (.scm)"]

    ReportStylesDir --> ReportCSS["Report CSS Stylesheets (.css)"]
```

### `data/accounts/`

This subdirectory contains various account chart templates and sample GnuCash files. These templates provide predefined account structures for different types of businesses or personal finance needs.
- `sample1.gnucash`: A sample GnuCash file used for testing and demonstration [libgnucash/backend/xml/test/test-files/load-save/sample1.gnucash]().
- Other `.gnucash` files in this directory are typically templates for new users to start with a pre-configured chart of accounts.

### `data/check-formats/`

This directory holds Scheme files that define the layout and printing logic for checks. These files allow customization of check formats to match different paper stock and printer requirements.

### `data/ui/`

Contains GTK UI definition files (`.ui`) which describe the layout and widgets of various GnuCash dialogs and windows. These are typically XML files used by GtkBuilder.

### `data/report-styles/`

This directory contains CSS stylesheets (`.css`) used to format the output of various reports generated by GnuCash.

## Community Resources

- Mailing Lists:
  - gnucash-devel@gnucash.org - Development discussions [AUTHORS:5]().
  - gnucash-user@gnucash.org - User support.
  - gnucash-changes@gnucash.org - Commit notifications.

- IRC: #gnucash on Libera.Chat [AUTHORS:5]().

- Bug Tracker: https://bugs.gnucash.org/ [CMakeLists.txt:30]().
Sources: [AUTHORS:1-6](), [CMakeLists.txt:30]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.2018](ChangeLog.2018)
- [ChangeLog.2024](ChangeLog.2024)
- [DOCUMENTERS](DOCUMENTERS)
- [HACKING](HACKING)
- [LICENSE](LICENSE)
- [NEWS](NEWS)
- [README](README)
- [README.dependencies](README.dependencies)
- [README.git](README.git)
- [bindings/guile/test/CMakeLists.txt](bindings/guile/test/CMakeLists.txt)
- [bindings/python/CMakeLists.txt](bindings/python/CMakeLists.txt)
- [bindings/python/example_scripts/get_quotes.pl](bindings/python/example_scripts/get_quotes.pl)
- [bindings/python/example_scripts/invoice_export_doxygen.txt](bindings/python/example_scripts/invoice_export_doxygen.txt)
- [borrowed/README](borrowed/README)
- [cmake/CMakeLists.txt](cmake/CMakeLists.txt)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/cmake_modules/CMakeLists.txt](common/cmake_modules/CMakeLists.txt)
- [common/cmake_modules/GncAddGSchemaTargets.cmake](common/cmake_modules/GncAddGSchemaTargets.cmake)
- [common/cmake_modules/GncAddSchemeTargets.cmake](common/cmake_modules/GncAddSchemeTargets.cmake)
- [common/cmake_modules/GncAddSwigCommand.cmake](common/cmake_modules/GncAddSwigCommand.cmake)
- [common/cmake_modules/GncAddTest.cmake](common/cmake_modules/GncAddTest.cmake)
- [common/cmake_modules/GncFindLibm.cmake](common/cmake_modules/GncFindLibm.cmake)
- [common/cmake_modules/MacroAddSourceFileCompileFlags.cmake](common/cmake_modules/MacroAddSourceFileCompileFlags.cmake)
- [common/cmake_modules/MakeDist.cmake](common/cmake_modules/MakeDist.cmake)
- [common/cmake_modules/MakeDistCheck.cmake](common/cmake_modules/MakeDistCheck.cmake)
- [common/cmake_modules/MakeDistFiles.cmake](common/cmake_modules/MakeDistFiles.cmake)
- [common/config.h.cmake.in](common/config.h.cmake.in)
- [common/test-core/CMakeLists.txt](common/test-core/CMakeLists.txt)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/gnucash-cli.1.in](doc/gnucash-cli.1.in)
- [doc/gnucash.1.in](doc/gnucash.1.in)
- [gnucash/CMakeLists.txt](gnucash/CMakeLists.txt)
- [gnucash/gnome-utils/CMakeLists.txt](gnucash/gnome-utils/CMakeLists.txt)
- [gnucash/gnome-utils/test/CMakeLists.txt](gnucash/gnome-utils/test/CMakeLists.txt)
- [gnucash/gnome/CMakeLists.txt](gnucash/gnome/CMakeLists.txt)
- [gnucash/html/CMakeLists.txt](gnucash/html/CMakeLists.txt)
- [gnucash/import-export/qif-imp/CMakeLists.txt](gnucash/import-export/qif-imp/CMakeLists.txt)
- [gnucash/report/CMakeLists.txt](gnucash/report/CMakeLists.txt)
- [gnucash/report/reports/CMakeLists.txt](gnucash/report/reports/CMakeLists.txt)
- [gnucash/report/stylesheets/CMakeLists.txt](gnucash/report/stylesheets/CMakeLists.txt)
- [gnucash/report/test/CMakeLists.txt](gnucash/report/test/CMakeLists.txt)
- [libgnucash/app-utils/CMakeLists.txt](libgnucash/app-utils/CMakeLists.txt)
- [libgnucash/app-utils/test/CMakeLists.txt](libgnucash/app-utils/test/CMakeLists.txt)
- [libgnucash/backend/xml/test/CMakeLists.txt](libgnucash/backend/xml/test/CMakeLists.txt)
- [libgnucash/backend/xml/test/README](libgnucash/backend/xml/test/README)
- [libgnucash/backend/xml/test/gtest-load-save-files.cpp](libgnucash/backend/xml/test/gtest-load-save-files.cpp)
- [libgnucash/backend/xml/test/gtest-xml-contents.cpp](libgnucash/backend/xml/test/gtest-xml-contents.cpp)
- [libgnucash/backend/xml/test/test-files/CMakeLists.txt](libgnucash/backend/xml/test/test-files/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/load-save/CMakeLists.txt](libgnucash/backend/xml/test/test-files/load-save/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/load-save/README](libgnucash/backend/xml/test/test-files/load-save/README)
- [libgnucash/backend/xml/test/test-files/load-save/bug-746937-sx-split-order.gnucash](libgnucash/backend/xml/test/test-files/load-save/bug-746937-sx-split-order.gnucash)
- [libgnucash/backend/xml/test/test-files/load-save/sample1.gnucash](libgnucash/backend/xml/test/test-files/load-save/sample1.gnucash)
- [libgnucash/backend/xml/test/test-files/xml-contents/CMakeLists.txt](libgnucash/backend/xml/test/test-files/xml-contents/CMakeLists.txt)
- [libgnucash/backend/xml/test/test-files/xml-contents/xml-datafile.gnucash](libgnucash/backend/xml/test/test-files/xml-contents/xml-datafile.gnucash)
- [libgnucash/backend/xml/test/test-load-xml2.cpp](libgnucash/backend/xml/test/test-load-xml2.cpp)
- [libgnucash/engine/CMakeLists.txt](libgnucash/engine/CMakeLists.txt)
- [libgnucash/engine/test/CMakeLists.txt](libgnucash/engine/test/CMakeLists.txt)
- [libgnucash/quotes/CMakeLists.txt](libgnucash/quotes/CMakeLists.txt)
- [libgnucash/quotes/README](libgnucash/quotes/README)
- [libgnucash/tax/CMakeLists.txt](libgnucash/tax/CMakeLists.txt)
- [po/CMakeLists.txt](po/CMakeLists.txt)
- [po/POTFILES.in](po/POTFILES.in)
- [po/glossary/CMakeLists.txt](po/glossary/CMakeLists.txt)

</details>



This document describes the CMake-based build system used by GnuCash to compile, test, and package the application. It covers the core build configuration, dependency management, and custom build processes specific to GnuCash.

## 1. Overview

GnuCash uses CMake as its primary build system. The build system is responsible for:

- Checking and configuring dependencies
- Compiling C/C++ source code
- Processing Scheme files
- Building SWIG-based bindings
- Generating resource files
- Compiling GSettings schemas
- Running tests
- Creating installable packages

The minimum required CMake version is 3.14.5 as specified in the main configuration file.

Sources: [CMakeLists.txt:3-3]()

## 2. Build System Architecture

The GnuCash build system follows a hierarchical structure that mirrors the project's directory organization. The main CMakeLists.txt file at the root level defines project-wide settings and includes subdirectories that contain their own CMakeLists.txt files.

### Build System Structure

```mermaid
flowchart TD
    subgraph "Main CMake Configuration"
        A["Root CMakeLists.txt"]
        B["Custom CMake Modules"]
        C["config.h Generation"]
    end

    subgraph "Build Targets"
        D["Library Targets"]
        E["Executable Targets"]
        F["Testing Targets"]
        G["Installation Targets"]
        H["Distribution Targets"]
    end

    subgraph "Custom Build Processes"
        I["SWIG Bindings"]
        J["Guile Scheme"]
        K["GSettings Schemas"]
        L["Resource Generation"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

Sources: [CMakeLists.txt:39-51](), [CMakeLists.txt:856-872]()

### Directory Structure and Build Components

```mermaid
flowchart TD
    A["Root CMakeLists.txt"] --> B["borrowed/"]
    A --> C["data/"]
    A --> D["doc/"]
    A --> E["po/"]
    A --> F["common/"]
    A --> G["libgnucash/"]
    A --> H["gnucash/"]
    A --> I["bindings/"]
    A --> J["test-templates/"]
    A --> K["util/"]
    A --> L["cmake/"]

    G --> G1["app-utils/"]
    G --> G2["core-utils/"]
    G --> G3["engine/"]
    G --> G4["backend/"]
    G --> G5["gnc-module/"]
    G --> G6["tax/"]

    H --> H1["gnome/"]
    H --> H2["gnome-utils/"]
    H --> H3["import-export/"]
    H --> H4["report/"]
    H --> H5["register/"]
    H --> H6["html/"]
    H --> H7["python/"]
    H --> H8["gschemas/"]

    I --> I1["guile/"]
    I --> I2["python/"]
```

Sources: [CMakeLists.txt:856-872]()

## 3. Core Configuration

### Required Dependencies

GnuCash requires several external libraries and tools to build. The main CMakeLists.txt checks for these dependencies:

| Dependency | Minimum Version | Purpose |
| ---------- | --------------- | ------- |
| CMake | 3.14.5 | Build system |
| GLIB | 2.68.1 | Core utility library |
| GTK | 3.22.30 | GUI toolkit |
| libxml2 | 2.9.4 | XML processing |
| libxslt | (any) | XSLT processing |
| WebKit | 2.14.1 (Everything Else), 2.4.11 (Windows) | HTML rendering |
| Boost | 1.67.0 | C++ utilities |
| SWIG | 3.0.12 | Interface generator |
| Guile | 2.0.9, 2.2, or 3.0 | Scheme interpreter |
| Gettext | 0.20 | Internationalization |
| ICU | (any) | Unicode support |
| googletest | 1.8.0 | Testing framework |

Sources: [README.dependencies:56-81]()

### Build Options

GnuCash provides several build options that can be enabled or disabled:

| Option | Default | Description |
| ------ | ------- | ----------- |
| WITH_SQL | ON | Build this project with SQL (libdbi) support |
| WITH_AQBANKING | ON | Build this project with aqbanking (online banking and a variety of file import formats) support |
| WITH_GNUCASH | ON | Build all of GnuCash, not just the library |
| WITH_OFX | ON | Compile with ofx support (needs LibOFX) |
| WITH_PYTHON | OFF | Enable python plugin and bindings |
| ENABLE_BINRELOC | ON | Compile with binary relocation support |
| DISABLE_NLS | OFF | Do not use Native Language Support |
| COVERAGE | OFF | Instrument a Debug or Asan build for coverage reporting |
| GUILE_COVERAGE | OFF | Compute testing coverage of Scheme code. WARNING: 15X slowdown! |
| LEAKS | OFF | Report leaks for tests in a non-Apple Asan build. |
| ODR | OFF | Report One Definition Rule violations in tests in a non-Apple Asan build. |
| COMPILE_GSCHEMAS | ON | Compile the GSettings schema |
| GNUCASH_BUILD_ID | "" | Overrides the GnuCash build identification (Build ID) which defaults to a description of the vcs commit from which gnucash is built. Distributions may want to insert a package management based version number instead |

Sources: [CMakeLists.txt:60-87]()

### Platform-Specific Configuration

The build system handles platform-specific settings for Windows, macOS, and UNIX systems:

```mermaid
flowchart TD
    A["Platform Detection"] --> B{Operating System}
    B -->|Windows| C["WIN32 Specific Settings"]
    B -->|macOS| D["APPLE Specific Settings"]
    B -->|Linux/UNIX| E["UNIX Specific Settings"]

    C --> C1["MinGW/MSYS2 Detection"]
    C --> C2["Windows Library Paths"]
    C --> C3["DLL Handling"]

    D --> D1["macOS Framework Setup"]
    D --> D2["GTK Mac Integration"]
    D --> D3["macOS Compiler Flags"]

    E --> E1["Standard UNIX Paths"]
    E --> E2["UNIX Compiler Flags"]
```

Sources: [CMakeLists.txt:129-147](), [CMakeLists.txt:155-170](), [gnucash/CMakeLists.txt:38-41](), [gnucash/CMakeLists.txt:96-98](), [gnucash/CMakeLists.txt:155-161]()

## 4. Custom Build Modules

GnuCash uses several custom CMake modules to handle specialized build tasks:

### Main Custom Modules

- **MacroAppendForeach**: Utility for list operations [common/cmake_modules/MacroAppendForeach.cmake]()
- **MacroAddSourceFileCompileFlags**: Add compiler flags to specific source files [common/cmake_modules/MacroAddSourceFileCompileFlags.cmake]()
- **GncAddSwigCommand**: Generate SWIG bindings [common/cmake_modules/GncAddSwigCommand.cmake]()
- **GncAddSchemeTargets**: Process and install Scheme files [common/cmake_modules/GncAddSchemeTargets.cmake]()
- **GncAddGSchemaTargets**: Compile and install GSettings schemas [common/cmake_modules/GncAddGSchemaTargets.cmake]()
- **GncAddTest**: Add test targets with appropriate environment [common/cmake_modules/GncAddTest.cmake]()
- **GncGenerateGResources**: Generate GResource files [common/cmake_modules/GncGenerateGResources.cmake]()
- **MakeDistFiles**: Handle distribution packaging [common/cmake_modules/MakeDistFiles.cmake]()
- **GNUInstallDirs**: Standard GNU installation directory variables [common/cmake_modules/GNUInstallDirs.cmake]()
- **TestBigEndian**: Check for big-endian architecture [common/cmake_modules/TestBigEndian.cmake]()
- **CheckStructHasMember**: Check if a struct has a specific member [common/cmake_modules/CheckStructHasMember.cmake]()

Sources: [CMakeLists.txt:47-59]()

### SWIG Binding Generation

The build system uses SWIG to generate bindings for Guile and Python. The process is encapsulated in the `GncAddSwigCommand` module.

Example from `gnucash/gnome/CMakeLists.txt`:

```mermaid
flowchart LR
    A["gnome.i Interface File"] --> B["gnc_add_swig_guile_command"]
    B --> C["swig-gnome.c"]
    C --> D["gnc-gnome Library"]
```

The `gnc_add_swig_guile_command` macro is defined in [common/cmake_modules/GncAddSwigCommand.cmake](). It takes the SWIG interface file (`.i`) and header files as input to generate the C wrapper file. This wrapper is then compiled and linked into the respective library.

Sources: [gnucash/gnome/CMakeLists.txt:62-67](), [gnucash/html/CMakeLists.txt:13-16](), [bindings/python/CMakeLists.txt:38-47]()

### Scheme File Processing

Scheme files are processed using the `GncAddSchemeTargets` module, which handles compilation and installation of Scheme code.

Example from `gnucash/report/CMakeLists.txt`:

```mermaid
flowchart TD
    A["Scheme Source Files"] --> B["gnc_add_scheme_targets"]
    B --> C["Processed Scheme Files"]
    C --> D["Installation Targets"]
```

The `gnc_add_scheme_targets` macro is defined in [common/cmake_modules/GncAddSchemeTargets.cmake](). It takes a list of Scheme source files, an output directory, and dependencies, then configures custom commands to compile and install these files.

Sources: [gnucash/report/CMakeLists.txt:100-106](), [gnucash/gnome-utils/CMakeLists.txt:257-261](), [libgnucash/tax/CMakeLists.txt:48-58]()

## 5. Build Process

### Configuration Phase

During the configuration phase, CMake:

1. Checks for required dependencies
2. Processes build options
3. Configures platform-specific settings
4. Generates `config.h` with build settings
5. Sets up compiler flags and paths

One key part of this phase is the creation of the `config.h` file that contains all configuration settings:

```mermaid
flowchart LR
    A["CMakeLists.txt"] --> B["Check Dependencies"]
    A --> C["Process Options"]
    A --> D["Platform Detection"]
    B --> E["config.h.cmake.in"]
    C --> E
    D --> E
    E --> F["config.h"]
```

The `config.h` file is generated from `common/config.h.cmake.in` using `configure_file` [CMakeLists.txt:743-768](). This file contains preprocessor definitions based on detected system features and build options.

Sources: [CMakeLists.txt:743-768](), [common/config.h.cmake.in:1-2]()

### Compilation Phase

The compilation phase builds:

1. Core libraries (engine, app-utils, core-utils)
2. GUI components
3. Import/export modules
4. Report system
5. Main executables (`gnucash`, `gnucash-cli`)

The build order is determined by dependencies between components:

```mermaid
flowchart TD
    A["libgnucash/core-utils"] --> B["libgnucash/engine"]
    B --> C["libgnucash/app-utils"]
    B --> D["libgnucash/tax"]
    C --> E["gnucash/gnome-utils"]
    E --> F["gnucash/gnome"]
    F --> G["gnucash/import-export"]
    F --> H["gnucash/report"]
    G --> I["Main Executable (gnucash)"]
    H --> I
    subgraph "Executables"
        I
        J["gnucash-cli"]
    end
    F --> J
```

The main `gnucash` executable links against `gnc-ledger-core`, `gnc-gnome`, `gnc-gnome-utils`, `gnc-app-utils`, `gnc-engine`, `gnc-module`, `gnc-core-utils`, `gnucash-guile`, `gnc-qif-import`, `gnc-csv-import`, `gnc-csv-export`, `gnc-log-replay`, `gnc-bi-import`, `gnc-customer-import`, and `gnc-report` [gnucash/CMakeLists.txt:107-114](). The `gnucash-cli` executable links a subset of these libraries [gnucash/CMakeLists.txt:142-147]().

Sources: [CMakeLists.txt:856-868](), [libgnucash/engine/CMakeLists.txt:221-235](), [gnucash/CMakeLists.txt:100-114]()

### Testing Phase

Tests are built and executed using CTest. The `check` target runs all tests:

```mermaid
flowchart TD
    A["add_test Commands"] --> B["ctest Command"]
    B --> C["Test Results"]

    D["Unit Tests"] --> A
    E["Integration Tests"] --> A
    F["Scheme Tests"] --> A
```

The `gnc_add_test` macro [common/cmake_modules/GncAddTest.cmake]() is used to define individual tests. These tests are then collected by CTest. Examples include `test-exp-parser` [libgnucash/app-utils/test/CMakeLists.txt:25-28]() and `test-gnc-quotes` [libgnucash/app-utils/test/CMakeLists.txt:54-55]().

Sources: [CMakeLists.txt:693-702](), [libgnucash/engine/test/CMakeLists.txt:13-15](), [bindings/guile/test/CMakeLists.txt:47-56]()

### Installation Phase

The installation phase places built files in their appropriate locations:

```mermaid
flowchart TD
    A["install Targets"] --> B["Libraries"]
    A --> C["Executables"]
    A --> D["Headers"]
    A --> E["Scheme Files"]
    A --> F["Data Files"]
    A --> G["Documentation"]
```

The `install()` command is used throughout the CMakeLists.txt files to specify installation rules. For example, `gnucash` and `gnucash-cli` executables are installed to `${CMAKE_INSTALL_BINDIR}` [gnucash/CMakeLists.txt:168-168](), and library headers like those from `gnc-engine` are installed to `${CMAKE_INSTALL_INCLUDEDIR}/gnucash` [libgnucash/engine/CMakeLists.txt:274-274]().

Sources: [CMakeLists.txt:739-739](), [gnucash/CMakeLists.txt:168-168](), [libgnucash/engine/CMakeLists.txt:269-274]()

## 6. Dependency Handling

GnuCash uses two primary methods for handling dependencies:

1. **pkg-config** for most system libraries
2. **CMake's find_package** for libraries with CMake support

### Using pkg-config

`pkg-config` is used to locate and retrieve compiler and linker flags for installed libraries.

Example of dependency detection with pkg-config:

```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules (GLIB2 REQUIRED IMPORTED_TARGET glib-2.0>=${GLIB_MIN_VERSION})
pkg_check_modules (GIO REQUIRED gio-2.0)
```

This snippet from the root `CMakeLists.txt` [CMakeLists.txt:211-214]() demonstrates how `GLIB2` and `GIO` are found. The `IMPORTED_TARGET` option creates an alias for the library that can be used with `target_link_libraries`.

Sources: [CMakeLists.txt:211-214](), [CMakeLists.txt:221-240]()

### Using find_package

`find_package` is used for more complex libraries or those that provide their own CMake configuration files.

Example of dependency detection with find_package:

```cmake
find_package (Boost 1.67.0 COMPONENTS date_time filesystem locale program_options regex system)
find_package (SWIG 3.0.12 REQUIRED)
find_package (Gettext 0.19.6 REQUIRED)
```

This example from the root `CMakeLists.txt` [CMakeLists.txt:578-586]() shows how Boost, SWIG, and Gettext are located. The `COMPONENTS` argument for Boost specifies which parts of the library are needed.

Sources: [CMakeLists.txt:578-586](), [CMakeLists.txt:296-297](), [CMakeLists.txt:272-280]()

### Different Platform Dependencies

The build system handles platform-specific dependencies:

| Platform | Special Dependencies |
| -------- | ------------------- |
| Windows | MinGW, regex, htmlhelp, bcrypt.lib |
| macOS | GTK Mac Integration, Cocoa, Carbon, Security, OSX_EXTRA_COMPILE_FLAGS, OSX_EXTRA_LIBRARIES |
| Linux | Standard system libraries |

For Windows, `bcrypt.lib` is linked for `gnc-engine` [libgnucash/engine/CMakeLists.txt:245-245](). macOS integration involves specific compile and link options, such as `OSX_EXTRA_COMPILE_FLAGS` and `OSX_EXTRA_LIBRARIES` [gnucash/CMakeLists.txt:156-157]().

Sources: [CMakeLists.txt:129-135](), [gnucash/CMakeLists.txt:155-161](), [libgnucash/engine/CMakeLists.txt:245-245]()

## 7. Special Build Features

### Version Information Generation

GnuCash's build system automatically generates version information files based on VCS (Git) data or from distribution information:

```mermaid
flowchart TD
    A{"Building from VCS?"}
    A -->|Yes| B["Execute gnc-vcs-info script"]
    A -->|No| C["Use Distribution Version"]
    B --> D["VCS_INFO_FILE (contains version string)"]
    C --> D
    D --> E["gnc-vcs-info.h (generated)"]
    E --> F["Include in Compilation"]
```

The `gnc-vcs-info` script [CMakeLists.txt:156-161]() is executed to determine if the build is from a VCS checkout. This information is then used to define preprocessor macros like `GNC_VCS` [gnucash/CMakeLists.txt:150-152]() and to populate `gnc-vcs-info.h` [libgnucash/core-utils/CMakeLists.txt:117-124]().

Sources: [CMakeLists.txt:156-161](), [gnucash/CMakeLists.txt:150-152](), [libgnucash/core-utils/CMakeLists.txt:117-124]()

### Resource Compilation

GResource files are compiled using the `GncGenerateGResources` custom module:

```mermaid
flowchart LR
    A["UI XML Files (.ui)"]
    B["CSS Files (.css)"]
    A & B --> C["gnc_generate_gresources"]
    C --> D["gnucash-gresources.c (generated)"]
    D --> E["Link with Executable"]
```

The `gnc_generate_gresources` macro is defined in [common/cmake_modules/GncGenerateGResources.cmake](). It takes a list of resource files (like UI definitions and CSS) and generates a C source file that embeds these resources into the executable. This generated file, e.g., `gnucash-gresources.c`, is then added to the main executable's sources [gnucash/CMakeLists.txt:90-90]().

Sources: [gnucash/CMakeLists.txt:84-84](), [gnucash/CMakeLists.txt:90-91]()

### GSettings Schema Compilation

GSettings schemas are compiled using the `GncAddGSchemaTargets` custom module:

```mermaid
flowchart LR
    A["Schema XML Files (.gschema.xml.in)"] --> B["glib-compile-schemas"]
    B --> C["Compiled Schema Database"]
```

The `gnc_add_gschema_targets` macro is defined in [common/cmake_modules/GncAddGSchemaTargets.cmake](). It processes the XML schema definitions to create a compiled binary schema database, which is used by GSettings at runtime. This ensures that GnuCash's application settings are properly integrated with the desktop environment.

Sources: [gnucash/gschemas/CMakeLists.txt:1-1](), [CMakeLists.txt:259-262]()

### Distribution Packaging

The build system includes targets for creating distribution packages:

```mermaid
flowchart TD
    A["dist Target"] --> B["Create Tarball"]
    A --> C["Create Compressed Archives"]
    D["distcheck Target"] --> E["Test Distribution Build"]
```

The `MakeDistFiles.cmake` module [common/cmake_modules/MakeDistFiles.cmake]() and `MakeDist.cmake` module [common/cmake_modules/MakeDist.cmake]() define the logic for creating source tarballs. The `dist_add_generated` function [CMakeLists.txt:930-930]() is used to include generated files in the distribution. The `distcheck` target [common/cmake_modules/MakeDistCheck.cmake]() performs a full build and test of the generated distribution tarball.

Sources: [CMakeLists.txt:888-945](), [CMakeLists.txt:946-956]()

## 8. Build Output Structure

The build system organizes output files in a structured way:

| Directory | Contents |
| --------- | -------- |
| `bin/` | Executables and scripts |
| `lib/` | Core libraries |
| `lib/gnucash/` | GnuCash-specific libraries (e.g., `gnc-gnome-utils`) |
| `share/` | Data files, schemas, and UI definitions |
| `include/gnucash/` | Header files |

For development builds, the output is contained within the build directory with a structure mirroring the installation layout. For example, `DATADIR_BUILD` is set to `${CMAKE_BINARY_DIR}/${DATADIRNAME}` [CMakeLists.txt:122-122](), and `LIBDIR_BUILD` is set to `${CMAKE_BINARY_DIR}/${LIBDIR_BUILD}` [CMakeLists.txt:124-124]().

Sources: [CMakeLists.txt:115-127]()

## 9. Common Build Commands

Here are the most common build commands for GnuCash:

```bash
# Configure with default options
cmake -B build

# Configure with custom options
cmake -B build -D WITH_PYTHON=ON -D CMAKE_BUILD_TYPE=Debug

# Build
cmake --build build

# Run tests
cd build && ctest

# Install
cmake --install build
```

These commands are standard CMake practices. The `-B build` option specifies an out-of-source build directory named `build`. The `-D` flag is used to set CMake options, such as `WITH_PYTHON` [CMakeLists.txt:68-68]() or `CMAKE_BUILD_TYPE` (e.g., `Debug` or `Release`).

Sources: [CMakeLists.txt:22-28](), [CMakeLists.txt:58-69]()

## 10. Building on Specific Platforms

### Linux

On Linux, GnuCash typically relies on system-provided development packages for its dependencies.

1.  **Install Dependencies**: Use your distribution's package manager to install development headers and libraries for GTK3, GLib2, libxml2, libxslt, Boost, Guile, SWIG, Gettext, ICU, and optionally AQBanking, libdbi, libofx, and Python development files.
    ```bash
    # Example for Debian/Ubuntu
    sudo apt install build-essential cmake libgtk-3-dev libxml2-dev libxslt1-dev \
        libwebkit2gtk-4.0-dev libboost-dev libboost-date-time-dev libboost-filesystem-dev \
        libboost-locale-dev libboost-program-options-dev libboost-regex-dev \
        guile-3.0-dev swig gettext libicu-dev libdbi-dev libdbd-sqlite3 libaqbanking-dev \
        python3-dev libofx-dev libsecret-1-dev googletest
    ```
2.  **Configure**:
    ```bash
    cmake -B build -DCMAKE_INSTALL_PREFIX=/usr/local
    ```
3.  **Build**:
    ```bash
    cmake --build build -j$(nproc)
    ```
4.  **Install**:
    ```bash
    sudo cmake --install build
    ```

Sources: [README.dependencies:56-81]()

### macOS

Building on macOS requires specific setup for dependencies and integration with the macOS environment.

1.  **Install Homebrew**: If not already installed, Homebrew is recommended for managing dependencies.
    ```bash
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    ```
2.  **Install Dependencies via Homebrew**:
    ```bash
    brew install cmake gtk+3 libxml2 libxslt webkitgtk boost guile@3.0 swig gettext icu4c libdbi libofx python@3.9 libsecret gtk-mac-integration
    ```
3.  **Configure**:
    ```bash
    cmake -B build -DCMAKE_INSTALL_PREFIX=/Applications/GnuCash.app/Contents/Resources
    ```
    Note: macOS integration often involves setting `CMAKE_INSTALL_PREFIX` to a location within the application bundle.
4.  **Build**:
    ```bash
    cmake --build build -j$(sysctl -n hw.ncpu)
    ```
5.  **Install**:
    ```bash
    cmake --install build
    ```
    This will install the application bundle.

Sources: [CMakeLists.txt:155-161](), [README.dependencies:99-101]()

### Windows

Building on Windows typically involves using MSYS2/MinGW-w64 for a Unix-like build environment and toolchain.

1.  **Install MSYS2**: Download and install MSYS2 from [https://www.msys2.org/](https://www.msys2.org/).
2.  **Install Dependencies via Pacman**: Open an MSYS2 MinGW 64-bit terminal and install necessary packages.
    ```bash
    pacman -Syu
    pacman -S --needed base-devel mingw-w64-x86_64-toolchain \
        mingw-w64-x86_64-cmake mingw-w64-x86_64-ninja \
        mingw-w64-x86_64-gtk3 mingw-w64-x86_64-libxml2 mingw-w64-x86_64-libxslt \
        mingw-w64-x86_64-webkit2gtk mingw-w64-x86_64-boost \
        mingw-w64-x86_64-guile mingw-w64-x86_64-swig mingw-w64-x86_64-gettext \
        mingw-w64-x86_64-icu mingw-w64-x86_64-libdbi mingw-w64-x86_64-libdbd-sqlite3 \
        mingw-w64-x86_64-aqbanking mingw-w64-x86_64-python3 mingw-w64-x86_64-libofx \
        mingw-w64-x86_64-libsecret mingw-w64-x86_64-googletest
    ```
3.  **Configure**:
    ```bash
    cmake -B build -G "Ninja" -DCMAKE_INSTALL_PREFIX=/mingw64
    ```
    Using Ninja as the generator is often faster on Windows.
4.  **Build**:
    ```bash
    cmake --build build
    ```
5.  **Install**:
    ```bash
    cmake --install build
    ```

Sources: [CMakeLists.txt:129-135](), [gnucash/CMakeLists.txt:38-41](), [libgnucash/engine/CMakeLists.txt:245-245]()

## 11. Troubleshooting

Common build issues and their solutions:

| Issue | Solution |
| ----- | -------- |
| Missing dependencies | Install required development packages using your system's package manager (Linux/macOS) or `pacman` (MSYS2/Windows). Refer to [README.dependencies]() for a comprehensive list. |
| CMake configuration fails | Check CMake version (minimum 3.14.5) and ensure all dependencies are installed and discoverable. Verify `PKG_CONFIG_PATH` and `CMAKE_PREFIX_PATH` environment variables if libraries are in non-standard locations. |
| Compilation errors | Check compiler version (GCC/Clang C++17 compatible) and flags. Ensure `config.h` is correctly generated. Some errors might be due to platform-specific code not compiling correctly. |
| Test failures | Run individual tests with `ctest -R <test_name> -V` for more detailed output. Check test logs for specific error messages. |
| `Can't find a suitable bash executable` | On Windows, ensure `bash.exe` is in your `PATH` or set the `GNC_SHELL` environment variable to its full path [CMakeLists.txt:139-153](). |
| `ENABLE_BINRELOC` disabled | This occurs if install paths are outside `CMAKE_INSTALL_PREFIX`. Ensure all `CMAKE_INSTALL_FULL_*` variables are within the prefix, or accept that GnuCash will only run from its configured install location or with `GNC_UNINSTALLED=1` [CMakeLists.txt:93-105](). |

The build system includes various checks and informative error messages to help diagnose issues.

Sources: [CMakeLists.txt:93-105](), [CMakeLists.txt:139-153](), [README.dependencies:56-81]()

---

# Page: Core Financial Engine

# Core Financial Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/engine-common.i](bindings/engine-common.i)
- [gnucash/gnome/dialog-imap-editor.c](gnucash/gnome/dialog-imap-editor.c)
- [gnucash/gtkbuilder/dialog-imap-editor.glade](gnucash/gtkbuilder/dialog-imap-editor.glade)
- [libgnucash/engine/Account.cpp](libgnucash/engine/Account.cpp)
- [libgnucash/engine/Account.h](libgnucash/engine/Account.h)
- [libgnucash/engine/Account.hpp](libgnucash/engine/Account.hpp)
- [libgnucash/engine/AccountP.hpp](libgnucash/engine/AccountP.hpp)
- [libgnucash/engine/Split.cpp](libgnucash/engine/Split.cpp)
- [libgnucash/engine/Split.h](libgnucash/engine/Split.h)
- [libgnucash/engine/Transaction.cpp](libgnucash/engine/Transaction.cpp)
- [libgnucash/engine/Transaction.h](libgnucash/engine/Transaction.h)
- [libgnucash/engine/gnc-aqbanking-templates.cpp](libgnucash/engine/gnc-aqbanking-templates.cpp)
- [libgnucash/engine/gnc-lot.cpp](libgnucash/engine/gnc-lot.cpp)
- [libgnucash/engine/guid.cpp](libgnucash/engine/guid.cpp)
- [libgnucash/engine/guid.hpp](libgnucash/engine/guid.hpp)
- [libgnucash/engine/kvp-frame.cpp](libgnucash/engine/kvp-frame.cpp)
- [libgnucash/engine/kvp-frame.hpp](libgnucash/engine/kvp-frame.hpp)
- [libgnucash/engine/qofbook.cpp](libgnucash/engine/qofbook.cpp)
- [libgnucash/engine/qofbook.h](libgnucash/engine/qofbook.h)
- [libgnucash/engine/qofbookslots.h](libgnucash/engine/qofbookslots.h)
- [libgnucash/engine/qofinstance-p.h](libgnucash/engine/qofinstance-p.h)
- [libgnucash/engine/qofinstance.cpp](libgnucash/engine/qofinstance.cpp)
- [libgnucash/engine/qofsession.cpp](libgnucash/engine/qofsession.cpp)
- [libgnucash/engine/test-core/test-engine-stuff.cpp](libgnucash/engine/test-core/test-engine-stuff.cpp)
- [libgnucash/engine/test/gtest-import-map.cpp](libgnucash/engine/test/gtest-import-map.cpp)
- [libgnucash/engine/test/test-engine-kvp-properties.c](libgnucash/engine/test/test-engine-kvp-properties.c)
- [libgnucash/engine/test/test-gnc-guid.cpp](libgnucash/engine/test/test-gnc-guid.cpp)
- [libgnucash/engine/test/test-kvp-frame.cpp](libgnucash/engine/test/test-kvp-frame.cpp)
- [libgnucash/engine/test/test-qofsession.cpp](libgnucash/engine/test/test-qofsession.cpp)
- [libgnucash/engine/test/utest-Account.cpp](libgnucash/engine/test/utest-Account.cpp)
- [libgnucash/engine/test/utest-Split.cpp](libgnucash/engine/test/utest-Split.cpp)
- [libgnucash/engine/test/utest-Transaction.cpp](libgnucash/engine/test/utest-Transaction.cpp)

</details>



The Core Financial Engine is the foundation of GnuCash, implementing a double-entry accounting system and providing the fundamental data structures and operations for managing financial data. It handles accounts, transactions, splits, and commodities, ensuring data integrity while maintaining the accounting equation (Assets = Liabilities + Equity).

This document explains how the financial engine works at a technical level. For information about the graphical interface and how to use GnuCash from a user perspective, see the User Interface documentation in [GnuCash Overview](#1).

## Data Model

The Core Financial Engine is built around four primary entities that work together to implement a double-entry accounting system:

```mermaid
classDiagram
    QofBook "1" -- "*" Account : contains
    QofBook "1" -- "*" Transaction : contains
    Account "1" -- "*" Split : contains
    Transaction "1" -- "*" Split : contains
    Account "1" -- "*" Account : parent-child
    
    class QofBook {
        +hash_of_collections
        +kvp_data
        +dirty: boolean
        +readonly: boolean
    }
    
    class Account {
        +name: string
        +description: string
        +type: GNCAccountType
        +parent: Account
        +children: AccountVec
        +commodity: gnc_commodity
        +splits: SplitsVec
        +kvp_data
        +balance: gnc_numeric
    }
    
    class Transaction {
        +description: string
        +num: string
        +date_posted: time64
        +date_entered: time64
        +currency: gnc_commodity
        +splits: GList
        +kvp_data
    }
    
    class Split {
        +memo: string
        +action: string
        +reconciled: char
        +amount: gnc_numeric
        +value: gnc_numeric
        +account: Account
        +parent: Transaction
        +kvp_data
    }
```

Sources:
- [libgnucash/engine/Account.h:20-464]()
- [libgnucash/engine/Transaction.h:20-619]()
- [libgnucash/engine/Split.h:1-524]()
- [libgnucash/engine/qofbook.h:1-202]()

### QofBook

The QofBook (Query Object Framework Book) is the top-level container for all financial data in GnuCash, essentially representing a set of financial books. Each GnuCash file corresponds to a single QofBook. It inherits from `QofInstance` [libgnucash/engine/qofbook.h:87]().

Key properties:
- Collections of entities (accounts, transactions, etc.) stored in hash tables [libgnucash/engine/qofbook.cpp:109-112]()
- Storage for key-value data via KVP framework [libgnucash/engine/qofbook.cpp:164-177]()
- Transaction management with begin/commit/rollback functionality
- Dirty tracking for unsaved changes [libgnucash/engine/qofbook.cpp:122]()

For details, see [Account System](#2.1).

Sources:
- [libgnucash/engine/qofbook.h:49-202]()
- [libgnash/engine/qofbook.cpp:35-622]()

### Account

The Account entity represents a financial account in a hierarchical structure. Accounts have a specific type (e.g., bank, expense, income), a parent (except for the root account), and potentially multiple child accounts. The `Account` class is defined in [libgnucash/engine/Account.h:66]().

Key properties:
- Name, description, code [libgnucash/engine/Account.cpp:94-97]()
- Account type (`GNCAccountType` enum) [libgnucash/engine/Account.h:99-160]()
- Parent-child relationships forming a hierarchy [libgnucash/engine/Account.cpp:282-294]()
- Commodity (currency or security) [libgnucash/engine/Account.cpp:103]()
- Collection of splits [libgnucash/engine/Account.h:230]()
- KVP data for additional information [libgnucash/engine/Account.cpp:98-132]()
- Balance tracking (current, cleared, reconciled) [libgnucash/engine/Account.cpp:106-109]()

Account types (defined in `Account.h`) include:
```cpp
enum GNCAccountType
{
    ACCT_TYPE_INVALID = -1,
    ACCT_TYPE_NONE = -1,
    ACCT_TYPE_BANK = 0,
    ACCT_TYPE_CASH = 1,
    ACCT_TYPE_CREDIT = 3,
    ACCT_TYPE_ASSET = 2,
    ACCT_TYPE_LIABILITY = 4,
    ACCT_TYPE_STOCK = 5,
    ACCT_TYPE_MUTUAL = 6,
    ACCT_TYPE_CURRENCY = 7,
    ACCT_TYPE_INCOME = 8,
    ACCT_TYPE_EXPENSE = 9,
    ACCT_TYPE_EQUITY = 10,
    ACCT_TYPE_RECEIVABLE = 11,
    ACCT_TYPE_PAYABLE = 12,
    ACCT_TYPE_ROOT = 13,
    ACCT_TYPE_TRADING = 14,
    NUM_ACCOUNT_TYPES = 15,
};
```
Sources:
- [libgnucash/engine/Account.h:104-178]() (account types)
- [libgnucash/engine/Account.cpp:26-180]() 
- [libgnucash/engine/AccountP.hpp:1-200]()

For details, see [Account System](#2.1).

### Transaction

The Transaction entity represents a financial transaction (e.g., payment, deposit, transfer). Each transaction is composed of splits that allocate portions of the transaction to different accounts. The `Transaction` class is defined in [libgnucash/engine/Transaction.h:66]().

Key properties:
- Description and reference number [libgnucash/engine/Transaction.cpp:137-138]()
- Date posted and date entered [libgnucash/engine/Transaction.cpp:135-136]()
- Currency [libgnucash/engine/Transaction.cpp:139]()
- Collection of splits [libgnucash/engine/Transaction.cpp:140]()
- KVP data for additional information [libgnucash/engine/Transaction.cpp:48-60]()

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Transaction.h:20-619]()
- [libgnucash/engine/Transaction.cpp:26-230]()
- [libgnucash/engine/TransactionP.hpp]()

### Split

The Split entity connects a transaction to an account, representing a debit or credit to that account. It's the fundamental link that implements double-entry accounting. The `Split` class is defined in [libgnucash/engine/Split.h:66]().

Key properties:
- Memo, action, reconciled status [libgnucash/engine/Split.cpp:118-120]()
- Amount (in account's commodity) [libgnucash/engine/Split.cpp:121]()
- Value (in transaction's currency) [libgnucash/engine/Split.cpp:122]()
- References to the parent account and transaction [libgnucash/engine/Split.cpp:115-116]()
- KVP data for additional information [libgnucash/engine/Split.cpp:68-76]()

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Split.h:1-524]()
- [libgnucash/engine/Split.cpp:1-100]()

## Double-Entry Accounting Model

GnuCash implements a double-entry accounting system, where every transaction affects at least two accounts, and the sum of all changes must equal zero.

Key principles:
1. Every transaction must have at least two splits
2. The sum of all splits in a transaction must equal zero (in the transaction's currency)
3. Each split connects a transaction to an account and represents a debit or credit

Example: When you make a purchase with a credit card:

```mermaid
graph LR
    T["Transaction: Grocery Purchase $100"] --> S1["Split 1: Debit Groceries $100"]
    T --> S2["Split 2: Credit Credit Card $100"]
    S1 --> E["Expense: Groceries"]
    S2 --> L["Liability: Credit Card"]
```

Sources:
- [libgnucash/engine/Transaction.cpp:63-105]()
- [libgnucash/engine/Split.cpp:20-100]()

## Account Hierarchy

Accounts in GnuCash are organized in a hierarchical tree structure, allowing for flexible organization of financial data:

```mermaid
graph TD
    Root["Root Account (ACCT_TYPE_ROOT)"] --> A["Assets"]
    Root --> L["Liabilities"]
    Root --> E["Equity"]
    Root --> I["Income"]
    Root --> Ex["Expenses"]
    A --> BA["Bank Accounts"]
    A --> IA["Investment Accounts"]
    BA --> Checking["Checking Account"]
    BA --> Savings["Savings Account"]
    IA --> Brokerage["Brokerage Account"]
    IA --> Retirement["Retirement Account"]
    Ex --> F["Food"]
    Ex --> H["Housing"]
    Ex --> T["Transportation"]
```

Sources:
- [libgnucash/engine/Account.cpp:282-294]()
- [libgnucash/engine/AccountP.hpp:1-60]()
- [libgnucash/engine/Account.h:153]()

## Transaction Lifecycle

Transactions in GnuCash follow a defined lifecycle with transaction management to ensure data integrity:

```mermaid
stateDiagram-v2
    [*] --> New: xaccMallocTransaction()
    New --> Editing: xaccTransBeginEdit()
    Editing --> Editing: Modify Transaction/Splits
    Editing --> Committed: xaccTransCommitEdit()
    Editing --> [*]: xaccTransRollbackEdit()
    Committed --> Editing: xaccTransBeginEdit()
    Committed --> [*]: xaccTransDestroy()
```

1. **Creation**: A transaction is created with `xaccMallocTransaction()` [libgnucash/engine/Transaction.h:150]().
2. **Begin Edit**: Transaction is opened for editing with `xaccTransBeginEdit()` [libgnucash/engine/Transaction.h:152]().
3. **Modification**: Transaction and splits are modified.
4. **Commit/Rollback**: Changes are committed with `xaccTransCommitEdit()` [libgnucash/engine/Transaction.h:154]() or discarded with `xaccTransRollbackEdit()` [libgnucash/engine/Transaction.h:156]().
5. **Destruction**: Transaction can be removed with `xaccTransDestroy()` [libgnucash/engine/Transaction.h:158]().

Sources:
- [libgnucash/engine/Transaction.cpp:63-105]()
- [libgnucash/engine/Transaction.h:150-250]()

## Core Components Details

### QofBook Implementation

The QofBook serves as a container for all financial data, tracking entities through collections. It is implemented by the `QofBook` class [libgnucash/engine/qofbook.h:90]().

Key features:
- Collections of entities stored in a hash table by entity type [libgnucash/engine/qofbook.cpp:109-112]()
- Callback system for event handling [libgnucash/engine/qofbook.cpp:130-141]()
- Transaction management (begin/commit/rollback)
- Dirty tracking for unsaved changes [libgnucash/engine/qofbook.cpp:122]()
- Session management functionality

For details, see [Account System](#2.1).

Sources:
- [libgnucash/engine/qofbook.cpp:90-200]()
- [libgnucash/engine/qofbook.cpp:290-366]() (Book creation and destruction)

### Account System

The Account system maintains a hierarchical organization of accounts. The core implementation is in `Account.cpp` [libgnucash/engine/Account.cpp]().

Key implementations:
- Parent-child relationship management [libgnucash/engine/Account.cpp:282-294]()
- Balance calculation for different reconciliation states [libgnucash/engine/Account.cpp:567-590]()
- Type-specific behavior for different account types [libgnucash/engine/Account.cpp:148-164]()
- Commodity handling with currency conversion support [libgnucash/engine/Account.cpp:103]()
- KVP data storage for additional account information [libgnucash/engine/Account.cpp:98-132]()

For details, see [Account System](#2.1).

Sources:
- [libgnucash/engine/Account.cpp:290-365]() (Account hierarchy)
- [libgnucash/engine/Account.cpp:567-590]() (Balance calculation)
- [libgnucash/engine/Account.h:520-572]() (Account balance functions)

### Transaction System

The Transaction system implements the core double-entry accounting functionality. The main implementation is in `Transaction.cpp` [libgnucash/engine/Transaction.cpp]().

Key implementations:
- Transaction editing with begin/commit/rollback [libgnucash/engine/Transaction.cpp:63-105]()
- Split management (addition, removal, balancing) [libgnucash/engine/Transaction.cpp:140]()
- Currency handling with automatic conversion [libgnucash/engine/Transaction.cpp:139]()
- Date handling for posted and entered dates [libgnucash/engine/Transaction.cpp:135-136]()
- Lot management for investment tracking [libgnucash/engine/gnc-lot.cpp]()

Transaction editing follows a two-phase commit pattern for data integrity:

```cpp
xaccTransBeginEdit(trans);
// Make modifications to transaction and splits
xaccTransCommitEdit(trans);  // or xaccTransRollbackEdit(trans) to discard changes
```

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Transaction.cpp:63-105]() (Transaction lifecycle)
- [libgnucash/engine/Transaction.cpp:200-500]() (Transaction modification)

### Split System

The Split system connects transactions to accounts. The implementation is found in `Split.cpp` [libgnucash/engine/Split.cpp]().

Key implementations:
- Amount and value handling (in account and transaction currencies) [libgnucash/engine/Split.cpp:121-122]()
- Reconciliation status tracking (not reconciled, cleared, reconciled) [libgnucash/engine/Split.cpp:120]()
- Balance calculation for different reconciliation states [libgnucash/engine/Split.cpp:126-129]()
- Lot assignment for investment tracking [libgnucash/engine/Split.cpp:117]()

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Split.cpp:50-200]() (Split operations)
- [libgnucash/engine/Split.h:200-300]() (Split interface)

## Key-Value Pair (KVP) Framework

The KVP framework provides a flexible mechanism for storing arbitrary data with entities. It is implemented by the `KvpFrame` and `KvpValue` classes [libgnucash/engine/kvp-frame.hpp]() and [libgnucash/engine/kvp-value.hpp]().

Key features:
- Hierarchical storage of key-value pairs [libgnucash/engine/kvp-frame.cpp:67-81]()
- Support for various data types (string, numeric, guid, frame, etc.)
- Path-based access to nested values [libgnucash/engine/kvp-frame.cpp:67-81]()
- Used throughout the engine for extending core entities, such as `Account` [libgnucash/engine/Account.cpp:98-132]() and `Transaction` [libgnucash/engine/Transaction.cpp:48-60]().

For details, see [KVP Framework](#2.3).

Sources:
- [libgnucash/engine/kvp-frame.hpp:1-100]()
- [libgnucash/engine/kvp-frame.cpp:23-100]()
- [libgnucash/engine/kvp-value.hpp:1-50]()
- [libgnucash/engine/kvp-value.cpp:1-50]()

## Financial Operations

### Account Management

Operations for working with accounts:

- Creating accounts: `xaccMallocAccount` [libgnucash/engine/Account.h:181](), `gnc_account_create_root` [libgnucash/engine/Account.h:183]()
- Setting properties: `xaccAccountSetName` [libgnucash/engine/Account.h:297](), `xaccAccountSetType` [libgnucash/engine/Account.h:300](), etc.
- Hierarchy management: `gnc_account_append_child` [libgnucash/engine/Account.h:230](), `gnc_account_remove_child` [libgnucash/engine/Account.h:231]()
- Balance calculation: `xaccAccountGetBalance` [libgnucash/engine/Account.h:520](), `xaccAccountGetClearedBalance` [libgnucash/engine/Account.h:522]()

For details, see [Account System](#2.1).

Sources:
- [libgnucash/engine/Account.h:181-233]() (Account constructors)
- [libgnucash/engine/Account.h:297-366]() (Account setters/getters)
- [libgnucash/engine/Account.h:567-590]() (Balance functions)

### Transaction Management

Operations for working with transactions:

- Creating transactions: `xaccMallocTransaction` [libgnucash/engine/Transaction.h:150]()
- Split management: `xaccTransAppendSplit` [libgnucash/engine/Transaction.h:200](), `xaccTransRemoveSplit` [libgnucash/engine/Transaction.h:201]()
- Transaction editing: `xaccTransBeginEdit` [libgnucash/engine/Transaction.h:152](), `xaccTransCommitEdit` [libgnucash/engine/Transaction.h:154](), `xaccTransRollbackEdit` [libgnucash/engine/Transaction.h:156]()
- Property setting: `xaccTransSetDescription` [libgnucash/engine/Transaction.h:260](), `xaccTransSetDate` [libgnucash/engine/Transaction.h:262](), etc.

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Transaction.h:150-250]() (Transaction operations)
- [libgnucash/engine/Transaction.cpp:200-400]() (Transaction implementations)

### Reconciliation Support

The engine provides support for reconciling accounts:

- Marking splits with reconciliation status: `xaccSplitSetReconcile` [libgnucash/engine/Split.h:200]()
- Calculating reconciled balances: `xaccAccountGetReconciledBalance` [libgnucash/engine/Account.h:524]()
- Calculating cleared balances: `xaccAccountGetClearedBalance` [libgnucash/engine/Account.h:522]()
- Storing reconciliation information in KVP [libgnucash/engine/Account.cpp:77]()

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/Split.h:200-300]() (Reconciliation functions)
- [libgnucash/engine/Account.h:567-590]() (Balance functions)

### Lot Management

Support for tracking investments through lots:

- Creating and modifying lots: `gnc_lot_new` [libgnucash/engine/gnc-lot.cpp:100](), `gnc_lot_destroy` [libgnucash/engine/gnc-lot.cpp:110]()
- Assigning splits to lots: `gnc_lot_add_split` [libgnucash/engine/gnc-lot.cpp:200](), `gnc_lot_remove_split` [libgnucash/engine/gnc-lot.cpp:210]()
- Calculating lot balances and gains/losses

For details, see [Transactions and Splits](#2.2).

Sources:
- [libgnucash/engine/gnc-lot.cpp]()
- [libgnucash/engine/Transaction.cpp:400-500]() (Lot handling)

## Implementation Details

### Object Instance Framework

The financial engine is built on the Query Object Framework (QOF), which provides common functionality for all objects. The base class for all QOF objects is `QofInstance` [libgnucash/engine/qofinstance.cpp:115]().

```mermaid
classDiagram
    QofInstance <|-- QofBook
    QofInstance <|-- Account
    QofInstance <|-- Transaction
    QofInstance <|-- Split
    QofInstance <|-- GncCommodity
    QofInstance <|-- GncLot

    class QofInstance {
        +guid: GncGUID
        +book: QofBook
        +last_update: time64
        +editlevel: int
        +dirty: boolean
        +infant: boolean
        +version: int
    }
    class GncGUID {
        +reserved: uint8_t[16]
    }
```

- GUID-based object identification using `GncGUID` [libgnucash/engine/guid.cpp:75]()
- Instance lifecycle management (creation, editing, destruction) [libgnucash/engine/qofinstance.cpp:128-135]()
- Book association [libgnucash/engine/qofinstance.cpp:79]()
- KVP data storage

Sources:
- [libgnucash/engine/qofinstance.cpp:31-100]()
- [libgnucash/engine/qofinstance-p.h:1-90]()
- [libgnucash/engine/guid.cpp:1-250]()

### Transaction Edit Framework

GnuCash implements a transactional editing system to ensure data integrity:

1. `BeginEdit`: Marks the object as being edited [libgnucash/engine/Transaction.cpp:63]()
2. Modifications: Changes are made to the object
3. `CommitEdit`/`RollbackEdit`: Changes are either committed or discarded [libgnucash/engine/Transaction.cpp:107-109]()

This pattern is used for transactions, accounts, and other core objects.

Sources:
- [libgnucash/engine/Transaction.cpp:63-140]() (Transaction editing)
- [libgnucash/engine/Account.cpp:200-250]() (Account editing)

### Balance Tracking

The engine maintains various balance types for accounts:

- Present balance: Current balance including pending transactions
- Cleared balance: Balance of reconciled and cleared transactions
- Reconciled balance: Balance of only reconciled transactions
- Future minimum balance: Projected minimum balance

Balances are computed dynamically by summing the appropriate splits.

Sources:
- [libgnucash/engine/Account.h:567-590]() (Balance functions)
- [libgnucash/engine/Account.cpp:567-590]() (Balance implementations)

## Conclusion

The Core Financial Engine provides the foundation for GnuCash's accounting functionality through a robust implementation of double-entry accounting. The key components work together to ensure data integrity and accurate financial tracking:

- `QofBook` provides the container for all financial data
- `Account`s organize financial information in a hierarchical structure
- `Transaction`s represent financial events with balanced splits
- `Split`s connect transactions to accounts, implementing double-entry principles
- The KVP framework enables flexible data storage

This engine architecture allows GnuCash to handle complex financial scenarios while maintaining accounting integrity and providing a solid foundation for the user interface and reporting systems.

Sources:
- [libgnucash/engine/Account.h]()
- [libgnucash/engine/Account.cpp]()
- [libgnucash/engine/Transaction.h]()
- [libgnucash/engine/Transaction.cpp]()
- [libgnucash/engine/Split.h]()
- [libgnucash/engine/Split.cpp]()
- [libgnucash/engine/qofbook.h]()
- [libgnucash/engine/qofbook.cpp]()

---

# Page: Account System

# Account System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/engine-common.i](bindings/engine-common.i)
- [gnucash/gnome-utils/dialog-commodity.cpp](gnucash/gnome-utils/dialog-commodity.cpp)
- [gnucash/gnome-utils/gnc-tree-view-commodity.h](gnucash/gnome-utils/gnc-tree-view-commodity.h)
- [gnucash/gnome/dialog-imap-editor.c](gnucash/gnome/dialog-imap-editor.c)
- [gnucash/gtkbuilder/dialog-commodities.glade](gnucash/gtkbuilder/dialog-commodities.glade)
- [gnucash/gtkbuilder/dialog-imap-editor.glade](gnucash/gtkbuilder/dialog-imap-editor.glade)
- [libgnucash/engine/Account.cpp](libgnucash/engine/Account.cpp)
- [libgnucash/engine/Account.h](libgnucash/engine/Account.h)
- [libgnucash/engine/Account.hpp](libgnucash/engine/Account.hpp)
- [libgnucash/engine/AccountP.hpp](libgnucash/engine/AccountP.hpp)
- [libgnucash/engine/gnc-aqbanking-templates.cpp](libgnucash/engine/gnc-aqbanking-templates.cpp)
- [libgnucash/engine/gnc-commodity.cpp](libgnucash/engine/gnc-commodity.cpp)
- [libgnucash/engine/gnc-commodity.h](libgnucash/engine/gnc-commodity.h)
- [libgnucash/engine/gnc-commodity.hpp](libgnucash/engine/gnc-commodity.hpp)
- [libgnucash/engine/guid.cpp](libgnucash/engine/guid.cpp)
- [libgnucash/engine/guid.hpp](libgnucash/engine/guid.hpp)
- [libgnucash/engine/kvp-frame.cpp](libgnucash/engine/kvp-frame.cpp)
- [libgnucash/engine/kvp-frame.hpp](libgnucash/engine/kvp-frame.hpp)
- [libgnucash/engine/qofbook.cpp](libgnucash/engine/qofbook.cpp)
- [libgnucash/engine/qofbook.h](libgnucash/engine/qofbook.h)
- [libgnucash/engine/qofbookslots.h](libgnucash/engine/qofbookslots.h)
- [libgnucash/engine/qofinstance-p.h](libgnucash/engine/qofinstance-p.h)
- [libgnucash/engine/qofinstance.cpp](libgnucash/engine/qofinstance.cpp)
- [libgnucash/engine/qofsession.cpp](libgnucash/engine/qofsession.cpp)
- [libgnucash/engine/test/gtest-import-map.cpp](libgnucash/engine/test/gtest-import-map.cpp)
- [libgnucash/engine/test/test-commodities.cpp](libgnucash/engine/test/test-commodities.cpp)
- [libgnucash/engine/test/test-gnc-guid.cpp](libgnucash/engine/test/test-gnc-guid.cpp)
- [libgnucash/engine/test/test-kvp-frame.cpp](libgnucash/engine/test/test-kvp-frame.cpp)
- [libgnucash/engine/test/test-qofsession.cpp](libgnucash/engine/test/test-qofsession.cpp)
- [libgnucash/engine/test/utest-Account.cpp](libgnucash/engine/test/utest-Account.cpp)

</details>



The Account System in GnuCash represents the foundational structure for tracking financial information. This document explains the `Account` class implementation, its properties, hierarchy management, balance calculation, and its relationships with other core elements of the GnuCash engine. For information about transaction management, see [Transactions and Splits](#2.2).

## Core Account Concepts

In GnuCash, accounts are organized in a hierarchical tree structure that follows standard accounting practices. Each account contains a list of splits (ledger entries) and has properties such as name, type, description, and the commodity (currency, stock, etc.) it tracks.

```mermaid
classDiagram
    class QofInstance {
        +KvpFrame* kvp_data
        +QofBook* book
        +GncGUID guid
    }
    
    class Account {
        +String name
        +String description
        +GNCAccountType type
        +Account* parent
        +AccountVec children
        +SplitsVec splits
        +gnc_commodity* commodity
        +gnc_numeric balance
    }
    
    class Split {
        +Account* account
        +Transaction* parent
        +String memo
        +String action
        +gnc_numeric amount
        +gnc_numeric value
        +GNCLot* lot
    }
    
    class Transaction {
        +String description
        +String num
        +time64 date_posted
        +GList* splits
        +gnc_commodity* currency
    }
    
    QofInstance <|-- Account
    Account o-- "many" Split : "contains"
    Account o-- "many" Account : "child accounts"
    Split --> "1" Account : "belongs to"
    Split --> "1" Transaction : "part of"
    Transaction o-- "many" Split : "contains"
```
Sources: [libgnucash/engine/Account.h:20-43](), [libgnucash/engine/AccountP.hpp:1-40]()

## Account Types

GnuCash provides a comprehensive set of account types to represent different financial instruments and categories. Each account type influences how transactions are displayed and treated in reports.

| Account Type | Description | Purpose |
|-------------|-------------|---------|
| `ACCT_TYPE_BANK` | Savings or checking account | Tracks deposited money at a bank |
| `ACCT_TYPE_CASH` | Cash account | Tracks physical currency |
| `ACCT_TYPE_CREDIT` | Credit card account | Tracks credit/debit cards |
| `ACCT_TYPE_ASSET` | Asset account | Tracks general assets |
| `ACCT_TYPE_LIABILITY` | Liability account | Tracks debts and obligations |
| `ACCT_TYPE_STOCK` | Stock account | Tracks investments with price, shares, value |
| `ACCT_TYPE_MUTUAL` | Mutual Fund account | Tracks funds with price, shares, value |
| `ACCT_TYPE_CURRENCY` | Currency trading account | DEPRECATED: For currency exchange (no longer needed) |
| `ACCT_TYPE_INCOME` | Income account | Tracks income sources |
| `ACCT_TYPE_EXPENSE` | Expense account | Tracks expenses |
| `ACCT_TYPE_EQUITY` | Equity account | Balances the balance sheet |
| `ACCT_TYPE_RECEIVABLE` | A/R account | Tracks money owed to you |
| `ACCT_TYPE_PAYABLE` | A/P account | Tracks money you owe |
| `ACCT_TYPE_ROOT` | Root account | Hidden top account of a hierarchy |
| `ACCT_TYPE_TRADING` | Trading account | For multi-commodity transactions |
Sources: [libgnucash/engine/Account.h:97-174]()

## Account Properties

Accounts have numerous properties that define their behavior and appearance. These properties are managed through the `Account` class and its private implementation `AccountPrivate`. Many properties are stored directly in the `AccountPrivate` structure, while others are stored in the associated `KvpFrame` (Key-Value Pair) system.

```mermaid
classDiagram
    class Account {
        +name: String
        +code: String
        +description: String
        +type: GNCAccountType
        +color: String (KVP)
        +notes: String (KVP)
        +parent: Account*
        +commodity: gnc_commodity*
        +commodity_scu: int
        +non_standard_scu: gboolean
        +balance: gnc_numeric (Constructed)
        +cleared_balance: gnc_numeric (Constructed)
        +reconciled_balance: gnc_numeric (Constructed)
        +placeholder: gboolean (KVP)
        +tax_related: gboolean (KVP)
        +hidden: gboolean (KVP)
        +auto_interest: gboolean (KVP)
        +filter: String (KVP)
        +sort_order: String (KVP)
        +sort_reversed: gboolean (KVP)
        +lot_next_id: int (KVP)
        +online_account: String (KVP)
        +import_append_text: String (KVP)
        +is_opening_balance: gboolean (KVP)
        +ofx_income_account: String (KVP)
        +ab_account_id: String (KVP)
        +ab_account_uid: String (KVP)
        +ab_bank_code: String (KVP)
        +ab_trans_retrieval: String (KVP)
    }

    Account o-- "1" Account : parent
    Account o-- "1" gnc_commodity : commodity
```
Key properties include:

1.  **Basic Information**:
    *   `PROP_NAME`: Account name [libgnucash/engine/Account.cpp:94]()
    *   `PROP_CODE`: Accounting code [libgnucash/engine/Account.cpp:96]()
    *   `PROP_DESCRIPTION`: Longer description of the account [libgnucash/engine/Account.cpp:98]()
    *   `PROP_NOTES`: Free-form notes (stored in KVP) [libgnucash/engine/Account.cpp:99]()

2.  **Type and Behavior**:
    *   `PROP_TYPE`: The account type (from the enumeration above) [libgnucash/engine/Account.cpp:101]()
    *   `PROP_PLACEHOLDER`: If TRUE, prevents transactions in this account (stored in KVP) [libgnucash/engine/Account.cpp:117]()
    *   `PROP_HIDDEN`: If TRUE, hides the account from standard reports/views (stored in KVP) [libgnucash/engine/Account.cpp:116]()
    *   `PROP_TAX_RELATED`: Marks the account as tax-relevant (stored in KVP) [libgnucash/engine/Account.cpp:111]()
    *   `PROP_AUTO_INTEREST`: Automatically calculate interest (stored in KVP) [libgnucash/engine/Account.cpp:118]()

3.  **Value Representation**:
    *   `PROP_COMMODITY`: The commodity (currency, stock, etc.) associated with the account [libgnucash/engine/Account.cpp:103]()
    *   `PROP_COMMODITY_SCU`: Smallest Commodity Unit (denominator for fractional values) [libgnucash/engine/Account.cpp:105]()
    *   `PROP_NON_STD_SCU`: Whether a custom SCU different from the commodity's default is used [libgnucash/engine/Account.cpp:106]()

4.  **Structural Properties**:
    *   `PROP_PARENT`: Pointer to parent account (not a direct property, but part of the hierarchy) [libgnucash/engine/Account.cpp:102]()
    *   `children`: Vector of child accounts (managed internally)

5.  **Import/Online Banking Properties (KVP)**:
    *   `KEY_ONLINE_ID`: Online banking ID [libgnucash/engine/Account.cpp:69]()
    *   `KEY_IMP_APPEND_TEXT`: Text to append during import [libgnucash/engine/Account.cpp:70]()
    *   `AB_KEY` (`hbci`): Key for HBCI (German online banking) data [libgnucash/engine/Account.cpp:71]()
    *   `AB_ACCOUNT_ID`: HBCI account ID [libgnucash/engine/Account.cpp:72]()
    *   `AB_BANK_CODE`: Bank code for HBCI [libgnucash/engine/Account.cpp:74]()
    *   `KEY_ASSOC_INCOME_ACCOUNT`: Associated income account for OFX imports [libgnucash/engine/Account.cpp:64]()

Sources: [libgnucash/engine/Account.cpp:64-80](), [libgnucash/engine/Account.cpp:93-141](), [libgnucash/engine/Account.h:297-437]()

## Account Hierarchy

Accounts in GnuCash are organized in a hierarchical tree structure. Every account except the root has one parent, and accounts can have multiple children. The `Account` class manages this hierarchy through internal pointers to parent and child accounts.

```mermaid
graph TD
    root["Root Account (ACCT_TYPE_ROOT)"] --> A["Assets"]
    root --> L["Liabilities"]
    root --> I["Income"]
    root --> E["Expenses"]
    root --> Q["Equity"]
    
    A --> checking["Checking Account"]
    A --> savings["Savings Account"] 
    A --> investments["Investments"]
    
    investments --> stock1["Stock A"]
    investments --> stock2["Stock B"]
    
    E --> food["Food"]
    E --> utilities["Utilities"]
    E --> auto["Automobile"]
```
The key functions for managing the account hierarchy are:

1.  `gnc_account_append_child`: Adds a child account to a parent account [libgnucash/engine/Account.h:640]()
2.  `gnc_account_remove_child`: Removes a child account from a parent [libgnucash/engine/Account.h:641]()
3.  `gnc_account_get_parent`: Gets the parent of an account [libgnucash/engine/Account.h:642]()
4.  `gnc_account_get_children`: Gets all child accounts [libgnucash/engine/Account.h:643]()
5.  `gnc_account_get_children_sorted`: Gets sorted child accounts [libgnucash/engine/Account.h:644]()
6.  `gnc_account_get_root`: Gets the root account from any account [libgnucash/engine/Account.h:645]()
7.  `gnc_account_is_root`: Checks if an account is the root account [libgnucash/engine/Account.h:646]()
8.  `gnc_account_get_full_name`: Gets the full path name of an account [libgnucash/engine/Account.h:647]()
Sources: [libgnucash/engine/Account.h:640-710](), [libgnucash/engine/Account.cpp:668-894]()

## Account Creation and Management

Creating and managing accounts involves several steps, often utilizing the `QofBook` context.

1.  **Creating Accounts**:
    ```c
    Account* account = xaccMallocAccount(book);
    xaccAccountSetName(account, "My Account");
    xaccAccountSetType(account, ACCT_TYPE_BANK);
    xaccAccountSetCommodity(account, commodity);
    gnc_account_append_child(parent, account);
    ```
    The `xaccMallocAccount` function allocates a new `Account` object within the context of a `QofBook` [libgnucash/engine/Account.h:182](). Properties like name, type, and commodity are then set using dedicated setter functions. Finally, `gnc_account_append_child` establishes the hierarchical relationship [libgnucash/engine/Account.h:640]().

2.  **Editing Accounts**:
    ```c
    xaccAccountBeginEdit(account);
    // Make changes to the account
    xaccAccountCommitEdit(account);
    ```
    Account operations use a two-phase commit system to maintain data integrity. `xaccAccountBeginEdit` marks the start of a group of changes, and `xaccAccountCommitEdit` finalizes them, potentially triggering events and updates [libgnucash/engine/Account.h:200-201]().

3.  **Destroying Accounts**:
    ```c
    xaccAccountBeginEdit(account);
    xaccAccountDestroy(account);
    ```
    Destroying an account also follows the begin/commit pattern. `xaccAccountDestroy` removes the account from its parent and the book [libgnucash/engine/Account.h:202]().
Sources: [libgnucash/engine/Account.h:182-219](), [libgnucash/engine/Account.cpp:1879-2024]()

## Account Balances

Accounts track various balances derived from their splits. These balances reflect different reconciliation states and are crucial for financial reporting.

```mermaid
graph TD
    subgraph "Account Balance Types"
        B["Regular Balance (xaccAccountGetBalance)"] 
        CB["Cleared Balance (xaccAccountGetClearedBalance)"]
        RB["Reconciled Balance (xaccAccountGetReconciledBalance)"]
        PB["Present Balance (xaccAccountGetPresentBalance)"]
        PMB["Projected Minimum Balance (xaccAccountGetProjectedMinimumBalance)"]
    end
    
    subgraph "Split Reconcile States"
        n["'n': Not reconciled"] --> B
        c["'c': Cleared"] --> CB
        y["'y': Reconciled"] --> RB
    end
    
    B --> PB
    CB --> PB  
    RB --> PB
    PB --> PMB
    
    subgraph "Balance Computing Methods"
        xaccAccountGetBalance["xaccAccountGetBalance()"]
        xaccAccountGetClearedBalance["xaccAccountGetClearedBalance()"]
        xaccAccountGetReconciledBalance["xaccAccountGetReconciledBalance()"]
        xaccAccountGetPresentBalance["xaccAccountGetPresentBalance()"]
        xaccAccountGetProjectedMinimumBalance["xaccAccountGetProjectedMinimumBalance()"]
    end
    
    B --> xaccAccountGetBalance
    CB --> xaccAccountGetClearedBalance
    RB --> xaccAccountGetReconciledBalance
    PB --> xaccAccountGetPresentBalance
    PMB --> xaccAccountGetProjectedMinimumBalance
```
Key balance-related functions:

1.  **Basic balances**:
    *   `xaccAccountGetBalance`: Gets the total balance of an account, including all splits regardless of reconciliation status [libgnucash/engine/Account.h:562]().
    *   `xaccAccountGetClearedBalance`: Gets the balance of cleared ('c') and reconciled ('y') splits [libgnash/engine/Account.h:563]().
    *   `xaccAccountGetReconciledBalance`: Gets the balance of reconciled ('y') splits only [libgnucash/engine/Account.h:564]().

2.  **Point-in-time balances**:
    *   `xaccAccountGetBalanceAsOfDate`: Gets the total balance as of a specific date [libgnucash/engine/Account.h:565]().
    *   `xaccAccountGetReconciledBalanceAsOfDate`: Gets the reconciled balance as of a specific date [libgnucash/engine/Account.h:566]().

3.  **Currency conversion**:
    *   `xaccAccountGetBalanceInCurrency`: Gets the balance in a specified report commodity, performing currency conversion if necessary [libgnucash/engine/Account.h:567]().
    *   `xaccAccountConvertBalanceToCurrency`: Converts a given `gnc_numeric` balance from the account's commodity to another commodity [libgnucash/engine/Account.h:568]().

Balances are computed from the splits in the account, factoring in their reconciliation status. The implementation handles both simple cases and complex scenarios like multiple currencies.
Sources: [libgnucash/engine/Account.h:562-637](), [libgnucash/engine/Account.cpp:6037-6465]()

## Splits and Transactions

Accounts contain splits, which connect them to transactions. This relationship is at the core of double-entry accounting in GnuCash. Each `Split` object references an `Account`, and each `Account` maintains a list of its associated `Split` objects.

```mermaid
graph TD
    subgraph "Transaction"
        T[Transaction] --- S1[Split 1]
        T --- S2[Split 2]
        T --- S3[Split 3]
    end
    
    S1 --- A1[Account A]
    S2 --- A2[Account B]
    S3 --- A3[Account C]
    
    subgraph "Account A"
        A1 --- SA1[Split 1]
        A1 --- SA2[Split 2]
    end
    
    subgraph "Account B"
        A2 --- SB1[Split 1]
    end
    
    subgraph "Account C"
        A3 --- SC1[Split 1]
        A3 --- SC2[Split 2]
        A3 --- SC3[Split 3]
    end
```
Key functions for working with splits:

1.  `gnc_account_insert_split`: Adds a split to an account [libgnucash/engine/Account.h:381]().
2.  `gnc_account_remove_split`: Removes a split from an account [libgnucash/engine/Account.h:382]().
3.  `gnc_account_foreach_split`: Iterates through all splits in an account, applying a callback function [libgnucash/engine/Account.h:383]().
4.  `gnc_account_find_split`: Finds a split in an account based on a predicate [libgnucash/engine/Account.h:384]().
5.  `xaccAccountGetSplits`: Retrieves a list of all splits associated with an account [libgnucash/engine/Account.h:385]().

When a split is added to an account, it forms a bi-directional link: the split points to the account, and the account has the split in its list of splits.
Sources: [libgnucash/engine/Account.h:381-411](), [libgnucash/engine/Account.cpp:4483-4596]()

## KVP (Key-Value Pair) System

GnuCash uses a KVP (Key-Value Pair) system, implemented by `KvpFrame`, to store additional data with accounts. This provides a flexible way to associate arbitrary data with accounts without modifying the core structure. The `KvpFrame` allows for hierarchical storage of key-value pairs, where values can be primitive types or nested `KvpFrame` objects.

```mermaid
graph TD
    Account --> KVPFrame["KvpFrame (Key-Value Store)"]
    
    KVPFrame --> Tax["tax/"]
    KVPFrame --> Online["online/"]
    KVPFrame --> Import["import-map/"]
    KVPFrame --> Custom["custom-data/"]
    
    Tax --> TR["tax-related"]
    Tax --> TC["tax-code"]
    Tax --> TS["tax-source"]
    
    Online --> OID["online_id"]
    Online --> AB["hbci/"]
    AB --> ABID["account-id"]
    AB --> ABBC["bank-code"]
    
    Import --> IMap["import-map/"]
    Import --> BMap["import-map-bayes/"]
    IMap --> IMAP_FRAME_DESC["desc"]
    IMap --> IMAP_FRAME_MEMO["memo"]
    IMap --> IMAP_FRAME_CSV["csv-account-map"]
    BMap --> IMAP_FRAME_BAYES["import-map-bayes"]
```
Common KVP paths used with accounts:

1.  **Tax-related information**:
    *   `KEY_TAX_RELATED`: Whether the account is tax-related [libgnucash/engine/Account.cpp:111]()
    *   `PROP_TAX_CODE`: Tax code applicable to the account [libgnucash/engine/Account.cpp:112]()
    *   `PROP_TAX_SOURCE`: Source of tax information [libgnucash/engine/Account.cpp:113]()

2.  **Online banking**:
    *   `KEY_ONLINE_ID`: Online banking ID [libgnucash/engine/Account.cpp:69]()
    *   `AB_ACCOUNT_ID`: HBCI (German online banking) account ID [libgnucash/engine/Account.cpp:72]()
    *   `AB_BANK_CODE`: Bank code for HBCI [libgnucash/engine/Account.cpp:74]()

3.  **Import mappings**:
    *   `IMAP_FRAME`: Base path for import maps [gnucash/gnome/dialog-imap-editor.c:44]()
    *   `IMAP_FRAME_BAYES`: Bayesian matching data for imports [gnucash/gnome/dialog-imap-editor.c:43]()
    *   `IMAP_FRAME_DESC`: Description field for import maps [gnucash/gnome/dialog-imap-editor.c:46]()
    *   `IMAP_FRAME_MEMO`: Memo field for import maps [gnucash/gnome/dialog-imap-editor.c:47]()
    *   `IMAP_FRAME_CSV`: CSV account map [gnucash/gnome/dialog-imap-editor.c:48]()

4.  **Other settings**:
    *   `PROP_COLOR`: Account color in UI (stored in KVP) [libgnucash/engine/Account.cpp:98]()
    *   `PROP_NOTES`: Account notes (stored in KVP) [libgnucash/engine/Account.cpp:99]()
    *   `PROP_PLACEHOLDER`: Whether the account is a placeholder (stored in KVP) [libgnucash/engine/Account.cpp:117]()
    *   `PROP_HIDDEN`: Whether the account is hidden (stored in KVP) [libgnucash/engine/Account.cpp:116]()

The `KvpFrame` system allows for nested paths, enabling complex data structures. For example, `get_child_frame_or_nullptr` and `get_child_frame_or_create` functions navigate and create nested frames [libgnucash/engine/kvp-frame.cpp:67-97]().
Sources: [libgnucash/engine/Account.cpp:64-80](), [libgnucash/engine/Account.cpp:111-115](), [libgnucash/engine/kvp-frame.cpp:67-97](), [gnucash/gnome/dialog-imap-editor.c:42-48]()

## Integration with QofBook

Accounts are stored within a `QofBook`, which represents a complete dataset in GnuCash. The `QofBook` acts as a container for all financial entities, including accounts, transactions, and commodities. It manages the relationships between these entities and provides lookup services.

```mermaid
graph TD
    Book["QofBook (Dataset)"] --> RC["Root Account (GNC_ID_ROOT_ACCOUNT)"]
    Book --> Collections["Entity Collections (hash_of_collections)"]
    
    RC --> A1["Account 1"]
    RC --> A2["Account 2"]
    RC --> A3["Account 3"]
    
    A1 --> A11["Account 1.1"]
    A1 --> A12["Account 1.2"]
    
    Collections --> AC["Account Collection"]
    Collections --> TC["Transaction Collection"]
    Collections --> CC["Commodity Collection"]
    
    AC -.-> A1
    AC -.-> A2
    AC -.-> A3
    AC -.-> A11
    AC -.-> A12
```
Key functions for book integration:

1.  `gnc_book_get_root_account`: Retrieves the root account of a given `QofBook` [libgnucash/engine/Account.h:247]().
2.  `gnc_book_set_root_account`: Sets the root account for a `QofBook` [libgnucash/engine/Account.h:248]().
3.  `xaccAccountLookup`: Finds an account by its `GncGUID` within a specified `QofBook` [libgnucash/engine/Account.h:249]().

Every account belongs to a `QofBook`, and accounts from different books cannot be mixed in a hierarchy. The `QofBook` also manages the backend storage for these entities through a `QofSession` [libgnucash/engine/qofsession.cpp:119]().
Sources: [libgnucash/engine/Account.h:247-261](), [libgnucash/engine/qofbook.cpp:247-249](), [libgnucash/engine/qofbook.h:154](), [libgnucash/engine/qofsession.cpp:119]()

## Account Commodities

Each account has an associated `gnc_commodity` that represents what the account tracks (e.g., a currency, stock, mutual fund, etc.). This commodity defines the unit of value for all splits within that account.

```mermaid
graph TD
    Account --> Commodity["gnc_commodity"]
    
    Commodity --> Currency["Currency (USD, EUR, etc.)"]
    Commodity --> Stock["Stock (AAPL, MSFT, etc.)"]
    Commodity --> Fund["Mutual Fund"]
    Commodity --> Other["Other Tradables"]
    
    Account --> SCU["Smallest Commodity Unit (SCU)"]
    SCU --> Default["Default from Commodity"]
    SCU --> Custom["Custom Override"]
    
    subgraph "Example SCUs"
        USD["USD: 100 (cents)"]
        JPY["JPY: 1 (no decimals)"]
        BTC["BTC: 100,000,000 (satoshis)"]
        Stock2["Stock: 1000 (milli-shares)"]
    end
```
The commodity determines:
1.  What the account's amounts represent (dollars, shares of stock, etc.).
2.  The default precision for values (Smallest Commodity Unit or SCU).

Key commodity-related functions:

1.  `xaccAccountSetCommodity`: Sets the account's commodity [libgnucash/engine/Account.h:497]().
2.  `xaccAccountGetCommodity`: Gets the account's commodity [libgnucash/engine/Account.h:498]().
3.  `xaccAccountSetCommoditySCU`: Sets the account's smallest commodity unit, potentially overriding the commodity's default [libgnucash/engine/Account.h:499]().
4.  `xaccAccountGetCommoditySCU`: Gets the account's smallest commodity unit [libgnucash/engine/Account.h:500]().
5.  `gnc_account_get_currency_or_parent`: Gets a currency from the account or its parent, useful for determining the effective currency in a hierarchy [libgnucash/engine/Account.h:501]().

The SCU represents the denominator for fractional values (e.g., 100 for dollars with cents, 1000 for stocks with milli-shares precision). This is stored as `PROP_COMMODITY_SCU` and `PROP_NON_STD_SCU` in the `Account` properties [libgnucash/engine/Account.cpp:105-106]().
Sources: [libgnucash/engine/Account.h:497-558](), [libgnucash/engine/Account.cpp:105-106](), [libgnucash/engine/Account.cpp:5551-5610](), [libgnucash/engine/gnc-commodity.cpp:50-68]()

## Best Practices

When working with the Account system in GnuCash, following these best practices ensures data integrity, performance, and maintainability:

1.  **Account Hierarchy**:
    *   Create a logical hierarchy that matches your financial organization.
    *   Use account types appropriately for the intended purpose.
    *   Consider using placeholder accounts for organizational structure.

2.  **Data Integrity**:
    *   Always use `xaccAccountBeginEdit` and `xaccAccountCommitEdit` pairs when modifying accounts to ensure atomicity and proper event signaling [libgnucash/engine/Account.h:200-201]().
    *   Check return values of functions that can fail.
    *   Do not mix accounts from different `QofBook` instances.

3.  **Performance**:
    *   For large account trees, use sorted access when possible (e.g., `gnc_account_get_children_sorted`).
    *   Consider using deferred balance computation when making many changes to avoid redundant calculations.
    *   Utilize cached values rather than recalculating when appropriate.

4.  **Customization**:
    *   Use `KvpFrame` objects for extending accounts with custom data, rather than modifying the core `Account` structure [libgnucash/engine/kvp-frame.cpp:1-217]().
    *   Keep KVP paths organized and documented for clarity.
    *   Consider standardizing custom KVP paths across your application to prevent conflicts.
Sources: [libgnucash/engine/Account.cpp:6826-6842](), [libgnucash/engine/Account.h:200-201](), [libgnucash/engine/kvp-frame.cpp:1-217](), [libgnucash/engine/test/utest-Account.cpp:416-437]()

## Summary

The Account system in GnuCash provides a flexible, powerful foundation for financial accounting. It implements a hierarchical structure of accounts with various types and properties, supports complex balance calculations, and integrates with the transaction system to enable double-entry accounting. The KVP system allows for extensibility without modifying the core data structure.

Key features of the Account system include:
*   Hierarchical organization with parent-child relationships.
*   Support for various account types (bank, cash, stock, etc.).
*   Connection to transactions through splits.
*   Balance calculations with support for different reconciliation states.
*   Flexible storage of additional data through `KvpFrame` objects.
*   Integration with the `QofBook` system for dataset management.

Understanding the Account system is essential for working with GnuCash data and extending its functionality.

---

# Page: Transactions and Splits

# Transactions and Splits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [borrowed/jenny/jenny.c](borrowed/jenny/jenny.c)
- [libgnucash/backend/dbi/gnc-backend-dbi.cpp](libgnucash/backend/dbi/gnc-backend-dbi.cpp)
- [libgnucash/core-utils/gnc-locale-utils.cpp](libgnucash/core-utils/gnc-locale-utils.cpp)
- [libgnucash/core-utils/gnc-locale-utils.hpp](libgnucash/core-utils/gnc-locale-utils.hpp)
- [libgnucash/engine/Split.cpp](libgnucash/engine/Split.cpp)
- [libgnucash/engine/Split.h](libgnucash/engine/Split.h)
- [libgnucash/engine/Transaction.cpp](libgnucash/engine/Transaction.cpp)
- [libgnucash/engine/Transaction.h](libgnucash/engine/Transaction.h)
- [libgnucash/engine/gnc-date.cpp](libgnucash/engine/gnc-date.cpp)
- [libgnucash/engine/gnc-date.h](libgnucash/engine/gnc-date.h)
- [libgnucash/engine/gnc-datetime.cpp](libgnucash/engine/gnc-datetime.cpp)
- [libgnucash/engine/gnc-datetime.hpp](libgnucash/engine/gnc-datetime.hpp)
- [libgnucash/engine/gnc-int128.cpp](libgnucash/engine/gnc-int128.cpp)
- [libgnucash/engine/gnc-lot.cpp](libgnucash/engine/gnc-lot.cpp)
- [libgnucash/engine/gnc-numeric.cpp](libgnucash/engine/gnc-numeric.cpp)
- [libgnucash/engine/gnc-numeric.h](libgnucash/engine/gnc-numeric.h)
- [libgnucash/engine/gnc-numeric.hpp](libgnucash/engine/gnc-numeric.hpp)
- [libgnucash/engine/gnc-rational-rounding.hpp](libgnucash/engine/gnc-rational-rounding.hpp)
- [libgnucash/engine/gnc-rational.cpp](libgnucash/engine/gnc-rational.cpp)
- [libgnucash/engine/gnc-timezone.cpp](libgnucash/engine/gnc-timezone.cpp)
- [libgnucash/engine/gnc-timezone.hpp](libgnucash/engine/gnc-timezone.hpp)
- [libgnucash/engine/test-core/test-engine-stuff.cpp](libgnucash/engine/test-core/test-engine-stuff.cpp)
- [libgnucash/engine/test/gtest-gnc-datetime.cpp](libgnucash/engine/test/gtest-gnc-datetime.cpp)
- [libgnucash/engine/test/gtest-gnc-int128.cpp](libgnucash/engine/test/gtest-gnc-int128.cpp)
- [libgnucash/engine/test/gtest-gnc-numeric.cpp](libgnucash/engine/test/gtest-gnc-numeric.cpp)
- [libgnucash/engine/test/gtest-gnc-timezone.cpp](libgnucash/engine/test/gtest-gnc-timezone.cpp)
- [libgnucash/engine/test/test-engine-kvp-properties.c](libgnucash/engine/test/test-engine-kvp-properties.c)
- [libgnucash/engine/test/test-gnc-date.c](libgnucash/engine/test/test-gnc-date.c)
- [libgnucash/engine/test/test-numeric.cpp](libgnucash/engine/test/test-numeric.cpp)
- [libgnucash/engine/test/utest-Split.cpp](libgnucash/engine/test/utest-Split.cpp)
- [libgnucash/engine/test/utest-Transaction.cpp](libgnucash/engine/test/utest-Transaction.cpp)

</details>



This document describes the core implementation of double-entry accounting in GnuCash through transactions and splits. It covers how transactions and splits are structured, their relationship with accounts, and the mechanisms that ensure data integrity during editing operations.

For information about the account structure that contains these splits, see [Account System](#2.1).

## Overview of Double-Entry Accounting in GnuCash

GnuCash implements double-entry accounting using a conceptual model of Transactions and Splits. Each financial event is represented as a Transaction containing two or more Splits. Each Split links a Transaction to exactly one Account and represents either a debit or credit to that account.

```mermaid
graph TD
    subgraph "Double-Entry Transaction Model"
        T["Transaction"] --> S1["Split (Debit)"]
        T --> S2["Split (Credit)"]
        S1 --> A1["Account A"]
        S2 --> A2["Account B"]
    end
```

This model enforces the accounting principle that "money must come from somewhere and go somewhere" - the total of all debits must equal the total of all credits in any given transaction.

Sources: [libgnucash/engine/Transaction.h:23-33](), [libgnucash/engine/Split.h:1-10]()

## Core Data Structures

### Transaction Structure

The `Transaction` object is defined in [libgnucash/engine/TransactionP.hpp]() with these key components:

```mermaid
classDiagram
    class Transaction {
        +string description
        +string num
        +time64 date_posted
        +time64 date_entered
        +GList* splits
        +gnc_commodity* currency
        +KvpFrame* kvp_data
        +string notes
        +gboolean read_only
        +gboolean is_closing
        +gint editlevel
        +BeginEdit()
        +CommitEdit()
        +RollbackEdit()
    }
    class Split {
        +Transaction* parent
        +Account* account
        +string memo
        +string action
        +gnc_numeric amount
        +gnc_numeric value
        +char reconciled
        +GNCLot* lot
        +Split* gains_split
    }
    class Account {
        +List~Split~ splits
        +GNCAccountType type
        +string name
        +gnc_commodity* commodity
        +int commodity_scu
        +gnc_numeric balance
    }
    
    Transaction "1" --o "*" Split : contains
    Split "*" --o "1" Account : belongs to
```

A `Transaction` includes:
- Description and reference number (`num`)
- Timestamps for when posted and entered, using `time64` (a 64-bit integer type for seconds since epoch) [libgnucash/engine/gnc-date.h:87-94]()
- List of splits
- Transaction currency
- KVP (Key-Value Pair) data for extensions
- Read-only status and edit level tracking

Sources: [libgnucash/engine/TransactionP.hpp:59-77](), [libgnucash/engine/Transaction.cpp:26-60]()

### Split Structure

A `Split` represents an entry in a transaction, linking the transaction to an account:

- `memo`: Description specific to this split
- `action`: Classification like "Deposit", "Withdrawal", etc.
- `amount`: Quantity in account's commodity, represented by `gnc_numeric`
- `value`: Quantity in transaction's currency, represented by `gnc_numeric`
- `reconciled`: Reconciliation status (`NREC` = new, `C` = cleared, `Y` = reconciled) [libgnucash/engine/Split.h:60-62]()
- `lot`: For investment lot tracking
- `account`: The account this split affects
- `parent`: The transaction this split belongs to

Sources: [libgnucash/engine/Split.h:30-65](), [libgnucash/engine/Split.cpp:1-25]()

## Amount vs. Value in Splits

An important distinction exists between a split's `amount` and `value`:

- **amount**: Quantity expressed in the account's commodity. This is the actual number of units of the commodity being moved.
- **value**: Quantity expressed in the transaction's currency. This represents the monetary worth of the `amount` at the time of the transaction.

For transactions involving different currencies or commodities, the amount and value will differ. For example, when buying shares of stock:

```
Transaction (in USD):
  Split 1: -1000 USD (amount) = -1000 USD (value) → Bank Account
  Split 2: 50 AAPL (amount) = 1000 USD (value) → Stock Account
```

Sources: [libgnucash/engine/Transaction.h:50-65](), [gnucash/gnome/assistant-stock-transaction.cpp:150-180]()

## Transaction-Split-Account Relationships

The relationships between the three main entities in the GnuCash engine follow these constraints:

1. Every `Transaction` must have at least two `Splits`.
2. Each `Split` belongs to exactly one `Transaction` and one `Account`.
3. The sum of `Split` values in a `Transaction` must be zero (balanced).
4. An `Account` can contain any number of `Splits` from different `Transactions`.

```mermaid
graph TD
    subgraph "Bidirectional Relationships"
        T["Transaction"] <-->|"contains/has parent"| S1["Split 1"]
        T <-->|"contains/has parent"| S2["Split 2"]
        S1 <-->|"belongs to/contains"| A1["Account A"]
        S2 <-->|"belongs to/contains"| A2["Account B"]
    end
```

This bidirectional relationship is essential for data integrity - if a `Split` points to an `Account`, then the `Account` must point to the `Split`, and vice-versa.

Sources: [libgnucash/engine/Transaction.cpp:240-290](), [libgnucash/engine/Account.cpp:385-410]()

## Transaction Lifecycle and Editing

GnuCash implements a two-phase commit pattern for transaction editing to ensure data consistency:

```mermaid
stateDiagram-v2
    [*] --> "New Transaction"
    "New Transaction" --> "Editing" : xaccTransBeginEdit()
    "Editing" --> "Committed" : xaccTransCommitEdit()
    "Editing" --> "New Transaction" : xaccTransRollbackEdit()
    "Committed Transaction" --> "Editing" : xaccTransBeginEdit()
```

### Editing Process:

1.  **`xaccTransBeginEdit()`**: Begins the edit session, increments the edit level.
    *   If the transaction is already being edited, simply increments the edit level.
    *   Sets event flags and marks the transaction as dirty.
    *   This function is defined in [libgnucash/engine/Transaction.cpp:750-850]().

2.  **`xaccTransCommitEdit()`**: Validates and commits changes.
    *   Decrements the edit level; only performs commit when returning to zero.
    *   Validates transaction has at least two splits.
    *   Ensures splits balance (value sums to zero).
    *   Updates account balances.
    *   Generates events notifying of the change.
    *   This function is defined in [libgnucash/engine/Transaction.cpp:900-1050]().

3.  **`xaccTransRollbackEdit()`**: Discards changes.
    *   Decrements the edit level; only performs rollback when returning to zero.
    *   Restores original transaction state from backup.
    *   This function is defined in [libgnucash/engine/Transaction.cpp:1100-1150]().

Sources: [libgnucash/engine/Transaction.cpp:750-850](), [libgnucash/engine/Transaction.cpp:900-1050](), [libgnucash/engine/Transaction.cpp:1100-1150]()

## Example: Creating a Transaction

Below is an example of how to programmatically create a balanced transaction:

```c
// Create new transaction
Transaction *txn = xaccMallocTransaction(book);

// Begin edit session
xaccTransBeginEdit(txn);

// Set transaction properties
xaccTransSetCurrency(txn, currency);
xaccTransSetDescription(txn, "Grocery Purchase");
xaccTransSetDatePostedSecs(txn, time(NULL));

// Create and set up first split (expense)
Split *split1 = xaccMallocSplit(book);
xaccSplitSetParent(split1, txn);
xaccSplitSetAccount(split1, expense_account);
xaccSplitSetMemo(split1, "Weekly groceries");
xaccSplitSetAmount(split1, gnc_numeric_create(4500, 100)); // $45.00
xaccSplitSetValue(split1, gnc_numeric_create(4500, 100));  // $45.00

// Create and set up second split (bank account)
Split *split2 = xaccMallocSplit(book);
xaccSplitSetParent(split2, txn);
xaccSplitSetAccount(split2, bank_account);
xaccSplitSetMemo(split2, "Weekly groceries");
xaccSplitSetAmount(split2, gnc_numeric_create(-4500, 100)); // -$45.00
xaccSplitSetValue(split2, gnc_numeric_create(-4500, 100));  // -$45.00

// Commit the transaction
xaccTransCommitEdit(txn);
```

Sources: [libgnucash/engine/test-core/test-engine-stuff.cpp:320-380]()

## Stock Transactions and Multi-Commodity Handling

GnuCash handles stock transactions and other multi-commodity transactions through the split amount/value mechanism:

```mermaid
graph TD
    subgraph "Stock Purchase Example"
        T["Transaction (USD)"] --> S1["Split 1<br>amount: -1000 USD<br>value: -1000 USD"]
        S1 --> A1["Bank Account (USD)"]
        T --> S2["Split 2<br>amount: 50 AAPL<br>value: 1000 USD"]
        S2 --> A2["Stock Account (AAPL)"]
    end
```

In stock transactions:
- Split amount represents quantity in the account's commodity (shares for stock accounts).
- Split value represents the monetary value in the transaction's currency.
- The "price" is implicit in the ratio between value and amount.

GnuCash provides a Stock Transaction Assistant to help users create these more complex multi-commodity transactions correctly.

Sources: [gnucash/gnome/assistant-stock-transaction.cpp:150-200](), [gnucash/gnome/assistant-stock-transaction.cpp:500-650]()

## Balances and Split Summarization

Accounts calculate their balances by summing the amounts of splits they contain:

- **Balance**: Sum of all splits' amounts.
- **Cleared Balance**: Sum of all cleared or reconciled splits.
- **Reconciled Balance**: Sum of only reconciled splits.

These balances are maintained by `Account` methods like:
- `xaccAccountGetBalance`
- `xaccAccountGetClearedBalance`
- `xaccAccountGetReconciledBalance`

For performance reasons, running balances are cached and recomputed when necessary.

Sources: [libgnucash/engine/Account.cpp:560-580](), [libgnucash/engine/Account.h:560-576]()

## Key-Value Metadata

Both `Transactions` and `Splits` can store additional metadata using the KVP (Key-Value Pair) framework. This is used for:

- Transaction notes (`trans_notes_str`) [libgnucash/engine/test/utest-Transaction.cpp:48]()
- Void information (reason, time, etc.) (`void_reason_str`, `void_time_str`, `void_former_notes_str`) [libgnucash/engine/test/utest-Transaction.cpp:49-51]()
- Transaction flags (`trans_is_closing_str`) [libgnucash/engine/test/utest-Transaction.cpp:53]()
- Online banking IDs
- Split lot management information
- Other application-specific extensions

```c
// Example of adding metadata to a transaction
xaccTransSetNotes(txn, "Sample transaction notes");

// Internal implementation uses KVP
frame->set({trans_notes_str}, new KvpValue(g_strdup("Sample transaction notes")));
qof_instance_set_slots(QOF_INSTANCE(txn), frame);
```

Sources: [libgnucash/engine/Transaction.cpp:2600-2650](), [libgnucash/engine/kvp-frame.cpp:1-40]()

## Relationship to Lots

GnuCash uses "Lots" to track groups of related splits, particularly for:
- Stock/investment lot tracking
- Payment/invoice matching in business features

A `Split` can be assigned to a `Lot` using the `gnc_lot_add_split` function, which creates the necessary linkage. The `GNCLot` object is defined in [libgnucash/engine/gnc-lot.h]().

Sources: [libgnucash/engine/Split.cpp:450-490](), [libgnucash/engine/gnc-lot.h:30-60]()

## GncNumeric Fixed-Point Arithmetic System

GnuCash uses a custom fixed-point arithmetic system, `GncNumeric`, to ensure precision in financial calculations, avoiding floating-point inaccuracies. This system represents numbers as fractions (numerator/denominator) using 64-bit integers.

```mermaid
classDiagram
    class GncNumeric {
        -int64_t m_num
        -int64_t m_den
        +GncNumeric(int64_t num, int64_t den)
        +GncNumeric(double d)
        +GncNumeric(GncRational rr)
        +GncNumeric(const std::string& s, bool autoround)
        +int64_t num() const
        +int64_t denom() const
        +GncNumeric reduce() const
        +GncNumeric convert_sigfigs(int sigfigs) const
        +static GncNumeric zero()
        +static GncNumeric one()
    }
    class GncRational {
        -GncInt128 m_num
        -GncInt128 m_den
        +GncRational(GncInt128 num, GncInt128 den)
        +GncRational reduce() const
        +GncRational round_to_numeric() const
    }
    class GncInt128 {
        // Represents a 128-bit integer
    }

    GncNumeric "1" -- "1" GncRational : constructed from
    GncRational "1" -- "2" GncInt128 : uses
```

Key aspects of `GncNumeric`:
-   **Representation**: Stores numbers as a numerator (`m_num`) and a denominator (`m_den`), both `int64_t`. [libgnucash/engine/gnc-numeric.hpp:50-51]()
-   **Constructors**: Can be constructed from `int64_t` pairs, `double`, `GncRational`, or `std::string`. [libgnucash/engine/gnc-numeric.cpp:87-119](), [libgnucash/engine/gnc-numeric.cpp:128-200]()
-   **Precision**: The maximum number of significant digits is controlled by `max_leg_digits`, which is 18. [libgnucash/engine/gnc-numeric.cpp:51]()
-   **Reduction**: The `reduce()` method simplifies the fraction by dividing both numerator and denominator by their greatest common divisor. [libgnucash/engine/gnc-numeric.hpp:100]()
-   **Rounding**: Supports various rounding modes, including `RoundType::bankers` for converting to a specific number of significant figures. [libgnucash/engine/gnc-rational-rounding.hpp]()
-   **`GncRational`**: For intermediate calculations that might exceed 64-bit integer limits, `GncRational` uses `GncInt128` (a 128-bit integer type) for its numerator and denominator. `GncNumeric` can be constructed from a `GncRational`, which handles potential overflow by rounding if necessary. [libgnucash/engine/gnc-numeric.cpp:71-85]()
-   **Error Handling**: Throws `std::invalid_argument`, `std::overflow_error`, or `std::underflow_error` for invalid operations or values that cannot be represented. [libgnucash/engine/gnc-numeric.cpp:73-76](), [libgnucash/engine/gnc-numeric.cpp:91-94]()

This system is crucial for maintaining accuracy in all financial calculations within GnuCash.

Sources: [libgnucash/engine/gnc-numeric.cpp:1-23](), [libgnucash/engine/gnc-numeric.hpp:1-23](), [libgnucash/engine/test/gtest-gnc-numeric.cpp:35-111]()

## Date and Time Handling

GnuCash uses a custom `time64` type (a `gint64`) for storing timestamps to avoid the Year 2038 problem associated with 32-bit `time_t`. This ensures that dates beyond January 19, 2038, can be correctly represented.

```mermaid
classDiagram
    class time64 {
        <<typedef>>
        gint64 t
    }
    class GncDateTime {
        -boost::local_time::local_date_time m_ldt
        +GncDateTime(time64 secs)
        +GncDateTime(struct tm& time)
        +GncDateTime(int year, int month, int day)
        +time64 to_time64() const
        +struct tm utc_tm() const
        +std::string format(const std::string& fmt) const
    }
    class GncDate {
        -boost::gregorian::date m_date
        +GncDate()
        +GncDate(int year, int month, int day)
        +GncDate(const std::string& s, const std::string& fmt_name)
        +bool isnull() const
        +std::string format(const std::string& fmt) const
    }
    class TimeZoneProvider {
        +TZ_Ptr get(int year) const
    }

    time64 "1" -- "1" GncDateTime : used by
    GncDateTime "1" -- "1" TimeZoneProvider : uses
    GncDate "1" -- "1" GncDateTime : can convert to
```

Key components and functions:
-   **`time64`**: A 64-bit integer representing seconds since 00:00:00 UTC 01 January 1970. [libgnucash/engine/gnc-date.h:87-94]()
-   **`GncDateTime`**: A C++ class that wraps `boost::local_time::local_date_time` for robust date and time manipulation, including timezone awareness. [libgnucash/engine/gnc-datetime.hpp]()
    *   Constructors allow creation from `time64`, `struct tm`, or year/month/day. [libgnucash/engine/gnc-datetime.cpp:200-210]()
    *   Provides methods to convert back to `time64` and `struct tm` (UTC). [libgnucash/engine/gnc-datetime.cpp:212-215]()
-   **`GncDate`**: A C++ class for date-only operations, wrapping `boost::gregorian::date`. [libgnucash/engine/gnc-datetime.hpp]()
    *   Supports various date formats for parsing and formatting, including locale-specific and ISO formats. [libgnucash/engine/gnc-datetime.cpp:95-162]()
    *   Handles date completion for inputs without a year, using either the current year or a sliding 12-month window. [libgnucash/engine/gnc-date.h:138-142]()
-   **`TimeZoneProvider`**: Manages timezone information, providing `boost::local_time::time_zone` objects for specific years. This is crucial for handling historical DST changes. [libgnucash/engine/gnc-timezone.hpp]()
-   **POSIX Replacements**: Functions like `gnc_localtime`, `gnc_gmtime`, and `gnc_mktime` provide 64-bit safe alternatives to standard POSIX time functions. [libgnucash/engine/gnc-date.h:162-175]()

This comprehensive date and time system ensures that GnuCash can accurately handle financial data across different timezones and historical periods.

Sources: [libgnucash/engine/gnc-date.h:28-59](), [libgnucash/engine/gnc-date.cpp:1-26](), [libgnucash/engine/gnc-datetime.cpp:1-23](), [libgnucash/engine/test/gtest-gnc-datetime.cpp:37-162]()

## Conclusion

Transactions and Splits form the core of GnuCash's double-entry accounting implementation, with careful design to ensure data integrity through validation and the two-phase edit process. The separation of amount and value enables multi-currency and investment transactions, while the bidirectional relationships among `Transaction`, `Split`, and `Account` objects maintain consistent data state throughout the application. The `GncNumeric` and `GncDateTime` systems provide the necessary precision and temporal accuracy for robust financial management.

---

# Page: KVP Framework

# KVP Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/engine-common.i](bindings/engine-common.i)
- [gnucash/gnome/dialog-imap-editor.c](gnucash/gnome/dialog-imap-editor.c)
- [gnucash/gtkbuilder/dialog-imap-editor.glade](gnucash/gtkbuilder/dialog-imap-editor.glade)
- [libgnucash/backend/xml/test/test-kvp-frames.cpp](libgnucash/backend/xml/test/test-kvp-frames.cpp)
- [libgnucash/engine/Account.cpp](libgnucash/engine/Account.cpp)
- [libgnucash/engine/Account.h](libgnucash/engine/Account.h)
- [libgnucash/engine/Account.hpp](libgnucash/engine/Account.hpp)
- [libgnucash/engine/AccountP.hpp](libgnucash/engine/AccountP.hpp)
- [libgnucash/engine/Query.cpp](libgnucash/engine/Query.cpp)
- [libgnucash/engine/Query.h](libgnucash/engine/Query.h)
- [libgnucash/engine/gnc-aqbanking-templates.cpp](libgnucash/engine/gnc-aqbanking-templates.cpp)
- [libgnucash/engine/gnc-option-date.cpp](libgnucash/engine/gnc-option-date.cpp)
- [libgnucash/engine/gnc-option-date.hpp](libgnucash/engine/gnc-option-date.hpp)
- [libgnucash/engine/gncAddress.c](libgnucash/engine/gncAddress.c)
- [libgnucash/engine/kvp-frame.cpp](libgnucash/engine/kvp-frame.cpp)
- [libgnucash/engine/kvp-frame.hpp](libgnucash/engine/kvp-frame.hpp)
- [libgnucash/engine/kvp-value.cpp](libgnucash/engine/kvp-value.cpp)
- [libgnucash/engine/kvp-value.hpp](libgnucash/engine/kvp-value.hpp)
- [libgnucash/engine/qof.h](libgnucash/engine/qof.h)
- [libgnucash/engine/qofclass.h](libgnucash/engine/qofclass.h)
- [libgnucash/engine/qofinstance-p.h](libgnucash/engine/qofinstance-p.h)
- [libgnucash/engine/qofinstance.cpp](libgnucash/engine/qofinstance.cpp)
- [libgnucash/engine/qofobject.h](libgnucash/engine/qofobject.h)
- [libgnucash/engine/qofquery.cpp](libgnucash/engine/qofquery.cpp)
- [libgnucash/engine/qofquerycore.cpp](libgnucash/engine/qofquerycore.cpp)
- [libgnucash/engine/qofquerycore.h](libgnucash/engine/qofquerycore.h)
- [libgnucash/engine/test/gtest-gnc-option.cpp](libgnucash/engine/test/gtest-gnc-option.cpp)
- [libgnucash/engine/test/gtest-gnc-optiondb.cpp](libgnucash/engine/test/gtest-gnc-optiondb.cpp)
- [libgnucash/engine/test/gtest-gnc-rational.cpp](libgnucash/engine/test/gtest-gnc-rational.cpp)
- [libgnucash/engine/test/gtest-import-map.cpp](libgnucash/engine/test/gtest-import-map.cpp)
- [libgnucash/engine/test/test-kvp-frame.cpp](libgnucash/engine/test/test-kvp-frame.cpp)
- [libgnucash/engine/test/test-kvp-value.cpp](libgnucash/engine/test/test-kvp-value.cpp)
- [libgnucash/engine/test/utest-Account.cpp](libgnucash/engine/test/utest-Account.cpp)

</details>



The Key-Value Pair (KVP) Framework is a flexible data storage system used throughout GnuCash that allows arbitrary metadata to be attached to financial objects. It provides a structured way to extend core objects with additional data without modifying their primary structure.

## Purpose and Scope

The KVP Framework serves as the fundamental extensibility mechanism in GnuCash, enabling:

- Storage of arbitrary metadata on accounts, transactions, books, and other objects
- Hierarchical organization of data through nested frames
- Support for multiple data types including numbers, strings, dates, and lists
- Persistence of this metadata through the storage backend

This document covers the KVP data structures, their API, and common usage patterns. For information about the QOF (Query Object Framework) instance system that uses KVP frames, see [Core Financial Engine](#2).

## Architecture

The KVP Framework consists of two primary classes: `KvpFrame` and `KvpValue`.

```mermaid
classDiagram
    class KvpFrame {
        +map_type m_valuemap
        +get_slot(Path) KvpValue*
        +set(string, KvpValue*) KvpValue*
        +set_path(Path, KvpValue*) KvpValue*
        +get_child_frame_or_nullptr(Path) KvpFrame*
        +get_child_frame_or_create(Path) KvpFrame*
        +to_string() string
        +get_keys() vector~string~
    }
    
    class KvpValue {
        +Type type
        +get_type() Type
        +get~T~() T
        +get_ptr~T~() T*
        +to_string(string) string
    }
    
    KvpFrame "1" *-- "*" KvpValue: contains
    KvpValue "0..1" *-- "0..1" KvpFrame: may contain
    
    class "Type (enum)" {
        INVALID
        INT64
        DOUBLE
        NUMERIC
        STRING
        GUID
        TIME64
        GDATE
        FRAME
        GLIST
    }
    
    KvpValue -- "Type (enum)"
```
Sources: [libgnucash/engine/kvp-frame.hpp:1-195](), [libgnucash/engine/kvp-value.hpp:1-50]()

### KvpValue Types

`KvpValue` objects can store multiple data types, allowing the framework to handle various kinds of metadata. The `KvpValueImpl` struct uses `boost::variant` to hold these different types [libgnucash/engine/kvp-value.hpp:51-144]().

| Type | Description | C++ Type | QOF Equivalent |
|------|-------------|----------|----------------|
| `INVALID` | Invalid value | - | - |
| `INT64` | 64-bit integer | `int64_t` | `QOF_TYPE_INT64` |
| `DOUBLE` | Floating point | `double` | `QOF_TYPE_DOUBLE` |
| `NUMERIC` | GnuCash numeric | `gnc_numeric` | `QOF_TYPE_NUMERIC` |
| `STRING` | Character string | `const char*` | `QOF_TYPE_STRING` |
| `GUID` | GnuCash GUID | `GncGUID*` | `QOF_TYPE_GUID` |
| `TIME64` | Time value | `Time64` | `QOF_TYPE_DATE` |
| `PLACEHOLDER_DONT_USE` | (Replaces `KVP_TYPE_BINARY`) | - | - |
| `GLIST` | List of values | `GList*` | (no QOF equivalent) |
| `FRAME` | Nested frame | `KvpFrame*` | (no QOF equivalent) |
| `GDATE` | Date value | `GDate` | (no QOF equivalent) |

Sources: [libgnucash/engine/kvp-value.hpp:55-67]()

### Hierarchical Structure

`KvpFrame`s support hierarchical organization of data through nested frames and path-based access. A `Path` is defined as a `std::vector<std::string>` [libgnucash/engine/kvp-frame.hpp:94](). Methods like `get_child_frame_or_nullptr()` and `get_child_frame_or_create()` allow navigation and creation of nested frames using these paths [libgnucash/engine/kvp-frame.cpp:65-97]().

```mermaid
graph TD
    rootFrame["Root KvpFrame"]
    
    onlineFrame["online<br>KvpFrame"]
    onlineId["online_id: STRING"]
    bankId["bank-id: STRING"]
    bankCode["bank-code: STRING"]
    transRetrieval["trans-retrieval: TIME64"]
    
    taxFrame["tax<br>KvpFrame"]
    taxRelated["tax-related: INT64"]
    taxCode["tax-code: STRING"]
    
    reconcileFrame["reconcile-info<br>KvpFrame"]
    lastDate["last-date: TIME64"]
    
    rootFrame --> onlineFrame
    rootFrame --> taxFrame
    rootFrame --> reconcileFrame
    
    onlineFrame --> onlineId
    onlineFrame --> bankId
    onlineFrame --> bankCode
    onlineFrame --> transRetrieval
    
    taxFrame --> taxRelated
    taxFrame --> taxCode
    
    reconcileFrame --> lastDate
    
    style rootFrame fill:#f9f9f9
    style onlineFrame fill:#f9f9f9
    style taxFrame fill:#f9f9f9
    style reconcileFrame fill:#f9f9f9
```
Sources: [libgnucash/engine/Account.cpp:63-80](), [libgnucash/engine/kvp-frame.cpp:65-155]()

## KVP in GnuCash Objects

The KVP framework is integrated into GnuCash's core objects through the `QofInstance` base class. `QofInstance` contains a `KvpFrame* kvp_data` member [libgnucash/engine/qofinstance-p.h:36-37]() which can be accessed via `qof_instance_get_slots()` [libgnucash/engine/qofinstance-p.h:74]().

```mermaid
classDiagram
    class QofInstance {
        +KvpFrame* kvp_data
        +qof_instance_get_slots() KvpFrame*
        +qof_instance_set_slots(KvpFrame*)
        +qof_instance_set_kvp(QofInstance*, GValue*, unsigned, ...)
        +qof_instance_get_kvp(QofInstance*, GValue*, unsigned, ...)
    }
    
    class Account {
        +xaccAccountGetNotes() string
        +xaccAccountSetNotes(string)
        +xaccAccountGetColor() string
        +xaccAccountSetColor(string)
        +gnc_account_get_kvp_int(Account*, const char*) int
        +gnc_account_set_kvp_int(Account*, const char*, int)
        +...
    }
    
    class Transaction {
        +xaccTransactionGetNotes() string
        +xaccTransactionSetNotes(string)
        +xaccTransactionIsClosing() bool
        +xaccTransactionSetIsClosing(bool)
        +...
    }
    
    class QofBook {
        +qof_book_get_option(QofBook*, const char*, GValue*)
        +qof_book_set_option(QofBook*, const char*, const GValue*)
        +qof_book_get_counter(QofBook*, const char*) int64
        +qof_book_set_counter_format(QofBook*, const char*, const char*)
        +...
    }
    
    QofInstance <|-- Account
    QofInstance <|-- Transaction
    QofInstance <|-- QofBook
```
Sources: [libgnucash/engine/qofinstance.cpp:72-110](), [libgnucash/engine/qofinstance-p.h:49-50](), [libgnucash/engine/Account.cpp:98-132](), [libgnucash/engine/Account.h:29-38]()

## Common KVP Paths

GnuCash uses standard KVP paths for various purposes across different object types. The `kvp-frame.hpp` header recommends defining global `const char[]` for key or path strings to catch typos at compile time [libgnucash/engine/kvp-frame.hpp:71-73]().

### Account KVP Keys

Many account properties are stored in KVP, as indicated by `PROP_COLOR`, `PROP_NOTES`, `PROP_TAX_RELATED`, `PROP_TAX_CODE`, `PROP_TAX_SOURCE`, `PROP_TAX_COPY_NUMBER`, `PROP_HIDDEN`, `PROP_PLACEHOLDER`, `PROP_FILTER`, `PROP_SORT_ORDER`, `PROP_LOT_NEXT_ID`, `PROP_ONLINE_ACCOUNT`, `PROP_IMP_APPEND_TEXT`, `PROP_IS_OPENING_BALANCE`, `PROP_OFX_INCOME_ACCOUNT`, `PROP_AB_ACCOUNT_ID`, `PROP_AB_ACCOUNT_UID`, `PROP_AB_BANK_CODE`, `PROP_AB_TRANS_RETRIEVAL` in `Account.cpp` [libgnucash/engine/Account.cpp:98-132]().

| Path/Key | Type | Description |
|----------|------|-------------|
| `"notes"` | `STRING` | Account notes |
| `"color"` | `STRING` | Account color |
| `"tax-related"` | `INT64` | Tax relevance flag |
| `"hidden"` | `INT64` | Hidden account flag |
| `"placeholder"` | `INT64` | Placeholder account flag |
| `"ofx/associated-income-account"` | `STRING` | Associated income account for OFX imports [libgnucash/engine/Account.cpp:64]() |
| `"reconcile-info"` | `FRAME` | Reconciliation information [libgnucash/engine/Account.cpp:65]() |
| `"online_id"` | `STRING` | Online banking ID [libgnucash/engine/Account.cpp:69]() |
| `"hbci/account-id"` | `STRING` | HBCI (German banking) account ID [libgnucash/engine/Account.cpp:72]() |
| `"hbci/bank-code"` | `STRING` | HBCI bank code [libgnucash/engine/Account.cpp:74]() |
| `"import-map-bayes"` | `FRAME` | Import mapping data using Bayesian matching [gnucash/gnome/dialog-imap-editor.c:43]() |
| `"import-map"` | `FRAME` | General import mapping data [gnucash/gnome/dialog-imap-editor.c:44]() |
| `"import-append-text"` | `STRING` | Text to append during import [libgnucash/engine/Account.cpp:70]() |
| `"balance-limit"` | `FRAME` | Frame for balance limits [libgnucash/engine/Account.cpp:77]() |
| `"balance-limit/higher-value"` | `NUMERIC` | Higher balance limit value [libgnucash/engine/Account.cpp:78]() |
| `"balance-limit/lower-value"` | `NUMERIC` | Lower balance limit value [libgnucash/engine/Account.cpp:79]() |
| `"balance-limit/inlude-sub-accts"` | `INT64` | Include sub-accounts in balance limit [libgnucash/engine/Account.cpp:80]() |

Sources: [libgnucash/engine/Account.cpp:63-81](), [libgnucash/engine/Account.cpp:98-132](), [gnucash/gnome/dialog-imap-editor.c:43-44]()

### Transaction KVP Keys

(Information about Transaction KVP keys is not directly available in the provided files. This section would typically be informed by `Transaction.cpp` and `Transaction.h` if they contained KVP-related definitions similar to `Account.cpp`.)

### Book KVP Keys

(Information about Book KVP keys is not directly available in the provided files. This section would typically be informed by `qofbook.cpp` and `qofbook.h` if they contained KVP-related definitions.)

## KVP API Usage

### Getting and Setting KVP Values

The `KvpFrame` class provides methods for direct manipulation of key-value pairs. `KvpValue` objects are typically allocated on the heap using `new`.

```cpp
// Get the KvpFrame from a QofInstance
KvpFrame* frame = qof_instance_get_slots(QOF_INSTANCE(object));

// Set a simple value (key "color" with string "ff0000")
// The KvpFrame takes ownership of the new KvpValue.
frame->set("color", new KvpValue("ff0000")); [libgnucash/engine/kvp-frame.cpp:101-117]()

// Get a simple value
KvpValue* color_value = frame->get_slot({"color"}); [libgnucash/engine/kvp-frame.cpp:144-155]()
const char* color = color_value ? color_value->get<const char*>() : NULL; [libgnucash/engine/kvp-value.hpp:155-159]()

// Set a nested value using a path ({"online", "bank-id"} with string "12345")
// Intermediate frames will be created if they don't exist.
frame->set_path({"online", "bank-id"}, new KvpValue("12345")); [libgnucash/engine/kvp-frame.cpp:133-141]()

// Get a nested value
KvpValue* bank_id_value = frame->get_slot({"online", "bank-id"}); [libgnucash/engine/kvp-frame.cpp:144-155]()
```
Sources: [libgnucash/engine/kvp-frame.cpp:101-155](), [libgnucash/engine/kvp-value.hpp:155-159]()

### QofInstance Helper Methods

The `QofInstance` class provides convenience functions to interact with its internal `KvpFrame` using `GValue`s, abstracting away direct `KvpFrame` and `KvpValue` manipulation. These functions handle the conversion between `GValue` and `KvpValue` types.

```cpp
// Retrieves the contents of a KVP slot into a provided GValue.
// The GValue will be set to the correct type.
void qof_instance_get_kvp (QofInstance *, GValue * value, unsigned count, ...); [libgnucash/engine/qofinstance-p.h:133-138]()

// Sets a KVP slot to a value from a GValue.
// Intermediate container frames will be created if necessary.
void qof_instance_set_kvp (QofInstance *, GValue const * value, unsigned count, ...); [libgnucash/engine/qofinstance-p.h:125-131]()
```
These methods are declared in `qofinstance-p.h` [libgnucash/engine/qofinstance-p.h:125-138]() and implemented in `qofinstance.cpp`.

## Implementation Details

The KVP Framework is implemented in C++ with careful attention to memory management and optimization.

1.  **Key Storage**: Keys (`const char*`) are managed by a global string cache (`qof_string_cache_insert`, `qof_string_cache_remove`) to reduce memory usage and enable efficient string comparisons [libgnucash/engine/kvp-frame.cpp:47-60]().
2.  **Value Ownership**: `KvpValue` objects take ownership of dynamically allocated data (e.g., `const char*`, `KvpFrame*`, `GncGUID*`, `GList*`) passed to their constructors and manage their deletion in the destructor [libgnucash/engine/kvp-value.hpp:82-92](). When a `KvpValue` is set in a `KvpFrame`, the frame takes ownership of the `KvpValue` [libgnucash/engine/kvp-frame.hpp:136-141]().
3.  **Data Storage**: `KvpFrameImpl` uses a `std::map<const char *, KvpValue*, cstring_comparer>` for efficient key-value lookups, where `cstring_comparer` provides `strcmp`-based ordering for `const char*` keys [libgnucash/engine/kvp-frame.hpp:121-122]().
4.  **Path-based Access**: Methods like `set_path()` and `get_slot()` handle traversing and creating nested frames based on a `Path` (a `std::vector<std::string>`) [libgnucash/engine/kvp-frame.cpp:121-155]().

```mermaid
graph TD
    KVP[("KVP Operations")]
    
    StringCache["String Cache<br>(qof_string_cache_insert/remove)"]
    KvpValueImpl["KvpValueImpl<br>(boost::variant, type-safe storage)"]
    KvpFrameImpl["KvpFrameImpl<br>(std::map<const char*, KvpValue*>)"]
    PathResolution["Path-based Access<br>(get_child_frame_or_create, get_slot)"]
    
    KVP --> StringCache
    KVP --> KvpValueImpl
    KVP --> KvpFrameImpl
    KvpFrameImpl --> PathResolution
    
    GValueConversion["GValue <-> KvpValue Conversion<br>(gvalue_from_kvp_value, kvp_value_from_gvalue)"]
    KvpValueImpl --> GValueConversion
    
    QofInstanceAPI["QofInstance KVP API<br>(qof_instance_get_kvp, qof_instance_set_kvp)"]
    QofInstanceAPI --> GValueConversion
    QofInstanceAPI --> KvpFrameImpl
```
Sources: [libgnucash/engine/kvp-frame.cpp:45-60](), [libgnucash/engine/kvp-value.hpp:51-144](), [libgnucash/engine/kvp-frame.hpp:121-122](), [libgnucash/engine/kvp-frame.cpp:121-155](), [libgnucash/engine/qofinstance-p.h:125-138]()

## Special Use Cases

### Import Mapping

The KVP Framework is used extensively for import mapping, associating external data with GnuCash accounts. The `dialog-imap-editor.c` file defines KVP frame names for different import map types: `IMAP_FRAME_BAYES` ("import-map-bayes"), `IMAP_FRAME` ("import-map"), and `IMAP_FRAME_CSV` ("csv-account-map") [gnucash/gnome/dialog-imap-editor.c:43-46]().

```mermaid
graph TD
    ImportMap["Import Mapping System"]
    BayesMap["Bayesian Mapping<br>(import-map-bayes)"]
    NonBayesMap["Direct Mapping<br>(import-map)"]
    OnlineMap["Online Banking<br>(online_id)"]
    
    ImportMap --> BayesMap
    ImportMap --> NonBayesMap
    ImportMap --> OnlineMap
    
    BayesMap --> Desc["Description Matching"]
    BayesMap --> Memo["Memo Matching"]
    
    NonBayesMap --> CSV["CSV Account Mapping"]
    
    OnlineMap --> Direct["Direct ID Matching"]
```
Sources: [gnucash/gnome/dialog-imap-editor.c:43-46](), [libgnucash/engine/test/gtest-import-map.cpp:96-97]()

### Bayesian Classification for Import

The KVP system supports Bayesian classification for transaction imports. The `gnc_account_imap_add_account()` function adds import map entries to an account's KVP frame [libgnucash/engine/test/gtest-import-map.cpp:136-139](). The `gnc_account_imap_find_account()` function retrieves the mapped account based on description and memo [libgnucash/engine/test/gtest-import-map.cpp:124-127]().

1.  Transaction descriptions and memos are parsed.
2.  Words are mapped to accounts based on probability.
3.  These mappings are stored in KVP frames (e.g., under `IMAP_FRAME_BAYES`).
4.  When a new transaction is imported, the system suggests the most likely account.
5.  Functions like `delete_info_bayes()` and `delete_info_nbayes()` manage the removal of these KVP-stored import map entries [gnucash/gnome/dialog-imap-editor.c:132-152]().

Sources: [gnucash/gnome/dialog-imap-editor.c:132-152](), [libgnucash/engine/test/gtest-import-map.cpp:124-139]()

## Best Practices

The `kvp-frame.hpp` header outlines several policy guidelines for using the KVP framework [libgnucash/engine/kvp-frame.hpp:65-80]():

1.  **Document every KVP slot**: All KVP entries should be documented in `src/engine/kvp_doc.txt` and presented in `@ref kvpvalues`.
2.  **Register features**: If KVP usage affects book meaning or business computations, register a feature in `@ref UtilFeature` to ensure older GnuCash versions refuse to load the database.
3.  **Key Naming Conventions**: Key strings should be all lowercase, use hyphens (`-`) to separate words, and slashes (`/`) to separate frames. Prefer descriptive names and define global `const char[]` for keys/paths to catch typos.
4.  **Hierarchical Structure**: Make good use of frames to group related slots.
5.  **API Usage**: Avoid direct KVP API usage outside `libqof`. Prefer `QofInstance` or `QofBook` functions, or create new abstraction classes in `libqof`.
6.  **Avoid Key Reuse**: Do not reuse key names in different contexts (e.g., Transactions and Splits) unless the slot serves the same purpose in both.

Sources: [libgnucash/engine/kvp-frame.hpp:65-80]()

## Conclusion

The KVP Framework is a core extensibility mechanism in GnuCash, providing a flexible way to associate metadata with financial objects. It is used throughout the codebase for storing options, settings, metadata, and supporting features like import mapping and online banking integration.

---

# Page: Business Objects and Commodities

# Business Objects and Commodities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/dialog-commodity.cpp](gnucash/gnome-utils/dialog-commodity.cpp)
- [gnucash/gnome-utils/gnc-tree-view-commodity.h](gnucash/gnome-utils/gnc-tree-view-commodity.h)
- [gnucash/gtkbuilder/dialog-commodities.glade](gnucash/gtkbuilder/dialog-commodities.glade)
- [gnucash/register/ledger-core/gncEntryLedger.c](gnucash/register/ledger-core/gncEntryLedger.c)
- [libgnucash/backend/sql/gnc-recurrence-sql.cpp](libgnucash/backend/sql/gnc-recurrence-sql.cpp)
- [libgnucash/engine/Recurrence.h](libgnucash/engine/Recurrence.h)
- [libgnucash/engine/gnc-budget.cpp](libgnucash/engine/gnc-budget.cpp)
- [libgnucash/engine/gnc-budget.h](libgnucash/engine/gnc-budget.h)
- [libgnucash/engine/gnc-commodity.cpp](libgnucash/engine/gnc-commodity.cpp)
- [libgnucash/engine/gnc-commodity.h](libgnucash/engine/gnc-commodity.h)
- [libgnucash/engine/gnc-commodity.hpp](libgnucash/engine/gnc-commodity.hpp)
- [libgnucash/engine/gnc-euro.cpp](libgnucash/engine/gnc-euro.cpp)
- [libgnucash/engine/gnc-pricedb-p.h](libgnucash/engine/gnc-pricedb-p.h)
- [libgnucash/engine/gnc-pricedb.cpp](libgnucash/engine/gnc-pricedb.cpp)
- [libgnucash/engine/gnc-pricedb.h](libgnucash/engine/gnc-pricedb.h)
- [libgnucash/engine/gncAddress.h](libgnucash/engine/gncAddress.h)
- [libgnucash/engine/gncBillTerm.c](libgnucash/engine/gncBillTerm.c)
- [libgnucash/engine/gncBillTerm.h](libgnucash/engine/gncBillTerm.h)
- [libgnucash/engine/gncCustomer.c](libgnucash/engine/gncCustomer.c)
- [libgnucash/engine/gncEmployee.c](libgnucash/engine/gncEmployee.c)
- [libgnucash/engine/gncEntry.c](libgnucash/engine/gncEntry.c)
- [libgnucash/engine/gncEntry.h](libgnucash/engine/gncEntry.h)
- [libgnucash/engine/gncInvoice.c](libgnucash/engine/gncInvoice.c)
- [libgnucash/engine/gncInvoice.h](libgnucash/engine/gncInvoice.h)
- [libgnucash/engine/gncJob.c](libgnucash/engine/gncJob.c)
- [libgnucash/engine/gncTaxTable.c](libgnucash/engine/gncTaxTable.c)
- [libgnucash/engine/gncTaxTable.h](libgnucash/engine/gncTaxTable.h)
- [libgnucash/engine/gncVendor.c](libgnucash/engine/gncVendor.c)
- [libgnucash/engine/iso-4217-currencies.xml](libgnucash/engine/iso-4217-currencies.xml)
- [libgnucash/engine/test/test-commodities.cpp](libgnucash/engine/test/test-commodities.cpp)
- [libgnucash/engine/test/utest-Budget.c](libgnucash/engine/test/utest-Budget.c)
- [libgnucash/engine/test/utest-Entry.c](libgnucash/engine/test/utest-Entry.c)
- [libgnucash/engine/test/utest-gnc-pricedb.c](libgnucash/engine/test/utest-gnc-pricedb.c)

</details>



This page documents the core business objects within GnuCash, including `Invoice`, `Customer`, `Vendor`, `Employee`, `Job`, `Order`, `TaxTable`, and `BillTerm`. It also covers the commodity and currency system, the price database, and the integration of ISO 4217 currency data. These components are fundamental for managing small business finances within GnuCash.

## Business Objects

GnuCash implements several key business objects to support small business accounting features. These objects are built upon the QOF (Quality of Financials) framework, which provides a common infrastructure for persistent data storage and object management.

### Invoice

The `GncInvoice` object represents an invoice or a bill. It encapsulates details such as the invoice ID, associated customer/vendor/employee, a list of `GncEntry` items, dates (opened, posted), billing terms, and the currency. Invoices can be of various types, including customer invoices, vendor bills, employee vouchers, and corresponding credit notes.

The `_gncInvoice` structure [libgnucash/engine/gncInvoice.c:49-75]() defines the internal representation of an invoice. Key fields include:
*   `id`: A unique identifier for the invoice.
*   `notes`: Additional notes for the invoice.
*   `active`: Boolean indicating if the invoice is active.
*   `billing_id`: An identifier for billing purposes.
*   `terms`: A pointer to a `GncBillTerm` object, defining payment terms.
*   `entries`: A `GList` of `GncEntry` objects, representing the line items of the invoice.
*   `prices`: A `GList` of `GNCPrice` objects, storing prices associated with the invoice.
*   `owner`: A `GncOwner` structure identifying the entity (customer, vendor, employee) associated with the invoice.
*   `billto`: A `GncOwner` structure identifying the entity being billed.
*   `job`: A pointer to a `GncJob` object, if the invoice is related to a specific job.
*   `date_opened`, `date_posted`: Timestamps for when the invoice was opened and posted.
*   `to_charge_amount`: The total amount to be charged.
*   `currency`: The `gnc_commodity` representing the currency of the invoice.
*   `posted_acc`, `posted_txn`, `posted_lot`: References to the `Account`, `Transaction`, and `GNCLot` created when the invoice is posted.

The `GncInvoice` object uses GObject's property system for accessing and setting its attributes [libgnucash/engine/gncInvoice.c:154-197](). The `gncInvoiceCreate` function [libgnucash/engine/gncInvoice.h:90]() is used to create new invoice instances, and `gncInvoiceCopy` [libgnucash/engine/gncInvoice.h:99-101]() provides deep copying functionality.

Invoice types are defined by the `GncInvoiceType` enum [libgnucash/engine/gncInvoice.h:59-72](), which distinguishes between customer invoices, vendor invoices (bills), employee invoices (vouchers), and their respective credit notes.

#### Invoice Data Flow
```mermaid
graph TD
    subgraph "User Interface"
        UI["Invoice Dialog (dialog-invoice.c)"]
    end

    subgraph "Business Engine"
        A[gncInvoiceCreate] --> B{GncInvoice Object}
        B -- "Add/Remove Entries" --> C[gncInvoiceAddEntry / gncInvoiceRemoveEntry]
        C -- "GncEntry Objects" --> D[GncEntry]
        B -- "Set Properties" --> E[gncInvoiceSetID, gncInvoiceSetOwner, etc.]
        B -- "Get Properties" --> F[gncInvoiceGetID, gncInvoiceGetOwner, etc.]
        B -- "Posting" --> G[gncInvoicePost]
        G -- "Creates" --> H[Transaction, Splits, Lot]
        H -- "Updates" --> I[Account Balances]
    end

    subgraph "QOF Framework"
        J[QofBook]
        K[QofInstance]
    end

    UI --> A
    A --> K
    B --> J
    D --> K
    G --> J
    H --> J
```
**Diagram 1: GncInvoice Object Data Flow**

Sources:
*   [libgnucash/engine/gncInvoice.c:49-75]()
*   [libgnucash/engine/gncInvoice.c:154-197]()
*   [libgnucash/engine/gncInvoice.h:59-72]()
*   [libgnucash/engine/gncInvoice.h:90]()
*   [libgnucash/engine/gncInvoice.h:99-101]()

### Entry

The `GncEntry` object represents a single line item within an invoice or bill. It contains details such as the date, description, action, quantity, and pricing information. It also includes specific fields for customer invoice data (e.g., `i_account`, `i_price`, `i_taxable`, `i_tax_table`) and vendor bill data (e.g., `b_account`, `b_price`, `b_taxable`, `b_tax_table`).

The `_gncEntry` structure [libgnucash/engine/gncEntry.c:43-100]() defines these fields. `GncEntry` objects are managed by `GncInvoice` and `GncOrder` objects. The `gncEntryDiscountHowToString` and `gncEntryPaymentTypeToString` functions [libgnucash/engine/gncEntry.c:112-170]() handle conversions between enum values and string representations for discount methods and payment types.

Sources:
*   [libgnucash/engine/gncEntry.c:43-100]()
*   [libgnucash/engine/gncEntry.c:112-170]()

### Customer, Vendor, Employee, Job, Order

These objects represent entities and concepts central to business operations:

*   **`GncCustomer`**: Represents a customer. Defined in `libgnucash/engine/gncCustomer.c`.
*   **`GncVendor`**: Represents a vendor. Defined in `libgnucash/engine/gncVendor.c`.
*   **`GncEmployee`**: Represents an employee. Defined in `libgnucash/engine/gncEmployee.c`.
*   **`GncJob`**: Represents a job or project. Defined in `libgnucash/engine/gncJob.c`.
*   **`GncOrder`**: Represents a sales order or purchase order. Defined in `libgnucash/engine/gncOrder.c`.

These objects typically inherit from `QofInstance` and contain fields relevant to their specific domain, such as names, addresses (`GncAddress`), contact information, and links to other business objects.

Sources:
*   `libgnucash/engine/gncCustomer.c`
*   `libgnucash/engine/gncVendor.c`
*   `libgnucash/engine/gncEmployee.c`
*   `libgnucash/engine/gncJob.c`
*   `libgnucash/engine/gncOrder.c`
*   `libgnucash/engine/gncAddress.h`

### TaxTable

The `GncTaxTable` object manages tax rates and rules. It consists of a name, a list of `GncTaxTableEntry` objects, and a modification timestamp. Each `GncTaxTableEntry` specifies a tax account, the type of amount (value or percentage), and the amount itself.

The `_gncTaxTable` structure [libgnucash/engine/gncTaxTable.c:38-51]() defines the tax table, while `_gncTaxTableEntry` [libgnucash/engine/gncTaxTable.c:58-64]() defines individual tax entries. The `gncAmountTypeToString` and `gncTaxIncludedTypeToString` functions [libgnucash/engine/gncTaxTable.c:78-104]() handle string conversions for amount and tax inclusion types.

`GncTaxTable` objects also implement a reference counting and immutability mechanism, similar to `GncBillTerm`, to manage changes and historical versions. This is indicated by `refcount`, `parent`, `child`, and `children` fields [libgnucash/engine/gncTaxTable.c:45-51]().

Sources:
*   [libgnucash/engine/gncTaxTable.c:38-51]()
*   [libgnucash/engine/gncTaxTable.c:58-64]()
*   [libgnucash/engine/gncTaxTable.c:78-104]()

### BillTerm

The `GncBillTerm` object defines payment terms for invoices and bills, such as due dates, discount percentages, and payment methods. It includes fields for the name, description, due days, discount days, discount percentage, and whether the discount is applied before or after tax.

The `_gncBillTerm` structure [libgnucash/engine/gncBillTerm.h:40-52]() defines these properties. Like `GncTaxTable`, `GncBillTerm` objects also have a reference counting and immutability system to manage versions and prevent unintended modifications [libgnucash/engine/gncBillTerm.h:47-52]().

Sources:
*   `libgnucash/engine/gncBillTerm.c`
*   [libgnucash/engine/gncBillTerm.h:40-52]()
*   [libgnucash/engine/gncBillTerm.h:47-52]()

## Commodities and Currencies

GnuCash uses a robust commodity system to handle various types of assets, including currencies, stocks, mutual funds, and other tradable items.

### GncCommodity

The `gnc_commodity` object represents any tradable item, including currencies. It stores information such as its namespace (e.g., "ISO4217", "NASDAQ"), full name, mnemonic (symbol), CUSIP/exchange code, and fraction (smallest transactional unit).

The `gnc_commodity_s` structure [libgnucash/engine/gnc-commodity.cpp:70-72]() and its private data `gnc_commodityPrivate` [libgnucash/engine/gnc-commodity.cpp:75-97]() define the commodity's attributes:
*   `name_space`: The commodity's namespace.
*   `fullname`: The full name of the commodity.
*   `mnemonic`: The short symbol or ticker.
*   `printname`: A display name.
*   `cusip`: CUSIP or other identifying code.
*   `fraction`: The smallest transactional unit (e.g., 100 for cents in a dollar).
*   `unique_name`: A constructed unique name.
*   `user_symbol`: A user-defined symbol.
*   `quote_flag`, `quote_source`, `quote_tz`: Related to price quotes.
*   `usage_count`: Number of accounts using this commodity (not persisted).
*   `default_symbol`: The default display symbol, often from ISO 4217 data.

Commodities are organized into namespaces, with "ISO4217" being a prominent one for currencies. The `gnc_commodity_namespace_s` structure [libgnucash/engine/gnc-commodity.cpp:111-118]() manages these namespaces, holding a hash table and list of commodities within each.

The `gnc_commodity_new` function [libgnucash/engine/test/test-commodities.cpp:80]() is used to create new commodity instances. The `gnc_commodity_equiv` function [libgnucash/engine/test/test-commodities.cpp:175]() checks for equivalence between two commodities.

Sources:
*   [libgnucash/engine/gnc-commodity.cpp:70-72]()
*   [libgnucash/engine/gnc-commodity.cpp:75-97]()
*   [libgnucash/engine/gnc-commodity.cpp:111-118]()
*   [libgnucash/engine/test/test-commodities.cpp:80]()
*   [libgnucash/engine/test/test-commodities.cpp:175]()

### ISO 4217 Currency Data

GnuCash maintains a comprehensive list of ISO 4217 currencies. This data is initially loaded from an XML file, `iso-4217-currencies.xml`, which is then used to generate C code (`iso-4217-currencies.c`) for runtime use.

The `iso-4217-currencies.xml` file [libgnucash/engine/iso-4217-currencies.xml:1-36]() contains entries for each currency, specifying:
*   `isocode`: The 3-letter ISO 4217 code (e.g., "USD", "EUR").
*   `fullname`: The full name of the currency (e.g., "US Dollar", "Euro").
*   `unitname`: The name of the main unit (e.g., "dollar", "euro").
*   `partname`: The name of the subunit (e.g., "cent", "centime").
*   `namespace`: Always "ISO4217" for these entries.
*   `exchange-code`: A numeric code.
*   `parts-per-unit`: The number of subunits per main unit (e.g., 100).
*   `smallest-fraction`: The smallest transactional fraction.
*   `local-symbol`: The local currency symbol (e.g., "$", "€").

This data is crucial for correctly displaying and handling currencies within GnuCash, including their fractional precision and symbols. The `gnc_new_iso_codes` map [libgnucash/engine/gnc-commodity.cpp:131-145]() handles historical ISO code changes (e.g., RUR to RUB).

Sources:
*   [libgnucash/engine/iso-4217-currencies.xml:1-36]()
*   [libgnucash/engine/gnc-commodity.cpp:131-145]()

### Price Database

The price database (`GNCPriceDB`) stores historical price quotes for commodities. This is essential for tracking the value of investments and for currency conversions.

#### GNCPrice
A `GNCPrice` object represents a single price quote for a commodity. It includes:
*   `commodity`: The `gnc_commodity` being priced.
*   `currency`: The `gnc_commodity` in which the price is denominated.
*   `value`: The numeric value of the price, stored as a `gnc_numeric`.
*   `time`: The timestamp when the price was valid.
*   `source`: A string indicating the source of the quote (e.g., "Finance::Quote", "user:price-editor").
*   `type`: The type of quote (e.g., bid, ask, last, transaction).

The `GNCPrice` structure is defined in `libgnucash/engine/gnc-pricedb-p.h`. The `gnc_price_init` function [libgnucash/engine/gnc-pricedb.cpp:89-95]() initializes a new price object. The `source_names` array [libgnucash/engine/gnc-pricedb.cpp:105-120]() maps `PriceSource` enum values to their string representations, which are used for persistence.

#### GNCPriceDB
The `GNCPriceDB` is a container for `GNCPrice` objects. Each `QofBook` has its own `GNCPriceDB`. It provides functions for adding, removing, and looking up prices. The `gnc_pricedb_get_db` function [libgnucash/engine/gnc-pricedb.h:89]() retrieves the price database for a given book.

The `gnc_pricedb.cpp` file implements the core logic for managing prices, including `add_price` and `remove_price` [libgnucash/engine/gnc-pricedb.cpp:40-41](), and `lookup_nearest_in_time` [libgnucash/engine/gnc-pricedb.cpp:42-44]() for retrieving prices closest to a specific time.

The `utest-gnc-pricedb.c` file [libgnucash/engine/test/utest-gnc-pricedb.c:1-82]() contains unit tests for the price database, demonstrating how commodities and prices are created and managed.

#### Price Database Structure
```mermaid
classDiagram
    direction LR
    class QofBook {
        +GNCPriceDB* price_db
    }
    class GNCPriceDB {
        +add_price(GNCPrice*)
        +remove_price(GNCPrice*)
        +lookup_nearest_in_time(...)
    }
    class GNCPrice {
        +gnc_commodity* commodity
        +gnc_commodity* currency
        +gnc_numeric value
        +time64 time
        +PriceSource source
        +string type
    }
    class gnc_commodity {
        +string name_space
        +string fullname
        +string mnemonic
        +int fraction
    }

    QofBook "1" -- "1" GNCPriceDB : contains
    GNCPriceDB "1" -- "*" GNCPrice : manages
    GNCPrice "1" -- "1" gnc_commodity : prices
    GNCPrice "1" -- "1" gnc_commodity : in_currency
```
**Diagram 2: Price Database Object Model**

Sources:
*   `libgnucash/engine/gnc-pricedb-p.h`
*   [libgnucash/engine/gnc-pricedb.cpp:89-95]()
*   [libgnucash/engine/gnc-pricedb.cpp:105-120]()
*   [libgnucash/engine/gnc-pricedb.h:89]()
*   [libgnucash/engine/gnc-pricedb.cpp:40-41]()
*   [libgnucash/engine/gnc-pricedb.cpp:42-44]()
*   [libgnucash/engine/test/utest-gnc-pricedb.c:1-82]()

---

# Page: User Interface Architecture

# User Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/dialog-options.cpp](gnucash/gnome-utils/dialog-options.cpp)
- [gnucash/gnome-utils/dialog-options.hpp](gnucash/gnome-utils/dialog-options.hpp)
- [gnucash/gnome-utils/gnc-embedded-window.c](gnucash/gnome-utils/gnc-embedded-window.c)
- [gnucash/gnome-utils/gnc-embedded-window.h](gnucash/gnome-utils/gnc-embedded-window.h)
- [gnucash/gnome-utils/gnc-main-window.cpp](gnucash/gnome-utils/gnc-main-window.cpp)
- [gnucash/gnome-utils/gnc-main-window.h](gnucash/gnome-utils/gnc-main-window.h)
- [gnucash/gnome-utils/gnc-option-gtk-ui.cpp](gnucash/gnome-utils/gnc-option-gtk-ui.cpp)
- [gnucash/gnome-utils/gnc-option-gtk-ui.hpp](gnucash/gnome-utils/gnc-option-gtk-ui.hpp)
- [gnucash/gnome-utils/gnc-plugin-page.c](gnucash/gnome-utils/gnc-plugin-page.c)
- [gnucash/gnome-utils/gnc-plugin-page.h](gnucash/gnome-utils/gnc-plugin-page.h)
- [gnucash/gnome-utils/gnc-plugin.c](gnucash/gnome-utils/gnc-plugin.c)
- [gnucash/gnome-utils/gnc-plugin.h](gnucash/gnome-utils/gnc-plugin.h)
- [gnucash/gnome-utils/gnc-splash.c](gnucash/gnome-utils/gnc-splash.c)
- [gnucash/gnome-utils/gnc-splash.h](gnucash/gnome-utils/gnc-splash.h)
- [gnucash/gnome-utils/gnc-window.c](gnucash/gnome-utils/gnc-window.c)
- [gnucash/gnome-utils/gnc-window.h](gnucash/gnome-utils/gnc-window.h)
- [gnucash/gnome/business-gnome-utils.c](gnucash/gnome/business-gnome-utils.c)
- [gnucash/gnome/business-gnome-utils.h](gnucash/gnome/business-gnome-utils.h)
- [gnucash/gnome/business-options-gnome.cpp](gnucash/gnome/business-options-gnome.cpp)
- [gnucash/gnome/gnc-plugin-business.h](gnucash/gnome/gnc-plugin-business.h)
- [gnucash/gnome/gnc-plugin-page-report.cpp](gnucash/gnome/gnc-plugin-page-report.cpp)
- [gnucash/gtkbuilder/business-options-gnome.glade](gnucash/gtkbuilder/business-options-gnome.glade)
- [gnucash/register/register-gnome/gnucash-header.c](gnucash/register/register-gnome/gnucash-header.c)
- [gnucash/register/register-gnome/gnucash-item-edit.c](gnucash/register/register-gnome/gnucash-item-edit.c)
- [gnucash/register/register-gnome/gnucash-item-edit.h](gnucash/register/register-gnome/gnucash-item-edit.h)
- [gnucash/register/register-gnome/gnucash-register.c](gnucash/register/register-gnome/gnucash-register.c)
- [gnucash/register/register-gnome/gnucash-register.h](gnucash/register/register-gnome/gnucash-register.h)
- [gnucash/register/register-gnome/gnucash-sheet-private.c](gnucash/register/register-gnome/gnucash-sheet-private.c)
- [gnucash/register/register-gnome/gnucash-sheet.c](gnucash/register/register-gnome/gnucash-sheet.c)
- [gnucash/register/register-gnome/gnucash-sheet.h](gnucash/register/register-gnome/gnucash-sheet.h)
- [gnucash/register/register-gnome/gnucash-sheetP.h](gnucash/register/register-gnome/gnucash-sheetP.h)
- [gnucash/register/register-gnome/gnucash-style.c](gnucash/register/register-gnome/gnucash-style.c)
- [gnucash/register/register-gnome/gnucash-style.h](gnucash/register/register-gnome/gnucash-style.h)
- [util/gnc-vcs-info](util/gnc-vcs-info)

</details>



This document provides an overview of the UI architecture in GnuCash, explaining the main components that make up the user interface system, how they interact with each other, and how the plugin framework enables extensibility. For information about specific UI features like Reports, see [Special Features](#5).

## Overview of GnuCash UI Architecture

GnuCash's user interface is built around a modular, plugin-based architecture. The main window functions as a container for plugin pages displayed in a notebook (tabbed interface). These pages represent different types of functionality (account registers, reports, budgets, etc.).

```mermaid
graph TD
    MainWindow["GncMainWindow<br>(Main Application Window)"] --> Dock["Menu Dock<br>(Menus & Toolbar)"]
    MainWindow --> Notebook["Notebook<br>(Plugin Page Container)"]
    MainWindow --> Statusbar["Statusbar"]

    Dock --> MenuBar["Menubar<br>(Application Actions)"]
    Dock --> Toolbar["Toolbar<br>(Common Actions)"]

    Notebook --> Page1["Plugin Page 1<br>(e.g., Account Register)"]
    Notebook --> Page2["Plugin Page 2<br>(e.g., Report)"]
    Notebook --> Page3["Plugin Page 3<br>(e.g., Budget)"]

    Page1 --> Widget1["Content Widget<br>(e.g., GnucashRegister)"]
    Page2 --> Widget2["Content Widget<br>(e.g., GncHtml)"]
    Page3 --> Widget3["Content Widget<br>(e.g., GncBudgetView)"]
```

Sources: [gnucash/gnome-utils/gnc-main-window.cpp](), [gnucash/gnome-utils/gnc-plugin-page.c]()

## Main Window Framework

The main window (`GncMainWindow`) is the primary container for the application UI. It's derived from `GtkApplicationWindow` and implements:

1.  A notebook to manage multiple plugin pages as tabs
2.  Customizable menus and toolbars
3.  A statusbar for displaying messages
4.  State persistence (window size, open pages, etc.)

The main window manages a collection of plugin pages and provides methods for adding, removing, and navigating between them. For details, see [Main Window and Plugin System](#3.1).

```mermaid
classDiagram
    class GtkApplicationWindow {
        +GtkWindow parent
        +GApplication *application
    }

    class GncMainWindow {
        -GtkNotebook *notebook
        -GtkWidget *menubar
        -GtkWidget *toolbar
        -GtkWidget *statusbar
        -GList *active_windows
        -GList *installed_pages
        -GList *usage_order
        +gnc_main_window_new()
        +gnc_main_window_open_page(window, page)
        +gnc_main_window_close_page(page)
        +gnc_main_window_get_current_page(window)
    }

    GtkApplicationWindow <|-- GncMainWindow
```

Sources: [gnucash/gnome-utils/gnc-main-window.cpp:66-80](), [gnucash/gnome-utils/gnc-main-window.h:104-138]()

## Plugin System

The plugin system enables modular functionality through the `GncPlugin` class. Plugins can:

1.  Add actions to the UI (menu items, toolbar buttons)
2.  Create and manage plugin pages
3.  Extend the application's capabilities

GnuCash provides several built-in plugins, such as:

| Plugin | Purpose |
| :----- | :------ |
| GncPluginBasicCommands | Provides basic file and edit menu commands |
| GncPluginBusiness | Adds business functionality (invoices, bills, etc.) |
| GncPluginBudget | Adds budget management functionality |
| GncPluginAqBanking | Online banking capabilities |

For details, see [Main Window and Plugin System](#3.1).

```mermaid
graph TD
    Plugin["GncPlugin<br>(Base Class)"] --> BasicCommands["GncPluginBasicCommands"]
    Plugin --> Business["GncPluginBusiness"]
    Plugin --> Budget["GncPluginBudget"]
    Plugin --> AqBanking["GncPluginAqBanking"]

    BasicCommands --> FileActions["File Actions<br>(New, Open, Save)"]
    BasicCommands --> EditActions["Edit Actions<br>(Cut, Copy, Paste)"]

    Business --> InvoiceActions["Invoice Actions"]
    Business --> CustomerActions["Customer Actions"]
    Business --> VendorActions["Vendor Actions"]
```

Sources: [gnucash/gnome-utils/gnc-plugin.c](), [gnucash/gnome/business-gnome-utils.c](), [gnucash/gnome/gnc-plugin-business.h]()

## Plugin Pages

Plugin pages (`GncPluginPage`) represent the actual content displayed in the main window. Each page:

1.  Creates a widget to be displayed in the notebook
2.  Handles events related to the page (selection, activation)
3.  Manages its state persistence

Common plugin page types include:

| Page Type | Purpose |
| :-------- | :------ |
| GncPluginPageRegister | Displays transaction registers |
| GncPluginPageReport | Displays financial reports |
| GncPluginPageBudget | Displays and manages budgets |

For details, see [Main Window and Plugin System](#3.1).

```mermaid
classDiagram
    class GObject {
    }

    class GncPluginPage {
        +GtkWidget *window
        +GtkWidget *notebook_page
        +GtkWidget *summarybar
        +gnc_plugin_page_create_widget() GtkWidget*
        +gnc_plugin_page_destroy_widget() void
        +gnc_plugin_page_save_page(key_file, group_name) void
    }

    class GncPluginPageRegister {
        +create_widget()
        +destroy_widget()
    }

    class GncPluginPageReport {
        +gnc_plugin_page_report_create_widget() GtkWidget*
        +gnc_plugin_page_report_destroy_widget() void
    }

    class GncPluginPageBudget {
        +create_widget()
        +destroy_widget()
    }

    GObject <|-- GncPluginPage
    GncPluginPage <|-- GncPluginPageRegister
    GncPluginPage <|-- GncPluginPageReport
    GncPluginPage <|-- GncPluginPageBudget
```

Sources: [gnucash/gnome-utils/gnc-plugin-page.c:111-206](), [gnucash/gnome-utils/gnc-plugin-page.h:40-41](), [gnucash/gnome/gnc-plugin-page-report.cpp:141-148]()

## Register/Sheet Framework

The register/sheet framework is a specialized set of widgets for displaying and editing financial data in a grid format. The `GnucashSheet` widget, based on the Gnumeric Sheet widget, is central to this display. It handles rendering cells, managing cursor movement, and initiating cell editing. The `GncItemEdit` widget provides the in-place editing capabilities for individual cells. For details, see [Register Display](#3.2).

```mermaid
graph TD
    SplitReg["GNCSplitReg<br>(Split Register Container)"] --> Register["GnucashRegister<br>(Register Widget)"]

    Register --> Sheet["GnucashSheet<br>(Sheet Widget)"]
    Register --> Header["GncHeader<br>(Column Headers)"]

    Sheet --> ItemEdit["GncItemEdit<br>(Cell Editor)"]
    Sheet --> Table["Table<br>(Data Model)"]

    ItemEdit --> Entry["GtkEntry<br>(Text Editor)"]
    ItemEdit --> PopupToggle["Popup Toggle Button"]

    PopupToggle --> Popup["Popup Widget<br>(DatePicker, List, etc.)"]
```

Key components:

1.  **GNCSplitReg**: High-level container for register displays.
2.  **GnucashRegister**: Container that holds the `GnucashSheet` and `GncHeader`.
3.  **GnucashSheet**: Displays data in a grid layout, handling rendering and user interaction.
4.  **GncHeader**: Manages the display and resizing of column headers for the `GnucashSheet`.
5.  **GncItemEdit**: Provides the in-place cell editor, often containing a `GtkEntry` or specialized widgets for data input.
6.  **Table**: The underlying data model that `GnucashSheet` interacts with to retrieve and update cell data.

Sources: [gnucash/register/register-gnome/gnucash-sheet.c:21-29](), [gnucash/register/register-gnome/gnucash-sheet.h](), [gnucash/register/register-gnome/gnucash-item-edit.c:24-28](), [gnucash/register/register-gnome/gnucash-header.c:21-27]()

## Embedded Windows

GnuCash also supports embedded windows, which provide a container for plugin pages outside the main window. This is implemented by `GncEmbeddedWindow`, which shares many features with `GncMainWindow` but is derived from `GtkBox`. An embedded window can host a single `GncPluginPage` and provides its own menu, toolbar, and statusbar. For details, see [Main Window and Plugin System](#3.1).

```mermaid
graph TD
    subgraph "Embedded Window"
        EmbeddedWindow["GncEmbeddedWindow<br>(GtkBox)"] --> EMenuDock["Menu Dock"]
        EmbeddedWindow --> PluginPageContainer["Plugin Page Container"]
        EmbeddedWindow --> EStatusbar["Statusbar"]

        EMenuDock --> EMenubar["Menubar"]
        EMenuDock --> EToolbar["Toolbar"]
    end
```

Sources: [gnucash/gnome-utils/gnc-embedded-window.c:66-103](), [gnucash/gnome-utils/gnc-embedded-window.h]()

## Options and Preferences

GnuCash provides a robust system for managing application-wide and book-specific options and preferences. The `GncOptionDB` class manages these options, which can be configured through the `GncOptionsDialog`. This dialog dynamically generates UI widgets based on the option types defined in the `GncOptionDB`. For details, see [Options and Preferences](#3.3).

```mermaid
graph TD
    User["User"] --> GncOptionsDialog["GncOptionsDialog<br>(Preferences Dialog)"]
    GncOptionsDialog --> GncOptionDB["GncOptionDB<br>(Option Database)"]
    GncOptionsDialog --> GncOptionGtkUIItem["GncOptionGtkUIItem<br>(GTK UI Item for Option)"]
    GncOptionDB --> GSettings["GSettings<br>(Persistent Storage)"]

    GncOptionGtkUIItem --> GtkWidget["GtkWidget<br>(e.g., GtkCheckButton, GtkEntry)"]
    GncOptionsDialog -- "Calls gnc_option_changed_widget_cb()" --> GncOptionGtkUIItem
    GncOptionGtkUIItem -- "Updates option value" --> GncOptionDB
```

Sources: [gnucash/gnome-utils/dialog-options.cpp:32-34](), [gnucash/gnome-utils/dialog-options.hpp](), [gnucash/gnome-utils/gnc-option-gtk-ui.cpp:157-178]()

## User Interaction Flow

This sequence diagram shows how user actions flow through the UI components:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as GncMainWindow
    participant Plugin as GncPlugin
    participant PluginPage as GncPluginPage
    participant Register as GnucashRegister
    participant Sheet as GnucashSheet
    participant ItemEdit as GncItemEdit

    User->>MainWindow: Open application
    MainWindow->>Plugin: Initialize plugins (gnc_plugin_add_to_window)
    Plugin->>MainWindow: Add menu/toolbar items (gnc_main_window_merge_actions)

    User->>MainWindow: Select menu action
    MainWindow->>Plugin: Execute action
    Plugin->>PluginPage: Create page
    PluginPage->>MainWindow: Add to notebook (gnc_main_window_open_page)

    User->>MainWindow: Select page tab (gnc_main_window_switch_page)
    MainWindow->>PluginPage: Activate page (gnc_plugin_page_selected)

    User->>Sheet: Click cell
    Sheet->>ItemEdit: Start editing (gnucash_sheet_start_editing_at_cursor)
    User->>ItemEdit: Edit value
    ItemEdit->>Sheet: Update value
    Sheet->>Register: Notify change
    Register->>PluginPage: Update data model
```

Sources: [gnucash/gnome-utils/gnc-main-window.cpp:163-178](), [gnucash/gnome-utils/gnc-plugin.c:133-155](), [gnucash/gnome-utils/gnc-main-window.h:127-128](), [gnucash/register/register-gnome/gnucash-sheet.c:76]()

## UI Component Lifecycle

The lifecycle of UI components follows this general pattern:

1.  **Creation**: Components are created through their respective constructors, e.g., `gnc_main_window_new()` [gnucash/gnome-utils/gnc-main-window.h:104]().
2.  **Configuration**: Components are configured with appropriate properties.
3.  **Attachment**: Components are added to containers and shown, e.g., `gnc_main_window_open_page()` [gnucash/gnome-utils/gnc-main-window.h:115-116]().
4.  **Operation**: Components respond to user input and application events.
5.  **Destruction**: Components are destroyed when no longer needed, e.g., `gnc_main_window_close_page()` [gnucash/gnome-utils/gnc-main-window.h:137-138]().

The main window creates plugin pages, which create their widgets. When a page is closed, its widgets are destroyed, and the page may be destroyed if it's no longer referenced.

Sources: [gnucash/gnome-utils/gnc-main-window.cpp:153-155](), [gnucash/gnome-utils/gnc-plugin-page.c:122-146]()

## State Persistence

GnuCash persists the UI state between sessions, including:

-   Window size and position
-   Open pages and their order
-   Page-specific state (e.g., selected account in a register)

This is implemented through key files stored in the user's home directory, with `GncPluginPage::save_page` [gnucash/gnome-utils/gnc-plugin-page.c:189-191]() and `GncPluginPage::recreate_page` [gnucash/gnome-utils/gnc-plugin-page.c:213-216]() methods handling the serialization and deserialization of page-specific state.

Sources: [gnucash/gnome-utils/gnc-main-window.cpp:599-874](), [gnucash/gnome-utils/gnc-plugin-page.c:189-216]()

## Conclusion

GnuCash's UI architecture provides a flexible framework for financial management through:

1.  A main window containing plugin pages
2.  A plugin system for extending functionality
3.  Specialized widgets for financial data display and editing
4.  State persistence for a consistent user experience

This modular approach allows for easy extensibility and maintainability of the application.

---

# Page: Main Window and Plugin System

# Main Window and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/gnc-embedded-window.c](gnucash/gnome-utils/gnc-embedded-window.c)
- [gnucash/gnome-utils/gnc-embedded-window.h](gnucash/gnome-utils/gnc-embedded-window.h)
- [gnucash/gnome-utils/gnc-gtk-utils.c](gnucash/gnome-utils/gnc-gtk-utils.c)
- [gnucash/gnome-utils/gnc-gtk-utils.h](gnucash/gnome-utils/gnc-gtk-utils.h)
- [gnucash/gnome-utils/gnc-main-window.cpp](gnucash/gnome-utils/gnc-main-window.cpp)
- [gnucash/gnome-utils/gnc-main-window.h](gnucash/gnome-utils/gnc-main-window.h)
- [gnucash/gnome-utils/gnc-menu-extensions.c](gnucash/gnome-utils/gnc-menu-extensions.c)
- [gnucash/gnome-utils/gnc-menu-extensions.h](gnucash/gnome-utils/gnc-menu-extensions.h)
- [gnucash/gnome-utils/gnc-plugin-file-history.c](gnucash/gnome-utils/gnc-plugin-file-history.c)
- [gnucash/gnome-utils/gnc-plugin-file-history.h](gnucash/gnome-utils/gnc-plugin-file-history.h)
- [gnucash/gnome-utils/gnc-plugin-menu-additions.c](gnucash/gnome-utils/gnc-plugin-menu-additions.c)
- [gnucash/gnome-utils/gnc-plugin-menu-additions.h](gnucash/gnome-utils/gnc-plugin-menu-additions.h)
- [gnucash/gnome-utils/gnc-plugin-page.c](gnucash/gnome-utils/gnc-plugin-page.c)
- [gnucash/gnome-utils/gnc-plugin-page.h](gnucash/gnome-utils/gnc-plugin-page.h)
- [gnucash/gnome-utils/gnc-plugin.c](gnucash/gnome-utils/gnc-plugin.c)
- [gnucash/gnome-utils/gnc-plugin.h](gnucash/gnome-utils/gnc-plugin.h)
- [gnucash/gnome-utils/gnc-splash.c](gnucash/gnome-utils/gnc-splash.c)
- [gnucash/gnome-utils/gnc-splash.h](gnucash/gnome-utils/gnc-splash.h)
- [gnucash/gnome-utils/gnc-window.c](gnucash/gnome-utils/gnc-window.c)
- [gnucash/gnome-utils/gnc-window.h](gnucash/gnome-utils/gnc-window.h)
- [gnucash/gnome/gnc-plugin-account-tree.h](gnucash/gnome/gnc-plugin-account-tree.h)
- [gnucash/gnome/gnc-plugin-basic-commands.c](gnucash/gnome/gnc-plugin-basic-commands.c)
- [gnucash/gnome/gnc-plugin-basic-commands.h](gnucash/gnome/gnc-plugin-basic-commands.h)
- [gnucash/gnome/gnc-plugin-budget.c](gnucash/gnome/gnc-plugin-budget.c)
- [gnucash/gnome/gnc-plugin-budget.h](gnucash/gnome/gnc-plugin-budget.h)
- [gnucash/gnome/gnc-plugin-business.c](gnucash/gnome/gnc-plugin-business.c)
- [gnucash/gnome/gnc-plugin-page-owner-tree.cpp](gnucash/gnome/gnc-plugin-page-owner-tree.cpp)
- [gnucash/gnome/gnc-plugin-page-report.cpp](gnucash/gnome/gnc-plugin-page-report.cpp)
- [gnucash/import-export/aqb/gnc-plugin-aqbanking.c](gnucash/import-export/aqb/gnc-plugin-aqbanking.c)
- [gnucash/ui/accelerator-map](gnucash/ui/accelerator-map)
- [gnucash/ui/accelerator-map-osx](gnucash/ui/accelerator-map-osx)
- [gnucash/ui/gnc-embedded-register-window.ui](gnucash/ui/gnc-embedded-register-window.ui)
- [gnucash/ui/gnc-plugin-basic-commands.ui](gnucash/ui/gnc-plugin-basic-commands.ui)
- [gnucash/ui/gnc-plugin-page-account-tree.ui](gnucash/ui/gnc-plugin-page-account-tree.ui)
- [gnucash/ui/gnc-plugin-page-budget.ui](gnucash/ui/gnc-plugin-page-budget.ui)
- [gnucash/ui/gnc-plugin-page-invoice.ui](gnucash/ui/gnc-plugin-page-invoice.ui)
- [gnucash/ui/gnc-plugin-page-owner-tree.ui](gnucash/ui/gnc-plugin-page-owner-tree.ui)
- [gnucash/ui/gnc-plugin-page-register.ui](gnucash/ui/gnc-plugin-page-register.ui)
- [gnucash/ui/gnc-plugin-page-report.ui](gnucash/ui/gnc-plugin-page-report.ui)
- [gnucash/ui/gnc-reconcile-window.ui](gnucash/ui/gnc-reconcile-window.ui)
- [util/gnc-vcs-info](util/gnc-vcs-info)

</details>



The GnuCash Main Window and Plugin System provides the core architecture that enables the application's modular design. This document explains how the main application window works and how the plugin architecture extends functionality with minimal changes to the core codebase.

For information about specific plugins like the account tree or register, see the corresponding pages in this documentation. This page focuses on the window infrastructure and plugin mechanisms that enable those features.

## Architecture Overview

GnuCash uses a modular architecture where the main window provides a framework for different plugins to add functionality:

```mermaid
graph TD
    classDef core fill:#f9f,stroke:#333,stroke-width:1px
    classDef plugins fill:#bbf,stroke:#333,stroke-width:1px
    classDef pages fill:#dfd,stroke:#333,stroke-width:1px

    MainWindow["GncMainWindow"] -->|"contains"| Notebook["Tab Notebook"]
    MainWindow -->|"manages"| PluginManager["GncPluginManager"]
    MainWindow -->|"contains"| UI["Menu/Toolbar/Statusbar"]
    
    PluginManager -->|"loads"| Plugins["GncPlugin Instances"]
    Plugins -->|"register"| Actions["Menu/Toolbar Actions"]
    Plugins -->|"create"| Pages["GncPluginPage Instances"]
    
    Pages -->|"displayed in"| Notebook
    
    class MainWindow,Notebook,UI core
    class PluginManager,Plugins,Actions plugins
    class Pages pages
```

Sources: [gnucash/gnome-utils/gnc-main-window.c:211-266](), [gnucash/gnome-utils/gnc-main-window.h:65-72]()

## Main Window

The GnuCash main window (`GncMainWindow`) is a subclass of GTK's `GtkApplicationWindow` that implements the `GncWindow` interface. It provides the fundamental UI structure for the application.

### Window Components

```mermaid
classDiagram
    class GncMainWindow {
        +GtkWidget *menu_dock
        +GtkWidget *menubar
        +GMenuModel *menubar_model
        +GtkWidget *toolbar
        +GtkWidget *notebook
        +GtkWidget *statusbar
        +GtkWidget *progressbar
        +GList *installed_pages
        +GList *usage_order
        +GncPluginPage *current_page
        +open_page(page)
        +close_page(page)
        +merge_actions(group_name, entries)
    }

    class GncWindow {
        <<interface>>
        +get_gtk_window()
        +get_statusbar()
    }

    GncWindow <|.. GncMainWindow
```

Sources: [gnucash/gnome-utils/gnc-main-window.c:211-266](), [gnucash/gnome-utils/gnc-window.h:80-96](), [gnucash/gnome-utils/gnc-window.c:46-57]()

### Main Window Responsibilities

1. **Tab Management**: The window contains a `GtkNotebook` that manages multiple plugin pages as tabs [gnucash/gnome-utils/gnc-main-window.c:211-266]()
2. **Menu and Toolbar Management**: Manages menus and toolbars contributed by plugins [gnucash/gnome-utils/gnc-main-window.c:247-326]()
3. **Plugin Integration**: Provides mechanisms for plugins to add and remove UI elements [gnucash/gnome-utils/gnc-main-window.c:134-166]()
4. **State Management**: Saves and restores window state, including open pages and layout [gnucash/gnome-utils/gnc-main-window.c:876-910]()
5. **Event Propagation**: Routes events to appropriate plugins and pages [gnucash/gnome-utils/gnc-main-window.c:164-166]()

Sources: [gnucash/gnome-utils/gnc-main-window.c:134-166](), [gnucash/gnome-utils/gnc-main-window.c:211-266](), [gnucash/gnome-utils/gnc-main-window.c:247-326](), [gnucash/gnome-utils/gnc-main-window.c:876-910]()

## Plugin System

The plugin system is based on the `GncPlugin` base class. Plugins can add functionality to GnuCash without modifying the core application code.

### Plugin Architecture

```mermaid
classDiagram
    class GncPlugin {
        +const char* plugin_name
        +actions_name
        +GActionEntry* actions
        +ui_filename
        +add_to_window(window, type)
        +remove_from_window(window, type)
    }
    
    class GncPluginBasicCommands {
        +cmd_file_new()
        +cmd_file_open()
        +cmd_file_save()
    }
    
    class GncPluginBusiness {
        +cmd_customer_page()
        +cmd_vendor_page()
        +cmd_invoice_page()
    }
    
    class GncPluginBudget {
        +cmd_new_budget()
        +cmd_open_budget()
        +cmd_copy_budget()
    }
    
    GncPlugin <|-- GncPluginBasicCommands
    GncPlugin <|-- GncPluginBusiness
    GncPlugin <|-- GncPluginBudget
```

Sources: [gnucash/gnome-utils/gnc-plugin.h:139-163](), [gnucash/gnome-utils/gnc-plugin.c:66-84]()

### Core Plugins

GnuCash includes several built-in plugins:

1.  **Basic Commands Plugin**: Provides core file operations, preferences, and application-wide actions. Defined in `gnc-plugin-basic-commands.c` [gnucash/gnome/gnc-plugin-basic-commands.c:39-40](). Its actions are listed in `gnc_plugin_actions` [gnucash/gnome/gnc-plugin-basic-commands.c:103-128]().
2.  **Business Plugin**: Manages customer, vendor, and employee-related business objects. Defined in `gnc-plugin-business.c` [gnucash/gnome/gnc-plugin-business.c:41-46](). Its actions are listed in `gnc_plugin_actions` [gnucash/gnome/gnc-plugin-business.c:123-160]().
3.  **Budget Plugin**: Handles budget creation and management. Defined in `gnc-plugin-budget.c` [gnucash/gnome/gnc-plugin-budget.c:30-32](). Its actions are listed in `gnc_plugin_actions` [gnucash/gnome/gnc-plugin-budget.c:53-60]().
4.  **Account Tree Plugin**: Manages the account hierarchy.
5.  **Report Plugin**: Facilitates report generation and viewing.

Each plugin can:
- Register actions (menu items and toolbar buttons) [gnucash/gnome-utils/gnc-plugin.c:146-155]()
- Define UI layouts through XML files (e.g., `gnc-plugin-basic-commands.ui` [gnucash/gnome/gnc-plugin-basic-commands.c:99]())
- Add functionality through callback functions (e.g., `gnc_main_window_cmd_file_new` [gnucash/gnome/gnc-plugin-basic-commands.c:72]())
- Create and manage plugin pages [gnucash/gnome-utils/gnc-plugin.h:159-160]()

Sources: [gnucash/gnome/gnc-plugin-basic-commands.c:103-128](), [gnucash/gnome/gnc-plugin-business.c:123-160](), [gnucash/gnome/gnc-plugin-budget.c:53-60](), [gnucash/gnome/gnc-plugin-basic-commands.c:39-40](), [gnucash/gnome/gnc-plugin-basic-commands.c:99](), [gnucash/gnome/gnc-plugin-basic-commands.c:72](), [gnucash/gnome/gnc-plugin-business.c:41-46](), [gnucash/gnome/gnc-plugin-budget.c:30-32](), [gnucash/gnome-utils/gnc-plugin.c:146-155](), [gnucash/gnome-utils/gnc-plugin.h:159-160]()

## Plugin Pages

Plugin pages (`GncPluginPage`) are content containers displayed in the main window's notebook. Each plugin can create multiple page types.

### Plugin Page Structure

```mermaid
classDiagram
    class GncPluginPage {
        +GtkWidget* window
        +GtkWidget* notebook_page
        +GtkWidget* summarybar
        +create_widget()
        +destroy_widget()
        +save_page()
        +recreate_page()
    }
    
    class GncPluginPageRegister {
        +GNCSplitReg* gsr
        +Account* account
    }
    
    class GncPluginPageBudget {
        +GncBudget* budget
        +GncBudgetView* view
    }
    
    class GncPluginPageReport {
        +int reportId
        +GncHtml* html
    }
    
    GncPluginPage <|-- GncPluginPageRegister
    GncPluginPage <|-- GncPluginPageBudget
    GncPluginPage <|-- GncPluginPageReport
```

Sources: [gnucash/gnome-utils/gnc-plugin-page.h:58-81](), [gnucash/gnome-utils/gnc-plugin-page.c:122-146](), [gnucash/gnome/gnc-plugin-page-report.cpp:100-134]()

### Page Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Window as GncMainWindow
    participant Plugin as GncPlugin
    participant Page as GncPluginPage
    
    User->>Plugin: Open page action
    Plugin->>Page: Create new page
    Page->>Page: Initialize
    Plugin->>Window: gnc_main_window_open_page(page)
    Window->>Page: create_widget()
    Page-->>Window: Return widget
    Window->>Window: Add to notebook
    Window->>Page: Signal "inserted"
    Window->>Window: Select page
    Window->>Page: Signal "selected"
    
    Note over Window,Page: When closing
    
    User->>Window: Close tab
    Window->>Page: Signal "unselected"
    Window->>Page: destroy_widget()
    Window->>Window: Remove from notebook
    Window->>Page: Signal "removed"
```

Sources: [gnucash/gnome-utils/gnc-main-window.c:114-161](), [gnucash/gnome-utils/gnc-plugin-page.c:312-342]()

## Menu and Action System

GnuCash uses GTK's action system to manage menus and toolbars. Each plugin defines actions that are merged into the main window's UI.

### Action Registration Flow

```mermaid
flowchart TD
    Plugin["GncPlugin"] -->|"defines"| Actions["GActionEntry[]"]
    Plugin -->|"specifies"| UIUpdates["UI Update Points"]
    
    Actions -->|"merged via"| MainWindow["GncMainWindow::merge_actions()"]
    UIUpdates -->|"applied to"| MenuModel["GMenuModel"]
    
    MainWindow -->|"creates"| ActionGroup["GSimpleActionGroup"]
    ActionGroup -->|"added to"| WindowActionMap["Window's Action Map"]
    
    PageChanged["Page Changed Event"] -->|"triggers"| UIUpdate["Update UI State"]
    UIUpdate -->|"enables/disables"| RelevantActions["Relevant Actions"]
```

Sources: [gnucash/gnome-utils/gnc-main-window.c:247-326](), [gnucash/gnome-utils/gnc-plugin.c:132-166]()

### Action Types

1.  **Window-specific actions**: Handled by the main window (e.g., file operations like `FileNewAction`, `FileOpenAction`, `FileSaveAction` [gnucash/gnome/gnc-plugin-basic-commands.c:105-107]()).
2.  **Plugin-specific actions**: Handled by specific plugins (e.g., business operations like `CustomerNewCustomerOpenAction` [gnucash/gnome/gnc-plugin-business.c:124]()).
3.  **Page-specific actions**: Only available when certain pages are active (e.g., register operations like `CutTransactionAction` [gnucash/ui/gnc-plugin-page-register.ui:130]()).

The action system manages action sensitivity based on context, such as disabling "Save" when no changes are pending or disabling edit actions for read-only files [gnucash/gnome/gnc-plugin-budget.c:107-109]().

Sources: [gnucash/gnome-utils/gnc-main-window.c:284-335](), [gnucash/gnome/gnc-plugin-basic-commands.c:232-256](), [gnucash/gnome/gnc-plugin-basic-commands.c:105-107](), [gnucash/gnome/gnc-plugin-business.c:124](), [gnucash/ui/gnc-plugin-page-register.ui:130](), [gnucash/gnome/gnc-plugin-budget.c:107-109]()

## State Management

GnuCash can save and restore the application state between sessions, including window configurations and open pages.

### State Save/Restore Flow

```mermaid
flowchart TD
    subgraph Saving
        Quit["Application Quit"] --> SaveState["Save State to File"]
        SaveState --> SaveWindows["For Each Window"]
        SaveWindows --> SaveWindowProperties["Save Window Properties"]
        SaveWindowProperties --> SavePages["For Each Page"]
        SavePages --> CallPageSave["Call page->save_page()"]
    end
    
    subgraph Restoring
        Startup["Application Startup"] --> RestoreState["Load State File"]
        RestoreState --> CreateWindows["Create Windows"]
        CreateWindows --> SetWindowProperties["Set Window Properties"]
        SetWindowProperties --> RestorePages["For Each Saved Page"]
        RestorePages --> FindPageClass["Find Plugin for Page Type"]
        FindPageClass --> CallRecreate["Call recreate_page()"]
        CallRecreate --> OpenPage["Add Page to Window"]
    end
```

Sources: [gnucash/gnome-utils/gnc-main-window.c:876-910](), [gnucash/gnome-utils/gnc-main-window.c:938-960](), [gnucash/gnome-utils/gnc-plugin-page.c:188-248]()

## Application Startup Flow

When GnuCash starts, the following sequence occurs:

1.  Core engine initialization.
2.  Plugin manager initialization and plugin registration.
3.  Main window creation via `gnc_main_window_new()` [gnucash/gnome-utils/gnc-main-window.h:104]().
4.  State restoration (if available) or default window setup. This involves calling `gnc_main_window_setup_window()` [gnucash/gnome-utils/gnc-main-window.c:157]().
5.  Plugins are added to the window, which involves merging their actions and UI elements [gnucash/gnome-utils/gnc-plugin.c:132-166]().
6.  Default or saved pages are opened.

Sources: [gnucash/gnome-utils/gnc-main-window.c:446-480](), [gnucash/gnome-utils/gnc-main-window.c:876-910](), [gnucash/gnome-utils/gnc-main-window.h:104](), [gnucash/gnome-utils/gnc-main-window.c:157](), [gnucash/gnome-utils/gnc-plugin.c:132-166]()

## Embedded Windows

In addition to main windows, GnuCash supports embedded windows that can host plugin pages within other applications or dialogs. The `GncEmbeddedWindow` class [gnucash/gnome-utils/gnc-embedded-window.h:27-96]() is a `GtkBox` [gnucash/gnome-utils/gnc-embedded-window.c:105]() that implements the `GncWindow` interface. Unlike `GncMainWindow`, it is designed to display a single `GncPluginPage` [gnucash/gnome-utils/gnc-embedded-window.c:99]() at a time.

```mermaid
classDiagram
    class GncWindow {
        <<interface>>
        +get_gtk_window()
        +get_statusbar()
    }
    
    class GncMainWindow {
        +notebook
        +multiple pages
    }
    
    class GncEmbeddedWindow {
        +single page only
    }
    
    GncWindow <|.. GncMainWindow
    GncWindow <|.. GncEmbeddedWindow
```

Sources: [gnucash/gnome-utils/gnc-embedded-window.c:66-103](), [gnucash/gnome-utils/gnc-embedded-window.h:27-96](), [gnucash/gnome-utils/gnc-embedded-window.c:105](), [gnucash/gnome-utils/gnc-embedded-window.c:99]()

## Extending GnuCash

To extend GnuCash with new functionality, developers can:

1.  Create a new plugin by subclassing `GncPlugin` [gnucash/gnome-utils/gnc-plugin.h:139-163]().
2.  Define actions and UI elements, often using a `.ui` file (e.g., `gnc-plugin-basic-commands.ui` [gnucash/gnome/gnc-plugin-basic-commands.c:99]()).
3.  Create plugin pages by subclassing `GncPluginPage` [gnucash/gnome-utils/gnc-plugin-page.h:87-170]().
4.  Register the plugin with the plugin manager.

This architecture allows for clean separation of concerns and easy extension of the application.

Sources: [gnucash/gnome-utils/gnc-plugin.h:139-163](), [gnucash/gnome-utils/gnc-plugin-page.h:87-170](), [gnucash/gnome/gnc-plugin-basic-commands.c:99]()

## Conclusion

The GnuCash main window and plugin system provides a flexible and extensible architecture for the application. The main window manages the overall UI structure, while plugins add specific functionality and content pages. This separation of concerns makes the codebase more maintainable and allows for easy extension of the application.

---

# Page: Register Display

# Register Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/account-quickfill.c](gnucash/gnome-utils/account-quickfill.c)
- [gnucash/gnome-utils/account-quickfill.h](gnucash/gnome-utils/account-quickfill.h)
- [gnucash/gnome/gnc-plugin-page-register-filter.cpp](gnucash/gnome/gnc-plugin-page-register-filter.cpp)
- [gnucash/gnome/gnc-plugin-page-register-filter.hpp](gnucash/gnome/gnc-plugin-page-register-filter.hpp)
- [gnucash/gnome/gnc-plugin-page-register-sort.cpp](gnucash/gnome/gnc-plugin-page-register-sort.cpp)
- [gnucash/gnome/gnc-plugin-page-register-sort.hpp](gnucash/gnome/gnc-plugin-page-register-sort.hpp)
- [gnucash/gnome/gnc-plugin-page-register.cpp](gnucash/gnome/gnc-plugin-page-register.cpp)
- [gnucash/gnome/gnc-plugin-page-register.h](gnucash/gnome/gnc-plugin-page-register.h)
- [gnucash/gnome/gnc-split-reg.c](gnucash/gnome/gnc-split-reg.c)
- [gnucash/gnome/gnc-split-reg.h](gnucash/gnome/gnc-split-reg.h)
- [gnucash/register/ledger-core/gncEntryLedgerLoad.c](gnucash/register/ledger-core/gncEntryLedgerLoad.c)
- [gnucash/register/ledger-core/gncEntryLedgerModel.c](gnucash/register/ledger-core/gncEntryLedgerModel.c)
- [gnucash/register/ledger-core/split-register-control.cpp](gnucash/register/ledger-core/split-register-control.cpp)
- [gnucash/register/ledger-core/split-register-copy-ops.c](gnucash/register/ledger-core/split-register-copy-ops.c)
- [gnucash/register/ledger-core/split-register-copy-ops.h](gnucash/register/ledger-core/split-register-copy-ops.h)
- [gnucash/register/ledger-core/split-register-layout.c](gnucash/register/ledger-core/split-register-layout.c)
- [gnucash/register/ledger-core/split-register-load.c](gnucash/register/ledger-core/split-register-load.c)
- [gnucash/register/ledger-core/split-register-model-save.c](gnucash/register/ledger-core/split-register-model-save.c)
- [gnucash/register/ledger-core/split-register-model.c](gnucash/register/ledger-core/split-register-model.c)
- [gnucash/register/ledger-core/split-register.c](gnucash/register/ledger-core/split-register.c)
- [gnucash/register/ledger-core/split-register.h](gnucash/register/ledger-core/split-register.h)
- [gnucash/register/ledger-core/test/CMakeLists.txt](gnucash/register/ledger-core/test/CMakeLists.txt)
- [gnucash/register/ledger-core/test/test-split-register.c](gnucash/register/ledger-core/test/test-split-register.c)
- [gnucash/register/ledger-core/test/utest-split-register-copy-ops.c](gnucash/register/ledger-core/test/utest-split-register-copy-ops.c)
- [gnucash/register/register-core/combocell.h](gnucash/register/register-core/combocell.h)
- [gnucash/register/register-core/datecell.h](gnucash/register/register-core/datecell.h)
- [gnucash/register/register-core/table-allgui.c](gnucash/register/register-core/table-allgui.c)
- [gnucash/register/register-core/table-allgui.h](gnucash/register/register-core/table-allgui.h)
- [gnucash/register/register-core/table-model.c](gnucash/register/register-core/table-model.c)
- [gnucash/register/register-core/table-model.h](gnucash/register/register-core/table-model.h)
- [gnucash/register/register-gnome/combocell-gnome.c](gnucash/register/register-gnome/combocell-gnome.c)
- [gnucash/register/register-gnome/datecell-gnome.c](gnucash/register/register-gnome/datecell-gnome.c)
- [gnucash/register/register-gnome/gnucash-header.c](gnucash/register/register-gnome/gnucash-header.c)
- [gnucash/register/register-gnome/gnucash-item-edit.c](gnucash/register/register-gnome/gnucash-item-edit.c)
- [gnucash/register/register-gnome/gnucash-item-edit.h](gnucash/register/register-gnome/gnucash-item-edit.h)
- [gnucash/register/register-gnome/gnucash-item-list.c](gnucash/register/register-gnome/gnucash-item-list.c)
- [gnucash/register/register-gnome/gnucash-item-list.h](gnucash/register/register-gnome/gnucash-item-list.h)
- [gnucash/register/register-gnome/gnucash-register.c](gnucash/register/register-gnome/gnucash-register.c)
- [gnucash/register/register-gnome/gnucash-register.h](gnucash/register/register-gnome/gnucash-register.h)
- [gnucash/register/register-gnome/gnucash-sheet-private.c](gnucash/register/register-gnome/gnucash-sheet-private.c)
- [gnucash/register/register-gnome/gnucash-sheet.c](gnucash/register/register-gnome/gnucash-sheet.c)
- [gnucash/register/register-gnome/gnucash-sheet.h](gnucash/register/register-gnome/gnucash-sheet.h)
- [gnucash/register/register-gnome/gnucash-sheetP.h](gnucash/register/register-gnome/gnucash-sheetP.h)
- [gnucash/register/register-gnome/gnucash-style.c](gnucash/register/register-gnome/gnucash-style.c)
- [gnucash/register/register-gnome/gnucash-style.h](gnucash/register/register-gnome/gnucash-style.h)
- [gnucash/register/register-gnome/table-gnome.c](gnucash/register/register-gnome/table-gnome.c)

</details>



The Register Display is a central component of GnuCash's user interface that provides a spreadsheet-like view for displaying and editing financial transactions. This component implements the familiar accounting ledger presentation where transactions are displayed in rows with various attributes in columns. It handles editing, navigation, styling, and integration with the rest of the GnuCash system.

## Architecture Overview

The Register Display system consists of several interconnected components that work together to provide the transaction viewing and editing functionality.

### Component Hierarchy Diagram

```mermaid
classDiagram
    GncMainWindow --> GncPluginPage
    GncPluginPage --> GncSplitReg
    GncSplitReg --> GnucashRegister
    GnucashRegister --> GnucashSheet
    GnucashRegister --> GnucashHeader
    GnucashSheet --> GnucashCursor
    GnucashSheet --> GncItemEdit
    GnucashSheet --> Table
    class GncMainWindow {
        +notebook
        +openPage()
        +closePage()
    }
    class GncSplitReg {
        +reg
        +summarybar
        +createWidget()
        +refreshUI()
    }
    class GnucashRegister {
        +sheet
        +header
        +redraw_all()
        +handleEditOperation()
    }
    class GnucashSheet {
        +table
        +cursor
        +entry
        +item_editor
        +redraw_block()
        +cursor_move()
    }
    class GncItemEdit {
        +editor
        +popup_toggle
        +popup_item
        +focus_in()
        +focus_out()
    }
    class GnucashHeader {
        +draw()
        +clickHandler()
    }
```

Sources:
- [gnucash/gnome-utils/gnc-main-window.cpp:76-135]()
- [gnucash/gnome/gnc-split-reg.c:87-107]()
- [gnucash/register/register-gnome/gnucash-sheet.c:90-107]()
- [gnucash/register/register-gnome/gnucash-item-edit.c:65-107]()

### Key Components and Their Roles

| Component | Primary Role |
|-----------|--------------|
| **GnucashSheet** | Core spreadsheet-like grid widget that displays transaction data |
| **GncItemEdit** | Manages in-place editing of cells within the register |
| **GnucashRegister** | Container that holds the sheet and header components |
| **GnucashHeader** | Displays column headers for the register |
| **GnucashCursor** | Manages position and selection within the sheet |
| **GncSplitReg** | High-level component that coordinates the register display with the GnuCash financial engine |

## GnucashSheet Component

The `GnucashSheet` widget is the central component of the register display system. It manages the grid-like display of transaction data, handles user interactions, and coordinates with the editing system.

```mermaid
classDiagram
    GtkLayout <|-- GnucashSheet
    GnucashSheet --> SheetBlock
    GnucashSheet --> GnucashCursor
    GnucashSheet --> GncItemEdit
    GnucashSheet --> Table
    class GnucashSheet {
        +Table *table
        +GnucashCursor *cursor
        +GtkWidget *entry
        +GtkWidget *item_editor
        +GtkAdjustment *hadj
        +GtkAdjustment *vadj
        +num_virt_rows
        +num_virt_cols
        +redraw_block()
        +cursor_move()
        +beginEdit()
        +stopEditing()
    }
    class SheetBlock {
        +SheetBlockStyle *style
        +origin_x
        +origin_y
        +visible
    }
    class GnucashCursor {
        +VirtualLocation virt_loc
        +row
        +col
        +x
        +y
        +w
        +h
    }
```

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:90-211]()
- [gnucash/register/register-gnome/gnucash-sheetP.h:1-30]()

### Key Functions in GnucashSheet

- **gnucash_sheet_cursor_move**: Handles moving the cursor within the sheet grid [gnucash/register/register-gnome/gnucash-sheet.c:78-79]()
- **gnucash_sheet_deactivate_cursor_cell**: Ends editing of the current cell [gnucash/register/register-gnome/gnucash-sheet.c:81]()
- **gnucash_sheet_activate_cursor_cell**: Prepares a cell for editing [gnucash/register/register-gnome/gnucash-sheet.c:82-83]()
- **gnucash_sheet_compute_visible_range**: Calculates which cells are visible [gnucash/register/register-gnome/gnucash-sheet.c:1000-1040]()
- **gnucash_sheet_make_cell_visible**: Scrolls the sheet to ensure a particular cell is visible [gnucash/register/register-gnome/gnucash-sheet.c:1042-1090]()

The GnucashSheet renders cell content using a virtual coordinate system that maps between the data table and the visual display. It manages:

- Virtual cells (rows and columns in the data model)
- Physical cells (visual display positions)
- Blocks (groups of cells that form a transaction or header)

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:240-437]()
- [gnucash/register/register-gnome/gnucash-sheet.c:440-616]()

## Cell Editing System

The cell editing system in the Register Display is responsible for handling user input and updating transaction data.

### GncItemEdit Component

`GncItemEdit` is the widget that handles in-place editing of cells in the register. It provides:

- A text entry field for basic data input
- Support for popup widgets (like date pickers or dropdown lists)
- Keyboard navigation and handling
- Validation of user input

```mermaid
classDiagram
    GtkBox <|-- GncItemEdit
    GncItemEdit --> GtkEntry
    GncItemEdit --> GtkToggleButton
    GncItemEdit --> SheetBlockStyle
    class GncItemEdit {
        +GtkWidget *editor
        +GtkWidget *popup_toggle
        +GtkWidget *popup_item
        +VirtualLocation virt_loc
        +SheetBlockStyle *style
        +gboolean is_popup
        +focus_in()
        +focus_out()
        +set_popup()
        +show_popup()
        +hide_popup()
    }
    class GtkToggleButton {
        +toggled()
    }
    class GtkEntry {
        +text
        +cursor_position
    }
```

Sources:
- [gnucash/register/register-gnome/gnucash-item-edit.c:295-328]()
- [gnucash/register/register-gnome/gnucash-item-edit.c:375-433]()
- [gnucash/register/register-gnome/gnucash-item-edit.h:1-46]()

### Editing Process Flow

```mermaid
flowchart TD
    A["User selects cell"] --> B["gnucash_sheet_cursor_set()"]
    B --> C["gnucash_sheet_activate_cursor_cell()"]
    C --> D["gnucash_sheet_start_editing_at_cursor()"]
    D --> E["GncItemEdit widget positioned"]
    E --> F["User edits cell"]
    F --> G["gnucash_sheet_modify_current_cell()"]
    G --> H["gnc_table_modify_update()"]
    H --> I["gnucash_sheet_set_entry_value()"]
    I --> J["gnucash_sheet_set_position_and_selection()"]
    
    K["User presses Enter"] --> L["gnucash_sheet_stop_editing()"]
    L --> M["gnc_table_leave_update()"]
    M --> N["Transaction updated"]
```

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:344-437]()
- [gnucash/register/register-gnome/gnucash-sheet.c:868-910]()
- [gnucash/register/register-gnome/gnucash-item-edit.c:260-294]()

### Text Selection and Cursor Handling

The Register Display implements specialized text selection and cursor positioning to provide a spreadsheet-like editing experience:

- When a cell is activated, the cursor is positioned according to the cell type
- Text selection can be set programmatically or by user interaction
- The system maintains separate position and bound values for text selection

The `gnucash_sheet_set_entry_selection` and related functions manage the cursor position and text selection within the active cell editor:

```c
static inline void
gnucash_sheet_set_position_and_selection (GnucashSheet* sheet, int pos,
                                          int start, int end)
{
    if (pos == end || start == -1)
        gnucash_sheet_set_selection (sheet, pos, start);
    else if (pos == start || end == -1)
        gnucash_sheet_set_selection (sheet, start, end);
    else if (start == end)
        gnucash_sheet_set_selection (sheet, pos, pos);
    else
        gnucash_sheet_set_selection (sheet, pos, end);
}
```

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:100-145]()
- [gnucash/register/register-gnome/gnucash-sheet.c:387-397]()

## Register Layout and Visualization

The visual representation of the register is handled by multiple components working together.

### Visual Cell Layout System

```mermaid
flowchart TD
    A["GnucashSheet"] --> B["SheetBlock Management"]
    B --> C["Coordinates and Dimensions"]
    C --> D["Cell Positioning"]
    D --> E["gnucash_sheet_set_text_bounds()"]
    E --> F["gnucash_sheet_get_text_offset()"]
    
    G["Sheet Scrolling"] --> H["gnucash_sheet_make_cell_visible()"]
    H --> I["gnucash_sheet_show_row()"]
    I --> J["gnucash_sheet_compute_visible_range()"]
    
    K["Drawing"] --> L["gnucash_sheet_draw_cb()"]
    L --> M["Cell Background"]
    L --> N["Cell Content"]
    L --> O["Cursor"]
```

The GnucashSheet uses a complex layout system that:

1. Maps virtual cells (data model) to physical cell positions
2. Arranges cells in blocks corresponding to transactions
3. Manages scrolling to keep relevant content visible
4. Handles cursor positioning and selection highlighting

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:303-342]()
- [gnucash/register/register-gnome/gnucash-sheet.c:515-614]()
- [gnucash/register/register-gnome/gnucash-style.c:1-32]()

### Text Alignment and Rendering

The register handles different text alignments based on cell types:

```c
switch (gnc_table_get_align (table, virt_loc))
{
case CELL_ALIGN_LEFT:
    x_offset = gnc_item_edit_get_padding_border (item_edit, left);
    break;

case CELL_ALIGN_RIGHT:
    x_offset = rect_width - gnc_item_edit_get_padding_border (item_edit, right) - logical_width - 1;
    break;

case CELL_ALIGN_CENTER:
    if (logical_width > rect_width)
        x_offset = 0;
    else
        x_offset = (rect_width - logical_width) / 2;
    break;
}
```

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:315-342]()
- [gnucash/register/register-gnome/gnucash-item-edit.c:395-430]()

## Integration with GnuCash Main Window

The Register Display integrates with the GnuCash main window through the plugin system, which manages the creation and display of register pages.

### Register Page and Notebook Integration

```mermaid
flowchart TD
    A["GncMainWindow"] --> B["GtkNotebook"]
    B --> C["GncPluginPage"]
    C --> D["GncPluginPageRegister"]
    D --> E["GncSplitReg"]
    F["User Action"] --> G["gnc_main_window_open_page()"]
    G --> H["gnc_main_window_page_changed()"]
    H --> I["Tab Activation"]
    I --> J["Register Display Shown"]
```

The main window contains:
- A notebook widget that holds multiple pages
- Support for switching between different register views
- Integration with the main menu and toolbar

Sources:
- [gnucash/gnome-utils/gnc-main-window.cpp:130-185]()
- [gnucash/gnome-utils/gnc-main-window.cpp:432-437]()
- [gnucash/gnome-utils/gnc-plugin-page.c:122-165]()

### GncSplitReg Component

The `GncSplitReg` component serves as the bridge between the GnuCash financial data model and the register display:

```mermaid
classDiagram
    GtkBox <|-- GncSplitReg
    GncSplitReg --> GnucashRegister
    GncSplitReg --> GncLedgerDisplay
    GncSplitReg --> SplitRegister
    class GncSplitReg {
        +GnucashRegister *reg
        +GtkWidget *summarybar
        +GncLedgerDisplay *ledger
        +SplitRegister *sr
        +window_quitting
        +createWidget()
        +refreshUI()
        +moveCursor()
    }
    class GnucashRegister {
        +GnucashSheet *sheet
        +GnucashHeader *header
        +redraw_all()
        +redraw_help()
    }
    class SplitRegister {
        +Table *table
        +process_event()
        +get_active_cell()
    }
```

The `GncSplitReg` component provides:
- Setup and configuration of register style and layout
- Handling of user actions (edit, delete, duplicate)
- Summary bar display and updating
- Integration with the ledger display system

Sources:
- [gnucash/gnome/gnc-split-reg.c:317-436]()
- [gnucash/gnome/gnc-split-reg.c:729-760]()
- [gnucash/gnome/gnc-split-reg.h:1-45]()

## Data Flow Diagram

The Register Display system involves a complex flow of data between multiple components:

```mermaid
flowchart TD
    A["Account/Transaction Data"] --> B["GncLedgerDisplay"]
    B --> C["SplitRegister"]
    C --> D["Table Data Structure"]
    D --> E["GnucashSheet"]
    E --> F["Visual Rendering"]
    
    G["User Input"] --> H["GnucashSheet"]
    H --> I["GncItemEdit"]
    I --> J["Cell Value Changes"]
    J --> K["Table Update"]
    K --> L["SplitRegister"]
    L --> M["Transaction Update"]
    M --> N["Account Update"]
    
    O["Sheet Cursor"] --> P["Cell Selection"]
    P --> Q["Position Tracking"]
    Q --> R["Scrolling"]
    R --> S["Visible Range"]
```

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:729-760]()
- [gnucash/register/register-gnome/gnucash-sheet.c:868-910]()
- [gnucash/gnome/gnc-split-reg.c:352-406]()

## Customization and Configuration

The Register Display supports various customization options:

1.  **Column Layout**: Different register types (banking, general ledger, etc.) have different column layouts. The `gnc_split_register_load_xfer_cells` function, for example, is responsible for loading transfer-related cells based on the register's configuration. [gnucash/register/ledger-core/split-register-load.c:56-57]()
2.  **Cell Styling**: Visual formatting is customizable through style settings.
3.  **Display Modes**: The register supports different display modes (ledger, auto-split, etc.).
4.  **Color Schemes**: Various color highlighting for different transaction states. For instance, `use_red_for_negative` is a static flag that determines the colorization of negative amounts. [gnucash/register/ledger-core/split-register-model.c:51]()

These customizations are controlled through:
- Style configuration settings
- Register type selection
- User preference settings, such as `GNC_PREF_AUTO_RAISE_LISTS` for combo cells. [gnucash/register/register-gnome/combocell-gnome.c:98-100]()

Sources:
- [gnucash/register/register-gnome/gnucash-style.c:1-34]()
- [gnucash/gnome/gnc-split-reg.c:327-348]()
- [gnucash/register/ledger-core/split-register-load.c:56-57]()
- [gnucash/register/ledger-core/split-register-model.c:51]()
- [gnucash/register/register-gnome/combocell-gnome.c:98-100]()

## Event Handling and User Interaction

The Register Display processes user input through a series of event handlers:

- **Mouse Events**: Cell selection, editing, and navigation. For example, `tb_button_press_cb` handles button press events for toggle buttons within the editor. [gnucash/register/register-gnome/gnucash-item-edit.c:190-201]()
- **Keyboard Events**: Navigation, editing, and command shortcuts. `key_press_item_cb` handles key presses in item lists for combo cells. [gnucash/register/register-gnome/combocell-gnome.c:205-224]()
- **Focus Events**: Handling of cell activation and deactivation.

Key event handling functions include:

- `gnucash_sheet_direct_event`: Handles direct user input to cells. [gnucash/register/register-gnome/gnucash-sheet.c:440-489]()
- `gnucash_sheet_modify_current_cell`: Updates cell content based on user input. [gnucash/register/register-gnome/gnucash-sheet.c:868-961]()
- `gnucash_sheet_cursor_move`: Handles cursor navigation. [gnucash/register/register-gnome/gnucash-sheet.c:78-79]()

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:440-489]()
- [gnucash/register/register-gnome/gnucash-sheet.c:868-961]()
- [gnucash/register/register-gnome/gnucash-item-edit.c:190-201]()
- [gnucash/register/register-gnome/combocell-gnome.c:205-224]()

## Account Quickfill System

The register display incorporates an account quickfill system to assist users in entering account names. This system is primarily managed by the `QuickFill` object and integrated into `ComboCell`s.

```mermaid
graph TD
    A[User types in Account field] --> B{ComboCell active?}
    B -- Yes --> C[QuickFill object queried]
    C --> D[Suggestions generated]
    D --> E[GncItemList displayed]
    E -- User selects suggestion --> F[Account field updated]
    B -- No --> G[Normal text entry]
```

The `QuickFill` object is instantiated within the `PopBox` structure used by `ComboCell`. [gnucash/register/register-gnome/combocell-gnome.c:158]() It can either own its `QuickFill` instance or use a cached one, indicated by `use_quickfill_cache`. [gnucash/register/register-gnome/combocell-gnome.c:68-69]() The `gnc_quickfill_new()` function creates a new `QuickFill` instance. [gnucash/register/register-gnome/combocell-gnome.c:158]()

The `account-quickfill.c` file provides the core logic for the quickfill functionality, including looking up accounts based on partial input.

Sources:
- [gnucash/register/register-gnome/combocell-gnome.c:68-69]()
- [gnucash/register/register-gnome/combocell-gnome.c:158]()
- [gnucash/gnome-utils/account-quickfill.c]()

## Split Register Model

The `SplitRegister` and `SplitRegisterModel` are crucial for managing the data displayed in the register. The `SplitRegisterModel` provides the data backend for the `GnucashSheet`, translating financial transactions and splits into a format suitable for display.

```mermaid
classDiagram
    SplitRegister --> SplitRegisterModel
    SplitRegisterModel --> Transaction
    SplitRegisterModel --> Split
    SplitRegisterModel --> Account
    SplitRegisterModel --> GncNumeric
    class SplitRegisterModel {
        +gnc_split_register_get_rbaln()
        +gnc_split_register_get_split_commodity()
        +gnc_split_register_use_security_cells()
        +gnc_split_register_get_split()
    }
    class SplitRegister {
        +SRInfo *info
        +Table *table
        +gnc_split_register_begin_edit_or_warn()
        +gnc_split_register_save_to_copy_buffer()
    }
    class Transaction {
        +xaccTransGetSplitList()
        +xaccTransGetCurrency()
    }
    class Split {
        +xaccSplitGetParent()
        +xaccSplitGetAccount()
        +xaccSplitGetAmount()
    }
    class Account {
        +xaccAccountGetCommodity()
        +gnc_account_get_descendants()
    }
    class GncNumeric {
        +gnc_numeric_add_fixed()
    }
```

Key aspects of the `SplitRegisterModel`:

-   **Balance Calculation**: The `gnc_split_register_get_rbaln` function calculates the running balance at a specific split, considering subaccounts if specified. It iterates through transactions and their splits to sum amounts. [gnucash/register/ledger-core/split-register-model.c:57-144]()
-   **Commodity Handling**: `gnc_split_register_get_split_commodity` determines the commodity associated with a split, which is essential for displaying correct currency symbols and values. [gnucash/register/ledger-core/split-register-model.c:146-183]()
-   **Security Cells**: `gnc_split_register_use_security_cells` checks if security-related cells should be used for a given split, which is relevant for investment accounts. [gnucash/register/ledger-core/split-register-model.c:185-200]()
-   **Split Retrieval**: `gnc_split_register_get_split` retrieves a specific `Split` object based on its virtual cell location. [gnucash/register/ledger-core/split-register-model.c:73-74]()

The `SplitRegister` component also handles operations like copying and pasting transactions and splits using `FloatingTxn` and `FloatingSplit` objects. [gnucash/register/ledger-core/split-register.c:66-77]()

Sources:
- [gnucash/register/ledger-core/split-register-model.c:57-144]()
- [gnucash/register/ledger-core/split-register-model.c:146-183]()
- [gnucash/register/ledger-core/split-register-model.c:185-200]()
- [gnucash/register/ledger-core/split-register-model.c:73-74]()
- [gnucash/register/ledger-core/split-register.c:66-77]()

## Ledger Display

The `GNCLedgerDisplay` is an abstract interface that the `GncSplitReg` uses to interact with the underlying financial data. It defines how the register fetches and updates transaction information.

```mermaid
classDiagram
    GNCLedgerDisplay <|-- GncPluginPageRegister
    GNCLedgerDisplay <|-- GncEntryLedgerModel
    GncSplitReg --> GNCLedgerDisplay
    class GNCLedgerDisplay {
        <<interface>>
        +get_account()
        +get_transaction()
        +get_split()
        +get_balance()
        +get_commodity()
        +get_parent()
        +destroy()
    }
    class GncPluginPageRegister {
        +ledger
        +gnc_plugin_page_register_create_widget()
    }
    class GncEntryLedgerModel {
        +gnc_entry_ledger_model_new()
    }
    class GncSplitReg {
        +ledger
        +gnc_split_reg_new()
    }
```

The `GNCLedgerDisplay` interface provides methods for:
-   Retrieving `Account`, `Transaction`, and `Split` objects.
-   Calculating balances.
-   Getting commodity information.
-   Managing the parent widget.

The `GncPluginPageRegister` implements this interface to provide a register view for a specific account. [gnucash/gnome/gnc-plugin-page-register.cpp:111-112]() The `gnc_split_reg_new` function takes a `GNCLedgerDisplay` as an argument to initialize the register. [gnucash/gnome/gnc-split-reg.h:193-196]()

Sources:
- [gnucash/gnome/gnc-plugin-page-register.cpp:111-112]()
- [gnucash/gnome/gnc-split-reg.h:193-196]()
- [gnucash/gnome/gnc-split-reg.c:79-80]()

## Combo Cells

Combo cells are a specialized type of cell within the register that provide a dropdown list for user selection, often combined with quickfill functionality. They are implemented by the `ComboCell` structure.

```mermaid
classDiagram
    BasicCell <|-- ComboCell
    ComboCell --> PopBox
    PopBox --> GnucashSheet
    PopBox --> GncItemEdit
    PopBox --> GncItemList
    PopBox --> QuickFill
    class ComboCell {
        +cell
        +gnc_combo_cell_new()
        +gnc_combo_cell_init()
        +gnc_combo_cell_set_autopop()
    }
    class PopBox {
        +sheet
        +item_edit
        +item_list
        +qf
        +list_popped
        +in_list_select
        +strict
    }
    class GncItemList {
        +select_item_cb()
        +change_item_cb()
        +activate_item_cb()
    }
    class QuickFill {
        +gnc_quickfill_new()
    }
```

Key features of combo cells:

-   **Popup List**: When a combo cell is activated, a `GncItemList` (managed by the `PopBox` structure) can be displayed as a popup, showing a list of possible values. [gnucash/register/register-gnome/combocell-gnome.c:58-59]()
-   **QuickFill Integration**: The `PopBox` contains a `QuickFill` object (`qf`) that provides suggestions as the user types, enhancing data entry efficiency. [gnucash/register/register-gnome/combocell-gnome.c:67]()
-   **Auto-pop behavior**: The `auto_pop_combos` preference controls whether the dropdown list automatically appears when the cell is entered. This preference is initialized and updated via `gnc_combo_cell_autopop_init` and `gnc_combo_cell_set_autopop`. [gnucash/register/register-gnome/combocell-gnome.c:91-115]()
-   **Event Handling**: Callbacks like `select_item_cb`, `change_item_cb`, and `activate_item_cb` handle user interactions with the popup list. [gnucash/register/register-gnome/combocell-gnome.c:171-203]()

Sources:
- [gnucash/register/register-gnome/combocell-gnome.c:58-59]()
- [gnucash/register/register-gnome/combocell-gnome.c:67]()
- [gnucash/register/register-gnome/combocell-gnome.c:91-115]()
- [gnucash/register/register-gnome/combocell-gnome.c:171-203]()

## Budget View Integration

The Register Display technology is also used in the Budget View component, which provides a spreadsheet-like interface for budget management:

```mermaid
classDiagram
    GtkBox <|-- GncBudgetView
    GncBudgetView --> GtkTreeView
    GncBudgetView --> GtkTreeView
    GncBudgetView --> GncBudget
    class GncBudgetView {
        +tree_view
        +totals_tree_view
        +budget
        +createWidget()
        +refresh()
    }
    class GtkTreeView {
        +model
        +columns
    }
```

The Budget View reuses many of the same concepts as the Register Display, including:
- Grid-based display of financial data
- Column-based layout
- In-place editing

Sources:
- [gnucash/gnome/gnc-budget-view.c:155-209]()
- [gnucash/gnome/gnc-budget-view.c:410-546]()
- [gnucash/gnome/gnc-budget-view.h:1-45]()

## Summary

The Register Display is a sophisticated spreadsheet-like system for viewing and editing financial transactions in GnuCash. Its component-based architecture separates concerns between display, editing, and data management while providing a cohesive user experience.

Key features include:
- Grid-based display of transaction data
- In-place cell editing with specialized editors, including combo cells with quickfill
- Keyboard navigation and selection
- Integration with the GnuCash financial engine via the `GNCLedgerDisplay` interface and `SplitRegisterModel`
- Customizable styling and layout

The system is built using a hierarchical component structure where each component has a specific responsibility, from the high-level `GncSplitReg` that coordinates with the financial engine down to the `GncItemEdit` that handles individual cell editing.

Sources:
- [gnucash/register/register-gnome/gnucash-sheet.c:1-50]()
- [gnucash/gnome/gnc-split-reg.c:1-50]()
- [gnucash/register/register-gnome/gnucash-register.c:1-50]()

---

# Page: Options and Preferences

# Options and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/app-utils.i](bindings/app-utils.i)
- [bindings/guile/glib-guile.c](bindings/guile/glib-guile.c)
- [bindings/guile/glib-guile.h](bindings/guile/glib-guile.h)
- [bindings/guile/gnc-engine-guile.cpp](bindings/guile/gnc-engine-guile.cpp)
- [bindings/guile/gnc-engine-guile.h](bindings/guile/gnc-engine-guile.h)
- [bindings/guile/gnc-guile-utils.c](bindings/guile/gnc-guile-utils.c)
- [bindings/guile/gnc-guile-utils.h](bindings/guile/gnc-guile-utils.h)
- [bindings/guile/gnc-helpers.c](bindings/guile/gnc-helpers.c)
- [bindings/guile/gnc-helpers.h](bindings/guile/gnc-helpers.h)
- [bindings/guile/gnc-optiondb.i](bindings/guile/gnc-optiondb.i)
- [bindings/guile/options.scm](bindings/guile/options.scm)
- [bindings/guile/test/test-gnc-option-scheme-output.scm](bindings/guile/test/test-gnc-option-scheme-output.scm)
- [bindings/guile/test/test-options.scm](bindings/guile/test/test-options.scm)
- [doc/tip_of_the_day.list.c](doc/tip_of_the_day.list.c)
- [gnucash/gnome-utils/dialog-file-access.c](gnucash/gnome-utils/dialog-file-access.c)
- [gnucash/gnome-utils/dialog-options.cpp](gnucash/gnome-utils/dialog-options.cpp)
- [gnucash/gnome-utils/dialog-options.hpp](gnucash/gnome-utils/dialog-options.hpp)
- [gnucash/gnome-utils/dialog-preferences.c](gnucash/gnome-utils/dialog-preferences.c)
- [gnucash/gnome-utils/gnc-file.c](gnucash/gnome-utils/gnc-file.c)
- [gnucash/gnome-utils/gnc-file.h](gnucash/gnome-utils/gnc-file.h)
- [gnucash/gnome-utils/gnc-option-gtk-ui.cpp](gnucash/gnome-utils/gnc-option-gtk-ui.cpp)
- [gnucash/gnome-utils/gnc-option-gtk-ui.hpp](gnucash/gnome-utils/gnc-option-gtk-ui.hpp)
- [gnucash/gnome/business-gnome-utils.c](gnucash/gnome/business-gnome-utils.c)
- [gnucash/gnome/business-gnome-utils.h](gnucash/gnome/business-gnome-utils.h)
- [gnucash/gnome/business-options-gnome.cpp](gnucash/gnome/business-options-gnome.cpp)
- [gnucash/gnome/gnc-plugin-business.h](gnucash/gnome/gnc-plugin-business.h)
- [gnucash/gschemas/CMakeLists.txt](gnucash/gschemas/CMakeLists.txt)
- [gnucash/gschemas/org.gnucash.GnuCash.deprecated.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.deprecated.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.general.finance-quote.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.general.finance-quote.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.gschema.xml.in)
- [gnucash/gschemas/pref_transformations.xml](gnucash/gschemas/pref_transformations.xml)
- [gnucash/gtkbuilder/business-options-gnome.glade](gnucash/gtkbuilder/business-options-gnome.glade)
- [gnucash/gtkbuilder/dialog-file-access.glade](gnucash/gtkbuilder/dialog-file-access.glade)
- [gnucash/gtkbuilder/dialog-preferences.glade](gnucash/gtkbuilder/dialog-preferences.glade)
- [gnucash/import-export/aqb/gschemas/CMakeLists.txt](gnucash/import-export/aqb/gschemas/CMakeLists.txt)
- [gnucash/import-export/aqb/gschemas/pref_transformations.xml](gnucash/import-export/aqb/gschemas/pref_transformations.xml)
- [gnucash/import-export/ofx/gschemas/CMakeLists.txt](gnucash/import-export/ofx/gschemas/CMakeLists.txt)
- [gnucash/import-export/ofx/gschemas/pref_transformations.xml](gnucash/import-export/ofx/gschemas/pref_transformations.xml)
- [libgnucash/app-utils/gnc-gsettings.cpp](libgnucash/app-utils/gnc-gsettings.cpp)
- [libgnucash/app-utils/gnc-gsettings.h](libgnucash/app-utils/gnc-gsettings.h)
- [libgnucash/app-utils/gnc-prefs-utils.c](libgnucash/app-utils/gnc-prefs-utils.c)
- [libgnucash/app-utils/gnc-prefs-utils.h](libgnucash/app-utils/gnc-prefs-utils.h)
- [libgnucash/core-utils/gnc-prefs-p.h](libgnucash/core-utils/gnc-prefs-p.h)
- [libgnucash/core-utils/gnc-prefs.h](libgnucash/core-utils/gnc-prefs.h)
- [libgnucash/engine/gnc-option-impl.cpp](libgnucash/engine/gnc-option-impl.cpp)
- [libgnucash/engine/gnc-option-impl.hpp](libgnucash/engine/gnc-option-impl.hpp)
- [libgnucash/engine/gnc-option-uitype.hpp](libgnucash/engine/gnc-option-uitype.hpp)
- [libgnucash/engine/gnc-option.cpp](libgnucash/engine/gnc-option.cpp)
- [libgnucash/engine/gnc-option.hpp](libgnucash/engine/gnc-option.hpp)
- [libgnucash/engine/gnc-optiondb-impl.hpp](libgnucash/engine/gnc-optiondb-impl.hpp)
- [libgnucash/engine/gnc-optiondb.cpp](libgnucash/engine/gnc-optiondb.cpp)
- [libgnucash/engine/gnc-optiondb.h](libgnucash/engine/gnc-optiondb.h)
- [libgnucash/engine/gnc-optiondb.hpp](libgnucash/engine/gnc-optiondb.hpp)

</details>



This page documents GnuCash's options and preferences system, which provides a framework for storing, retrieving, and modifying settings across the application. The options system serves multiple purposes including managing user preferences, book properties, report parameters, and style sheet configurations.

The options system described here is primarily implemented in C++ with Scheme bindings for use in reports and style sheets. It provides both a programmatic API and user interface components for viewing and editing options.

## Core Architecture

The options system is built on a hierarchical structure of options organized into sections. Each option represents a single configurable setting with a specific type and UI representation.

```mermaid
classDiagram
    class GncOptionDB {
        +vector~GncOptionSection~ sections
        +register_option()
        +find_option()
        +save_to_kvp()
        +load_from_kvp()
        +foreach_section()
        +run_callbacks()
    }
    
    class GncOptionSection {
        +string name
        +vector~GncOption~ options
        +add_option()
        +find_option()
        +foreach_option()
    }
    
    class GncOption {
        +string section
        +string name
        +string doc_string
        +GncOptionUIType ui_type
        +get_value~T~()
        +set_value~T~()
        +set_ui_item()
        +is_changed()
    }
    
    class GncOptionUIItem {
        <<interface>>
        +set_ui_item_from_option()
        +set_option_from_ui_item()
        +set_selectable()
    }
    
    class GncOptionGtkUIItem {
        +GtkWidget* widget
        +get_widget()
        +set_widget()
    }
    
    GncOptionDB o-- GncOptionSection
    GncOptionSection o-- GncOption
    GncOption --> GncOptionUIItem
    GncOptionUIItem <|-- GncOptionGtkUIItem
```

Sources: [libgnucash/engine/gnc-option.hpp](), [libgnucash/engine/gnc-optiondb.hpp](), [libgnucash/engine/gnc-optiondb-impl.hpp](), [gnucash/gnome-utils/gnc-option-gtk-ui.hpp]()

### Key Components

1.  `GncOptionDB`: The main container that organizes options into sections and provides methods for storing and retrieving options.
2.  `GncOptionSection`: A collection of related options under a common section name (appears as a tab in the options dialog).
3.  `GncOption`: The fundamental building block representing a single setting with associated metadata.
4.  `GncOptionUIItem`: An abstract interface for the UI representation of an option.
5.  `GncOptionGtkUIItem`: The GTK-specific implementation of the UI interface, connecting options to GTK widgets.

## Option Types and UI Representation

GnuCash supports a wide range of option types, each with its own specialized UI representation:

| Option Type | UI Widget | Description |
|-------------|-----------|-------------|
| Boolean | Checkbox | For true/false settings |
| String | Text entry | For single-line text values |
| Text | Scrolled text view | For multi-line text values |
| Number Range | Spin button | For numeric values with min/max |
| Multichoice | Dropdown menu | For selecting from predefined options |
| Date | Date picker | For date selection (absolute or relative) |
| Color | Color selector | For choosing colors |
| Font | Font selector | For selecting fonts |
| Account List | Account tree | For selecting multiple accounts |
| Account Sel | Account dropdown | For selecting a single account |
| Currency | Currency selector | For selecting a currency |
| Commodity | Commodity selector | For selecting a commodity or security |
| Budget | Budget selector | For selecting a budget |
| Query | Query builder | For complex filtering |
| Business Types | Various | For business objects (customers, invoices, etc.) |

Sources: [gnucash/gnome-utils/gnc-option-gtk-ui.cpp](), [libgnucash/engine/gnc-option-uitype.hpp]()

## Options Dialog

The `GncOptionsDialog` provides the user interface for viewing and editing options. It presents options in a notebook with tabs for each section and appropriate widgets for each option type.

```mermaid
classDiagram
    class GncOptionsDialog {
        -GtkWidget* m_window
        -GtkWidget* m_notebook
        -GtkWidget* m_page_list
        -GtkButton* m_apply_button
        -GtkButton* m_ok_button
        -GtkButton* m_cancel_button
        -GtkButton* m_help_button
        -GncOptionDB* m_option_db
        +build_contents()
        +set_apply_cb()
        +set_help_cb()
        +set_close_cb()
        +call_apply_cb()
        +changed()
    }

    class GncOptionUIFactory {
        <<static>>
        -vector~WidgetCreateFunc~ s_registry
        +set_func(GncOptionUIType, WidgetCreateFunc)
        +create(GncOption&, GtkGrid*, int)
    }

    GncOptionsDialog --> GncOptionDB : uses
    GncOptionsDialog --> GncOptionUIFactory : creates widgets through
```

The dialog dynamically builds UI widgets for each option and handles user interaction, including:
- Displaying option values
- Capturing user changes
- Validating input
- Applying changes
- Providing reset functionality

Sources: [gnucash/gnome-utils/dialog-options.cpp]()

## Option Dialog Flow

The following diagram illustrates the flow of creating and displaying the options dialog:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dialog as "GncOptionsDialog"
    participant DB as "GncOptionDB"
    participant Factory as "GncOptionUIFactory"
    participant Option as "GncOption"
    participant Widget as "GtkWidget"
    
    App->>Dialog: "new GncOptionsDialog()"
    App->>Dialog: "build_contents(option_db)"
    Dialog->>DB: "foreach_section()"
    
    loop For each section
        DB-->>Dialog: "section"
        Dialog->>Dialog: "dialog_append_page()"
        Dialog->>Widget: "create notebook page"
        
        loop For each option in section
            DB-->>Option: "option"
            Dialog->>Factory: "create(option, page_box, row)"
            Factory->>Option: "set_ui_item()"
            Option->>Option: "set_ui_item_from_option()"
            Widget-->>Option: "widget signals connected"
        end
    end
    
    App->>Dialog: "gtk_widget_show()"
    
    Note over Widget: "User interacts with widgets"
    
    Widget->>Option: "gnc_option_changed_widget_cb()"
    Option->>Dialog: "dialog_changed_internal()"
    Dialog->>Widget: "enable Apply/OK buttons"
    
    Note over Widget: "User clicks Apply/OK"
    
    Widget->>Dialog: "dialog_apply_button_cb() or dialog_ok_button_cb()"
    Dialog->>Dialog: "call_apply_cb()"
    Dialog->>App: "apply_cb(data)"
```

Sources: [gnucash/gnome-utils/dialog-options.cpp:327-370](), [gnucash/gnome-utils/dialog-options.cpp:373-409]()

## Storage and Retrieval

GnuCash stores options in different ways depending on their purpose:

```mermaid
flowchart TD
    subgraph "Storage Methods"
        KVP["KVP Frames in QofBook"]
        STRING["Key-Value Strings"]
        PREFS["GSettings/GConf Preferences"]
    end
    
    subgraph "Option Types"
        BOOK["Book Options"]
        REPORT["Report Options"]
        APP["Application Preferences"]
    end
    
    BOOK -->|stored in| KVP
    REPORT -->|stored in| STRING
    APP -->|stored in| PREFS
    
    DB["GncOptionDB"] -->|save_to_kvp| KVP
    DB -->|save_to_key_value| STRING
    
    KVP -->|load_from_kvp| DB
    STRING -->|load_from_key_value| DB
```

Options can be:
1.  **Saved to KVP Frames**: Used for book/file options stored directly in the GnuCash file using `QofBook`'s key-value pairs. [libgnucash/engine/gnc-optiondb.cpp:465-516]()
2.  **Saved as Key-Value Strings**: Used for report options and style sheets. [libgnucash/engine/gnc-optiondb.cpp:564-623]()
3.  **Stored as Application Preferences**: Used for application-wide settings, primarily through GSettings.

### GSettings Schemas

Application preferences are managed using GSettings, which provides a standardized way to store and retrieve application settings. GnuCash defines several GSettings schemas, located in `gnucash/gschemas/`, to categorize and structure its preferences.

For example, `org.gnucash.GnuCash.gschema.xml.in` defines general application settings, while `org.gnucash.GnuCash.dialogs.gschema.xml` defines settings specific to dialogs. [gnucash/gschemas/CMakeLists.txt:2-21]()

The `gnc-gsettings.cpp` utility provides an interface to interact with the GSettings database. [libgnucash/app-utils/gnc-gsettings.cpp]() It handles schema lookup, key validation, and change notifications. [libgnucash/app-utils/gnc-gsettings.cpp:69-86]()

```mermaid
flowchart TD
    User["User Interface (GTK)"] -->|Modifies preferences| GSettingsAPI["GSettings API (glib)"]
    GSettingsAPI --> GSettingsDB["GSettings Database"]
    GSettingsDB -->|Reads/Writes XML schemas| GSchemaFiles["XML Schema Files (*.gschema.xml)"]
    GSchemaFiles -->|Compiled by glib-compile-schemas| GSchemaCompiled["gschemas.compiled"]
    
    GSettingsAPI -- "gnc_gsettings_get_settings_obj()" --> GSettingsObj["GSettings Object"]
    GSettingsObj -- "gnc_gsettings_register_cb()" --> ChangeNotification["Change Notification (Signals)"]
    ChangeNotification --> ApplicationLogic["Application Logic"]
```

Sources: [libgnucash/app-utils/gnc-gsettings.cpp](), [gnucash/gschemas/CMakeLists.txt]()

## Specialized Option Types

### Date Options

Date options are particularly sophisticated, supporting both absolute dates and relative dates (like "today", "one month ago", "start of current quarter").

The `GncOptionDateValue` class and `RelativeDatePeriod` enum provide this functionality:

```mermaid
classDiagram
    class GncOptionDateValue {
        +get_value() time64
        +get_period() RelativeDatePeriod
        +get_period_index() uint16_t
        +set_value(time64)
        +set_value(RelativeDatePeriod)
    }
    
    class RelativeDatePeriod {
        <<enumeration>>
        ABSOLUTE
        TODAY
        ONE_WEEK_AGO
        ONE_WEEK_AHEAD
        ONE_MONTH_AGO
        ONE_MONTH_AHEAD
        START_THIS_MONTH
        END_THIS_MONTH
        START_CURRENT_QUARTER
        END_CURRENT_QUARTER
        START_CAL_YEAR
        END_CAL_YEAR
        START_ACCOUNTING_PERIOD
        END_ACCOUNTING_PERIOD
    }
    
    GncOptionDateValue --> RelativeDatePeriod
```

In the UI, date options can be presented as:
- Absolute date pickers
- Relative date dropdowns
- Combined widgets allowing switching between absolute and relative dates

Sources: [libgnucash/engine/gnc-option-date.cpp](), [libgnucash/engine/gnc-option-date.hpp](), [gnucash/gnome-utils/gnc-option-gtk-ui.cpp:434-628]()

### Business-specific Options

GnuCash's business module adds specialized option types for business entities:

```mermaid
classDiagram
    class GncOptionUIType {
        <<enumeration>>
        CUSTOMER
        VENDOR
        EMPLOYEE
        JOB
        INVOICE
        TAX_TABLE
        INV_REPORT
    }
    
    class GncGtkOwnerUIItem {
        +set_ui_item_from_option()
        +set_option_from_ui_item()
    }
    
    class GncGtkInvoiceUIItem {
        +set_ui_item_from_option()
        +set_option_from_ui_item()
    }
    
    class GncGtkTaxTableUIItem {
        +set_ui_item_from_option()
        +set_option_from_ui_item()
    }
    
    GncOptionUIType <-- GncGtkOwnerUIItem
    GncOptionUIType <-- GncGtkInvoiceUIItem
    GncOptionUIType <-- GncGtkTaxTableUIItem
```

These options allow selecting business objects like customers, vendors, employees, jobs, invoices, and tax tables within the options system. The `business-options-gnome.cpp` file implements the GTK UI items for these types. [gnucash/gnome/business-options-gnome.cpp:66-105]()

Sources: [gnucash/gnome/business-options-gnome.cpp](), [gnucash/gnome/business-gnome-utils.c]()

## Scheme Integration

The options system is accessible from Scheme for use in reports and style sheets. Bindings are provided through:

1.  SWIG interface files that expose the C++ API to Scheme. [bindings/guile/gnc-optiondb.i]()
2.  Helper functions in Scheme that provide more idiomatic access. [bindings/guile/options.scm]()

```mermaid
flowchart TD
    subgraph "C++ Implementation"
        CPP_OPT["GncOption"]
        CPP_DB["GncOptionDB"]
    end
    
    subgraph "SWIG Interface"
        SWIG["gnc-optiondb.i"]
    end
    
    subgraph "Scheme API"
        SCM_FUNCS["options.scm functions"]
        SCM_REPORTS["Report code"]
    end
    
    CPP_OPT --> SWIG
    CPP_DB --> SWIG
    SWIG --> SCM_FUNCS
    SCM_FUNCS --> SCM_REPORTS
```

Key Scheme functions include:
-   `gnc:new-options`: Creates a new options database.
-   `gnc:lookup-option`: Finds an option by section and name.
-   `gnc:option-set-value`: Sets an option's value.
-   `gnc:options-for-each`: Iterates through all options.

Sources: [bindings/guile/gnc-optiondb.i](), [bindings/guile/options.scm]()

## Using the Options System

### Programmatically Creating Options

Here's how to create and use options programmatically:

1.  Create an options database:
    ```cpp
    auto options_db = std::make_unique<GncOptionDB>();
    ```

2.  Register options:
    ```cpp
    // Register a string option
    gnc_register_string_option(options_db.get(), "Section", "Option Name", 
                              "sort-tag", "Documentation string", "default value");

    // Register a boolean option
    gnc_register_simple_boolean_option(options_db.get(), "Section", "Option Name",
                                      "sort-tag", "Documentation string", true);
    ```

3.  Find and use options:
    ```cpp
    // Find an option
    auto option = options_db->find_option("Section", "Option Name");

    // Get an option's value
    auto value = option->get_value<std::string>();

    // Set an option's value
    option->set_value<std::string>("new value");
    ```

4.  Save options:
    ```cpp
    // Save to KVP
    options_db->save_to_kvp(book, true);

    // Save to string
    std::ostringstream oss;
    options_db->save_to_key_value(oss);
    ```

Sources: [libgnucash/engine/gnc-optiondb.cpp:628-711]()

### Displaying the Options Dialog

To present an options dialog to the user:

```cpp
// Create the dialog
auto dialog = new GncOptionsDialog(false, "Dialog Title", nullptr, parent_window);

// Connect callbacks
dialog->set_apply_cb([](GncOptionsDialog* dlg, gpointer data) {
    // Handle apply
}, data);

dialog->set_close_cb([](GncOptionsDialog* dlg, gpointer data) {
    // Handle close
}, data);

// Build and show the dialog
dialog->build_contents(options_db.get(), true);
```

Sources: [gnucash/gnome-utils/dialog-options.cpp:534-622]()

## Conclusion

The GnuCash options system provides a flexible, extensible framework for managing application settings across different contexts. It combines a powerful C++ backend with a user-friendly GTK interface and Scheme bindings for report customization. The system's design allows for a wide variety of option types and storage methods, making it suitable for preferences, book properties, and report parameters.

---

# Page: Account Tree and Business Dialogs

# Account Tree and Business Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-search/dialog-search.c](gnucash/gnome-search/dialog-search.c)
- [gnucash/gnome-search/dialog-search.h](gnucash/gnome-search/dialog-search.h)
- [gnucash/gnome-utils/assistant-xml-encoding.c](gnucash/gnome-utils/assistant-xml-encoding.c)
- [gnucash/gnome-utils/dialog-account.c](gnucash/gnome-utils/dialog-account.c)
- [gnucash/gnome-utils/dialog-account.h](gnucash/gnome-utils/dialog-account.h)
- [gnucash/gnome-utils/dialog-query-view.c](gnucash/gnome-utils/dialog-query-view.c)
- [gnucash/gnome-utils/dialog-query-view.h](gnucash/gnome-utils/dialog-query-view.h)
- [gnucash/gnome-utils/dialog-utils.c](gnucash/gnome-utils/dialog-utils.c)
- [gnucash/gnome-utils/dialog-utils.h](gnucash/gnome-utils/dialog-utils.h)
- [gnucash/gnome-utils/gnc-query-view.c](gnucash/gnome-utils/gnc-query-view.c)
- [gnucash/gnome-utils/gnc-query-view.h](gnucash/gnome-utils/gnc-query-view.h)
- [gnucash/gnome-utils/gnc-tree-model-account-types.c](gnucash/gnome-utils/gnc-tree-model-account-types.c)
- [gnucash/gnome-utils/gnc-tree-model-account-types.h](gnucash/gnome-utils/gnc-tree-model-account-types.h)
- [gnucash/gnome-utils/gnc-tree-model-account.c](gnucash/gnome-utils/gnc-tree-model-account.c)
- [gnucash/gnome-utils/gnc-tree-model-account.h](gnucash/gnome-utils/gnc-tree-model-account.h)
- [gnucash/gnome-utils/gnc-tree-model-commodity.c](gnucash/gnome-utils/gnc-tree-model-commodity.c)
- [gnucash/gnome-utils/gnc-tree-model-commodity.h](gnucash/gnome-utils/gnc-tree-model-commodity.h)
- [gnucash/gnome-utils/gnc-tree-model-owner.c](gnucash/gnome-utils/gnc-tree-model-owner.c)
- [gnucash/gnome-utils/gnc-tree-model-owner.h](gnucash/gnome-utils/gnc-tree-model-owner.h)
- [gnucash/gnome-utils/gnc-tree-model-price.c](gnucash/gnome-utils/gnc-tree-model-price.c)
- [gnucash/gnome-utils/gnc-tree-model-price.h](gnucash/gnome-utils/gnc-tree-model-price.h)
- [gnucash/gnome-utils/gnc-tree-view-account.c](gnucash/gnome-utils/gnc-tree-view-account.c)
- [gnucash/gnome-utils/make-gnc-warnings-c.xsl](gnucash/gnome-utils/make-gnc-warnings-c.xsl)
- [gnucash/gnome-utils/make-gnc-warnings-h.xsl](gnucash/gnome-utils/make-gnc-warnings-h.xsl)
- [gnucash/gnome-utils/search-param.c](gnucash/gnome-utils/search-param.c)
- [gnucash/gnome-utils/search-param.h](gnucash/gnome-utils/search-param.h)
- [gnucash/gnome-utils/window-main-summarybar.c](gnucash/gnome-utils/window-main-summarybar.c)
- [gnucash/gnome/assistant-acct-period.c](gnucash/gnome/assistant-acct-period.c)
- [gnucash/gnome/dialog-custom-report.c](gnucash/gnome/dialog-custom-report.c)
- [gnucash/gnome/dialog-customer.c](gnucash/gnome/dialog-customer.c)
- [gnucash/gnome/dialog-employee.c](gnucash/gnome/dialog-employee.c)
- [gnucash/gnome/dialog-find-transactions.c](gnucash/gnome/dialog-find-transactions.c)
- [gnucash/gnome/dialog-invoice.c](gnucash/gnome/dialog-invoice.c)
- [gnucash/gnome/dialog-job.c](gnucash/gnome/dialog-job.c)
- [gnucash/gnome/dialog-lot-viewer.c](gnucash/gnome/dialog-lot-viewer.c)
- [gnucash/gnome/dialog-order.c](gnucash/gnome/dialog-order.c)
- [gnucash/gnome/dialog-payment.c](gnucash/gnome/dialog-payment.c)
- [gnucash/gnome/dialog-sx-editor.c](gnucash/gnome/dialog-sx-editor.c)
- [gnucash/gnome/dialog-tax-info.c](gnucash/gnome/dialog-tax-info.c)
- [gnucash/gnome/dialog-vendor.c](gnucash/gnome/dialog-vendor.c)
- [gnucash/gnome/gnc-budget-view.c](gnucash/gnome/gnc-budget-view.c)
- [gnucash/gnome/gnc-budget-view.h](gnucash/gnome/gnc-budget-view.h)
- [gnucash/gnome/gnc-plugin-page-account-tree.cpp](gnucash/gnome/gnc-plugin-page-account-tree.cpp)
- [gnucash/gnome/gnc-plugin-page-invoice.cpp](gnucash/gnome/gnc-plugin-page-invoice.cpp)
- [gnucash/gnome/reconcile-view.c](gnucash/gnome/reconcile-view.c)
- [gnucash/gnome/reconcile-view.h](gnucash/gnome/reconcile-view.h)
- [gnucash/gnome/window-reconcile.cpp](gnucash/gnome/window-reconcile.cpp)
- [gnucash/gnome/window-reconcile.h](gnucash/gnome/window-reconcile.h)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.business.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.business.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.commodities.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.commodities.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.export.csv.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.export.csv.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.gschema.xml.in)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.reconcile.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.reconcile.gschema.xml.in)
- [gnucash/gtkbuilder/dialog-custom-report.glade](gnucash/gtkbuilder/dialog-custom-report.glade)
- [gnucash/gtkbuilder/dialog-order.glade](gnucash/gtkbuilder/dialog-order.glade)
- [gnucash/gtkbuilder/dialog-payment.glade](gnucash/gtkbuilder/dialog-payment.glade)
- [gnucash/gtkbuilder/dialog-search.glade](gnucash/gtkbuilder/dialog-search.glade)
- [gnucash/gtkbuilder/dialog-tax-info.glade](gnucash/gtkbuilder/dialog-tax-info.glade)
- [gnucash/import-export/csv-exp/assistant-csv-export.c](gnucash/import-export/csv-exp/assistant-csv-export.c)
- [gnucash/import-export/csv-exp/assistant-csv-export.h](gnucash/import-export/csv-exp/assistant-csv-export.h)
- [gnucash/register/ledger-core/gnc-ledger-display.c](gnucash/register/ledger-core/gnc-ledger-display.c)
- [gnucash/register/ledger-core/gnc-ledger-display.h](gnucash/register/ledger-core/gnc-ledger-display.h)
- [libgnucash/engine/ScrubBusiness.c](libgnucash/engine/ScrubBusiness.c)
- [libgnucash/engine/gncOwner.c](libgnucash/engine/gncOwner.c)
- [libgnucash/engine/gncOwner.h](libgnucash/engine/gncOwner.h)
- [libgnucash/engine/test/utest-Invoice.c](libgnucash/engine/test/utest-Invoice.c)

</details>



This page details the implementation of several key user interface components in GnuCash: the account tree view and its underlying model, the account dialog for creating and editing accounts, various dialogs for managing business entities (customers, vendors, employees, invoices, payments), the reconciliation window, and the budget view. It covers their structure, data flow, and interactions within the GTK-based UI.

## Account Tree View and Model

The account tree is a central component of GnuCash's UI, providing a hierarchical display of all accounts. It is implemented using GTK's `GtkTreeView` and a custom `GtkTreeModel`.

### `GncTreeViewAccount`

The `GncTreeViewAccount` widget [gnucash/gnome-utils/gnc-tree-view-account.c:96-120]() is a specialized `GtkTreeView` designed to display GnuCash accounts. It extends `GncTreeView` and provides functionalities specific to account display, such as filtering and column management.

Key aspects of `GncTreeViewAccount`:
*   **Initialization**: `gnc_tree_view_account_init` [gnucash/gnome-utils/gnc-tree-view-account.c:160-168]() registers a callback for `GNC_PREF_ACCOUNT_COLOR` to update account colors based on user preferences.
*   **Column Management**: Functions like `gtva_update_column_names` [gnucash/gnome-utils/gnc-tree-view-account.c:65]() are responsible for setting up and updating the columns displayed in the tree view, which can include account name, code, description, and various balance reports.
*   **Filtering**: It supports filtering accounts using a `gnc_tree_view_account_filter_func` [gnucash/gnome-utils/gnc-tree-view-account.c:104]() to control which accounts are visible.
*   **Tooltips**: `gnc_tree_view_tooltip_cb` [gnucash/gnome-utils/gnc-tree-view-account.c:93-95]() provides tooltips for account descriptions that are too long to fit in their column.

### `GncTreeModelAccount`

The `GncTreeModelAccount` [gnucash/gnome-utils/gnc-tree-model-account.c:94-105]() is the `GtkTreeModel` implementation that provides data to the `GncTreeViewAccount`. It represents the hierarchical structure of GnuCash accounts.

Key aspects of `GncTreeModelAccount`:
*   **Data Source**: It holds a `QofBook` and a root `Account` [gnucash/gnome-utils/gnc-tree-model-account.c:99-100]() from which it builds the tree structure.
*   **GtkTreeModel Interface**: It implements the `GtkTreeModelIface` [gnucash/gnome-utils/gnc-tree-model-account.c:56]() functions such as `gnc_tree_model_account_get_iter`, `gnc_tree_model_account_get_path`, and `gnc_tree_model_account_get_value` to allow the `GtkTreeView` to navigate and retrieve data.
*   **Event Handling**: It registers an event handler `gnc_tree_model_account_event_handler` [gnucash/gnome-utils/gnc-tree-model-account.c:88-91]() with the `QofBook` to respond to changes in account data, ensuring the view is updated dynamically.
*   **Negative Number Coloring**: It manages the color used for displaying negative numbers in account balances, configurable via `GNC_PREF_NEGATIVE_IN_RED` [gnucash/gnome-utils/gnc-tree-model-account.c:137](). The `gnc_tree_model_account_update_color` function [gnucash/gnome-utils/gnc-tree-model-account.c:124-146]() updates this setting across all instances.

### Account Tree View and Model Interaction

The `GncTreeViewAccount` and `GncTreeModelAccount` work together to display the account hierarchy. The view requests data from the model, and the model provides it, reflecting changes in the underlying `QofBook`.

```mermaid
graph TD
    subgraph "GnuCash UI"
        A[GncTreeViewAccount] --> B[GncTreeModelAccount]
        B --> C[Account (QofBook)]
    end

    subgraph "Account Dialog"
        D[AccountWindow] --> C
    end

    subgraph "Preferences"
        E[GSettings] --> B
        E --> A
    end

    A -- "Requests data (iter, path, value)" --> B
    B -- "Provides account data" --> A
    D -- "Creates/Modifies Account" --> C
    C -- "Notifies model of changes" --> B
    B -- "Emits GtkTreeModel signals" --> A
    E -- "Updates display preferences (e.g., colors)" --> A
    E -- "Updates model preferences (e.g., negative color)" --> B
```
**Diagram: Account Tree View and Model Interaction**

Sources:
*   [gnucash/gnome-utils/gnc-tree-view-account.c:96-120]()
*   [gnucash/gnome-utils/gnc-tree-view-account.c:160-168]()
*   [gnucash/gnome-utils/gnc-tree-view-account.c:65]()
*   [gnucash/gnome-utils/gnc-tree-view-account.c:104]()
*   [gnucash/gnome-utils/gnc-tree-view-account.c:93-95]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:94-105]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:99-100]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:56]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:88-91]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:137]()
*   [gnucash/gnome-utils/gnc-tree-model-account.c:124-146]()

## Account Dialog

The account dialog, implemented by `dialog-account.c`, allows users to create new accounts or edit existing ones.

### `AccountWindow` Structure

The `AccountWindow` struct [gnucash/gnome-utils/dialog-account.c:75-135]() holds all the necessary widgets and data for the account dialog.

Key fields include:
*   `dialog`: The main `GtkWidget` for the dialog.
*   `dialog_type`: An `AccountDialogType` enum [gnucash/gnome-utils/dialog-account.c:70-72]() indicating whether it's a `NEW_ACCOUNT` or `EDIT_ACCOUNT`.
*   `account`: The `GncGUID` of the account being edited, or `NULL` for a new account.
*   `created_account`: A pointer to the `Account` object created or modified.
*   `name_entry`, `description_entry`, `code_entry`: `GtkWidget`s for basic account information.
*   `commodity_edit`: A widget for selecting the account's commodity.
*   `type_combo`: A `GtkWidget` for selecting the account type (e.g., Bank, Cash, Expense).
*   `parent_tree`: A `GtkTreeView` to select the parent account.
*   `opening_balance_edit`, `opening_balance_date_edit`: Widgets for setting the initial balance and date.
*   `tax_related_button`, `placeholder_button`, `hidden_button`, `auto_interest_button`: Checkboxes for various account properties.

### Functionality

*   **Creation/Editing**: `gnc_dialog_account_new` [gnucash/gnome-utils/dialog-account.c:220-222]() and `gnc_dialog_account_edit` [gnucash/gnome-utils/dialog-account.c:230-232]() are the entry points for creating new accounts and editing existing ones, respectively.
*   **Input Validation**: Callbacks like `gnc_account_name_changed_cb` [gnucash/gnome-utils/dialog-account.c:168]() and `gnc_account_name_insert_text_cb` [gnucash/gnome-utils/dialog-account.c:170-174]() handle user input and ensure data integrity.
*   **Parent Account Selection**: The `parent_tree` allows users to select a parent account, and `gnc_account_parent_changed_cb` [gnucash/gnome-utils/dialog-account.c:167]() updates the dialog based on the selection.
*   **Commodity Selection**: The `commodity_edit` widget, often a `GncCommodityEdit`, allows users to choose the currency or security for the account.
*   **Renumbering**: The `RenumberDialog` [gnucash/gnome-utils/dialog-account.c:137-148]() handles renumbering of child accounts, with callbacks like `gnc_account_renumber_prefix_changed_cb` [gnucash/gnome-utils/dialog-account.c:160]() updating the preview.
*   **Persistence**: Changes made in the dialog are applied to the `QofBook` when the user confirms, creating or modifying `Account` objects.

```mermaid
graph TD
    subgraph "Account Dialog (dialog-account.c)"
        AW[AccountWindow]
        AW -- "Contains" --> NameEntry[GtkEntry "Name"]
        AW -- "Contains" --> DescEntry[GtkEntry "Description"]
        AW -- "Contains" --> CodeEntry[GtkEntry "Code"]
        AW -- "Contains" --> TypeCombo[GtkComboBox "Account Type"]
        AW -- "Contains" --> ParentTree[GncTreeViewAccount "Parent Account"]
        AW -- "Contains" --> CommodityEdit[GncCommodityEdit "Currency/Security"]
        AW -- "Contains" --> OpeningBalanceEdit[GNCAmountEdit "Opening Balance"]
        AW -- "Contains" --> TaxRelatedBtn[GtkCheckButton "Tax Related"]
        AW -- "Contains" --> PlaceholderBtn[GtkCheckButton "Placeholder"]
        AW -- "Contains" --> HiddenBtn[GtkCheckButton "Hidden"]
        AW -- "Contains" --> AutoInterestBtn[GtkCheckButton "Auto Interest"]

        NameEntry -- "Text Changed" --> AW_NameChanged[gnc_account_name_changed_cb]
        ParentTree -- "Selection Changed" --> AW_ParentChanged[gnc_account_parent_changed_cb]
        TypeCombo -- "Selection Changed" --> AW_TypeChanged[Update UI based on type]
        AW -- "OK/Apply" --> SaveAccount[Save Account to QofBook]
        AW -- "Cancel" --> DiscardChanges[Discard Changes]
    end

    subgraph "Core Engine"
        QofBook[QofBook]
        Account[Account Object]
    end

    SaveAccount --> Account
    Account --> QofBook
    ParentTree --> Account
    TypeCombo --> Account
    CommodityEdit --> Account
```
**Diagram: Account Dialog Data Flow**

Sources:
*   [gnucash/gnome-utils/dialog-account.c:75-135]()
*   [gnucash/gnome-utils/dialog-account.c:70-72]()
*   [gnucash/gnome-utils/dialog-account.c:220-222]()
*   [gnucash/gnome-utils/dialog-account.c:230-232]()
*   [gnucash/gnome-utils/dialog-account.c:168]()
*   [gnucash/gnome-utils/dialog-account.c:170-174]()
*   [gnucash/gnome-utils/dialog-account.c:167]()
*   [gnucash/gnome-utils/dialog-account.c:137-148]()
*   [gnucash/gnome-utils/dialog-account.c:160]()

## Business Entity Dialogs

GnuCash includes a suite of dialogs for managing business-related entities such as customers, vendors, employees, invoices, and payments. These dialogs interact with the `gncOwner` and `gncInvoice` core objects.

### Customer, Vendor, Employee Dialogs

These dialogs (`dialog-customer.c`, `dialog-vendor.c`, `dialog-employee.c`) share a similar structure for managing `GncOwner` objects. A `GncOwner` [libgnucash/engine/gncOwner.c]() represents a business contact.

*   **Common Structure**: They typically use a `GtkBuilder` to load their UI from a `.glade` file (e.g., `dialog-customer.glade`, `dialog-vendor.glade`, `dialog-employee.glade`).
*   **Data Fields**: Include fields for name, address, contact information, and potentially default accounts or payment terms.
*   **`GncOwner` Object**: Each dialog manipulates a `GncOwner` object, which is then saved to the `QofBook`.

### Invoice Dialog (`dialog-invoice.c`)

The invoice dialog is a complex UI for creating, viewing, and editing invoices and bills. It's implemented in `dialog-invoice.c`.

*   **`_invoice_window` Structure**: This structure [gnucash/gnome/dialog-invoice.c:139-218]() holds all the widgets and data for the invoice dialog. It can function as a standalone dialog or an embedded page.
*   **Invoice Types**: The `InvoiceDialogType` enum [gnucash/gnome/dialog-invoice.c:109]() distinguishes between `NEW_INVOICE`, `MOD_INVOICE`, `EDIT_INVOICE`, `VIEW_INVOICE`, and `DUP_INVOICE`.
*   **Widgets**: Includes fields for invoice ID, notes, dates (opened, posted), active status, associated customer/vendor/job, billing ID, and payment terms (`GncBillTerm`). It also has summary labels for total, cash, charge, subtotal, and tax.
*   **Register Integration**: It embeds a `GnucashRegister` [gnucash/gnome/dialog-invoice.c:194]() (or `GncEntryLedger` [gnucash/gnome/dialog-invoice.c:195]()) for entering invoice line items (splits).
*   **Callbacks**: Numerous callbacks handle user interactions, such as `gnc_invoice_window_ok_cb` [gnucash/gnome/dialog-invoice.c:95]() for saving, `gnc_invoice_type_toggled_cb` [gnucash/gnome/dialog-invoice.c:98]() for changing invoice type, and `gnc_invoice_terms_changed_cb` [gnucash/gnome/dialog-invoice.c:100]() for updating payment terms.
*   **Document Links**: Supports linking external documents via `dialog-doclink.c`.

### Payment Dialog (`dialog-payment.c`)

The payment dialog is used to process payments for invoices or bills. It's implemented in `dialog-payment.c`.

*   **`_payment_window` Structure**: This structure [gnucash/gnome/dialog-payment.c:85-119]() contains widgets for payment details.
*   **Widgets**: Includes fields for payment number, memo, posting account, owner (customer/vendor), amount (debit/credit), and date. It also displays a list of documents (invoices/bills) to be paid.
*   **`GncOwner` and `Account`**: It interacts with `GncOwner` objects to identify the payer/payee and `Account` objects for posting the payment.
*   **Callbacks**: `gnc_payment_ok_cb` [gnucash/gnome/dialog-payment.c:202]() processes the payment, creating or modifying transactions. `gnc_payment_dialog_owner_changed_cb` [gnucash/gnome/dialog-payment.c:198]() and `gnc_payment_dialog_post_to_changed_cb` [gnucash/gnome/dialog-payment.c:199]() update the UI based on selections.
*   **Check Printing**: Includes an option to print a check.

```mermaid
graph TD
    subgraph "Business Dialogs"
        CustDialog[dialog-customer.c] --> GncOwner[GncOwner Object]
        VendDialog[dialog-vendor.c] --> GncOwner
        EmpDialog[dialog-employee.c] --> GncOwner

        InvDialog[dialog-invoice.c]
        InvDialog -- "Manages" --> GncInvoice[GncInvoice Object]
        InvDialog -- "Uses" --> GncOwner
        InvDialog -- "Embeds" --> GncEntryLedger[GncEntryLedger (for splits)]
        InvDialog -- "Uses" --> GncBillTerm[GncBillTerm Object]

        PayDialog[dialog-payment.c]
        PayDialog -- "Processes" --> GncInvoice
        PayDialog -- "Uses" --> GncOwner
        PayDialog -- "Posts to" --> Account[Account Object]
        PayDialog -- "Creates" --> Transaction[Transaction Object]
    end

    subgraph "Core Engine"
        QofBook[QofBook]
    end

    GncOwner --> QofBook
    GncInvoice --> QofBook
    Account --> QofBook
    Transaction --> QofBook
```
**Diagram: Business Entity Dialogs Overview**

Sources:
*   [libgnucash/engine/gncOwner.c]()
*   [gnucash/gnome/dialog-invoice.c:139-218]()
*   [gnucash/gnome/dialog-invoice.c:109]()
*   [gnucash/gnome/dialog-invoice.c:194]()
*   [gnucash/gnome/dialog-invoice.c:195]()
*   [gnucash/gnome/dialog-invoice.c:95]()
*   [gnucash/gnome/dialog-invoice.c:98]()
*   [gnucash/gnome/dialog-invoice.c:100]()
*   [gnucash/gnome/dialog-payment.c:85-119]()
*   [gnucash/gnome/dialog-payment.c:202]()
*   [gnucash/gnome/dialog-payment.c:198]()
*   [gnucash/gnome/dialog-payment.c:199]()

## Reconcile Window

The reconciliation window (`window-reconcile.cpp`) is used to reconcile an account's transactions against a bank statement.

### `RecnWindow` Structure

The `_RecnWindow` struct [gnucash/gnome/window-reconcile.cpp:76-112]() holds the state and widgets for the reconciliation process.

Key fields:
*   `account`: The `GncGUID` of the account being reconciled.
*   `new_ending`: The ending balance from the statement.
*   `statement_date`: The date of the statement.
*   `window`: The main `GtkWidget` for the reconciliation window.
*   `starting`, `ending`, `recn_date`, `reconciled`, `difference`: `GtkWidget`s displaying various balance figures and the statement date.
*   `total_debit`, `total_credit`: Displays the total reconciled debits and credits.
*   `autoclear_splits`, `initially_cleared_splits`: Vectors of splits for managing auto-cleared and initially cleared transactions.

### Functionality

*   **Initialization**: The reconciliation process starts with `gnc_reconcile_window_new` [gnucash/gnome/window-reconcile.cpp:200-202](), which prompts for the ending balance and statement date.
*   **Transaction Display**: It uses a `GNCReconcileView` [gnucash/gnome/reconcile-view.c:79]() (a specialized `GNCQueryView`) to display transactions related to the account.
*   **Reconciliation Status**: Users toggle the reconciliation status of individual transactions.
*   **Balance Calculation**: `recnRecalculateBalance` [gnucash/gnome/window-reconcile.cpp:141]() updates the displayed reconciled balance and difference as transactions are marked.
*   **Actions**: Buttons for "Auto-Clear" (`recnAutoClearCB` [gnucash/gnome/window-reconcile.cpp:147]()), "Finish" (`recnFinishCB` [gnucash/gnome/window-reconcile.cpp:148]()), "Postpone" (`recnPostponeCB` [gnucash/gnome/window-reconcile.cpp:149]()), and "Cancel" (`recnCancelCB` [gnucash/gnome/window-reconcile.cpp:150]()) manage the reconciliation workflow.
*   **Interest Transfer**: The `startRecnWindowData` [gnucash/gnome/window-reconcile.cpp:120-138]() structure and `gnc_start_recn_interest_clicked_cb` [gnucash/gnome/window-reconcile.cpp:154]() support transferring interest during reconciliation.

Sources:
*   [gnucash/gnome/window-reconcile.cpp:76-112]()
*   [gnucash/gnome/window-reconcile.cpp:200-202]()
*   [gnucash/gnome/reconcile-view.c:79]()
*   [gnucash/gnome/window-reconcile.cpp:141]()
*   [gnucash/gnome/window-reconcile.cpp:147]()
*   [gnucash/gnome/window-reconcile.cpp:148]()
*   [gnucash/gnome/window-reconcile.cpp:149]()
*   [gnucash/gnome/window-reconcile.cpp:150]()
*   [gnucash/gnome/window-reconcile.cpp:120-138]()
*   [gnucash/gnome/window-reconcile.cpp:154]()

## Budget View

The budget view (`gnc-budget-view.c`) provides a graphical display and editing interface for budgets.

### `GncBudgetView` Structure

The `_GncBudgetViewPrivate` struct [gnucash/gnome/gnc-budget-view.c:156-176]() holds the internal state and widgets for the budget view.

Key fields:
*   `tree_view`: A `GtkTreeView` to display the detailed budget estimates per account and period.
*   `totals_tree_view`: A separate `GtkTreeView` to display summary totals (income, expenses, assets/liabilities/equity, remainder).
*   `budget`: A pointer to the `GncBudget` object being displayed.
*   `key`: The `GncGUID` of the budget.
*   `period_col_list`, `totals_col_list`: Lists of columns, which vary based on the budget's periodicity.
*   `rootAcct`: The root account for the budget display.
*   `show_account_code`, `show_account_desc`: Flags to control display options.

### Functionality

*   **Creation**: `gnc_budget_view_new` [gnucash/gnome/gnc-budget-view.c:188-191]() creates a new budget view for a given `GncBudget` and an `AccountFilterDialog`.
*   **Display**: The `tree_view` displays budget estimates for each account across different periods. The `totals_tree_view` provides a summary.
*   **Data Retrieval**: `gbv_get_accumulated_budget_amount` [gnucash/gnome/gnc-budget-view.c:137-138]() calculates the accumulated budget amount for a given account and period.
*   **User Interaction**: Callbacks like `gbv_key_press_cb` [gnucash/gnome/gnc-budget-view.c:123-124]() and `gbv_row_activated_cb` [gnucash/gnome/gnc-budget-view.c:125-126]() handle keyboard input and row activation, potentially opening an editor for budget estimates.
*   **Dynamic Columns**: The number and type of columns in the `tree_view` are dynamically generated based on the budget's periods.
*   **Tooltips**: `query_tooltip_tree_view_cb` [gnucash/gnome/gnc-budget-view.c:127-130]() provides tooltips for budget cells.

Sources:
*   [gnucash/gnome/gnc-budget-view.c:156-176]()
*   [gnucash/gnome/gnc-budget-view.c:188-191]()
*   [gnucash/gnome/gnc-budget-view.c:137-138]()
*   [gnucash/gnome/gnc-budget-view.c:123-124]()
*   [gnucash/gnome/gnc-budget-view.c:125-126]()
*   [gnucash/gnome/gnc-budget-view.c:127-130]()

---

# Page: Scheduled Transactions and Calendar

# Scheduled Transactions and Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/gnc-dense-cal-model.c](gnucash/gnome-utils/gnc-dense-cal-model.c)
- [gnucash/gnome-utils/gnc-dense-cal-model.h](gnucash/gnome-utils/gnc-dense-cal-model.h)
- [gnucash/gnome-utils/gnc-dense-cal-store.c](gnucash/gnome-utils/gnc-dense-cal-store.c)
- [gnucash/gnome-utils/gnc-dense-cal-store.h](gnucash/gnome-utils/gnc-dense-cal-store.h)
- [gnucash/gnome-utils/gnc-dense-cal.c](gnucash/gnome-utils/gnc-dense-cal.c)
- [gnucash/gnome-utils/gnc-dense-cal.h](gnucash/gnome-utils/gnc-dense-cal.h)
- [gnucash/gnome-utils/gnc-gnome-utils.c](gnucash/gnome-utils/gnc-gnome-utils.c)
- [gnucash/gnome-utils/gnc-gnome-utils.h](gnucash/gnome-utils/gnc-gnome-utils.h)
- [gnucash/gnome-utils/gnc-sx-instance-dense-cal-adapter.c](gnucash/gnome-utils/gnc-sx-instance-dense-cal-adapter.c)
- [gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.c](gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.c)
- [gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.h](gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.h)
- [gnucash/gnome-utils/gnc-tree-view-commodity.c](gnucash/gnome-utils/gnc-tree-view-commodity.c)
- [gnucash/gnome-utils/gnc-tree-view-owner.c](gnucash/gnome-utils/gnc-tree-view-owner.c)
- [gnucash/gnome-utils/gnc-tree-view-price.c](gnucash/gnome-utils/gnc-tree-view-price.c)
- [gnucash/gnome-utils/gnc-tree-view-sx-list.c](gnucash/gnome-utils/gnc-tree-view-sx-list.c)
- [gnucash/gnome/dialog-commodities.cpp](gnucash/gnome/dialog-commodities.cpp)
- [gnucash/gnome/dialog-sx-since-last-run.c](gnucash/gnome/dialog-sx-since-last-run.c)
- [gnucash/gnome/dialog-sx-since-last-run.h](gnucash/gnome/dialog-sx-since-last-run.h)
- [gnucash/gnome/gnc-plugin-page-sx-list.cpp](gnucash/gnome/gnc-plugin-page-sx-list.cpp)
- [gnucash/gnome/gnc-plugin-page-sx-list.h](gnucash/gnome/gnc-plugin-page-sx-list.h)
- [gnucash/gschemas/org.gnucash.GnuCash.dialogs.sxs.gschema.xml.in](gnucash/gschemas/org.gnucash.GnuCash.dialogs.sxs.gschema.xml.in)
- [gnucash/register/register-gnome/gnucash-date-picker.c](gnucash/register/register-gnome/gnucash-date-picker.c)
- [gnucash/ui/gnc-plugin-page-sx-list.ui](gnucash/ui/gnc-plugin-page-sx-list.ui)
- [libgnucash/app-utils/gnc-sx-instance-model.c](libgnucash/app-utils/gnc-sx-instance-model.c)
- [libgnucash/app-utils/gnc-sx-instance-model.h](libgnucash/app-utils/gnc-sx-instance-model.h)

</details>



This page documents GnuCash's Scheduled Transaction (SX) system, including the `GncDenseCal` calendar widget, the `GncSxInstanceModel` for managing scheduled transaction instances, the "Since Last Run" dialog for processing pending transactions, and the Scheduled Transaction editor.

## Scheduled Transaction Overview

GnuCash provides a robust system for managing recurring transactions. These "Scheduled Transactions" (SX) allow users to define templates for transactions that occur at regular intervals. The system automatically generates instances of these transactions based on their schedule.

The core components of the SX system include:
*   **Scheduled Transaction Editor**: A dialog for creating and modifying scheduled transaction templates.
*   **Scheduled Transaction List**: A plugin page (`GncPluginPageSxList`) that displays all scheduled transactions and their upcoming instances.
*   **Dense Calendar Widget**: A custom calendar (`GncDenseCal`) used within the SX list to visualize scheduled transaction dates.
*   **SX Instance Model**: A data model (`GncSxInstanceModel`) that generates and manages instances of scheduled transactions.
*   **Since Last Run Dialog**: A dialog (`GncSxSinceLastRunDialog`) that appears on file open to process scheduled transactions that are due.

Sources:
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:40-43]()

## Dense Calendar Widget

The `GncDenseCal` widget [gnucash/gnome-utils/gnc-dense-cal.h:35]() is a custom GTK widget designed to display a calendar with "dense" markings, indicating days with scheduled events. It's used in the Scheduled Transactions plugin page to visually represent when transactions are due.

The calendar can display multiple months and columns of months, configured via `gnc_dense_cal_set_num_months()` [gnucash/gnome-utils/gnc-dense-cal.h:50]() and `gnc_dense_cal_set_months_per_col()` [gnucash/gnome-utils/gnc-dense-cal.h:54](). It supports marking specific dates with custom tags and information, which is crucial for highlighting scheduled transaction dates.

### `GncDenseCal` Structure and Functionality

The `_GncDenseCal` structure [gnucash/gnome-utils/gnc-dense-cal.c:152-184]() holds various properties for the calendar's display and state:
*   `cal_drawing_area`: The `GtkDrawingArea` where the calendar is rendered.
*   `surface`: A `cairo_surface_t` used for off-screen rendering to optimize drawing.
*   `x_scale`, `y_scale`: Scaling factors for day and week dimensions.
*   `numMonths`, `monthsPerCol`: Configuration for the number of months displayed and their layout.
*   `month`, `year`: The currently displayed month and year.
*   `showPopup`, `transPopup`: Used for displaying a popup window with details on hover.

Key functions for `GncDenseCal` include:
*   `gnc_dense_cal_new_with_model()` [gnucash/gnome-utils/gnc-dense-cal.h:38](): Creates a new calendar instance, optionally with a `GncDenseCalModel`.
*   `gnc_dense_cal_set_model()` [gnucash/gnome-utils/gnc-dense-cal.h:40](): Associates a `GncDenseCalModel` with the calendar, which provides the data to be displayed.
*   `gnc_dense_cal_draw()` [gnucash/gnome-utils/gnc-dense-cal.c:83](): The main drawing function, responsible for rendering the calendar grid and markings. It uses a `cairo_t` context.
*   `gdc_mark_add()` [gnucash/gnome-utils/gnc-dense-cal.c:139](): Adds a set of marks to the calendar for specific dates.
*   `gdc_mark_remove()` [gnucash/gnome-utils/gnc-dense-cal.c:140](): Removes a set of marks by tag.
*   `gnc_dense_cal_motion_notify()` [gnucash/gnome-utils/gnc-dense-cal.c:92](): Handles mouse motion events, typically used for displaying hover information.
*   `gnc_dense_cal_button_press()` [gnucash/gnome-utils/gnc-dense-cal.c:94](): Handles mouse clicks, allowing interaction with marked dates.

### `GncDenseCalModel`

The `GncDenseCalModel` [gnucash/gnome-utils/gnc-dense-cal-model.h]() is an abstract interface that `GncDenseCal` uses to retrieve data for display. It defines methods for:
*   `gdc_model_get_num_marks()`: Returns the number of marks for a given date.
*   `gdc_model_get_mark_info()`: Retrieves information about a specific mark.
*   `gdc_model_get_mark_tag()`: Gets the tag associated with a mark.

The `GncSxInstanceDenseCalAdapter` [gnucash/gnome-utils/gnc-sx-instance-dense-cal-adapter.c]() implements `GncDenseCalModel` to provide scheduled transaction instance data to the `GncDenseCal` widget.

#### Dense Calendar Widget Architecture

```mermaid
graph TD
    A[GncDenseCal] --> B[GtkDrawingArea "cal_drawing_area"]
    A --> C[GtkComboBox "view_options"]
    A -- "Uses" --> D[GncDenseCalModel]
    D -- "Implemented by" --> E[GncSxInstanceDenseCalAdapter]
    E -- "Retrieves data from" --> F[GncSxInstanceModel]

    subgraph GncDenseCal Internals
        A -- "Renders to" --> G[cairo_surface_t "surface"]
        A -- "Handles events" --> H[gnc_dense_cal_motion_notify]
        A -- "Handles events" --> I[gnc_dense_cal_button_press]
        A -- "Manages marks" --> J[gdc_mark_add]
        A -- "Manages marks" --> K[gdc_mark_remove]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
*   [gnucash/gnome-utils/gnc-dense-cal.c:152-184]()
*   [gnucash/gnome-utils/gnc-dense-cal.h:35]()
*   [gnucash/gnome-utils/gnc-dense-cal.h:38]()
*   [gnucash/gnome-utils/gnc-dense-cal.h:40]()
*   [gnucash/gnome-utils/gnc-dense-cal.h:50]()
*   [gnucash/gnome-utils/gnc-dense-cal.h:54]()
*   [gnucash/gnome-utils/gnc-dense-cal.c:83]()
*   [gnucash/gnome-utils/gnc-dense-cal.c:92]()
*   [gnucash/gnome-utils/gnc-dense-cal.c:94]()
*   [gnucash/gnome-utils/gnc-dense-cal.c:139]()
*   [gnucash/gnome-utils/gnc-dense-cal.c:140]()
*   [gnucash/gnome-utils/gnc-dense-cal-model.h]()
*   [gnucash/gnome-utils/gnc-sx-instance-dense-cal-adapter.c]()

## Scheduled Transaction Instance Model

The `GncSxInstanceModel` [libgnucash/app-utils/gnc-sx-instance-model.h]() is a crucial component that manages the generation and state of individual instances of scheduled transactions. It doesn't store the actual transactions but rather represents potential or generated transactions based on `SchedXaction` templates.

### Core Data Structures

*   `_GncSxInstanceModel` [libgnucash/app-utils/gnc-sx-instance-model.c:75-83]():
    *   `range_end`: The end date for which instances are generated.
    *   `include_disabled`: Flag to include disabled scheduled transactions.
    *   `sx_instance_list`: A `GList` of `GncSxInstance` objects.
*   `GncSxInstance`: Represents a single instance of a scheduled transaction. It holds:
    *   A pointer to the parent `SchedXaction`.
    *   The `GDate` for which this instance is scheduled.
    *   `GncSxInstanceState`: The current state of the instance (e.g., `GNC_SX_INSTANCE_STATE_PENDING`, `GNC_SX_INSTANCE_STATE_CREATED`).
    *   A `GHashTable` of `GncSxVariable` objects, which store calculated values for the instance (e.g., amounts, descriptions).
*   `GncSxVariable`: Represents a variable within a scheduled transaction instance, typically holding a `gnc_numeric` value.

### Key Functionality

*   **Instance Generation**: The model generates `GncSxInstance` objects based on `SchedXaction` definitions and a specified date range. This involves calculating the next due dates and populating variables.
*   **Variable Parsing**: Scheduled transactions can include formulas for amounts. `gnc_sx_instance_get_variables_for_parser()` [libgnucash/app-utils/gnc-sx-instance-model.c:224]() extracts these variables, and `gnc_exp_parser_parse_separate_vars()` [libgnucash/app-utils/gnc-sx-instance-model.c:131]() evaluates them.
*   **Transaction Creation**: `gnc_sx_instance_create_transaction()` [libgnucash/app-utils/gnc-sx-instance-model.c:490]() takes a `GncSxInstance` and creates a real `Transaction` in the GnuCash book. This involves applying the calculated variables to the transaction splits.
*   **Scrubbing**: `gnc_sx_scrub_split_numerics()` [libgnucash/app-utils/gnc-sx-instance-model.c:153]() corrects inconsistencies in old scheduled transactions where numeric values might not have been updated after formula changes.
*   **Signals**: The model emits signals like `REMOVING`, `UPDATED`, `ADDED` [libgnucash/app-utils/gnc-sx-instance-model.c:107-108]() to notify listeners of changes to the instance list.

#### Scheduled Transaction Instance Model Data Flow

```mermaid
graph TD
    A[SchedXaction Template] --> B{GncSxInstanceModel}
    B -- "Generates" --> C[GncSxInstance List]
    C -- "Contains" --> D[GncSxInstance]
    D -- "Has" --> E[GncSxVariable HashTable]
    D -- "Has" --> F[GDate "scheduled_date"]
    D -- "Has" --> G[GncSxInstanceState "state"]

    B -- "Calculates variables via" --> H[gnc_exp_parser_parse_separate_vars]
    H -- "Uses" --> E

    B -- "Creates real transactions via" --> I[gnc_sx_instance_create_transaction]
    I -- "Populates" --> J[Transaction]
    J -- "Contains" --> K[Split]
    K -- "Uses" --> E

    B -- "Emits signals" --> L[REMOVING, UPDATED, ADDED]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
    style F fill:#ffc,stroke:#333,stroke-width:2px
    style G fill:#ffc,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#cfc,stroke:#333,stroke-width:2px
    style K fill:#ffc,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [libgnucash/app-utils/gnc-sx-instance-model.c:75-83]()
*   [libgnucash/app-utils/gnc-sx-instance-model.c:107-108]()
*   [libgnucash/app-utils/gnc-sx-instance-model.c:131]()
*   [libgnucash/app-utils/gnc-sx-instance-model.c:153]()
*   [libgnucash/app-utils/gnc-sx-instance-model.c:224]()
*   [libgnucash/app-utils/gnc-sx-instance-model.c:490]()
*   [libgnucash/app-utils/gnc-sx-instance-model.h]()

## Since Last Run Dialog

The `GncSxSinceLastRunDialog` [gnucash/gnome/dialog-sx-since-last-run.h:44]() is a dialog that appears when a GnuCash file is opened, presenting a list of scheduled transactions that are due or overdue since the last time the file was opened. It allows users to review, create, or skip these pending transactions.

### Structure and Components

The `_GncSxSinceLastRunDialog` structure [gnucash/gnome/dialog-sx-since-last-run.c:68-79]() contains:
*   `dialog`: The main `GtkWidget` for the dialog.
*   `editing_model`: A `GncSxSlrTreeModelAdapter` that adapts the `GncSxInstanceModel` for display in the `GtkTreeView`.
*   `instance_view`: The `GtkTreeView` displaying the scheduled transaction instances.
*   `review_created_txns_toggle`: A `GtkToggleButton` to control whether created transactions should be reviewed.
*   `created_txns`: A `GList` to store GUIDs of transactions created by the dialog.

### `GncSxSlrTreeModelAdapter`

This adapter [gnucash/gnome/dialog-sx-since-last-run.c:84-94]() bridges the `GncSxInstanceModel` to a `GtkTreeStore` for display in the `GtkTreeView`. It allows the dialog to present the scheduled transaction instances in a hierarchical and sortable manner.

### Workflow

1.  **Initialization**: When a GnuCash book is opened, `gnc_sx_sxsincelast_book_opened()` [gnucash/gnome/dialog-sx-since-last-run.h:49]() is called. It checks user preferences (`GNC_PREF_RUN_AT_FOPEN`) to determine if the dialog should be shown.
2.  **Instance Loading**: If the dialog is to be shown, `gnc_ui_sx_since_last_run_dialog()` [gnucash/gnome/dialog-sx-since-last-run.h:53]() is invoked. It creates a `GncSxInstanceModel` and populates it with instances of scheduled transactions that are due.
3.  **Display**: The `GncSxSlrTreeModelAdapter` then presents these instances in the `instance_view`. Users can interact with the view to modify instance details (e.g., amounts, dates) before creation.
4.  **Action**: Users can choose to:
    *   **Create Selected**: `gnc_sx_slr_model_effect_change()` [gnucash/gnome/dialog-sx-since-last-run.c:121]() is called to create actual transactions for the selected instances.
    *   **Skip Selected**: Mark instances as skipped.
    *   **Postpone Selected**: Adjust the next due date for selected instances.
5.  **Review**: If `review_created_txns_toggle` is active, newly created transactions are opened in a register for review.
6.  **Error Handling**: `gnc_ui_sx_creation_error_dialog()` [gnucash/gnome/dialog-sx-since-last-run.h:55]() handles and displays any errors encountered during transaction creation.

#### Since Last Run Dialog Workflow

```mermaid
graph TD
    A[GnuCash File Opened] --> B{gnc_sx_sxsincelast_book_opened}
    B -- "Check Prefs (GNC_PREF_RUN_AT_FOPEN)" --> C{Show Dialog?}
    C -- "Yes" --> D[gnc_ui_sx_since_last_run_dialog]
    C -- "No" --> E[Continue Startup]

    D -- "Creates" --> F[GncSxSinceLastRunDialog]
    F -- "Uses" --> G[GncSxInstanceModel]
    G -- "Populates" --> H[GncSxSlrTreeModelAdapter]
    H -- "Displays in" --> I[GtkTreeView "instance_view"]

    I -- "User Interaction" --> J{Dialog Actions}
    J -- "Create Selected" --> K[gnc_sx_slr_model_effect_change]
    K -- "Creates" --> L[Transaction in Book]
    K -- "Reports errors" --> M[gnc_ui_sx_creation_error_dialog]
    J -- "Skip Selected" --> N[Update GncSxInstance State]
    J -- "Postpone Selected" --> O[Update SchedXaction Next Due Date]

    K -- "If review_created_txns_toggle enabled" --> P[Open Register for Review]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#ffc,stroke:#333,stroke-width:2px
    style N fill:#cfc,stroke:#333,stroke-width:2px
    style O fill:#cfc,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
*   [gnucash/gnome/dialog-sx-since-last-run.c:68-79]()
*   [gnucash/gnome/dialog-sx-since-last-run.c:84-94]()
*   [gnucash/gnome/dialog-sx-since-last-run.c:121]()
*   [gnucash/gnome/dialog-sx-since-last-run.h:44]()
*   [gnucash/gnome/dialog-sx-since-last-run.h:49]()
*   [gnucash/gnome/dialog-sx-since-last-run.h:53]()
*   [gnucash/gnome/dialog-sx-since-last-run.h:55]()
*   [gnucash/gschemas/org.gnucash.GnuCash.dialogs.sxs.gschema.xml.in]()

## Scheduled Transaction Editor

The Scheduled Transaction Editor (`dialog-sx-editor.h`, `dialog-sx-editor.c`) is a dialog that allows users to create, view, and modify `SchedXaction` objects. It provides a comprehensive interface for defining all aspects of a recurring transaction.

### Key Features

*   **Transaction Details**: Users can specify the transaction's description, number, and notes.
*   **Splits**: The editor allows defining multiple splits for the transaction, including accounts, amounts (which can be formulas), and memos.
*   **Recurrence**: A dedicated section for setting the recurrence pattern (e.g., daily, weekly, monthly, yearly) and the frequency.
*   **Start and End Dates**: Define when the scheduled transaction begins and, optionally, when it ends or after how many occurrences.
*   **Auto-creation**: Option to automatically create transactions when due.
*   **Reminders**: Configure reminders before the transaction is due.
*   **Variables**: Support for user-defined variables within transaction amounts, allowing for complex calculations.

### Implementation Details

The editor uses various GTK widgets to present the options. It interacts directly with the `SchedXaction` object to read and write properties. The amount fields often leverage the expression parser (`gnc-exp-parser.h`) to allow users to input formulas.

The `gnc-plugin-page-sx-list.cpp` file contains the actions for opening the editor:
*   `gnc_plugin_page_sx_list_cmd_new()` [gnucash/gnome/gnc-plugin-page-sx-list.cpp:125](): Creates a new scheduled transaction.
*   `gnc_plugin_page_sx_list_cmd_edit()` [gnucash/gnome/gnc-plugin-page-sx-list.cpp:126](): Opens an existing scheduled transaction for editing.

Sources:
*   [gnucash/gnome/dialog-sx-editor.h]()
*   [gnucash/gnome/dialog-sx-editor.c]()
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:125]()
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:126]()
*   [libgnucash/app-utils/gnc-exp-parser.h]()

## Scheduled Transaction List Plugin Page

The `GncPluginPageSxList` [gnucash/gnome/gnc-plugin-page-sx-list.h]() is a plugin page that provides a comprehensive view and management interface for all scheduled transactions. It integrates the `GncDenseCal` and a `GtkTreeView` to display scheduled transactions and their instances.

### Components

*   **`GncDenseCal`**: Displays a calendar with marked dates indicating scheduled transaction instances. The `GncSxInstanceDenseCalAdapter` [gnucash/gnome/gnc-plugin-page-sx-list.cpp:95]() provides the data for the calendar.
*   **`GtkTreeView`**: Displays a list of scheduled transactions. This view uses `GncSxListTreeModelAdapter` [gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.h]() to adapt the `GncSxInstanceModel` for display.
*   **`GncSxInstanceModel`**: The underlying data model that generates and manages scheduled transaction instances.
*   **Actions**: The page provides actions for creating, editing, deleting, and running scheduled transactions [gnucash/gnome/gnc-plugin-page-sx-list.cpp:134-144]().

### Interaction

*   **Calendar and List Synchronization**: Selecting a date in the `GncDenseCal` can filter the `GtkTreeView` to show only transactions scheduled for that date. Conversely, selecting a transaction in the list might highlight its dates in the calendar.
*   **Editing**: Double-clicking a scheduled transaction in the list opens the Scheduled Transaction Editor.
*   **Running Transactions**: The "Run" action allows manually creating transactions for selected instances.
*   **Preferences**: The page saves and restores its layout and display preferences, such as the divider position and the number of months shown in the calendar [gnucash/gnome/gnc-plugin-page-sx-list.cpp:86-87]().

Sources:
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:86-87]()
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:95]()
*   [gnucash/gnome/gnc-plugin-page-sx-list.cpp:134-144]()
*   [gnucash/gnome/gnc-plugin-page-sx-list.h]()
*   [gnucash/gnome-utils/gnc-sx-list-tree-model-adapter.h]()

### Scheduled Transaction List Plugin Page Architecture

```mermaid
graph TD
    A[GncPluginPageSxList] --> B[GncDenseCal "gdcal"]
    A --> C[GtkTreeView "tree_view"]
    A -- "Manages" --> D[GncSxInstanceModel "instances"]

    B -- "Uses adapter" --> E[GncSxInstanceDenseCalAdapter]
    E -- "Gets data from" --> D

    C -- "Uses adapter" --> F[GncSxListTreeModelAdapter]
    F -- "Gets data from" --> D

    A -- "Provides actions" --> G[New Scheduled Transaction]
    A -- "Provides actions" --> H[Edit Scheduled Transaction]
    A -- "Provides actions" --> I[Delete Scheduled Transaction]
    A -- "Provides actions" --> J[Run Scheduled Transaction]

    G --> K[dialog-sx-editor]
    H --> K

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
    style F fill:#ffc,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
```

---

# Page: Importing and Exporting Data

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

# Page: Generic Transaction Import Framework

# Generic Transaction Import Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/gnc-gui-query.c](gnucash/gnome-utils/gnc-gui-query.c)
- [gnucash/gnome-utils/gnc-ui.h](gnucash/gnome-utils/gnc-ui.h)
- [gnucash/import-export/CMakeLists.txt](gnucash/import-export/CMakeLists.txt)
- [gnucash/import-export/bi-import/dialog-bi-import-gui.c](gnucash/import-export/bi-import/dialog-bi-import-gui.c)
- [gnucash/import-export/bi-import/dialog-bi-import-gui.h](gnucash/import-export/bi-import/dialog-bi-import-gui.h)
- [gnucash/import-export/bi-import/dialog-bi-import.c](gnucash/import-export/bi-import/dialog-bi-import.c)
- [gnucash/import-export/bi-import/dialog-bi-import.h](gnucash/import-export/bi-import/dialog-bi-import.h)
- [gnucash/import-export/csv-imp/assistant-csv-account-import.c](gnucash/import-export/csv-imp/assistant-csv-account-import.c)
- [gnucash/import-export/csv-imp/assistant-csv-account-import.h](gnucash/import-export/csv-imp/assistant-csv-account-import.h)
- [gnucash/import-export/csv-imp/csv-account-import.c](gnucash/import-export/csv-imp/csv-account-import.c)
- [gnucash/import-export/csv-imp/csv-account-import.h](gnucash/import-export/csv-imp/csv-account-import.h)
- [gnucash/import-export/customer-import/dialog-customer-import-gui.c](gnucash/import-export/customer-import/dialog-customer-import-gui.c)
- [gnucash/import-export/customer-import/dialog-customer-import.c](gnucash/import-export/customer-import/dialog-customer-import.c)
- [gnucash/import-export/import-account-matcher.cpp](gnucash/import-export/import-account-matcher.cpp)
- [gnucash/import-export/import-backend.cpp](gnucash/import-export/import-backend.cpp)
- [gnucash/import-export/import-backend.h](gnucash/import-export/import-backend.h)
- [gnucash/import-export/import-main-matcher.cpp](gnucash/import-export/import-main-matcher.cpp)
- [gnucash/import-export/import-main-matcher.h](gnucash/import-export/import-main-matcher.h)
- [gnucash/import-export/import-utilities.h](gnucash/import-export/import-utilities.h)
- [gnucash/import-export/ofx/gnc-ofx-import.cpp](gnucash/import-export/ofx/gnc-ofx-import.cpp)
- [gnucash/import-export/test/CMakeLists.txt](gnucash/import-export/test/CMakeLists.txt)
- [gnucash/import-export/test/gtest-import-backend.cpp](gnucash/import-export/test/gtest-import-backend.cpp)
- [libgnucash/app-utils/mocks/gmock-gnc-prefs.cpp](libgnucash/app-utils/mocks/gmock-gnc-prefs.cpp)
- [libgnucash/app-utils/mocks/gmock-gnc-prefs.h](libgnucash/app-utils/mocks/gmock-gnc-prefs.h)
- [libgnucash/engine/mocks/fake-qofquery.cpp](libgnucash/engine/mocks/fake-qofquery.cpp)
- [libgnucash/engine/mocks/fake-qofquery.h](libgnucash/engine/mocks/fake-qofquery.h)
- [libgnucash/engine/mocks/gmock-Account.cpp](libgnucash/engine/mocks/gmock-Account.cpp)
- [libgnucash/engine/mocks/gmock-Account.h](libgnucash/engine/mocks/gmock-Account.h)
- [libgnucash/engine/mocks/gmock-Split.cpp](libgnucash/engine/mocks/gmock-Split.cpp)
- [libgnucash/engine/mocks/gmock-Split.hpp](libgnucash/engine/mocks/gmock-Split.hpp)
- [libgnucash/engine/mocks/gmock-Transaction.cpp](libgnucash/engine/mocks/gmock-Transaction.cpp)
- [libgnucash/engine/mocks/gmock-Transaction.h](libgnucash/engine/mocks/gmock-Transaction.h)
- [libgnucash/engine/mocks/gmock-qofbook.cpp](libgnucash/engine/mocks/gmock-qofbook.cpp)
- [libgnucash/engine/mocks/gmock-qofinstance.cpp](libgnucash/engine/mocks/gmock-qofinstance.cpp)

</details>



The Generic Transaction Import Framework is a core system in GnuCash that provides a unified way to import financial transactions from various external sources. This framework handles the crucial process of matching imported transactions against existing ones in the GnuCash database, allowing users to decide whether to add new transactions, update existing ones, or discard the imported data.

This page documents the architecture and functionality of the generic transaction import system. For information about specific import formats like OFX, CSV, or QIF, see their respective wiki pages.

## Architecture Overview

The Generic Transaction Import Framework serves as a bridge between format-specific importers (OFX, CSV, QIF, etc.) and the GnuCash core engine. It provides common functionality for transaction matching, conflict resolution, and user interaction, regardless of the source format.

```mermaid
flowchart TD
    subgraph "Format-Specific Importers"
        OFX["OFX Importer"]
        CSV["CSV Importer"]
        QIF["QIF Importer"]
        AqB["AqBanking Importer"]
        BI["Business Invoice Importer"]
        CustImp["Customer Importer"]
    end

    subgraph "Generic Transaction Import Framework"
        BackEnd["Import Backend\nMatching Algorithm"]
        Settings["Import Settings"]
        AccMatcher["Account Matcher"]
        MainMatcher["Main Transaction Matcher"]
        MatchPicker["Match Picker Dialog"]
        Utilities["Import Utilities"]
    end

    subgraph "GnuCash Engine"
        Engine["Core Engine\nAccounts & Transactions"]
    end

    OFX --> BackEnd
    CSV --> BackEnd
    QIF --> BackEnd
    AqB --> BackEnd
    BI --> BackEnd
    CustImp --> BackEnd

    BackEnd <--> MainMatcher
    BackEnd <--> Engine
    BackEnd --> AccMatcher
    MainMatcher --> MatchPicker
    Settings --> BackEnd
    Settings --> MainMatcher
    AccMatcher --> Engine
    Utilities --> BackEnd
    Utilities --> AccMatcher
```

Sources: [gnucash/import-export/import-backend.h:28-299](), [gnucash/import-export/import-main-matcher.h:33-255](), [gnucash/import-export/import-account-matcher.h:30-130](), [gnucash/import-export/import-settings.h:28-118](), [gnucash/import-export/import-utilities.h:28-109]()

## Key Components

### Import Backend

The Import Backend provides the core data structures and algorithms for transaction matching and processing.

```mermaid
classDiagram
    class GNCImportTransInfo {
        +Transaction* trans
        +Split* first_split
        +GList* match_list
        +GNCImportAction action
        +Account* dest_acc
        +bool append_text
        +gnc_numeric lsplit_amount
        +gboolean lsplit_amount_selected_manually
    }

    class GNCImportMatchInfo {
        +Transaction* trans
        +Split* split
        +int probability
        +bool update_proposed
    }

    class GNCImportAction {
        <<enumeration>>
        GNCImport_SKIP
        GNCImport_ADD
        GNCImport_CLEAR
        GNCImport_UPDATE
    }

    class GNCImportSettings {
        +get_fuzzy_amount()
        +get_clear_threshold()
        +get_add_threshold()
        +get_display_threshold()
    }

    GNCImportTransInfo --> GNCImportMatchInfo : contains list of
    GNCImportTransInfo --> GNCImportAction : has current
    GNCImportTransInfo --> Transaction : references
    GNCImportTransInfo --> Account : destination
    GNCImportMatchInfo --> Transaction : references
    GNCImportMatchInfo --> Split : references
```

Sources: [gnucash/import-export/import-backend.h:38-295](), [gnucash/import-export/import-backend.cpp:73-121](), [gnucash/import-export/import-settings.h:38-108]()

#### Main Data Structures:

1.  **GNCImportTransInfo**: Contains all information about an imported transaction [gnucash/import-export/import-backend.cpp:75-121]()
    *   The imported transaction object (`trans`) [gnucash/import-export/import-backend.cpp:84]()
    *   First split (`first_split`) (used for matching) [gnucash/import-export/import-backend.cpp:85]()
    *   List of potential matches (`match_list`) [gnucash/import-export/import-backend.cpp:88]()
    *   Selected action (`action`) (add, skip, update, clear) [gnucash/import-export/import-backend.cpp:91]()
    *   Destination account (`dest_acc`) for auto-balancing [gnucash/import-export/import-backend.cpp:98]()
    *   Amount for the balancing split (`lsplit_amount`) [gnucash/import-export/import-backend.cpp:118]()

2.  **GNCImportMatchInfo**: Represents a potential match between an imported transaction and existing one [gnucash/import-export/import-backend.h:48-53]()
    *   Reference to an existing transaction/split (`trans`, `split`) [gnucash/import-export/import-backend.h:49-50]()
    *   Match probability score (`probability`) [gnucash/import-export/import-backend.h:51]()
    *   Whether an update is proposed (`update_proposed`) [gnucash/import-export/import-backend.h:52]()

3.  **GNCImportAction**: Possible actions for an imported transaction [gnucash/import-export/import-backend.h:55-68]()
    *   `GNCImport_SKIP`: Ignore this transaction
    *   `GNCImport_ADD`: Add as a new transaction
    *   `GNCImport_CLEAR`: Match with existing transaction and mark as cleared
    *   `GNCImport_UPDATE`: Update an existing transaction with the imported data

Sources: [gnucash/import-export/import-backend.h:38-68](), [gnucash/import-export/import-backend.cpp:75-121]()

### Transaction Matcher UI

The Transaction Matcher UI presents imported transactions to the user and allows them to decide what to do with each one. The main structure for this UI is `_main_matcher_info` (aliased as `GNCImportMainMatcher`) [gnucash/import-export/import-main-matcher.cpp:71-104]().

```mermaid
flowchart TD
    MainMatcher["GNCImportMainMatcher\nMain Dialog"]
    TreeView["GtkTreeView\nTransactions List"]
    ContextMenu["Right-Click Menu"]
    AccPicker["Account Picker\nFor Transfer Accounts"]
    MatchPicker["Match Picker Dialog\nFor selecting matches"]
    
    MainMatcher --> TreeView
    TreeView --> ContextMenu
    ContextMenu --> AccPicker
    MainMatcher --> MatchPicker
    MainMatcher --> "Add/Update/Clear/Skip\nAction Buttons"
```

Sources: [gnucash/import-export/import-main-matcher.h:33-255](), [gnucash/import-export/import-main-matcher.cpp:67-99]()

### Matching Algorithm

The matching algorithm compares imported transactions with existing ones and assigns a probability score based on various criteria. The core logic resides in `gnc_import_backend_find_matches` [gnucash/import-export/import-backend.cpp:559-743]().

```mermaid
flowchart TD
    Import["Imported Transaction"]
    
    subgraph "Matching Criteria"
        Amount["Amount Comparison\n(+3/+2/-5 points)"]
        Date["Date Proximity\n(+3/+2/-5 points)"]
        CheckNum["Check Number\n(+4/-2 points)"]
        Memo["Memo Text\n(+2/+1 points)"]
        Desc["Description Text\n(+2/+1 points)"]
    end
    
    Import --> Amount
    Import --> Date
    Import --> CheckNum
    Import --> Memo
    Import --> Desc
    
    subgraph "Scoring Classification"
        HighProb["High Probability Match\n≥ Clear Threshold"]
        MedProb["Medium Probability Match\n≥ Add Threshold"]
        LowProb["Low Probability Match\n≥ Display Threshold"]
        NoMatch["No Match\n< Display Threshold"]
    end
    
    Amount --> Score
    Date --> Score
    CheckNum --> Score
    Memo --> Score
    Desc --> Score
    
    Score --> HighProb
    Score --> MedProb
    Score --> LowProb
    Score --> NoMatch
    
    HighProb --> "Default: Clear/Update"
    MedProb --> "Default: Add"
    LowProb --> "Shown but no default"
    NoMatch --> "Not shown to user"
```

Sources: [gnucash/import-export/import-backend.cpp:559-743]()

The matching heuristics include:

1.  **Amount**:
    *   Exact match: +3 points [gnucash/import-export/import-backend.cpp:574]()
    *   Within fuzzy threshold: +2 points [gnucash/import-export/import-backend.cpp:577]()
    *   Different: -5 points [gnucash/import-export/import-backend.cpp:580]()

2.  **Date**:
    *   Same day: +3 points [gnucash/import-export/import-backend.cpp:590]()
    *   Within date threshold: +2 points [gnucash/import-export/import-backend.cpp:593]()
    *   Beyond date not threshold: -5 points [gnucash/import-export/import-backend.cpp:596]()

3.  **Check Number**:
    *   Exact match: +4 points [gnucash/import-export/import-backend.cpp:606]()
    *   Both present but different: -2 points [gnucash/import-export/import-backend.cpp:609]()

4.  **Memo**:
    *   Exact match: +2 points [gnucash/import-export/import-backend.cpp:620]()
    *   Partial match: +1 point [gnucash/import-export/import-backend.cpp:623]()

5.  **Description**:
    *   Exact match: +2 points [gnucash/import-export/import-backend.cpp:634]()
    *   Partial match: +1 point [gnucash/import-export/import-backend.cpp:637]()

Sources: [gnucash/import-export/import-backend.cpp:574-723]()

### Conflict Resolution

When multiple imported transactions match the same existing transaction, the conflict resolution system determines which match is most appropriate. This is handled by `gnc_gen_trans_list_create_matches` [gnucash/import-export/import-main-matcher.cpp:151](), which calls `gnc_import_backend_resolve_conflicts` [gnucash/import-export/import-backend.cpp:135-152]().

```mermaid
flowchart TD
    Start["Start Conflict Resolution"]
    FindConflicts["Find all imported transactions\nthat match the same existing transaction"]
    DetermineBest["Determine which imported transaction\nhas the highest match score"]
    KeepBest["Keep best match for highest-scoring\nimported transaction"]
    RemoveOthers["Remove this existing transaction\nfrom match list of other importers"]
    Refresh["Refresh display"]
    
    Start --> FindConflicts
    FindConflicts --> DetermineBest
    DetermineBest --> KeepBest
    KeepBest --> RemoveOthers
    RemoveOthers --> Refresh
```

Sources: [gnucash/import-export/import-main-matcher.cpp:403-452]()

## User Interface Components

### Main Transaction Matcher Dialog

The main transaction matcher dialog shows a list of imported transactions with suggested actions. It allows users to:

1.  View imported transaction details
2.  See suggested matches and their probabilities
3.  Choose an action for each transaction (Add, Clear, Update, Skip)
4.  Assign transfer accounts for new transactions
5.  Edit transaction details before importing

The dialog uses color-coding to indicate different levels of required user intervention:

*   Red: Transaction requires intervention or will not be imported (`CSS_INT_REQUIRED_CLASS`) [gnucash/import-export/import-main-matcher.cpp:131]()
*   Yellow: Transaction probably requires intervention (`CSS_INT_PROB_REQUIRED_CLASS`) [gnucash/import-export/import-main-matcher.cpp:132]()
*   Green: Transaction is ready to import with minimal intervention (`CSS_INT_NOT_REQUIRED_CLASS`) [gnucash/import-export/import-main-matcher.cpp:133]()

Sources: [gnucash/import-export/import-main-matcher.cpp:67-97]()

### Match Picker Dialog

When a user needs to manually select a matching transaction, the match picker dialog is shown. This dialog displays:

1.  The imported transaction's details
2.  A list of potential matching transactions in the GnuCash database
3.  Options to select a match or cancel

Sources: [gnucash/import-export/import-match-picker.h:36-70]()

### Account Matcher (Bayesian Account Matching)

The `import-account-matcher.cpp` module implements a Bayesian account matching algorithm. This system learns from user choices to suggest the most probable destination account for imported transactions based on their description.

```mermaid
graph TD
    A[Transaction Description] --> B{Tokenize Description};
    B --> C{Query Bayesian Model};
    C --> D{Suggest Account};
    D --> E[User Selects Account];
    E --> F{Update Bayesian Model};
```

The `MockAccount` class provides mock implementations for Bayesian account matching functions like `find_account_bayes` and `add_account_bayes` for testing purposes [libgnucash/engine/mocks/gmock-Account.h:56-57]().

Sources: [gnucash/import-export/import-account-matcher.cpp:1-200](), [libgnucash/engine/mocks/gmock-Account.h:56-57](), [libgnucash/engine/mocks/gmock-Account.cpp:112-143]()

### Account Picker Dialog

For new transactions or when assigning transfer accounts, the account picker dialog is used. It allows users to:

1.  Select an existing account
2.  Create a new account
3.  View account hierarchy

Sources: [gnucash/import-export/import-account-matcher.h:42-130]()

## Import Process Flow

```mermaid
sequenceDiagram
    participant User
    participant FormatImporter as Format-Specific Importer
    participant GenericFramework as Generic Import Framework
    participant MatcherUI as Transaction Matcher UI
    participant Engine as GnuCash Engine
    
    User->>FormatImporter: Import file
    FormatImporter->>GenericFramework: Parse transactions (e.g., `gnc_bi_import_read_file` for BI)
    GenericFramework->>Engine: Query existing transactions
    GenericFramework->>GenericFramework: Find potential matches (`gnc_import_backend_find_matches`)
    GenericFramework->>GenericFramework: Calculate match probabilities
    GenericFramework->>GenericFramework: Resolve conflicts (`gnc_import_backend_resolve_conflicts`)
    GenericFramework->>MatcherUI: Display transactions (`gnc_gen_trans_list_new`)
    User->>MatcherUI: Review and select actions
    User->>MatcherUI: Confirm import (`on_matcher_ok_clicked`)
    MatcherUI->>GenericFramework: Process transactions
    GenericFramework->>Engine: Add/Update/Clear transactions
    Engine->>User: Display updated accounts
```

Sources: [gnucash/import-export/import-main-matcher.cpp:143-251](), [gnucash/import-export/import-backend.cpp:135-152](), [gnucash/import-export/bi-import/dialog-bi-import.c:97-103](), [gnucash/import-export/import-backend.cpp:559-743](), [gnucash/import-export/import-main-matcher.cpp:143](), [gnucash/import-export/import-backend.cpp:135-152]()

## Integration with Specific Import Formats

The Generic Transaction Import Framework is used by several format-specific importers:

1.  **OFX Importer**: Imports data from OFX (Open Financial Exchange) files [gnucash/import-export/ofx/gnc-ofx-import.cpp:70-93]()
2.  **CSV Importer**: Imports data from CSV (Comma-Separated Values) files (e.g., `assistant-csv-account-import.c` for accounts) [gnucash/import-export/csv-imp/assistant-csv-account-import.c:1-22000]()
3.  **QIF Importer**: Imports data from QIF (Quicken Interchange Format) files
4.  **AqBanking Importer**: Imports data via the AqBanking library for online banking
5.  **Business Invoice Importer**: Imports business invoices, using regular expressions for parsing (`dialog-bi-import.c`) [gnucash/import-export/bi-import/dialog-bi-import.c:97-103]()
6.  **Customer Importer**: Imports customer data (`dialog-customer-import.c`) [gnucash/import-export/customer-import/dialog-customer-import.c:1-1000]()

Each format-specific importer is responsible for:
1.  Reading and parsing its respective file format
2.  Converting parsed data into GnuCash transaction objects
3.  Passing these transactions to the Generic Import Framework

Sources: [gnucash/import-export/CMakeLists.txt:5-13](), [gnucash/import-export/ofx/gnc-ofx-import.cpp:70-93](), [gnucash/import-export/bi-import/dialog-bi-import.c:97-103](), [gnucash/import-export/customer-import/dialog-customer-import.c:1-1000]()

## Customization through Preferences

The import framework behavior can be customized through various preferences, managed by `GNCImportSettings` [gnucash/import-export/import-settings.h:38-108]().

| Preference                | Description                                                | Default |
| :------------------------ | :--------------------------------------------------------- | :------ |
| Auto-add threshold        | Score above which transactions are automatically added     | 5       |
| Auto-clear threshold      | Score above which transactions are automatically cleared   | 7       |
| Match display threshold   | Minimum score for a match to be displayed                  | 1       |
| Match date threshold      | Days within which a date is considered a good match        | 4       |
| Date not threshold        | Days after which a date is considered unlikely to match    | 14      |
| Fuzzy amount difference   | Maximum amount difference for fuzzy matching               | 0.00    |
| Use Bayesian account matching | Whether to use Bayesian matching for accounts              | FALSE   |

Sources: [gnucash/import-export/import-utilities.h:30-39](), [gnucash/import-export/import-settings.h:78-108]()

## Extension Points

The framework can be extended in several ways:

1.  **New Import Formats**: By creating a new format parser and connecting it to the Generic Import Framework. This involves implementing the logic to convert external data into `Transaction` objects and passing them to `gnc_gen_trans_list_add_trans` [gnucash/import-export/import-main-matcher.h:161-162]().
2.  **Custom Matching Heuristics**: By modifying the `gnc_import_backend_find_matches` function [gnucash/import-export/import-backend.cpp:559-743]() or the scoring logic within it.
3.  **UI Customizations**: By extending the matcher dialog (`GNCImportMainMatcher`) [gnucash/import-export/import-main-matcher.h:76-255]() or its associated components.

Sources: [gnucash/import-export/import-backend.h:59-109](), [gnucash/import-export/import-main-matcher.h:76-255](), [gnucash/import-export/import-main-matcher.h:161-162]()

---

# Page: CSV Import

# CSV Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/dialog-preferences.h](gnucash/gnome-utils/dialog-preferences.h)
- [gnucash/gnome-utils/gnc-cell-renderer-label.c](gnucash/gnome-utils/gnc-cell-renderer-label.c)
- [gnucash/gnome-utils/gnc-cell-renderer-label.h](gnucash/gnome-utils/gnc-cell-renderer-label.h)
- [gnucash/gnome/dialog-fincalc.c](gnucash/gnome/dialog-fincalc.c)
- [gnucash/gnome/dialog-fincalc.h](gnucash/gnome/dialog-fincalc.h)
- [gnucash/gtkbuilder/dialog-account.glade](gnucash/gtkbuilder/dialog-account.glade)
- [gnucash/gtkbuilder/dialog-bi-import-gui.glade](gnucash/gtkbuilder/dialog-bi-import-gui.glade)
- [gnucash/gtkbuilder/dialog-book-close.glade](gnucash/gtkbuilder/dialog-book-close.glade)
- [gnucash/gtkbuilder/dialog-choose-owner.glade](gnucash/gtkbuilder/dialog-choose-owner.glade)
- [gnucash/gtkbuilder/dialog-commodity.glade](gnucash/gtkbuilder/dialog-commodity.glade)
- [gnucash/gtkbuilder/dialog-customer-import-gui.glade](gnucash/gtkbuilder/dialog-customer-import-gui.glade)
- [gnucash/gtkbuilder/dialog-customer.glade](gnucash/gtkbuilder/dialog-customer.glade)
- [gnucash/gtkbuilder/dialog-date-close.glade](gnucash/gtkbuilder/dialog-date-close.glade)
- [gnucash/gtkbuilder/dialog-employee.glade](gnucash/gtkbuilder/dialog-employee.glade)
- [gnucash/gtkbuilder/dialog-fincalc.glade](gnucash/gtkbuilder/dialog-fincalc.glade)
- [gnucash/gtkbuilder/dialog-import.glade](gnucash/gtkbuilder/dialog-import.glade)
- [gnucash/gtkbuilder/dialog-invoice.glade](gnucash/gtkbuilder/dialog-invoice.glade)
- [gnucash/gtkbuilder/dialog-print-check.glade](gnucash/gtkbuilder/dialog-print-check.glade)
- [gnucash/gtkbuilder/dialog-sx.glade](gnucash/gtkbuilder/dialog-sx.glade)
- [gnucash/gtkbuilder/dialog-vendor.glade](gnucash/gtkbuilder/dialog-vendor.glade)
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
- [gnucash/import-export/csv-imp/gnc-tokenizer-csv.cpp](gnucash/import-export/csv-imp/gnc-tokenizer-csv.cpp)
- [gnucash/import-export/csv-imp/gnc-tokenizer-dummy.cpp](gnucash/import-export/csv-imp/gnc-tokenizer-dummy.cpp)
- [gnucash/import-export/csv-imp/gnc-tokenizer-fw.cpp](gnucash/import-export/csv-imp/gnc-tokenizer-fw.cpp)
- [gnucash/import-export/csv-imp/gnc-tokenizer.cpp](gnucash/import-export/csv-imp/gnc-tokenizer.cpp)
- [gnucash/import-export/csv-imp/gnc-tokenizer.hpp](gnucash/import-export/csv-imp/gnc-tokenizer.hpp)
- [gnucash/import-export/csv-imp/test/CMakeLists.txt](gnucash/import-export/csv-imp/test/CMakeLists.txt)
- [gnucash/import-export/csv-imp/test/gtest-gnc-imp-props-tx.cpp](gnucash/import-export/csv-imp/test/gtest-gnc-imp-props-tx.cpp)
- [gnucash/import-export/csv-imp/test/test-tokenizer.cpp](gnucash/import-export/csv-imp/test/test-tokenizer.cpp)
- [gnucash/import-export/csv-imp/test/test-tx-import.cpp](gnucash/import-export/csv-imp/test/test-tx-import.cpp)
- [gnucash/import-export/import-account-matcher.h](gnucash/import-export/import-account-matcher.h)
- [gnucash/import-export/test/test-import-pending-matches.cpp](gnucash/import-export/test/test-import-pending-matches.cpp)
- [libgnucash/app-utils/gnc-ui-util.cpp](libgnucash/app-utils/gnc-ui-util.cpp)
- [libgnucash/app-utils/gnc-ui-util.h](libgnucash/app-utils/gnc-ui-util.h)
- [libgnucash/engine/test-core/CMakeLists.txt](libgnucash/engine/test-core/CMakeLists.txt)

</details>



This document describes the CSV Import feature, which allows users to import transaction data from CSV and fixed-width files into GnuCash. For information about importing prices, see the separate price import functionality which is not covered in this document.

## Overview

The CSV Import system provides a guided wizard interface that helps users through the process of importing transaction data. It supports various configuration options including column mapping, data formats, account matching, and reusable import templates.

```mermaid
flowchart TD
    subgraph "CSV Import System"
        FilePage["File Selection"]
        PreviewPage["Preview & Column Mapping"]
        AccountMatchPage["Account Matching"]
        MatchPage["Transaction Matching"]
        SummaryPage["Import Summary"]
        Settings["Import Settings"]
        
        FilePage --> PreviewPage
        PreviewPage --> AccountMatchPage
        AccountMatchPage --> MatchPage
        MatchPage --> SummaryPage
        Settings -.-> PreviewPage
    end

    subgraph "External Inputs/Outputs"
        CSVFile["CSV/Fixed-Width File"]
        GnuCashDB["GnuCash Data"]
    end

    CSVFile --> FilePage
    SummaryPage --> GnuCashDB
```

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:462-468](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:504-614](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:647-657]()

## Architecture

The CSV Import system consists of several key components that work together to process and import transaction data:

```mermaid
classDiagram
    class CsvImpTransAssist {
        -GtkAssistant* csv_imp_asst
        +assist_prepare_cb()
        +file_activated_cb()
        +preview_refresh()
        +acct_match_set_accounts()
        +assist_finish()
    }
    
    class GncTxImport {
        -std::vector~parse_line_t~ m_parsed_lines
        -std::unique_ptr~GncTokenizer~ m_tokenizer
        +load_file()
        +tokenize()
        +set_column_type()
        +create_transactions()
    }
    
    class GncTokenizer {
        <<interface>>
        +load_file()
        +tokenize()
        +encoding()
    }
    
    class GncPreTrans {
        -std::optional~GncDate~ m_date
        -std::optional~std::string~ m_desc
        +set(GncTransPropType, std::string)
        +create_trans()
    }
    
    class GncPreSplit {
        -std::optional~GncNumeric~ m_amount
        -std::optional~Account*~ m_account
        +set(GncTransPropType, std::string)
        +create_split()
    }
    
    class CsvTransImpSettings {
        +Account* m_base_account
        +bool m_multi_split
        +std::vector~GncTransPropType~ m_column_types
        +load()
        +save()
    }
    
    CsvImpTransAssist *-- GncTxImport
    GncTxImport *-- GncTokenizer
    GncTxImport *-- GncPreTrans
    GncTxImport *-- GncPreSplit
    GncTxImport *-- CsvTransImpSettings
    GncPreSplit *-- GncPreTrans
```

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:152-279](), [gnucash/import-export/csv-imp/gnc-import-tx.hpp:104-204](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:154-217](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:222-266]()

### Components

#### 1. User Interface (Assistant)

The `CsvImpTransAssist` class implements a multi-page GTK+ assistant that guides users through the import process [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:80-82](). It manages the interaction between the user interface and the import engine. Similarly, `CsvImpPriceAssist` handles price imports [gnucash/import-export/csv-imp/assistant-csv-price-import.cpp:80-82]().

#### 2. Import Engine (GncTxImport, GncImportPrice)

The `GncTxImport` class handles the core functionality of parsing files, mapping columns to transaction properties, and creating transaction objects [gnucash/import-export/csv-imp/gnc-import-tx.cpp:63-66](). The `GncImportPrice` class performs a similar role for price data [gnucash/import-export/csv-imp/gnc-import-price.hpp:50-53]().

#### 3. Tokenizers

The tokenizer interfaces (`GncTokenizer`, `GncCsvTokenizer`, `GncFwTokenizer`) are responsible for reading files and splitting them into tokens (cells) [gnucash/import-export/csv-imp/gnc-tokenizer.hpp:46-50](). `GncTokenizer` is an abstract base class [gnucash/import-export/csv-imp/gnc-tokenizer.hpp:52](), with `GncCsvTokenizer` [gnucash/import-export/csv-imp/gnc-tokenizer-csv.hpp:39]() and `GncFwTokenizer` [gnucash/import-export/csv-imp/gnc-tokenizer-fw.hpp:40]() providing concrete implementations for CSV and fixed-width files, respectively.

#### 4. Transaction Model

The `GncPreTrans` and `GncPreSplit` classes represent transaction properties and are used to convert CSV data into GnuCash transactions [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:154-217](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:222-266]().

#### 5. Settings Management

The `CsvTransImpSettings` class manages saving and loading import configurations for transactions [gnucash/import-export/csv-imp/gnc-imp-settings-csv-tx.hpp:49-52](). `GncImpSettingsCsvPrice` does the same for price imports [gnucash/import-export/csv-imp/gnc-imp-settings-csv-price.hpp:49-52]().

## Import Workflow

### 1. File Selection

Users select a CSV or fixed-width file to import. The system reads the file and prepares it for preview. This is handled by the file page of the assistant, where the user interacts with a `GtkFileChooser` [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:158]().

### 2. Preview and Column Mapping

Users see a preview of the file data and map columns to transaction properties. The system supports various settings including:

- File format (CSV or fixed-width)
- Character encoding
- Date format
- Currency format
- Column separators (for CSV)
- Column widths (for fixed-width)
- Lines to skip at beginning/end

```mermaid
flowchart LR
    subgraph "Column Mapping Process"
        CSVColumns["CSV Columns"]
        UserMapping["User Mapping"]
        PropTypes["Transaction Properties"]
        
        CSVColumns --> UserMapping
        UserMapping --> PropTypes
    end
    
    subgraph "Transaction Property Types"
        TransProps["Transaction Properties:
        - Date
        - Description
        - Number
        - Notes
        - Commodity
        - Void Reason"]
        
        SplitProps["Split Properties:
        - Account
        - Amount
        - Amount Negated
        - Value
        - Memo
        - Action
        - Reconcile State"]
    end
    
    PropTypes --> TransProps
    PropTypes --> SplitProps
```

Sources: [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:49-78](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:518-635]()

### 3. Account Matching

Users map accounts from the import file to GnuCash accounts. This step is skipped if a base account is specified. The `import-account-matcher.h` module provides the functionality for this step.

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:637-645](), [gnucash/import-export/import-account-matcher.h]()

### 4. Transaction Matching

The system processes the file and creates transaction objects based on the column mapping. It then hands off to the generic transaction matcher to handle duplicate detection and final import.

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:665-668](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:170-171]()

### 5. Summary

The system shows a summary of the import results.

## Column Types

The CSV Import system supports a variety of column types that can be mapped to columns in the import file:

| Category | Property Type | Description |
|----------|--------------|-------------|
| Transaction | `DATE` | Transaction date |
| Transaction | `NUM` | Transaction number |
| Transaction | `DESCRIPTION` | Transaction description |
| Transaction | `NOTES` | Transaction notes |
| Transaction | `COMMODITY` | Transaction commodity |
| Transaction | `VOID_REASON` | Void reason |
| Split | `ACTION` | Split action |
| Split | `ACCOUNT` | Split account |
| Split | `AMOUNT` | Split amount |
| Split | `AMOUNT_NEG` | Split amount (negated) |
| Split | `VALUE` | Split value |
| Split | `VALUE_NEG` | Split value (negated) |
| Split | `PRICE` | Split price |
| Split | `MEMO` | Split memo |
| Split | `REC_STATE` | Split reconcile state |
| Split | `REC_DATE` | Split reconcile date |
| Split | `TACTION` | Transfer split action |
| Split | `TACCOUNT` | Transfer split account |
| Split | `TAMOUNT` | Transfer split amount |
| Split | `TAMOUNT_NEG` | Transfer split amount (negated) |
| Split | `TMEMO` | Transfer split memo |
| Split | `TREC_STATE` | Transfer split reconcile state |
| Split | `TREC_DATE` | Transfer split reconcile date |

Sources: [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:56-82](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:49-78]()

## Import Modes

The CSV Import system supports two import modes:

1.  **Two-Split Mode**: Each line in the import file corresponds to a complete transaction with two splits. The system creates a transaction with a split for the specified account and a balancing split for the transfer account.
2.  **Multi-Split Mode**: Multiple lines in the import file can correspond to a single transaction. The system identifies lines belonging to the same transaction based on transaction properties (date, description, etc.).

```mermaid
flowchart TD
    subgraph "Import Mode Selection"
        ImportMode{"Multi-split?"}
        TwoSplitMode["Two-Split Mode"]
        MultiSplitMode["Multi-Split Mode"]
        
        ImportMode -->|No| TwoSplitMode
        ImportMode -->|Yes| MultiSplitMode
    end
    
    subgraph "Two-Split Mode"
        Line1["CSV Line"] --> Trans1["Transaction 1"]
        Line2["CSV Line"] --> Trans2["Transaction 2"]
        Line3["CSV Line"] --> Trans3["Transaction 3"]
    end
    
    subgraph "Multi-Split Mode"
        MLine1["CSV Line 1"] --> MTrans1["Transaction 1 (Split 1)"]
        MLine2["CSV Line 2"] --> MTrans1
        MLine3["CSV Line 3"] --> MTrans2["Transaction 2 (Split 1)"]
    end
```

Sources: [gnucash/import-export/csv-imp/gnc-import-tx.cpp:145-164](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:154-217]()

## Transaction Creation

The system creates transactions based on the mapped columns and import mode. It follows these steps:

1.  For each line in the file that isn't skipped:
    -   Extract transaction properties using the column mapping. This is handled by `GncPreTrans::set()` [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:160]().
    -   Create a transaction object if needed (or reuse an existing one in multi-split mode). `GncPreTrans::create_trans()` is responsible for this [gnucash/import-export/csv-imp/gnc-imp-props-tx.hpp:163]().
    -   Create a split for the transaction.
    -   Add transfer split information if available.

2.  For multi-currency transactions:
    -   Additional information (price, value, or transfer amount) is required.
    -   The system handles currency conversion appropriately.

Sources: [gnucash/import-export/csv-imp/gnc-import-tx.cpp:605-654](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:320-359](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:707-749]()

## Price Import

The CSV Price Import assistant (`assistant-csv-price-import.cpp`) provides a similar workflow for importing price data. It uses `GncImportPrice` to process price-specific properties.

```mermaid
classDiagram
    class CsvImpPriceAssist {
        -GtkAssistant* csv_imp_asst
        +assist_prepare_cb()
        +file_activated_cb()
        +preview_refresh()
        +assist_finish()
    }
    
    class GncImportPrice {
        -std::unique_ptr~GncTokenizer~ m_tokenizer
        +load_file()
        +tokenize()
        +set(GncPricePropType, std::string, bool)
        +create_price()
    }
    
    class GncPricePropType {
        <<enumeration>>
        NONE
        DATE
        AMOUNT
        FROM_SYMBOL
        FROM_NAMESPACE
        TO_CURRENCY
    }
    
    CsvImpPriceAssist *-- GncImportPrice
    GncImportPrice *-- GncTokenizer
    GncImportPrice *-- GncPricePropType
```

The `GncPricePropType` enum defines the available column types for price imports [gnucash/import-export/csv-imp/gnc-imp-props-price.hpp:49-58](). The `gnc_price_col_type_strs` map provides string representations for these types [gnucash/import-export/csv-imp/gnc-imp-props-price.cpp:51-58]().

Sources: [gnucash/import-export/csv-imp/assistant-csv-price-import.cpp:80-82](), [gnucash/import-export/csv-imp/gnc-import-price.hpp:50-53](), [gnucash/import-export/csv-imp/gnc-imp-props-price.hpp:49-58](), [gnucash/import-export/csv-imp/gnc-imp-props-price.cpp:51-58]()

## Import Settings

The CSV Import system allows users to save and load import configurations. This is useful for regularly importing from the same source.

Settings include:
- File format (CSV or fixed-width)
- Column mappings
- Date format
- Currency format
- Lines to skip
- Separators (for CSV)
- Column widths (for fixed-width)
- Multi-split mode setting
- Base account (for two-split mode)

The system comes with some predefined settings templates:
- "No Settings" (default)
- "GnuCash Export Format" (compatible with GnuCash's CSV export)
- "GnuCash Export Format (4.x and older)" (for backward compatibility)

Users can also create and save their own settings templates.

Sources: [gnucash/import-export/csv-imp/gnc-imp-settings-csv-tx.cpp:59-101](), [gnucash/import-export/csv-imp/gnc-imp-settings-csv-tx.cpp:192-341]()

## Error Handling

The system validates the import data and reports errors:
- Date format errors
- Amount format errors
- Missing required columns
- Account mapping errors
- Multi-currency inconsistencies

Users can choose to skip lines with errors or correct the mapping to resolve the issues.

Sources: [gnucash/import-export/csv-imp/gnc-import-tx.cpp:479-596](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:225-297](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:423-554]()

## Integration with Generic Transaction Import

The CSV Import system integrates with GnuCash's generic transaction import framework for the final steps of the import process. This provides consistent handling of duplicate detection and transaction matching across all import methods.

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:665-668](), [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:170-171]()

## Memory Management

The CSV Import system uses several memory management approaches:
-   C++ RAII (Resource Acquisition Is Initialization) for automatic resource cleanup.
-   Smart pointers (`std::unique_ptr`, `std::shared_ptr`) for automatic memory management. For example, `GncTxImport` uses `std::unique_ptr<GncTokenizer>` [gnucash/import-export/csv-imp/gnc-import-tx.hpp:108]().
-   GObject/GTK+ reference counting for GUI elements.

These approaches help prevent memory leaks and ensure resources are properly cleaned up. A detailed note on memory management for the transaction import assistant can be found in `assistant-csv-trans-import.cpp` [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:92-151](). A similar note applies to the price import assistant [gnucash/import-export/csv-imp/assistant-csv-price-import.cpp:72-77]().

Sources: [gnucash/import-export/csv-imp/assistant-csv-trans-import.cpp:92-151](), [gnucash/import-export/csv-imp/assistant-csv-price-import.cpp:72-77](), [gnucash/import-export/csv-imp/gnc-import-tx.hpp:108]()

## Date and Currency Formats

The system supports various date and currency formats:

### Date Formats
The system uses `GncDate` to parse dates in different formats, and allows users to select the appropriate format for their CSV file.

### Currency Formats
The system supports three currency formats:
1.  Locale (uses the system locale settings)
2.  Period (123,456.78)
3.  Comma (123.456,78)

These formats are defined by `currency_format_user` array [gnucash/import-export/csv-imp/gnc-import-tx.cpp:57-60](). The `parse_monetary` function in `gnc-imp-props-tx.cpp` handles parsing monetary strings based on the selected format [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:131-167](). A similar function `parse_amount_price` exists for price imports [gnucash/import-export/csv-imp/gnc-imp-props-price.cpp:60-100]().

Sources: [libgnucash/app-utils/gnc-ui-util.h:343-378](), [gnucash/import-export/csv-imp/gnc-imp-props-tx.cpp:131-167](), [gnucash/import-export/csv-imp/gnc-import-tx.cpp:57-60](), [gnucash/import-export/csv-imp/gnc-imp-props-price.cpp:60-100]()

## Conclusion

The CSV Import system provides a flexible and user-friendly way to import transaction data from CSV and fixed-width files into GnuCash. It supports a wide range of import options and configuration settings to accommodate various file formats and user preferences.

---

# Page: QIF and OFX Import

# QIF and OFX Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/guile/CMakeLists.txt](bindings/guile/CMakeLists.txt)
- [bindings/guile/business-core.scm](bindings/guile/business-core.scm)
- [bindings/guile/engine.scm](bindings/guile/engine.scm)
- [bindings/guile/gnc-guile-bindings.c](bindings/guile/gnc-guile-bindings.c)
- [bindings/guile/gnc-numeric.scm](bindings/guile/gnc-numeric.scm)
- [gnucash/gnome-utils/gnc-menu-extensions.scm](gnucash/gnome-utils/gnc-menu-extensions.scm)
- [gnucash/gnome-utils/gnome-utils.scm](gnucash/gnome-utils/gnome-utils.scm)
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
- [gnucash/import-export/aqb/CMakeLists.txt](gnucash/import-export/aqb/CMakeLists.txt)
- [gnucash/import-export/aqb/assistant-ab-initial.c](gnucash/import-export/aqb/assistant-ab-initial.c)
- [gnucash/import-export/aqb/assistant-ab-initial.glade](gnucash/import-export/aqb/assistant-ab-initial.glade)
- [gnucash/import-export/aqb/dialog-ab-pref.glade](gnucash/import-export/aqb/dialog-ab-pref.glade)
- [gnucash/import-export/aqb/dialog-ab-select-imexporter.c](gnucash/import-export/aqb/dialog-ab-select-imexporter.c)
- [gnucash/import-export/aqb/dialog-ab-select-imexporter.h](gnucash/import-export/aqb/dialog-ab-select-imexporter.h)
- [gnucash/import-export/aqb/dialog-ab-trans.c](gnucash/import-export/aqb/dialog-ab-trans.c)
- [gnucash/import-export/aqb/dialog-ab-trans.h](gnucash/import-export/aqb/dialog-ab-trans.h)
- [gnucash/import-export/aqb/dialog-ab.glade](gnucash/import-export/aqb/dialog-ab.glade)
- [gnucash/import-export/aqb/gnc-ab-getbalance.c](gnucash/import-export/aqb/gnc-ab-getbalance.c)
- [gnucash/import-export/aqb/gnc-ab-gettrans.c](gnucash/import-export/aqb/gnc-ab-gettrans.c)
- [gnucash/import-export/aqb/gnc-ab-transfer.c](gnucash/import-export/aqb/gnc-ab-transfer.c)
- [gnucash/import-export/aqb/gnc-ab-utils.c](gnucash/import-export/aqb/gnc-ab-utils.c)
- [gnucash/import-export/aqb/gnc-ab-utils.h](gnucash/import-export/aqb/gnc-ab-utils.h)
- [gnucash/import-export/aqb/gnc-file-aqb-import.c](gnucash/import-export/aqb/gnc-file-aqb-import.c)
- [gnucash/import-export/aqb/gnc-file-aqb-import.h](gnucash/import-export/aqb/gnc-file-aqb-import.h)
- [gnucash/import-export/aqb/gnc-gwen-gui.c](gnucash/import-export/aqb/gnc-gwen-gui.c)
- [gnucash/import-export/csv-exp/CMakeLists.txt](gnucash/import-export/csv-exp/CMakeLists.txt)
- [gnucash/import-export/csv-imp/CMakeLists.txt](gnucash/import-export/csv-imp/CMakeLists.txt)
- [gnucash/import-export/ofx/CMakeLists.txt](gnucash/import-export/ofx/CMakeLists.txt)
- [gnucash/import-export/qif-imp/assistant-qif-import.c](gnucash/import-export/qif-imp/assistant-qif-import.c)
- [gnucash/import-export/qif-imp/qif-dialog-utils.scm](gnucash/import-export/qif-imp/qif-dialog-utils.scm)
- [gnucash/import-export/qif-imp/qif-file.scm](gnucash/import-export/qif-imp/qif-file.scm)
- [gnucash/import-export/qif-imp/qif-guess-map.scm](gnucash/import-export/qif-imp/qif-guess-map.scm)
- [gnucash/import-export/qif-imp/qif-import.scm](gnucash/import-export/qif-imp/qif-import.scm)
- [gnucash/import-export/qif-imp/qif-merge-groups.scm](gnucash/import-export/qif-imp/qif-merge-groups.scm)
- [gnucash/import-export/qif-imp/qif-objects.scm](gnucash/import-export/qif-imp/qif-objects.scm)
- [gnucash/import-export/qif-imp/qif-parse.scm](gnucash/import-export/qif-imp/qif-parse.scm)
- [gnucash/import-export/qif-imp/qif-to-gnc.scm](gnucash/import-export/qif-imp/qif-to-gnc.scm)
- [gnucash/import-export/qif-imp/qif-utils.scm](gnucash/import-export/qif-imp/qif-utils.scm)
- [gnucash/import-export/qif-imp/string.scm](gnucash/import-export/qif-imp/string.scm)
- [gnucash/register/ledger-core/CMakeLists.txt](gnucash/register/ledger-core/CMakeLists.txt)
- [gnucash/register/register-core/CMakeLists.txt](gnucash/register/register-core/CMakeLists.txt)
- [gnucash/register/register-core/completioncell.h](gnucash/register/register-core/completioncell.h)
- [gnucash/register/register-core/register-common.c](gnucash/register/register-core/register-common.c)
- [gnucash/register/register-core/register-common.h](gnucash/register/register-core/register-common.h)
- [gnucash/register/register-gnome/CMakeLists.txt](gnucash/register/register-gnome/CMakeLists.txt)

</details>



This page documents the implementation details of GnuCash's QIF (Quicken Interchange Format) and OFX (Open Financial Exchange) import functionalities. It covers the QIF import assistant and its Scheme-based parser, the OFX import module, and the integration with AQBanking for online banking, particularly for European financial formats.

## QIF Import Assistant

The QIF import assistant provides a guided user interface for importing transactions from QIF files. The assistant is implemented in C and uses GTK for its UI, while the core parsing and transformation logic is handled by Scheme scripts.

### User Interface Flow

The QIF import assistant (`assistant-qif-import.c`) guides the user through several pages to configure the import process:
1.  **File Selection**: User selects one or more QIF files to import.
2.  **File Loading Progress**: Displays the progress of loading the selected QIF files.
3.  **Default Account**: Allows the user to specify a default account for transactions if account information is missing in the QIF file.
4.  **Date Format**: User selects the date format used in the QIF file.
5.  **Files Loaded**: Shows a summary of the files loaded.
6.  **Account Matching**: Maps QIF account names to existing GnuCash accounts or creates new ones.
7.  **Category Matching**: Maps QIF categories to GnuCash accounts.
8.  **Memo Matching**: Configures how transaction memos are handled.
9.  **Currency & Book Options**: Sets currency and other book-related options.
10. **Commodity**: Handles new commodities found in the QIF file.
11. **Conversion Progress**: Displays the progress of converting QIF data into GnuCash transactions.
12. **Duplicates**: Allows review and handling of duplicate transactions.
13. **Summary**: Provides a final summary of the import.

The UI structure is defined in `gnucash/gtkbuilder/assistant-qif-import.glade`(). The `_qifimportwindow` struct [gnucash/import-export/qif-imp/assistant-qif-import.c:109-203]() holds references to all the GTK widgets and SCM (Scheme) objects used throughout the assistant.

### QIF Parsing and Transformation (Scheme)

The core logic for parsing QIF files and transforming them into GnuCash's internal data structures is implemented in Scheme. The `qif-to-gnc.scm` file [gnucash/import-export/qif-imp/qif-to-gnc.scm]() is central to this process.

The `qif-import:qif-to-gnc` function [gnucash/import-export/qif-imp/qif-to-gnc.scm:45]() is responsible for taking parsed QIF data and creating GnuCash accounts and transactions. It utilizes several helper functions and modules:
*   `(gnucash qif-import qif-objects)`: Defines Scheme objects representing QIF data structures.
*   `(gnucash qif-import qif-utils)`: Provides utility functions for QIF processing.
*   `(gnucash qif-import qif-guess-map)`: Implements logic for guessing mappings between QIF and GnuCash entities.

A key aspect of the transformation is the `qif-import:find-or-make-acct` function [gnucash/import-export/qif-imp/qif-to-gnc.scm:56-158](). This function takes account information from the QIF file and attempts to find a compatible existing GnuCash account. If no compatible account is found, it creates a new one, potentially with a unique name if a name conflict exists with an incompatible account. It checks for compatibility based on account type and commodity.

#### QIF Import Data Flow

The following diagram illustrates the data flow during the QIF import process:

```mermaid
graph TD
    A["User selects QIF file(s)"] --> B["assistant-qif-import.c (GTK UI)"]
    B -- "File path" --> C["Scheme: qif-file.scm (File I/O)"]
    C -- "Raw QIF data" --> D["Scheme: qif-parse.scm (Parser)"]
    D -- "Parsed QIF objects" --> E["Scheme: qif-objects.scm (Data Structures)"]
    E -- "QIF objects" --> F["Scheme: qif-to-gnc.scm (Transformation Logic)"]
    F -- "GnuCash Account Tree (SCM)" --> G["assistant-qif-import.c (UI Update)"]
    G -- "User interaction (matching, etc.)" --> F
    F -- "Final GnuCash Transactions/Accounts" --> H["GnuCash Core Engine (C++)"]
    H -- "Persist to QOF Book" --> I["Data Storage Backend"]

    subgraph QIF Import Assistant (C/GTK)
        B
        G
    end

    subgraph Scheme Modules
        C
        D
        E
        F
    end
```
Sources:
- [gnucash/import-export/qif-imp/assistant-qif-import.c]()
- [gnucash/gtkbuilder/assistant-qif-import.glade]()
- [gnucash/import-export/qif-imp/qif-to-gnc.scm]()
- [gnucash/import-export/qif-imp/qif-objects.scm]()
- [gnucash/import-export/qif-imp/qif-utils.scm]()
- [gnucash/import-export/qif-imp/qif-guess-map.scm]()
- [gnucash/import-export/qif-imp/qif-file.scm]()
- [gnucash/import-export/qif-imp/qif-parse.scm]()

## OFX Import and AQBanking Integration

GnuCash integrates with AQBanking for online banking functionalities, which includes importing transactions in OFX and other European bank formats. AQBanking is a separate library that handles the communication with financial institutions.

### AQBanking Initialization and GUI

The `gnc-ab-utils.c` file [gnucash/import-export/aqb/gnc-ab-utils.c]() provides utility functions for interacting with the AQBanking library.
The `gnc_GWEN_Init` function [gnucash/import-export/aqb/gnc-ab-utils.c:111-144]() initializes the Gwenhywfar library (a dependency of AQBanking) and configures its logging.
The `gnc_AB_BANKING_new` function [gnucash/import-export/aqb/gnc-ab-utils.c:161-203]() creates and initializes an `AB_BANKING` object, which is the main entry point for AQBanking operations. This object is cached to avoid repeated initialization.

AQBanking often requires user interaction for tasks like entering PINs or confirming certificates. GnuCash provides a GTK-based GUI for these interactions, implemented in `gnc-gwen-gui.c`(). This file defines callbacks such as `messagebox_cb` [gnucash/import-export/aqb/gnc-gwen-gui.c:118-120](), `inputbox_cb` [gnucash/import-export/aqb/gnc-gwen-gui.c:121-123](), and `getpassword_cb` [gnucash/import-export/aqb/gnc-gwen-gui.c:135-142]() that integrate AQBanking's GUI requirements with GnuCash's GTK interface. The main dialog for online banking connections is defined in `gnucash/import-export/aqb/dialog-ab.glade`().

### Online Banking Assistant

The `assistant-ab-initial.c` file [gnucash/import-export/aqb/assistant-ab-initial.c]() implements the "Online Banking Setup Assistant" which guides users through configuring their online banking accounts with AQBanking. This assistant handles:
*   **Account Matching**: Mapping AQBanking accounts (`AB_ACCOUNT_SPEC`) to GnuCash accounts (`Account`). The `_ABInitialInfo` struct [gnucash/import-export/aqb/assistant-ab-initial.c:112-131]() holds the state for this assistant, including hash tables (`gnc_hash`, `gnc_revhash`) for managing the mappings.
*   **Deferred Information**: Handling information that might be processed later, such as wizard paths or QT availability.

The `aai_on_prepare` function [gnucash/import-export/aqb/assistant-ab-initial.c:77]() is a key callback for preparing pages in the assistant, and `aai_on_finish` [gnucash/import-export/aqb/assistant-ab-initial.c:79]() is called when the assistant completes.

### Transaction Import and Templates

Once online banking is set up, transactions can be imported. The `gnc-ab-gettrans.c` module handles fetching transactions.
The `dialog-ab-trans.c` file [gnucash/import-export/aqb/dialog-ab-trans.c]() manages transaction templates for AQBanking. These templates allow users to pre-fill common transaction details for transfers or direct debits. The `_GncABTransDialog` struct [gnucash/import-export/aqb/dialog-ab-trans.c:100-145]() holds the state for this dialog, including widgets for recipient, amount, purpose, and a `GtkTreeView` for displaying templates.
The `gnc_ab_trans_dialog_fill_values` function [gnucash/import-export/aqb/dialog-ab-trans.c:182-213]() creates an `AB_TRANSACTION` object from the values entered in the dialog.

### AQBanking Integration Architecture

```mermaid
graph TD
    A["GnuCash UI (User Action)"] --> B["gnc-plugin-aqbanking.c (Plugin Entry)"]
    B -- "Initialize AQBanking" --> C["gnc-ab-utils.c (AQB Utilities)"]
    C -- "AB_BANKING object" --> D["AQBanking Library (C++)"]
    D -- "GUI requests (PIN, Certs)" --> E["gnc-gwen-gui.c (GTK GUI for AQB)"]
    E -- "User Input" --> D
    D -- "Fetch Account Info" --> F["assistant-ab-initial.c (Setup Assistant)"]
    F -- "Map AB_ACCOUNT_SPEC to GnuCash Account" --> G["GnuCash Core Engine"]
    D -- "Fetch Transactions" --> H["gnc-ab-gettrans.c (Transaction Fetcher)"]
    H -- "Raw AB_TRANSACTIONs" --> I["dialog-ab-trans.c (Transaction Templates)"]
    I -- "Processed GnuCash Transactions" --> G
    G -- "Persist to QOF Book" --> J["Data Storage Backend"]

    subgraph GnuCash Application
        B
        C
        E
        F
        H
        I
        G
        J
    end

    subgraph External Libraries
        D
    end
```
Sources:
- [gnucash/import-export/aqb/gnc-ab-utils.c]()
- [gnucash/import-export/aqb/gnc-gwen-gui.c]()
- [gnucash/import-export/aqb/dialog-ab.glade]()
- [gnucash/import-export/aqb/assistant-ab-initial.c]()
- [gnucash/import-export/aqb/dialog-ab-trans.c]()
- [gnucash/import-export/aqb/gnc-ab-gettrans.c]()
- [gnucash/import-export/aqb/gnc-plugin-aqbanking.c]()
- [gnucash/import-export/aqb/CMakeLists.txt]()
- [gnucash/import-export/aqb/dialog-ab-select-imexporter.c]()
- [gnucash/import-export/aqb/gnc-ab-getbalance.c]()
- [gnucash/import-export/aqb/gnc-ab-transfer.c]()

---

# Page: Data Storage Backends

# 4.4. Data Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Info.plist](Info.plist)
- [bindings/python/sqlite3test.c](bindings/python/sqlite3test.c)
- [gnucash/gnome-utils/gnc-keyring.c](gnucash/gnome-utils/gnc-keyring.c)
- [gnucash/gnome-utils/print-session.c](gnucash/gnome-utils/print-session.c)
- [libgnucash/backend/dbi/gnc-backend-dbi.hpp](libgnucash/backend/dbi/gnc-backend-dbi.hpp)
- [libgnucash/backend/dbi/gnc-dbisqlconnection.cpp](libgnucash/backend/dbi/gnc-dbisqlconnection.cpp)
- [libgnucash/backend/dbi/gnc-dbisqlconnection.hpp](libgnucash/backend/dbi/gnc-dbisqlconnection.hpp)
- [libgnucash/backend/dbi/gnc-dbisqlresult.cpp](libgnucash/backend/dbi/gnc-dbisqlresult.cpp)
- [libgnucash/backend/dbi/gnc-dbisqlresult.hpp](libgnucash/backend/dbi/gnc-dbisqlresult.hpp)
- [libgnucash/backend/sql/gnc-account-sql.cpp](libgnucash/backend/sql/gnc-account-sql.cpp)
- [libgnucash/backend/sql/gnc-address-sql.cpp](libgnucash/backend/sql/gnc-address-sql.cpp)
- [libgnucash/backend/sql/gnc-owner-sql.cpp](libgnucash/backend/sql/gnc-owner-sql.cpp)
- [libgnucash/backend/sql/gnc-slots-sql.cpp](libgnucash/backend/sql/gnc-slots-sql.cpp)
- [libgnucash/backend/sql/gnc-sql-backend.cpp](libgnucash/backend/sql/gnc-sql-backend.cpp)
- [libgnucash/backend/sql/gnc-sql-backend.hpp](libgnucash/backend/sql/gnc-sql-backend.hpp)
- [libgnucash/backend/sql/gnc-sql-column-table-entry.cpp](libgnucash/backend/sql/gnc-sql-column-table-entry.cpp)
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp](libgnucash/backend/sql/gnc-sql-column-table-entry.hpp)
- [libgnucash/backend/sql/gnc-sql-connection.hpp](libgnucash/backend/sql/gnc-sql-connection.hpp)
- [libgnucash/backend/sql/gnc-sql-result.hpp](libgnucash/backend/sql/gnc-sql-result.hpp)
- [libgnucash/backend/sql/gnc-transaction-sql.cpp](libgnucash/backend/sql/gnc-transaction-sql.cpp)
- [libgnucash/backend/sql/gnc-transaction-sql.h](libgnucash/backend/sql/gnc-transaction-sql.h)
- [libgnucash/backend/sql/test/utest-gnc-backend-sql.cpp](libgnucash/backend/sql/test/utest-gnc-backend-sql.cpp)
- [libgnucash/backend/xml/gnc-account-xml-v2.cpp](libgnucash/backend/xml/gnc-account-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-address-xml-v2.cpp](libgnucash/backend/xml/gnc-address-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-backend-xml.cpp](libgnucash/backend/xml/gnc-backend-xml.cpp)
- [libgnucash/backend/xml/gnc-bill-term-xml-v2.cpp](libgnucash/backend/xml/gnc-bill-term-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-book-xml-v2.cpp](libgnucash/backend/xml/gnc-book-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-commodity-xml-v2.cpp](libgnucash/backend/xml/gnc-commodity-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-customer-xml-v2.cpp](libgnucash/backend/xml/gnc-customer-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-employee-xml-v2.cpp](libgnucash/backend/xml/gnc-employee-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-entry-xml-v2.cpp](libgnucash/backend/xml/gnc-entry-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-freqspec-xml-v2.cpp](libgnucash/backend/xml/gnc-freqspec-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-invoice-xml-v2.cpp](libgnucash/backend/xml/gnc-invoice-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-lot-xml-v2.cpp](libgnucash/backend/xml/gnc-lot-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-order-xml-v2.cpp](libgnucash/backend/xml/gnc-order-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-pricedb-xml-v2.cpp](libgnucash/backend/xml/gnc-pricedb-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-tax-table-xml-v2.cpp](libgnucash/backend/xml/gnc-tax-table-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-transaction-xml-v2.cpp](libgnucash/backend/xml/gnc-transaction-xml-v2.cpp)
- [libgnucash/backend/xml/gnc-xml-backend.cpp](libgnucash/backend/xml/gnc-xml-backend.cpp)
- [libgnucash/backend/xml/gnc-xml-backend.hpp](libgnucash/backend/xml/gnc-xml-backend.hpp)
- [libgnucash/backend/xml/io-example-account.cpp](libgnucash/backend/xml/io-example-account.cpp)
- [libgnucash/backend/xml/io-gncxml-v1.cpp](libgnucash/backend/xml/io-gncxml-v1.cpp)
- [libgnucash/backend/xml/io-gncxml-v2.cpp](libgnucash/backend/xml/io-gncxml-v2.cpp)
- [libgnucash/backend/xml/io-utils.cpp](libgnucash/backend/xml/io-utils.cpp)
- [libgnucash/backend/xml/io-utils.h](libgnucash/backend/xml/io-utils.h)
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp](libgnucash/backend/xml/sixtp-dom-parsers.cpp)
- [libgnucash/backend/xml/sixtp-dom-parsers.h](libgnucash/backend/xml/sixtp-dom-parsers.h)
- [libgnucash/backend/xml/test/test-dom-converters1.cpp](libgnucash/backend/xml/test/test-dom-converters1.cpp)
- [libgnucash/backend/xml/test/test-file-stuff.cpp](libgnucash/backend/xml/test/test-file-stuff.cpp)
- [libgnucash/backend/xml/test/test-string-converters.cpp](libgnucash/backend/xml/test/test-string-converters.cpp)
- [libgnucash/backend/xml/test/test-xml-account.cpp](libgnucash/backend/xml/test/test-xml-account.cpp)
- [libgnucash/backend/xml/test/test-xml-commodity.cpp](libgnucash/backend/xml/test/test-xml-commodity.cpp)
- [libgnucash/backend/xml/test/test-xml-transaction.cpp](libgnucash/backend/xml/test/test-xml-transaction.cpp)
- [libgnucash/backend/xml/xml-helpers.h](libgnucash/backend/xml/xml-helpers.h)
- [libgnucash/core-utils/binreloc.c](libgnucash/core-utils/binreloc.c)
- [libgnucash/core-utils/binreloc.h](libgnucash/core-utils/binreloc.h)
- [libgnucash/engine/qof-backend.cpp](libgnucash/engine/qof-backend.cpp)
- [libgnucash/engine/qof-backend.hpp](libgnucash/engine/qof-backend.hpp)
- [libgnucash/engine/qofsession.h](libgnucash/engine/qofsession.h)
- [libgnucash/engine/qofsession.hpp](libgnucash/engine/qofsession.hpp)
- [libgnucash/engine/test/test-qofinstance.cpp](libgnucash/engine/test/test-qofinstance.cpp)
- [libgnucash/engine/test/test-qofsession-old.cpp](libgnucash/engine/test/test-qofsession-old.cpp)

</details>



GnuCash employs a pluggable backend architecture for data storage, allowing it to persist financial data in various formats. This page details the two primary backend implementations: the native XML file format and the SQL database backend.

## Pluggable Backend Architecture

The core of GnuCash's data storage is built around the `QofBackend` abstract class [libgnucash/engine/qof-backend.hpp:39-41](). This class defines the interface for interacting with persistent storage, including methods for session management (`session_begin`, `session_end`), data loading (`load`), and data synchronization (`sync`). Concrete backend implementations, such as `GncXmlBackend` [libgnucash/backend/xml/gnc-xml-backend.hpp:40-40]() and `GncSqlBackend` [libgnucash/backend/sql/gnc-sql-backend.hpp:81-81](), inherit from `QofBackend` and provide specific implementations for these operations.

The `QofSession` object [libgnucash/engine/qofsession.h:100-100]() acts as an intermediary, managing the lifecycle of a backend connection and providing a unified interface to the rest of the application. When a user opens a GnuCash file, `QofSession` determines the appropriate backend based on the URI and initializes it.

```mermaid
graph TD
    A[GnuCash Application] --> B{QofSession};
    B --> C[QofBackend Interface];
    C --> D[GncXmlBackend];
    C --> E[GncSqlBackend];
    D --> F[XML File Storage];
    E --> G[SQL Database Storage];
```
**Figure 1: Pluggable Backend Architecture**

Sources:
- [libgnucash/engine/qof-backend.hpp:39-41]()
- [libgnucash/backend/xml/gnc-xml-backend.hpp:40-40]()
- [libgnucash/backend/sql/gnc-sql-backend.hpp:81-81]()
- [libgnucash/engine/qofsession.h:100-100]()

## XML File Format

GnuCash's native file format is XML. This format stores all financial data, including accounts, transactions, commodities, and other business objects, in a structured XML document. The XML backend supports both compressed (`.gnucash`) and uncompressed (`.xml`) files.

### Sixtp Parser

The XML backend utilizes the `sixtp` parser for reading and writing XML data. `sixtp` is a custom XML parsing library designed for GnuCash. It provides functionalities for parsing XML documents into a DOM-like structure and for serializing data back into XML.

The `sixtp_gdv2` structure [libgnucash/backend/xml/io-gncxml-v2.cpp:93-93]() is a key component for handling data during XML parsing and serialization, holding a pointer to the `QofBook` and other relevant data.

The `dom_node_to_text` function [libgnucash/backend/xml/sixtp-dom-parsers.cpp:39-45]() extracts text content from an XML node, while functions like `dom_tree_to_guid` [libgnucash/backend/xml/sixtp-dom-parsers.cpp:47-70]() and `dom_tree_to_integer` [libgnucash/backend/xml/sixtp-dom-parsers.cpp:93-96]() convert XML node content into specific data types. The `KvpFrame` and `KvpValue` objects are also serialized and deserialized using functions like `dom_tree_to_kvp_frame` [libgnucash/backend/xml/sixtp-dom-parsers.cpp:226-226]() and `dom_tree_to_kvp_value` [libgnucash/backend/xml/sixtp-dom-parsers.cpp:224-224]().

### XML Serializers (v1 and v2)

GnuCash has evolved its XML format over time, leading to different serialization versions.

#### v1 Serializer

The v1 serializer, implemented in `io-gncxml-v1.cpp` [libgnucash/backend/xml/io-gncxml-v1.cpp](), represents an older version of the XML file format. While still supported for backward compatibility, new files are typically saved using the v2 format.

#### v2 Serializer

The v2 serializer, primarily implemented in `io-gncxml-v2.cpp` [libgnucash/backend/xml/io-gncxml-v2.cpp](), is the current native XML file format. It handles the serialization and deserialization of all GnuCash objects, including accounts, transactions, commodities, and business objects. The `gnc_xml_register_backend` function [libgnucash/backend/xml/io-gncxml-v2.cpp:100-104]() is used to register different data types with the XML backend.

The `GncXmlBackend::load` method [libgnucash/backend/xml/gnc-xml-backend.cpp:229-240]() determines the file type (v1, v2, or post-v2.0.0) using `determine_file_type` [libgnucash/backend/xml/gnc-xml-backend.cpp:200-226]() and dispatches to the appropriate loading function, such as `qof_session_load_from_xml_file_v2` [libgnucash/backend/xml/gnc-xml-backend.cpp:245-246]().

```mermaid
graph TD
    A[GnuCash Application] --> B[QofSession];
    B --> C[GncXmlBackend];
    C --> D{determine_file_type};
    D -- "GNC_BOOK_XML1_FILE" --> E[io-gncxml-v1.cpp];
    D -- "GNC_BOOK_XML2_FILE" --> F[io-gncxml-v2.cpp];
    D -- "GNC_BOOK_POST_XML2_0_0_FILE" --> F;
    E --> G[sixtp Parser];
    F --> G;
    G --> H[XML File (.gnucash)];
```
**Figure 2: XML Backend Data Flow**

Sources:
- [libgnucash/backend/xml/io-gncxml-v2.cpp:93-93]()
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp:39-45]()
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp:47-70]()
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp:93-96]()
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp:226-226]()
- [libgnucash/backend/xml/sixtp-dom-parsers.cpp:224-224]()
- [libgnucash/backend/xml/io-gncxml-v1.cpp]()
- [libgnucash/backend/xml/io-gncxml-v2.cpp]()
- [libgnucash/backend/xml/io-gncxml-v2.cpp:100-104]()
- [libgnucash/backend/xml/gnc-xml-backend.cpp:229-240]()
- [libgnucash/backend/xml/gnc-xml-backend.cpp:200-226]()
- [libgnucash/backend/xml/gnc-xml-backend.cpp:245-246]()

## SQL Backend

GnuCash also supports storing data in SQL databases, providing a more robust and scalable solution for larger datasets or multi-user environments. This is achieved through a DBI (Database Independent) layer.

### DBI-based Implementation

The SQL backend leverages `libdbi` to provide a generic interface to various relational databases. The `GncDbiSqlConnection` class [libgnucash/backend/dbi/gnc-dbisqlconnection.hpp:80-80]() encapsulates a `dbi_conn` object and handles database-specific operations like connecting, executing queries, and managing transactions.

The `GncSqlBackend` class [libgnucash/backend/sql/gnc-sql-backend.hpp:81-81]() is the primary interface for the SQL backend, inheriting from `QofBackend`. It manages the connection to the database and orchestrates the loading and saving of GnuCash objects.

### Supported Databases

The DBI layer allows GnuCash to support multiple SQL database systems, including:

*   **SQLite**: Often used for local, single-user installations due to its file-based nature and ease of deployment.
*   **MySQL**: A popular open-source relational database, suitable for more demanding applications.
*   **PostgreSQL**: Another powerful open-source relational database known for its advanced features and reliability.

The `GncDbiSqlConnection` constructor [libgnucash/backend/dbi/gnc-dbisqlconnection.cpp:79-88]() dynamically creates a database provider (`m_provider`) based on the `DbType` enum, allowing it to adapt to the specific database in use.

### Data Mapping and Operations

GnuCash objects are mapped to database tables and columns. The `GncSqlColumnTableEntry` class [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:126-139]() defines the metadata for each column in a database table, including its name, type (`GncSqlObjectType` [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:65-86]()), size, and flags (e.g., `COL_PKEY`, `COL_NNUL`, `COL_AUTOINC` [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:56-62]()).

Specialized classes like `GncSqlTransBackend` [libgnucash/backend/sql/gnc-transaction-sql.cpp:142-143]() and `GncSqlSplitBackend` [libgnucash/backend/sql/gnc-transaction-sql.cpp:146-147]() handle the mapping and persistence of specific GnuCash objects (e.g., `Transaction` and `Split`) to their respective SQL tables (`transactions` and `splits`). These classes define `EntryVec` structures, such as `tx_col_table` [libgnucash/backend/sql/gnc-transaction-sql.cpp:85-95]() and `split_col_table` [libgnucash/backend/sql/gnc-transaction-sql.cpp:104-124](), which specify the columns for each table.

The `GncSqlBackend::create_tables` method [libgnucash/backend/sql/gnc-sql-backend.cpp:212-218]() iterates through registered backend entries to create the necessary tables in the database. The `GncSqlColumnTableEntry::load` method [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:143-146]() is responsible for loading data from a `GncSqlRow` into a GnuCash object, while `add_to_query` [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:154-157]() generates SQL fragments for queries.

The `gnc-slots-sql.cpp` file [libgnucash/backend/sql/gnc-slots-sql.cpp]() handles the persistence of `KvpFrame` and `KvpValue` objects, which are used for extensible storage of arbitrary key-value pairs. The `col_table` in this file [libgnucash/backend/sql/gnc-slots-sql.cpp:119-153]() defines the schema for the `slots` table.

```mermaid
graph TD
    A[GnuCash Application] --> B[QofSession];
    B --> C[GncSqlBackend];
    C --> D[GncDbiSqlConnection];
    D --> E{DBI Provider};
    E -- "DBI_SQLITE" --> F[SQLite Database];
    E -- "DBI_MYSQL" --> G[MySQL Database];
    E -- "DBI_PGSQL" --> H[PostgreSQL Database];

    subgraph SQL Backend Components
        C --> C1[GncSqlObjectBackend];
        C1 --> C2[GncSqlTransBackend];
        C1 --> C3[GncSqlSplitBackend];
        C1 --> C4[GncSqlSlotsBackend];
        C1 --> C5[GncSqlColumnTableEntry];
    end
```
**Figure 3: SQL Backend Data Flow**

Sources:
- [libgnucash/backend/dbi/gnc-dbisqlconnection.hpp:80-80]()
- [libgnucash/backend/sql/gnc-sql-backend.hpp:81-81]()
- [libgnucash/backend/dbi/gnc-dbisqlconnection.cpp:79-88]()
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:126-139]()
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:65-86]()
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:56-62]()
- [libgnucash/backend/sql/gnc-transaction-sql.cpp:142-143]()
- [libgnucash/backend/sql/gnc-transaction-sql.cpp:146-147]()
- [libgnucash/backend/sql/gnc-transaction-sql.cpp:85-95]()
- [libgnucash/backend/sql/gnc-transaction-sql.cpp:104-124]()
- [libgnucash/backend/sql/gnc-sql-backend.cpp:212-218]()
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:143-146]()
- [libgnucash/backend/sql/gnc-sql-column-table-entry.hpp:154-157]()
- [libgnucash/backend/sql/gnc-slots-sql.cpp]()
- [libgnucash/backend/sql/gnc-slots-sql.cpp:119-153]()

---

# Page: Special Features

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [borrowed/libc/strptime.h](borrowed/libc/strptime.h)
- [gnucash/gnome-utils/dialog-transfer.cpp](gnucash/gnome-utils/dialog-transfer.cpp)
- [gnucash/gnome/assistant-stock-transaction.cpp](gnucash/gnome/assistant-stock-transaction.cpp)
- [gnucash/gnome/assistant-stock-transaction.h](gnucash/gnome/assistant-stock-transaction.h)
- [gnucash/gnome/dialog-price-edit-db.cpp](gnucash/gnome/dialog-price-edit-db.cpp)
- [gnucash/gnome/test/CMakeLists.txt](gnucash/gnome/test/CMakeLists.txt)
- [gnucash/gnome/test/gtest-assistant-stock-transaction.cpp](gnucash/gnome/test/gtest-assistant-stock-transaction.cpp)
- [gnucash/gnome/test/test-invoice-report-builtin-default.cpp](gnucash/gnome/test/test-invoice-report-builtin-default.cpp)
- [gnucash/gnucash-cli.cpp](gnucash/gnucash-cli.cpp)
- [gnucash/gnucash-commands.cpp](gnucash/gnucash-commands.cpp)
- [gnucash/gnucash-commands.hpp](gnucash/gnucash-commands.hpp)
- [gnucash/gnucash-core-app.cpp](gnucash/gnucash-core-app.cpp)
- [gnucash/gnucash-core-app.hpp](gnucash/gnucash-core-app.hpp)
- [gnucash/gnucash.cpp](gnucash/gnucash.cpp)
- [gnucash/gtkbuilder/CMakeLists.txt](gnucash/gtkbuilder/CMakeLists.txt)
- [gnucash/gtkbuilder/assistant-stock-transaction.glade](gnucash/gtkbuilder/assistant-stock-transaction.glade)
- [gnucash/report/report-core.scm](gnucash/report/report-core.scm)
- [libgnucash/app-utils/gnc-quotes.cpp](libgnucash/app-utils/gnc-quotes.cpp)
- [libgnucash/app-utils/gnc-quotes.hpp](libgnucash/app-utils/gnc-quotes.hpp)
- [libgnucash/app-utils/test/gtest-gnc-quotes.cpp](libgnucash/app-utils/test/gtest-gnc-quotes.cpp)
- [libgnucash/quotes/finance-quote-wrapper.in](libgnucash/quotes/finance-quote-wrapper.in)

</details>



This page provides an overview of specialized features in GnuCash that extend beyond basic accounting functionality. These include tools for managing stock transactions and retrieving price quotes from online sources.

For information about standard accounting features, see the [Core Financial Engine](#2) documentation. For importing and exporting data, see [Importing and Exporting Data](#4).

## Stock Transaction Assistant

The Stock Transaction Assistant provides a guided interface for creating properly structured transactions for various stock and investment operations. It helps ensure that all required splits are created correctly according to double-entry accounting principles.

The assistant uses a Model-View-Controller (MVC) pattern to separate data management, user interface, and control logic:

```mermaid
flowchart TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px

    User["User"]
    
    subgraph StockAssistantController["StockAssistantController"]
        Handlers["Event Handlers"]
    end
    
    subgraph StockAssistantView["StockAssistantView"]
        Pages["Assistant Pages"]
        Widgets["Form Widgets"]
    end
    
    subgraph StockAssistantModel["StockAssistantModel"]
        Data["Transaction Data"]
        Validation["Input Validation"]
        TxnTypeInfo["Transaction Type Information"]
    end
    
    User -->|"Interactions"| StockAssistantController
    StockAssistantController -->|"Updates"| StockAssistantModel
    StockAssistantController -->|"Controls"| StockAssistantView
    StockAssistantModel -->|"Determines visible fields"| StockAssistantView
    StockAssistantView -->|"Displays"| User
    
    class StockAssistantController,StockAssistantView,StockAssistantModel component
```

Sources: [gnucash/gnome/assistant-stock-transaction.cpp:58-76]()

### Transaction Types

The assistant supports a wide range of stock transaction types that are context-sensitive based on the current position (long, short, or no position):

```mermaid
graph TD
    classDef position fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef txntype fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    NoPosition["No Position (Balance = 0)"]
    LongPosition["Long Position (Balance > 0)"]
    ShortPosition["Short Position (Balance < 0)"]
    
    NoPosition -->|"Create"| OpenLong["Open Buy"]
    NoPosition -->|"Create"| OpenShort["Open Short"]
    
    LongPosition -->|"Add to"| Buy["Buy"]
    LongPosition -->|"Reduce/Close"| Sell["Sell (with capital gains)"]
    LongPosition -->|"Record income"| Dividend["Dividend"]
    LongPosition -->|"Adjust basis"| ROC["Return of Capital"]
    LongPosition -->|"Adjust basis"| NDivDividend["Notional Distribution (Dividend)"]
    LongPosition -->|"Adjust basis"| NDivCapGain["Notional Distribution (Capital Gain)"]
    LongPosition -->|"Adjust shares"| Split["Stock Split"]
    LongPosition -->|"Adjust shares"| RSplit["Reverse Split"]
    
    ShortPosition -->|"Add to"| ShortSell["Short Sell"]
    ShortPosition -->|"Reduce/Close"| Cover["Buy to Cover Short (with capital gains)"]
    ShortPosition -->|"Record expense"| CompDividend["Compensatory Dividend"]
    ShortPosition -->|"Adjust basis"| CompROC["Compensatory Return of Capital"]
    ShortPosition -->|"Adjust basis"| CompND["Compensatory Notional Distribution"]
    ShortPosition -->|"Adjust shares"| ShortSplit["Stock Split"]
    ShortPosition -->|"Adjust shares"| ShortRSplit["Reverse Split"]
    
    class NoPosition,LongPosition,ShortPosition position
    class OpenLong,OpenShort,Buy,Sell,Dividend,ROC,NDivDividend,NDivCapGain,Split,RSplit,ShortSell,Cover,CompDividend,CompROC,CompND,ShortSplit,ShortRSplit txntype
```

Sources: 
- [gnucash/gnome/assistant-stock-transaction.cpp:149-174]() (starting_types)
- [gnucash/gnome/assistant-stock-transaction.cpp:176-289]() (long_types)
- [gnucash/gnome/assistant-stock-transaction.cpp:291-416]() (short_types)

### Transaction Components

For each transaction type, the assistant determines which components should be included:

| Component | Description |
|-----------|-------------|
| Stock Amount | Number of shares involved in the transaction |
| Cash Value | Cash amount involved (for buys, sells, etc.) |
| Fees | Brokerage fees or commissions |
| Dividend | Income from dividends |
| Capital Gains | Realized gains/losses from sales |

Each transaction type has a specific configuration of these components, controlled by field masks that determine whether each component is required, optional, or disabled.

Sources: [gnucash/gnome/assistant-stock-transaction.cpp:99-113]() (FieldMask enum)

### Workflow

The assistant guides users through a sequence of steps:

1. **Introduction** - Explains the purpose of the assistant
2. **Transaction Details** - Date and description entry
3. **Transaction Type** - Selection of transaction type based on current position
4. **Account Selection** - Stock account and related accounts selection
5. **Amount Entry** - Entry of relevant amounts based on transaction type
6. **Summary** - Review of transaction details before creation

Sources: [gnucash/gtkbuilder/assistant-stock-transaction.glade:5-15]() (GtkAssistant structure)

For more detailed information on stock transactions, including the stock split assistant, advanced portfolio reports, and IFRS cost basis calculations, see [Stock Transactions](#5.1).

## Price Quotes System

The Price Quotes System retrieves current market prices for stocks, mutual funds, and currencies from online sources. It integrates with Finance::Quote (a Perl module) to access various financial data providers.

```mermaid
flowchart TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px

    User["User"]
    GUI["GnuCash GUI"]
    CLI["GnuCash CLI"]
    
    subgraph GncQuotes["GncQuotes Class"]
        GncQuotesAPI["Public API"]
        
        subgraph GncQuotesImpl["GncQuotesImpl"]
            QueryLogic["Query Creation"]
            PriceProcessing["Price Processing"]
            ErrorHandling["Error Handling"]
            
            subgraph GncQuoteSource["GncQuoteSource"]
                FQInterface["Finance::Quote Interface"]
            end
        end
    end
    
    FQ["Finance::Quote\n(Perl Module)"]
    
    subgraph QuoteSources["Quote Sources"]
        Currency["Currency Exchange Rates"]
        SingleSources["Single-Source Providers\n(Alphavantage, Yahoo, etc.)"]
        MultiSources["Multi-Source Providers\n(Country/Region-specific)"]
    end
    
    PriceDB["GnuCash Price Database"]
    
    User -->|"Request Quotes"| GUI
    User -->|"Command-line\nQuote Commands"| CLI
    
    GUI -->|"fetch()"| GncQuotesAPI
    CLI -->|"check_finance_quote()\nadd_quotes()\nreport_quotes()"| GncQuotesAPI
    
    GncQuotesAPI -->|"delegates to"| GncQuotesImpl
    GncQuotesImpl -->|"creates JSON\nquery"| FQInterface
    FQInterface -->|"executes\nfinance-quote-wrapper"| FQ
    FQ -->|"queries"| QuoteSources
    QuoteSources -->|"returns\nquote data"| FQ
    FQ -->|"returns JSON\nresponse"| FQInterface
    FQInterface -->|"parses"| GncQuotesImpl
    GncQuotesImpl -->|"creates\nprice entries"| PriceDB
    
    class GncQuotes,GncQuotesImpl,GncQuoteSource component
```

Sources: 
- [libgnucash/app-utils/gnc-quotes.cpp:64-137]() (Class structures)
- [libgnucash/app-utils/gnc-quotes.cpp:276-297]() (GncQuotesImpl constructor)
- [libgnucash/app-utils/gnc-quotes.cpp:299-326]() (fetch methods)

### Supported Quote Sources

The system supports a variety of financial data sources organized into three categories:

1. **Currency Quote Sources** - For retrieving currency exchange rates
   
2. **Single Quote Sources** - Individual data providers, including:
   - Alphavantage
   - Yahoo Finance (via JSON)
   - Various stock exchanges (NASDAQ, NYSE, etc.)
   - Country-specific sources (ASX, Toronto Stock Exchange, etc.)
   - Fund providers (Morningstar, etc.)

3. **Multiple Quote Sources** - Regional collections of sources
   - USA (Alphavantage, FinanceAPI, etc.)
   - Europe (various European exchanges)
   - Country-specific (Australia, Canada, India, etc.)

Sources:
- [libgnucash/engine/gnc-commodity.cpp:180-183]() (currency_quote_sources)
- [libgnucash/engine/gnc-commodity.cpp:191-240]() (single_quote_sources)
- [libgnucash/engine/gnc-commodity.cpp:242-260]() (multiple_quote_sources)

### Using the Price Quotes System

#### GUI Integration

The price quotes functionality is integrated into the GnuCash user interface through:

1. **Tools → Price Editor** - Allows manual entry and editing of prices, with a "Get Quotes" button
2. **Automatic quote retrieval** during startup
3. **Price-related actions** in the account context menu

#### Command Line Interface

GnuCash provides a dedicated command-line interface for quote operations:

```
gnucash-cli --quotes <command> [options]
```

Available commands:

| Command | Description |
|---------|-------------|
| `info` | Show Finance::Quote version and available quote sources |
| `get <file>` | Fetch quotes for all securities in the specified GnuCash file |
| `dump <source> <symbols>` | Fetch and display quotes for specified symbols from a source |

Example usage:
```
gnucash-cli --quotes get myfile.gnucash
gnucash-cli --quotes dump alphavantage AAPL MSFT
gnucash-cli --quotes dump currency USD EUR JPY GBP
```

Sources:
- [gnucash/gnucash-commands.cpp:310-339]() (check_finance_quote function)
- [gnucash/gnucash-commands.cpp:342-381]() (add_quotes function)
- [gnucash/gnucash-commands.cpp:383-400]() (report_quotes function)
- [gnucash/gnucash-cli.cpp:94-106]() (CLI options definition)

### API Keys

Some finance quote sources require API keys for access. GnuCash supports configuring API keys for:

1. **Alpha Vantage** - Used for stock quotes and currency exchange rates
2. **YH Finance** (FinanceAPI) - Used for Yahoo Finance data

These can be configured in GnuCash preferences or set via environment variables:

| Service | Preference Key | Environment Variable |
|---------|----------------|----------------------|
| Alpha Vantage | alphavantage-api-key | ALPHAVANTAGE_API_KEY |
| YH Finance | yhfinance-api-key | FINANCEAPI_API_KEY |

Sources:
- [gnucash/gschemas/org.gnucash.GnuCash.general.finance-quote.gschema.xml.in:3-12]() (preferences schema)
- [libgnucash/app-utils/gnc-quotes.cpp:65-66]() (environment variable names)
- [libgnucash/app-utils/gnc-quotes.cpp:258-274]() (set_api_key function)

For a detailed explanation of the Finance::Quote integration, the `GncQuotes` C++ class, `gnucash-cli` quote commands, and the price editor dialog, refer to [Price Quotes System](#5.2).

## Reporting System

GnuCash features a powerful and flexible reporting system, primarily built using Guile Scheme. This system allows for the generation of a wide array of financial reports, from standard income statements and balance sheets to highly customized analyses.

### Command Line Report Generation

While GnuCash has an extensive GUI-based reporting system, it also offers command-line capabilities for running reports. This is particularly useful for automated report generation or server-side deployments.

```mermaid
flowchart TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px

    CLI["gnucash-cli\n--report command"]
    
    subgraph Commands["Report Commands"]
        List["list\n(show available reports)"]
        Show["show\n(show report options)"]
        Run["run\n(execute a report)"]
    end
    
    subgraph Reporting["Reporting System"]
        Templates["Report Templates"]
        Generator["Report Generator"]
        Export["Export Functions"]
    end
    
    Book["GnuCash Book"]
    Output["Output File or Console"]
    
    CLI -->|"executes"| Commands
    List -->|"queries"| Templates
    Show -->|"queries"| Templates
    Show --->|"optionally loads"| Book
    Run -->|"selects"| Templates
    Run -->|"loads"| Book
    Templates -->|"instantiates"| Generator
    Generator -->|"reads data from"| Book
    Generator -->|"generates"| Export
    Export -->|"writes to"| Output
    
    class Reporting component
```

Sources:
- [gnucash/gnucash-commands.cpp:402-416]() (run_report function)
- [gnucash/gnucash-commands.cpp:418-428]() (report_show function)
- [gnucash/gnucash-commands.cpp:430-435]() (report_list function)

### Command Line Report Options

The reporting functionality is accessed through the following command:

```
gnucash-cli --report <command> [options]
```

Available commands:

| Command | Description |
|---------|-------------|
| `list` | Display a list of all available reports |
| `show --name=<report-name>` | Show options for the specified report |
| `run --name=<report-name> <file>` | Run the specified report on the given data file |

Additional options for the `run` command:

| Option | Description |
|--------|-------------|
| `--export-type=<type>` | Specify format for export (e.g., HTML, PDF) |
| `--output-file=<file>` | Save report output to the specified file |

Sources:
- [gnucash/gnucash-cli.cpp:110-123]() (CLI options definition)
- [gnucash/gnucash-cli.cpp:176-218]() (report command processing)

### Report Structure

The report system uses a template-based approach:

1. **Report Templates** - Define the structure, options, and rendering functions
2. **Report Instances** - Specific reports with configured options
3. **Export Functions** - Convert report output to various formats

Reports are written in Scheme (Guile) and accessed through GnuCash's embedded Scheme interpreter.

Sources:
- [gnucash/report/report-core.scm:143-194]() (report template record definition)
- [gnucash/report/report-core.scm:326-356]() (report record definition)

For a comprehensive understanding of the Scheme-based reporting infrastructure, including `report-core`, report utilities, HTML generation, chart rendering, stylesheets, and the full suite of standard financial reports, see [Reporting System](#5.3).

## Scripting and Bindings

GnuCash offers extensive scripting capabilities through its embedded Guile Scheme interpreter and Python bindings. This allows users and developers to automate tasks, extend functionality, and create custom reports or tools.

The core of GnuCash's extensibility lies in its Guile Scheme bindings, which expose much of the internal C/C++ API to Scheme scripts. Key Scheme modules include `engine.scm`, `business-core.scm`, and `date-utilities.scm`, providing access to financial engine objects, business logic, and date manipulation functions respectively.

For Python users, GnuCash provides Python bindings (`gnucash_core.py`, `gnucash_business.py`) that wrap the underlying C/C++ and Scheme functionalities, making them accessible from Python scripts. These bindings are often generated using SWIG (Simplified Wrapper and Interface Generator). An embedded Python console is also available for interactive scripting and debugging.

For detailed documentation on the Guile Scheme bindings, Python bindings, SWIG interface files, and the embedded Python console, refer to [Scripting and Bindings](#5.4).

---

# Page: Stock Transactions

# Stock Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/guile/date-utilities.scm](bindings/guile/date-utilities.scm)
- [borrowed/libc/strptime.h](borrowed/libc/strptime.h)
- [gnucash/gnome-utils/gnc-amount-edit.c](gnucash/gnome-utils/gnc-amount-edit.c)
- [gnucash/gnome-utils/gnc-amount-edit.h](gnucash/gnome-utils/gnc-amount-edit.h)
- [gnucash/gnome/assistant-stock-split.c](gnucash/gnome/assistant-stock-split.c)
- [gnucash/gnome/assistant-stock-transaction.cpp](gnucash/gnome/assistant-stock-transaction.cpp)
- [gnucash/gnome/assistant-stock-transaction.h](gnucash/gnome/assistant-stock-transaction.h)
- [gnucash/gnome/dialog-price-editor.c](gnucash/gnome/dialog-price-editor.c)
- [gnucash/gnome/test/CMakeLists.txt](gnucash/gnome/test/CMakeLists.txt)
- [gnucash/gnome/test/gtest-assistant-stock-transaction.cpp](gnucash/gnome/test/gtest-assistant-stock-transaction.cpp)
- [gnucash/gnome/test/test-invoice-report-builtin-default.cpp](gnucash/gnome/test/test-invoice-report-builtin-default.cpp)
- [gnucash/gnome/window-autoclear.c](gnucash/gnome/window-autoclear.c)
- [gnucash/gtkbuilder/CMakeLists.txt](gnucash/gtkbuilder/CMakeLists.txt)
- [gnucash/gtkbuilder/assistant-stock-transaction.glade](gnucash/gtkbuilder/assistant-stock-transaction.glade)
- [gnucash/register/register-gnome/completioncell-gnome.c](gnucash/register/register-gnome/completioncell-gnome.c)
- [gnucash/register/register-gnome/formulacell-gnome.c](gnucash/register/register-gnome/formulacell-gnome.c)
- [gnucash/register/register-gnome/pricecell-gnome.c](gnucash/register/register-gnome/pricecell-gnome.c)
- [gnucash/register/register-gnome/quickfillcell-gnome.c](gnucash/register/register-gnome/quickfillcell-gnome.c)
- [gnucash/report/reports/locale-specific/de_DE/taxtxf.scm](gnucash/report/reports/locale-specific/de_DE/taxtxf.scm)
- [gnucash/report/reports/locale-specific/us/taxtxf.scm](gnucash/report/reports/locale-specific/us/taxtxf.scm)
- [gnucash/report/reports/standard/advanced-portfolio.scm](gnucash/report/reports/standard/advanced-portfolio.scm)
- [gnucash/report/reports/standard/ifrs-cost-basis.scm](gnucash/report/reports/standard/ifrs-cost-basis.scm)
- [gnucash/report/reports/standard/investment-lots.scm](gnucash/report/reports/standard/investment-lots.scm)
- [gnucash/report/reports/standard/lot-viewer.scm](gnucash/report/reports/standard/lot-viewer.scm)
- [gnucash/report/reports/standard/portfolio.scm](gnucash/report/reports/standard/portfolio.scm)
- [gnucash/report/reports/standard/register.scm](gnucash/report/reports/standard/register.scm)
- [gnucash/report/reports/standard/test/CMakeLists.txt](gnucash/report/reports/standard/test/CMakeLists.txt)
- [gnucash/report/reports/standard/test/test-account-summary.scm](gnucash/report/reports/standard/test/test-account-summary.scm)
- [gnucash/report/reports/standard/test/test-budget.scm](gnucash/report/reports/standard/test/test-budget.scm)
- [gnucash/report/reports/standard/test/test-cash-flow.scm](gnucash/report/reports/standard/test/test-cash-flow.scm)
- [gnucash/report/reports/standard/test/test-cashflow-barchart.scm](gnucash/report/reports/standard/test/test-cashflow-barchart.scm)
- [gnucash/report/reports/standard/test/test-charts.scm](gnucash/report/reports/standard/test/test-charts.scm)
- [gnucash/report/reports/standard/test/test-equity-statement.scm](gnucash/report/reports/standard/test/test-equity-statement.scm)
- [gnucash/report/reports/standard/test/test-ifrs-cost-basis.scm](gnucash/report/reports/standard/test/test-ifrs-cost-basis.scm)
- [gnucash/report/reports/standard/test/test-investment-lots.scm](gnucash/report/reports/standard/test/test-investment-lots.scm)
- [gnucash/report/reports/standard/test/test-invoice.scm](gnucash/report/reports/standard/test/test-invoice.scm)
- [gnucash/report/reports/standard/test/test-new-owner-report.scm](gnucash/report/reports/standard/test/test-new-owner-report.scm)
- [gnucash/report/reports/standard/test/test-owner-report.scm](gnucash/report/reports/standard/test/test-owner-report.scm)
- [gnucash/report/reports/standard/test/test-portfolios.scm](gnucash/report/reports/standard/test/test-portfolios.scm)
- [gnucash/report/reports/standard/test/test-register.scm](gnucash/report/reports/standard/test/test-register.scm)
- [gnucash/report/reports/standard/test/test-standard-category-report.scm](gnucash/report/reports/standard/test/test-standard-category-report.scm)
- [gnucash/report/reports/standard/test/test-standard-net-barchart.scm](gnucash/report/reports/standard/test/test-standard-net-barchart.scm)
- [gnucash/report/reports/standard/test/test-standard-net-linechart.scm](gnucash/report/reports/standard/test/test-standard-net-linechart.scm)
- [gnucash/report/reports/standard/test/test-stress-options.scm](gnucash/report/reports/standard/test/test-stress-options.scm)
- [gnucash/report/reports/standard/test/test-trial-balance.scm](gnucash/report/reports/standard/test/test-trial-balance.scm)
- [gnucash/report/reports/standard/txn-columns.scm](gnucash/report/reports/standard/txn-columns.scm)

</details>



This document describes the Stock Transaction Assistant in GnuCash and how it handles various types of stock-related financial transactions, stock splits, and investment reporting. The assistant provides a guided workflow for recording complex stock activities including purchases, sales, dividends, stock splits, and various specialized transaction types for both long and short positions.

## Overview

The Stock Transaction Assistant helps users properly record stock-related transactions with the correct accounting treatment. It dynamically adjusts available transaction types based on the current account status (zero balance, positive balance, or negative/short balance), and guides users through collecting all necessary information to create properly balanced transactions with appropriate splits.

```mermaid
graph TD
    User[("User")] --> |"Opens"| STAssistant["Stock Transaction Assistant"]
    STAssistant --> |"Collects info using"| Pages["Sequenced Assistant Pages"]
    Pages --> TxnType["Transaction Type Selection"]
    Pages --> StockAmount["Stock Amount Entry"]
    Pages --> StockValue["Stock Value Entry"]
    Pages --> CashDetails["Cash Account Details"]
    Pages --> FeesDetails["Brokerage Fees (Optional)"]
    Pages --> DividendDetails["Dividend Income (Optional)"]
    Pages --> CapGainsDetails["Capital Gains (Optional)"]
    
    STAssistant --> |"Creates"| Transaction["Balanced Transaction"]
    
    Transaction --> |"Contains"| StockSplit["Stock Account Split"]
    Transaction --> |"Contains"| CashSplit["Cash Account Split"]
    Transaction --> |"May contain"| FeesSplit["Fees Split"]
    Transaction --> |"May contain"| DividendSplit["Dividend Income Split"]
    Transaction --> |"May contain"| CapGainsSplit["Capital Gains Split"]
```

Sources:
- [gnucash/gnome/assistant-stock-transaction.cpp:60-76]()
- [gnucash/gtkbuilder/assistant-stock-transaction.glade:4-31]()

## Architecture

The Stock Transaction Assistant is implemented using a Model-View-Controller pattern where `StockAssistantModel` manages the data, `StockAssistantView` creates the visuals using a `GtkAssistant`, and `StockAssistantController` handles user input events.

```mermaid
classDiagram
    class StockAssistantModel {
        -Account* stock_account
        -StockTransactionStockEntry* stock_entry
        -StockTransactionEntry* cash_entry
        -StockTransactionEntry* fees_entry
        -StockTransactionEntry* dividend_entry
        -StockTransactionEntry* capgains_entry
        -time64 transaction_date
        -char* transaction_desc
        -TxnTypeVec txn_types
        -int txn_type_idx
        +set_transaction_date()
        +set_transaction_desc()
        +set_txn_type()
        +maybe_reset_txn_types()
        +generate_list_of_splits()
        +create_transaction()
    }
    
    class StockAssistantView {
        -GtkAssistant* assistant
        -GtkBuilder* builder
        -GtkWidget* date_edit
        -GtkWidget* desc_entry
        -GtkWidget* type_combo
        -GtkWidget* stock_amount_edit
        -GtkWidget* stock_value_edit
        -GtkWidget* cash_combo
        -GtkWidget* cash_amount_edit
        +create_assistant()
        +prepare_page()
    }
    
    class StockAssistantController {
        -StockAssistantModel* model
        -StockAssistantView* view
        +handle_date_changed()
        +handle_desc_changed()
        +handle_type_selected()
        +handle_finish()
    }
    
    class StockTransactionEntry {
        #bool m_enabled
        #bool m_debit_side
        #Account* m_account
        #gnc_numeric m_value
        +set_fieldmask()
        +set_account()
        +create_split()
    }
    
    class StockTransactionStockEntry {
        -gnc_numeric m_amount
        +set_amount()
        +calculate_price()
    }
    
    StockAssistantController --> StockAssistantModel: Updates
    StockAssistantController --> StockAssistantView: Controls
    StockAssistantModel --> StockTransactionEntry: Contains
    StockTransactionStockEntry --|> StockTransactionEntry: Inherits
```

Sources:
- [gnucash/gnome/assistant-stock-transaction.cpp:71-76]()
- [gnucash/gnome/assistant-stock-transaction.cpp:526-625]()
- [gnucash/gnome/assistant-stock-transaction.cpp:785-810]()

## Transaction Types and Field Masks

The assistant presents different transaction types based on the account balance. Each type is defined by a `TxnTypeInfo` structure containing `FieldMask` flags for each component split.

### FieldMask Flags
The `FieldMask` enum defines how data is collected for each split:
- `ENABLED_DEBIT` / `ENABLED_CREDIT`: Direction of the split.
- `AMOUNT_DEBIT` / `AMOUNT_CREDIT`: Stock quantity change.
- `INPUT_NEW_BALANCE`: Collect new balance instead of change amount.
- `CAPITALIZE_DEFAULT`: For fees, capitalize into stock account.
- `MARKER_SPLIT`: Zero-amount split to associate income with the stock account.

### Categories of Transactions
1. **Starting Types (Zero Balance)**: `Open buy` (Initial purchase), `Open short` (Initial sale). [gnucash/gnome/assistant-stock-transaction.cpp:149-175]()
2. **Long Position Types (Positive Balance)**: `Buy`, `Sell`, `Dividend`, `Return of capital`, `Stock split`. [gnucash/gnome/assistant-stock-transaction.cpp:176-289]()
3. **Short Position Types (Negative Balance)**: `Short sell`, `Buy to cover short`, `Compensatory dividend`. [gnucash/gnome/assistant-stock-transaction.cpp:291-416]()

Sources:
- [gnucash/gnome/assistant-stock-transaction.cpp:99-126]()
- [gnucash/gnome/assistant-stock-transaction.cpp:134-143]()

## Investment Reporting and Cost Basis

GnuCash provides advanced reporting for stock portfolios, calculating cost basis using various methods.

### Advanced Portfolio Report
The Advanced Portfolio report (`advanced-portfolio.scm`) calculates basis and gains using three primary methods:
- **Average Cost**: Basis is the average cost of all shares currently held.
- **FIFO (First-In First-Out)**: Basis of sold shares is taken from the oldest purchases.
- **LIFO (Last-In First-Out)**: Basis of sold shares is taken from the most recent purchases.

It handles brokerage fees by either including them in the basis, including them in gain/loss, or ignoring them. [gnucash/report/reports/standard/advanced-portfolio.scm:80-97]()

### IFRS Cost Basis Calculations
The IFRS weighted-average cost basis report (`ifrs-cost-basis.scm`) is specifically designed for capital gain/loss reporting consistent with US GAAP and IFRS. It emphasizes the weighted average cost basis method and allows for the capitalization of purchase commissions. [gnucash/report/reports/standard/ifrs-cost-basis.scm:33-50]()

### Investment Lots Report
The Investment Lots report (`investment-lots.scm`) provides a detailed view of individual lots, tracking:
- Opened and Closed dates.
- Realized vs. Unrealized gains.
- ROI (Return on Investment) and CAGR (Compound Annual Growth Rate).
- Validation warnings for negative balances or gains mismatches. [gnucash/report/reports/standard/investment-lots.scm:87-101]()

Sources:
- [gnucash/report/reports/standard/advanced-portfolio.scm:28-50]()
- [gnucash/report/reports/standard/ifrs-cost-basis.scm:22-52]()
- [gnucash/report/reports/standard/investment-lots.scm:26-85]()

## Implementation Details

### Amount Editing
The `GNCAmountEdit` widget is used throughout the stock assistant to handle numerical input, supporting expression parsing via `gnc-exp-parser`. [gnucash/gnome-utils/gnc-amount-edit.c:34-36]()

### Stock Split Assistant
For simple stock splits (not involving cash or complex reclassifications), the `assistant-stock-split.c` provides a streamlined interface to record the split ratio and update share counts. [gnucash/gnome/assistant-stock-split.c]()

### Auto-clear Functionality
The `window-autoclear.c` component allows for automatic clearing of splits in an account to reach a target balance, which is often used in reconciling investment accounts. [gnucash/gnome/window-autoclear.c:144-147]()

```mermaid
graph LR
    subgraph "UI Components"
        AST["assistant-stock-transaction.cpp"]
        ASS["assistant-stock-split.c"]
        GAE["gnc-amount-edit.c"]
    end
    
    subgraph "Engine Entities"
        Account["Account (Stock/Mutual)"]
        Split["Split"]
        Lot["GNCLot"]
    end
    
    AST --> |"Creates"| Split
    ASS --> |"Updates"| Account
    GAE --> |"Parses Value"| AST
    Split --> |"Belongs to"| Lot
```

Sources:
- [gnucash/gnome-utils/gnc-amount-edit.c:91-110]()
- [gnucash/gnome/window-autoclear.c:43-55]()
- [gnucash/register/register-gnome/completioncell-gnome.c:97-103]()

---

# Page: Price Quotes System

# Price Quotes System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnucash/gnome-utils/dialog-transfer.cpp](gnucash/gnome-utils/dialog-transfer.cpp)
- [gnucash/gnome/dialog-price-edit-db.cpp](gnucash/gnome/dialog-price-edit-db.cpp)
- [gnucash/gnucash-cli.cpp](gnucash/gnucash-cli.cpp)
- [gnucash/gnucash-commands.cpp](gnucash/gnucash-commands.cpp)
- [gnucash/gnucash-commands.hpp](gnucash/gnucash-commands.hpp)
- [gnucash/gnucash-core-app.cpp](gnucash/gnucash-core-app.cpp)
- [gnucash/gnucash-core-app.hpp](gnucash/gnucash-core-app.hpp)
- [gnucash/gnucash.cpp](gnucash/gnucash.cpp)
- [gnucash/report/report-core.scm](gnucash/report/report-core.scm)
- [libgnucash/app-utils/gnc-quotes.cpp](libgnucash/app-utils/gnc-quotes.cpp)
- [libgnucash/app-utils/gnc-quotes.hpp](libgnucash/app-utils/gnc-quotes.hpp)
- [libgnucash/app-utils/test/gtest-gnc-quotes.cpp](libgnucash/app-utils/test/gtest-gnc-quotes.cpp)
- [libgnucash/engine/gnc-pricedb-p.h](libgnucash/engine/gnc-pricedb-p.h)
- [libgnucash/engine/gnc-pricedb.cpp](libgnucash/engine/gnc-pricedb.cpp)
- [libgnucash/engine/gnc-pricedb.h](libgnucash/engine/gnc-pricedb.h)
- [libgnucash/engine/test/utest-gnc-pricedb.c](libgnucash/engine/test/utest-gnc-pricedb.c)
- [libgnucash/quotes/finance-quote-wrapper.in](libgnucash/quotes/finance-quote-wrapper.in)

</details>



## Overview

The Price Quotes System enables automatic retrieval of current market prices for commodities (stocks, mutual funds, currencies, etc.) from online financial data sources. It integrates with the Finance::Quote Perl module to access various quote providers, stores the retrieved prices in GnuCash's price database, and makes this data available for valuations and reports.

Key capabilities:
- Retrieves prices for stocks, mutual funds, currencies, and other financial instruments
- Supports multiple quote sources (AlphaVantage, Yahoo Finance, etc.)
- Stores historical price data in the GnuCash price database
- Provides both GUI and command-line interfaces for price management
- Handles API authentication for sources that require it

Sources:
- [libgnucash/app-utils/gnc-quotes.hpp]()
- [libgnucash/app-utils/gnc-quotes.cpp]()
- [gnucash/gnucash-commands.cpp]()

## Architecture

The Price Quotes System follows a layered architecture:

```mermaid
graph TB
    User["User"] --> GUIInterface["GncPriceDialog<br>(dialog-price-edit-db.cpp)"]
    User --> CLIInterface["gnucash-cli<br>(gnucash-cli.cpp)"]
    
    GUIInterface --> GncQuotes["GncQuotes<br>(gnc-quotes.cpp)"]
    CLIInterface --> GncQuotes
    
    GncQuotes --> GncQuotesImpl["GncQuotesImpl<br>(gnc-quotes.cpp)"]
    GncQuotesImpl --> GncQuoteSource["GncQuoteSource<br>(interface)"]
    GncQuotesImpl --> GNCPriceDB["GNCPriceDB<br>(gnc-pricedb.cpp)"]
    
    GncQuoteSource <|-- GncFQQuoteSource["GncFQQuoteSource<br>(gnc-quotes.cpp)"]
    GncFQQuoteSource --> FinanceQuoteWrapper["finance-quote-wrapper<br>(Perl script)"]
    FinanceQuoteWrapper --> FinanceQuote["Finance::Quote<br>(Perl module)"]
    FinanceQuote --> OnlineQuoteSources["Online Quote Sources"]
```

Key components:

1. **GncQuotes**: Main C++ interface class for retrieving quotes [libgnucash/app-utils/gnc-quotes.hpp:63-137]()
2. **GncQuotesImpl**: Implementation class handling the quote retrieval logic [libgnucash/app-utils/gnc-quotes.cpp:117-149]()
3. **GncQuoteSource**: Abstract interface for quote sources [libgnucash/app-utils/gnc-quotes.cpp:108-114]()
4. **GncFQQuoteSource**: Implementation that interfaces with Finance::Quote [libgnucash/app-utils/gnc-quotes.cpp:151-167]()
5. **finance-quote-wrapper**: Perl script bridging between C++ and Finance::Quote [libgnucash/quotes/finance-quote-wrapper.in]()
6. **Finance::Quote**: Perl module providing access to online financial data
7. **GNCPriceDB**: Database where retrieved prices are stored [libgnucash/engine/gnc-pricedb.cpp]()

Sources:
- [libgnucash/app-utils/gnc-quotes.cpp:96-142]()
- [libgnucash/app-utils/gnc-quotes.cpp:86-93]()
- [libgnucash/app-utils/gnc-quotes.cpp:129-146]()
- [libgnucash/quotes/finance-quote-wrapper.in]()
- [libgnucash/app-utils/gnc-quotes.hpp:63-137]()
- [libgnucash/app-utils/gnc-quotes.cpp:117-149]()
- [libgnucash/app-utils/gnc-quotes.cpp:108-114]()
- [libgnucash/app-utils/gnc-quotes.cpp:151-167]()
- [libgnucash/engine/gnc-pricedb.cpp]()

## Quote Retrieval Process

The process of retrieving and storing quotes follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant GncQuotes as "GncQuotes"
    participant GncQuotesImpl as "GncQuotesImpl"
    participant GncFQQuoteSource as "GncFQQuoteSource"
    participant Wrapper as "finance-quote-wrapper"
    participant FQ as "Finance::Quote"
    participant PriceDB as "GNCPriceDB"
    
    User->>GncQuotes: fetch(book)
    GncQuotes->>GncQuotesImpl: fetch(book)
    GncQuotesImpl->>GncQuotesImpl: gnc_quotes_get_quotable_commodities()
    GncQuotesImpl->>GncQuotesImpl: comm_vec_to_json_string()
    GncQuotesImpl->>GncFQQuoteSource: get_quotes(json_str)
    GncFQQuoteSource->>GncFQQuoteSource: run_cmd(args, json_str)
    GncFQQuoteSource->>Wrapper: Execute process (perl finance-quote-wrapper)
    Wrapper->>FQ: Invoke Finance::Quote methods
    FQ-->>Wrapper: Return quote data
    Wrapper-->>GncFQQuoteSource: Return JSON response
    GncFQQuoteSource-->>GncQuotesImpl: Return QuoteResult
    GncQuotesImpl->>GncQuotesImpl: parse_quotes(quote_str)
    GncQuotesImpl->>GncQuotesImpl: create_quotes(ptree, comm_vec)
    GncQuotesImpl->>GncQuotesImpl: parse_one_quote(pt, comm)
    GncQuotesImpl->>PriceDB: gnc_pricedb_add_price(price)
    GncQuotes-->>User: Return success/failures
```

The main entry points for this process are:
1. `GncQuotes::fetch(QofBook*)` - Fetch quotes for all quotable commodities in a book [libgnucash/app-utils/gnc-quotes.cpp:300]()
2. `GncQuotes::fetch(CommVec&)` - Fetch quotes for a specific list of commodities [libgnucash/app-utils/gnc-quotes.cpp:305]()
3. `GncQuotes::fetch(gnc_commodity*)` - Fetch a quote for a single commodity [libgnucash/app-utils/gnc-quotes.cpp:310]()

Sources:
- [libgnucash/app-utils/gnc-quotes.cpp:299-325]()
- [libgnucash/app-utils/gnc-quotes.cpp:192-197]()
- [libgnucash/app-utils/gnc-quotes.cpp:199-256]()
- [libgnucash/app-utils/gnc-quotes.cpp:735-782]()
- [libgnucash/app-utils/gnc-quotes.cpp:784-796]()

## Quote Sources

GnuCash supports numerous quote sources through Finance::Quote, organized into categories:

```mermaid
graph TD
    QuoteSources["Quote Sources<br>(gnc-commodity.cpp)"] --> Currency["SOURCE_CURRENCY"]
    QuoteSources --> Single["SOURCE_SINGLE"]
    QuoteSources --> Multiple["SOURCE_MULTI"]
    QuoteSources --> Unknown["SOURCE_UNKNOWN"]
    
    Currency --> currency["currency"]
    
    Single --> alphavantage["alphavantage"]
    Single --> yahoo_json["yahoo_json"]
    Single --> yahooweb["yahooweb"]
    Single --> financeapi["financeapi"]
    Single --> others["...other sources"]
    
    Multiple --> usa["usa"]
    Multiple --> europe["europe"]
    Multiple --> canada["canada"]
    Multiple --> others2["...other groups"]
    
    Unknown --> NewSources["Newly discovered sources"]
```

Each quote source is represented by a `gnc_quote_source` structure with properties:
- `supported`: Whether the source is available in the installed Finance::Quote
- `type`: The category of the source (currency, single, multiple)
- `user_name`: The display name for the source
- `internal_name`: The identifier used by Finance::Quote

The availability of sources depends on the installed Finance::Quote version. GnuCash detects available sources at startup using `gnc_quote_source_set_fq_installed()` [gnucash/gnucash.cpp:178-182]().

Sources:
- [libgnucash/engine/gnc-commodity.cpp:180-240]()
- [libgnucash/engine/gnc-commodity.cpp:149-168]()
- [libgnucash/engine/gnc-commodity.cpp:471-500]()
- [libgnucash/engine/gnc-commodity.cpp:349-382]()
- [gnucash/gnucash.cpp:178-182]()

## Data Formats

### JSON Request Format

GnuCash sends a JSON request to Finance::Quote with this structure:

```json
{
    "defaultcurrency": "USD",
    "currency": {
        "EUR": "",
        "GBP": ""
    },
    "alphavantage": {
        "AAPL": "",
        "MSFT": ""
    }
}
```

The request includes:
- `defaultcurrency`: The base currency for currency quotes
- Quote sources (like `currency`, `alphavantage`): Each containing commodities to quote

### JSON Response Format

Finance::Quote returns a JSON response with this structure:

```json
{
    "currency": {
        "EUR": {
            "symbol": "EUR",
            "currency": "USD",
            "success": "1",
            "inverted": 0,
            "last": 1.0823
        }
    },
    "alphavantage": {
        "AAPL": {
            "success": 1,
            "currency": "USD",
            "last": 172.62,
            "date": "01/26/2023",
            "symbol": "AAPL",
            "method": "alphavantage"
        }
    }
}
```

Sources:
- [libgnucash/app-utils/gnc-quotes.cpp:427-454]()
- [libgnucash/app-utils/gnc-quotes.cpp:483-508]()
- [libgnucash/app-utils/gnc-quotes.cpp:735-782]()
- [libgnucash/quotes/finance-quote-wrapper.in:46-65]()

## Data Model

Key data structures in the Price Quotes System:

```mermaid
classDiagram
    class gnc_commodity {
        +quote_flag: boolean
        +quote_source: gnc_quote_source*
        +gnc_commodity_get_quote_flag()
        +gnc_commodity_set_quote_flag()
        +gnc_commodity_get_quote_source()
        +gnc_commodity_set_quote_source()
    }
    
    class gnc_quote_source {
        +supported: boolean
        +type: QuoteSourceType
        +user_name: string
        +internal_name: string
        +gnc_quote_source_get_supported()
        +gnc_quote_source_get_type()
        +gnc_quote_source_get_internal_name()
    }
    
    class GNCPrice {
        +commodity: gnc_commodity*
        +currency: gnc_commodity*
        +time64: time64
        +source: PriceSource
        +value: gnc_numeric
        +gnc_price_create()
        +gnc_price_set_commodity()
        +gnc_price_set_value()
    }
    
    class GNCPriceDB {
        +gnc_pricedb_add_price()
        +gnc_pricedb_lookup_latest()
        +gnc_pricedb_get_prices()
    }
    
    class GncQuotes {
        +fetch(QofBook*)
        +fetch(CommVec&)
        +fetch(gnc_commodity*)
        +report()
        +version()
        +sources()
        +failures()
    }
    
    class GncQuoteSource {
        <<interface>>
        +get_version()
        +get_sources()
        +get_quotes()
    }
    
    gnc_commodity --> gnc_quote_source
    GNCPrice --> gnc_commodity
    GNCPriceDB --> GNCPrice
    GncQuotes ..> GNCPriceDB: uses
    GncQuotes ..> gnc_commodity: uses
    GncQuotes ..> GncQuoteSource: uses
```

Sources:
- [libgnucash/engine/gnc-commodity.cpp:70-97]()
- [libgnucash/engine/gnc-commodity.cpp:149-168]()
- [libgnucash/app-utils/gnc-quotes.hpp:36-56]()
- [libgnucash/app-utils/gnc-quotes.hpp:63-137]()
- [libgnucash/app-utils/gnc-quotes.cpp:86-93]()
- [libgnucash/engine/gnc-pricedb.h:26-29]()
- [libgnucash/engine/gnc-pricedb.h:39-64]()

## User Interfaces

### Command-Line Interface

GnuCash provides a command-line interface for working with quotes through `gnucash-cli`:

```
gnucash-cli --quotes info                 # Show Finance::Quote version and sources
gnucash-cli --quotes get myfile.gnucash   # Fetch quotes for all quotable commodities
gnucash-cli --quotes dump alphavantage AAPL MSFT  # Fetch specific quotes
```
The `gnucash-cli` application's `configure_program_options` method [gnucash/gnucash-cli.cpp:91-105]() defines the `--quotes` option and its subcommands (`info`, `get`, `dump`). The `start` method [gnucash/gnucash-cli.cpp:135-174]() dispatches these commands to corresponding `Gnucash` namespace functions: `check_finance_quote` [gnucash/gnucash-commands.cpp:310-340](), `add_quotes` [gnucash/gnucash-commands.cpp:342-381](), and `report_quotes` [gnucash/gnucash-commands.cpp:383-399]().

### GUI Interface

The GUI interface for managing prices is implemented as the `PricesDialog` struct [gnucash/gnome/dialog-price-edit-db.cpp:75-91](). Key features include:

- View all prices in the price database
- Manually add, edit, or remove prices
- Retrieve online quotes for selected commodities
- Remove old prices before a certain date

The dialog is accessed from Tools > Price Editor in the GnuCash menu. The `gnc_prices_dialog_get_quotes_clicked` function [gnucash/gnome/dialog-price-edit-db.cpp:170-182]() handles the "Get Quotes" button click, initiating the quote retrieval process.

Sources:
- [gnucash/gnucash-cli.cpp:93-105]()
- [gnucash/gnucash-commands.cpp:310-340]()
- [gnucash/gnucash-commands.cpp:342-381]()
- [gnucash/gnucash-commands.cpp:383-399]()
- [gnucash/gnome/dialog-price-edit-db.cpp:75-91]()
- [gnucash/gnome/dialog-price-edit-db.cpp:170-182]()
- [gnucash/gnucash-cli.cpp:135-174]()

## Configuration

### API Keys

Some quote sources require API keys for access:

| Source | Preference Key | Environment Variable |
|--------|----------------|----------------------|
| Alpha Vantage | `alphavantage-api-key` | `ALPHAVANTAGE_API_KEY` |
| YH Finance | `yhfinance-api-key` | `FINANCEAPI_API_KEY` |

These keys can be configured in GnuCash preferences or set through environment variables. The system will check for them when initializing Finance::Quote via `GncFQQuoteSource::set_api_key` [libgnucash/app-utils/gnc-quotes.cpp:258-266]().

### Commodity Configuration

Each commodity can be configured for quote retrieval:

| Setting | Function | Description |
|---------|----------|-------------|
| Quote Flag | `gnc_commodity_set_quote_flag()` | Enable/disable quote retrieval |
| Quote Source | `gnc_commodity_set_quote_source()` | Specify the quote source |

These settings determine which commodities will have quotes retrieved and which sources will be used for each commodity. The `gnc_commodity` structure [libgnucash/engine/gnc-commodity.cpp:65-66]() holds these properties.

Sources:
- [libgnucash/app-utils/gnc-quotes.cpp:258-266]()
- [gnucash/gschemas/org.gnucash.GnuCash.general.finance-quote.gschema.xml.in]()
- [libgnucash/engine/gnc-commodity.cpp:65-66]()

## Key Classes and Functions

### GncQuotes Class

The main interface for quote retrieval:

| Method | Description |
|--------|-------------|
| `GncQuotes()` | Constructor - initializes the quote system [libgnucash/app-utils/gnc-quotes.cpp:1039]() |
| `fetch(QofBook*)` | Fetch quotes for all quotable commodities in a book [libgnucash/app-utils/gnc-quotes.cpp:300]() |
| `fetch(CommVec&)` | Fetch quotes for specific commodities [libgnucash/app-utils/gnc-quotes.cpp:305]() |
| `fetch(gnc_commodity*)` | Fetch a quote for a single commodity [libgnucash/app-utils/gnc-quotes.cpp:310]() |
| `version()` | Get Finance::Quote version [libgnucash/app-utils/gnc-quotes.cpp:1051]() |
| `sources()` | Get available quote sources [libgnucash/app-utils/gnc-quotes.cpp:1056]() |
| `failures()` | Get information about failed quotes [libgnucash/app-utils/gnc-quotes.cpp:1066]() |
| `report_failures()` | Get a formatted report of failures [libgnucash/app-utils/gnc-quotes.cpp:1071]() |

### GncQuoteSource Interface

Abstract interface for quote sources:

| Method | Description |
|--------|-------------|
| `get_version()` | Get the version of the quote source [libgnucash/app-utils/gnc-quotes.cpp:111]() |
| `get_sources()` | Get available sources within this quote source [libgnucash/app-utils/gnc-quotes.cpp:112]() |
| `get_quotes()` | Retrieve quotes using a JSON request [libgnucash/app-utils/gnc-quotes.cpp:113]() |

### Utility Functions

Key utility functions for working with quotes:

| Function | Description |
|----------|-------------|
| `gnc_quotes_get_quotable_commodities()` | Get commodities with quote_flag set [libgnucash/app-utils/gnc-quotes.cpp:105]() |
| `gnc_quote_source_lookup_by_internal()` | Find a quote source by name [libgnucash/engine/gnc-commodity.cpp:366]() |
| `gnc_quote_source_get_supported()` | Check if a source is supported [libgnucash/engine/gnc-commodity.cpp:349]() |
| `gnc_quote_source_set_fq_installed()` | Update supported sources list [libgnucash/engine/gnc-commodity.cpp:471]() |

Sources:
- [libgnucash/app-utils/gnc-quotes.hpp:65-137]()
- [libgnucash/app-utils/gnc-quotes.cpp:1039-1101]()
- [libgnucash/app-utils/gnc-quotes.cpp:86-93]()
- [libgnucash/app-utils/gnc-quotes.cpp:105]()
- [libgnucash/engine/gnc-commodity.cpp:366-382]()
- [libgnucash/engine/gnc-commodity.cpp:349-364]()
- [libgnucash/engine/gnc-commodity.cpp:471-500]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/core-utils.i](bindings/core-utils.i)
- [bindings/guile/core-utils.scm](bindings/guile/core-utils.scm)
- [bindings/guile/gnc-kvp-guile.cpp](bindings/guile/gnc-kvp-guile.cpp)
- [bindings/guile/test/test-core-utils.scm](bindings/guile/test/test-core-utils.scm)
- [bindings/guile/test/test-scm-kvpvalue.scm](bindings/guile/test/test-scm-kvpvalue.scm)
- [gnucash/gnome/assistant-hierarchy.cpp](gnucash/gnome/assistant-hierarchy.cpp)
- [gnucash/gnome/dialog-report-column-view.cpp](gnucash/gnome/dialog-report-column-view.cpp)
- [gnucash/gnome/dialog-report-style-sheet.cpp](gnucash/gnome/dialog-report-style-sheet.cpp)
- [gnucash/gnome/gnucash.desktop.in.in](gnucash/gnome/gnucash.desktop.in.in)
- [gnucash/gnome/window-report.cpp](gnucash/gnome/window-report.cpp)
- [gnucash/report/commodity-utilities.scm](gnucash/report/commodity-utilities.scm)
- [gnucash/report/eguile-html-utilities.scm](gnucash/report/eguile-html-utilities.scm)
- [gnucash/report/eguile-utilities.scm](gnucash/report/eguile-utilities.scm)
- [gnucash/report/eguile.scm](gnucash/report/eguile.scm)
- [gnucash/report/gnc-report.cpp](gnucash/report/gnc-report.cpp)
- [gnucash/report/gnc-report.h](gnucash/report/gnc-report.h)
- [gnucash/report/html-acct-table.scm](gnucash/report/html-acct-table.scm)
- [gnucash/report/html-chart.scm](gnucash/report/html-chart.scm)
- [gnucash/report/html-document.scm](gnucash/report/html-document.scm)
- [gnucash/report/html-style-info.scm](gnucash/report/html-style-info.scm)
- [gnucash/report/html-style-sheet.scm](gnucash/report/html-style-sheet.scm)
- [gnucash/report/html-table.scm](gnucash/report/html-table.scm)
- [gnucash/report/html-text.scm](gnucash/report/html-text.scm)
- [gnucash/report/html-utilities.scm](gnucash/report/html-utilities.scm)
- [gnucash/report/options-utilities.scm](gnucash/report/options-utilities.scm)
- [gnucash/report/report-utilities.scm](gnucash/report/report-utilities.scm)
- [gnucash/report/report.scm](gnucash/report/report.scm)
- [gnucash/report/reports/example/average-balance.scm](gnucash/report/reports/example/average-balance.scm)
- [gnucash/report/reports/example/daily-reports.scm](gnucash/report/reports/example/daily-reports.scm)
- [gnucash/report/reports/example/sample-graphs.scm](gnucash/report/reports/example/sample-graphs.scm)
- [gnucash/report/reports/example/sample-report.scm](gnucash/report/reports/example/sample-report.scm)
- [gnucash/report/reports/reports.scm](gnucash/report/reports/reports.scm)
- [gnucash/report/reports/standard/account-piecharts.scm](gnucash/report/reports/standard/account-piecharts.scm)
- [gnucash/report/reports/standard/account-summary.scm](gnucash/report/reports/standard/account-summary.scm)
- [gnucash/report/reports/standard/balance-forecast.scm](gnucash/report/reports/standard/balance-forecast.scm)
- [gnucash/report/reports/standard/balance-sheet.scm](gnucash/report/reports/standard/balance-sheet.scm)
- [gnucash/report/reports/standard/balsheet-eg.scm](gnucash/report/reports/standard/balsheet-eg.scm)
- [gnucash/report/reports/standard/balsheet-pnl.scm](gnucash/report/reports/standard/balsheet-pnl.scm)
- [gnucash/report/reports/standard/budget-balance-sheet.scm](gnucash/report/reports/standard/budget-balance-sheet.scm)
- [gnucash/report/reports/standard/budget-barchart.scm](gnucash/report/reports/standard/budget-barchart.scm)
- [gnucash/report/reports/standard/budget-flow.scm](gnucash/report/reports/standard/budget-flow.scm)
- [gnucash/report/reports/standard/budget-income-statement.scm](gnucash/report/reports/standard/budget-income-statement.scm)
- [gnucash/report/reports/standard/budget.scm](gnucash/report/reports/standard/budget.scm)
- [gnucash/report/reports/standard/cash-flow.scm](gnucash/report/reports/standard/cash-flow.scm)
- [gnucash/report/reports/standard/cashflow-barchart.scm](gnucash/report/reports/standard/cashflow-barchart.scm)
- [gnucash/report/reports/standard/category-barchart.scm](gnucash/report/reports/standard/category-barchart.scm)
- [gnucash/report/reports/standard/customer-summary.scm](gnucash/report/reports/standard/customer-summary.scm)
- [gnucash/report/reports/standard/equity-statement.scm](gnucash/report/reports/standard/equity-statement.scm)
- [gnucash/report/reports/standard/general-journal.scm](gnucash/report/reports/standard/general-journal.scm)
- [gnucash/report/reports/standard/general-ledger.scm](gnucash/report/reports/standard/general-ledger.scm)
- [gnucash/report/reports/standard/income-gst-statement.scm](gnucash/report/reports/standard/income-gst-statement.scm)
- [gnucash/report/reports/standard/income-statement.scm](gnucash/report/reports/standard/income-statement.scm)
- [gnucash/report/reports/standard/invoice.scm](gnucash/report/reports/standard/invoice.scm)
- [gnucash/report/reports/standard/net-charts.scm](gnucash/report/reports/standard/net-charts.scm)
- [gnucash/report/reports/standard/new-aging.scm](gnucash/report/reports/standard/new-aging.scm)
- [gnucash/report/reports/standard/new-owner-report.scm](gnucash/report/reports/standard/new-owner-report.scm)
- [gnucash/report/reports/standard/price-scatter.scm](gnucash/report/reports/standard/price-scatter.scm)
- [gnucash/report/reports/standard/receipt.scm](gnucash/report/reports/standard/receipt.scm)
- [gnucash/report/reports/standard/reconcile-report.scm](gnucash/report/reports/standard/reconcile-report.scm)
- [gnucash/report/reports/standard/taxinvoice.scm](gnucash/report/reports/standard/taxinvoice.scm)
- [gnucash/report/reports/standard/test/test-average-balance.scm](gnucash/report/reports/standard/test/test-average-balance.scm)
- [gnucash/report/reports/standard/test/test-balsheet-pnl.scm](gnucash/report/reports/standard/test/test-balsheet-pnl.scm)
- [gnucash/report/reports/standard/test/test-income-gst.scm](gnucash/report/reports/standard/test/test-income-gst.scm)
- [gnucash/report/reports/standard/test/test-transaction.scm](gnucash/report/reports/standard/test/test-transaction.scm)
- [gnucash/report/reports/standard/trial-balance.scm](gnucash/report/reports/standard/trial-balance.scm)
- [gnucash/report/reports/standard/view-column.scm](gnucash/report/reports/standard/view-column.scm)
- [gnucash/report/reports/support/README](gnucash/report/reports/support/README)
- [gnucash/report/reports/support/balsheet-eg.css](gnucash/report/reports/support/balsheet-eg.css)
- [gnucash/report/reports/support/balsheet-eg.eguile.scm](gnucash/report/reports/support/balsheet-eg.eguile.scm)
- [gnucash/report/reports/support/receipt.css](gnucash/report/reports/support/receipt.css)
- [gnucash/report/reports/support/receipt.eguile.scm](gnucash/report/reports/support/receipt.eguile.scm)
- [gnucash/report/reports/support/taxinvoice.css](gnucash/report/reports/support/taxinvoice.css)
- [gnucash/report/reports/support/taxinvoice.eguile.scm](gnucash/report/reports/support/taxinvoice.eguile.scm)
- [gnucash/report/test/test-html-utilities-srfi64.scm](gnucash/report/test/test-html-utilities-srfi64.scm)
- [gnucash/report/test/test-report-utilities.scm](gnucash/report/test/test-report-utilities.scm)
- [gnucash/report/test/test-test-extras.scm](gnucash/report/test/test-test-extras.scm)
- [gnucash/report/trep-engine.scm](gnucash/report/trep-engine.scm)
- [libgnucash/app-utils/calculation/expression_parser.c](libgnucash/app-utils/calculation/expression_parser.c)
- [libgnucash/backend/xml/sixtp.cpp](libgnucash/backend/xml/sixtp.cpp)
- [libgnucash/engine/gnc-engine.h](libgnucash/engine/gnc-engine.h)
- [libgnucash/engine/qofid.cpp](libgnucash/engine/qofid.cpp)
- [libgnucash/engine/qofid.h](libgnucash/engine/qofid.h)
- [libgnucash/engine/qoflog.h](libgnucash/engine/qoflog.h)
- [po/gnucash-pot.cmake](po/gnucash-pot.cmake)

</details>



The GnuCash Reporting System is a flexible, Scheme-based infrastructure designed to extract financial data from the core engine and render it into human-readable formats. It leverages the Guile Scheme interpreter to provide a highly customizable environment for generating tables, charts, and styled documents.

## System Architecture

The reporting system is built on a layered architecture that separates data retrieval, business logic, and document rendering.

### Core Components
*   **Report Engine (`report-core`):** Manages report registration, option handling, and the lifecycle of a report instance.
*   **HTML Generation:** A suite of Scheme modules (`html-document.scm`, `html-table.scm`, `html-text.scm`) that provide an abstraction layer for building HTML documents without writing raw tags.
*   **Chart Rendering (`html-chart.scm`):** A modern interface to [Chart.js](https://www.chartjs.org/) for generating interactive bar, line, and pie charts using JSON-based configurations.
*   **Stylesheets:** Infrastructure for applying CSS and layout rules to generated HTML.

### Data Flow: Engine to HTML
The following diagram illustrates how data flows from the GnuCash Engine through the Scheme reporting layer to the final UI display.

**Report Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects Report"]
        View["View Report Tab"]
    end

    subgraph "Code Entity Space"
        Engine[("GnuCash Engine (C++)")]
        Scheme_Core["gnucash/report/report.scm"]
        Trep_Engine["gnucash/report/trep-engine.scm"]
        HTML_Doc["gnucash/report/html-document.scm"]
        Chart_JS["gnucash/report/html-chart.scm"]
        WebView["GncHtml (WebKit/GTK)"]
    end

    User --> Scheme_Core
    Scheme_Core -->|Query| Engine
    Engine -->|Account/Split Data| Trep_Engine
    Trep_Engine -->|Build SXML/HTML| HTML_Doc
    Trep_Engine -->|JSON Config| Chart_JS
    HTML_Doc -->|Rendered HTML| WebView
    Chart_JS -->|Canvas/JS| WebView
    WebView --> View
```
Sources: [gnucash/report/report.scm:1-41](), [gnucash/report/trep-engine.scm:42-65](), [gnucash/report/html-chart.scm:1-25]()

## The Transaction Report Engine (`trep-engine.scm`)

The `trep-engine.scm` is the most critical component of the reporting system. It serves as the foundational logic for the "Universal" Transaction Report and many derived reports.

### Key Capabilities
*   **Filtering:** Implements complex matchers for accounts, transactions, and reconcile status [gnucash/report/trep-engine.scm:116-133]().
*   **Sorting and Subtotaling:** Supports primary and secondary sort keys (e.g., date, account, amount) with corresponding subtotal calculations [gnucash/report/trep-engine.scm:85-102]().
*   **Multi-Currency Support:** Handles conversion to a common report currency or display of original amounts [gnucash/report/trep-engine.scm:109-115]().

### Core Functions
| Function | Role |
| :--- | :--- |
| `gnc:trep-options-generator` | Defines the UI options (dates, accounts, display toggles) [gnucash/report/trep-engine.scm:64](). |
| `gnc:trep-renderer` | The main execution loop: queries the engine, sorts results, and builds the HTML table [gnucash/report/trep-engine.scm:65](). |
| `gnc:lists->csv` | Utility to export the report data to CSV format [gnucash/report/trep-engine.scm:66](). |

Sources: [gnucash/report/trep-engine.scm:42-133]()

## HTML and Chart Generation

GnuCash uses an internal Scheme-based DSL to construct HTML. This prevents malformed HTML and allows for programmatic manipulation of complex tables.

### HTML Abstraction Layer
*   **`html-table.scm`**: Defines the `<html-table>` record type. Functions like `gnc:html-table-append-row!` allow reports to build grids dynamically [gnucash/report/html-table.scm:1-20]().
*   **`html-utilities.scm`**: Provides helper functions for creating anchors (links) to accounts, transactions, and invoices within reports [gnucash/report/html-utilities.scm:82-130]().

### Charting with Chart.js
The system was migrated from `jqplot` to `Chart.js` to support modern web standards.
*   **Implementation**: `html-chart.scm` defines the `<html-chart>` record [gnucash/report/html-chart.scm:148-161]().
*   **Data Structure**: Uses `nested-alist-set!` to build the complex JSON objects required by Chart.js [gnucash/report/html-chart.scm:87-113]().
*   **Types**: Supports `bar`, `line`, and `pie` charts [gnucash/report/html-chart.scm:144]().

**Chart Entity Association**
```mermaid
classDiagram
    class html_chart {
        +width
        +height
        +chart_options
        +currency_iso
        +gnc:html-chart-set-data-labels!()
        +gnc:html-chart-add-data-series!()
    }
    class JSON_Builder {
        +gnucash/json/builder
    }
    html_chart --> JSON_Builder : uses to generate Chart.js config
```
Sources: [gnucash/report/html-chart.scm:27-70](), [gnucash/report/html-chart.scm:148-161]()

## Standard Financial Reports

The repository contains a suite of standard reports located in `gnucash/report/reports/standard/`.

### Multi-column Reports (`balsheet-pnl.scm`)
This module provides the "Balance Sheet" and "Profit & Loss" reports. It uses a `:col-datum` record type to track balances across multiple dates [gnucash/report/reports/standard/balsheet-pnl.scm:41-48]().
*   **Key Logic**: `gnc:account-accumulate-at-dates` aggregates split data into specific time buckets [gnucash/report/reports/standard/balsheet-pnl.scm:39-40]().

### Business Reports
*   **Invoice Report (`invoice.scm`)**: Generates customer-facing invoices. It uses a custom CSS block (`base-css`) for print styling [gnucash/report/reports/standard/invoice.scm:36-45]().
*   **Owner Report (`new-owner-report.scm`)**: Summarizes transactions for a specific Customer, Vendor, or Employee [gnucash/report/reports/standard/new-owner-report.scm:87-107](). It includes JavaScript for interactive highlighting of linked transactions [gnucash/report/reports/standard/new-owner-report.scm:63-83]().

### Visual Reports
*   **Category Barchart (`category-barchart.scm`)**: Visualizes income and expenses over time. It supports "Stacked" charts and averaging (daily, weekly, monthly) [gnucash/report/reports/standard/category-barchart.scm:86-94]().

Sources: [gnucash/report/reports/standard/balsheet-pnl.scm:1-60](), [gnucash/report/reports/standard/invoice.scm:1-45](), [gnucash/report/reports/standard/new-owner-report.scm:1-107](), [gnucash/report/reports/standard/category-barchart.scm:1-122]()

## Utilities and Helpers

### Report Utilities (`report-utilities.scm`)
This file contains essential financial math and account traversal helpers:
*   **Collectors**: `gnc:make-commodity-collector` and `gnc:make-value-collector` are used to sum amounts across different currencies [gnucash/report/report-utilities.scm:53-54]().
*   **Account Helpers**: `gnc:account-get-balance-at-date` and `gnc:account-get-comm-value-at-date` interface directly with the engine to retrieve historical data [gnucash/report/report-utilities.scm:59-63]().

### Commodity Utilities (`commodity-utilities.scm`)
Handles exchange rates and price lookups:
*   **Price Discovery**: `gnc:pricealist-lookup-nearest-in-time` finds the closest available price for a commodity at a given report date [gnucash/report/commodity-utilities.scm:43]().
*   **Exchange Functions**: `gnc:make-exchange-function` creates a closure that can convert any `gnc-monetary` value to the report's target currency [gnucash/report/commodity-utilities.scm:51]().

Sources: [gnucash/report/report-utilities.scm:1-100](), [gnucash/report/commodity-utilities.scm:1-60]()

---

# Page: Scripting and Bindings

# Scripting and Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/engine.i](bindings/engine.i)
- [bindings/guile/CMakeLists.txt](bindings/guile/CMakeLists.txt)
- [bindings/guile/business-core.scm](bindings/guile/business-core.scm)
- [bindings/guile/engine.scm](bindings/guile/engine.scm)
- [bindings/guile/gnc-guile-bindings.c](bindings/guile/gnc-guile-bindings.c)
- [bindings/guile/gnc-numeric.scm](bindings/guile/gnc-numeric.scm)
- [bindings/guile/gnc-optiondb.i](bindings/guile/gnc-optiondb.i)
- [bindings/guile/options.scm](bindings/guile/options.scm)
- [bindings/guile/test/test-gnc-option-scheme-output.scm](bindings/guile/test/test-gnc-option-scheme-output.scm)
- [bindings/guile/test/test-options.scm](bindings/guile/test/test-options.scm)
- [bindings/python/__init__.py](bindings/python/__init__.py)
- [bindings/python/deprecation.py](bindings/python/deprecation.py)
- [bindings/python/example_scripts/account_analysis.py](bindings/python/example_scripts/account_analysis.py)
- [bindings/python/example_scripts/change_tax_code.py](bindings/python/example_scripts/change_tax_code.py)
- [bindings/python/example_scripts/gnc_convenience.py](bindings/python/example_scripts/gnc_convenience.py)
- [bindings/python/example_scripts/gncinvoice_jinja.py](bindings/python/example_scripts/gncinvoice_jinja.py)
- [bindings/python/example_scripts/gncinvoicefkt.py](bindings/python/example_scripts/gncinvoicefkt.py)
- [bindings/python/example_scripts/latex_invoices.py](bindings/python/example_scripts/latex_invoices.py)
- [bindings/python/example_scripts/new_book_with_opening_balances.py](bindings/python/example_scripts/new_book_with_opening_balances.py)
- [bindings/python/example_scripts/priceDB_test.py](bindings/python/example_scripts/priceDB_test.py)
- [bindings/python/example_scripts/price_database_example.py](bindings/python/example_scripts/price_database_example.py)
- [bindings/python/example_scripts/qof.py](bindings/python/example_scripts/qof.py)
- [bindings/python/example_scripts/quotes_historic.py](bindings/python/example_scripts/quotes_historic.py)
- [bindings/python/example_scripts/rest-api/README](bindings/python/example_scripts/rest-api/README)
- [bindings/python/example_scripts/rest-api/gnucash_rest.py](bindings/python/example_scripts/rest-api/gnucash_rest.py)
- [bindings/python/example_scripts/simple_book.py](bindings/python/example_scripts/simple_book.py)
- [bindings/python/example_scripts/simple_business_create.py](bindings/python/example_scripts/simple_business_create.py)
- [bindings/python/example_scripts/simple_invoice_insert.py](bindings/python/example_scripts/simple_invoice_insert.py)
- [bindings/python/example_scripts/simple_session.py](bindings/python/example_scripts/simple_session.py)
- [bindings/python/example_scripts/simple_sqlite_create.py](bindings/python/example_scripts/simple_sqlite_create.py)
- [bindings/python/example_scripts/simple_test.py](bindings/python/example_scripts/simple_test.py)
- [bindings/python/example_scripts/str_methods.py](bindings/python/example_scripts/str_methods.py)
- [bindings/python/example_scripts/test_imbalance_transaction.py](bindings/python/example_scripts/test_imbalance_transaction.py)
- [bindings/python/function_class.py](bindings/python/function_class.py)
- [bindings/python/gnucash_business.py](bindings/python/gnucash_business.py)
- [bindings/python/gnucash_core.i](bindings/python/gnucash_core.i)
- [bindings/python/gnucash_core.py](bindings/python/gnucash_core.py)
- [bindings/python/tests/CMakeLists.txt](bindings/python/tests/CMakeLists.txt)
- [bindings/python/tests/runTests.py.in](bindings/python/tests/runTests.py.in)
- [bindings/python/tests/test_account.py](bindings/python/tests/test_account.py)
- [bindings/python/tests/test_book.py](bindings/python/tests/test_book.py)
- [bindings/python/tests/test_business.py](bindings/python/tests/test_business.py)
- [bindings/python/tests/test_commodity.py](bindings/python/tests/test_commodity.py)
- [bindings/python/tests/test_function_class.py](bindings/python/tests/test_function_class.py)
- [bindings/python/tests/test_gettext.py](bindings/python/tests/test_gettext.py)
- [bindings/python/tests/test_numeric.py](bindings/python/tests/test_numeric.py)
- [bindings/python/tests/test_price_and_wrapping.py](bindings/python/tests/test_price_and_wrapping.py)
- [bindings/python/tests/test_query.py](bindings/python/tests/test_query.py)
- [bindings/python/tests/test_session.py](bindings/python/tests/test_session.py)
- [bindings/python/tests/test_split.py](bindings/python/tests/test_split.py)
- [bindings/python/tests/test_transaction.py](bindings/python/tests/test_transaction.py)
- [bindings/python/time64.i](bindings/python/time64.i)
- [common/base-typemaps.i](common/base-typemaps.i)
- [common/test-core/unittest-support.i](common/test-core/unittest-support.i)
- [gnucash/gnome-utils/gnc-menu-extensions.scm](gnucash/gnome-utils/gnc-menu-extensions.scm)
- [gnucash/gnome-utils/gnome-utils.scm](gnucash/gnome-utils/gnome-utils.scm)
- [gnucash/import-export/qif-imp/qif-dialog-utils.scm](gnucash/import-export/qif-imp/qif-dialog-utils.scm)
- [gnucash/import-export/qif-imp/qif-file.scm](gnucash/import-export/qif-imp/qif-file.scm)
- [gnucash/import-export/qif-imp/qif-guess-map.scm](gnucash/import-export/qif-imp/qif-guess-map.scm)
- [gnucash/import-export/qif-imp/qif-import.scm](gnucash/import-export/qif-imp/qif-import.scm)
- [gnucash/import-export/qif-imp/qif-merge-groups.scm](gnucash/import-export/qif-imp/qif-merge-groups.scm)
- [gnucash/import-export/qif-imp/qif-objects.scm](gnucash/import-export/qif-imp/qif-objects.scm)
- [gnucash/import-export/qif-imp/qif-parse.scm](gnucash/import-export/qif-imp/qif-parse.scm)
- [gnucash/import-export/qif-imp/qif-to-gnc.scm](gnucash/import-export/qif-imp/qif-to-gnc.scm)
- [gnucash/import-export/qif-imp/qif-utils.scm](gnucash/import-export/qif-imp/qif-utils.scm)
- [gnucash/import-export/qif-imp/string.scm](gnucash/import-export/qif-imp/string.scm)
- [gnucash/python/CMakeLists.txt](gnucash/python/CMakeLists.txt)
- [gnucash/python/gncmod-python.c](gnucash/python/gncmod-python.c)
- [gnucash/python/init.py](gnucash/python/init.py)
- [gnucash/python/pycons/console.py](gnucash/python/pycons/console.py)
- [gnucash/python/pycons/ishell.py](gnucash/python/pycons/ishell.py)
- [gnucash/python/pycons/shell.py](gnucash/python/pycons/shell.py)
- [libgnucash/engine/gnc-option-impl.cpp](libgnucash/engine/gnc-option-impl.cpp)
- [libgnucash/engine/gnc-option-impl.hpp](libgnucash/engine/gnc-option-impl.hpp)
- [libgnucash/engine/gnc-option-uitype.hpp](libgnucash/engine/gnc-option-uitype.hpp)
- [libgnucash/engine/gnc-option.cpp](libgnucash/engine/gnc-option.cpp)
- [libgnucash/engine/gnc-option.hpp](libgnucash/engine/gnc-option.hpp)
- [libgnucash/engine/gnc-optiondb-impl.hpp](libgnucash/engine/gnc-optiondb-impl.hpp)
- [libgnucash/engine/gnc-optiondb.cpp](libgnucash/engine/gnc-optiondb.cpp)
- [libgnucash/engine/gnc-optiondb.h](libgnucash/engine/gnc-optiondb.h)
- [libgnucash/engine/gnc-optiondb.hpp](libgnucash/engine/gnc-optiondb.hpp)

</details>



GnuCash provides extensive scripting capabilities through two primary languages: **Guile Scheme** and **Python**. These bindings allow developers to manipulate the financial engine, manage business objects, and extend application functionality without modifying the core C/C++ source code. The bindings are largely generated using **SWIG** (Simplified Wrapper and Interface Generator), which bridges the gap between the C/C++ Engine and the high-level scripting environments.

## Architecture Overview

The scripting infrastructure is divided into the low-level C-style API (direct mappings of C functions) and high-level "idiomatic" wrappers that provide a more natural interface for Scheme and Python developers.

### Data Flow and Layering

```mermaid
graph TD
    subgraph "Scripting Space"
        PY_HI["Python High-Level (gnucash_core.py)"]
        SCM_HI["Scheme High-Level (engine.scm)"]
        PY_LOW["Python C-API (gnucash_core_c.py)"]
        SCM_LOW["Scheme C-API (sw_engine)"]
    end

    subgraph "Binding Layer (SWIG)"
        SWIG_PY["gnucash_core.c (Generated)"]
        SWIG_SCM["swig-engine.cpp (Generated)"]
        IMAPS["base-typemaps.i / engine.i"]
    end

    subgraph "Core Engine (C/C++)"
        ENGINE["libgnucash/engine"]
        BUSINESS["Business Core"]
        QOF["Query Object Framework (QOF)"]
    end

    PY_HI --> PY_LOW
    PY_LOW --> SWIG_PY
    SCM_HI --> SCM_LOW
    SCM_LOW --> SWIG_SCM
    SWIG_PY --> ENGINE
    SWIG_SCM --> ENGINE
    IMAPS -.-> SWIG_PY
    IMAPS -.-> SWIG_SCM
    ENGINE --> QOF
    ENGINE --> BUSINESS
```
**Sources:** [bindings/python/gnucash_core.py:55-88](), [bindings/engine.i:21-59](), [bindings/guile/CMakeLists.txt:13-23]()

## SWIG Interface Definitions

SWIG interface files (`.i`) define how C/C++ types are translated into scripting objects. These files handle memory management, type conversion (typemaps), and module organization.

### Key Interface Files
*   **`base-typemaps.i`**: Shared between Python and Guile. It defines how fundamental types like `gnc_numeric`, `GncGUID`, and `time64` are converted to native script types [common/base-typemaps.i:1-80]().
*   **`engine.i`**: The primary interface for the core engine, including `Account`, `Transaction`, `Split`, and `GncBudget` [bindings/engine.i:21-55]().
*   **`gnc-optiondb.i`**: Provides Guile access to the C++ `GncOptionDB` system, handling complex C++ types like `std::unique_ptr` and `std::string` [bindings/guile/gnc-optiondb.i:24-60]().

### Typemap Implementation Example: time64
The `time64` typemap converts GnuCash's internal 64-bit timestamps into Python `datetime` objects or Scheme integers.

| Direction | C Type | Script Type | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **In** | `time64` | `datetime.date` | Uses `gnc_mktime` to generate C timestamp [bindings/python/time64.c:43-50]() |
| **Out** | `time64` | `datetime` | Uses `gnc_localtime_r` for conversion [bindings/python/time64.c:105-116]() |

**Sources:** [common/base-typemaps.i:67-71](), [bindings/python/time64.i:35-116]()

## Guile Scheme Bindings

Guile is the primary extension language for GnuCash, used for the reporting system and complex importers like QIF.

### Module Structure
*   **`(gnucash engine)`**: The entry point for engine access, re-exporting modules like `business-core` and `gnc-numeric` [bindings/guile/engine.scm:20-32]().
*   **`(gnucash core-utils)`**: Provides access to application-wide utilities and preferences [bindings/guile/CMakeLists.txt:4-10]().
*   **`business-core.scm`**: Interfaces with the Small Business module (Invoices, Customers, Vendors).

### Data Accumulation and Queries
The Guile bindings include specialized C++ helpers for performance-heavy operations, such as `gnc_account_accumulate_to_dates`, which scans account splits and returns a Scheme list of balances at specific dates [bindings/engine.i:78-84]().

**Sources:** [bindings/guile/engine.scm:20-32](), [bindings/engine.i:60-91](), [bindings/guile/CMakeLists.txt:133-144]()

## Python Bindings

Python bindings are provided via the `gnucash` module. They allow standalone scripts to manipulate GnuCash data files (XML or SQL).

### Implementation Layers
1.  **C-Style API (`gnucash_core_c`)**: A direct translation of C functions (e.g., `qof_session_begin`). This is the raw output from SWIG [bindings/python/gnucash_core.py:103-120]().
2.  **High-Level API (`gnucash_core.py`)**: Pythonic classes (e.g., `Session`, `Account`, `Transaction`) that wrap the raw pointers and provide methods like `account.GetName()` [bindings/python/gnucash_core.py:91-99]().

### Python Class Association

```mermaid
classDiagram
    class Session {
        +begin(uri, ignore_lock)
        +save()
        +end()
        +get_book()
    }
    class Book {
        +get_root_account()
        +get_table()
    }
    class Account {
        +GetName()
        +GetBalance()
        +GetCommodity()
    }
    Session --> Book : manages
    Book --> Account : contains root
```
**Sources:** [bindings/python/gnucash_core.py:96-100](), [gnucash/python/init.py:38-49]()

### Embedded Python Console
GnuCash includes an optional embedded Python console (based on `pycons`) that can be initialized during application startup. It provides a live environment where `gnucash.Session` and other core objects are pre-loaded [gnucash/python/init.py:52-70]().

*   **Initialization**: Triggered via `gnucash --extra` [gnucash/python/init.py:15-19]().
*   **GUI Integration**: The `Console` class inherits from `cons.Console` and integrates with GTK for rendering and event handling [gnucash/python/init.py:52-69]().

**Sources:** [gnucash/python/init.py:1-134](), [bindings/python/gnucash_core.py:26-50]()

## Scripting in Importers: QIF Case Study

The QIF importer is a significant consumer of the Scheme bindings, demonstrating how scripting handles complex data transformation.

### Key Script Entities
*   **`qif-to-gnc.scm`**: The main logic for transforming QIF transactions into a GnuCash account tree. It uses `xaccMallocAccount` and `xaccAccountBeginEdit` to build the hierarchy [gnucash/import-export/qif-imp/qif-to-gnc.scm:58-60, 128-162]().
*   **`qif-parse.scm`**: Handles domain-specific parsing, such as Y2K year fixing and account type mapping (e.g., mapping "bank" to `GNC-BANK-TYPE`) [gnucash/import-export/qif-imp/qif-parse.scm:118-170]().

**Sources:** [gnucash/import-export/qif-imp/qif-to-gnc.scm:28-40](), [gnucash/import-export/qif-imp/qif-parse.scm:26-38]()

## Testing Infrastructure

Bindings are verified through an extensive test suite located in `bindings/python/tests`.

*   **Test Runner**: `runTests.py.in` coordinates the execution of the test suite in the build environment [bindings/python/tests/CMakeLists.txt:10-13]().
*   **Coverage**: Tests cover core entities including `Account`, `Transaction`, `Commodity`, and `Business` objects [bindings/python/tests/CMakeLists.txt:17-30]().

**Sources:** [bindings/python/tests/CMakeLists.txt:1-33]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/ca.po](po/ca.po)
- [po/cs.po](po/cs.po)
- [po/da.po](po/da.po)
- [po/de.po](po/de.po)
- [po/en_AU.po](po/en_AU.po)
- [po/en_GB.po](po/en_GB.po)
- [po/en_NZ.po](po/en_NZ.po)
- [po/eu.po](po/eu.po)
- [po/fa.po](po/fa.po)
- [po/fr.po](po/fr.po)
- [po/glossary/ar.po](po/glossary/ar.po)
- [po/glossary/bg.po](po/glossary/bg.po)
- [po/glossary/ca.po](po/glossary/ca.po)
- [po/glossary/da.po](po/glossary/da.po)
- [po/glossary/de.po](po/glossary/de.po)
- [po/glossary/de_CH.po](po/glossary/de_CH.po)
- [po/glossary/fr.po](po/glossary/fr.po)
- [po/glossary/gnc-glossary.txt](po/glossary/gnc-glossary.txt)
- [po/glossary/he.po](po/glossary/he.po)
- [po/glossary/hu.po](po/glossary/hu.po)
- [po/glossary/lt.po](po/glossary/lt.po)
- [po/glossary/nb.po](po/glossary/nb.po)
- [po/glossary/pt_BR.po](po/glossary/pt_BR.po)
- [po/glossary/ru.po](po/glossary/ru.po)
- [po/glossary/zh_CN.po](po/glossary/zh_CN.po)
- [po/gu.po](po/gu.po)
- [po/he.po](po/he.po)
- [po/hi.po](po/hi.po)
- [po/hu.po](po/hu.po)
- [po/ja.po](po/ja.po)
- [po/nb.po](po/nb.po)
- [po/ne.po](po/ne.po)
- [po/nl.po](po/nl.po)
- [po/pl.po](po/pl.po)
- [po/pt.po](po/pt.po)
- [po/pt_BR.po](po/pt_BR.po)
- [po/rw.po](po/rw.po)
- [po/sk.po](po/sk.po)
- [po/sv.po](po/sv.po)
- [po/tr.po](po/tr.po)
- [po/uk.po](po/uk.po)
- [po/zh_CN.po](po/zh_CN.po)

</details>



GnuCash's internationalization (i18n) system enables the software to be translated and used in multiple languages. This page explains how translation is implemented in the codebase, covering the technical architecture from string marking to runtime display, and the tools and processes used for translation management.

For deep technical details on the implementation, see the child pages:
- [Translation System](#6.1) — Detailed description of the PO-based workflow, `gettext` pipeline, and Weblate integration.
- [Glossary and Terminology](#6.2) — Documentation of the glossary infrastructure for consistent financial terminology.

## Translation System Architecture

GnuCash uses the GNU `gettext` framework for internationalization. This system follows a well-established workflow:

1. Developers mark strings for translation in source code.
2. These strings are extracted to create a template file (`.pot`).
3. Translators create language-specific files (`.po`) containing translations, often managed via [Weblate](https://hosted.weblate.org/projects/gnucash/).
4. At runtime, GnuCash loads the appropriate binary translations (`.mo`) based on the user's locale.

### Translation Workflow Diagram

The diagram below illustrates the complete translation workflow:

```mermaid
flowchart TD
    SourceFiles["Source Files\nC/C++, Scheme, UI Templates"] --> POTFILESIN["po/POTFILES.in\n(Manifest of translatable files)"]
    POTFILESIN --> XGetText["xgettext Extraction\n(via CMake)"]
    XGetText --> POTFile["po/gnucash.pot\n(Template File)"]
    POTFile --> Weblate["Weblate Integration\n(Hosted Translation)"]
    Weblate --> LanguagePO["Language PO Files\n(po/de.po, po/fr.po, etc.)"]
    LanguagePO --> MsgFmt["msgfmt\n(Compile to Binary)"]
    MsgFmt --> MOFiles["MO Files\n(Binary Translation)"]
    MOFiles --> Runtime["GnuCash Runtime\n(gettext/bindtextdomain)"]
    Runtime --> TranslatedUI["Translated User Interface"]
```

Sources: [po/de.po:42-56](), [po/POTFILES.in:1-20]()

### Translation Files Organization

The GnuCash repository includes translation files for dozens of languages, organized in the `po/` directory:

```mermaid
flowchart TD
    PODir["po/ Directory"] --> POTFILESIN["POTFILES.in\n(Source Manifest)"]
    PODir --> LanguageFiles["PO Language Files"]
    LanguageFiles --> DE["de.po (German)"]
    LanguageFiles --> FR["fr.po (French)"]
    LanguageFiles --> ZH["zh_CN.po (Chinese)"]
    LanguageFiles --> HE["he.po (Hebrew)"]
    PODir --> GlossaryDir["po/glossary/"]
    GlossaryDir --> GlossaryFiles["gnc-glossary.txt\n(Master Terminology)"]
```

Sources: [po/de.po:1-35](), [po/fr.po:1-40](), [po/zh_CN.po:1-39](), [po/he.po:1-8](), [po/glossary/gnc-glossary.txt]()

## Code Implementation

### String Marking for Translation

GnuCash uses different methods to mark strings for translation depending on the file type:

#### C/C++ Source Files
C and C++ files use the `_()` macro (an alias for `gettext`) to mark translatable strings:
[libgnucash/engine/gnc-option-date.cpp:264-288]()

#### Scheme/Guile Files
Scheme files use the `(_ "string")` syntax, often processed by `scheme-format`:
[bindings/guile/date-utilities.scm:519-522]()

#### UI Template Files
GTK Builder XML files use the `translatable="yes"` attribute, which is extracted by the build system.

### Code to Translation Mapping

This diagram bridges the "Code Entity Space" (source files and functions) to the "Natural Language Space" (translated strings):

```mermaid
flowchart LR
    subgraph "Code_Entity_Space"
        CppOption["libgnucash/engine/gnc-option-date.cpp\n_(\"Start of this year\")"]
        ScmUtil["bindings/guile/date-utilities.scm\n(msgid \"~a to ~a\")"]
        TopLevel["gnucash/gnome/top-level.c\n_(\"B...\")"]
    end
    
    subgraph "Translation_Space"
        DE_PO["po/de.po\nmsgstr \"Anfang dieses Jahres\""]
        HE_PO["po/he.po\nmsgstr \"תחילת שנה נוכחית\""]
        HU_PO["po/hu.po\nmsgstr \"Folyó év kezdete\""]
    end
    
    CppOption --> DE_PO
    CppOption --> HE_PO
    CppOption --> HU_PO
```

Sources: [libgnucash/engine/gnc-option-date.cpp:264-265](), [po/de.po:71-72](), [po/he.po:39-40](), [po/hu.po:42-43]()

## Translation File Structure

Each language-specific translation file follows the GNU `gettext` PO file format, including metadata, plural forms, and location references.

| Field | Description | Example (from `po/de.po`) |
| :--- | :--- | :--- |
| `Project-Id-Version` | Version of the translation | `GnuCash 5.16` |
| `POT-Creation-Date` | When the template was generated | `2026-06-20 15:18-0700` |
| `Plural-Forms` | Rules for pluralization | `nplurals=2; plural=n != 1;` |
| `msgid` | The original English string | `Start of accounting period` |
| `msgstr` | The translated string | `Anfang der Buchführungsperiode` |

Sources: [po/de.po:43-55](), [po/de.po:112-115]()

## Supported Languages

GnuCash currently supports a wide array of languages. Metadata in the PO headers identifies the translation teams and Weblate projects.

*   **German (de):** [po/de.po:49-51]()
*   **Hungarian (hu):** [po/hu.po:20-22]()
*   **Chinese (zh_CN):** [po/zh_CN.po:48-50]()
*   **Hebrew (he):** [po/he.po:17-19]()
*   **French (fr):** [po/fr.po:52-54]()
*   **Dutch (nl):** [po/nl.po:29-31]()
*   **Portuguese (pt/pt_BR):** [po/pt.po:16-18](), [po/pt_BR.po:31-33]()
*   **Japanese (ja):** [po/ja.po:29-31]()
*   **Ukrainian (uk):** [po/uk.po:22-24]()
*   **Norwegian (nb):** [po/nb.po:22-24]()

## Glossary and Terminology

To maintain consistency across financial terms (e.g., "Equity", "Liability", "Split"), GnuCash utilizes a glossary system. Translators use these glossaries to ensure that accounting jargon is translated consistently within a specific language.

For details, see [Glossary and Terminology](#6.2).

Sources: [po/glossary/gnc-glossary.txt](), [po/glossary/hu.po]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bindings/guile/test/CMakeLists.txt](bindings/guile/test/CMakeLists.txt)
- [bindings/python/CMakeLists.txt](bindings/python/CMakeLists.txt)
- [cmake/CMakeLists.txt](cmake/CMakeLists.txt)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/cmake_modules/GncAddSwigCommand.cmake](common/cmake_modules/GncAddSwigCommand.cmake)
- [common/cmake_modules/MacroAddSourceFileCompileFlags.cmake](common/cmake_modules/MacroAddSourceFileCompileFlags.cmake)
- [common/cmake_modules/MakeDistFiles.cmake](common/cmake_modules/MakeDistFiles.cmake)
- [common/test-core/CMakeLists.txt](common/test-core/CMakeLists.txt)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/gnucash-cli.1.in](doc/gnucash-cli.1.in)
- [doc/gnucash.1.in](doc/gnucash.1.in)
- [gnucash/CMakeLists.txt](gnucash/CMakeLists.txt)
- [gnucash/gnome-utils/CMakeLists.txt](gnucash/gnome-utils/CMakeLists.txt)
- [gnucash/gnome-utils/test/CMakeLists.txt](gnucash/gnome-utils/test/CMakeLists.txt)
- [gnucash/gnome/CMakeLists.txt](gnucash/gnome/CMakeLists.txt)
- [gnucash/html/CMakeLists.txt](gnucash/html/CMakeLists.txt)
- [gnucash/import-export/qif-imp/CMakeLists.txt](gnucash/import-export/qif-imp/CMakeLists.txt)
- [gnucash/report/CMakeLists.txt](gnucash/report/CMakeLists.txt)
- [gnucash/report/reports/CMakeLists.txt](gnucash/report/reports/CMakeLists.txt)
- [gnucash/report/stylesheets/CMakeLists.txt](gnucash/report/stylesheets/CMakeLists.txt)
- [gnucash/report/test/CMakeLists.txt](gnucash/report/test/CMakeLists.txt)
- [libgnucash/app-utils/CMakeLists.txt](libgnucash/app-utils/CMakeLists.txt)
- [libgnucash/app-utils/test/CMakeLists.txt](libgnucash/app-utils/test/CMakeLists.txt)
- [libgnucash/engine/CMakeLists.txt](libgnucash/engine/CMakeLists.txt)
- [libgnucash/engine/test/CMakeLists.txt](libgnucash/engine/test/CMakeLists.txt)
- [libgnucash/tax/CMakeLists.txt](libgnucash/tax/CMakeLists.txt)
- [po/CMakeLists.txt](po/CMakeLists.txt)
- [po/POTFILES.in](po/POTFILES.in)
- [po/ca.po](po/ca.po)
- [po/cs.po](po/cs.po)
- [po/da.po](po/da.po)
- [po/de.po](po/de.po)
- [po/el.po](po/el.po)
- [po/en_AU.po](po/en_AU.po)
- [po/en_GB.po](po/en_GB.po)
- [po/en_NZ.po](po/en_NZ.po)
- [po/es.po](po/es.po)
- [po/es_NI.po](po/es_NI.po)
- [po/eu.po](po/eu.po)
- [po/fa.po](po/fa.po)
- [po/fi.po](po/fi.po)
- [po/fr.po](po/fr.po)
- [po/glossary/CMakeLists.txt](po/glossary/CMakeLists.txt)
- [po/glossary/ar.po](po/glossary/ar.po)
- [po/glossary/bg.po](po/glossary/bg.po)
- [po/glossary/ca.po](po/glossary/ca.po)
- [po/glossary/da.po](po/glossary/da.po)
- [po/glossary/de.po](po/glossary/de.po)
- [po/glossary/de_CH.po](po/glossary/de_CH.po)
- [po/glossary/el.po](po/glossary/el.po)
- [po/glossary/es.po](po/glossary/es.po)
- [po/glossary/fr.po](po/glossary/fr.po)
- [po/glossary/gnc-glossary.txt](po/glossary/gnc-glossary.txt)
- [po/glossary/he.po](po/glossary/he.po)
- [po/glossary/hr.po](po/glossary/hr.po)
- [po/glossary/hu.po](po/glossary/hu.po)
- [po/glossary/it.po](po/glossary/it.po)
- [po/glossary/lt.po](po/glossary/lt.po)
- [po/glossary/nb.po](po/glossary/nb.po)
- [po/glossary/nl.po](po/glossary/nl.po)
- [po/glossary/pl.po](po/glossary/pl.po)
- [po/glossary/pt.po](po/glossary/pt.po)
- [po/glossary/pt_BR.po](po/glossary/pt_BR.po)
- [po/glossary/ru.po](po/glossary/ru.po)
- [po/glossary/rw.po](po/glossary/rw.po)
- [po/glossary/sk.po](po/glossary/sk.po)
- [po/glossary/sv.po](po/glossary/sv.po)
- [po/glossary/vi.po](po/glossary/vi.po)
- [po/glossary/zh_CN.po](po/glossary/zh_CN.po)
- [po/glossary/zh_TW.po](po/glossary/zh_TW.po)
- [po/gu.po](po/gu.po)
- [po/he.po](po/he.po)
- [po/hi.po](po/hi.po)
- [po/hr.po](po/hr.po)
- [po/hu.po](po/hu.po)
- [po/id.po](po/id.po)
- [po/it.po](po/it.po)
- [po/ja.po](po/ja.po)
- [po/kn.po](po/kn.po)
- [po/nb.po](po/nb.po)
- [po/ne.po](po/ne.po)
- [po/nl.po](po/nl.po)
- [po/pl.po](po/pl.po)
- [po/pt.po](po/pt.po)
- [po/pt_BR.po](po/pt_BR.po)
- [po/ru.po](po/ru.po)
- [po/rw.po](po/rw.po)
- [po/sk.po](po/sk.po)
- [po/sv.po](po/sv.po)
- [po/ta.po](po/ta.po)
- [po/te.po](po/te.po)
- [po/tr.po](po/tr.po)
- [po/uk.po](po/uk.po)
- [po/ur.po](po/ur.po)
- [po/zh_CN.po](po/zh_CN.po)
- [po/zh_TW.po](po/zh_TW.po)

</details>



## Purpose and Scope

The Translation System in GnuCash provides internationalization (i18n) and localization (L10n) capabilities, enabling the application to be used in multiple languages worldwide. The system is built upon the GNU `gettext` framework, facilitating the extraction of strings from diverse source types including C/C++, Scheme (Guile), and Glade UI definitions. It integrates with Weblate for community-driven translations and maintains a specialized glossary for financial terminology.

## Translation System Architecture

The GnuCash translation infrastructure follows the standard GNU gettext workflow, organizing translations by language and providing mechanisms for extracting, updating, and compiling translation files.

### Data Flow and Pipeline

```mermaid
flowchart TD
    subgraph "Source Code Space"
        C_SRC["C/C++ Source (.c, .cpp)"]
        SCM_SRC["Scheme Source (.scm)"]
        UI_SRC["Glade/XML (.glade, .xml.in)"]
    end

    subgraph "Extraction & Manifest"
        POTFILES["POTFILES.in (Manifest)"]
        XGETTEXT["xgettext / intltool"]
    end

    subgraph "Translation Space"
        POT["gnucash.pot (Template)"]
        WEBLATE["Weblate Integration"]
        PO_FILES["Language Files (.po)"]
        GLOSSARY["Glossary System (po/glossary/)"]
    end

    subgraph "Build & Runtime"
        MSGFMT["msgfmt (Compiler)"]
        MO_FILES["Compiled Files (.mo)"]
        GETTEXT_CALL["gettext() / _() Call"]
        UI_DISPLAY["Localized UI"]
    end

    C_SRC & SCM_SRC & UI_SRC --> POTFILES
    POTFILES --> XGETTEXT
    XGETTEXT --> POT
    POT --> PO_FILES
    PO_FILES <--> WEBLATE
    GLOSSARY -.-> PO_FILES
    PO_FILES --> MSGFMT
    MSGFMT --> MO_FILES
    MO_FILES --> GETTEXT_CALL
    GETTEXT_CALL --> UI_DISPLAY
```

**Diagram: Translation System Architecture**

Sources: [po/POTFILES.in:1-100](), [po/de.po:40-56](), [po/fr.po:42-50]()

## Manifest and Extraction

The `POTFILES.in` file acts as the master manifest for the translation system. It lists every source file in the repository that contains translatable strings.

### Source File Types
- **C/C++**: Files like `gnucash/gnome-utils/gnc-main-window.cpp` [po/POTFILES.in:175]() use macros like `_()` for immediate translation.
- **Scheme**: Files like `bindings/guile/date-utilities.scm` [po/POTFILES.in:7]() use the `(_ "string")` syntax.
- **XML/Desktop**: Files like `gnucash/gnome/gnucash.desktop.in.in` [po/POTFILES.in:111]() and `gnucash.appdata.xml.in.in` [po/POTFILES.in:110]() use `intltool` markers.

Sources: [po/POTFILES.in:1-200]()

## Translation Files Organization

Translations are organized in the `po/` directory. Each language has a corresponding `.po` file containing the mapping between the original English `msgid` and the localized `msgstr`.

### PO File Structure and Plural Forms
Each `.po` file contains a header defining the `Plural-Forms` logic, which varies significantly between languages.

| Language | PO File | Plural-Forms Definition |
| :--- | :--- | :--- |
| German | `po/de.po` | `nplurals=2; plural=n != 1;` [po/de.po:55]() |
| Hungarian | `po/hu.po` | `nplurals=1; plural=0;` [po/hu.po:26]() |
| Croatian | `po/hr.po` | `nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);` [po/hr.po:19-20]() |
| French | `po/fr.po` | `nplurals=2; plural=n > 1;` [po/fr.po:58]() |

### Code-to-Language Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        GNC_DATE["gnc-option-date.cpp"]
        DATE_SCM["date-utilities.scm"]
        PERIOD_C["gnc-period-select.c"]
    end

    subgraph "Common msgid"
        START_YEAR["'Start of this year'"]
    end

    subgraph "Localized msgstr"
        DE["'Anfang dieses Jahres' (de.po)"]
        FR["'Début de l'année courante' (fr.po)"]
        ZH["'今年初' (zh_CN.po)"]
        HE["'תחילת שנה נוכחית' (he.po)"]
    end

    GNC_DATE -- "msgid" --> START_YEAR
    DATE_SCM -- "msgid" --> START_YEAR
    PERIOD_C -- "msgid" --> START_YEAR

    START_YEAR --> DE
    START_YEAR --> FR
    START_YEAR --> ZH
    START_YEAR --> HE
```

**Diagram: Cross-Source String Aggregation**

Sources: [po/de.po:68-72](), [po/fr.po:71-75](), [po/zh_CN.po:67-71](), [po/he.po:36-40]()

## Glossary System

GnuCash maintains a glossary in `po/glossary/` to standardize financial terminology. This prevents inconsistencies where different translators might use different terms for concepts like "Invoice", "Bill", or "Equity".

| English Term | Context / Usage | Translation Example (ES) |
| :--- | :--- | :--- |
| Invoice | Customer billing | `Factura` [po/es.po:27]() |
| Bill | Vendor billing | `Minuta` [po/es.po:29]() |
| Equity | Accounting equation | `Patrimonio` [po/es.po:50]() |

Sources: [po/es.po:24-83](), [po/it.po:14-42]()

## Weblate Integration

The project utilizes Weblate for continuous translation. The PO file headers track this integration via `X-Generator` and `Language-Team` fields.

- **Weblate Project**: `https://hosted.weblate.org/projects/gnucash/gnucash/` [po/de.po:49-50]()
- **Bug Reporting**: Translation errors are directed to the GnuCash Bugzilla under the `Translations` component [po/de.po:44-45]().

Sources: [po/de.po:43-56](), [po/nl.po:23-38]()

## Implementation Details

### String Extraction from Scheme
Translatable strings in Scheme are often formatted using `scheme-format`.
- **Source**: `bindings/guile/date-utilities.scm:519`
- **Entry**:
  ```po
  #, scheme-format
  msgid "Tried to look up an undefined date symbol '~a'..."
  msgstr "Versuch, ein undefiniertes Datumssymbol »~a«..."
  ```
Sources: [po/de.po:58-66](), [po/hu.po:29-37]()

### UI Definition Integration
Glade files and Desktop entries are processed by `intltool` to extract strings into the `.pot` template. The build system then merges these back during the installation phase.
- **Desktop Entry**: `gnucash/gnome/gnucash.desktop.in.in` [po/POTFILES.in:111]()
- **AppData**: `gnucash/gnome/gnucash.appdata.xml.in.in` [po/POTFILES.in:110]()

Sources: [po/POTFILES.in:110-115]()

## Common Translation Challenges

1. **Context**: Words like "Post" can mean "mailing a letter" or "recording a transaction" [po/es.po:62]().
2. **Space Constraints**: Languages like German often have significantly longer strings than English, requiring UI flexibility in GTK.
3. **Plurals**: Complex rules in Slavic languages (e.g., Croatian) require multiple `msgstr` entries for different numerical counts [po/hr.po:19-20]().

Sources: [po/es.po:24-83](), [po/hr.po:1-21]()

---

# Page: Glossary and Terminology

# Glossary and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/de.po](po/de.po)
- [po/el.po](po/el.po)
- [po/es.po](po/es.po)
- [po/es_NI.po](po/es_NI.po)
- [po/fi.po](po/fi.po)
- [po/glossary/ar.po](po/glossary/ar.po)
- [po/glossary/bg.po](po/glossary/bg.po)
- [po/glossary/ca.po](po/glossary/ca.po)
- [po/glossary/da.po](po/glossary/da.po)
- [po/glossary/de.po](po/glossary/de.po)
- [po/glossary/de_CH.po](po/glossary/de_CH.po)
- [po/glossary/el.po](po/glossary/el.po)
- [po/glossary/es.po](po/glossary/es.po)
- [po/glossary/fi.po](po/glossary/fi.po)
- [po/glossary/gnc-glossary.txt](po/glossary/gnc-glossary.txt)
- [po/glossary/hr.po](po/glossary/hr.po)
- [po/glossary/it.po](po/glossary/it.po)
- [po/glossary/lt.po](po/glossary/lt.po)
- [po/glossary/nb.po](po/glossary/nb.po)
- [po/glossary/nl.po](po/glossary/nl.po)
- [po/glossary/pl.po](po/glossary/pl.po)
- [po/glossary/pt.po](po/glossary/pt.po)
- [po/glossary/rw.po](po/glossary/rw.po)
- [po/glossary/sk.po](po/glossary/sk.po)
- [po/glossary/sv.po](po/glossary/sv.po)
- [po/glossary/tr.po](po/glossary/tr.po)
- [po/glossary/vi.po](po/glossary/vi.po)
- [po/glossary/zh_TW.po](po/glossary/zh_TW.po)
- [po/hr.po](po/hr.po)
- [po/id.po](po/id.po)

</details>



## Purpose and Scope

The GnuCash Glossary and Terminology system provides consistent financial terminology across the application and its documentation. This consistency is especially crucial for a financial application where precise terminology is essential for accurate accounting. The system ensures that translators across different languages use standardized equivalents for technical accounting concepts, preventing ambiguity in localized versions of the software.

Sources: [po/glossary/de.po:1-35](), [po/glossary/es.po:1-36]()

## Organization of Terminology Files

GnuCash maintains dedicated glossary files for each supported language in the project. These files are distinct from the standard application translation files (`po/*.po`) and are located in a specific subdirectory.

### Glossary Data Flow and Structure

The master source of terminology is often tracked in `po/glossary/gnc-glossary.txt`. This file acts as the primary reference for English definitions. Language-specific `.po` files then map these definitions to localized terms.

```mermaid
graph TD
    subgraph "Terminology Source"
        master["gnc-glossary.txt<br>(Master Definitions)"]
    end

    subgraph "Language Implementation"
        de["po/glossary/de.po<br>(German)"]
        es["po/glossary/es.po<br>(Spanish)"]
        nl["po/glossary/nl.po<br>(Dutch)"]
    end

    subgraph "Weblate / Translation Interface"
        ui["Translation Context Help"]
    end

    master --> de
    master --> es
    master --> nl
    de & es & nl --> ui
```

The separation allows specialized financial terminology to be maintained independently from general UI text strings.

Sources: [po/glossary/de.po:1-32](), [po/glossary/es.po:1-32](), [po/glossary/nl.po:1-29]()

## Glossary Entry Structure

Each entry in the glossary files follows a standard Gettext structure, but with a specific functional role. The `msgid` contains the English term, while the `msgstr` contains the translated equivalent. Crucially, a comment field (prefixed with `#.`) provides the technical definition to guide the translator.

```mermaid
graph LR
    subgraph "PO File Entity Mapping"
        definition["#. Definition Comment<br>(Technical Context)"]
        sourceTerm["msgid<br>(English Accounting Term)"]
        targetTerm["msgstr<br>(Localized Accounting Term)"]
        
        definition --> sourceTerm
        sourceTerm --> targetTerm
    end
```

### Technical Implementation Example
From [po/glossary/de.po:42-44]():
```po
#. "A detailed record of money spent and received"
msgid "account"
msgstr "Konto"
```

The context comments are essential for distinguishing between different meanings of the same word (e.g., "Bill" as a document vs. "Bill" as a verb).

Sources: [po/glossary/de.po:33-44](), [po/glossary/es.po:34-44](), [po/glossary/nl.po:30-40]()

## Standardizing Accounting Terms

GnuCash standardizes terms across several critical accounting categories. This is implemented via specific naming conventions in the `msgid` field, such as prefixing account types or actions.

### Category: Account Types
Account types are prefixed with `account type:` to ensure they are grouped together and translated consistently with the `GncAccountType` enum logic in the engine.

| English msgid | Context / Definition | German (de) | Spanish (es) |
|:---|:---|:---|:---|
| `account type: Asset` | A thing owned that has value | Aktiva | Activo |
| `account type: Liability` | A debt or financial obligation | Fremdkapital | Pasivo |
| `account type: Equity` | Ownership interest | Eigenkapital | Patrimonio |
| `account type: Passive` | Right side of balance sheet | Passiva | Pasivo |

Sources: [po/glossary/de.po:62-107](), [po/glossary/es.po:63-104]()

### Category: Register Actions
Terms appearing in the "Action" column of the transaction register are prefixed with `action:`.

| English msgid | Definition | German (de) | Dutch (nl) |
|:---|:---|:---|:---|
| `action: ATM` | Automated teller machine | Geldautomat | actie: Geldautomaat |
| `action: direct debit` | Automatic deduction | Lastschrift | actie: automatische afschrijving |
| `action: wire` | Electronic transfer | Überweisung | actie: overschrijving |

Sources: [po/glossary/de.po:144-211](), [po/glossary/nl.po:134-201]()

## Translation Integration and Weblate

The glossary system is integrated into the GnuCash Weblate instance. When a translator works on a file like `po/de.po`, the Weblate interface automatically scans the `po/glossary/de.po` file. If a word in the source string matches a `msgid` in the glossary, the glossary's `msgstr` is displayed as a suggestion.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        term["'Account' (English)"]
        def["'A detailed record...'"]
    end

    subgraph "Code Entity Space"
        poEntry["po/glossary/xx.po: msgid 'account'"]
        enum["GncAccountType (C++ Enum)"]
        uiString["GNUCASH_UI_STR('Account')"]
    end

    term --- poEntry
    def --- poEntry
    poEntry -.-> uiString
    uiString --- enum
```

Sources: [po/glossary/de.po:33-35](), [po/de.po:41-56]()

## Typographical Conventions

The glossary is also used to standardize typographical elements that vary by locale, such as quotation marks. This ensures that application dialogs use the correct symbols for the selected language.

| Language | msgid | msgstr |
|:---|:---|:---|
| English | `""` | `""` |
| German | `""` | `»«` |
| Spanish | `""` | `«»` |
| Croatian| `""` | `„”` |

Sources: [po/glossary/de.po:38-40](), [po/glossary/es.po:38-40](), [po/glossary/hr.po:26-28]()

## Maintenance Workflow

The glossary is a living document maintained by the translation teams. The workflow for adding a new term involves:
1. Identifying a recurring financial term in the source code (e.g., in `libgnucash/engine/`).
2. Adding the term and its definition to `po/glossary/gnc-glossary.txt`.
3. Updating the `.po` files in `po/glossary/` to include the new `msgid`.
4. Translators providing the `msgstr` for their respective languages via Weblate.

Sources: [po/glossary/de.po:1-15](), [po/glossary/es.po:1-16](), [po/glossary/nl.po:1-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/engine-common.i](bindings/engine-common.i)
- [borrowed/jenny/jenny.c](borrowed/jenny/jenny.c)
- [gnucash/gnome-utils/dialog-commodity.cpp](gnucash/gnome-utils/dialog-commodity.cpp)
- [gnucash/gnome-utils/gnc-tree-view-commodity.h](gnucash/gnome-utils/gnc-tree-view-commodity.h)
- [gnucash/gnome/dialog-imap-editor.c](gnucash/gnome/dialog-imap-editor.c)
- [gnucash/gtkbuilder/dialog-commodities.glade](gnucash/gtkbuilder/dialog-commodities.glade)
- [gnucash/gtkbuilder/dialog-imap-editor.glade](gnucash/gtkbuilder/dialog-imap-editor.glade)
- [gnucash/register/ledger-core/gncEntryLedger.c](gnucash/register/ledger-core/gncEntryLedger.c)
- [gnucash/report/commodity-utilities.scm](gnucash/report/commodity-utilities.scm)
- [gnucash/report/html-acct-table.scm](gnucash/report/html-acct-table.scm)
- [gnucash/report/html-document.scm](gnucash/report/html-document.scm)
- [gnucash/report/html-style-info.scm](gnucash/report/html-style-info.scm)
- [gnucash/report/html-style-sheet.scm](gnucash/report/html-style-sheet.scm)
- [gnucash/report/html-table.scm](gnucash/report/html-table.scm)
- [gnucash/report/html-text.scm](gnucash/report/html-text.scm)
- [gnucash/report/html-utilities.scm](gnucash/report/html-utilities.scm)
- [gnucash/report/options-utilities.scm](gnucash/report/options-utilities.scm)
- [gnucash/report/report-utilities.scm](gnucash/report/report-utilities.scm)
- [gnucash/report/report.scm](gnucash/report/report.scm)
- [gnucash/report/test/test-html-utilities-srfi64.scm](gnucash/report/test/test-html-utilities-srfi64.scm)
- [gnucash/report/test/test-report-utilities.scm](gnucash/report/test/test-report-utilities.scm)
- [gnucash/report/test/test-test-extras.scm](gnucash/report/test/test-test-extras.scm)
- [libgnucash/engine/Account.cpp](libgnucash/engine/Account.cpp)
- [libgnucash/engine/Account.h](libgnucash/engine/Account.h)
- [libgnucash/engine/Account.hpp](libgnucash/engine/Account.hpp)
- [libgnucash/engine/AccountP.hpp](libgnucash/engine/AccountP.hpp)
- [libgnucash/engine/Split.cpp](libgnucash/engine/Split.cpp)
- [libgnucash/engine/Split.h](libgnucash/engine/Split.h)
- [libgnucash/engine/Transaction.cpp](libgnucash/engine/Transaction.cpp)
- [libgnucash/engine/Transaction.h](libgnucash/engine/Transaction.h)
- [libgnucash/engine/gnc-aqbanking-templates.cpp](libgnucash/engine/gnc-aqbanking-templates.cpp)
- [libgnucash/engine/gnc-commodity.cpp](libgnucash/engine/gnc-commodity.cpp)
- [libgnucash/engine/gnc-commodity.h](libgnucash/engine/gnc-commodity.h)
- [libgnucash/engine/gnc-commodity.hpp](libgnucash/engine/gnc-commodity.hpp)
- [libgnucash/engine/gnc-int128.cpp](libgnucash/engine/gnc-int128.cpp)
- [libgnucash/engine/gnc-lot.cpp](libgnucash/engine/gnc-lot.cpp)
- [libgnucash/engine/gnc-numeric.cpp](libgnucash/engine/gnc-numeric.cpp)
- [libgnucash/engine/gnc-numeric.h](libgnucash/engine/gnc-numeric.h)
- [libgnucash/engine/gnc-numeric.hpp](libgnucash/engine/gnc-numeric.hpp)
- [libgnucash/engine/gnc-rational-rounding.hpp](libgnucash/engine/gnc-rational-rounding.hpp)
- [libgnucash/engine/gnc-rational.cpp](libgnucash/engine/gnc-rational.cpp)
- [libgnucash/engine/gncAddress.h](libgnucash/engine/gncAddress.h)
- [libgnucash/engine/gncBillTerm.c](libgnucash/engine/gncBillTerm.c)
- [libgnucash/engine/gncBillTerm.h](libgnucash/engine/gncBillTerm.h)
- [libgnucash/engine/gncCustomer.c](libgnucash/engine/gncCustomer.c)
- [libgnucash/engine/gncEmployee.c](libgnucash/engine/gncEmployee.c)
- [libgnucash/engine/gncEntry.c](libgnucash/engine/gncEntry.c)
- [libgnucash/engine/gncEntry.h](libgnucash/engine/gncEntry.h)
- [libgnucash/engine/gncInvoice.c](libgnucash/engine/gncInvoice.c)
- [libgnucash/engine/gncInvoice.h](libgnucash/engine/gncInvoice.h)
- [libgnucash/engine/gncJob.c](libgnucash/engine/gncJob.c)
- [libgnucash/engine/gncTaxTable.c](libgnucash/engine/gncTaxTable.c)
- [libgnucash/engine/gncTaxTable.h](libgnucash/engine/gncTaxTable.h)
- [libgnucash/engine/gncVendor.c](libgnucash/engine/gncVendor.c)
- [libgnucash/engine/guid.cpp](libgnucash/engine/guid.cpp)
- [libgnucash/engine/guid.hpp](libgnucash/engine/guid.hpp)
- [libgnucash/engine/kvp-frame.cpp](libgnucash/engine/kvp-frame.cpp)
- [libgnucash/engine/kvp-frame.hpp](libgnucash/engine/kvp-frame.hpp)
- [libgnucash/engine/qofbook.cpp](libgnucash/engine/qofbook.cpp)
- [libgnucash/engine/qofbook.h](libgnucash/engine/qofbook.h)
- [libgnucash/engine/qofbookslots.h](libgnucash/engine/qofbookslots.h)
- [libgnucash/engine/qofinstance-p.h](libgnucash/engine/qofinstance-p.h)
- [libgnucash/engine/qofinstance.cpp](libgnucash/engine/qofinstance.cpp)
- [libgnucash/engine/qofsession.cpp](libgnucash/engine/qofsession.cpp)
- [libgnucash/engine/test-core/test-engine-stuff.cpp](libgnucash/engine/test-core/test-engine-stuff.cpp)
- [libgnucash/engine/test/gtest-gnc-int128.cpp](libgnucash/engine/test/gtest-gnc-int128.cpp)
- [libgnucash/engine/test/gtest-gnc-numeric.cpp](libgnucash/engine/test/gtest-gnc-numeric.cpp)
- [libgnucash/engine/test/gtest-import-map.cpp](libgnucash/engine/test/gtest-import-map.cpp)
- [libgnucash/engine/test/test-commodities.cpp](libgnucash/engine/test/test-commodities.cpp)
- [libgnucash/engine/test/test-engine-kvp-properties.c](libgnucash/engine/test/test-engine-kvp-properties.c)
- [libgnucash/engine/test/test-gnc-guid.cpp](libgnucash/engine/test/test-gnc-guid.cpp)
- [libgnucash/engine/test/test-kvp-frame.cpp](libgnucash/engine/test/test-kvp-frame.cpp)
- [libgnucash/engine/test/test-numeric.cpp](libgnucash/engine/test/test-numeric.cpp)
- [libgnucash/engine/test/test-qofsession.cpp](libgnucash/engine/test/test-qofsession.cpp)
- [libgnucash/engine/test/utest-Account.cpp](libgnucash/engine/test/utest-Account.cpp)
- [libgnucash/engine/test/utest-Entry.c](libgnucash/engine/test/utest-Entry.c)
- [libgnucash/engine/test/utest-Split.cpp](libgnucash/engine/test/utest-Split.cpp)
- [libgnucash/engine/test/utest-Transaction.cpp](libgnucash/engine/test/utest-Transaction.cpp)
- [po/de.po](po/de.po)
- [po/glossary/ar.po](po/glossary/ar.po)
- [po/glossary/bg.po](po/glossary/bg.po)
- [po/glossary/ca.po](po/glossary/ca.po)
- [po/glossary/da.po](po/glossary/da.po)
- [po/glossary/de.po](po/glossary/de.po)
- [po/glossary/de_CH.po](po/glossary/de_CH.po)
- [po/glossary/gnc-glossary.txt](po/glossary/gnc-glossary.txt)
- [po/glossary/lt.po](po/glossary/lt.po)
- [po/glossary/nb.po](po/glossary/nb.po)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, and domain concepts essential for an onboarding engineer at GnuCash. It bridges the gap between financial terminology and the underlying technical implementation, providing pointers to the core C++ and Scheme entities that drive the engine.

Sources: [libgnucash/engine/Account.h:20-38](), [po/glossary/gnc-glossary.txt:1-20]()

---

## Core Financial Entities

GnuCash follows the double-entry accounting model where every transaction must balance. The implementation relies on a hierarchy of objects managed by the Query Object Framework (QOF).

### Account
An `Account` is a named collection of splits. It represents a specific ledger (e.g., a bank account or an expense category).
*   **Implementation:** Defined in `Account.hpp` and `Account.cpp`.
*   **Key Types:** Defined by `GNCAccountType` [libgnucash/engine/Account.h:103-162]().
*   **Logic:** Accounts can be arranged in a hierarchical tree [libgnucash/engine/Account.h:35-37]().

### Transaction & Split
A `Transaction` represents a financial event, while a `Split` represents the individual entry into an account. A transaction must contain at least two splits that sum to zero in value.
*   **Double Entry:** Enforced by logic in `Transaction.cpp` and `Split.cpp`.
*   **Relationship:** A `Transaction` owns a list of `Split` objects.

### Commodity & Currency
A `gnc_commodity` represents anything tradable: ISO 4217 currencies, stocks, or mutual funds.
*   **Namespace:** Commodities are grouped by namespaces (e.g., "ISO4217", "NASDAQ") [libgnucash/engine/gnc-commodity.cpp:77-80]().
*   **Fraction:** Defines the smallest transactional unit (e.g., 1/100 for USD) [libgnucash/engine/gnc-commodity.cpp:83-83]().

### Data Entity Map
The following diagram maps natural language financial concepts to their specific C++ class implementations.

```mermaid
graph LR
    subgraph "Financial Domain"
        acc_term["'Account'"]
        txn_term["'Transaction'"]
        splt_term["'Split'"]
        curr_term["'Currency'"]
    end

    subgraph "Code Entity Space"
        Account["Account (class)<br>Account.hpp"]
        Transaction["Transaction (struct)<br>Transaction.h"]
        Split["Split (struct)<br>Split.h"]
        Commodity["gnc_commodity (struct)<br>gnc-commodity.h"]
    end

    acc_term -.-> Account
    txn_term -.-> Transaction
    splt_term -.-> Split
    curr_term -.-> Commodity

    Account -- "contains" --> Split
    Transaction -- "owns" --> Split
    Account -- "uses" --> Commodity
```

Sources: [libgnucash/engine/Account.h:22-33](), [libgnucash/engine/gnc-commodity.cpp:70-97](), [libgnucash/engine/Transaction.h:30-50]()

---

## Technical Jargon & Frameworks

### QOF (Query Object Framework)
The backbone of the GnuCash engine. It provides a generic interface for object manipulation, serialization, and querying.
*   **QofBook:** The top-level container for all data in a session [libgnucash/engine/qofbook.cpp:27-34]().
*   **QofInstance:** The base class for all persistent engine objects (Account, Transaction, etc.) [libgnucash/engine/qofinstance.cpp:40-60]().
*   **QofCollection:** A set of all instances of a specific type within a `QofBook` [libgnucash/engine/qofbook.cpp:109-112]().

### KVP (Key-Value Pairs)
A flexible system for attaching arbitrary metadata to engine objects without modifying the database schema.
*   **KvpFrame:** A dictionary-like structure used to store properties like "notes", "color", or "online_id" [libgnucash/engine/Account.cpp:63-80]().
*   **Implementation:** `kvp-frame.hpp`.

### GncNumeric
A custom fixed-point arithmetic library to avoid floating-point rounding errors in financial calculations.
*   **Structure:** Consists of an `int64_t` numerator and an `int64_t` denominator [libgnucash/engine/gnc-numeric.cpp:83-84]().
*   **Usage:** Used for all currency amounts and stock share counts.

### System Data Flow Diagram
This diagram illustrates how data flows from a user-level `Account` through the `QOF` framework into persistent storage.

```mermaid
sequenceDiagram
    participant UI as "GncMainWindow / Register"
    participant Engine as "Account.cpp / Transaction.cpp"
    participant KVP as "KvpFrame.cpp"
    participant QOF as "QofBook / QofInstance"
    participant Backend as "SQL/XML Backend"

    UI->>Engine: xaccAccountSetName("Savings")
    Engine->>QOF: qof_instance_set_dirty()
    UI->>KVP: kvp_frame_set_str("color", "blue")
    Engine->>QOF: Events generated (QOF_EVENT_MODIFY)
    QOF->>Backend: Session Commit / Sync
    Backend-->>QOF: Data Persisted
```

Sources: [libgnucash/engine/qofbook.cpp:105-142](), [libgnucash/engine/gnc-numeric.cpp:71-85](), [libgnucash/engine/Account.cpp:91-142]()

---

## Business Module Terms

GnuCash includes a small-business module with specific entities:

| Term | Code Pointer | Definition |
| :--- | :--- | :--- |
| **Invoice** | `GncInvoice` | A record of products/services sold to a customer [libgnucash/engine/gncInvoice.c:49-75](). |
| **Lot** | `GNCLot` | A collection of splits that are linked for tracking (e.g., matching a payment to an invoice) [libgnucash/engine/gncInvoice.c:74-74](). |
| **Owner** | `GncOwner` | A generic wrapper for a Customer, Vendor, Employee, or Job [libgnucash/engine/gncInvoice.c:62-62](). |
| **Entry** | `GncEntry` | An individual line item within an invoice or bill [libgnucash/engine/gncInvoice.c:60-60](). |

Sources: [libgnucash/engine/gncInvoice.c:49-80](), [libgnucash/engine/gncInvoice.h:30-50]()

---

## Reporting & Scripting

### Guile / Scheme
Much of GnuCash's reporting and high-level logic is written in Guile Scheme.
*   **Report Utilities:** `report-utilities.scm` provides helpers for calculating balances and formatting monetary strings [gnucash/report/report-utilities.scm:39-60]().
*   **HTML Generation:** Reports use a custom HTML engine defined in `html-utilities.scm` [gnucash/report/html-utilities.scm:40-74]().

### Bayesian Matcher
Used during imports to guess which account a transaction belongs to based on historical data.
*   **Implementation:** Managed via the `IMAP` (Import Map) system in `Account.cpp` [libgnucash/engine/Account.cpp:61-62]().

Sources: [gnucash/report/report-utilities.scm:133-146](), [gnucash/report/html-utilities.scm:85-110](), [libgnucash/engine/Account.cpp:82-85]()