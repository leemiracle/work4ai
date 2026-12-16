<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 4 Python Package · fetched 2026-11-12 -->

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/Equities.py](financedatabase/Equities.py)
- [financedatabase/Funds.py](financedatabase/Funds.py)
- [financedatabase/Indices.py](financedatabase/Indices.py)
- [financedatabase/__init__.py](financedatabase/__init__.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)

</details>



This document provides an overview of the `financedatabase` Python package architecture, including its module organization, class hierarchy, and design patterns. The package implements a consistent interface across seven asset classes (Equities, ETFs, Funds, Indices, Currencies, Cryptocurrencies, and Money Markets) for filtering and retrieving financial instrument data from compressed data sources.

For detailed information about the internal structure and dependency management, see [Package Architecture](#4.1). For documentation of core classes and methods, see [Core Classes and Functions](#4.2). For asset-specific filtering parameters and categorization schemes, see [Asset Class Modules](#4.3). For integration with external analysis tools, see [Integration with FinanceToolkit](#4.4).

## Package Structure

The `financedatabase` package is organized as a collection of asset-specific modules that inherit from a common base class. The package exposes a simple, consistent API regardless of which asset class is being accessed.

### Module Organization

| Module | Purpose | Primary Class | File Name Pattern |
|--------|---------|---------------|-------------------|
| `helpers` | Core base class, enhanced DataFrame, and utility functions | `FinanceDatabase`, `FinanceFrame`, `show_options()` | N/A |
| `Equities` | Public equity instruments with GICS categorization | `Equities` | `equities.bz2` |
| `ETFs` | Exchange-traded funds with category and family grouping | `ETFs` | `etfs.bz2` |
| `Funds` | Mutual funds with category and family grouping | `Funds` | `funds.bz2` |
| `Indices` | Market indices with category-based organization | `Indices` | `indices.bz2` |
| `Currencies` | Currency pairs with base/quote structure | `Currencies` | `currencies.bz2` |
| `Cryptos` | Cryptocurrencies with currency pairing | `Cryptos` | `cryptos.bz2` |
| `Moneymarkets` | Money market instruments with currency and family | `Moneymarkets` | `moneymarkets.bz2` |

The package entry point [financedatabase/__init__.py:1-10]() imports and exposes all asset classes and the `show_options()` helper function, allowing users to access everything through simple imports like `from financedatabase import Equities`.

**Sources:** [financedatabase/__init__.py:1-10]()

## Class Hierarchy

The package implements a classical inheritance pattern where all asset-specific classes derive from a common `FinanceDatabase` base class. This design ensures a consistent interface while allowing each asset class to customize its filtering parameters.

```mermaid
classDiagram
    class FinanceDatabase {
        +str FILE_NAME
        +DataFrame data
        +__init__(base_url, use_local_location)
        +search(**kwargs) FinanceFrame
        +show_options() Index|dict|ndarray
    }
    
    class Equities {
        +str FILE_NAME = "equities.bz2"
        +select(country, sector, industry_group, industry, currency, exchange, mic, market, market_cap, only_primary_listing, exclude_delisted) FinanceFrame
        +show_options(selection, country, sector, ...) dict|ndarray
    }
    
    class ETFs {
        +str FILE_NAME = "etfs.bz2"
        +select(category_group, category, family, currency, exchange, mic, only_primary_listing) FinanceFrame
        +show_options(selection, category_group, category, family, ...) dict|ndarray
    }
    
    class Funds {
        +str FILE_NAME = "funds.bz2"
        +select(category_group, category, family, currency, exchange, mic, only_primary_listing) FinanceFrame
        +show_options(selection, category_group, category, family, ...) dict|ndarray
    }
    
    class Indices {
        +str FILE_NAME = "indices.bz2"
        +select(category_group, category, currency, exchange, mic) FinanceFrame
        +show_options(selection, category_group, category, currency, exchange, mic) dict|ndarray
    }
    
    class Currencies {
        +str FILE_NAME = "currencies.bz2"
        +select(base_currency, quote_currency) FinanceFrame
        +show_options(selection, base_currency, quote_currency) dict|ndarray
    }
    
    class Cryptos {
        +str FILE_NAME = "cryptos.bz2"
        +select(cryptocurrency, currency) FinanceFrame
        +show_options(selection, cryptocurrency, currency) dict|ndarray
    }
    
    class Moneymarkets {
        +str FILE_NAME = "moneymarkets.bz2"
        +select(currency, family) FinanceFrame
        +show_options(selection, currency, family) dict|ndarray
    }
    
    class FinanceFrame {
        <<DataFrame>>
        +to_toolkit(api_key, start_date, end_date, ...) Toolkit
    }
    
    FinanceDatabase <|-- Equities
    FinanceDatabase <|-- ETFs
    FinanceDatabase <|-- Funds
    FinanceDatabase <|-- Indices
    FinanceDatabase <|-- Currencies
    FinanceDatabase <|-- Cryptos
    FinanceDatabase <|-- Moneymarkets
    
    Equities ..> FinanceFrame : returns
    ETFs ..> FinanceFrame : returns
    Funds ..> FinanceFrame : returns
    Indices ..> FinanceFrame : returns
    Currencies ..> FinanceFrame : returns
    Cryptos ..> FinanceFrame : returns
    Moneymarkets ..> FinanceFrame : returns
```

Each subclass overrides the `FILE_NAME` class variable to specify which compressed data file to load and provides a specialized `select()` method with asset-appropriate filtering parameters. All `select()` methods return `FinanceFrame` instances, ensuring consistent output format.

**Sources:** [financedatabase/helpers.py:25-176](), [financedatabase/Equities.py:8-22](), [financedatabase/Cryptos.py:8-26](), [financedatabase/Indices.py:8-23](), [financedatabase/Funds.py:8-22]()

## Data Loading and Access Pattern

The package implements a lazy-loading pattern where data is fetched from remote or local compressed files only when an asset class is instantiated. Once loaded, the data is cached in memory for the lifetime of the object.

```mermaid
flowchart TB
    USER["User Code"]
    INIT["Asset Class __init__"]
    BASE_INIT["FinanceDatabase.__init__"]
    REMOTE_CHECK{"use_local_location?"}
    LOCAL_PATH["compression/equities.bz2"]
    REMOTE_URL["raw.githubusercontent.com/.../compression/equities.bz2"]
    REQUESTS["requests.get()"]
    PANDAS_LOCAL["pd.read_csv(compression='bz2')"]
    PANDAS_REMOTE["pd.read_csv(BytesIO(response.content), compression='bz2')"]
    DATA_ATTR["self.data DataFrame"]
    SELECT["select() method"]
    SEARCH["search() method"]
    SHOW_OPT["show_options() method"]
    FRAME["FinanceFrame instance"]
    
    USER -->|"equities = Equities()"| INIT
    INIT -->|"super().__init__()"| BASE_INIT
    BASE_INIT --> REMOTE_CHECK
    REMOTE_CHECK -->|"False (default)"| REMOTE_URL
    REMOTE_CHECK -->|"True"| LOCAL_PATH
    REMOTE_URL --> REQUESTS
    REQUESTS --> PANDAS_REMOTE
    LOCAL_PATH --> PANDAS_LOCAL
    PANDAS_REMOTE --> DATA_ATTR
    PANDAS_LOCAL --> DATA_ATTR
    
    DATA_ATTR -->|"equities.select(sector='Technology')"| SELECT
    DATA_ATTR -->|"equities.search(symbol='AAPL')"| SEARCH
    DATA_ATTR -->|"equities.show_options()"| SHOW_OPT
    
    SELECT --> FRAME
    SEARCH --> FRAME
```

The initialization process [financedatabase/helpers.py:39-80]() constructs a file path by concatenating the base URL (default: `https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/compression/`) with the `FILE_NAME` class attribute. The data is loaded using pandas' built-in bzip2 decompression, with the first column serving as the DataFrame index (ticker symbols).

**Sources:** [financedatabase/helpers.py:39-80](), [financedatabase/helpers.py:8-14]()

## Common Interface Methods

All asset classes implement a consistent interface with three primary methods. The specific parameters vary by asset class to reflect domain-appropriate categorization schemes.

### Base Class Methods

| Method | Return Type | Purpose | Inherited By All |
|--------|-------------|---------|------------------|
| `__init__(base_url, use_local_location)` | None | Load compressed data file into memory | Yes |
| `search(**kwargs)` | `FinanceFrame` | Generic string-based search across columns | Yes |
| `show_options()` | `Index` | List all available column names | Overridden |

The `search()` method [financedatabase/helpers.py:89-163]() accepts arbitrary keyword arguments corresponding to column names and performs case-insensitive substring matching by default. Special parameters include `case_sensitive` (boolean), `only_primary_listing` (boolean to exclude secondary exchange listings), and `index` (search within ticker symbols).

**Sources:** [financedatabase/helpers.py:89-163]()

### Asset-Specific Methods

| Method | Return Type | Purpose | Parameters Vary By Asset |
|--------|-------------|---------|--------------------------|
| `select(...)` | `FinanceFrame` | Exact-match filtering with validation | Yes |
| `show_options(selection, ...)` | `dict` or `ndarray` | Get unique values for filtering | Yes |

The `select()` method provides asset-specific filtering with exact-match semantics. For example:
- **Equities** [financedatabase/Equities.py:24-36](): filters by `country`, `sector`, `industry_group`, `industry`, `currency`, `exchange`, `mic`, `market`, `market_cap`, `only_primary_listing`, `exclude_delisted`
- **ETFs** [financedatabase/ETFs.py:26-34](): filters by `category_group`, `category`, `family`, `currency`, `exchange`, `mic`, `only_primary_listing`
- **Cryptos** [financedatabase/Cryptos.py:28-31](): filters by `cryptocurrency`, `currency`

All `select()` implementations validate input parameters against available options and raise `ValueError` with helpful messages when invalid values are provided.

**Sources:** [financedatabase/Equities.py:24-140](), [financedatabase/Cryptos.py:28-89](), [financedatabase/Indices.py:32-133](), [financedatabase/Funds.py:33-144]()

## Enhanced DataFrame: FinanceFrame

The `FinanceFrame` class [financedatabase/helpers.py:178-265]() extends `pandas.DataFrame` to add financial analysis integration capabilities while maintaining full pandas API compatibility. This design allows users to treat returned data as standard DataFrames for analysis, export, or visualization.

```mermaid
classDiagram
    class DataFrame {
        <<pandas>>
        +to_csv()
        +to_excel()
        +to_json()
        +filter()
        +groupby()
        +merge()
    }
    
    class FinanceFrame {
        +to_toolkit(api_key, start_date, end_date, quarterly, use_cached_data, risk_free_rate, benchmark_ticker, enforce_source, convert_currency, intraday_period, rounding, remove_invalid_tickers, sleep_timer, progress_bar) Toolkit
    }
    
    DataFrame <|-- FinanceFrame
    
    class Toolkit {
        <<financetoolkit>>
        +get_historical_data()
        +ratios
        +models
        +technicals
        +performance
    }
    
    FinanceFrame ..> Toolkit : creates
```

The key enhancement is the `to_toolkit()` method [financedatabase/helpers.py:181-265](), which extracts ticker symbols from the DataFrame index and creates a `financetoolkit.Toolkit` object for advanced financial analysis. This method handles the optional import of the Finance Toolkit package and provides informative messages when an API key is not provided (defaulting to Yahoo Finance with 5-year historical data limit).

**Sources:** [financedatabase/helpers.py:178-265]()

## Standalone Helper Functions

The package provides a standalone `show_options()` function [financedatabase/helpers.py:268-341]() that allows users to explore available filtering options without instantiating asset class objects. This function loads pre-computed category metadata from GZIP-compressed files stored in the `compression/categories/` directory.

```mermaid
flowchart LR
    USER["User: fd.show_options('equities')"]
    FUNC["show_options(selection, base_url, use_local_location)"]
    VALIDATE["Validate selection in ['equities', 'etfs', 'funds', 'indices', 'currencies', 'cryptos', 'moneymarkets']"]
    PATH["compression/categories/{selection}_categories.gzip"]
    LOAD["pd.read_csv(compression='gzip')"]
    TRANSFORM["Dict comprehension: {index: values}"]
    RETURN["Return dict of categories"]
    
    USER --> FUNC
    FUNC --> VALIDATE
    VALIDATE --> PATH
    PATH --> LOAD
    LOAD --> TRANSFORM
    TRANSFORM --> RETURN
```

This function is particularly useful for interactive exploration, as it avoids loading full datasets (which can be tens of megabytes) just to discover available filter values. The category files contain unique values for each filterable column, organized as a DataFrame where each row represents a column and contains its unique values.

**Sources:** [financedatabase/helpers.py:268-341]()

## Package Dependencies

The `financedatabase` package has a minimal set of core dependencies, with optional dependencies for enhanced functionality.

### Core Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pandas` | `^2.2` | DataFrame operations, CSV parsing, data manipulation |
| `requests` | `^2.32.3` | HTTP requests for remote data fetching |
| `yfinance` | `*` | Yahoo Finance data (transitive dependency) |
| `financetoolkit` | `>=2.0.3, <3.0.0` | Advanced financial analysis integration |

The pandas dependency includes extras for computation, performance, plotting, and Excel export. The package requires Python 3.10 or higher.

**Sources:** [pyproject.toml:25-30]()

### Development Dependencies

Development tooling includes a comprehensive quality assurance stack:

| Tool | Purpose |
|------|---------|
| `black` | Code formatting (122-character line length) |
| `ruff` | Fast linting with multiple rule sets |
| `pylint` | Deep static analysis |
| `codespell` | Spelling verification |
| `pytest` | Test framework |
| `pytest-mock`, `pytest-recording`, `pytest-cov` | Testing utilities |

Configuration for these tools is centralized in [pyproject.toml:50-94](), enforcing consistent code style across the project.

**Sources:** [pyproject.toml:32-44](), [pyproject.toml:50-94](), [.pre-commit-config.yaml:1-33]()

## Design Patterns and Principles

The package architecture demonstrates several key design patterns:

1.  **Template Method Pattern**: The base `FinanceDatabase` class defines the data loading algorithm, while subclasses specify the file name via the `FILE_NAME` class attribute.

2.  **Decorator Pattern**: `FinanceFrame` extends pandas DataFrame functionality without modifying the core DataFrame behavior.

3.  **Factory Pattern**: Each asset class acts as a factory for creating filtered `FinanceFrame` instances through its `select()` method.

4.  **Fail-Fast Validation**: All `select()` methods validate input parameters before performing filtering operations, providing clear error messages when invalid options are specified.

5.  **Progressive Disclosure**: The `show_options()` methods support context-aware exploration—users can filter options based on previously selected criteria to discover valid combinations.

**Sources:** [financedatabase/helpers.py:25-176](), [financedatabase/Equities.py:203-290]()

---

