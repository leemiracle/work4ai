<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 6 User Guide · fetched 2026-11-12 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/fava_options.py](src/fava/core/fava_options.py)
- [src/fava/core/filter_parser.py](src/fava/core/filter_parser.py)
- [src/fava/core/filters.py](src/fava/core/filters.py)
- [src/fava/help/__init__.py](src/fava/help/__init__.py)
- [src/fava/help/_index.md](src/fava/help/_index.md)
- [src/fava/help/beancount_syntax.md](src/fava/help/beancount_syntax.md)
- [src/fava/help/budgets.md](src/fava/help/budgets.md)
- [src/fava/help/conversion.md](src/fava/help/conversion.md)
- [src/fava/help/extensions.md](src/fava/help/extensions.md)
- [src/fava/help/features.md](src/fava/help/features.md)
- [src/fava/help/filters.md](src/fava/help/filters.md)
- [src/fava/help/import.md](src/fava/help/import.md)
- [src/fava/help/options.md](src/fava/help/options.md)
- [src/fava/util/date_parser.py](src/fava/util/date_parser.py)
- [src/fava/util/parsing.py](src/fava/util/parsing.py)
- [tests/__snapshots__/test_internal_api-test_get_ledger_data.json](tests/__snapshots__/test_internal_api-test_get_ledger_data.json)
- [tests/__snapshots__/test_json_api-test_api-options.json](tests/__snapshots__/test_json_api-test_api-options.json)
- [tests/test_core_filter_parser.py](tests/test_core_filter_parser.py)
- [tests/test_core_filters.py](tests/test_core_filters.py)
- [tests/test_help.py](tests/test_help.py)

</details>



This guide provides comprehensive information for users of Fava, a web interface for the Beancount double-entry accounting system. It covers high-level usage, interface navigation, and customization. For detailed technical specifications, see the child pages.

## Getting Started

Fava provides a web interface to interact with your Beancount files. It is typically launched via the CLI, which initializes the `FavaLedger` [src/fava/core/ledger.py:38-50]() to manage your data.

Fava automatically watches your files for changes. You can enable automatic page refreshes by setting the `auto-reload` option to `true` [src/fava/help/options.md:107-115]().

### Interface Overview

Fava's interface is organized around reports, with a consistent navigation sidebar and a powerful filtering system at the top.

```mermaid
flowchart TD
    User["User"] --> WebInterface["Web Interface"]
    WebInterface --> |"Navigation"| Sidebar["Sidebar"]
    WebInterface --> |"Content"| Reports["Reports Area"]
    WebInterface --> |"Filtering"| FilterBar["Filter Bar"]
    
    Sidebar --> Navigation["Report Navigation"]
    Sidebar --> Options["fava-option Parser"]
    Sidebar --> Links["fava-sidebar-link"]
    Sidebar --> Events["upcoming-events"]
    
    FilterBar --> TimeFilter["TimeFilter Class"]
    FilterBar --> AccountFilter["AccountFilter Class"]
    FilterBar --> AdvancedFilter["AdvancedFilter Class"]
    
    Reports --> IncomeStatement["Income Statement"]
    Reports --> BalanceSheet["Balance Sheet"]
    Reports --> Journal["Journal"]
    Reports --> Editor["Source Editor"]
    Reports --> Query["BQL Query"]
```
Sources: [src/fava/help/features.md:1-5](), [src/fava/core/filters.py:47-127](), [src/fava/core/fava_options.py:93-120]()

## Filtering System

Fava allows you to slice your financial data using three primary filter types located in the header. These filters are processed by the `EntryFilter` subclasses [src/fava/core/filters.py:47-52]().

*   **Time Filter**: Uses `TimeFilter` [src/fava/core/filters.py:55-83]() to restrict entries to specific dates, ranges (e.g., `2023-01 - 2023-06`), or relative periods (e.g., `year-1`).
*   **Account Filter**: Uses `AccountFilter` [src/fava/core/filters.py:102-127]() to match account names via string components or regular expressions.
*   **Expression Filter**: Uses `AdvancedFilter` [src/fava/core/filters.py:85-100]() to filter by tags (`#`), links (`^`), metadata (`key:"value"`), or complex boolean logic.

For a deep dive into the filter grammar and date parsing, see the **[Filtering System](#6.2)** child page.

Sources: [src/fava/help/filters.md:1-105](), [src/fava/core/filters.py:1-127]()

## Configuration Options

Fava's behavior is customized using `custom "fava-option"` entries in your Beancount file. These are parsed into the `FavaOptions` dataclass [src/fava/core/fava_options.py:93-120]().

### Core Options Examples
*   **Language & Locale**: Set `language` [src/fava/help/options.md:12-37]() and `locale` [src/fava/help/options.md:38-45]() for translations and number formatting.
*   **Reporting**: Configure `fiscal-year-end` [src/fava/help/options.md:66-85]() to enable `FY2023` style time filters.
*   **Display**: Toggle `show-closed-accounts` [src/fava/help/options.md:140-155]() or `invert-gains-losses-colors` [src/fava/help/options.md:214-222]().

For a complete list of all supported strings, booleans, and regex patterns, see the **[Configuration Options](#6.1)** child page.

Sources: [src/fava/help/options.md:1-222](), [src/fava/core/fava_options.py:1-203]()

## Managing Data

### Transactions and Editor
Fava includes a built-in transaction form for adding entries [src/fava/help/features.md:42-51](). You can control where new transactions are written in your files using the `insert-entry` option [src/fava/help/options.md:92-105](). For manual adjustments, the internal editor provides syntax highlighting and autocompletion [src/fava/help/features.md:3-14]().

### Document Management
Documents can be uploaded via drag-and-drop onto account names or journal rows [src/fava/help/features.md:114-118](). Fava organizes these in a `documents` directory [src/fava/help/features.md:131-134]().
*   **Discovery**: The `tag_discovered_documents` plugin tags new files with `#discovered` [src/fava/help/features.md:139-145]().
*   **Linking**: The `link_documents` plugin associates documents with specific transactions using the `#linked` tag [src/fava/help/features.md:157-164]().

### Extensions
Extensions allow for custom reports and hooks. They are registered via the `fava-extension` custom entry [src/fava/help/extensions.md:7-10]().
*   **Hooks**: Extensions can trigger code on events like `after_load_file()` or `after_insert_entry()` [src/fava/help/extensions.md:59-91]().
*   **Reports**: Custom report titles appear in the sidebar if the `report_title` attribute is present [src/fava/help/extensions.md:92-96]().

Sources: [src/fava/help/features.md:1-168](), [src/fava/help/extensions.md:1-96]()

## System Entity Map

The following diagram maps user-facing features to the underlying Python classes and configuration keys within the codebase.

```mermaid
classDiagram
    class FavaLedger {
        +all_entries
        +fava_options
        +file_watcher
    }
    class FavaOptions {
        +language
        +fiscal_year_end
        +insert_entry
        +collapse_pattern
    }
    class EntryFilter {
        <<interface>>
        +apply(entries)
    }
    class TimeFilter {
        +date_range
    }
    class AccountFilter {
        +match_regex
    }
    class AdvancedFilter {
        +parse_filter()
    }

    FavaLedger --> FavaOptions : "uses for config"
    FavaLedger --> EntryFilter : "applies to entries"
    EntryFilter <|-- TimeFilter
    EntryFilter <|-- AccountFilter
    EntryFilter <|-- AdvancedFilter
    
    note for FavaOptions "Mapped from beancount\n'fava-option' custom entries"
    note for AdvancedFilter "Handles #tags, ^links,\nand metadata logic"
```
Sources: [src/fava/core/ledger.py:38-50](), [src/fava/core/fava_options.py:93-120](), [src/fava/core/filters.py:47-127]()

---

