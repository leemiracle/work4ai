<!-- source: DeepWiki mcp.deepwiki.com · repo Gnucash/gnucash · page 5 Special Features · fetched 2026-11-12 -->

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

