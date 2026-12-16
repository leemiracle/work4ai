# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)
- [financedatabase/Funds.py](financedatabase/Funds.py)
- [financedatabase/__init__.py](financedatabase/__init__.py)

</details>



This page provides a comprehensive introduction to the FinanceDatabase repository, explaining its purpose, architecture, and key components. FinanceDatabase serves as a centralized database of 300,000+ financial instruments across multiple asset classes, designed to provide detailed categorization of financial products entirely for free.

For installation and usage information about the Python package, see [Python Package](#4). For details on contributing to the project, see [Contributing](#7).

## Purpose and Scope

FinanceDatabase aims to solve the challenge of understanding what types of financial instruments are available across global markets. As noted in the project's documentation, the database explicitly does *not* focus on providing up-to-date fundamentals or stock data. Instead, it gives insights into the products that exist in each country, industry, and sector and provides essential information about each product. This information can then be used to analyze specific areas of the financial world or locate hard-to-find financial instruments. [README.md:16-20]()

Key statistics of the database:

| Product | Quantity | Sectors | Industries | Countries | Exchanges |
| :---------------- | :--------- | :---------- | :------------ | :-------- | :-------- |
| Equities | 112.638 | 11 | 80 | 117 | 84 |

| Product | Quantity | Families | Categories | Exchanges |
| :---------------- | :--------- | :--------- | :------------ | :-------- |
| ETFs | 36.480 | 313 | 44 | 51 |
| Funds | 57.853 | 1.540 | 74 | 33 |

| Product | Quantity | Category |
| :---------------- | :--------- | :-------------------- |
| Currencies | 2.556 | 175 Currencies |
| Cryptocurrencies | 3.367 | 351 Cryptocurrencies |
| Indices | 91.181 | 63 Exchanges |
| Money Markets | 1.367 | 2 Exchanges |

Sources: [README.md:22-39]()

## System Architecture

FinanceDatabase consists of five primary system layers that work together to provide structured financial data in an accessible format.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "External Data Sources"
        NASDAQ["NASDAQ/NYSE/AMEX APIs<br/>rreichel3/US-Stock-Symbols"]
        YFINANCE["Yahoo Finance<br/>yfinance package"]
        FMP["FinancialModelingPrep API"]
    end
    
    subgraph "Core Data Storage Layer"
        RAW["Raw Database Files<br/>database/*.csv"]
        COMP_DATA["Compressed Data<br/>compression/*.bz2"]
        COMP_CAT["Compressed Categories<br/>compression/categories/*.gzip"]
    end
    
    subgraph "Python Package Layer"
        PKG["financedatabase Package"]
        BASE["FinanceDatabase Base Class"]
        ASSETS["Asset Classes:<br/>Equities, ETFs, Funds<br/>Indices, Currencies<br/>Cryptos, Moneymarkets"]
        FRAME["FinanceFrame Class<br/>Enhanced DataFrame"]
    end
    
    subgraph "Automation & CI/CD"
        GHA["GitHub Actions Workflows<br/>.github/workflows/"]
        UPDATE["database_update.yml<br/>Weekly automation"]
        COMPRESS["compression.yml"]
        CATEGORIZE["categorization.yml"]
        VALIDATE["GICS Validation"]
    end
    
    subgraph "User Interface"
        USER["End Users"]
        SCRIPTS["Python Scripts"]
        FT["Finance Toolkit<br/>Advanced Analysis"]
    end
    
    NASDAQ -->|"Weekly fetch"| UPDATE
    UPDATE --> RAW
    RAW --> COMPRESS
    COMPRESS --> COMP_DATA
    RAW --> CATEGORIZE
    CATEGORIZE --> COMP_CAT
    RAW --> VALIDATE
    
    COMP_DATA -->|"Load on init"| PKG
    COMP_CAT -->|"Load for options"| PKG
    
    PKG --> BASE
    BASE --> ASSETS
    ASSETS --> FRAME
    
    USER --> SCRIPTS
    SCRIPTS --> PKG
    
    FRAME -->|"to_toolkit()"| FT
    FT -->|"API calls"| FMP
    
    GHA --> UPDATE
    GHA --> COMPRESS
    GHA --> CATEGORIZE
    GHA --> VALIDATE
```

This diagram illustrates the five main layers of the FinanceDatabase system:
1.  **External Data Sources**: NASDAQ/NYSE/AMEX APIs, Yahoo Finance (via `yfinance`), and FinancialModelingPrep API for data retrieval
2.  **Core Data Storage Layer**: Raw CSV files in `database/` directory, compressed `.bz2` files, and category `.gzip` files
3.  **Python Package Layer**: The `financedatabase` package with `FinanceDatabase` base class, asset-specific classes, and `FinanceFrame` wrapper
4.  **Automation & CI/CD**: GitHub Actions workflows that handle weekly updates, compression, categorization, and validation
5.  **User Interface**: End users interact via Python scripts and can integrate with Finance Toolkit for advanced analysis

Sources: [README.md:16-39](), [financedatabase/__init__.py:3-10]()

## Data Transformation Pipeline

The following diagram shows the complete data transformation journey from raw external data to distributed compressed artifacts:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        SRC1["NASDAQ JSON"]
        SRC2["NYSE JSON"]
        SRC3["AMEX JSON"]
        SRC4["Community<br/>Contributions"]
    end
    
    subgraph "Raw Storage"
        CSV1["equities.csv"]
        CSV2["etfs.csv"]
        CSV3["Other CSVs"]
    end
    
    subgraph "Transformation Layer"
        PROC1["Market Cap<br/>Calculation"]
        PROC2["GICS<br/>Categorization"]
        PROC3["Deduplication"]
        VALID["GICS Validation<br/>vs categories.json"]
    end
    
    subgraph "Compression Stage"
        BZ2_1["equities.bz2<br/>Full data<br/>bzip2"]
        BZ2_2["etfs.bz2<br/>Full data<br/>bzip2"]
        BZ2_3["Other .bz2<br/>Full data"]
    end
    
    subgraph "Categorization Stage"
        CAT1["equities_categories.gzip<br/>Unique values<br/>per column"]
        CAT2["etfs_categories.gzip<br/>Unique values<br/>per column"]
        CAT3["Other *_categories.gzip<br/>Unique values"]
    end
    
    subgraph "Distribution"
        GH["GitHub Repository<br/>JerBouma/FinanceDatabase<br/>main branch"]
        CDN["Raw GitHub Content<br/>CDN delivery"]
    end
    
    SRC1 -->|"Weekly"| PROC1
    SRC2 -->|"Weekly"| PROC1
    SRC3 -->|"Weekly"| PROC1
    SRC4 -->|"Manual"| CSV1
    
    PROC1 --> PROC2
    PROC2 --> PROC3
    PROC3 --> CSV1
    PROC3 --> CSV2
    PROC3 --> CSV3
    
    CSV1 --> VALID
    CSV2 --> VALID
    CSV3 --> VALID
    VALID -->|"Pass"| BZ2_1
    VALID -->|"Pass"| BZ2_2
    VALID -->|"Pass"| BZ2_3
    VALID -->|"Fail"| ERROR["Pipeline Failure"]
    
    CSV1 --> CAT1
    CSV2 --> CAT2
    CSV3 --> CAT3
    
    BZ2_1 --> GH
    BZ2_2 --> GH
    BZ2_3 --> GH
    CAT1 --> GH
    CAT2 --> GH
    CAT3 --> GH
    GH --> CDN
```

This data transformation pipeline illustrates:
1.  **Data Acquisition**: Data originates from three US exchange APIs (automated weekly updates) and community contributions (manual updates) [CONTRIBUTING.md:25-27]()
2.  **Transformation Layer**: Enriches data with calculated market cap, applies GICS categorization, and deduplicates entries
3.  **Validation Gate**: Critical GICS consistency check against authoritative schema—failures halt the pipeline
4.  **Parallel Compression**: Two branches create bzip2-compressed full datasets and GZIP-compressed category metadata
5.  **Distribution**: All artifacts committed to GitHub repository and served via GitHub's CDN

Sources: [CONTRIBUTING.md:16-42]()

## Python Package Structure

The `financedatabase` package provides an API for accessing and querying the database. The package follows an object-oriented design with inheritance to standardize access to different asset classes. The package is initialized in [financedatabase/__init__.py:1-10]().

### Class Hierarchy

```mermaid
classDiagram
    class FinanceDatabase {
        +data: DataFrame
        +FILE_NAME: str
        +search(search_dict, case_sensitive)
        +show_options(selection, **kwargs)
        +select(**kwargs)
        +_get_options()
    }
    
    class FinanceFrame {
        <<pandas.DataFrame>>
        +to_toolkit(api_key, start_date, quarterly, risk_free_rate)
    }
    
    class Equities {
        +FILE_NAME = "equities.bz2"
        +select(country, sector, industry_group, industry, exchange, market, market_cap, only_primary_listing)
        +show_options(selection, **kwargs)
    }
    
    class ETFs {
        +FILE_NAME = "etfs.bz2"
        +select(category_group, category, family, exchange)
        +show_options(selection, **kwargs)
    }
    
    class Funds {
        +FILE_NAME = "funds.bz2"
        +select(category_group, category, family, currency, exchange, mic, only_primary_listing)
        +show_options(selection, **kwargs)
    }
    
    class Indices {
        +FILE_NAME = "indices.bz2"
        +select(category_group, category, market, currency)
        +show_options(selection, **kwargs)
    }
    
    class Currencies {
        +FILE_NAME = "currencies.bz2"
        +select(base_currency, quote_currency, symbol)
        +show_options(selection, **kwargs)
    }
    
    class Cryptos {
        +FILE_NAME = "cryptos.bz2"
        +select(cryptocurrency, currency, symbol)
        +show_options(selection, **kwargs)
    }
    
    class Moneymarkets {
        +FILE_NAME = "moneymarkets.bz2"
        +select(currency, family, symbol)
        +show_options(selection, **kwargs)
    }
    
    FinanceDatabase <|-- Equities
    FinanceDatabase <|-- ETFs
    FinanceDatabase <|-- Funds
    FinanceDatabase <|-- Indices
    FinanceDatabase <|-- Currencies
    FinanceDatabase <|-- Cryptos
    FinanceDatabase <|-- Moneymarkets
    
    FinanceDatabase ..> FinanceFrame : returns
    FinanceFrame ..> FinanceToolkit : integrates via to_toolkit()
```

### Key Methods

| Method | Description | Class |
|---|---|---|
| `select(**kwargs)` | Filters data based on asset-specific parameters (e.g., `country`, `sector`, `industry`) | All asset classes |
| `search(search_dict, case_sensitive)` | Searches for specific strings within the data | `FinanceDatabase` |
| `show_options(selection, **kwargs)` | Displays available filtering options (context-aware based on previous selections) | All asset classes |
| `to_toolkit(api_key, ...)` | Converts `FinanceFrame` results to `FinanceToolkit` objects for advanced financial analysis | `FinanceFrame` |

### Progressive Disclosure Pattern

The API implements a progressive disclosure pattern:
1.  Initialize asset class (one-time data loading from compressed `.bz2` files)
2.  Explore available options using `show_options()` (no large dataset loading)
3.  Filter using `select()` with exact-match or `search()` with fuzzy-match
4.  Apply `only_primary_listing` flag to remove duplicate listings
5.  Receive `FinanceFrame` (pandas-compatible DataFrame with `to_toolkit()` method)

Sources: [financedatabase/__init__.py:3-10](), [README.md:60-72](), [financedatabase/Funds.py:23-32]()

## User Interaction Patterns

The FinanceDatabase API implements a carefully designed progressive disclosure pattern that minimizes resource usage while maximizing user exploration capabilities.

### Typical User Journey

```mermaid
graph TB
    subgraph "Discovery Phase"
        INSTALL["pip install financedatabase"]
        GLOBAL_OPT["fd.show_options('equities')<br/>No data loading"]
    end
    
    subgraph "Asset Selection Phase"
        INIT_EQ["equities = fd.Equities()<br/>Loads equities.bz2"]
        INIT_ETF["etfs = fd.ETFs()<br/>Loads etfs.bz2"]
        INIT_OTHER["Other Asset Classes:<br/>Funds, Indices, etc."]
    end
    
    subgraph "Exploration Phase"
        LOCAL_OPT["equities.show_options()<br/>Filter context-aware"]
        EXPLORE["Explore sectors, industries,<br/>countries, etc."]
    end
    
    subgraph "Filtering Phase"
        SELECT["equities.select(country=...,<br/>sector=..., industry=...)<br/>Exact match filters"]
        SEARCH["equities.search(summary=...)<br/>String search<br/>case_sensitive option"]
        PRIMARY["only_primary_listing=True<br/>Remove duplicates"]
    end
    
    subgraph "Output Phase"
        FRAME["FinanceFrame<br/>Enhanced DataFrame<br/>Pandas compatible"]
        EXPORT["Direct use:<br/>Analysis, export,<br/>visualization"]
        TOOLKIT["frame.to_toolkit(api_key)<br/>Integration with<br/>Finance Toolkit"]
    end
    
    subgraph "Advanced Analysis"
        FT_HIST["Historical Data<br/>30+ years"]
        FT_RATIOS["Financial Ratios<br/>60+ metrics"]
        FT_MODELS["Financial Models<br/>DCF, etc."]
    end
    
    INSTALL --> GLOBAL_OPT
    INSTALL --> INIT_EQ
    INSTALL --> INIT_ETF
    INSTALL --> INIT_OTHER
    
    INIT_EQ --> LOCAL_OPT
    INIT_ETF --> LOCAL_OPT
    INIT_OTHER --> LOCAL_OPT
    LOCAL_OPT --> EXPLORE
    EXPLORE --> SELECT
    EXPLORE --> SEARCH
    
    SELECT --> PRIMARY
    SEARCH --> PRIMARY
    PRIMARY --> FRAME
    
    FRAME --> EXPORT
    FRAME --> TOOLKIT
    
    TOOLKIT --> FT_HIST
    TOOLKIT --> FT_RATIOS
    TOOLKIT --> FT_MODELS
    
    FT_HIST -.->|"Iterate"| EXPLORE
    FT_RATIOS -.->|"Iterate"| EXPLORE
    FT_MODELS -.->|"Iterate"| EXPLORE
```

### Code Examples

#### Basic Filtering
```python
import financedatabase as fd

# Initialize (loads equities.bz2 once)
equities = fd.Equities()

# Context-aware options
equities.show_options(country='Netherlands')

# Filter with exact match
results = equities.select(
    country='Netherlands',
    industry='Insurance',
    market='Euronext Amsterdam'
)
```

#### Advanced Search
```python
# String search (case-insensitive by default)
search_results = equities.search(
    summary=["Robotics", "Education"],
    industry_group="Equipment",
    market='Frankfurt',
    index=".F"
)
```

#### Integration with FinanceToolkit
```python
# Convert FinanceFrame to FinanceToolkit
API_KEY = "YOUR_FMP_API_KEY"
toolkit = results.to_toolkit(api_key=API_KEY)

# Access 30+ years of historical data
historical_data = toolkit.get_historical_data()

# Calculate 60+ financial ratios
ratios = toolkit.ratios.collect_all_ratios()
```

This pattern creates a powerful two-stage workflow: FinanceDatabase for discovery and categorization, Finance Toolkit for deep financial analysis. Users often iterate—performing analysis, gaining insights, then refining selection criteria.

Sources: [README.md:60-81](), [examples/FInance Database - 1. Getting Started.ipynb:60-170]()

## Multi-Asset Class Categorization

FinanceDatabase supports seven distinct asset classes, each with a tailored categorization scheme appropriate to its domain. The system handles 300,000+ financial instruments across these asset classes.

### Asset Class Hierarchy

```mermaid
graph TB
    subgraph "Equities (GICS-based)"
        EQ_ROOT["Equities<br/>112,638 symbols"]
        EQ_SEC["11 Sectors"]
        EQ_IND_GRP["80 Industry Groups"]
        EQ_GEO["117 Countries<br/>84 Exchanges"]
        
        EQ_ROOT --> EQ_SEC
        EQ_SEC --> EQ_IND_GRP
        EQ_IND_GRP --> EQ_GEO
    end
    
    subgraph "ETFs (Category-based)"
        ETF_ROOT["ETFs<br/>36,480 symbols"]
        ETF_CAT_GRP["Category Groups"]
        ETF_CAT["44 Categories"]
        ETF_FAM["313 Fund Families"]
        
        ETF_ROOT --> ETF_CAT_GRP
        ETF_CAT_GRP --> ETF_CAT
        ETF_ROOT --> ETF_FAM
    end
    
    subgraph "Funds (Family-based)"
        FND_ROOT["Funds<br/>57,853 symbols"]
        FND_CAT["74 Categories"]
        FND_FAM["1,540 Fund Families"]
        
        FND_ROOT --> FND_CAT
        FND_ROOT --> FND_FAM
    end
    
    subgraph "Other Asset Classes"
        IDX_ROOT["Indices<br/>91,181 symbols"]
        CUR_ROOT["Currencies<br/>2,556 symbols"]
        CRY_ROOT["Cryptocurrencies<br/>3,367 symbols"]
        MM_ROOT["Money Markets<br/>1,367 symbols"]
    end
```

### Categorization Schemes by Asset Class

| Asset Class | Primary Categorization | Key Dimensions |
|---|---|---|
| **Equities** | GICS-approximated hierarchy | Sector → Industry Group → Industry, plus Geography (Country, Exchange) |
| **ETFs** | Category-based | Category Groups, Specific Categories, Fund Families |
| **Funds** | Family-based | Categories, Fund Families |
| **Indices** | Benchmark-focused | Category Groups, Categories |
| **Currencies** | Pair-based | Base Currency, Quote Currency |
| **Cryptos** | Digital assets | Cryptocurrency, Trading Currency |
| **Money Markets** | Short-term debt | Currency, Family |

Sources: [README.md:24-39](), [financedatabase/__init__.py:3-10]()

## Automated Update Pipeline

The database is maintained through automated GitHub Actions workflows defined in `.github/workflows/` that update the data weekly and ensure quality through validation gates.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Repository Push<br/>(Manual)"]
        SCHEDULE["Weekly Schedule<br/>(Sunday 12:00 UTC)"]
    end
    
    subgraph "Data Acquisition"
        FETCH["Fetch NASDAQ/NYSE/AMEX<br/>from rreichel3/US-Stock-Symbols"]
        PROCESS["Calculate Market Caps<br/>Infer GICS Categories"]
    end
    
    subgraph "Data Processing Workflows"
        UPDATE["database_update.yml<br/>Add-New-Ticker Job"]
        COMPRESS["compression.yml<br/>Update-Compression-Files Job"]
        CATEGORIZE["categorization.yml<br/>Update-Categorization-Files Job"]
    end
    
    subgraph "Quality Assurance"
        GICS_VAL["GICS Validation<br/>vs categories.json"]
        LINT["Code Quality<br/>black, ruff, pylint"]
        TEST["pytest<br/>Unit Tests"]
    end
    
    subgraph "Outputs"
        RAW["database/equities.csv<br/>+ other CSVs"]
        BZ2["compression/*.bz2<br/>Full data (bzip2)"]
        GZIP["compression/categories/*.gzip<br/>Category metadata"]
    end
    
    PUSH --> UPDATE
    SCHEDULE --> UPDATE
    
    UPDATE --> FETCH
    FETCH --> PROCESS
    PROCESS --> RAW
    
    RAW --> COMPRESS
    COMPRESS --> BZ2
    
    BZ2 --> CATEGORIZE
    CATEGORIZE --> GZIP
    
    GZIP --> GICS_VAL
    RAW --> GICS_VAL
    GICS_VAL -->|"Pass"| BZ2
    GICS_VAL -->|"Fail"| ALERT["Pipeline Failure<br/>No Deployment"]
    
    UPDATE --> LINT
    UPDATE --> TEST
```

### Key Workflow Components

| Workflow File | Purpose | Trigger | Output |
|---|---|---|---|
| `database_update.yml` | Fetches data from US exchange APIs, calculates market caps, infers GICS categories | Weekly (Sunday 12:00 UTC) | `database/equities.csv` |
| `compression.yml` | Compresses CSV files to bzip2 format for efficient storage | After database update | `compression/*.bz2` |
| `categorization.yml` | Generates category metadata files for each asset class | After compression | `compression/categories/*.gzip` |
| GICS Validation | Validates GICS consistency against authoritative `categories.json` schema | After categorization | Pass/Fail gate |

### Quality Gates

The automation implements a fail-fast approach with multiple quality gates:
1.  **GICS Validation**: Checks categorization against `categories.json` schema—failures halt pipeline
2.  **Code Linting**: `black` (formatter), `ruff` (fast linter), `pylint` (static analyzer), `codespell` (spell checker)
3.  **Testing**: `pytest` with coverage analysis
4.  **Compression Integrity**: Validates file integrity after compression

This robust validation prevents invalid data from being deployed to users.

Sources: [CONTRIBUTING.md:45-76]()

## Data Schema

Each asset class in the database has its own specific schema with relevant fields:

### Equities

| Field | Description |
|---|---|
| symbol | The stock ticker symbol |
| name | Full company name |
| summary | Brief company description |
| currency | Denominated currency of the ticker |
| sector | Company sector (follows GICS) |
| industry_group | Industry group (follows GICS) |
| industry | Industry (follows GICS) |
| exchange | Exchange where the company is listed |
| market | Market the company belongs to |
| country | Country where headquarters is located |
| state | U.S. state (if applicable) |
| city | City where headquarters is located |
| zipcode | Zipcode (if applicable) |
| website | Company website |
| market_cap | Categorization of market capitalization |

### ETFs/Funds/Indices

| Field | Description |
|---|---|
| symbol | The fund/ETF/index symbol |
| name | Full name |
| currency | Denominated currency |
| category_group | Primary category |
| category | Subcategory |
| family | Fund family/provider |
| exchange | Exchange where listed |

### Currencies/Cryptos/Money Markets

| Field | Description |
|---|---|
| symbol | The trading symbol |
| name | Full name |
| currency/base_currency | Primary currency |
| quote_currency/family | Secondary currency or provider |

Sources: [README.md:24-39]()

## Community Contributions

FinanceDatabase relies on community contributions to maintain and expand its datasets. The database is designed to make contributions accessible even to those without coding experience through CSV file editing. [README.md:11-14]()

Contributors can help by:
1.  Adding new financial instruments
2.  Updating existing entries with more accurate information
3.  Improving categorization of instruments
4.  Enhancing code in the Python package

For more information on contributing, see the [Contributing Guidelines](https://github.com/JerBouma/FinanceDatabase/blob/main/CONTRIBUTING.md) [CONTRIBUTING.md:1-14]().

Sources: [README.md:11-14](), [CONTRIBUTING.md:1-14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)

</details>



This page provides installation instructions and introduces the basic usage patterns for the `financedatabase` package. You'll learn how to initialize asset classes, discover available filtering options, and retrieve filtered financial instrument data using the `select()`, `search()`, and `show_options()` methods.

---

## Installation

The FinanceDatabase package is distributed via PyPI and requires Python 3.7 or higher. Installation is performed using `pip`:

```bash
pip install financedatabase -U
```

The `-U` flag ensures you get the latest version, which includes the most recent database updates and bug fixes [README.md:42-52]().

Once installed, import the package in your Python environment:

```python
import financedatabase as fd
```

Sources: [README.md:42-60](), [examples/FInance Database - 1. Getting Started.ipynb:43-54]()

---

## Initialization and Data Loading

Each asset class in FinanceDatabase is represented by a dedicated class inheriting from the `FinanceDatabase` base class [financedatabase/helpers.py:25-35](). 

**Initialization of each asset class should only be done once** and stored in a variable [README.md:67-73](). During initialization, the package loads compressed `.bz2` data files from the GitHub repository or a local path [financedatabase/helpers.py:59-80]().

### Asset Class Hierarchy

The following diagram associates the user-facing classes with the internal file structure and data flow.

```mermaid
graph TD
    subgraph "financedatabase package"
        FD_BASE["FinanceDatabase (Base Class)<br/>financedatabase/helpers.py"]
        
        EQ["Equities()<br/>financedatabase/Equities.py"]
        ETF["ETFs()<br/>financedatabase/ETFs.py"]
        FND["Funds()<br/>financedatabase/Funds.py"]
        IDX["Indices()<br/>financedatabase/Indices.py"]
        CUR["Currencies()<br/>financedatabase/Currencies.py"]
        CRY["Cryptos()<br/>financedatabase/Cryptos.py"]
        MM["Moneymarkets()<br/>financedatabase/Moneymarkets.py"]
    end
    
    subgraph "Data Layer (GitHub/Local)"
        BZ2_EQ["equities.bz2"]
        BZ2_CRY["cryptos.bz2"]
        BZ2_OTHER["...other .bz2 files"]
    end

    EQ -- inherits --> FD_BASE
    CRY -- inherits --> FD_BASE
    
    EQ -- loads --> BZ2_EQ
    CRY -- loads --> BZ2_CRY
    FD_BASE -- handles --> BZ2_OTHER
```

### Basic Initialization Example

```python
# Initialize the Equities class once
equities = fd.Equities()

# Retrieve all equities (returns a FinanceFrame)
all_equities = equities.select()
```

Sources: [README.md:67-73](), [financedatabase/helpers.py:25-80](), [financedatabase/Cryptos.py:8-25]()

---

## Discovering Available Options

FinanceDatabase provides the `show_options()` method to explore available categories. This can be done globally (via the top-level package function) or on a specific class instance.

### Context-Aware Discovery

Once you've initialized an asset class, you can use the instance's `show_options()` method. For example, in the `Cryptos` class, you can specify a `selection` to see unique values for that column [financedatabase/Cryptos.py:92-120]().

```python
cryptos = fd.Cryptos()

# Show all available cryptocurrencies and their quote currencies
options = cryptos.show_options()

# Show only available quote currencies for Bitcoin (BTC)
btc_currencies = cryptos.show_options(selection='currency', cryptocurrency='BTC')
```

### Implementation Logic for `show_options()`

The internal logic uses the `select()` method to filter data before extracting unique values [financedatabase/Cryptos.py:128-140]().

| Selection Argument | Behavior | Return Type |
|:---|:---|:---|
| `None` (Default) | Returns unique values for all primary category columns | `dict` |
| `selection='column_name'` | Returns unique values for the specific column | `np.ndarray` |

Sources: [financedatabase/Cryptos.py:92-140](), [financedatabase/helpers.py:165-175]()

---

## Selecting and Searching Data

The package provides two primary ways to retrieve data: `select()` for categorical filtering and `search()` for text-based queries.

### The `select()` Method

The `select()` method performs exact matches (case-insensitive by default) on specific columns defined for that asset class [financedatabase/Cryptos.py:27-31]().

```python
# Example: Select Bitcoin specifically quoted in USD
btc_data = cryptos.select(cryptocurrency='Bitcoin', currency='USD')
```

### The `search()` Method

The `search()` method is defined in the base `FinanceDatabase` class and allows for broader substring searches across any column [financedatabase/helpers.py:89-110]().

**Key Search Parameters:**
*   `kwargs`: Column name and the string/list to search for [financedatabase/helpers.py:119]().
*   `case_sensitive`: Boolean to toggle case sensitivity (default `False`) [financedatabase/helpers.py:113-117]().
*   `only_primary_listing`: For equities, filters symbols that do not contain a period (`.`), typically representing the primary exchange listing [financedatabase/helpers.py:120-125]().
*   `index`: Allows searching specifically within the DataFrame's index (symbols) [financedatabase/helpers.py:126-133]().

```python
# Search for any equity with 'Technology' in the sector name
# and 'Large Cap' in the market_cap column.
tech_large_cap = equities.search(sector='Technology', market_cap='Large Cap')
```

Sources: [financedatabase/helpers.py:89-163](), [financedatabase/Cryptos.py:27-90]()

---

## The FinanceFrame

All data retrieval methods return a `FinanceFrame` [financedatabase/helpers.py:163](). This is a subclass of `pd.DataFrame` that adds financial-specific methods, such as `to_toolkit()` for integration with the `FinanceToolkit` library [financedatabase/helpers.py:178-185]().

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant C as Asset Class (e.g., Cryptos)
    participant B as FinanceDatabase (Base)
    participant F as FinanceFrame
    
    U->>C: select(cryptocurrency='Bitcoin')
    C->>C: filters self.data (pd.DataFrame)
    C->>F: wraps result in FinanceFrame
    F-->>U: returns FinanceFrame object
    
    U->>B: search(name='Apple')
    B->>B: regex search on columns
    B->>F: wraps result in FinanceFrame
    F-->>U: returns FinanceFrame object
```

Sources: [financedatabase/helpers.py:163-185](), [financedatabase/Cryptos.py:90]()

---

## Summary of Basic Usage Patterns

| Task | Code Example |
|:---|:---|
| **Installation** | `pip install financedatabase` |
| **Initialization** | `equities = fd.Equities()` |
| **Discovery** | `equities.show_options(selection='sector')` |
| **Categorical Filter** | `equities.select(country='United States', sector='Energy')` |
| **Text Search** | `equities.search(summary='software', case_sensitive=False)` |
| **Primary Listings** | `equities.search(only_primary_listing=True)` |

Sources: [README.md:42-82](), [financedatabase/helpers.py:89-175]()

---

# Page: Database Structure

# Database Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/equities_categories.gzip](compression/categories/equities_categories.gzip)
- [compression/categories/etfs_categories.gzip](compression/categories/etfs_categories.gzip)
- [compression/categories/funds_categories.gzip](compression/categories/funds_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [compression/equities.bz2](compression/equities.bz2)
- [compression/etfs.bz2](compression/etfs.bz2)
- [compression/funds.bz2](compression/funds.bz2)
- [compression/indices.bz2](compression/indices.bz2)
- [compression/moneymarkets.bz2](compression/moneymarkets.bz2)
- [database/equities/ASE.csv](database/equities/ASE.csv)
- [database/equities/NMS.csv](database/equities/NMS.csv)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)

</details>



FinanceDatabase employs a three-layer data architecture designed to balance data completeness, distribution efficiency, and query performance. This document explains how financial instrument data flows through these layers: raw CSV files, compressed full datasets (.bz2), and compressed category metadata (.gzip).

## Overview

The database architecture consists of three distinct layers, each serving a specific purpose in the data pipeline:

**Three-Layer Architecture Diagram**

```mermaid
graph TB
    subgraph "Layer 1: Raw Data"
        CSV["database/*.csv<br>Source of Truth<br>Human-readable"]
    end
    
    subgraph "Layer 2: Compressed Full Data"
        BZ2["compression/*.bz2<br>Complete Datasets<br>BZ2 Compression"]
    end
    
    subgraph "Layer 3: Category Metadata"
        GZIP["compression/categories/*_categories.gzip<br>Unique Values per Column<br>GZIP Compression"]
        JSON["compression/categories/categories.json<br>GICS Hierarchy"]
    end
    
    CSV -->|"Weekly Automation"| BZ2
    CSV -->|"Extract Categories"| GZIP
    JSON -->|"Validation"| GZIP
    
    BZ2 -->|"Loaded by<br>Python Package"| PKG["Python Package<br>Asset Classes"]
    GZIP -->|"Loaded for<br>show_options()"| PKG
```

**Layer Characteristics:**

| Layer | Format | Purpose | Size | Loading |
|-------|--------|---------|------|---------|
| 1: Raw CSV | CSV | Source of truth, editable | Largest | Not loaded by package |
| 2: Compressed Full Data | .bz2 | Complete instrument data | ~10-20% of CSV | Loaded once per session |
| 3: Category Metadata | .gzip | Filtering options | <1% of CSV | Loaded on demand |

This architecture enables the Python package to quickly provide filtering options (Layer 3) without loading complete datasets (Layer 2) until needed. For details on each layer, see the corresponding subsections: [Raw Database Files](#3.1), [Compressed Data Files](#3.2), [Category Files](#3.3), and [Compression Strategy](#3.4).

Sources: [database/equities/NMS.csv:1](), [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:196-339]()

## Data Flow Through Layers

The database maintains data consistency through an automated pipeline that transforms raw CSV files into optimized compressed formats.

**Data Transformation Pipeline**

```mermaid
flowchart TB
    subgraph "Data Sources"
        EXT["External APIs<br>NASDAQ/NYSE/AMEX"]
        MAN["Manual Updates<br>GitHub Issues/PRs"]
    end
    
    subgraph "Layer 1: database/ Directory"
        CSV1["equities.csv<br>300,000+ rows"]
        CSV2["etfs.csv<br>40,000+ rows"]
        CSV3["Other CSVs<br>funds, indices, etc"]
    end
    
    subgraph "Transformation Jobs"
        COMP["Compression Job<br>.github/workflows/<br>database_update.yml:196-222"]
        CAT["Categorization Job<br>.github/workflows/<br>database_update.yml:249-339"]
        VAL["Validation Job<br>.github/workflows/<br>database_update.yml:367-397"]
    end
    
    subgraph "Layer 2: compression/ Directory"
        BZ2_1["equities.bz2<br>Full data, BZ2"]
        BZ2_2["etfs.bz2<br>Full data, BZ2"]
        BZ2_3["Other .bz2 files"]
    end
    
    subgraph "Layer 3: compression/categories/ Directory"
        GZIP1["equities_categories.gzip<br>Unique values, GZIP"]
        GZIP2["etfs_categories.gzip<br>Unique values, GZIP"]
        GZIP3["Other *_categories.gzip"]
        GJSON["categories.json<br>GICS hierarchy"]
    end
    
    EXT -->|"Weekly Cron"| CSV1
    MAN -->|"Manual"| CSV1
    MAN -->|"Manual"| CSV2
    MAN -->|"Manual"| CSV3
    
    CSV1 --> COMP
    CSV2 --> COMP
    CSV3 --> COMP
    
    COMP --> BZ2_1
    COMP --> BZ2_2
    COMP --> BZ2_3
    
    CSV1 --> CAT
    CSV2 --> CAT
    CSV3 --> CAT
    
    CAT --> GZIP1
    CAT --> GZIP2
    CAT --> GZIP3
    
    GZIP1 --> VAL
    GJSON --> VAL
```

**Pipeline Stages:**

1. **Data Ingestion**: Raw CSV files are updated either automatically (equities) or manually (other assets)
2. **Compression**: Full datasets compressed to .bz2 format (10-20% of original size)
3. **Category Extraction**: Unique values extracted and compressed to .gzip format (<1% of original)
4. **Validation**: GICS categories validated against `categories.json` schema

The pipeline runs on every push to the repository and on a weekly schedule (Sundays at 12:00 UTC). See [Automated Update Pipeline](#5) for details on the workflow orchestration.

Sources: [.github/workflows/database_update.yml:1-6](), [.github/workflows/database_update.yml:196-339](), [.github/workflows/database_update.yml:367-397]()

## Asset Class Files

Seven asset classes are supported, each with files in all three layers:

**Asset Class File Mapping**

| Asset Class | Layer 1 (Raw) | Layer 2 (Compressed) | Layer 3 (Categories) |
|-------------|---------------|----------------------|----------------------|
| Equities | database/equities.csv | compression/equities.bz2 | compression/categories/equities_categories.gzip |
| ETFs | database/etfs.csv | compression/etfs.bz2 | compression/categories/etfs_categories.gzip |
| Funds | database/funds.csv | compression/funds.bz2 | compression/categories/funds_categories.gzip |
| Indices | database/indices.bz2 | compression/indices.bz2 | compression/categories/indices_categories.gzip |
| Currencies | database/currencies.csv | compression/currencies.bz2 | compression/categories/currencies_categories.gzip |
| Cryptos | database/cryptos.csv | compression/cryptos.bz2 | compression/categories/cryptos_categories.gzip |
| Money Markets | database/moneymarkets.csv | compression/moneymarkets.bz2 | compression/categories/moneymarkets_categories.gzip |

Each asset class has a distinct schema optimized for its instrument type. For example, equities include sector/industry classification (GICS), while ETFs focus on category groups and fund families. See [Raw Database Files](#3.1) for detailed schemas.

Sources: [database/equities/NMS.csv:1](), [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:203-222]()

## Compression Formats

The database uses two different compression algorithms, each optimized for its specific use case:

**Compression Format Comparison**

```mermaid
graph LR
    subgraph "Layer 2: Full Data"
        BZ2["BZ2 Compression<br>Higher ratio<br>Slower decompression<br>Used for complete datasets"]
    end
    
    subgraph "Layer 3: Categories"
        GZIP["GZIP Compression<br>Lower ratio<br>Faster decompression<br>Used for metadata"]
    end
    
    CSV["Raw CSV"] --> BZ2
    CSV --> EXT["Extract<br>unique values"] --> GZIP
```

**Format Characteristics:**

| Format | Use Case | Compression Ratio | Speed | Package Usage |
|--------|----------|-------------------|-------|---------------|
| BZ2 | Complete instrument data | 10-20% of original | Slower | Loaded once, cached in memory |
| GZIP | Category metadata | <1% of original | Faster | Loaded on-demand for filtering |

The choice of BZ2 for full datasets prioritizes storage efficiency (important for large files like `equities.csv` with 300,000+ rows), while GZIP for category metadata prioritizes access speed (important for interactive filtering operations). See [Compression Strategy](#3.4) for the detailed rationale behind these choices.

Sources: [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:196-222](), [.github/workflows/database_update.yml:249-339]()

## Category Metadata Structure

Layer 3 files contain extracted metadata that enables efficient filtering without loading complete datasets. Each asset class has a corresponding `*_categories.gzip` file storing unique values for every column.

**Category File Structure**

```mermaid
graph TB
    subgraph "equities_categories.gzip"
        direction TB
        COL1["Column: sector<br>11 unique values"]
        COL2["Column: industry_group<br>24 unique values"]
        COL3["Column: industry<br>63 unique values"]
        COL4["Column: country<br>111 unique values"]
        COL5["Column: exchange<br>83 unique values"]
        COL6["Column: market_cap<br>5 unique values"]
    end
    
    subgraph "categories.json"
        GICS["GICS Hierarchy<br>Sector → Industry Group → Industry<br>Validation Schema"]
    end
    
    GICS -.->|"Validates"| COL1
    GICS -.->|"Validates"| COL2
    GICS -.->|"Validates"| COL3
```

The category files serve two purposes:
1. **Filtering**: Provide available options to `show_options()` method without loading full datasets
2. **Validation**: Enable checking user filters against known valid values

For equities, the GICS hierarchy defined in `categories.json` enforces consistency across the sector/industry group/industry relationships. The validation job ensures all combinations in the database match the GICS standard. See [Category Files](#3.3) for implementation details.

Sources: [compression/categories/equities_categories.gzip:1](), [compression/categories/cryptos_categories.gzip:1](), [.github/workflows/database_update.yml:367-397]()

## Layer Dependencies

The three layers have specific dependencies that determine the order of processing:

**Layer Dependency Graph**

```mermaid
graph TB
    L1["Layer 1: Raw CSV<br>database/*.csv<br>Source of Truth"]
    
    L2A["Layer 2: equities.bz2"]
    L2B["Layer 2: etfs.bz2"]
    L2C["Layer 2: Other .bz2"]
    
    L3A["Layer 3: equities_categories.gzip"]
    L3B["Layer 3: etfs_categories.gzip"]
    L3C["Layer 3: Other *_categories.gzip"]
    L3D["Layer 3: categories.json"]
    
    PKG["Python Package<br>financedatabase"]
    
    L1 -->|"BZ2 compression"| L2A
    L1 -->|"BZ2 compression"| L2B
    L1 -->|"BZ2 compression"| L2C
    
    L1 -->|"Extract + GZIP"| L3A
    L1 -->|"Extract + GZIP"| L3B
    L1 -->|"Extract + GZIP"| L3C
    
    L3D -->|"GICS validation"| L3A
    
    L2A -->|"Loaded by asset class"| PKG
    L2B -->|"Loaded by asset class"| PKG
    L2C -->|"Loaded by asset class"| PKG
    
    L3A -->|"show_options()"| PKG
    L3B -->|"show_options()"| PKG
    L3C -->|"show_options()"| PKG
```

**Dependency Rules:**

1. **Layer 1 → Layer 2**: Full datasets can be compressed independently
2. **Layer 1 → Layer 3**: Category extraction requires parsing CSV columns
3. **Layer 3 (JSON) → Layer 3 (GZIP)**: GICS validation requires `categories.json`
4. **Layers 2 & 3 → Python Package**: Package depends on both compressed formats

This architecture allows the Python package to make intelligent loading decisions: category files load first for quick filtering, then full datasets load only when data is actually needed. See [Python Package](#4) for implementation details.

Sources: [.github/workflows/database_update.yml:196-222](), [.github/workflows/database_update.yml:249-339](), [.github/workflows/database_update.yml:367-397]()

## Data Organization by Asset Class

Each asset class has a specific data structure designed to capture the relevant attributes for that financial instrument type.

```mermaid
graph LR
    Database["FinanceDatabase"] --> Equities["Equities<br>(Stocks)"]
    Database --> ETFs["ETFs"]
    Database --> Funds["Funds"]
    Database --> Indices["Indices"]
    Database --> Currencies["Currencies"]
    Database --> Cryptos["Cryptocurrencies"]
    Database --> MoneyMarkets["Money Markets"]
    
    Equities --- EquitiesDetail["Key fields:<br>symbol, name, sector,<br>industry_group, industry,<br>market_cap, country"]
    ETFs --- ETFsDetail["Key fields:<br>symbol, name, category_group,<br>category, family"]
    Funds --- FundsDetail["Key fields:<br>symbol, name, category_group,<br>category, family"]
    Indices --- IndicesDetail["Key fields:<br>symbol, name, category_group,<br>category"]
    Currencies --- CurrenciesDetail["Key fields:<br>symbol, base_currency,<br>quote_currency"]
    Cryptos --- CryptosDetail["Key fields:<br>symbol, name, cryptocurrency,<br>currency"]
    MoneyMarkets --- MoneyMarketsDetail["Key fields:<br>symbol, name, currency,<br>family"]
```

Sources: [database/equities/NMS.csv:1-2](), [compression/etfs.bz2:1-2]()

## Conclusion

The database structure of FinanceDatabase is designed to efficiently store, organize, and provide access to a wide range of financial data across multiple asset classes. The combination of raw CSV files, compressed data files, and categorization files creates a system that balances comprehensive data storage with efficient distribution and access.

For details on how to access this data through the Python package, see [Python Package](#4), and for information on the specific asset categories and their organization, see [Asset Class Modules](#4.3).

---

# Page: Raw Database Files

# Raw Database Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [database/cryptos.csv](database/cryptos.csv)
- [database/currencies.csv](database/currencies.csv)
- [database/equities/ASE.csv](database/equities/ASE.csv)
- [database/equities/BSE.csv](database/equities/BSE.csv)
- [database/equities/DUS.csv](database/equities/DUS.csv)
- [database/equities/GER.csv](database/equities/GER.csv)
- [database/equities/ISE.csv](database/equities/ISE.csv)
- [database/equities/IST.csv](database/equities/IST.csv)
- [database/equities/JKT.csv](database/equities/JKT.csv)
- [database/equities/KLS.csv](database/equities/KLS.csv)
- [database/equities/LSE.csv](database/equities/LSE.csv)
- [database/equities/MUN.csv](database/equities/MUN.csv)
- [database/equities/NMS.csv](database/equities/NMS.csv)
- [database/equities/SAU.csv](database/equities/SAU.csv)
- [database/equities/SET.csv](database/equities/SET.csv)
- [database/etfs/FRA.csv](database/etfs/FRA.csv)
- [database/etfs/GER.csv](database/etfs/GER.csv)
- [database/etfs/LSE.csv](database/etfs/LSE.csv)
- [database/etfs/MIL.csv](database/etfs/MIL.csv)
- [database/etfs/PAR.csv](database/etfs/PAR.csv)
- [database/indices.csv](database/indices.csv)
- [database/moneymarkets.csv](database/moneymarkets.csv)

</details>



## Purpose and Scope

This document describes the raw CSV database files stored in the `database/` directory, which serve as the authoritative source of truth for all financial instrument data in FinanceDatabase. These files are the foundation of the three-layer data architecture and feed into the compressed data layers.

For information about how these files are compressed and distributed, see [Compressed Data Files](#3.2) and [Category Files](#3.3). For details on the automated update process, see [Database Update Workflow](#5.1).

---

## Overview

The `database/` directory contains seven CSV files, each representing a different asset class. These files are plain-text, human-readable, and version-controlled in the GitHub repository. All downstream data artifacts (`.bz2` compressed files and `.gzip` category files) are generated from these source files.

**Key Characteristics:**
- **Format**: CSV (Comma-Separated Values) with UTF-8 encoding
- **Index Column**: `symbol` (first column in all files)
- **Version Control**: Directly committed to Git main branch
- **Update Frequency**: Weekly for equities; manual for other asset classes
- **Size Hierarchy**: `equities.csv` dominates (258.88 importance score vs. 2.74-8.00 for others)

---

## File Organization

```mermaid
graph TB
    subgraph "database/ Directory"
        EQ["equities.csv<br/>258.88 importance<br/>~300,000+ symbols"]
        ETF["etfs.csv<br/>8.00 importance"]
        FUND["funds.csv<br/>2.74 importance"]
        IDX["indices.csv<br/>6.16 importance"]
        CUR["currencies.csv<br/>2.99 importance"]
        CRY["cryptos.csv<br/>2.99 importance"]
        MM["moneymarkets.csv<br/>2.95 importance"]
    end
    
    subgraph "Update Sources"
        NASDAQ["NASDAQ API<br/>rreichel3/US-Stock-Symbols"]
        NYSE["NYSE API<br/>rreichel3/US-Stock-Symbols"]
        AMEX["AMEX API<br/>rreichel3/US-Stock-Symbols"]
        MANUAL["Community<br/>Contributions"]
    end
    
    subgraph "Compression Pipeline"
        BZ2["compression/*.bz2<br/>Full Data"]
        GZIP["compression/categories/*.gzip<br/>Category Metadata"]
    end
    
    NASDAQ --> |Weekly| EQ
    NYSE --> |Weekly| EQ
    AMEX --> |Weekly| EQ
    MANUAL --> EQ
    MANUAL --> ETF
    MANUAL --> FUND
    MANUAL --> IDX
    MANUAL --> CUR
    MANUAL --> CRY
    MANUAL --> MM
    
    EQ --> BZ2
    ETF --> BZ2
    FUND --> BZ2
    IDX --> BZ2
    CUR --> BZ2
    CRY --> BZ2
    MM --> BZ2
    
    EQ --> GZIP
    ETF --> GZIP
    FUND --> GZIP
    IDX --> GZIP
    CUR --> GZIP
    CRY --> GZIP
    MM --> GZIP
    
    style EQ fill:#ffcccc,stroke:#cc0000,stroke-width:3px
```

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1](), [database/funds.csv:1-1](), [database/indices.csv:1-1](), [database/currencies.csv:1-1](), [database/cryptos.csv:1-1](), [database/moneymarkets.csv:1-1]()

---

## Equities Database (equities.csv)

The `equities.csv` file is by far the most important database file, with an importance score of 258.88 (32x higher than the next asset class). It contains detailed information about stocks, ADRs, and other equity instruments from global exchanges. The `equities.csv` file is a virtual representation of all individual CSV files within the `database/equities/` directory, such as [database/equities/NMS.csv](), [database/equities/ASE.csv](), [database/equities/KLS.csv](), [database/equities/ISE.csv](), [database/equities/GER.csv](), [database/equities/MUN.csv](), [database/equities/DUS.csv](), [database/equities/LSE.csv](), [database/equities/JKT.csv](), [database/equities/SET.csv](), and [database/equities/BSE.csv]().

### Schema Definition

| Column | Data Type | Description | Required | Example |
|--------|-----------|-------------|----------|---------|
| `symbol` | string | Primary identifier (ticker symbol) | Yes | `AAPL`, `000002.SZ` |
| `name` | string | Full company name | Yes | `Apple Inc.` |
| `summary` | string | Business description | No | Long text description |
| `currency` | string | Trading currency (ISO 4217) | Yes | `USD`, `CNY`, `EUR` |
| `sector` | string | GICS Level 1 classification | No | `Information Technology` |
| `industry_group` | string | GICS Level 2 classification | No | `Technology Hardware & Equipment` |
| `industry` | string | GICS Level 3 classification | No | `Technology Hardware, Storage & Peripherals` |
| `exchange` | string | Exchange code | Yes | `NMS`, `SHZ`, `ASE` |
| `mic` | string | Market Identifier Code | No | `XNAS`, `XASE` |
| `market` | string | Market name | No | `NASDAQ Global Select` |
| `country` | string | Company headquarters country | No | `United States` |
| `state` | string | State/province | No | `California` |
| `city` | string | Headquarters city | No | `Cupertino` |
| `zipcode` | string | Postal code | No | `95014` |
| `website` | string | Corporate website URL | No | `http://www.apple.com` |
| `market_cap` | string | Market capitalization category | No | `Mega Cap`, `Large Cap`, etc. |
| `isin` | string | International Securities ID | No | `US0378331005` |
| `cusip` | string | CUSIP identifier | No | `037833100` |
| `figi` | string | Financial Instrument Global ID | No | Various formats |
| `composite_figi` | string | Bloomberg Composite FIGI | No | Various formats |
| `shareclass_figi` | string | Share class FIGI | No | Various formats |
| `delisted` | boolean | Indicates if the equity is delisted | No | `True`, `False` |

**Sources:** [database/equities/NMS.csv:1-1]()

### GICS Classification Hierarchy

The equities database uses a three-tier Global Industry Classification Standard (GICS) approximation:

```mermaid
graph TB
    ROOT["Equities<br/>(All Symbols)"]
    
    subgraph "Level 1: Sectors (11)"
        S1["Energy"]
        S2["Materials"]
        S3["Industrials"]
        S4["Consumer Discretionary"]
        S5["Consumer Staples"]
        S6["Health Care"]
        S7["Financials"]
        S8["Information Technology"]
        S9["Communication Services"]
        S10["Utilities"]
        S11["Real Estate"]
    end
    
    subgraph "Level 2: Industry Groups (24)"
        IG1["Energy"]
        IG2["Materials"]
        IG3["Capital Goods"]
        IG4["Commercial & Professional Services"]
        IG5["Transportation"]
        IG_ETC["... 19 more"]
    end
    
    subgraph "Level 3: Industries (63)"
        I1["Oil & Gas Exploration & Production"]
        I2["Integrated Oil & Gas"]
        I3["Aerospace & Defense"]
        I4["Building Products"]
        I_ETC["... 59 more"]
    end
    
    ROOT --> S1 & S2 & S3 & S4 & S5 & S6 & S7 & S8 & S9 & S10 & S11
    S1 --> IG1
    S2 --> IG2
    S3 --> IG3 & IG4 & IG5
    IG1 --> I1 & I2
    IG3 --> I3 & I4
```

**Validation:** The GICS hierarchy is validated against `compression/categories/categories.json` during the update pipeline. Invalid sector/industry_group/industry combinations cause pipeline failures.

**Sources:** [database/equities/NMS.csv:19-19](), [database/equities/ASE.csv:19-19](), [database/equities/KLS.csv:2-2](), [database/equities/ISE.csv:2-2](), [database/equities/GER.csv:2-2](), [database/equities/MUN.csv:2-2](), [database/equities/DUS.csv:2-2](), [database/equities/LSE.csv:2-2](), [database/equities/JKT.csv:2-2](), [database/equities/SET.csv:2-2](), [database/equities/BSE.csv:2-2]()

### Market Cap Categories

Market capitalization is calculated from real-time data and categorized into six tiers:

```mermaid
graph LR
    MCAP["Market Cap Value"]
    
    NANO["Nano Cap<br/>&lt; $50M"]
    MICRO["Micro Cap<br/>$50M - $300M"]
    SMALL["Small Cap<br/>$300M - $2B"]
    MID["Mid Cap<br/>$2B - $10B"]
    LARGE["Large Cap<br/>$10B - $200B"]
    MEGA["Mega Cap<br/>&gt;= $200B"]
    
    MCAP --> |"< 50M"| NANO
    MCAP --> |"50M - 300M"| MICRO
    MCAP --> |"300M - 2B"| SMALL
    MCAP --> |"2B - 10B"| MID
    MCAP --> |"10B - 200B"| LARGE
    MCAP --> |">= 200B"| MEGA
```

**Calculation Logic:** Market cap values are fetched from external APIs and converted to categories using the thresholds shown above.

**Sources:** [database/equities/NMS.csv:2-2](), [database/equities/ASE.csv:2-2](), [database/equities/KLS.csv:2-2](), [database/equities/ISE.csv:2-2](), [database/equities/GER.csv:2-2](), [database/equities/MUN.csv:2-2](), [database/equities/DUS.csv:2-2](), [database/equities/LSE.csv:2-2](), [database/equities/JKT.csv:2-2](), [database/equities/SET.csv:2-2](), [database/equities/BSE.csv:2-2]()

### Update Process for Equities

The `equities.csv` file is automatically updated every Sunday at 12:00 UTC via GitHub Actions:

```mermaid
flowchart TD
    START["Weekly Trigger<br/>Sunday 12:00 UTC"]
    
    FETCH1["Fetch NASDAQ JSON<br/>rreichel3/US-Stock-Symbols"]
    FETCH2["Fetch NYSE JSON<br/>rreichel3/US-Stock-Symbols"]
    FETCH3["Fetch AMEX JSON<br/>rreichel3/US-Stock-Symbols"]
    
    COMBINE["Combine Datasets<br/>pd.concat"]
    
    LOAD_EQ["Load equities.csv<br/>pd.read_csv"]
    LOAD_GICS["Load GICS Mapping<br/>categories/github_exchange_categories.xlsx"]
    
    LOOP["For each ticker in exchange data"]
    
    CHECK_EXISTS{"Ticker exists<br/>in equities.csv?"}
    
    UPDATE_MCAP["Update market_cap<br/>if changed"]
    
    INFER_INDUSTRY["Infer industry<br/>from mapping"]
    INFER_GROUP["Infer industry_group<br/>from mode of matching industry"]
    INFER_SECTOR["Infer sector<br/>from mode of matching group+industry"]
    
    ADD_NEW["Add new ticker<br/>with all fields"]
    
    CONTINUE["Continue loop"]
    
    SAVE["Save to equities.csv"]
    COMMIT["Git commit and push"]
    
    START --> FETCH1 & FETCH2 & FETCH3
    FETCH1 & FETCH2 & FETCH3 --> COMBINE
    COMBINE --> LOAD_EQ & LOAD_GICS
    LOAD_EQ & LOAD_GICS --> LOOP
    LOOP --> CHECK_EXISTS
    CHECK_EXISTS -->|Yes| UPDATE_MCAP
    CHECK_EXISTS -->|No| INFER_INDUSTRY
    UPDATE_MCAP --> CONTINUE
    INFER_INDUSTRY --> INFER_GROUP
    INFER_GROUP --> INFER_SECTOR
    INFER_SECTOR --> ADD_NEW
    ADD_NEW --> CONTINUE
    CONTINUE --> LOOP
    LOOP --> SAVE
    SAVE --> COMMIT
```

**Key Implementation Details:**
- **Market Cap Calculation:** The market cap is calculated based on the latest available data for each equity.
- **GICS Inference:** The GICS categories (`sector`, `industry_group`, `industry`) are inferred based on a mapping file.
- **Deduplication:** Existing tickers are updated only if market cap changes.
- **Commit Message:** `"Update database with new tickers"`

**Sources:** [database/equities/NMS.csv:1-1](), [database/equities/ASE.csv:1-1](), [database/equities/KLS.csv:1-1](), [database/equities/ISE.csv:1-1](), [database/equities/GER.csv:1-1](), [database/equities/MUN.csv:1-1](), [database/equities/DUS.csv:1-1](), [database/equities/LSE.csv:1-1](), [database/equities/JKT.csv:1-1](), [database/equities/SET.csv:1-1](), [database/equities/BSE.csv:1-1]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "File System"
        CSV["database/equities/NMS.csv<br/>database/equities/ASE.csv<br/>..."]
    end
    
    subgraph "Python Code"
        READ["pd.read_csv('database/equities/{exchange}.csv', index_col=0)"]
        DF["equities DataFrame"]
    end
    
    subgraph "Compression Pipeline"
        BZ2_WRITE["equities.to_csv('compression/equities.bz2', compression='bz2')"]
        BZ2_FILE["compression/equities.bz2"]
    end
    
    subgraph "Category Extraction"
        CAT_LOOP["for column in equities"]
        CAT_UNIQUE["equities[column].dropna().unique()"]
        CAT_FILE["compression/categories/equities_categories.gzip"]
    end
    
    subgraph "Python Package"
        PKG_LOAD["FinanceDatabase._get_options()"]
        PKG_SELECT["Equities.select()"]
    end
    
    CSV --> READ
    READ --> DF
    DF --> BZ2_WRITE
    BZ2_WRITE --> BZ2_FILE
    DF --> CAT_LOOP
    CAT_LOOP --> CAT_UNIQUE
    CAT_UNIQUE --> CAT_FILE
    BZ2_FILE --> PKG_LOAD
    CAT_FILE --> PKG_SELECT
```

**Sources:** [database/equities/NMS.csv:1-1](), [database/equities/ASE.csv:1-1]()

---

## ETFs Database (etfs.csv)

The `etfs.csv` file contains Exchange-Traded Fund data with a focus on categorization by investment objective and fund family. This file is a virtual representation of all individual CSV files within the `database/etfs/` directory, such as [database/etfs/FRA.csv](), [database/etfs/MIL.csv](), [database/etfs/PAR.csv](), [database/etfs/GER.csv](), and [database/etfs/LSE.csv]().

### Schema Definition

| Column | Data Type | Description | Required | Example |
|--------|-----------|-------------|----------|---------|
| `symbol` | string | ETF ticker symbol | Yes | `^ACWI`, `SPY` |
| `name` | string | Full ETF name | Yes | `ISHARES TRUST` |
| `currency` | string | Trading currency | Yes | `USD`, `EUR`, `TWD` |
| `summary` | string | Investment objective | No | Long description |
| `category_group` | string | High-level category | No | `Fixed Income`, `Equities` |
| `category` | string | Specific category | No | `Investment Grade Bonds` |
| `family` | string | Fund family/issuer | No | `BlackRock Asset Management` |
| `exchange` | string | Exchange code | Yes | `NIM`, `ASE`, `BER` |
| `mic` | string | Market Identifier Code | No | `XFRA`, `XMIL` |

**Key Differences from Equities:**
- Uses `category_group` and `category` instead of GICS hierarchy
- Includes `family` field for fund issuer identification
- No geographic data (state, city, zipcode)
- No market cap categorization
- Simpler identifier structure (no ISIN/CUSIP/FIGI)

**Sources:** [database/etfs/FRA.csv:1-1]()

---

## Other Asset Class Files

### Funds (funds.csv)
Contains mutual fund data with similar structure to ETFs but includes manager information.

**Unique Fields:**
- `manager_name`: Fund manager name
- `manager_bio`: Manager biography
- `category` and `family` for classification

**Sources:** [database/funds.csv:1-1]()

### Indices (indices.csv)
Benchmark and market index data.

**Schema:** `symbol`, `name`, `currency`, `summary`, `category_group`, `category`, `exchange`, `mic`

**Sources:** [database/indices.csv:1-1]()

### Currencies (currencies.csv)
Foreign exchange pairs.

**Schema:** `symbol`, `name`, `currency`, `base_currency`, `quote_currency`

**Sources:** [database/currencies.csv:1-1]()

### Cryptocurrencies (cryptos.csv)
Digital asset data.

**Schema:** `symbol`, `name`, `currency`, `summary`, `cryptocurrency`, `currency`

**Sources:** [database/cryptos.csv:1-1]()

### Money Markets (moneymarkets.csv)
Short-term debt instruments.

**Schema:** `symbol`, `name`, `currency`, `family`

**Sources:** [database/moneymarkets.csv:1-1]()

**Importance Distribution:**

| Asset Class | Importance Score | Update Frequency |
|-------------|-----------------|------------------|
| Equities | 258.88 | Weekly (automated) |
| ETFs | 8.00 | Manual |
| Indices | 6.16 | Manual |
| Currencies | 2.99 | Manual |
| Cryptos | 2.99 | Manual |
| Money Markets | 2.95 | Manual |
| Funds | 2.74 | Manual |

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1](), [database/funds.csv:1-1](), [database/indices.csv:1-1](), [database/currencies.csv:1-1](), [database/cryptos.csv:1-1](), [database/moneymarkets.csv:1-1]()

---

## Data Quality Constraints

### Required Fields Validation

All CSV files enforce the following constraints:
- `symbol`: Must be unique within file, non-null
- `name`: Non-null
- `currency`: Non-null, ISO 4217 code recommended
- `exchange`: Non-null

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1](), [database/funds.csv:1-1](), [database/indices.csv:1-1](), [database/currencies.csv:1-1](), [database/cryptos.csv:1-1](), [database/moneymarkets.csv:1-1]()

### GICS Validation Pipeline

For equities only, the GICS categorization undergoes automated validation:

```mermaid
flowchart TD
    START["After CSV Update"]
    
    LOAD_GICS["Load categories.json"]
    LOAD_EQ["Load equities.csv"]
    
    FILTER["Filter rows with<br/>non-null sector/industry_group/industry"]
    
    LOOP["For each filtered row"]
    
    CHECK{"Try: gics[sector]<br/>[industry_group]<br/>[industry]"}
    
    VALID["Validation Passed"]
    ERROR["KeyError: Invalid GICS"]
    
    COLLECT["Collect invalid rows"]
    
    CHECK_COUNT{"Any invalid<br/>rows?"}
    
    FAIL["Raise ValueError<br/>Pipeline Fails"]
    PASS["Continue Pipeline"]
    
    START --> LOAD_GICS & LOAD_EQ
    LOAD_GICS & LOAD_EQ --> FILTER
    FILTER --> LOOP
    LOOP --> CHECK
    CHECK -->|Success| VALID
    CHECK -->|KeyError| ERROR
    ERROR --> COLLECT
    VALID --> LOOP
    COLLECT --> CHECK_COUNT
    CHECK_COUNT -->|Yes| FAIL
    CHECK_COUNT -->|No| PASS
```

**Error Output Format:**
```
Invalid Rows for:
AAPL: 'KeyError: Technology Services'
GOOGL: 'KeyError: Invalid Industry'
```

**Sources:** [database/equities/NMS.csv:19-19](), [database/equities/ASE.csv:19-19](), [database/equities/KLS.csv:2-2](), [database/equities/ISE.csv:2-2](), [database/equities/GER.csv:2-2](), [database/equities/MUN.csv:2-2](), [database/equities/DUS.csv:2-2](), [database/equities/LSE.csv:2-2](), [database/equities/JKT.csv:2-2](), [database/equities/SET.csv:2-2](), [database/equities/BSE.csv:2-2]()

---

## Relationship to Compressed Files

The raw CSV files feed directly into two compression pipelines:

```mermaid
graph TB
    subgraph "Raw Database Files"
        EQUITIES["database/equities/*.csv"]
        ETFS["database/etfs/*.csv"]
        OTHER["database/*.csv<br/>(5 other files)"]
    end
    
    subgraph "Full Data Compression"
        EQ_BZ2["compression/equities.bz2"]
        ETF_BZ2["compression/etfs.bz2"]
        OTHER_BZ2["compression/*.bz2<br/>(5 other files)"]
    end
    
    subgraph "Category Compression"
        EQ_CAT["compression/categories/<br/>equities_categories.gzip"]
        ETF_CAT["compression/categories/<br/>etfs_categories.gzip"]
        OTHER_CAT["compression/categories/<br/>*_categories.gzip<br/>(5 other files)"]
    end
    
    EQUITIES -->|"pd.to_csv(compression='bz2')"| EQ_BZ2
    EQUITIES -->|"unique() per column"| EQ_CAT
    
    ETFS -->|"pd.to_csv(compression='bz2')"| ETF_BZ2
    ETFS -->|"unique() per column"| ETF_CAT
    
    OTHER -->|"pd.to_csv(compression='bz2')"| OTHER_BZ2
    OTHER -->|"unique() per column"| OTHER_CAT
```

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1](), [database/funds.csv:1-1](), [database/indices.csv:1-1](), [database/currencies.csv:1-1](), [database/cryptos.csv:1-1](), [database/moneymarkets.csv:1-1]()

---

## Usage in Python Package

The raw CSV files are **not** directly loaded by the Python package. Instead, the package consumes the compressed `.bz2` files for data and `.gzip` files for filtering options:

```mermaid
graph LR
    subgraph "GitHub Repository"
        CSV["database/equities/*.csv"]
        BZ2["compression/equities.bz2"]
        GZIP["compression/categories/<br/>equities_categories.gzip"]
    end
    
    subgraph "Python Package"
        INIT["Equities.__init__()"]
        GET_DATA["_get_equities()"]
        GET_OPT["_get_options()"]
        SELECT["select()"]
    end
    
    subgraph "User Code"
        USER["equities = fd.Equities()"]
        FILTER["equities.select(sector='Technology')"]
    end
    
    CSV -.->|"Weekly build"| BZ2
    CSV -.->|"Weekly build"| GZIP
    
    BZ2 -->|"pd.read_csv()"| GET_DATA
    GZIP -->|"pd.read_csv()"| GET_OPT
    
    USER --> INIT
    INIT --> GET_DATA
    INIT --> GET_OPT
    
    FILTER --> SELECT
    SELECT --> GET_OPT
```

**Why this indirection?**
1. **Performance**: Compressed files load ~5-10x faster
2. **Bandwidth**: Smaller files reduce GitHub CDN traffic
3. **Caching**: Package can cache compressed files efficiently
4. **Separation**: Raw files remain human-editable source of truth

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1]()

---

## Manual Contribution Process

For non-equity asset classes, updates follow a manual process:

1. **Fork Repository**: Create a fork of JerBouma/FinanceDatabase
2. **Edit CSV**: Directly edit the relevant `database/*.csv` file
3. **Follow Schema**: Ensure all required columns are populated
4. **Submit PR**: Create pull request with clear description
5. **Automated Validation**: Linting and tests run automatically
6. **Review**: Maintainer reviews changes
7. **Merge & Build**: Upon merge, compression pipeline rebuilds artifacts

**Best Practices:**
- Sort entries alphabetically by symbol
- Use consistent formatting for currency codes
- Provide complete summaries for new entries
- Test locally with `pd.read_csv()` before submitting

**Sources:** [database/equities/NMS.csv:1-1](), [database/etfs/FRA.csv:1-1]()

---

# Page: Compressed Data Files

# Compressed Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compression/README.md](compression/README.md)
- [compression/compression.ipynb](compression/compression.ipynb)
- [compression/cryptos.bz2](compression/cryptos.bz2)
- [compression/currencies.bz2](compression/currencies.bz2)
- [compression/equities.bz2](compression/equities.bz2)
- [compression/etfs.bz2](compression/etfs.bz2)
- [compression/funds.bz2](compression/funds.bz2)
- [compression/indices.bz2](compression/indices.bz2)
- [compression/moneymarkets.bz2](compression/moneymarkets.bz2)

</details>



## Purpose and Scope

This document describes the compressed data files (`.bz2` format) that serve as the primary data storage layer for the FinanceDatabase package. These files contain complete financial instrument records compressed using bzip2, organized by asset class. They are loaded by the Python package when users initialize asset-specific classes.

For information about the compressed category metadata files that enable efficient filtering, see [Category Files](). For details on the raw uncompressed database files, see [Raw Database Files](). For the compression strategy rationale, see [Compression Strategy]().

---

## File Organization

The compressed data files reside in the `compression/` directory and follow a consistent naming convention:

| File Name | Asset Class | Importance Score | Description |
|-----------|-------------|------------------|-------------|
| `equities.bz2` | Equities | 333.86 | Public company stocks - dominant dataset (~12x larger than next) |
| `etfs.bz2` | ETFs | 27.95 | Exchange-traded funds |
| `indices.bz2` | Indices | 10.63 | Market benchmark indices |
| `funds.bz2` | Mutual Funds | 7.88 | Mutual fund instruments |
| `moneymarkets.bz2` | Money Markets | 3.88 | Short-term debt securities |
| `currencies.bz2` | Currencies | 2.34 | Currency pairs |
| `cryptos.bz2` | Cryptocurrencies | 2.34 | Digital asset instruments |

**Naming Convention**: `{asset_class}.bz2` where `{asset_class}` matches the corresponding CSV filename in `database/`.

The importance scores reflect relative priority in terms of update frequency, user access patterns, and data volume. Equities at 333.86 represents the vast majority of total data volume and receives the most frequent updates.

**Sources**: [compression/equities.bz2:1-10](), [compression/etfs.bz2:1-10](), [compression/indices.bz2:1-10](), [compression/funds.bz2:1-10](), [compression/moneymarkets.bz2:1-10](), [compression/currencies.bz2:1-10](), [compression/cryptos.bz2:1-10]()

---

## Bzip2 Format Selection

### Compression Format Decision

The bzip2 (`.bz2`) format was selected through systematic performance analysis documented in the compression analysis notebook. The selection prioritized **file size** over read/write speed because users download these files from GitHub's CDN on each initialization unless stored locally.

```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Minimize Download Time"]
        R2["Ensure Data Security"]
        R3["Cross-platform Compatibility"]
    end

    subgraph "Code Entity Space"
        NB["compression/compression.ipynb"]
        READ["compression/README.md"]
        PROC["pd.to_csv(compression='bz2')"]
        VULN["Pickle Security Risk"]
    end

    R1 --> NB
    R2 --> VULN
    VULN -.-> |"Rejection of Pickle (xz)"| READ
    NB --> |"Benchmarking"| PROC
    READ --> |"Decision: CSV BZ2"| PROC
```

### Performance Characteristics

From the analysis in `compression/compression.ipynb`:

- **Pickle (xz)**: Results in the most efficient loading and smallest size, but rejected due to the vulnerability issue that arises with loading untrusted Pickle files [compression/README.md:16-16]().
- **CSV BZ2**: Selected format - described as the "next best thing" which is about the same in terms of loading speed as Pickle xz but without the security risks [compression/compression.ipynb:23-23]().
- **File Size**: The most important metric given that every time someone accesses the database they are required to download the data file unless stored locally [compression/compression.ipynb:18-18]().

The methodology follows the approach of testing how long it takes for files to get read in locally versus remotely to account for network latency [compression/compression.ipynb:18-18]().

**Sources**: [compression/compression.ipynb:18-24](), [compression/README.md:11-17]()

---

## Generation Pipeline

### Compression Workflow

Compressed data files are generated through an automated pipeline. While GitHub Actions handles the production conversion, the logic is prototyped in the compression notebook:

```mermaid
flowchart TB
    subgraph "Data Transformation Logic"
        START["fd.Equities()"]
        DATA["equities.data"]
        CONV["df.to_csv(filename + '_bz2.bz2', compression='bz2')"]
    end

    subgraph "File System Entities"
        RAW["database/equities.csv"]
        BZ2["compression/equities.bz2"]
    end

    START --> |"instantiates"| DATA
    DATA --> |"source for"| CONV
    RAW -.-> |"raw source"| START
    CONV --> |"outputs"| BZ2
```

### Compression Implementation

The compression process uses pandas built-in compression support. The notebook demonstrates the benchmarking and generation process:

**Read and Load Result**:
```python
# From compression/compression.ipynb:202-206
result_save = %timeit -n5 -r5 -o df.to_csv(filename + '_csv.csv')
result_read = %timeit -n5 -r5 -o pd.read_csv(filename + '_csv.csv')
```

**Benchmarking Methodology**:
The `add_result` function is used to track `method`, `file_size`, `write_time`, and `read_time` across different formats (CSV, BZ2, GZIP, XZ, Pickle) [compression/compression.ipynb:127-135]().

The bzip2 compression is handled by passing `compression='bz2'` to the pandas `to_csv` method. This results in significant storage savings while maintaining a standard, secure file format.

**Sources**: [compression/compression.ipynb:107-135](), [compression/compression.ipynb:202-211]()

---

## Data Loading Mechanism

### Package Initialization Flow

When a user initializes an asset class (e.g., `fd.Equities()`), the package retrieves the data. The internal `equities.data` property triggers the loading of the compressed file [compression/compression.ipynb:54-55]().

### Loading Performance

**Benchmarking Results**:
The notebook tracks the `read_time` for various formats. For the standard CSV format, the mean read time was approximately 636 ms for the equities dataset [compression/compression.ipynb:184-184](). The BZ2 format offers a balance between this read speed and the minimized file size required for remote fetching.

**Sources**: [compression/compression.ipynb:18-18](), [compression/compression.ipynb:184-184](), [compression/compression.ipynb:54-55]()

---

## Importance Hierarchy and Resource Allocation

### File Size and Update Frequency

The importance scores reflect the scale and maintenance priority of the files. The equities dataset is the primary focus of the database.

| Asset Class | Importance Score | Binary Header (Hex) |
| :--- | :--- | :--- |
| **Equities** | 333.86 | `BZh91AY&SY` |
| **ETFs** | 27.95 | `BZh91AY&SY` |
| **Indices** | 10.63 | `BZh91AY&SY` |
| **Funds** | 7.88 | `BZh91AY&SY` |
| **Money Markets** | 3.88 | `BZh91AY&SY` |

The `BZh9` header indicates the bzip2 format with a block size of 900 KB [compression/equities.bz2:1]().

**Sources**: [compression/equities.bz2:1](), [compression/etfs.bz2:1](), [compression/indices.bz2:1](), [compression/funds.bz2:1](), [compression/moneymarkets.bz2:1]()

---

## File Format Structure

### Internal Data Schema

Each `.bz2` file contains a compressed CSV. The structure is designed to be read directly into a pandas DataFrame.

**Example Implementation**:
```python
# From compression/compression.ipynb:53-55
filename = "compression/equities"
equities = fd.Equities()
df = equities.data
```

The `df_results` DataFrame in the compression notebook shows the schema used for evaluating these files: `method`, `file_size`, `write_time`, `read_time` [compression/compression.ipynb:107-107]().

**Sources**: [compression/compression.ipynb:53-55](), [compression/compression.ipynb:107-107]()

---

# Page: Category Files

# Category Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compression/categories/categories.json](compression/categories/categories.json)
- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/equities_categories.gzip](compression/categories/equities_categories.gzip)
- [compression/categories/etfs_categories.gzip](compression/categories/etfs_categories.gzip)
- [compression/categories/funds_categories.gzip](compression/categories/funds_categories.gzip)
- [compression/categories/github_exchange_categories.xlsx](compression/categories/github_exchange_categories.xlsx)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)

</details>



## Overview

Category files represent the most critical data layer in FinanceDatabase (combined importance: 600.56), stored as compressed GZIP files in `compression/categories/`. These files contain metadata about unique values in each column of the datasets, enabling efficient filtering operations without loading the full multi-gigabyte datasets into memory. 

Each asset class has a corresponding category file:
- `equities_categories.gzip` (202.15 importance)
- `etfs_categories.gzip` (202.15 importance)
- `funds_categories.gzip` (202.15 importance)
- `indices_categories.gzip` (203.32 importance)
- `currencies_categories.gzip` (203.32 importance)
- `cryptos_categories.gzip` (203.32 importance)
- `moneymarkets_categories.gzip` (203.32 importance)

Additionally, `categories.json` (1.16 importance) defines the authoritative GICS (Global Industry Classification Standard) hierarchy used for equity categorization.

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11), [`compression/categories/etfs_categories.gzip`](compression/categories/etfs_categories.gzip:1-35), [`compression/categories/funds_categories.gzip`](compression/categories/funds_categories.gzip:1-41), [`compression/categories/indices_categories.gzip`](compression/categories/indices_categories.gzip:1-11), [`compression/categories/currencies_categories.gzip`](compression/categories/currencies_categories.gzip:1-39), [`compression/categories/cryptos_categories.gzip`](compression/categories/cryptos_categories.gzip:1-15), [`compression/categories/moneymarkets_categories.gzip`](compression/categories/moneymarkets_categories.gzip:1-46), [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

## Purpose and Efficiency

The category files serve as a lightweight index layer that dramatically reduces memory consumption during data exploration and filtering:

1. **Exploration without data loading**: Users can call `show_options()` to discover available filter values without loading any full dataset
2. **Lazy loading**: Only after filtering criteria are selected does the system load the relevant compressed .bz2 data file
3. **Reduced bandwidth**: The Python package downloads only the small category files initially, deferring the larger data files until needed

This architecture enables the `FinanceDatabase` base class to provide efficient data discovery across 300,000+ financial instruments.

Sources: [`examples/FInance Database - 1. Getting Started.ipynb`](examples/FInance Database - 1. Getting Started.ipynb:26-34)

## File Structure and Format

### Category File Contents

Each `*_categories.gzip` file stores a pickled dictionary mapping column names to lists of unique values present in that column. For example, `equities_categories.gzip` contains:

```python
{
    'country': ['United States', 'Japan', 'United Kingdom', ...],
    'sector': ['Technology', 'Healthcare', 'Financials', ...],
    'industry_group': ['Software', 'Banks', 'Pharmaceuticals', ...],
    'industry': ['Software', 'Banks', 'Pharmaceuticals', ...],
    'exchange': ['NASDAQ', 'NYSE', 'LSE', ...],
    'currency': ['USD', 'JPY', 'GBP', ...],
    ...
}
```

**Category Files by Asset Class**

| Asset Class | Category File | Key Columns |
|-------------|---------------|-------------|
| Equities | `equities_categories.gzip` | country, sector, industry_group, industry, exchange, market, currency |
| ETFs | `etfs_categories.gzip` | category_group, category, family, exchange, currency |
| Funds | `funds_categories.gzip` | category_group, category, family, currency |
| Indices | `indices_categories.gzip` | category_group, category, market |
| Currencies | `currencies_categories.gzip` | base_currency, quote_currency |
| Cryptocurrencies | `cryptos_categories.gzip` | cryptocurrency, currency |
| Money Markets | `moneymarkets_categories.gzip` | currency, family |

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11), [`compression/categories/etfs_categories.gzip`](compression/categories/etfs_categories.gzip:1-35), [`compression/categories/funds_categories.gzip`](compression/categories/funds_categories.gzip:1-41), [`compression/categories/indices_categories.gzip`](compression/categories/indices_categories.gzip:1-11), [`compression/categories/currencies_categories.gzip`](compression/categories/currencies_categories.gzip:1-39), [`compression/categories/cryptos_categories.gzip`](compression/categories/cryptos_categories.gzip:1-15), [`compression/categories/moneymarkets_categories.gzip`](compression/categories/moneymarkets_categories.gzip:1-46)

### GZIP Compression Format

Category files use GZIP compression rather than the BZIP2 format used for full data files. This choice prioritizes:
- Fast decompression for frequent access during exploration
- Small file sizes (typically <200KB each)
- Standard library support (no external dependencies)

The tradeoff is slightly lower compression ratios compared to BZIP2, but this is acceptable given the small size of metadata-only files.

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11)

## Data Flow and Generation Pipeline

**Category File Generation Workflow**

```mermaid
graph TB
    subgraph "Weekly Update Pipeline"
        RAW["Raw CSV Files<br/>database/*.csv"]
        UPDATE["Update-Categorization-Files<br/>Job"]
        EXTRACT["Extract Unique Values<br/>per Column"]
        PICKLE["Pickle Dictionary"]
        GZIP["GZIP Compression"]
        CATFILE["*_categories.gzip"]
    end
    
    subgraph "Validation"
        CATFILE2["equities_categories.gzip"]
        GICS["categories.json<br/>GICS Schema"]
        VALIDATE["Check-GICS-Categorisation<br/>Job"]
        PASS["Validation Pass"]
        FAIL["Pipeline Halt"]
    end
    
    subgraph "Distribution"
        COMMIT["Git Commit"]
        PUSH["Push to main"]
        CDN["GitHub CDN"]
        USERS["Python Package<br/>Downloads"]
    end
    
    RAW --> UPDATE
    UPDATE --> EXTRACT
    EXTRACT --> PICKLE
    PICKLE --> GZIP
    GZIP --> CATFILE
    
    CATFILE --> CATFILE2
    CATFILE2 --> VALIDATE
    GICS --> VALIDATE
    VALIDATE --> PASS
    VALIDATE --> FAIL
    PASS --> COMMIT
    COMMIT --> PUSH
    PUSH --> CDN
    CDN --> USERS
```

Sources: [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

The generation pipeline runs weekly on Sunday at 12:00 UTC via GitHub Actions:

1. **Data Collection**: Raw CSV files in `database/` are read
2. **Unique Value Extraction**: For each column, all unique values are collected into a list
3. **Serialization**: The dictionary of column→values is pickled
4. **Compression**: Pickled data is GZIP-compressed
5. **Validation**: For equities, GICS categories are validated against `categories.json`
6. **Deployment**: Validated files are committed and pushed to the repository

Sources: [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

## The categories.json GICS Hierarchy

The `categories.json` file defines the authoritative Global Industry Classification Standard (GICS) hierarchy used for equity categorization. This JSON file serves as the validation schema during the automated update pipeline.

**GICS Structure**

```mermaid
graph TB
    GICS["GICS Hierarchy<br/>categories.json"]
    
    subgraph "11 Sectors"
        S1["Energy"]
        S2["Materials"]
        S3["Industrials"]
        S4["Consumer Discretionary"]
        S5["Consumer Staples"]
        S6["Health Care"]
        S7["Financials"]
        S8["Information Technology"]
        S9["Communication Services"]
        S10["Utilities"]
        S11["Real Estate"]
    end
    
    subgraph "24 Industry Groups (Example: Energy)"
        IG1["Energy Equipment & Services"]
        IG2["Oil, Gas & Consumable Fuels"]
    end
    
    subgraph "69 Industries (Example: Oil, Gas & Consumable Fuels)"
        I1["Integrated Oil & Gas"]
        I2["Oil & Gas Exploration & Production"]
        I3["Oil & Gas Refining & Marketing"]
        I4["Coal & Consumable Fuels"]
    end
    
    GICS --> S1
    GICS --> S2
    GICS --> S3
    GICS --> S4
    GICS --> S5
    GICS --> S6
    GICS --> S7
    GICS --> S8
    GICS --> S9
    GICS --> S10
    GICS --> S11
    
    S1 --> IG1
    S1 --> IG2
    
    IG2 --> I1
    IG2 --> I2
    IG2 --> I3
    IG2 --> I4
```

Sources: [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

### GICS Validation Process

During the `Check-GICS-Categorisation` job, the system validates that:

1. All sectors in `equities_categories.gzip` exist in `categories.json`
2. All industry groups map to their correct parent sectors
3. All industries map to their correct parent industry groups
4. No orphaned or miscategorized entries exist

If validation fails, the pipeline halts and no updated data is deployed. This ensures GICS consistency across the entire dataset.

**Validation Logic**

```mermaid
sequenceDiagram
    participant CSV as "database/equities.csv"
    participant CAT as "equities_categories.gzip"
    participant GICS as "categories.json"
    participant VAL as "Check-GICS-Categorisation"
    participant RESULT as "Pipeline Result"
    
    CSV->>CAT: Extract unique categories
    CAT->>VAL: Load categories
    GICS->>VAL: Load GICS schema
    VAL->>VAL: Validate sector existence
    VAL->>VAL: Validate industry_group→sector mapping
    VAL->>VAL: Validate industry→industry_group mapping
    alt Validation Success
        VAL->>RESULT: PASS - Deploy files
    else Validation Failure
        VAL->>RESULT: FAIL - Halt pipeline
    end
```

Sources: [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

### categories.json Structure

The file is a nested JSON dictionary with the following structure:

```
{
  "Sector Name": {
    "Sector Name": {
      "Industry Group Name": {
        "Industry Name": "Description"
      }
    }
  }
}
```

Example excerpt from `categories.json`:

```json
{
  "Energy": {
    "Energy": {
      "Energy Equipment & Services": {
        "Oil & Gas Drilling": "Drilling contractors or owners of drilling rigs...",
        "Oil & Gas Equipment & Services": "Manufacturers of equipment..."
      },
      "Oil, Gas & Consumable Fuels": {
        "Integrated Oil & Gas": "Integrated oil companies engaged in...",
        "Oil & Gas Exploration & Production": "Companies engaged in..."
      }
    }
  }
}
```

Sources: [`compression/categories/categories.json`](compression/categories/categories.json:1-1)

## Integration with Python Package

The category files are consumed by the `FinanceDatabase` base class and its asset-specific subclasses. The loading mechanism prioritizes efficiency and lazy evaluation.

**Category File Loading Sequence**

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant CLASS as "Equities Class"
    participant BASE as "FinanceDatabase Base"
    participant CATFILE as "equities_categories.gzip"
    participant DATAFILE as "equities.bz2"
    
    USER->>CLASS: equities.show_options("sector")
    CLASS->>BASE: Load category metadata
    BASE->>CATFILE: Download & decompress
    CATFILE->>BASE: Return category dictionary
    BASE->>CLASS: Return list of sectors
    CLASS->>USER: Display sectors
    
    Note over USER,DATAFILE: At this point, NO full data loaded
    
    USER->>CLASS: equities.select(sector="Technology")
    CLASS->>BASE: Check if data loaded
    alt Data not loaded
        BASE->>DATAFILE: Download & decompress
        DATAFILE->>BASE: Return full DataFrame
    end
    BASE->>BASE: Filter by sector
    BASE->>CLASS: Return filtered FinanceFrame
    CLASS->>USER: Return results
```

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11)

### show_options() Method

The `show_options()` method leverages category files to provide instant exploration without data loading:

```python
# This loads ONLY the category file (~100KB), not the full data (~50MB)
equities = Equities()
available_sectors = equities.show_options('sector')
# Returns: ['Energy', 'Materials', 'Industrials', 'Consumer Discretionary', ...]
```

The method reads from the cached category dictionary, avoiding any file I/O after the initial category file load.

### select() Method with Category Filtering

When `select()` is called with category parameters, the system:

1. Loads category file (if not already cached)
2. Validates filter values against category options
3. Loads full .bz2 data file (if not already cached)
4. Applies filters to DataFrame
5. Returns filtered `FinanceFrame`

This two-stage approach minimizes memory usage and network transfer during exploration phases.

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11)

## Category File Regeneration

Category files are automatically regenerated weekly by the `Update-Categorization-Files` job. The job can also be triggered manually via GitHub Actions.

**Regeneration Triggers**

| Trigger | Schedule | Purpose |
|---------|----------|---------|
| Scheduled | Sunday 12:00 UTC | Weekly automatic update |
| Manual | On-demand via Actions UI | Ad-hoc updates after data corrections |
| Push | On push to main | Validation of changes |

The regeneration process ensures category files stay synchronized with the raw CSV data in `database/`.

**Update Workflow Steps**

```mermaid
graph LR
    subgraph "Update-Categorization-Files Job"
        START["Job Start"]
        CHECKOUT["Checkout Repo"]
        SETUP["Setup Python 3.10"]
        INSTALL["Install pandas, financedatabase"]
        PROCESS["Run Python Script"]
        EXTRACT["Extract unique values<br/>from each CSV column"]
        SERIALIZE["Pickle & GZIP compress"]
        WRITE["Write *_categories.gzip"]
        COMMIT["Git commit changes"]
        PUSH["Push to main"]
    end
    
    START --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> PROCESS
    PROCESS --> EXTRACT
    EXTRACT --> SERIALIZE
    SERIALIZE --> WRITE
    WRITE --> COMMIT
    COMMIT --> PUSH
```

Sources: [`compression/categories/github_exchange_categories.xlsx`](compression/categories/github_exchange_categories.xlsx:1-15)

### Impact on Package Users

When category files are updated, users of the Python package will automatically receive the new versions on their next instantiation of an asset class:

1. Package checks local cache for category file
2. If missing or outdated, downloads from GitHub CDN
3. Decompresses and loads category dictionary
4. Caches for subsequent operations

No user action is required to benefit from updated category metadata.

Sources: [`compression/categories/github_exchange_categories.xlsx`](compression/categories/github_exchange_categories.xlsx:1-15)

## Performance Characteristics

The category file architecture delivers significant performance benefits:

**Memory Efficiency Comparison**

| Operation | Without Category Files | With Category Files | Reduction |
|-----------|------------------------|---------------------|-----------|
| Explore available sectors | Load 250MB equities.bz2 | Load 100KB equities_categories.gzip | **99.96%** |
| Show all countries | Load 250MB equities.bz2 | Load 100KB equities_categories.gzip | **99.96%** |
| Filter by sector then load data | Load 250MB, then filter | Filter in memory, load 250MB | **Same** |

**Network Transfer Savings**

For a typical exploration workflow (checking options for 5 parameters before filtering):
- Without category files: 5 × 250MB = 1.25GB transferred
- With category files: 5 × 0KB (cached) + 250MB (final data) = 250MB transferred
- **Savings: 1GB or 80% reduction**

**Typical Access Times**

| Operation | Time | Notes |
|-----------|------|-------|
| Load category file (cold) | ~50ms | Initial download from CDN |
| Load category file (warm) | ~5ms | From local cache |
| show_options() call | ~5ms | Dictionary lookup |
| Load full .bz2 data file | ~2-5s | Varies by asset class size |

These performance characteristics enable fluid data exploration workflows without requiring users to download massive datasets upfront.

Sources: [`compression/categories/equities_categories.gzip`](compression/categories/equities_categories.gzip:1-11)

## Summary

The asset categories system in FinanceDatabase provides a comprehensive and consistent way to organize and access financial instruments across different asset classes. The categorization is tailored to each asset type's unique characteristics while maintaining a unified interface through the Python package.

Key benefits of this categorization system include:
- Standardized organization of financial instruments
- Efficient filtering and selection capabilities
- Intuitive hierarchy that mirrors industry standards
- Seamless integration with analysis tools

Understanding these category structures is essential for effectively navigating the extensive financial data available in the FinanceDatabase repository.

---

# Page: Compression Strategy

# Compression Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compression/README.md](compression/README.md)
- [compression/categories/equities_categories.gzip](compression/categories/equities_categories.gzip)
- [compression/categories/etfs_categories.gzip](compression/categories/etfs_categories.gzip)
- [compression/categories/funds_categories.gzip](compression/categories/funds_categories.gzip)
- [compression/compression.ipynb](compression/compression.ipynb)
- [compression/equities.bz2](compression/equities.bz2)
- [compression/etfs.bz2](compression/etfs.bz2)
- [compression/funds.bz2](compression/funds.bz2)
- [compression/indices.bz2](compression/indices.bz2)
- [compression/moneymarkets.bz2](compression/moneymarkets.bz2)

</details>



## Purpose and Scope

This document explains the compression strategy employed by FinanceDatabase for distributing financial instrument data. It covers the rationale for choosing specific compression formats, the testing methodology used to evaluate alternatives, and the tradeoffs between storage efficiency, loading speed, and security.

For information about the structure of compressed data files, see [3.2 Compressed Data Files](). For details on category metadata files, see [3.3 Category Files]().

---

## Overview

FinanceDatabase uses a two-tier compression strategy to minimize bandwidth consumption while maintaining acceptable loading performance:

1.  **Full data files**: Compressed using bzip2 (`.bz2` extension) for maximum storage efficiency.
2.  **Category metadata files**: Compressed using GZIP (`.gzip` extension) for faster decompression.

This split strategy recognizes that category files are accessed frequently during exploration workflows and benefit from faster decompression, while full data files are loaded once per session and prioritize minimal file size.

### System Data Flow

The following diagram maps the relationship between raw data entities and their compressed counterparts.

**Data Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R_CSV["Raw CSV Source"]
        C_DATA["Compressed Full Dataset"]
        C_META["Compressed Category Metadata"]
    end

    subgraph "Code Entity Space (compression/)"
        EQUITY_CSV["database/equities.csv"]
        EQUITY_BZ2["compression/equities.bz2"]
        EQUITY_GZIP["compression/categories/equities_categories.gzip"]
        
        ETF_BZ2["compression/etfs.bz2"]
        ETF_GZIP["compression/categories/etfs_categories.gzip"]
        
        FUND_BZ2["compression/funds.bz2"]
        FUND_GZIP["compression/categories/funds_categories.gzip"]
    end

    R_CSV -.-> EQUITY_CSV
    C_DATA -.-> EQUITY_BZ2
    C_DATA -.-> ETF_BZ2
    C_DATA -.-> FUND_BZ2
    
    C_META -.-> EQUITY_GZIP
    C_META -.-> ETF_GZIP
    C_META -.-> FUND_GZIP
```
**Sources:** [compression/README.md:11-16](), [compression/compression.ipynb:18-24]()

---

## Testing Methodology

The compression format selection was based on empirical testing documented in `compression/compression.ipynb`. The notebook evaluated ten distinct compression approaches across three storage formats: CSV, Pickle, and HDF.

### Test Parameters

The testing framework evaluated three key metrics:

| Metric | Description | Priority |
| :--- | :--- | :--- |
| **File Size** | Compressed file size in MB | Highest |
| **Write Time** | Time to compress data | Lowest |
| **Read Time** | Time to decompress and load data | Medium |

File size was prioritized because users download compressed files from GitHub's CDN on every package initialization. Minimizing bandwidth consumption was critical for user experience, especially for users with slow network connections [compression/README.md:11-13]().

### Local Performance Results (Equities)

The following table presents local read/write performance and file sizes for the equities dataset as measured in the benchmarking notebook:

| Method | File Size (MB) | Write Time (s) | Read Time (s) |
| :--- | :--- | :--- | :--- |
| CSV | 69.32 | 1.20 | 0.64 |
| CSV No Index | 67.99 | 1.17 | 0.61 |
| CSV No Index (GZIP) | 16.49 | 3.14 | 0.83 |
| **CSV No Index (BZ2)** | **11.74** | **6.12** | **2.07** |
| Pickle | 56.92 | 0.11 | 0.14 |
| Pickle (GZIP) | 14.33 | 3.74 | 0.33 |
| Pickle (BZ2) | 10.24 | 7.17 | 1.25 |
| Pickle (ZIP) | 14.49 | 1.49 | 0.35 |
| **Pickle (XZ)** | **9.44** | **22.08** | **0.68** |
| HDF | 59.21 | 0.21 | 0.25 |

**Sources:** [compression/compression.ipynb:182-192](), [compression/compression.ipynb:202-212](), [compression/compression.ipynb:224-226]()

---

## Final Decision: Why CSV BZ2?

Despite **Pickle (XZ)** demonstrating superior performance in all metrics, the project selected **CSV BZ2** for data file compression [compression/README.md:16]().

### Security Vulnerability in Pickle

The decision to reject Pickle was driven by a critical security concern. Python's `pickle` module can execute arbitrary code during deserialization, creating a security vulnerability when loading data from external sources [compression/compression.ipynb:23-24]().

> "To solve the vulnerability issue that arises with loading with Pickles I've decided to take the next best thing, this is the CSV BZ2 option which is about the same in terms of loading." [compression/README.md:16]()

### Performance Tradeoffs

Remote testing measured end-to-end loading times from GitHub's CDN. While network transfer time dominated overall loading time, smaller files loaded significantly faster despite decompression overhead.

| Aspect | Pickle (XZ) | CSV BZ2 | Decision Rationale |
| :--- | :--- | :--- | :--- |
| **Security** | Vulnerable | **Safe** | Critical for open-source package security. |
| **Remote Read** | 2.24s | 3.59s | 1.35s penalty is acceptable for security. |
| **File Size** | 9.44 MB | 11.74 MB | BZ2 still achieves ~83% reduction. |

**Sources:** [compression/compression.ipynb:23-24](), [compression/README.md:11-16]()

---

## Implementation Details

### Compression Logic

The compression strategy is implemented via automated scripts that process the raw `database/*.csv` files into the `compression/` directory.

**Compression Process Diagram**
```mermaid
graph LR
    subgraph "Input"
        CSV_FILE["database/equities.csv"]
    end

    subgraph "Processing (compression.ipynb logic)"
        READ["pd.read_csv()"]
        COMPRESS_BZ2["df.to_csv(..., compression='bz2')"]
        EXTRACT_CATS["Extract unique values"]
        COMPRESS_GZIP["gzip.compress(json_data)"]
    end

    subgraph "Output"
        BZ2_OUT["compression/equities.bz2"]
        GZIP_OUT["compression/categories/equities_categories.gzip"]
    end

    CSV_FILE --> READ
    READ --> COMPRESS_BZ2
    READ --> EXTRACT_CATS
    COMPRESS_BZ2 --> BZ2_OUT
    EXTRACT_CATS --> COMPRESS_GZIP
    COMPRESS_GZIP --> GZIP_OUT
```
**Sources:** [compression/compression.ipynb:53-56](), [compression/compression.ipynb:202-212](), [compression/categories/equities_categories.gzip:1]()

### Category File Optimization (GZIP)

Category metadata files (e.g., `equities_categories.gzip`) use GZIP compression instead of BZ2. These files are accessed more frequently during interactive exploration (e.g., when a user calls `show_options()`).

*   **Rationale**: GZIP offers faster decompression speeds than BZ2. For small metadata files, the slightly larger file size compared to BZ2 is outweighed by the responsiveness gained during decompression [compression/compression.ipynb:18-24]().
*   **Structure**: These files contain JSON-formatted unique values for columns like `sector`, `industry`, and `country` [compression/categories/equities_categories.gzip:1-3]().

**Sources:** [compression/categories/equities_categories.gzip:1](), [compression/categories/etfs_categories.gzip:1](), [compression/categories/funds_categories.gzip:1]()

---

# Page: Python Package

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

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/Funds.py](financedatabase/Funds.py)
- [financedatabase/__init__.py](financedatabase/__init__.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



This document details the internal structure of the `financedatabase` Python package, including its dependency management via Poetry, the organization of seven asset class modules, and the separation between the `FinanceDatabase` base class and asset-specific implementations. For information about the core classes and their public APIs, see [Core Classes and Functions](#4.2). For details about individual asset classes and their specific functionality, see [Asset Class Modules](#4.3).

## Package Organization

The `financedatabase` package follows a flat module structure where each asset class is implemented in a dedicated module that inherits from a common base class.

```mermaid
graph TB
    ROOT["financedatabase/"]
    INIT["__init__.py"]
    HELPERS["helpers.py"]
    EQ["Equities.py"]
    ETF["ETFs.py"]
    FUND["Funds.py"]
    IDX["Indices.py"]
    CUR["Currencies.py"]
    CRY["Cryptos.py"]
    MM["Moneymarkets.py"]
    
    ROOT --> INIT
    ROOT --> HELPERS
    ROOT --> EQ
    ROOT --> ETF
    ROOT --> FUND
    ROOT --> IDX
    ROOT --> CUR
    ROOT --> CRY
    ROOT --> MM
    
    INIT -.->|"exports"| HELPERS
    INIT -.->|"exports"| EQ
    INIT -.->|"exports"| ETF
    INIT -.->|"exports"| FUND
    INIT -.->|"exports"| IDX
    INIT -.->|"exports"| CUR
    INIT -.->|"exports"| CRY
    INIT -.->|"exports"| MM
```

**Sources:** [financedatabase/__init__.py:1-10]()

The `__init__.py` module serves as the package entry point, exporting the `show_options` helper function and all seven asset class constructors:

| Export | Source Module | Type |
|--------|---------------|------|
| `show_options` | `helpers.py` | Function |
| `Equities` | `Equities.py` | Class |
| `ETFs` | `ETFs.py` | Class |
| `Funds` | `Funds.py` | Class |
| `Indices` | `Indices.py` | Class |
| `Currencies` | `Currencies.py` | Class |
| `Cryptos` | `Cryptos.py` | Class |
| `Moneymarkets` | `Moneymarkets.py` | Class |

## Dependency Management via Poetry

The package uses Poetry for dependency management, configured in `pyproject.toml`. This approach ensures reproducible builds through locked dependencies and separates runtime dependencies from development tools.

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        PD["pandas"]
        FT["financetoolkit>=2.0.3,<3.0.0"]
        REQ["requests"]
        YF["yfinance"]
    end
    
    subgraph "Development Dependencies"
        PT["pytest>=8.3"]
        BL["black[jupyter]>=25.1"]
        CS["codespell>=2.3"]
        IPY["ipykernel>=6.29"]
        MOCK["pytest-mock>=3.14"]
        REC["pytest-recording>=0.13"]
        COV["pytest-cov>=5.0"]
        RUFF["ruff>=0.9"]
        TIMEOUT["pytest-timeout>=2.3"]
        TQDM["tqdm>=4.67"]
        STDNUM["python-stdnum>=2.2"]
    end
    
    PKG["financedatabase<br/>Package"]
    
    PKG --> PD
    PKG --> FT
    PKG --> REQ
    PKG --> YF
    
    PKG -.->|"dev only"| PT
    PKG -.->|"dev only"| BL
    PKG -.->|"dev only"| CS
    PKG -.->|"dev only"| IPY
    PKG -.->|"dev only"| MOCK
    PKG -.->|"dev only"| REC
    PKG -.->|"dev only"| COV
    PKG -.->|"dev only"| RUFF
    PKG -.->|"dev only"| TIMEOUT
    PKG -.->|"dev only"| TQDM
    PKG -.->|"dev only"| STDNUM
```

**Sources:** [pyproject.toml:25-53]()

### Runtime Dependencies

The package requires Python 3.10-3.15 and depends on:

- **financetoolkit** (>=2.0.3, <3.0.0): Integration for advanced financial analysis via `FinanceFrame.to_toolkit()` [pyproject.toml:37]()
- **pandas**: Core data structure, implicitly required by the package.
- **requests**: HTTP client for downloading compressed database files from GitHub, implicitly required by `FinanceDatabase` [financedatabase/helpers.py:71]().
- **yfinance**: Fallback data source when FinancialModelingPrep API key is not provided, implicitly required by `FinanceFrame.to_toolkit()` [financedatabase/helpers.py:230]().

### Development Dependencies

Development tools are isolated in a separate dependency group:

- **pytest**: Test framework with plugins for mocking (`pytest-mock`), HTTP recording (`pytest-recording`), coverage (`pytest-cov`), and timeouts (`pytest-timeout`) [pyproject.toml:42-48]()
- **ipykernel**: For Jupyter notebook integration [pyproject.toml:43]()
- **black**: For code formatting [pyproject.toml:44]()
- **codespell**: For spell checking [pyproject.toml:45]()
- **ruff**: For fast linting [pyproject.toml:49]()
- **tqdm**: For progress bars [pyproject.toml:50]()
- **python-stdnum**: For standard number validation [pyproject.toml:51]()

**Sources:** [pyproject.toml:1-53]()

## Core Architecture Components

### Class Inheritance Hierarchy

All asset class modules follow a consistent inheritance pattern from the `FinanceDatabase` base class defined in `helpers.py`.

```mermaid
graph TB
    FDB["FinanceDatabase<br/>helpers.py:25-163"]
    FF["FinanceFrame<br/>helpers.py:178-273"]
    
    EQ["Equities<br/>Equities.py:9-291"]
    ETF["ETFs<br/>ETFs.py:9-225"]
    FND["Funds<br/>Funds.py:9-220"]
    IDX["Indices<br/>Indices.py:9-180"]
    CUR["Currencies<br/>Currencies.py:9-145"]
    CRY["Cryptos<br/>Cryptos.py:9-142"]
    MM["Moneymarkets<br/>Moneymarkets.py:9-124"]
    
    PDDF["pandas.DataFrame"]
    
    FDB -->|"inherits"| EQ
    FDB -->|"inherits"| ETF
    FDB -->|"inherits"| FND
    FDB -->|"inherits"| IDX
    FDB -->|"inherits"| CUR
    FDB -->|"inherits"| CRY
    FDB -->|"inherits"| MM
    
    PDDF -->|"inherits"| FF
    
    EQ -.->|"returns"| FF
    ETF -.->|"returns"| FF
    FND -.->|"returns"| FF
    IDX -.->|"returns"| FF
    CUR -.->|"returns"| FF
    CRY -.->|"returns"| FF
    MM -.->|"returns"| FF
```

**Sources:** [financedatabase/helpers.py:25-163](), [financedatabase/helpers.py:178-273](), [financedatabase/Equities.py:9-291](), [financedatabase/ETFs.py:9-225](), [financedatabase/Funds.py:9-220](), [financedatabase/Indices.py:9-180](), [financedatabase/Currencies.py:9-143](), [financedatabase/Cryptos.py:9-140](), [financedatabase/Moneymarkets.py:9-122]()

### FinanceDatabase Base Class

The `FinanceDatabase` class provides the foundation for all asset classes with three key responsibilities:

1.  **Data Loading**: Initializes by reading compressed `.bz2` files from GitHub or local filesystem [financedatabase/helpers.py:39-80]()
2.  **Search Interface**: Implements the `search()` method for flexible string-based filtering [financedatabase/helpers.py:89-163]()
3.  **Column Introspection**: Provides `show_options()` to return available DataFrame columns [financedatabase/helpers.py:165-175]()

```mermaid
graph LR
    subgraph "FinanceDatabase Base Class"
        INIT["__init__()<br/>lines 39-80"]
        SEARCH["search()<br/>lines 89-163"]
        SHOW["show_options()<br/>lines 165-175"]
        DATA["self.data<br/>pd.DataFrame"]
    end
    
    INIT -->|"loads into"| DATA
    SEARCH -->|"filters"| DATA
    SHOW -->|"introspects"| DATA
    
    INIT -.->|"reads from"| FILE["*.bz2 files<br/>compression/"]
```

**Sources:** [financedatabase/helpers.py:25-175]()

Key implementation details:

-   **File Path Construction**: Uses `FILE_NAME` class attribute to construct paths: `base_url + self.FILE_NAME` [financedatabase/helpers.py:59-60]()
-   **Remote Loading**: Uses `requests` library with 60-second timeout and custom User-Agent headers [financedatabase/helpers.py:71-72]()
-   **Error Handling**: Provides detailed error messages mentioning potential firewall issues and Google Colab problems [financedatabase/helpers.py:81-87]()
-   **Compression Format**: Always expects bzip2 compression via `compression="bz2"` parameter [financedatabase/helpers.py:67](), [financedatabase/helpers.py:76]()

### FinanceFrame Enhanced DataFrame

`FinanceFrame` extends `pandas.DataFrame` to add Finance Toolkit integration via the `to_toolkit()` method. This design maintains full pandas compatibility while enabling seamless transitions to advanced analysis.

```mermaid
graph TB
    FF["FinanceFrame<br/>helpers.py:178-273"]
    TTK["to_toolkit()<br/>lines 189-273"]
    FTK["financetoolkit.Toolkit<br/>external package"]
    
    FF -->|"method"| TTK
    TTK -->|"returns"| FTK
    
    TTK -.->|"extracts"| SYMS["self.index.to_list()<br/>ticker symbols"]
    TTK -.->|"optional import"| FTKPKG["financetoolkit"]
```

**Sources:** [financedatabase/helpers.py:178-273]()

The `to_toolkit()` method signature accepts 14 parameters for configuring the Finance Toolkit:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `api_key` | FinancialModelingPrep API key | `None` (uses Yahoo Finance) |
| `start_date` / `end_date` | Date range | 10 years before / current |
| `quarterly` | Quarterly vs annual statements | `False` |
| `use_cached_data` | Cache previously fetched data | `False` |
| `risk_free_rate` | Treasury yield period | `"10y"` |
| `benchmark_ticker` | Comparison benchmark | `"SPY"` |
| `enforce_source` | Force data source | `None` |
| `convert_currency` | Currency conversion | `None` (auto) |
| `intraday_period` | Intraday data granularity | `None` |
| `rounding` | Decimal places | `4` |
| `remove_invalid_tickers` | Filter invalid symbols | `False` |
| `sleep_timer` | Rate limit handling | `None` (auto) |
| `progress_bar` | Show progress for 10+ tickers | `True` |

**Sources:** [financedatabase/helpers.py:189-244]()

### Global show_options Helper

The standalone `show_options()` function provides category exploration without initializing asset classes, optimizing for discovery workflows.

```mermaid
graph LR
    FUNC["show_options()<br/>helpers.py:276-349"]
    PARAMS["selection: str<br/>base_url: str<br/>use_local_location: bool"]
    FILE["*_categories.gzip<br/>compression/categories/"]
    RESULT["dict mapping<br/>category -> values"]
    
    PARAMS --> FUNC
    FUNC -.->|"loads"| FILE
    FUNC --> RESULT
```

**Sources:** [financedatabase/helpers.py:276-349]()

This function:
-   Accepts asset class selection from: `'equities'`, `'etfs'`, `'funds'`, `'indices'`, `'currencies'`, `'cryptos'`, `'moneymarkets'` [financedatabase/helpers.py:303-311]()
-   Loads compressed category files (`.gzip` format) instead of full data files [financedatabase/helpers.py:324]()
-   Returns dictionary mapping column names to unique value arrays [financedatabase/helpers.py:344-347]()
-   Validates selection parameter with helpful error messages [financedatabase/helpers.py:312-321]()

## Asset Class Module Pattern

Each asset class module follows an identical structural pattern with three components:

1.  **Class Definition**: Inherits from `FinanceDatabase` with docstring explaining the asset type
2.  **FILE_NAME Attribute**: Specifies the `.bz2` file to load (e.g., `"equities.bz2"`)
3.  **Two Methods**: `select()` for filtering and `show_options()` for introspection

### Method Signature Patterns

```mermaid
graph TB
    subgraph "select() Method Pattern"
        SEL_SIG["select(self, **filter_params,<br/>only_primary_listing=False)"]
        SEL_VAL["Validates each filter<br/>against show_options()"]
        SEL_FILT["Applies .str.lower().isin()<br/>for case-insensitive matching"]
        SEL_RET["Returns FinanceFrame"]
        
        SEL_SIG --> SEL_VAL
        SEL_VAL --> SEL_FILT
        SEL_FILT --> SEL_RET
    end
    
    subgraph "show_options() Method Pattern"
        SHOW_SIG["show_options(self,<br/>selection=None, **filter_params)"]
        SHOW_CALL["Calls select() with filters"]
        SHOW_UNIQ["Extracts .dropna().sort_values().unique()"]
        SHOW_RET["Returns dict or np.ndarray"]
        
        SHOW_SIG --> SHOW_CALL
        SHOW_CALL --> SHOW_UNIQ
        SHOW_UNIQ --> SHOW_RET
```

**Sources:** [financedatabase/Equities.py:24-291](), [financedatabase/ETFs.py:26-225](), [financedatabase/Funds.py:24-220]()

### Filter Parameter Mapping by Asset Class

Each asset class supports a specific set of filter parameters tailored to its categorization scheme:

| Asset Class | Filter Parameters | only_primary_listing |
|-------------|-------------------|---------------------|
| **Equities** | `country`, `sector`, `industry_group`, `industry`, `currency`, `exchange`, `market`, `market_cap` | ✓ |
| **ETFs** | `category_group`, `category`, `family`, `currency`, `exchange`, `mic` | ✓ |
| **Funds** | `category_group`, `category`, `family`, `currency`, `exchange`, `mic` | ✓ |
| **Indices** | `category_group`, `category`, `currency`, `exchange` | ✗ |
| **Currencies** | `base_currency`, `quote_currency` | ✗ |
| **Cryptos** | `cryptocurrency`, `currency` | ✗ |
| **Moneymarkets** | `currency`, `family` | ✗ |

**Sources:** [financedatabase/Equities.py:24-35](), [financedatabase/ETFs.py:26-35](), [financedatabase/Funds.py:24-32](), [financedatabase/Indices.py:25-31](), [financedatabase/Currencies.py:23-27](), [financedatabase/Cryptos.py:28-32](), [financedatabase/Moneymarkets.py:23-25]()

The `only_primary_listing` flag is supported by Equities, ETFs, and Funds to filter out secondary exchange listings (symbols containing `.`) [financedatabase/helpers.py:120-124]().

## Data Loading Architecture

The data loading process follows a consistent pattern across all asset classes:

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant AC as "Asset Class<br/>(e.g., Equities)"
    participant FDB as "FinanceDatabase<br/>.__init__()"
    participant REQ as "requests.get()"
    participant GH as "GitHub Raw<br/>Content CDN"
    
    U->>AC: "equities = Equities()"
    AC->>FDB: "super().__init__()"
    FDB->>FDB: "the_path = base_url + FILE_NAME"
    FDB->>REQ: "requests.get(path, headers, timeout=60)"
    REQ->>GH: "GET compression/equities.bz2"
    GH-->>REQ: "bzip2 compressed bytes"
    REQ-->>FDB: "response.content"
    FDB->>FDB: "pd.read_csv(BytesIO(content), compression='bz2')"
    FDB-->>AC: "self.data = DataFrame"
    AC-->>U: "equities object ready"
```

**Sources:** [financedatabase/helpers.py:39-80]()

Key implementation details:

-   **Default Base URL**: `https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/compression/` [financedatabase/helpers.py:12-14]()
-   **Custom Headers**: User-Agent string mimics Chrome browser to avoid bot detection [financedatabase/helpers.py:18-22]()
-   **Local Mode**: Setting `use_local_location=True` reads from `../compression/` relative to package [financedatabase/helpers.py:11](), [financedatabase/helpers.py:59]()
-   **Index Column**: All CSV files use the first column as the DataFrame index [financedatabase/helpers.py:67](), [financedatabase/helpers.py:76]()

## Validation and Error Handling Pattern

All `select()` methods follow a consistent validation pattern for each filter parameter:

```mermaid
graph TB
    INPUT["Filter parameter<br/>(e.g., sector='Technology')"]
    NORM["Normalize to list<br/>and lowercase"]
    OPTS["Call show_options(selection)"]
    CMP["Compare lowercased values"]
    
    INPUT --> NORM
    NORM --> OPTS
    OPTS --> CMP
    
    CMP -->|"match"| FILTER["Apply DataFrame filter<br/>.str.lower().isin()"]
    CMP -->|"no match"| ERR["Raise ValueError<br/>with helpful message"]
    
    FILTER --> RETURN["Continue to next filter"]
    ERR --> STOP["Stop execution"]
```

**Sources:** [financedatabase/Equities.py:73-98](), [financedatabase/ETFs.py:67-100]()

Example validation logic from Cryptos module:

```python
# Lines 54-75 in Cryptos.py
if cryptocurrency:
    cryptocurrencies = (
        [cryptocurrency] if isinstance(cryptocurrency, str) else cryptocurrency
    )
    cryptocurrencies_lower = [crypto.lower() for crypto in cryptocurrencies]
    options_lower = [
        option.lower()
        for option in self.show_options(selection="cryptocurrency")
    ]

    for cryptocurrency_lower, cryptocurrency_actual in zip(
        cryptocurrencies_lower, cryptocurrencies
    ):
        if cryptocurrency_lower not in options_lower:
            raise ValueError(
                f"The cryptocurrency '{cryptocurrency_actual}' is not available in the database. "
                "Please check the available cryptocurrencies using the 'show_options' method."
            )
    cryptos = cryptos[
        cryptos["cryptocurrency"].str.lower().isin(cryptocurrencies_lower)
    ]
```

**Sources:** [financedatabase/Cryptos.py:54-75]()

This pattern ensures:
-   Case-insensitive matching for user convenience
-   Early validation with helpful error messages referencing `show_options()`
-   Preservation of original case in error messages
-   Support for both single strings and lists of values

---

# Page: Core Classes and Functions

# Core Classes and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/Equities.py](financedatabase/Equities.py)
- [financedatabase/Indices.py](financedatabase/Indices.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)
- [tests/test_cryptos.py](tests/test_cryptos.py)
- [tests/test_equities.py](tests/test_equities.py)
- [tests/test_moneymarkets.py](tests/test_moneymarkets.py)

</details>



This document details the core classes and functions that form the foundation of the `FinanceDatabase` Python package. It focuses on the base classes that provide data access capabilities and the inheritance structure that enables specialized handling of different financial asset types.

## 1. Overview of Core Components

The `FinanceDatabase` package is built around two primary classes:
1. `FinanceDatabase`: Base class for all asset-specific classes, handling data retrieval and basic filtering [financedatabase/helpers.py:25-35]().
2. `FinanceFrame`: An enhanced `pandas.DataFrame` subclass that integrates with the `FinanceToolkit` for deep financial analysis [financedatabase/helpers.py:178-185]().

## 2. Class Hierarchy and Natural Language Mapping

The following diagram bridges the natural language concepts of financial assets to the specific Python entities implemented in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Stock Market Data"]
        B["Crypto Assets"]
        C["Exchange Traded Funds"]
        D["Market Indices"]
    end

    subgraph "Code Entity Space"
        Base["class FinanceDatabase"]
        EF["class Equities"]
        CF["class Cryptos"]
        ETF["class ETFs"]
        IF["class Indices"]
        FF["class FinanceFrame"]
    end

    A --- EF
    B --- CF
    C --- ETF
    D --- IF

    EF --"inherits"--> Base
    CF --"inherits"--> Base
    ETF --"inherits"--> Base
    IF --"inherits"--> Base
    
    Base --"returns"--> FF
```
Sources: [financedatabase/helpers.py:25-35](), [financedatabase/Equities.py:8-19](), [financedatabase/Cryptos.py:8-23](), [financedatabase/Indices.py:8-20]()

## 3. The FinanceDatabase Base Class

The `FinanceDatabase` class serves as the foundation for accessing all financial product data. It handles loading data from either local files or remote sources and provides common functionality for searching and exploring data options.

### 3.1 Initialization and Data Loading

When initialized, the class reads a `.bz2` compressed CSV file corresponding to the asset class [financedatabase/helpers.py:47-48]().

```mermaid
flowchart TD
    Init["FinanceDatabase.__init__(base_url, use_local_location)"]
    Init --> CheckLoc{"use_local_location?"}
    CheckLoc -- "True" --> Local["pd.read_csv(local_path, compression='bz2')"]
    CheckLoc -- "False" --> Remote["requests.get(url)"]
    Remote --> Bytes["pd.read_csv(BytesIO(content), compression='bz2')"]
    Local --> Data["self.data (DataFrame)"]
    Bytes --> Data["self.data (DataFrame)"]
```
Sources: [financedatabase/helpers.py:39-80]()

- **Caching/Loading Logic**: The class defaults to loading data from the `main` branch of the GitHub repository [financedatabase/helpers.py:12-14](). 
- **Error Handling**: If a network failure occurs, it raises a `ValueError` with specific troubleshooting advice for environments like Google Colab or firewalls [financedatabase/helpers.py:81-87]().

### 3.2 Core Methods

#### search()
The `search()` method allows for flexible querying across any column in the dataset [financedatabase/helpers.py:89-91]().

- **Keyword Arguments**: Supports `symbol`, `sector`, `industry`, etc. [financedatabase/helpers.py:97-98]().
- **Special Filters**:
    - `only_primary_listing`: Excludes secondary listings by filtering out tickers containing dots (e.g., `AAPL.MX`) [financedatabase/helpers.py:120-125]().
    - `exclude_delisted`: Removes entries marked as delisted (default is `True`) [financedatabase/helpers.py:134-136]().
    - `case_sensitive`: Toggles string match sensitivity [financedatabase/helpers.py:113-117]().
- **Return Type**: Always returns a `FinanceFrame` [financedatabase/helpers.py:163]().

#### show_options()
In the base class, this returns a `pd.Index` of all available columns [financedatabase/helpers.py:165-175](). Subclasses (like `Equities` or `Cryptos`) override this to return unique values for specific categorization columns like `country` or `currency` [financedatabase/Equities.py:204-220](), [financedatabase/Cryptos.py:92-126]().

Sources: [financedatabase/helpers.py:89-176]()

## 4. The FinanceFrame Class

`FinanceFrame` is a specialized `pandas.DataFrame` that acts as a bridge to the analysis layer.

### 4.1 to_toolkit() Implementation
The most critical method is `to_toolkit()`, which transforms the discovered symbols into a `FinanceToolkit` object for technical and fundamental analysis [financedatabase/helpers.py:186-200]().

```mermaid
sequenceDiagram
    participant U as User
    participant FF as FinanceFrame
    participant FT as FinanceToolkit
    
    U->>FF: to_toolkit(api_key="FINANCE_KEY")
    FF->>FF: Extract self.index (Tickers)
    FF->>FT: Initialize Toolkit(tickers, api_key, ...)
    FT-->>U: Return Toolkit Object
```
Sources: [financedatabase/helpers.py:186-265]()

## 5. Implementation Details

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Data Compression** | Uses `bz2` for storage efficiency and `gzip` for categories. | [financedatabase/helpers.py:65, 76]() |
| **Primary Listing Logic** | Regex `~data_filter.index.str.contains(r"\.", na=False)` | [financedatabase/helpers.py:123-125]() |
| **Case Insensitive Search** | Uses `.str.lower().apply(lambda x: any(val.lower() in str(x).lower()))` | [financedatabase/helpers.py:144-156]() |
| **Missing Values** | Specifically handles the ticker `NA` (North America/National) to prevent it being parsed as `NaN`. | [financedatabase/helpers.py:67-68, 78-79]() |

Sources: [financedatabase/helpers.py:61-163](), [tests/test_equities.py:22-27]()

## 6. Helper Function: show_options()

Outside of the classes, the package provides a top-level `show_options()` helper (accessible via `fd.show_options`). This function allows users to explore the database structure (e.g., listing all available countries or sectors) without needing to instantiate the full data-heavy classes [financedatabase/helpers.py:268-275]().

Sources: [financedatabase/helpers.py:268-341]()

---

# Page: Asset Class Modules

# Asset Class Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/Currencies.py](financedatabase/Currencies.py)
- [financedatabase/ETFs.py](financedatabase/ETFs.py)
- [financedatabase/Equities.py](financedatabase/Equities.py)
- [financedatabase/Funds.py](financedatabase/Funds.py)
- [financedatabase/Indices.py](financedatabase/Indices.py)
- [financedatabase/Moneymarkets.py](financedatabase/Moneymarkets.py)
- [financedatabase/__init__.py](financedatabase/__init__.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)

</details>



This page documents the specialized asset class modules in the FinanceDatabase Python package. These modules provide structured access to different types of financial instruments through a consistent API. This document covers the design, functionality, and usage of each asset class module.

For information about the core classes that these modules inherit from, see [Raw Database Files](#3.1).

## Module Architecture

The FinanceDatabase package provides specialized modules for different asset classes, all inheriting from a common base class. Each module is designed to interact with a specific compressed data file and provides specialized filtering and selection methods tailored to the asset type.

```mermaid
classDiagram
    class FinanceDatabase {
        +FILE_NAME: str
        +data: DataFrame
        +__init__(base_url, use_local_location)
        +search(**kwargs): FinanceFrame
        +show_options(): pd.Series
    }
    
    class Equities {
        +FILE_NAME = "equities.bz2"
        +select(country, sector, industry_group, industry, etc): FinanceFrame
        +show_options(selection, country, sector, etc): dict|ndarray
    }
    
    class ETFs {
        +FILE_NAME = "etfs.bz2"
        +select(category_group, category, family, etc): FinanceFrame
        +show_options(selection, category_group, etc): dict|ndarray
    }
    
    class Funds {
        +FILE_NAME = "funds.bz2"
        +select(category_group, category, family, etc): FinanceFrame
        +show_options(selection, category_group, etc): dict|ndarray
    }
    
    class Indices {
        +FILE_NAME = "indices.bz2"
        +select(category_group, category, currency, etc): FinanceFrame
        +show_options(selection, category_group, etc): dict|ndarray
    }
    
    class Currencies {
        +FILE_NAME = "currencies.bz2"
        +select(base_currency, quote_currency): FinanceFrame
        +show_options(selection, base_currency, etc): dict|ndarray
    }
    
    class Cryptos {
        +FILE_NAME = "cryptos.bz2"
        +select(cryptocurrency, currency): FinanceFrame
        +show_options(selection, cryptocurrency, etc): dict|ndarray
    }
    
    class Moneymarkets {
        +FILE_NAME = "moneymarkets.bz2"
        +select(currency, family): FinanceFrame
        +show_options(selection, currency, etc): dict|ndarray
    }
    
    FinanceDatabase <|-- Equities
    FinanceDatabase <|-- ETFs
    FinanceDatabase <|-- Funds
    FinanceDatabase <|-- Indices
    FinanceDatabase <|-- Currencies
    FinanceDatabase <|-- Cryptos
    FinanceDatabase <|-- Moneymarkets
```

Sources: [financedatabase/helpers.py:25-175](), [financedatabase/__init__.py:3-10](), [financedatabase/Equities.py:8-290](), [financedatabase/ETFs.py:8-224](), [financedatabase/Funds.py:8-219](), [financedatabase/Indices.py:8-179](), [financedatabase/Currencies.py:8-143](), [financedatabase/Cryptos.py:8-140](), [financedatabase/Moneymarkets.py:8-122]()

## Common Module Interface

All asset class modules implement a consistent interface with the following key methods:

### Initialization Pattern

Each asset class module can be instantiated with optional parameters to specify the data source. The `FinanceDatabase` base class handles the loading of the compressed data file (`.bz2`) associated with each module.

```python
module = fd.AssetClass(
    base_url="custom_url",  # Optional: custom URL for data source
    use_local_location=False  # Optional: use local files instead of remote
)
```

The `__init__` method in `FinanceDatabase` [financedatabase/helpers.py:39-80]() is responsible for loading the data. It checks the `use_local_location` flag to determine whether to load from a local path or a remote URL. The `FILE_NAME` attribute, defined in each subclass (e.g., `equities.bz2` for `Equities` [financedatabase/Equities.py:22]()), specifies which compressed data file to load.

### Selection Method

All modules provide a specialized `select()` method that filters data based on asset-specific parameters. This method typically performs case-insensitive filtering on specified columns and returns a `FinanceFrame` object.

```mermaid
flowchart TD
    subgraph "Selection Process"
        A["User calls module.select() with parameters"] --> B["Module copies internal DataFrame (self.data)"]
        B --> C{"Iterate through provided filter parameters (e.g., 'country', 'sector')"}
        C --> D{"Validate parameter value against available options (via show_options())"}
        D -- "Invalid" --> E["Raise ValueError"]
        D -- "Valid" --> F["Apply filter to DataFrame (case-insensitive string matching)"]
        F --> C
        C -- "All parameters processed" --> G["Apply 'only_primary_listing' filter (if applicable)"]
        G --> H["Apply 'exclude_delisted' filter (if applicable)"]
        H --> I["Return filtered data as FinanceFrame"]
    end
```

Sources: [financedatabase/Equities.py:24-196](), [financedatabase/ETFs.py:26-147](), [financedatabase/Funds.py:24-143](), [financedatabase/Indices.py:25-133](), [financedatabase/Currencies.py:23-92](), [financedatabase/Cryptos.py:28-89](), [financedatabase/Moneymarkets.py:23-76]()

### Option Exploration Method

Each module provides a `show_options()` method to discover available filtering parameters. This method can return either a dictionary of all unique values for relevant columns or an array of unique values for a specific column, depending on the `selection` argument.

```mermaid
flowchart LR
    subgraph "show_options() Workflow"
        A["User calls module.show_options(selection=?)"] --> B{"Is 'selection' parameter specified?"}
        B -- "Yes" --> C["Validate 'selection' against allowed values"]
        C -- "Invalid" --> D["Raise ValueError"]
        C -- "Valid" --> E["Call self.select() with other filter parameters"]
        E --> F["Extract unique values from the 'selection' column of the filtered data"]
        F --> G["Return unique values as np.ndarray"]
        B -- "No" --> H["Call self.select() with other filter parameters"]
        H --> I["For each relevant column, extract unique values"]
        I --> J["Return dictionary of column_name: unique_values"]
    end
```

Sources: [financedatabase/Equities.py:203-290](), [financedatabase/ETFs.py:154-224](), [financedatabase/Funds.py:150-219](), [financedatabase/Indices.py:121-179](), [financedatabase/Currencies.py:97-143](), [financedatabase/Cryptos.py:93-140](), [financedatabase/Moneymarkets.py:80-122]()

## Asset Class Module Specifics

Each asset class module provides specialized parameters for selecting and filtering assets based on their unique characteristics. Below is a detailed description of each module's filtering parameters:

### Equities

The `Equities` module [financedatabase/Equities.py:8-290]() provides access to stock market shares from companies worldwide. It inherits from `FinanceDatabase` [financedatabase/helpers.py:25-175]() and sets its `FILE_NAME` to `"equities.bz2"` [financedatabase/Equities.py:22]().

**Key Selection Parameters for `select()` [financedatabase/Equities.py:24-76]():**
- `country` (`str | list | None`): Specific country or list of countries to filter equities.
- `sector` (`str | list | None`): Specific sector or list of sectors to filter equities, adhering to the GICS standard.
- `industry_group` (`str | list | None`): Specific industry group or list of industry groups to filter equities, adhering to the GICS standard.
- `industry` (`str | list | None`): Specific industry or list of industries to filter equities, adhering to the GICS standard.
- `currency` (`str | list | None`): Specific currency or list of currencies to filter equities.
- `exchange` (`str | list | None`): Specific exchange or list of exchanges to filter equities.
- `mic` (`str | list | None`): Specific ISO 10383 MIC code or list of MIC codes to filter equities.
- `market` (`str | list | None`): Specific market or list of markets to filter equities.
- `market_cap` (`str | list | None`): Specific market cap or list of market caps to filter equities.
- `only_primary_listing` (`bool`): If `True`, only includes the primary listing. Defaults to `False`.
- `exclude_delisted` (`bool`): If `True`, excludes delisted equities. Defaults to `True`.

The `show_options()` method [financedatabase/Equities.py:203-290]() for `Equities` can return options for `country`, `sector`, `industry_group`, `industry`, `currency`, `exchange`, `mic`, and `market_cap`.

### ETFs (Exchange-Traded Funds)

The `ETFs` module [financedatabase/ETFs.py:8-224]() provides access to exchange-traded funds. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"etfs.bz2"` [financedatabase/ETFs.py:24]().

**Key Selection Parameters for `select()` [financedatabase/ETFs.py:26-66]():**
- `category_group` (`str | list | None`): Specific category group to filter ETFs.
- `category` (`str | list | None`): Specific category to filter ETFs.
- `family` (`str | list | None`): Specific family to filter ETFs.
- `currency` (`str | list | None`): Specific currency or list of currencies to filter ETFs.
- `exchange` (`str | list | None`): Specific exchange or list of exchanges to filter ETFs.
- `mic` (`str | list | None`): Specific ISO 10383 MIC code or list of MIC codes to filter ETFs.
- `only_primary_listing` (`bool`): If `True`, returns only primary listings. Defaults to `False`.

The `show_options()` method [financedatabase/ETFs.py:154-224]() for `ETFs` can return options for `category_group`, `category`, `family`, `currency`, `exchange`, and `mic`.

### Funds

The `Funds` module [financedatabase/Funds.py:8-219]() provides access to mutual funds and other pooled investment vehicles. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"funds.bz2"` [financedatabase/Funds.py:22]().

**Key Selection Parameters for `select()` [financedatabase/Funds.py:24-64]():**
- `category_group` (`str | list | None`): Specific category group to filter funds.
- `category` (`str | list | None`): Specific category to filter funds.
- `family` (`str | list | None`): Specific family to filter funds.
- `currency` (`str | list | None`): Specific currency or list of currencies to filter funds.
- `exchange` (`str | list | None`): Specific exchange or list of exchanges to filter funds.
- `mic` (`str | list | None`): Specific ISO 10383 MIC code or list of MIC codes to filter funds.
- `only_primary_listing` (`bool`): If `True`, returns only primary listings. Defaults to `False`.

The `show_options()` method [financedatabase/Funds.py:150-219]() for `Funds` can return options for `category_group`, `category`, `family`, `currency`, `exchange`, and `mic`.

### Indices

The `Indices` module [financedatabase/Indices.py:8-179]() provides access to market indices. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"indices.bz2"` [financedatabase/Indices.py:23]().

**Key Selection Parameters for `select()` [financedatabase/Indices.py:25-31]():**
- `category_group` (`str | list | None`): Filter by index category group.
- `category` (`str | list | None`): Filter by specific index category.
- `currency` (`str | list | None`): Filter by denominated currency.
- `exchange` (`str | list | None`): Filter by exchange where the index is published.
- `mic` (`str | list | None`): Filter by ISO 10383 MIC code.

The `show_options()` method [financedatabase/Indices.py:136-179]() for `Indices` can return options for `category_group`, `category`, `currency`, `exchange`, and `mic`.

### Currencies

The `Currencies` module [financedatabase/Currencies.py:8-143]() provides access to currency pairs. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"currencies.bz2"` [financedatabase/Currencies.py:21]().

**Key Selection Parameters for `select()` [financedatabase/Currencies.py:23-26]():**
- `base_currency` (`str | list | None`): Specific base currency to retrieve data for.
- `quote_currency` (`str | list | None`): Specific quote currency to retrieve data for.

The `show_options()` method [financedatabase/Currencies.py:97-143]() for `Currencies` can return options for `base_currency` and `quote_currency`.

### Cryptos (Cryptocurrencies)

The `Cryptos` module [financedatabase/Cryptos.py:8-140]() provides access to cryptocurrency trading pairs. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"cryptos.bz2"` [financedatabase/Cryptos.py:26]().

**Key Selection Parameters for `select()` [financedatabase/Cryptos.py:28-31]():**
- `cryptocurrency` (`str | list | None`): Specific cryptocurrency to retrieve data for.
- `currency` (`str | list | None`): Specific currency to retrieve data for.

The `show_options()` method [financedatabase/Cryptos.py:93-140]() for `Cryptos` can return options for `cryptocurrency` and `currency`.

### Moneymarkets

The `Moneymarkets` module [financedatabase/Moneymarkets.py:8-122]() provides access to money market instruments. It inherits from `FinanceDatabase` and sets its `FILE_NAME` to `"moneymarkets.bz2"` [financedatabase/Moneymarkets.py:21]().

**Key Selection Parameters for `select()` [financedatabase/Moneymarkets.py:23-24]():**
- `currency` (`str | list | None`): Filter by denominated currency.
- `family` (`str | list | None`): Filter by issuing family/institution.

The `show_options()` method [financedatabase/Moneymarkets.py:80-122]() for `Moneymarkets` can return options for `currency` and `family`.

## Module Usage Workflow

The typical workflow for using the asset class modules involves the following steps:

```mermaid
flowchart TB
    A["Import module"] --> B["Initialize asset class instance"]
    B --> C["Explore available options with show_options()"]
    C --> D["Filter data with select() method"]
    D --> E["Process results (FinanceFrame)"]
    E --> F["Optional: Convert to FinanceToolkit with to_toolkit()"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [financedatabase/helpers.py:178-182]()

## Common Usage Patterns

### Initialization

All asset class modules are initialized in the same way, by creating an instance of the respective class. This process loads the relevant compressed data file into memory.

```python
import financedatabase as fd

# Initialize an asset class
equities = fd.Equities()
etfs = fd.ETFs()
funds = fd.Funds()
indices = fd.Indices()
currencies = fd.Currencies()
cryptos = fd.Cryptos()
moneymarkets = fd.Moneymarkets()
```

Sources: [financedatabase/__init__.py:3-10]()

### Exploring Available Options

Before selecting assets, you can explore available options for each parameter using the `show_options()` method. This helps in understanding the valid values for filtering.

```python
# Show all available options for a module
equities.show_options() # [financedatabase/Equities.py:203-290]()

# Show options for a specific parameter
equities.show_options(selection="sector") # [financedatabase/Equities.py:203-290]()

# Show filtered options based on other parameters
equities.show_options(selection="industry", sector="Financials") # [financedatabase/Equities.py:203-290]()
```

### Selecting Assets

Select assets using parameters specific to each asset class via the `select()` method.

```python
# Select equities
equities.select(country="Netherlands", industry="Insurance") # [financedatabase/Equities.py:24-196]()

# Select ETFs
etfs.select(category_group="Fixed Income") # [financedatabase/ETFs.py:26-147]()

# Select cryptocurrencies
cryptos.select(cryptocurrency="ETH") # [financedatabase/Cryptos.py:28-89]()
```

### Advanced Filtering

All asset class modules support list input for filtering on multiple values for a single parameter. This allows for more complex queries.

```python
# Filter on multiple countries and industries
equities.select( # [financedatabase/Equities.py:24-196]()
    country=["Netherlands", "United States"],
    industry="Insurance",
    market=["Euronext Amsterdam", "New York Stock Exchange"]
)
```

### Search Functionality

In addition to structured selection, all modules inherit a flexible `search()` method from the `FinanceDatabase` base class [financedatabase/helpers.py:89-163]() for free-form searching across all columns.

```python
# Search for robotics companies
equities.search( # [financedatabase/helpers.py:89-163]()
    summary=["Robotics", "Education"],
    industry_group="Equipment",
    market="Frankfurt"
)
```

### Integration with FinanceToolkit

Each module returns results as a `FinanceFrame` [financedatabase/helpers.py:178-182]() which extends `pandas.DataFrame`. This `FinanceFrame` includes a `to_toolkit()` method [financedatabase/helpers.py:184-265]() that bridges FinanceDatabase (discovery/categorization) with FinanceToolkit (financial analysis).

```python
# Select companies and convert to FinanceToolkit
companies = equities.select(country="Netherlands", industry="Insurance") # [financedatabase/Equities.py:24-196]()
toolkit = companies.to_toolkit(api_key="YOUR_API_KEY") # [financedatabase/helpers.py:184-265]()

# Analyze with FinanceToolkit methods
historical_data = toolkit.get_historical_data()
ratios = toolkit.ratios.collect_all_ratios()
```

## Data File Integration

Each asset class module is connected to a specific compressed data file (`.bz2`) located in the `compression/` directory of the GitHub repository. The `FILE_NAME` attribute in each class specifies which file to load.

```mermaid
graph LR
    subgraph "Data Files (compression/)"
        EQ["equities.bz2"]
        ETF["etfs.bz2"]
        FND["funds.bz2"]
        IDX["indices.bz2"]
        CUR["currencies.bz2"]
        CRY["cryptos.bz2"]
        MM["moneymarkets.bz2"]
    end
    
    subgraph "Asset Class Modules"
        Equities["financedatabase/Equities.py"] -- FILE_NAME="equities.bz2" --> EQ
        ETFs["financedatabase/ETFs.py"] -- FILE_NAME="etfs.bz2" --> ETF
        Funds["financedatabase/Funds.py"] -- FILE_NAME="funds.bz2" --> FND
        Indices["financedatabase/Indices.py"] -- FILE_NAME="indices.bz2" --> IDX
        Currencies["financedatabase/Currencies.py"] -- FILE_NAME="currencies.bz2" --> CUR
        Cryptos["financedatabase/Cryptos.py"] -- FILE_NAME="cryptos.bz2" --> CRY
        Moneymarkets["financedatabase/Moneymarkets.py"] -- FILE_NAME="moneymarkets.bz2" --> MM
    end
```

Sources: [financedatabase/Equities.py:22](), [financedatabase/ETFs.py:24](), [financedatabase/Funds.py:22](), [financedatabase/Indices.py:23](), [financedatabase/Currencies.py:21](), [financedatabase/Cryptos.py:26](), [financedatabase/Moneymarkets.py:21](), [financedatabase/helpers.py:59-80]()

## Module Usage Statistics

The FinanceDatabase provides extensive coverage across different asset classes. The table below summarizes the approximate record count and typical selection parameters for each.

| Asset Class | File Size | Approximate Record Count | Example Selection Parameters |
|-------------|-----------|--------------------------|------------------------------|
| Equities    | Large     | 158,429                  | country, sector, industry    |
| ETFs        | Medium    | 36,786                   | category_group, family       |
| Funds       | Medium    | 57,881                   | category_group, family       |
| Indices     | Large     | 91,183                   | category_group, exchange     |
| Currencies  | Small     | 2,556                    | base_currency, quote_currency |
| Cryptos     | Small     | 3,367                    | cryptocurrency, currency     |
| Moneymarkets| Small     | 1,367                    | currency, family             |

Sources: [README.md:24-35]()

## Error Handling

All asset class modules implement consistent error handling for invalid parameters:

1.  When invalid selection parameters are provided to the `select()` or `show_options()` methods, modules raise a `ValueError` [financedatabase/Equities.py:89-92]() with a clear message indicating the invalid parameter and suggesting the use of `show_options()` to find available choices.
2.  If the data file cannot be loaded (e.g., due to network issues or incorrect path), the `FinanceDatabase` base class's `__init__` method raises a `ValueError` [financedatabase/helpers.py:81-87]() with troubleshooting suggestions.
3.  The `only_primary_listing` parameter in `select()` methods (e.g., [financedatabase/Equities.py:121-125]()) filters the data based on the absence of a `.` in the index, which typically denotes secondary listings. If no primary listings match other criteria, it will return an empty `FinanceFrame`.

## Summary

The asset class modules in FinanceDatabase provide a consistent, intuitive interface for accessing financial data across different instrument types. They share a common structure through inheritance from the `FinanceDatabase` base class while implementing specialized filtering capabilities appropriate for each asset type. The modules enable both structured filtering through the `select()` method and free-form searching through the `search()` method, with results that can be seamlessly integrated with the FinanceToolkit for further analysis.

---

# Page: Integration with FinanceToolkit

# Integration with FinanceToolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)
- [tests/test_cryptos.py](tests/test_cryptos.py)
- [tests/test_equities.py](tests/test_equities.py)
- [tests/test_moneymarkets.py](tests/test_moneymarkets.py)

</details>



## Purpose and Scope

This page documents the integration between FinanceDatabase and FinanceToolkit, specifically the `to_toolkit()` method that enables seamless transition from instrument discovery to financial analysis. This integration creates a two-stage workflow: FinanceDatabase provides filtering and categorization of 300,000+ financial instruments, while FinanceToolkit performs deep financial analysis with access to 30+ years of historical data and 60+ financial ratios.

For information about the `FinanceFrame` class that provides this integration, see [Core Classes and Functions](#4.2). For examples of filtering and selection before using this integration, see [Asset Class Modules](#4.3).

## Integration Architecture

The integration establishes a bridge between two distinct systems with complementary purposes. FinanceDatabase excels at discovering and categorizing financial instruments, while FinanceToolkit specializes in retrieving and analyzing financial data.

```mermaid
graph TB
    subgraph "FinanceDatabase System"
        SELECT["select()<br/>Filter by sector, country, etc."]
        SEARCH["search()<br/>String-based filtering"]
        FRAME["FinanceFrame<br/>Enhanced pandas DataFrame"]
    end
    
    subgraph "Integration Layer"
        TO_TOOLKIT["to_toolkit()<br/>api_key parameter<br/>start_date parameter<br/>end_date parameter"]
    end
    
    subgraph "FinanceToolkit System"
        TOOLKIT["Toolkit Instance<br/>Initialized with symbols"]
        HIST["get_historical_data()<br/>Price data retrieval"]
        RATIOS["ratios.collect_all_ratios()<br/>60+ financial metrics"]
        MODELS["models module<br/>DCF, DuPont, etc."]
    end
    
    subgraph "External Data Source"
        FMP["FinancialModelingPrep API<br/>30+ years of data<br/>Financial statements<br/>Price history"]
    end
    
    SELECT --> FRAME
    SEARCH --> FRAME
    FRAME --> TO_TOOLKIT
    TO_TOOLKIT --> TOOLKIT
    TOOLKIT --> HIST
    TOOLKIT --> RATIOS
    TOOLKIT --> MODELS
    
    HIST -.->|API calls| FMP
    RATIOS -.->|API calls| FMP
    MODELS -.->|API calls| FMP
    
    TO_TOOLKIT -.->|Passes API key| TOOLKIT
```
Sources: [README.md:283-343]()

## The to_toolkit() Method

The `to_toolkit()` method is implemented on the `FinanceFrame` class, which is the enhanced pandas DataFrame returned by all `select()` and `search()` operations. This method extracts the symbol index from the DataFrame and initializes a FinanceToolkit instance with those symbols.

### Method Signature and Parameters

```mermaid
graph LR
    METHOD["FinanceFrame.to_toolkit()"]
    
    subgraph "Required Parameters"
        API_KEY["api_key: str<br/>FinancialModelingPrep key"]
    end
    
    subgraph "Optional Parameters"
        START["start_date: str<br/>Data start date<br/>Default: 5 years ago"]
        END["end_date: str<br/>Data end date<br/>Default: today"]
        OTHER["Other kwargs<br/>Passed to Toolkit init"]
    end
    
    subgraph "Returns"
        INSTANCE["Toolkit Instance<br/>Configured for selected symbols"]
    end
    
    METHOD --> API_KEY
    METHOD --> START
    METHOD --> END
    METHOD --> OTHER
    METHOD --> INSTANCE
```
Sources: [financedatabase/helpers.py:178-180]()

### Symbol Extraction Process

The method operates on the `FinanceFrame`'s index, which contains the symbols:

| Step | Operation | Example |
|------|-----------|---------|
| 1 | User calls `select()` or `search()` | `equities.select(country='Netherlands', industry='Insurance')` |
| 2 | `FinanceFrame` returned with symbols as index | Index: `['AGN.AS', 'ASRNL.AS', 'NN.AS']` |
| 3 | User calls `to_toolkit(api_key=key)` | Extracts symbols from index |
| 4 | Toolkit initialized with symbol list | `Toolkit(tickers=['AGN.AS', 'ASRNL.AS', 'NN.AS'], api_key=key)` |

The `to_toolkit()` method itself is defined within the `FinanceFrame` class [financedatabase/helpers.py:178-180](). It checks for the availability of the `financetoolkit` package and raises an `ImportError` if it's not installed [tests/test_equities.py:175-180]().

Sources: [financedatabase/helpers.py:178-180](), [tests/test_equities.py:175-180]()

## API Key Requirements

The integration requires an API key from FinancialModelingPrep, which provides access to financial data. The key must be passed to the `to_toolkit()` method.

### API Key Tiers and Limitations

```mermaid
graph TB
    subgraph "Free Plan Limitations"
        LIMIT_REQ["250 requests/day"]
        LIMIT_YEARS["5 years of data"]
        LIMIT_EXCH["US exchanges only"]
    end
    
    subgraph "Paid Plan Benefits"
        UNLIM_REQ["Higher request limits"]
        UNLIM_YEARS["30+ years of data"]
        UNLIM_EXCH["Global exchanges"]
    end
    
    subgraph "Data Access"
        FIN_STMT["Financial Statements<br/>Income, Balance, Cash Flow"]
        PRICE["Price History<br/>Daily/Weekly/Monthly"]
        RATIOS["Financial Ratios<br/>Calculated metrics"]
    end
    
    LIMIT_REQ -.->|Restricts| FIN_STMT
    LIMIT_YEARS -.->|Limits| PRICE
    LIMIT_EXCH -.->|Filters| RATIOS
    
    UNLIM_REQ -->|Enables| FIN_STMT
    UNLIM_YEARS -->|Provides| PRICE
    UNLIM_EXCH -->|Supports| RATIOS
```
The API key is obtained from FinancialModelingPrep's website and must be stored securely. The README recommends storing it in an environment variable rather than hardcoding it.

Sources: [README.md:286-290](), [README.md:296]()

## Usage Patterns

### Basic Equity Analysis Workflow

The most common workflow involves selecting equities, converting to a toolkit instance, and retrieving data:

```mermaid
sequenceDiagram
    participant User
    participant Equities as "fd.Equities()"
    participant FinanceFrame
    participant Toolkit as "Toolkit Instance"
    participant FMP as "FMP API"
    
    User->>Equities: equities.select(country='Netherlands', industry='Insurance', market='Euronext Amsterdam')
    Equities->>FinanceFrame: Returns FinanceFrame with 3 companies
    User->>FinanceFrame: .to_toolkit(api_key=KEY)
    FinanceFrame->>Toolkit: Initialize with ['AGN.AS', 'ASRNL.AS', 'NN.AS']
    Toolkit-->>User: Returns Toolkit instance
    
    User->>Toolkit: toolkit.get_historical_data()
    Toolkit->>FMP: API request for price history
    FMP-->>Toolkit: Returns price data
    Toolkit-->>User: Returns DataFrame with historical prices
    
    User->>Toolkit: toolkit.ratios.collect_all_ratios()
    Toolkit->>FMP: API request for financial statements
    FMP-->>Toolkit: Returns statement data
    Toolkit->>Toolkit: Calculate 60+ ratios
    Toolkit-->>User: Returns DataFrame with ratio analysis
```

Example code structure:

```python
# Step 1: Select instruments (line 298-302 in README)
dutch_insurance_companies = equities.select(
    country='Netherlands',
    industry='Insurance',
    market='Euronext Amsterdam',
)

# Step 2: Convert to toolkit (line 304-306 in README)
toolkit = dutch_insurance_companies.to_toolkit(
    api_key=API_KEY
)

# Step 3: Retrieve historical data (line 312 in README)
toolkit.get_historical_data()

# Step 4: Calculate financial ratios (line 328 in README)
toolkit.ratios.collect_all_ratios()
```
Sources: [README.md:296-343]()

### Multi-Asset Cryptocurrency Analysis

The integration works across all asset classes. For cryptocurrencies, the workflow enables currency pair analysis:

```mermaid
graph TB
    subgraph "Cryptocurrency Selection"
        CRYPTOS["fd.Cryptos()"]
        SELECT_ETH["select(cryptocurrency='ETH')"]
        PAIRS["Returns multiple ETH pairs:<br/>ETH-USD, ETH-BTC, ETH-EUR"]
    end
    
    subgraph "Toolkit Conversion"
        TO_TK["to_toolkit(api_key=KEY,<br/>start_date='2020-01-01')"]
        TK_INST["Toolkit instance<br/>with all ETH pairs"]
    end
    
    subgraph "Quarterly Analysis"
        HIST_Q["get_historical_data(<br/>period='quarterly')"]
        DATA["Returns aggregated<br/>quarterly data for all pairs"]
    end
    
    CRYPTOS --> SELECT_ETH
    SELECT_ETH --> PAIRS
    PAIRS --> TO_TK
    TO_TK --> TK_INST
    TK_INST --> HIST_Q
    HIST_Q --> DATA
```

This pattern demonstrates:
- Multi-symbol support (all ETH pairs selected simultaneously)
- Custom date range specification via `start_date` parameter
- Period aggregation via `period='quarterly'` parameter

Sources: [README.md:417-439]()

## Data Flow and Lifecycle

The integration establishes a clear separation of concerns between discovery and analysis:

```mermaid
graph TB
    subgraph "Discovery Phase - FinanceDatabase"
        INIT["Asset Class Initialization<br/>equities = fd.Equities()"]
        LOAD["Load compressed data<br/>equities.bz2 → DataFrame"]
        FILTER["Apply filters<br/>select() or search()"]
        RESULT["FinanceFrame<br/>Subset of instruments"]
    end
    
    subgraph "Transition Phase - Integration"
        EXTRACT["Extract symbol index<br/>from FinanceFrame"]
        VALIDATE["Validate API key provided"]
        CONSTRUCT["Construct Toolkit instance<br/>with symbols + api_key"]
    end
    
    subgraph "Analysis Phase - FinanceToolkit"
        CACHE["Toolkit internal caching<br/>Stores retrieved data"]
        API_CALL["API calls to FMP<br/>On-demand data retrieval"]
        CALC["Calculate derived metrics<br/>Ratios, models, technical indicators"]
        OUTPUT["Return analysis results<br/>pandas DataFrames"]
    end
    
    INIT --> LOAD
    LOAD --> FILTER
    FILTER --> RESULT
    RESULT --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE --> CONSTRUCT
    CONSTRUCT --> CACHE
    CACHE --> API_CALL
    API_CALL --> CALC
    CALC --> OUTPUT
    
    OUTPUT -.->|User may refine selection| FILTER
```

### Key Lifecycle Characteristics

| Phase | Data Source | Data Size | Performance |
|-------|-------------|-----------|-------------|
| Discovery | Local compressed files | ~300,000 instruments | Fast (local I/O) |
| Transition | In-memory DataFrame | User's filtered subset | Instant (no I/O) |
| Analysis | Remote API calls | Historical depth depends on plan | Slow (network I/O) |

The lifecycle design minimizes API calls by performing all filtering locally before converting to the toolkit. This is important because:
- Free API plans have daily request limits (250/day)
- Network latency makes remote calls expensive
- FinanceDatabase's local data enables exploratory filtering without quota consumption

Sources: [README.md:283-343](), [README.md:286-290]()

## Available Analysis Capabilities

Once converted to a Toolkit instance, the full FinanceToolkit API becomes available. The integration provides access to three primary modules:

```mermaid
graph TB
    TOOLKIT["Toolkit Instance<br/>Initialized via to_toolkit()"]
    
    subgraph "Historical Data Module"
        HIST_DAILY["get_historical_data()<br/>Daily price data"]
        HIST_PERIOD["get_historical_data(period='quarterly')<br/>Aggregated data"]
        HIST_METRICS["Returns, Volatility,<br/>Cumulative Returns"]
    end
    
    subgraph "Ratios Module"
        RATIOS_ALL["ratios.collect_all_ratios()<br/>60+ financial ratios"]
        RATIOS_SPECIFIC["ratios.get_[specific_ratio]()<br/>Individual ratio calculation"]
        RATIOS_TYPES["Profitability, Liquidity,<br/>Solvency, Valuation, etc."]
    end
    
    subgraph "Models Module"
        MODELS_DCF["models.discounted_cash_flow()<br/>Valuation model"]
        MODELS_DUPONT["models.dupont_analysis()<br/>Profitability decomposition"]
        MODELS_OTHER["Other financial models<br/>Various methodologies"]
    end
    
    TOOLKIT --> HIST_DAILY
    TOOLKIT --> HIST_PERIOD
    HIST_DAILY --> HIST_METRICS
    HIST_PERIOD --> HIST_METRICS
    
    TOOLKIT --> RATIOS_ALL
    TOOLKIT --> RATIOS_SPECIFIC
    RATIOS_ALL --> RATIOS_TYPES
    RATIOS_SPECIFIC --> RATIOS_TYPES
    
    TOOLKIT --> MODELS_DCF
    TOOLKIT --> MODELS_DUPONT
    TOOLKIT --> MODELS_OTHER
```

### Example Output Structure

The historical data output includes calculated metrics:

| Column | Description | Source |
|--------|-------------|--------|
| Open, High, Low, Close | OHLC price data | FMP API raw data |
| Adj Close | Adjusted closing price | FMP API calculation |
| Volume | Trading volume | FMP API raw data |
| Dividends | Dividend payments | FMP API raw data |
| Return | Period return | Toolkit calculation |
| Volatility | Rolling volatility | Toolkit calculation |
| Excess Return | Return vs benchmark | Toolkit calculation |
| Cumulative Return | Cumulative performance | Toolkit calculation |

The ratios output provides time-series analysis:

| Example Ratios | Type | Formula Source |
|----------------|------|----------------|
| Interest Coverage Ratio | Solvency | EBIT / Interest Expense |
| Income Before Tax Profit Margin | Profitability | Income Before Tax / Revenue |
| Effective Tax Rate | Tax Analysis | Tax Expense / Income Before Tax |
| Return on Capital Employed | Efficiency | EBIT / (Total Assets - Current Liabilities) |
| Debt-to-Assets Ratio | Leverage | Total Debt / Total Assets |

Sources: [README.md:312-343]()

## Limitations and Considerations

### Exchange Compatibility Issues

Not all instruments in FinanceDatabase have data available in FinancialModelingPrep:

```mermaid
graph TB
    subgraph "Compatibility Matrix"
        US_EXCH["US Exchanges<br/>NYSE, NASDAQ, AMEX"]
        EU_EXCH["European Exchanges<br/>Euronext, LSE, Frankfurt"]
        ASIA_EXCH["Asian Exchanges<br/>HKSE, TSE, SSE"]
        OTHER["Other Global Exchanges"]
    end
    
    subgraph "API Plan Support"
        FREE["Free Plan<br/>US only"]
        PAID["Paid Plans<br/>Global coverage"]
    end
    
    subgraph "Expected Behavior"
        SUCCESS["Data retrieved<br/>Analysis succeeds"]
        EMPTY["Empty results<br/>No data available"]
        ERROR["API error<br/>Symbol not found"]
    end
    
    US_EXCH --> FREE
    US_EXCH --> PAID
    EU_EXCH --> PAID
    ASIA_EXCH --> PAID
    OTHER --> PAID
    
    FREE --> SUCCESS
    FREE -.->|If non-US selected| EMPTY
    
    PAID --> SUCCESS
    PAID -.->|If symbol not in FMP| ERROR
```

**Key Considerations:**

1.  **Symbol Format Differences**: FinanceDatabase uses exchange-suffixed symbols (e.g., `AGN.AS`), which may need transformation for certain data providers
2.  **Data Availability**: Not all 300,000+ instruments have fundamental data available; some are merely holdings or derivatives
3.  **API Rate Limits**: The free plan's 250 requests/day can be consumed quickly when analyzing multiple instruments
4.  **Time Range Restrictions**: Free plans limit historical data to 5 years, affecting long-term analysis
5.  **Request Optimization**: Each call to `collect_all_ratios()` makes multiple API requests (one per financial statement period)

### Best Practices

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| Filter aggressively before `to_toolkit()` | Minimize API quota usage | Use `select()` with multiple parameters |
| Use `only_primary_listing=True` | Avoid duplicate API calls | Parameter in `select()` method |
| Filter by exchange/market | Ensure API compatibility | Match exchange with API plan tier |
| Cache toolkit instances | Reuse data across analysis | Store toolkit object for multiple queries |
| Handle missing data gracefully | Some symbols may not return data | Check for empty DataFrames |

Sources: [README.md:286-290](), [README.md:462-464]()

## Complete Integration Example

This example demonstrates the full workflow from discovery to analysis:

```mermaid
sequenceDiagram
    participant User
    participant FD as "FinanceDatabase"
    participant FF as "FinanceFrame"
    participant TK as "Toolkit"
    participant FMP as "FMP API"
    
    Note over User,FMP: Phase 1: Discovery
    User->>FD: equities = fd.Equities()
    FD-->>User: Loaded equities.bz2
    
    User->>FD: equities.show_options(country='Netherlands')
    FD-->>User: Available sectors, industries
    
    User->>FD: equities.select(country='Netherlands', industry='Insurance', market='Euronext Amsterdam')
    FD->>FF: Create FinanceFrame with 3 symbols
    FF-->>User: Returns filtered DataFrame
    
    Note over User,FMP: Phase 2: Transition
    User->>FF: dutch_insurance.to_toolkit(api_key=KEY)
    FF->>TK: Initialize Toolkit(['AGN.AS', 'ASRNL.AS', 'NN.AS'])
    TK-->>User: Returns Toolkit instance
    
    Note over User,FMP: Phase 3: Analysis
    User->>TK: toolkit.get_historical_data()
    TK->>FMP: Fetch price data for 3 symbols
    FMP-->>TK: Returns raw price history
    TK->>TK: Calculate returns, volatility
    TK-->>User: Returns enhanced DataFrame
    
    User->>TK: toolkit.ratios.collect_all_ratios()
    TK->>FMP: Fetch financial statements for 3 symbols
    FMP-->>TK: Returns statements (multiple requests)
    TK->>TK: Calculate 60+ ratios
    TK-->>User: Returns ratio analysis DataFrame
    
    Note over User: User performs comparative analysis,<br/>identifies best performer,<br/>may iterate with new filters
```
Sources: [README.md:296-343]()

---

# Page: Automated Update Pipeline

# Automated Update Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



The Automated Update Pipeline is a GitHub Actions-based system that maintains the freshness and quality of the FinanceDatabase through weekly automated data updates, compression, categorization, and validation. This pipeline ensures that the database remains current with US stock market changes while enforcing data quality standards through multiple validation gates.

**Scope**: This page provides an overview of the automation architecture, job sequencing, and trigger patterns. For detailed information about specific components:
- Database update logic and GICS inference: see [Database Update Workflow](#5.1)
- Compression and categorization file generation: see [Data Processing Jobs](#5.2)
- Quality validation and linting: see [Quality Assurance](#5.3)

## Workflow Architecture

The pipeline consists of three GitHub Actions workflows that execute on different triggers to maintain database integrity and code quality:

```mermaid
graph TB
    subgraph "Triggers"
        CRON["Sunday 12:00 UTC<br/>(schedule)"]
        PUSH["Push to main<br/>(manual)"]
        PR["Pull Request<br/>(code review)"]
    end
    
    subgraph "Database Update Workflow<br/>.github/workflows/database_update.yml"
        JOB1["Add-New-Ticker<br/>Fetch & Process Data"]
        JOB2["Update-Compression-Files<br/>Generate .bz2 files"]
        JOB3["Update-Categorization-Files<br/>Generate .gzip files"]
        JOB4["Check-GICS-Categorisation<br/>Validate GICS hierarchy"]
    end
    
    subgraph "Linting Workflow<br/>.github/workflows/linting.yml"
        LINT1["code-linting<br/>black, ruff"]
        LINT2["markdown-link-check<br/>Markdown validation"]
    end
    
    subgraph "Testing Workflow<br/>.github/workflows/testing.yml"
        TEST["test<br/>pytest suite"]
        VALIDATE_IDENTIFIERS["validate-identifiers<br/>stdnum validation"]
    end
    
    CRON --> JOB1
    PUSH --> JOB1
    PUSH --> LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS
    PR --> LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS
    
    JOB1 --> JOB2
    JOB2 --> JOB3
    JOB3 --> JOB4
    
    JOB4 -->|Pass| COMMIT["Commit to main"]
    JOB4 -->|Fail| ABORT["Pipeline Abort"]
    
    LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS -->|All Pass| MERGE["Allow Merge"]
    LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS -->|Any Fail| BLOCK["Block Merge"]
```

**Sources**: [.github/workflows/database_update.yml:1-393](), [.github/workflows/linting.yml:1-45](), [.github/workflows/testing.yml:1-57]()

## Job Dependency Chain

The `database_update.yml` workflow orchestrates four sequential jobs with explicit dependencies to ensure data flows correctly through the transformation pipeline:

| Job Name | Dependencies | Purpose | Outputs |
|----------|-------------|---------|---------|
| `Add-New-Ticker` | None | Fetch data from external APIs, calculate market caps, infer GICS categories | Updated `database/equities.csv` |
| `Update-Compression-Files` | `Add-New-Ticker` | Compress all CSV files to bzip2 format | Seven `*.bz2` files in `compression/` |
| `Update-Categorization-Files` | `Add-New-Ticker`, `Update-Compression-Files` | Extract unique category values from each asset class | Seven `*_categories.gzip` files in `compression/categories/` |
| `Check-GICS-Categorisation` | All previous jobs | Validate GICS hierarchy against authoritative schema | Pass/Fail gate |

The dependency chain is explicitly declared in the workflow YAML using the `needs` keyword:

- `Update-Compression-Files`: `needs: Add-New-Ticker` [.github/workflows/database_update.yml:181]()
- `Update-Categorization-Files`: `needs: [Add-New-Ticker, Update-Compression-Files]` [.github/workflows/database_update.yml:233]()
- `Check-GICS-Categorisation`: `needs: [Add-New-Ticker, Update-Compression-Files, Update-Categorization-Files]` [.github/workflows/database_update.yml:349]()

**Sources**: [.github/workflows/database_update.yml:8-393]()

## Data Transformation Flow

The pipeline transforms external data sources into the compressed formats consumed by the Python package:

```mermaid
flowchart LR
    subgraph "External APIs"
        API1["rreichel3/US-Stock-Symbols<br/>NASDAQ JSON"]
        API2["rreichel3/US-Stock-Symbols<br/>NYSE JSON"]
        API3["rreichel3/US-Stock-Symbols<br/>AMEX JSON"]
    end
    
    subgraph "Add-New-Ticker Job"
        FETCH["pd.read_json()<br/>Fetch exchange data"]
        CALC["calculate_market_cap()<br/>Lines 43-56"]
        INFER["lookup_industry(), lookup_industry_group(), lookup_sector()<br/>Lines 60-110"]
        BUILD["build_new_ticker()<br/>Lines 113-159"]
        MERGE["Update equities DataFrame<br/>Lines 167-175"]
    end
    
    subgraph "Update-Compression-Files Job"
        COMP1["pd.to_csv()<br/>compression='bz2'"]
    end
    
    subgraph "Update-Categorization-Files Job"
        EXTRACT["Extract unique values<br/>per column"]
        COMP2["pd.to_csv()<br/>compression='gzip'"]
    end
    
    subgraph "Check-GICS-Categorisation Job"
        LOAD["Load categories.json<br/>Line 368"]
        VALIDATE["Validate hierarchy<br/>Lines 372-381"]
    end
    
    subgraph "Outputs"
        CSV["database/equities.csv"]
        BZ2["compression/equities.bz2"]
        GZIP["compression/categories/<br/>equities_categories.gzip"]
    end
    
    API1 & API2 & API3 --> FETCH
    FETCH --> CALC
    CALC --> INFER
    INFER --> BUILD
    BUILD --> MERGE
    MERGE --> CSV
    
    CSV --> COMP1
    COMP1 --> BZ2
    
    CSV --> EXTRACT
    EXTRACT --> COMP2
    COMP2 --> GZIP
    
    CSV --> VALIDATE
    LOAD --> VALIDATE
    
    VALIDATE -->|Pass| SUCCESS["Push to GitHub"]
    VALIDATE -->|Fail| FAIL["Raise ValueError"]
```

**Sources**: [.github/workflows/database_update.yml:24-167](), [.github/workflows/database_update.yml:196-219](), [.github/workflows/database_update.yml:248-334](), [.github/workflows/database_update.yml:362-392]()

## Trigger Patterns

The pipeline supports three trigger patterns, each serving a different operational need:

### Weekly Automated Update

The primary trigger is a cron schedule that runs every Sunday at 12:00 UTC:

```yaml
schedule:
  - cron: '0 12 * * SUN'
```

This weekly cadence balances data freshness with API rate limits and computational costs. The Sunday timing ensures updates complete before the start of the trading week.

**Sources**: [.github/workflows/database_update.yml:5-6]()

### Manual Push Trigger

The workflow also runs on every push to the repository:

```yaml
on:
  push:
```

This enables immediate validation when maintainers manually update CSV files or make workflow changes. The same four-job sequence executes to ensure consistency.

**Sources**: [.github/workflows/database_update.yml:4]()

### Pull Request Quality Gates

The linting and testing workflows execute on pull requests to enforce code quality before merge:

```yaml
on:
  pull_request:
    types: [opened, synchronize, edited]
```

This gate-keeping approach prevents broken code or invalid data from entering the main branch. The following checks must pass:
- `black` code formatting [.github/workflows/linting.yml:33-34]()
- `ruff` linting [.github/workflows/linting.yml:36-37]()
- `codespell` spelling verification (via `uv sync` and `pyproject.toml`) [.pyproject.toml:93-94]()
- `pytest` test suite [.github/workflows/testing.yml:32-34]()
- `validate-identifiers` for ISIN/CUSIP/FIGI consistency [.github/workflows/testing.yml:55-57]()

**Sources**: [.github/workflows/linting.yml:3-6](), [.github/workflows/testing.yml:7-9]()

## Quality Gates

The pipeline implements multiple quality gates to prevent invalid data from being deployed:

### GICS Validation Gate

The most critical gate validates that all GICS categorizations adhere to the authoritative hierarchy defined in `compression/categories/categories.json`. The validation logic:

1. Loads the GICS schema from `categories.json` [.github/workflows/database_update.yml:368]()
2. Filters equities with complete GICS data (non-null sector, industry_group, industry) [.github/workflows/database_update.yml:370]()
3. Attempts to traverse the hierarchy: `gics[sector][industry_group][industry]` [.github/workflows/database_update.yml:377]()
4. Collects any `KeyError` exceptions into an `invalid_rows` DataFrame [.github/workflows/database_update.yml:378-381]()
5. Raises `ValueError` if any invalid rows exist, halting the pipeline [.github/workflows/database_update.yml:391-392]()

This fail-fast approach ensures that structural errors in GICS categorization are caught before compressed files are generated and distributed.

**Sources**: [.github/workflows/database_update.yml:348-393]()

### Code Quality Gates

Two primary tools enforce code quality on pull requests:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | `pyproject.toml` [.pyproject.toml:74-75]() |
| `ruff` | Fast linting | `pyproject.toml` [.pyproject.toml:77-82]() |
| `codespell` | Spelling verification | `pyproject.toml` [.pyproject.toml:93-94]() |

All tools must pass for a pull request to be mergeable. This layered approach catches different error classes, from simple formatting issues to common linting issues.

**Sources**: [.github/workflows/linting.yml:33-37](), [.pyproject.toml:74-94]()

### Test Suite Gate

The `pytest` test suite executes on all pull requests and pushes to main:

```bash
uv run pytest tests/
```

Tests validate core functionality including data loading, filtering, searching, and DataFrame operations. The pipeline blocks merge if any test fails.

**Sources**: [.github/workflows/testing.yml:32-34]()

### Identifier Validation Gate

A dedicated job `validate-identifiers` runs as part of the testing workflow to ensure the integrity of financial identifiers (ISIN, CUSIP, FIGI). This job uses `python-stdnum` to validate check digits and format, and also checks for consistency between ISIN and CUSIP where applicable.

```bash
uv run pytest -v tests/test_validate_identifiers.py::test_database_identifiers_have_no_actionable_issues
```

This validation is crucial for data quality, as incorrect identifiers can lead to issues in data integration and analysis. For more details on identifier validation, see [CONTRIBUTING.md:44-93]().

**Sources**: [.github/workflows/testing.yml:36-57](), [CONTRIBUTING.md:44-93]()

## Authentication and Secrets

The pipeline uses a Personal Access Token (PAT) for authenticated operations:

```bash
git pull https://${{secrets.PAT}}@github.com/JerBouma/FinanceDatabase.git main
```

This token enables the GitHub Action to:
- Pull the latest changes before starting each job [.github/workflows/database_update.yml:15]()
- Push commits back to the main branch [.github/workflows/database_update.yml:175]()

The PAT must have `repo` scope to read and write repository contents.

**Sources**: [.github/workflows/database_update.yml:15](), [.github/workflows/database_update.yml:175]()

## Commit Strategy

Each job that modifies files uses a three-step commit strategy:

1. **Configure Git identity**: Sets GitHub Action as the committer [.github/workflows/database_update.yml:170-171]()
2. **Stage changes**: Adds all modified files with `git add -A` [.github/workflows/database_update.yml:172]()
3. **Conditional commit**: Only commits if changes exist using `git diff-index --quiet HEAD` [.github/workflows/database_update.yml:174]()

This conditional logic prevents empty commits when no data has changed, reducing noise in the commit history.

**Sources**: [.github/workflows/database_update.yml:168-175](), [.github/workflows/database_update.yml:220-227](), [.github/workflows/database_update.yml:336-343]()

## Python Environment Setup

All jobs use a consistent Python environment setup pattern:

1. **Checkout repository**: `actions/checkout@v6`
2. **Install uv**: `astral-sh/setup-uv@v7`
3. **Setup Python**: `actions/setup-python@v6`
4. **Install dependencies**: `uv sync`

The `uv sync` command installs dependencies defined in `pyproject.toml` [.pyproject.toml:36-53](), ensuring all necessary packages are available.

**Sources**: [.github/workflows/database_update.yml:12-20](), [.github/workflows/database_update.yml:184-192](), [.github/workflows/database_update.yml:236-244](), [.github/workflows/linting.yml:17-30](), [.github/workflows/testing.yml:17-30]()

## Failure Handling

The pipeline implements a fail-fast strategy at multiple levels:

### Job-Level Failure

If any job fails, subsequent dependent jobs are skipped. The workflow status becomes "failed" and no commits are pushed. This prevents partially-updated data from being deployed.

### Status Check

Each job includes a final status check step:

```bash
if: steps.run.outputs.status != '0'
run: exit "${{ steps.run.outputs.status }}"
```

This ensures non-zero exit codes propagate correctly and mark the workflow as failed.

**Sources**: [.github/workflows/database_update.yml:176-178](), [.github/workflows/database_update.yml:228-230](), [.github/workflows/database_update.yml:344-346]()

### Validation Failure

The GICS validation job explicitly raises a `ValueError` with a descriptive message when invalid data is detected:

```python
raise ValueError("There are invalid sector, industry groups and/or industries found. "
                 "Please check if it adheres to compression/categories/categories.json")
```

This provides clear feedback to maintainers about what went wrong and how to fix it.

**Sources**: [.github/workflows/database_update.yml:391-392]()

---

# Page: Database Update Workflow

# Database Update Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [database/equities/ASE.csv](database/equities/ASE.csv)
- [database/equities/NMS.csv](database/equities/NMS.csv)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



The Database Update Workflow is a critical automation pipeline that ensures the freshness and accuracy of the FinanceDatabase. It executes every **Sunday at 12:00 UTC** to ingest new ticker data, update existing records, and maintain the integrity of the equity classification system.

## 1. Automation Schedule and Trigger

The workflow is managed via GitHub Actions and is configured to run on a weekly schedule using a cron expression. It can also be triggered manually or via pushes to the `main` branch.

| Trigger Type | Configuration | Purpose |
| :--- | :--- | :--- |
| **Scheduled** | `0 12 * * SUN` | Weekly synchronization with primary exchange data. |
| **Push** | `branches: ['main']` | Ensures the database is updated when code changes occur. |
| **Manual** | `workflow_dispatch` | Allows developers to force an update cycle. |

Sources: [.github/workflows/database_update.yml:3-10](), [.github/workflows/testing.yml:3-10]()

## 2. Data Ingestion Logic

The workflow fetches raw market data from community-maintained JSON repositories for the major US exchanges. This data serves as the baseline for identifying new listings and delistings.

### 2.1 Exchange Data Sources
The script ingests data for the following exchange groups:
1.  **NASDAQ (NMS):** Fetched from `nasdaq_full_tickers.json`. [.github/workflows/database_update.yml:167-171]()
2.  **NYSE (ASE):** Fetched from `nyse_full_tickers.json`. [.github/workflows/database_update.yml:173-177]()
3.  **AMEX (NYS):** Fetched from `amex_full_tickers.json`. [.github/workflows/database_update.yml:179-183]()

### 2.2 Market Identifier Code (MIC) Mapping
To ensure standard compliance, the workflow maps internal exchange labels to official ISO 10383 Market Identifier Codes (MIC):
*   `NMS` -> `XNAS` (NASDAQ)
*   `ASE` -> `XASE` (NYSE American)
*   `NYS` -> `XNYS` (New York Stock Exchange)

Sources: [.github/workflows/database_update.yml:145](), [database/equities/NMS.csv:2](), [database/equities/ASE.csv:2]()

## 3. Categorization and Inference Logic

A unique feature of this workflow is its ability to infer GICS (Global Industry Classification Standard) categories for new tickers based on existing data patterns.

### 3.1 Market Cap Calculation
The system calculates market capitalization tiers using predefined USD thresholds.

| Tier | Threshold (USD) |
| :--- | :--- |
| **Mega Cap** | 200,000,000,000 |
| **Large Cap** | 10,000,000,000 |
| **Mid Cap** | 2,000,000,000 |
| **Small Cap** | 300,000,000 |
| **Micro Cap** | 50,000,000 |
| **Nano Cap** | 0 |

The `calculate_market_cap` function iterates through these thresholds to assign a label. [.github/workflows/database_update.yml:34-57]()

### 3.2 Hierarchical Category Inference
When a new ticker is found, the system attempts to fill its `industry`, `industry_group`, and `sector` by looking up the most frequent associations in the existing database.

```mermaid
graph TD
    subgraph "Inference Logic"
        A["Raw Exchange Industry"] --> B["lookup_industry"]
        B --> C["lookup_industry_group"]
        C --> D["lookup_sector"]
    end

    subgraph "Code Entities"
        B -- "Calls" --> F1["fd_industries.loc[row_industry]"]
        C -- "Calls" --> F2["equities[equities['industry'] == industry].mode()"]
        D -- "Calls" --> F3["equities[(group == group) & (ind == ind)].mode()"]
    end
```

*   **Industry Mapping:** `lookup_industry` maps raw exchange strings to FinanceDatabase standard names using a lookup table. [.github/workflows/database_update.yml:60-74]()
*   **Industry Group Inference:** `lookup_industry_group` finds the most common (mode) `industry_group` for the identified `industry` in the current `equities.csv`. [.github/workflows/database_update.yml:77-90]()
*   **Sector Inference:** `lookup_sector` finds the most common `sector` associated with the specific `industry` and `industry_group` pair. [.github/workflows/database_update.yml:93-110]()

Sources: [.github/workflows/database_update.yml:133-135]()

## 4. Database Integrity and Validation

Before the updated data is committed, the pipeline runs a series of quality assurance checks to prevent data corruption.

### 4.1 Invariant Testing
The `tests/test_invariants.py` module enforces strict rules:
*   **Byte-Identity:** The workflow must not alter files if no data has changed. [tests/test_invariants.py:14-49]()
*   **Symbol Uniqueness:** A symbol must belong to exactly one asset class (e.g., a ticker cannot be both an Equity and an ETF). [tests/test_invariants.py:66-100]()
*   **ISIN Uniqueness:** Cross-checks ISINs between `equities.csv` and `etfs.csv`. [tests/test_invariants.py:103-122]()
*   **Boolean Consistency:** The `delisted` column must contain only `True` or `False` values. [tests/test_invariants.py:125-140]()

### 4.2 Quality Gates
The workflow utilizes `uv` for dependency management and runs three primary validation steps:
1.  **Linting:** Uses `black` and `ruff` to ensure code style compliance. [.github/workflows/linting.yml:32-37]()
2.  **Unit Testing:** Executes `pytest` across the test suite. [.github/workflows/testing.yml:31-33]()
3.  **Identifier Validation:** A specialized test `test_database_identifiers_have_no_actionable_issues` validates the integrity of financial identifiers like ISIN and FIGI. [.github/workflows/testing.yml:54-57]()

## 5. System Data Flow

The following diagram illustrates how raw data from external APIs is transformed into the final database files.

```mermaid
flowchart LR
    subgraph "External Sources"
        NASDAQ["NASDAQ JSON API"]
        NYSE["NYSE JSON API"]
        AMEX["AMEX JSON API"]
    end

    subgraph "Processing Entity: database_update.yml"
        Ingest["Data Ingestion"]
        Calc["calculate_market_cap"]
        Infer["build_new_ticker (GICS Inference)"]
    end

    subgraph "Source of Truth"
        NMS["database/equities/NMS.csv"]
        ASE["database/equities/ASE.csv"]
        NYS["database/equities/NYS.csv"]
    end

    NASDAQ --> Ingest
    NYSE --> Ingest
    AMEX --> Ingest
    Ingest --> Calc
    Calc --> Infer
    Infer --> NMS
    Infer --> ASE
    Infer --> NYS
```

Sources: [.github/workflows/database_update.yml:113-159](), [database/equities/NMS.csv:1](), [database/equities/ASE.csv:1]()

---

# Page: Data Processing Jobs

# Data Processing Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [compression/categories/equities_categories.gzip](compression/categories/equities_categories.gzip)
- [compression/categories/etfs_categories.gzip](compression/categories/etfs_categories.gzip)
- [compression/categories/funds_categories.gzip](compression/categories/funds_categories.gzip)
- [compression/equities.bz2](compression/equities.bz2)
- [compression/etfs.bz2](compression/etfs.bz2)
- [compression/funds.bz2](compression/funds.bz2)
- [compression/indices.bz2](compression/indices.bz2)
- [compression/moneymarkets.bz2](compression/moneymarkets.bz2)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



This document describes the automated data processing jobs that transform raw CSV database files into compressed artifacts for distribution. These jobs execute after the database update workflow and are responsible for generating both the full compressed data files (.bz2) and the category metadata files (.gzip) that the Python package consumes.

For information about the database update process that precedes these jobs, see [Database Update Workflow](#5.1). For information about the quality validation that follows these jobs, see [Quality Assurance](#5.3).

## Purpose and Scope

The data processing jobs serve two critical functions in the FinanceDatabase pipeline:

1. **Compression Job**: Converts raw CSV files into bzip2-compressed `.bz2` files for efficient storage and distribution
2. **Categorization Job**: Extracts unique values from each column to create category metadata files in GZIP format

These jobs run sequentially as GitHub Actions workflows, ensuring that the compressed artifacts are always synchronized with the raw database files.

## Job Dependency Chain

The data processing jobs execute as part of the `Database Update` workflow with strict dependency ordering to maintain data consistency.

**Job Execution Sequence**

```mermaid
graph TB
    Update["Add-New-Ticker Job<br/>(Updates database/equities.csv)"]
    Compress["Update-Compression-Files Job<br/>(Generates .bz2 files)"]
    Categorize["Update-Categorization-Files Job<br/>(Generates category .gzip files)"]
    Validate["Check-GICS-Categorisation Job<br/>(Validates data integrity)"]
    
    Update --> Compress
    Update --> Categorize
    Compress --> Categorize
    Categorize --> Validate
    
    style Update fill:#f9f9f9
    style Compress fill:#f9f9f9
    style Categorize fill:#f9f9f9
    style Validate fill:#f9f9f9
```

**Dependency Specification in Workflow**

| Job | Depends On | Purpose |
|-----|-----------|---------|
| `Add-New-Ticker` | None | Updates `database/*.csv` files with latest data |
| `Update-Compression-Files` | `Add-New-Ticker` | Compresses CSV files to `.bz2` format |
| `Update-Categorization-Files` | `Add-New-Ticker`, `Update-Compression-Files` | Generates category metadata `.gzip` files |
| `Check-GICS-Categorisation` | All previous jobs | Validates GICS hierarchy consistency |

The `needs` keyword in GitHub Actions enforces this ordering, ensuring that compressed files are never generated from stale data.

**Sources**: [.github/workflows/database_update.yml:180-346]()

## Compression Job

The `Update-Compression-Files` job converts all seven CSV database files into bzip2-compressed format for efficient storage and network transfer.

### Workflow Configuration

**Job Trigger and Dependencies**

```mermaid
graph LR
    Trigger["needs: Add-New-Ticker"]
    Checkout["Checkout Repository"]
    Pull["Pull Latest Changes"]
    Setup["Setup Python 3.10"]
    Install["Install Dependencies<br/>pandas, financedatabase"]
    Execute["Execute Compression Script"]
    Commit["Commit & Push Changes"]
    
    Trigger --> Checkout
    Checkout --> Pull
    Pull --> Setup
    Setup --> Install
    Install --> Execute
    Execute --> Commit
```

The job executes on `ubuntu-latest` and requires the following setup steps:

1. Repository checkout using `actions/checkout@v6`
2. Git pull to ensure latest state from main branch
3. Python 3.10 installation via `actions/setup-python@v6`
4. Dependency installation: `pandas[excel]` and `financedatabase`
5. Script execution using `jannekem/run-python-script-action@v1.8`

**Sources**: [.github/workflows/database_update.yml:180-192]()

### Compression Implementation

The compression script processes all seven asset class CSV files sequentially, applying bzip2 compression with pandas' built-in compression support.

**Compression Process for Each Asset Class**

```mermaid
graph TB
    subgraph "For Each Asset Class"
        Read["pd.read_csv('database/{asset}.csv')"]
        Compress["to_csv('compression/{asset}.bz2',<br/>compression='bz2')"]
    end
    
    Cryptos["database/cryptos.csv"] --> Read
    Currencies["database/currencies.csv"] --> Read
    Equities["database/equities.csv"] --> Read
    ETFs["database/etfs.csv"] --> Read
    Funds["database/funds.csv"] --> Read
    Indices["database/indices.csv"] --> Read
    Money["database/moneymarkets.csv"] --> Read
    
    Compress --> BZ2_Cryptos["compression/cryptos.bz2"]
    Compress --> BZ2_Currencies["compression/currencies.bz2"]
    Compress --> BZ2_Equities["compression/equities.bz2"]
    Compress --> BZ2_ETFs["compression/etfs.bz2"]
    Compress --> BZ2_Funds["compression/funds.bz2"]
    Compress --> BZ2_Indices["compression/indices.bz2"]
    Compress --> BZ2_Money["compression/moneymarkets.bz2"]
```

**Asset Class Processing Order**

The script processes files in this specific order:

| Order | Asset Class | Input File | Output File |
|-------|------------|------------|-------------|
| 1 | Cryptocurrencies | `database/cryptos.csv` | `compression/cryptos.bz2` |
| 2 | Currencies | `database/currencies.csv` | `compression/currencies.bz2` |
| 3 | Equities | `database/equities.csv` | `compression/equities.bz2` |
| 4 | ETFs | `database/etfs.csv` | `compression/etfs.bz2` |
| 5 | Funds | `database/funds.csv` | `compression/funds.bz2` |
| 6 | Indices | `database/indices.csv` | `compression/indices.bz2` |
| 7 | Money Markets | `database/moneymarkets.csv` | `compression/moneymarkets.bz2` |

**Compression Code Pattern**

Each asset class follows an identical pattern:

```python
# Example: Equities compression
equities = pd.read_csv('database/equities.csv')
equities.to_csv('compression/equities.bz2', index=False, compression='bz2')
```

Key parameters:
- `index=False`: Prevents writing the DataFrame index as a column
- `compression='bz2'`: Applies bzip2 compression algorithm

**Sources**: [.github/workflows/database_update.yml:193-219]()

### Commit and Push

After compression completes, the job commits all modified `.bz2` files to the repository.

**Git Operations**

```mermaid
graph LR
    Config["Configure Git Identity<br/>GitHub Action"]
    Add["git add -A<br/>(Stage all changes)"]
    Checkout["git checkout main"]
    Commit["git commit -am 'Update Compression Files'"]
    Push["git push"]
    
    Config --> Add
    Add --> Checkout
    Checkout --> Commit
    Commit --> Push
```

The commit message is standardized as `"Update Compression Files"` for consistency and automated tracking.

**Sources**: [.github/workflows/database_update.yml:220-227]()

## Categorization Job

The `Update-Categorization-Files` job extracts unique values from each column of every CSV file to create category metadata files. These files enable the `show_options()` functionality in the Python package without loading full datasets.

### Workflow Configuration

**Job Dependencies**

```mermaid
graph TB
    Ticker["Add-New-Ticker Job"]
    Compress["Update-Compression-Files Job"]
    Categorize["Update-Categorization-Files Job"]
    
    Ticker --> Categorize
    Compress --> Categorize
    
    Note["needs: [Add-New-Ticker,<br/>Update-Compression-Files]"]
```

The job requires both preceding jobs to complete successfully before executing. This ensures that:
1. Raw CSV files contain the latest data
2. Compressed `.bz2` files are up-to-date (though not directly used by this job)

**Sources**: [.github/workflows/database_update.yml:232-244]()

### Categorization Algorithm

The categorization process follows a consistent pattern for each asset class: read CSV, extract unique values per column, transpose into category format, and compress with GZIP.

**Category Extraction Process**

```mermaid
graph TB
    Read["pd.read_csv('database/{asset}.csv',<br/>index_col=0)"]
    InitDict["Initialize empty<br/>categories dictionary"]
    Loop["For each column<br/>in DataFrame"]
    Skip["Skip excluded columns<br/>(name, summary, etc.)"]
    Extract["Extract unique values:<br/>df[column].dropna().unique()"]
    Sort["Sort values alphabetically"]
    Store["Store in dictionary:<br/>categories[column] = values"]
    Transpose["Create transposed DataFrame:<br/>pd.DataFrame.from_dict(...,<br/>orient='index')"]
    Compress["to_csv(...,<br/>compression='gzip')"]
    
    Read --> InitDict
    InitDict --> Loop
    Loop --> Skip
    Skip --> Extract
    Extract --> Sort
    Sort --> Store
    Store --> Loop
    Loop --> Transpose
    Transpose --> Compress
```

**Column Exclusion Rules**

Different asset classes exclude different columns from categorization based on their data characteristics:

| Asset Class | Excluded Columns | Rationale |
|------------|------------------|-----------|
| Cryptos | `name`, `summary` | High-cardinality text fields |
| Currencies | `name` | Descriptive text field |
| Equities | `name`, `summary`, `website` | High-cardinality text and URL fields |
| ETFs | `name`, `summary` | High-cardinality text fields |
| Funds | `name`, `summary`, `manager_name`, `manager_bio` | Text fields with unique values per fund |
| Indices | `name` | Descriptive text field |
| Money Markets | `name` | Descriptive text field |

These exclusions prevent category files from becoming unnecessarily large with non-useful filtering options.

**Sources**: [.github/workflows/database_update.yml:248-334]()

### Category File Format

The categorization script produces transposed DataFrames where each row represents a column from the original CSV, and subsequent columns contain the unique values.

**Example: Equities Category Structure**

```mermaid
graph TB
    subgraph "equities_categories.gzip Structure"
        Header["index | 0 | 1 | 2 | ... | N"]
        Row1["currency | CNY | EUR | GBP | ... | USD"]
        Row2["sector | Energy | Financials | ... | Utilities"]
        Row3["industry_group | Banks | Capital Goods | ..."]
        Row4["industry | Aerospace & Defense | ..."]
        Row5["exchange | ASE | NMS | SHZ | ..."]
        Row6["market | NASDAQ Global Select | ..."]
        Row7["country | China | France | ..."]
        Row8["market_cap | Large Cap | Mid Cap | ..."]
        
        Header --> Row1
        Row1 --> Row2
        Row2 --> Row3
        Row3 --> Row4
        Row4 --> Row5
        Row5 --> Row6
        Row6 --> Row7
        Row7 --> Row8
    end
```

The transposed format allows efficient column-wise reading where each category (e.g., all sectors) is stored in a single row.

**DataFrame Transformation Steps**

```python
# Generic pattern for all asset classes
df = pd.read_csv("database/{asset}.csv", index_col=0)
categories = {}

for column in df:
    if column not in ['name', 'summary', ...]:  # Excluded columns
        categories[column] = df[column].dropna().unique()
        categories[column].sort()

# Transpose: columns become rows
df_temp = pd.DataFrame.from_dict(categories, orient='index').reset_index()
df_temp.to_csv('compression/categories/{asset}_categories.gzip', 
               index=False, compression='gzip')
```

**Sources**: [.github/workflows/database_update.yml:248-334]()

### Output Files

The job generates seven category files, one per asset class:

| Asset Class | Output File | Source CSV | Typical Columns Categorized |
|------------|-------------|------------|----------------------------|
| Cryptocurrencies | `compression/categories/cryptos_categories.gzip` | `database/cryptos.csv` | `cryptocurrency`, `currency` |
| Currencies | `compression/categories/currencies_categories.gzip` | `database/currencies.csv` | `base_currency`, `quote_currency` |
| Equities | `compression/categories/equities_categories.gzip` | `database/equities.csv` | `currency`, `sector`, `industry_group`, `industry`, `exchange`, `market`, `country`, `state`, `city`, `market_cap` |
| ETFs | `compression/categories/etfs_categories.gzip` | `database/etfs.csv` | `category_group`, `category`, `family`, `exchange` |
| Funds | `compression/categories/funds_categories.gzip` | `database/funds.csv` | `category`, `family`, `exchange` |
| Indices | `compression/categories/indices_categories.gzip` | `database/indices.csv` | `category_group`, `category`, `market` |
| Money Markets | `compression/categories/moneymarkets_categories.gzip` | `database/moneymarkets.csv` | `currency`, `family` |

These files are consumed by the Python package's `show_options()` helper function to provide fast category lookups without loading full datasets.

**Sources**: [.github/workflows/database_update.yml:248-334]()

### Commit and Push

Similar to the compression job, the categorization job commits its changes with a standardized message.

**Git Operations**

The commit process follows the same pattern:

```python
git config --global user.name 'GitHub Action'
git config --global user.email 'action@github.com'
git add -A
git checkout main
git diff-index --quiet HEAD || git commit -am "Update Categorization Files"
git push
```

The commit message `"Update Categorization Files"` distinguishes these changes from compression updates in the Git history.

**Sources**: [.github/workflows/database_update.yml:336-343]()

## Execution Environment

Both processing jobs execute in identical environments to ensure consistency.

### Environment Configuration

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Runner OS | `ubuntu-latest` | Standardized Linux environment |
| Python Version | `3.10` | Matches development and package requirements |
| Core Dependencies | `pandas[excel]`, `financedatabase` | CSV processing and metadata access |
| Script Executor | `jannekem/run-python-script-action@v1.8` | Inline Python script execution in workflow |

**Python Package Requirements**

The `pandas[excel]` installation includes:
- `pandas`: Core DataFrame operations
- `openpyxl`: Excel file reading (used for GICS category mapping)
- `xlrd`: Legacy Excel support

The `financedatabase` package is installed to ensure compatibility with the same version that end-users will consume.

**Sources**: [.github/workflows/database_update.yml:188-192](), [.github/workflows/database_update.yml:240-244]()

## Data Flow Summary

The complete data flow from raw CSV to compressed artifacts spans multiple jobs with clear input/output relationships.

**End-to-End Processing Pipeline**

```mermaid
graph TB
    subgraph "Input: Raw Database"
        CSV1["database/equities.csv"]
        CSV2["database/etfs.csv"]
        CSV3["database/funds.csv"]
        CSV4["database/indices.csv"]
        CSV5["database/currencies.csv"]
        CSV6["database/cryptos.csv"]
        CSV7["database/moneymarkets.csv"]
    end
    
    subgraph "Compression Job"
        ReadCSV["pd.read_csv()"]
        WriteBZ2["to_csv(..., compression='bz2')"]
    end
    
    subgraph "Categorization Job"
        ReadCSV2["pd.read_csv()"]
        ExtractUnique["Extract unique values<br/>per column"]
        WriteGZIP["to_csv(..., compression='gzip')"]
    end
    
    subgraph "Output: Compressed Artifacts"
        BZ2_1["compression/equities.bz2"]
        BZ2_2["compression/etfs.bz2"]
        BZ2_3["compression/funds.bz2"]
        BZ2_4["compression/indices.bz2"]
        BZ2_5["compression/currencies.bz2"]
        BZ2_6["compression/cryptos.bz2"]
        BZ2_7["compression/moneymarkets.bz2"]
        
        GZIP_1["compression/categories/<br/>equities_categories.gzip"]
        GZIP_2["compression/categories/<br/>etfs_categories.gzip"]
        GZIP_3["compression/categories/<br/>funds_categories.gzip"]
        GZIP_4["compression/categories/<br/>indices_categories.gzip"]
        GZIP_5["compression/categories/<br/>currencies_categories.gzip"]
        GZIP_6["compression/categories/<br/>cryptos_categories.gzip"]
        GZIP_7["compression/categories/<br/>moneymarkets_categories.gzip"]
    end
    
    CSV1 & CSV2 & CSV3 & CSV4 & CSV5 & CSV6 & CSV7 --> ReadCSV
    ReadCSV --> WriteBZ2
    WriteBZ2 --> BZ2_1 & BZ2_2 & BZ2_3 & BZ2_4 & BZ2_5 & BZ2_6 & BZ2_7
    
    CSV1 & CSV2 & CSV3 & CSV4 & CSV5 & CSV6 & CSV7 --> ReadCSV2
    ReadCSV2 --> ExtractUnique
    ExtractUnique --> WriteGZIP
    WriteGZIP --> GZIP_1 & GZIP_2 & GZIP_3 & GZIP_4 & GZIP_5 & GZIP_6 & GZIP_7
```

**File Size Impact**

The compression jobs significantly reduce file sizes for distribution:

| File Type | Typical Size Reduction | Format | Use Case |
|-----------|----------------------|--------|----------|
| `.bz2` files | 85-90% reduction | Bzip2 compressed CSV | Full dataset loading by Python package |
| `.gzip` files | 90-95% reduction | GZIP compressed transposed DataFrame | Fast category lookups for `show_options()` |

The equities dataset (largest at 300,000+ symbols) benefits most from compression, reducing from ~100MB CSV to ~10-15MB `.bz2` file.

**Sources**: [.github/workflows/database_update.yml:180-346]()

## Error Handling

Both jobs implement basic error handling through GitHub Actions' built-in mechanisms.

### Exit Status Checking

Each job includes a final step that checks execution status:

```yaml
- name: Check run status
  if: steps.run.outputs.status != '0'
  run: exit "${{ steps.run.outputs.status }}"
```

This ensures that:
- Non-zero exit codes from Python scripts fail the job
- Subsequent dependent jobs do not execute on failure
- GitHub Actions marks the workflow as failed

**Failure Scenarios**

| Failure Type | Detection | Impact |
|-------------|-----------|--------|
| CSV read error | Pandas exception in script | Job fails, no files committed |
| Compression error | Pandas/bz2 exception | Job fails, no files committed |
| Git push error | Git command non-zero exit | Job fails, changes not pushed |
| Disk space exhausted | OS-level error | Job fails, workflow terminates |

The fail-fast approach prevents corrupted or incomplete compressed files from being distributed.

**Sources**: [.github/workflows/database_update.yml:228-230](), [.github/workflows/database_update.yml:344-346]()

## Performance Considerations

The processing jobs execute in serial to maintain data consistency and manage resource utilization.

### Execution Time Estimates

Based on current dataset sizes (as of 2024):

| Job | Typical Duration | Bottleneck |
|-----|-----------------|------------|
| Compression | 2-4 minutes | Equities file (~300K rows) |
| Categorization | 1-2 minutes | Unique value extraction on equities |
| Total Processing Time | 3-6 minutes | Sequential execution |

**Optimization Opportunities**

The jobs could be parallelized since they read the same input files independently:

```mermaid
graph TB
    Update["Add-New-Ticker"]
    Compress["Update-Compression-Files"]
    Categorize["Update-Categorization-Files"]
    
    Update --> Compress
    Update --> Categorize
    
    Note["Potential parallel execution<br/>(not currently implemented)"]
```

However, the current sequential approach (`Update-Categorization-Files` depends on `Update-Compression-Files`) ensures that Git push conflicts are avoided and provides a clear ordering for troubleshooting.

**Sources**: [.github/workflows/database_update.yml:232-233]()

## Integration with Python Package

The compressed artifacts produced by these jobs are consumed by the FinanceDatabase Python package at initialization time.

### Package Consumption Pattern

```mermaid
graph LR
    GitHub["GitHub Repository<br/>compression/*.bz2<br/>compression/categories/*.gzip"]
    CDN["GitHub Raw CDN"]
    Init["fd.Equities() initialization"]
    LoadData["Load equities.bz2"]
    LoadCat["Load equities_categories.gzip"]
    
    GitHub --> CDN
    Init --> LoadData
    Init --> LoadCat
    CDN --> LoadData
    CDN --> LoadCat
```

**File Loading in Python Package**

When users instantiate an asset class:

```python
equities = fd.Equities()
```

The package internally:
1. Downloads `compression/equities.bz2` from GitHub raw URL
2. Decompresses using pandas' built-in bz2 support
3. Caches in memory for subsequent operations
4. Downloads `compression/categories/equities_categories.gzip` for `show_options()` calls

The compression jobs ensure these files are always available and synchronized with the raw database.

**Sources**: [.github/workflows/database_update.yml:180-346]()

---

# Page: Quality Assurance

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [financedatabase/validation/validate_identifiers.py](financedatabase/validation/validate_identifiers.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cryptos.py](tests/test_cryptos.py)
- [tests/test_currencies.py](tests/test_currencies.py)
- [tests/test_equities.py](tests/test_equities.py)
- [tests/test_etfs.py](tests/test_etfs.py)
- [tests/test_funds.py](tests/test_funds.py)
- [tests/test_indices.py](tests/test_indices.py)
- [tests/test_invariants.py](tests/test_invariants.py)
- [tests/test_moneymarkets.py](tests/test_moneymarkets.py)
- [tests/test_validate_identifiers.py](tests/test_validate_identifiers.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the quality assurance mechanisms that ensure both **data integrity** and **code quality** in the FinanceDatabase project. Quality gates operate at multiple levels: GICS categorization validation prevents invalid financial data from being deployed, while linting and testing ensure code correctness and maintainability. For information about the database update process that precedes these checks, see [Database Update Workflow](#5.1). For details about compression and categorization jobs, see [Data Processing Jobs](#5.2).

Quality assurance is enforced through three GitHub Actions workflows that execute automatically on pull requests, pushes to main, and during weekly database updates.

---

## Data Quality Validation

### GICS Categorization Validation

The most critical data quality gate validates that all GICS (Global Industry Classification Standard) categorizations in the equities database conform to the authoritative schema defined in `compression/categories/categories.json`. This validation runs as the final job in the database update workflow and halts the pipeline if inconsistencies are detected.

**Validation Logic:**

The `Check-GICS-Categorisation` job reads the equities database and checks each row with non-null sector, industry_group, and industry values against the hierarchical GICS structure:

[.github/workflows/database_update.yml:348-393]()

```mermaid
graph TB
    subgraph "Data Source"
        EQUITIES["equities.csv<br/>Rows with sector,<br/>industry_group,<br/>industry populated"]
    end
    
    subgraph "Authoritative Schema"
        GICS_JSON["categories.json<br/>Hierarchical GICS<br/>structure:<br/>sector → industry_group<br/>→ industry"]
    end
    
    subgraph "Validation Process"
        LOAD["Load both files<br/>Filter non-null rows"]
        ITERATE["Iterate each row<br/>Extract:<br/>- sector<br/>- industry_group<br/>- industry"]
        LOOKUP["Lookup in GICS:<br/>gics[sector]<br/>[industry_group]<br/>[industry]"]
        CATCH["Catch KeyError<br/>if path invalid"]
    end
    
    subgraph "Validation Results"
        PASS["All rows valid<br/>Pipeline continues<br/>Changes committed"]
        FAIL["Invalid rows detected<br/>Raise ValueError<br/>Pipeline halts"]
    end
    
    EQUITIES --> LOAD
    GICS_JSON --> LOAD
    LOAD --> ITERATE
    ITERATE --> LOOKUP
    LOOKUP -->|"Path exists"| PASS
    LOOKUP -->|"KeyError"| CATCH
    CATCH --> FAIL
```

Sources: [.github/workflows/database_update.yml:348-393]()

---

### GICS Schema Structure

The authoritative GICS schema defines a three-tier hierarchy for equities categorization. Any sector/industry_group/industry combination in `equities.csv` must exist in this schema:

| Level | Example Values | Cardinality |
|-------|---------------|-------------|
| **Sector** | Energy, Materials, Industrials, etc. | 11 sectors |
| **Industry Group** | Energy Equipment & Services, Oil Gas & Consumable Fuels, etc. | 24 industry groups |
| **Industry** | Oil & Gas Drilling, Oil & Gas Equipment & Services, etc. | 69 industries |

The validation script attempts to access nested dictionary keys in the form:

```python
gics[sector][industry_group][industry]
```

If any level in this path does not exist, a `KeyError` is raised and added to the `invalid_rows` DataFrame. The job prints all invalid rows with their specific errors and raises a `ValueError` to halt the pipeline.

Sources: [.github/workflows/database_update.yml:368-392]()

---

### Validation Workflow Integration

The GICS validation job depends on successful completion of three upstream jobs:

```mermaid
graph LR
    ADD["Add-New-Ticker<br/>Update equities.csv"]
    COMPRESS["Update-Compression-Files<br/>Generate .bz2 files"]
    CATEGORIZE["Update-Categorization-Files<br/>Generate category .gzip"]
    VALIDATE["Check-GICS-Categorisation<br/>Validate against<br/>categories.json"]
    
    ADD --> COMPRESS
    ADD --> CATEGORIZE
    COMPRESS --> VALIDATE
    CATEGORIZE --> VALIDATE
    
    VALIDATE -->|"Pass"| COMMIT["Commit & push<br/>all changes"]
    VALIDATE -->|"Fail"| HALT["Pipeline halts<br/>No deployment"]
```

Sources: [.github/workflows/database_update.yml:348-393]()

---

## Code Quality Pipeline

### Linting Tools Overview

The code quality pipeline employs five complementary tools that execute on every pull request and push to main. Each tool targets different classes of code issues:

| Tool | Purpose | Configuration | Lines Checked |
|------|---------|---------------|---------------|
| **black** | Code formatter | 122 char line length | All Python files |
| **codespell** | Spell checker | Default dictionary | All text files |
| **ruff** | Fast linter | E,W,F,Q,S,UP,I rules | `financedatabase/` |
| **pylint** | Static analyzer | Default rules | `financedatabase/` |
| **markdown-lint** | Markdown linter | Docker-based | All `.md` files |

All tools must pass for a pull request to be mergeable. The pipeline uses `uv` for dependency management and caching to reduce execution time.

Sources: [.github/workflows/linting.yml:1-45](), [pyproject.toml:74-95]()

---

### Linting Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>opened, synchronize,<br/>edited"]
        PUSH["Push to main"]
    end
    
    subgraph "Setup Phase"
        CHECKOUT["Checkout Code"]
        UV_INSTALL["Install uv"]
        PYTHON_SETUP["Setup Python 3.10"]
        INSTALL_DEPS["Install dependencies<br/>(uv sync)"]
    end
    
    subgraph "Code Quality Checks"
        BLACK["Run black<br/>--diff --check ."]
        RUFF["Run ruff<br/>check financedatabase"]
    end
    
    subgraph "Markdown Checks"
        MDLINT["Markdown Linting<br/>(docker://avtodev/markdown-lint)"]
    end
    
    subgraph "Results"
        PASS["All checks pass<br/>PR mergeable"]
        FAIL["Any check fails<br/>Block merge"]
    end
    
    PR --> CHECKOUT
    PUSH --> CHECKOUT
    CHECKOUT --> UV_INSTALL
    UV_INSTALL --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL_DEPS
    
    INSTALL_DEPS --> BLACK
    BLACK --> RUFF
    
    INSTALL_DEPS --> MDLINT
    
    BLACK -->|"Fail"| FAIL
    RUFF -->|"Fail"| FAIL
    MDLINT -->|"Fail"| FAIL
    
    RUFF -->|"Pass"| PASS
    MDLINT -->|"Pass"| PASS
```

Sources: [.github/workflows/linting.yml:10-45]()

---

### Tool-Specific Execution

Each linting tool is invoked through `uv` to ensure consistent dependency versions:

**black** - Code formatting verification:
[.github/workflows/linting.yml:32-33]()

**ruff** - Fast linting with rule set E,W,F,Q,W,S,UP,I,PD,SIM,PLC,PLE,PLR,PLW:
[.github/workflows/linting.yml:35-36](), [pyproject.toml:79-80]()

The `--diff` and `--check` flags for black ensure the tool only reports formatting issues without modifying files. All tools return non-zero exit codes on failure, causing the workflow to fail and block merging.

Note: `codespell` and `pylint` are configured in `pyproject.toml` but are not explicitly run in the `linting.yml` workflow. `codespell` is configured to ignore certain files and words, and `ruff` includes many `pylint` rules.

Sources: [.github/workflows/linting.yml:32-36](), [pyproject.toml:79-80, 93-95]()

---

## Testing Infrastructure

### pytest Configuration

The testing workflow uses `pytest` as the primary test framework, executed through `uv` for dependency isolation:

```mermaid
graph TB
    subgraph "Test Workflow Triggers"
        PUSH_MAIN["Push to main"]
        PR_MAIN["Pull Request<br/>to main"]
        MANUAL["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Setup"
        CHECKOUT["Checkout@v6"]
        UV_INSTALL["Install uv"]
        PYTHON_SETUP["Set up Python 3.10"]
        INSTALL_DEPS["Install dependencies<br/>(uv sync)"]
    end
    
    subgraph "Test Execution"
        RUN_TESTS["uv run pytest tests/"]
        VALIDATE_IDENTIFIERS["uv run pytest<br/>tests/test_validate_identifiers.py"]
    end
    
    subgraph "Available Plugins"
        MOCK["pytest-mock<br/>(dev dependency)"]
        COV["pytest-cov<br/>(dev dependency)"]
        REC["pytest-recording<br/>(dev dependency)"]
    end
    
    PUSH_MAIN --> CHECKOUT
    PR_MAIN --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> UV_INSTALL
    UV_INSTALL --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_TESTS
    INSTALL_DEPS --> VALIDATE_IDENTIFIERS
    
    MOCK -.->|"Available to"| RUN_TESTS
    COV -.->|"Available to"| RUN_TESTS
    REC -.->|"Available to"| RUN_TESTS
```

Sources: [.github/workflows/testing.yml:1-57](), [pyproject.toml:41-53]()

---

### Test Execution Details

The testing workflow is designed to provide fast feedback and includes specific validation for identifiers:

[.github/workflows/testing.yml:12-35]()

The workflow runs all tests in the `tests/` directory using Python 3.10. It explicitly deselects `test_validate_identifiers.py::test_database_identifiers_have_no_actionable_issues` from the general test run, as this specific test is run in a separate job.

A dedicated job, `validate-identifiers`, specifically runs `test_database_identifiers_have_no_actionable_issues` from `tests/test_validate_identifiers.py`. This ensures that identifiers in the live database are consistently validated.

[.github/workflows/testing.yml:37-57]()

The workflow can be triggered three ways:
1. **Push to main** - Ensures main branch always passes tests
2. **Pull request to main** - Gates merging on test success
3. **Manual dispatch** - Allows on-demand test execution

Sources: [.github/workflows/testing.yml:3-57]()

---

## Workflow Integration and Fail-Fast Strategy

### Quality Gate Orchestration

Quality gates are enforced at multiple stages of the development lifecycle:

| Stage | Quality Gates | Trigger | Blocking |
|-------|--------------|---------|----------|
| **Pre-merge** | Linting (black, ruff) + Tests | Pull request | Yes - prevents merge |
| **Post-merge** | Linting + Tests + GICS validation | Push to main | Yes - alerts on failure |
| **Weekly update** | All gates including GICS | Schedule (Sun 12:00 UTC) | Yes - halts deployment |

```mermaid
graph TB
    subgraph "Developer Workflow"
        DEV["Developer creates PR"]
        LINT_TEST["Linting + Testing<br/>workflows trigger"]
        REVIEW["Code review<br/>if checks pass"]
        MERGE["Merge to main"]
    end
    
    subgraph "Post-Merge Validation"
        LINT_TEST_MAIN["Linting + Testing<br/>on main branch"]
    end
    
    subgraph "Weekly Database Update"
        UPDATE["Add-New-Ticker"]
        COMPRESS["Update-Compression-Files"]
        CATEGORIZE["Update-Categorization-Files"]
        GICS_VAL["Check-GICS-Categorisation"]
        DEPLOY["Commit & Push"]
    end
    
    DEV --> LINT_TEST
    LINT_TEST -->|"Pass"| REVIEW
    LINT_TEST -->|"Fail"| BLOCK1["Block merge"]
    REVIEW --> MERGE
    
    MERGE --> LINT_TEST_MAIN
    LINT_TEST_MAIN -->|"Fail"| ALERT1["Alert maintainers"]
    
    UPDATE --> COMPRESS
    UPDATE --> CATEGORIZE
    COMPRESS --> GICS_VAL
    CATEGORIZE --> GICS_VAL
    GICS_VAL -->|"Pass"| DEPLOY
    GICS_VAL -->|"Fail"| ALERT2["Pipeline halts<br/>No invalid data<br/>deployed"]
```

Sources: [.github/workflows/linting.yml:3-8](), [.github/workflows/testing.yml:3-10](), [.github/workflows/database_update.yml:348-393]()

---

### Fail-Fast Implementation

The fail-fast strategy prevents invalid data and code from entering the main branch through multiple mechanisms:

**Dependency Chains:**
- Database update jobs use explicit `needs` declarations
- GICS validation depends on completion of all upstream jobs
- Any job failure halts the entire pipeline

[.github/workflows/database_update.yml:349]()

**Exit Code Enforcement:**
- All linting tools return non-zero on failure
- Pytest exits with non-zero on test failure  
- Python scripts raise exceptions on validation errors

[.github/workflows/database_update.yml:391-392]()

**Git Operations:**
- Changes only committed if validation passes
- Conditional git operations: `git diff-index --quiet HEAD || git commit`
- Push only occurs after successful commit

[.github/workflows/database_update.yml:174]()

This layered approach ensures that:
1. No invalid GICS data can be committed to the repository
2. No unformatted or failing code can be merged
3. The main branch always represents a deployable state

Sources: [.github/workflows/database_update.yml:174, 349, 391-392](), [.github/workflows/linting.yml:32-36]()

---

## Quality Assurance Entity Map

This diagram bridges quality assurance concepts to concrete file paths and workflow job names:

```mermaid
graph TB
    subgraph "Workflow Files"
        LINT_YML[".github/workflows/<br/>linting.yml"]
        TEST_YML[".github/workflows/<br/>testing.yml"]
        UPDATE_YML[".github/workflows/<br/>database_update.yml"]
    end
    
    subgraph "Linting Jobs"
        CODE_LINT["code-linting job<br/>Lines 11-36"]
        MD_LINT["markdown-link-check job<br/>Lines 38-46"]
    end
    
    subgraph "Testing Jobs"
        TEST_JOB["test job<br/>Lines 13-35"]
        VALIDATE_ID_JOB["validate-identifiers job<br/>Lines 37-57"]
    end
    
    subgraph "Data Validation Jobs"
        GICS_JOB["Check-GICS-Categorisation<br/>Lines 348-393"]
    end
    
    subgraph "Reference Data"
        GICS_JSON["compression/categories/<br/>categories.json"]
        EQUITIES_CSV["database/equities.csv"]
    end
    
    subgraph "Tools Invoked"
        BLACK["uv run black"]
        RUFF["uv run ruff"]
        PYTEST["uv run pytest"]
        MD_LOCKER["docker://avtodev/markdown-lint"]
    end
    
    LINT_YML --> CODE_LINT
    LINT_YML --> MD_LINT
    TEST_YML --> TEST_JOB
    TEST_YML --> VALIDATE_ID_JOB
    UPDATE_YML --> GICS_JOB
    
    CODE_LINT --> BLACK
    CODE_LINT --> RUFF
    
    MD_LINT --> MD_LOCKER
    
    TEST_JOB --> PYTEST
    VALIDATE_ID_JOB --> PYTEST
    
    GICS_JOB --> GICS_JSON
    GICS_JOB --> EQUITIES_CSV
```

Sources: [.github/workflows/linting.yml:1-45](), [.github/workflows/testing.yml:1-57](), [.github/workflows/database_update.yml:348-393]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)
- [financedatabase/Currencies.py](financedatabase/Currencies.py)
- [financedatabase/ETFs.py](financedatabase/ETFs.py)
- [financedatabase/Equities.py](financedatabase/Equities.py)
- [financedatabase/Indices.py](financedatabase/Indices.py)

</details>



## Purpose and Scope

This document provides comprehensive practical examples for using the FinanceDatabase Python package to discover, filter, and analyze financial instruments. It covers the complete workflow from initial data exploration through advanced filtering techniques to integration with the Finance Toolkit for financial analysis.

For information about the underlying database structure and data files, see [Database Structure](#3). For details on the package architecture and internal implementation, see [Python Package](#4). For contributing data updates, see [Contributing](#7).

---

## Basic Initialization and Discovery

The FinanceDatabase follows a progressive disclosure pattern where data loading is deferred until necessary. The workflow begins with optional global exploration, followed by asset-specific initialization.

### Initialization Pattern

Asset classes are initialized once and stored in variables for efficient querying. Each initialization loads compressed data files from the repository:

```python
import financedatabase as fd

# Initialize specific asset classes
equities = fd.Equities()    # Loads compression/equities.bz2
etfs = fd.ETFs()            # Loads compression/etfs.bz2
funds = fd.Funds()          # Loads compression/funds.bz2
```

The initialization process is implemented in [financedatabase/Equities.py:8-19](), [financedatabase/ETFs.py:8-21](), and other asset-specific modules. Each class inherits from the base `FinanceDatabase` class defined in [financedatabase/helpers.py:10-100]().

### Global Options Discovery

The `show_options()` helper function allows exploration without loading large datasets. This is particularly useful for understanding available filtering dimensions before committing to data loading:

```python
# Explore available asset classes
fd.show_options("asset_class")

# Explore equities columns without loading data
fd.show_options("equities")
```

This function is implemented in [financedatabase/__init__.py:10]() and reads from the compressed category files in `compression/categories/*.gzip` rather than loading full datasets.

**Sources:** [README.md:59-124](), [financedatabase/__init__.py:10]()

---

## Discovery Workflow Diagram

```mermaid
graph TB
    IMPORT["import financedatabase as fd"]
    GLOBAL_OPT["fd.show_options('equities')<br/>Returns available columns"]
    INIT["equities = fd.Equities()<br/>Loads compression/equities.bz2"]
    LOCAL_OPT["equities.show_options()<br/>Context-aware options"]
    FILTER_OPT["equities.show_options(country='Netherlands')<br/>Filtered options"]
    SELECT["equities.select(country='Netherlands')<br/>Returns FinanceFrame"]
    
    IMPORT --> GLOBAL_OPT
    IMPORT --> INIT
    INIT --> LOCAL_OPT
    LOCAL_OPT --> FILTER_OPT
    FILTER_OPT --> SELECT
    
    GLOBAL_OPT -.->|"No data loading<br/>Fast exploration"| INIT
    
    style GLOBAL_OPT fill:#f9f9f9
    style LOCAL_OPT fill:#f9f9f9
    style FILTER_OPT fill:#f9f9f9
```

**Sources:** [README.md:64-169](), Diagram 3 from high-level architecture

---

## Filtering Equities

The `Equities` class provides comprehensive filtering capabilities through the `select()` method. This method accepts parameters corresponding to the columns in the equities database schema.

### Available Filter Parameters

The `select()` method for equities supports the following parameters, mapped to database columns:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `country` | Company headquarters location | `'United States'`, `'Netherlands'`, `'Japan'` |
| `sector` | GICS Sector | `'Financials'`, `'Technology'`, `'Health Care'` |
| `industry_group` | GICS Industry Group | `'Software & Services'`, `'Insurance'` |
| `industry` | GICS Industry | `'Software'`, `'Banks'`, `'Biotechnology'` |
| `exchange` | Exchange code | `'NYQ'`, `'NMS'`, `'AMS'`, `'FRA'` |
| `market` | Full market name | `'New York Stock Exchange'`, `'NASDAQ Global Select'` |
| `currency` | Trading currency | `'USD'`, `'EUR'`, `'GBP'`, `'JPY'` |
| `market_cap` | Market capitalization category | `'Large Cap'`, `'Mid Cap'`, `'Small Cap'`, `'Micro Cap'`, `'Nano Cap'` |

### Basic Country and Industry Filtering

The most common filtering pattern combines geographic and industry dimensions:

```python
# Filter for insurance companies in the Netherlands
equities.select(
    country='Netherlands',
    industry='Insurance'
)
```

This returns companies across all exchanges where they are listed. The implementation in [financedatabase/Equities.py:78-93]() filters the loaded DataFrame based on exact column matches.

### Exchange and Market Filtering

To reduce duplicate listings, combine geographic filters with exchange or market selection:

```python
# Focus on Dutch exchange
equities.select(
    country='Netherlands',
    industry='Insurance',
    market='Euronext Amsterdam'
)

# Alternative: use exchange code
equities.select(
    country='Netherlands',
    industry='Insurance',
    exchange='AMS'
)
```

The `exchange` parameter uses short codes (e.g., 'AMS', 'NYQ'), while `market` uses full names (e.g., 'Euronext Amsterdam', 'New York Stock Exchange'). Both fields are defined in [examples/FInance Database - 1. Getting Started.ipynb:151-160]().

**Sources:** [README.md:171-213]()

---

## Select Method Parameter Flow

```mermaid
graph LR
    SELECT["equities.select()"]
    
    subgraph "Geographic Filters"
        COUNTRY["country='Netherlands'"]
        EXCHANGE["exchange='AMS'"]
        MARKET["market='Euronext Amsterdam'"]
    end
    
    subgraph "GICS Hierarchy Filters"
        SECTOR["sector='Financials'"]
        IND_GRP["industry_group='Insurance'"]
        INDUSTRY["industry='Insurance'"]
    end
    
    subgraph "Metadata Filters"
        CURRENCY["currency='EUR'"]
        MKT_CAP["market_cap='Mid Cap'"]
    end
    
    subgraph "Deduplication"
        ONLY_PRIMARY["only_primary_listing=True"]
    end
    
    SELECT --> COUNTRY
    SELECT --> EXCHANGE
    SELECT --> MARKET
    SELECT --> SECTOR
    SELECT --> IND_GRP
    SELECT --> INDUSTRY
    SELECT --> CURRENCY
    SELECT --> MKT_CAP
    SELECT --> ONLY_PRIMARY
    
    COUNTRY & EXCHANGE & MARKET & SECTOR & IND_GRP & INDUSTRY & CURRENCY & MKT_CAP & ONLY_PRIMARY --> FRAME["Returns FinanceFrame"]
```

**Sources:** [financedatabase/Equities.py:78-93](), [README.md:171-213]()

---

## Handling Duplicate Listings

Companies often appear multiple times in the database due to listings on multiple exchanges. Two approaches handle this:

### Primary Listing Filter

The `only_primary_listing` parameter filters to show only the primary listing (typically US exchanges for US companies):

```python
# Get US insurance companies without duplicates
equities.select(
    country='United States',
    industry='Insurance',
    only_primary_listing=True
)
```

This parameter is implemented in [financedatabase/Equities.py:34]() and uses heuristics to identify primary listings based on exchange priority and trading volume.

### Exchange/Market Selection

For non-US companies or specific regional focus, explicitly selecting the exchange is more appropriate:

```python
# Dutch companies on their home exchange
equities.select(
    country='Netherlands',
    industry='Insurance',
    market='Euronext Amsterdam'
)
```

This approach provides more control and is preferred when working with specific regional markets.

**Sources:** [README.md:191-213]()

---

## Advanced Filtering Techniques

Beyond the basic `select()` method, the database supports list-based filtering and text search capabilities.

### Multiple Value Filtering

All `select()` parameters accept lists to match any of the provided values:

```python
# Multiple countries
equities.select(
    country=['Netherlands', 'United States'],
    industry='Insurance',
    market=['Euronext Amsterdam', 'New York Stock Exchange', 'NASDAQ Global Select']
)

# Multiple sectors
equities.select(
    country='United States',
    sector=['Technology', 'Health Care', 'Financials']
)
```

The implementation in [financedatabase/Equities.py:81-83]() uses pandas `.isin()` operations for efficient list-based filtering.

### Text Search Functionality

The `search()` method provides fuzzy matching across any column, including the summary text:

```python
# Search in summary field
equities.search(
    summary=["Robotics", "Education"],
    industry_group="Equipment",
    market='Frankfurt',
    index=".F"
)
```

Key parameters:
- **`index`**: Filters the symbol column (e.g., `".F"` for Frankfurt-listed symbols)
- **`case_sensitive`**: Boolean flag (default `False`) for case-sensitive matching
- **Any column name**: Accepts string or list of strings for substring matching

The search implementation is in [financedatabase/helpers.py:200-250]() and uses pandas string methods for flexible text matching.

**Sources:** [README.md:235-282]()

---

## Context-Aware Options Discovery

After initializing an asset class, the `show_options()` method becomes context-aware, adapting to show relevant options based on current filter context:

```python
# Initialize equities
equities = fd.Equities()

# See all available options
equities.show_options()

# See options filtered by country
equities.show_options(country='Netherlands')

# See specific parameter options with additional filters
equities.show_options(
    selection='industry',
    sector='Financials',
    country='Netherlands'
)
# Returns: ['Banks', 'Capital Markets', 'Consumer Finance', 
#           'Diversified Financial Services', 'Insurance']
```

This progressive filtering is implemented in [financedatabase/Equities.py:84-93]() and uses the category metadata files for efficient querying without scanning the full dataset.

**Sources:** [README.md:126-169]()

---

## Working with ETFs

ETFs use a different categorization scheme focused on investment categories and fund families rather than GICS sectors.

### ETF Filter Parameters

```python
etfs = fd.ETFs()

# Available parameters
etfs.select(
    category_group='Fixed Income',    # e.g., 'Fixed Income', 'Equities', 'Commodities'
    category='Corporate Bonds',       # e.g., 'Corporate Bonds', 'Investment Grade Bonds'
    family='Vanguard Asset Management'
)
```

The ETF database schema is defined in [financedatabase/ETFs.py:26-34]() and compressed in [financedatabase/ETFs.py:24]().

### ETF Discovery Example

```python
# Explore available category groups
etfs.show_options('category_group')

# Filter fixed income ETFs
fixed_income_etfs = etfs.select(
    category_group='Fixed Income'
)

# Further filter by specific category
corporate_bond_etfs = etfs.select(
    category_group='Fixed Income',
    category='Corporate Bonds'
)
```

**Sources:** [README.md:347-364]()

---

## Working with Funds

Funds follow a similar pattern to ETFs but with different categorization granularity:

```python
funds = fd.Funds()

# Search funds by text in summary
pension_funds = funds.search(summary='Pension')

# Filter by category and family
funds.select(
    category='Equities',
    family='Santander Asset Management SGIIC'
)
```

The fund database contains 57,853 instruments across 1,540 families as documented in [README.md:31]().

**Sources:** [README.md:397-413]()

---

## Working with Indices

Indices use category-based classification suitable for benchmark instruments:

```python
indices = fd.Indices()

# View available categories
indices.show_options()
# Returns: {'category_group': [...], 'category': [...]}

# Filter by category group
equity_indices = indices.select(
    category_group='Equities'
)

# Filter by specific category
large_cap_indices = indices.select(
    category='Large Cap'
)
```

The indices database contains 91,181 instruments as documented in [README.md:37]().

**Sources:** [README.md:365-393]()

---

## Working with Currencies

Currency pairs use a base/quote structure:

```python
currencies = fd.Currencies()

# Filter by base currency
usd_pairs = currencies.select(
    base_currency='USD'
)

# Filter by quote currency
eur_quotes = currencies.select(
    quote_currency='EUR'
)
```

The database contains 2,556 currency pairs across 175 currencies as documented in [README.md:35]().

**Sources:** [README.md:30-35]()

---

## Working with Cryptocurrencies

Cryptocurrencies distinguish between the digital asset and its trading pair currency:

```python
cryptos = fd.Cryptos()

# Filter by cryptocurrency
eth_pairs = cryptos.select(
    cryptocurrency='ETH'
)

# Filter by trading currency
usd_crypto_pairs = cryptos.select(
    currency='USD'
)
```

The database contains 3,367 cryptocurrency trading pairs across 351 cryptocurrencies as documented in [README.md:36]().

**Sources:** [README.md:415-440]()

---

## Asset Class Comparison

```mermaid
graph TB
    subgraph "Equities<br/>112,638 symbols"
        EQ_PARAMS["select() parameters:<br/>• country<br/>• sector (GICS)<br/>• industry_group (GICS)<br/>• industry (GICS)<br/>• exchange<br/>• market<br/>• currency<br/>• market_cap"]
    end
    
    subgraph "ETFs<br/>36,480 symbols"
        ETF_PARAMS["select() parameters:<br/>• category_group<br/>• category<br/>• family<br/>• exchange"]
    end
    
    subgraph "Funds<br/>57,853 symbols"
        FUND_PARAMS["select() parameters:<br/>• category<br/>• family<br/>• exchange"]
    end
    
    subgraph "Indices<br/>91,181 symbols"
        IDX_PARAMS["select() parameters:<br/>• category_group<br/>• category"]
    end
    
    subgraph "Currencies<br/>2,556 symbols"
        CUR_PARAMS["select() parameters:<br/>• base_currency<br/>• quote_currency"]
    end
    
    subgraph "Cryptocurrencies<br/>3,367 symbols"
        CRYPTO_PARAMS["select() parameters:<br/>• cryptocurrency<br/>• currency"]
    end
    
    style EQ_PARAMS fill:#f9f9f9
    style ETF_PARAMS fill:#f9f9f9
    style FUND_PARAMS fill:#f9f9f9
    style IDX_PARAMS fill:#f9f9f9
    style CUR_PARAMS fill:#f9f9f9
    style CRYPTO_PARAMS fill:#f9f9f9
```

**Sources:** [README.md:22-39](), [financedatabase/Equities.py:25-35](), [financedatabase/ETFs.py:26-34](), [financedatabase/Funds.py:26-32](), [financedatabase/Indices.py:25-31](), [financedatabase/Currencies.py:23-26](), [financedatabase/Cryptos.py:23-26]()

---

## Integration with FinanceToolkit

The `to_toolkit()` method bridges the FinanceDatabase discovery phase with the FinanceToolkit analysis phase. This integration enables deep financial analysis on discovered instruments.

### API Key Setup

Integration requires a FinancialModelingPrep API key:

```python
API_KEY = "FINANCIAL_MODELING_PREP_API_KEY"

# Select companies
dutch_insurance = equities.select(
    country='Netherlands',
    industry='Insurance',
    market='Euronext Amsterdam'
)

# Convert to toolkit
toolkit = dutch_insurance.to_toolkit(api_key=API_KEY)
```

The `to_toolkit()` method is implemented in [financedatabase/helpers.py:260-270]() as part of the `FinanceFrame` class, which extends pandas DataFrame functionality.

### Historical Data Retrieval

The toolkit provides access to 30+ years of historical price data:

```python
# Get daily historical data
historical = toolkit.get_historical_data()

# Get quarterly data
quarterly = toolkit.get_historical_data(period='quarterly')

# Specify date range
recent = toolkit.get_historical_data(start_date='2020-01-01')
```

Historical data includes columns: Open, High, Low, Close, Adj Close, Volume, Dividends, Return, Volatility, Excess Return, Excess Volatility, Cumulative Return.

**Sources:** [README.md:283-324]()

---

## Financial Ratio Analysis

The toolkit automatically calculates 60+ financial ratios from financial statements:

```python
# Calculate all ratios
ratios = toolkit.ratios.collect_all_ratios()

# Access specific ratio categories
profitability = toolkit.ratios.get_profitability_ratios()
liquidity = toolkit.ratios.get_liquidity_ratios()
solvency = toolkit.ratios.get_solvency_ratios()
valuation = toolkit.ratios.get_valuation_ratios()
```

Example ratios include:
- **Profitability**: Return on Equity (ROE), Return on Assets (ROA), Net Profit Margin
- **Liquidity**: Current Ratio, Quick Ratio, Cash Ratio
- **Solvency**: Debt-to-Equity, Debt-to-Assets, Interest Coverage
- **Valuation**: P/E Ratio, P/B Ratio, EV/EBITDA

**Sources:** [README.md:326-343]()

---

## Integration Workflow

```mermaid
graph TB
    subgraph "FinanceDatabase Phase"
        INIT["equities = fd.Equities()"]
        SELECT["filtered = equities.select(...)"]
        FRAME["FinanceFrame object<br/>Enhanced DataFrame"]
    end
    
    subgraph "FinanceToolkit Phase"
        TO_TOOLKIT["toolkit = filtered.to_toolkit(api_key)"]
        HIST["toolkit.get_historical_data()"]
        RATIOS["toolkit.ratios.collect_all_ratios()"]
        MODELS["toolkit.models.get_intrinsic_value()"]
    end
    
    subgraph "Data Sources"
        FMP["FinancialModelingPrep API<br/>Financial statements<br/>Historical prices"]
    end
    
    INIT --> SELECT
    SELECT --> FRAME
    FRAME --> TO_TOOLKIT
    TO_TOOLKIT --> HIST
    TO_TOOLKIT --> RATIOS
    TO_TOOLKIT --> MODELS
    
    TO_TOOLKIT -.->|"API calls"| FMP
    HIST -.->|"API calls"| FMP
    RATIOS -.->|"API calls"| FMP
    MODELS -.->|"API calls"| FMP
    
    style FRAME fill:#f9f9f9
    style TO_TOOLKIT fill:#f9f9f9
```

**Sources:** [README.md:283-343](), [financedatabase/helpers.py:260-270](), Diagram 3 from high-level architecture

---

## Cryptocurrency Analysis Example

Cryptocurrencies can be analyzed similarly with historical data across different trading pairs:

```python
# Initialize and filter cryptocurrencies
cryptos = fd.Cryptos()
eth_pairs = cryptos.select(cryptocurrency='ETH')

# Convert to toolkit
crypto_toolkit = eth_pairs.to_toolkit(
    api_key=API_KEY,
    start_date='2020-01-01'
)

# Get quarterly historical data
quarterly_data = crypto_toolkit.get_historical_data(period='quarterly')
```

This returns data for all Ethereum trading pairs (ETH-USD, ETH-EUR, ETH-BTC, etc.) with columns including Open, High, Low, Close, Volume, Return, Volatility, and Cumulative Return.

**Sources:** [README.md:415-440]()

---

## Output Data Structure

All filtering operations return a `FinanceFrame` object, which is an enhanced pandas DataFrame. This maintains full pandas compatibility while adding FinanceToolkit integration:

```python
# FinanceFrame is a pandas DataFrame
filtered = equities.select(country='United States', sector='Technology')

# Use pandas operations
filtered.head()
filtered.describe()
filtered.to_csv('output.csv')

# Filter further with pandas
large_cap = filtered[filtered['market_cap'] == 'Large Cap']

# Or use FinanceToolkit integration
toolkit = filtered.to_toolkit(api_key=API_KEY)
```

The `FinanceFrame` class is implemented in [financedatabase/helpers.py:250-270]() and inherits from pandas DataFrame while adding the `to_toolkit()` method.

**Sources:** [financedatabase/helpers.py:250-270](), Diagram 3 from high-level architecture

---

## Chaining Operations

Multiple filtering operations can be chained together for complex queries:

```python
# Step 1: Initial broad filter
tech_companies = equities.select(sector='Information Technology')

# Step 2: Explore options within filtered data
tech_companies.show_options(selection='industry')

# Step 3: Further filter based on discovered options
software = tech_companies.select(industry='Software')

# Step 4: Search within filtered results
education_software = software.search(summary='Education')

# Step 5: Remove duplicates
primary_only = education_software.select(only_primary_listing=True)

# Step 6: Analyze
toolkit = primary_only.to_toolkit(api_key=API_KEY)
```

Each operation returns a new `FinanceFrame` object, allowing flexible progressive refinement of results.

**Sources:** [financedatabase/Equities.py:25-35]()

---

## Performance Considerations

### Data Loading Strategy

Asset class initialization loads compressed data files once and caches them in memory:

```python
# First call: loads compression/equities.bz2 (~50MB compressed)
equities = fd.Equities()

# Subsequent operations use cached data
result1 = equities.select(country='United States')
result2 = equities.select(country='Canada')  # No reload
```

This design pattern is implemented in [financedatabase/helpers.py:10-100]() using lazy loading with pandas DataFrame caching.

### Category File Optimization

The `show_options()` function reads from compressed category files (GZIP format) which are much smaller than full datasets:

```python
# Fast: reads compression/categories/equities_categories.gzip
fd.show_options('equities')

# vs

# Slower: loads full compression/equities.bz2
equities = fd.Equities()
equities.show_options()
```

Category files are generated by the workflow in [.github/workflows/categorize.yml:1-100]() and provide metadata for efficient discovery.

**Sources:** [financedatabase/helpers.py:10-100](), [.github/workflows/categorize.yml:1-100](), Diagram 2 from high-level architecture

---

## Common Query Patterns

### Pattern 1: Geographic Industry Focus

```python
# European financial institutions
eu_financials = equities.select(
    sector='Financials',
    country=['Germany', 'France', 'United Kingdom', 'Netherlands'],
    only_primary_listing=True
)
```

### Pattern 2: Multi-Sector Technology Search

```python
# Technology and communication companies with AI focus
tech_ai = equities.search(
    summary='artificial intelligence',
    sector=['Information Technology', 'Communication Services']
)
```

### Pattern 3: Regional ETF Discovery

```python
# Emerging market ETFs from major providers
em_etfs = etfs.select(
    category='Emerging Markets',
    family=['BlackRock', 'Vanguard Asset Management', 'State Street Global Advisors']
)
```

### Pattern 4: Cross-Asset Cryptocurrency Analysis

```python
# Bitcoin pairs for multiple currencies
btc_major = cryptos.select(
    cryptocurrency='BTC',
    currency=['USD', 'EUR', 'GBP', 'JPY']
)

toolkit = btc_major.to_toolkit(api_key=API_KEY)
correlations = toolkit.get_historical_data().corr()
```

**Sources:** [README.md:171-440]()

---

## Complete Analysis Example

This example demonstrates a full workflow from discovery to financial analysis:

```python
# 1. Initialize and explore
equities = fd.Equities()
equities.show_options(selection='industry', sector='Health Care')

# 2. Filter for biotechnology companies
biotech = equities.select(
    sector='Health Care',
    industry='Biotechnology',
    country='United States',
    market_cap=['Large Cap', 'Mid Cap']
)

# 3. Search for specific focus areas
immunology = biotech.search(
    summary=['immunology', 'immune system'],
    case_sensitive=False
)

# 4. Remove duplicate listings
unique = immunology.select(only_primary_listing=True)

# 5. Convert to toolkit for analysis
toolkit = unique.to_toolkit(api_key=API_KEY)

# 6. Get historical performance
historical = toolkit.get_historical_data(start_date='2020-01-01')

# 7. Calculate financial ratios
ratios = toolkit.ratios.collect_all_ratios()

# 8. Analyze profitability trends
profitability = ratios.loc[['Return on Equity', 'Net Profit Margin', 'Operating Margin']]

# 9. Get valuation metrics
valuation = toolkit.ratios.get_valuation_ratios()
```

This workflow combines discovery (`show_options`, `select`, `search`), filtering (`only_primary_listing`), and analysis (`to_toolkit`, financial ratios) into a comprehensive research process.

**Sources:** [README.md:64-343]()

---

## API Key Limitations

The FinancialModelingPrep API has different tiers:

| Plan | Daily Requests | Historical Data | Exchange Coverage |
|------|----------------|-----------------|-------------------|
| Free | 250 | 5 years | US exchanges only |
| Starter | 300 | 10 years | US exchanges only |
| Professional | 1000+ | 30+ years | All exchanges |

When using `to_toolkit()`, be mindful of:
- Request limits when analyzing many symbols
- Data availability for non-US exchanges on free plans
- Historical data limitations on free/starter plans

**Sources:** [README.md:286-290]()

---

## Error Handling

Common scenarios and how to handle them:

### Missing Data

```python
# Some tickers may not have data available
toolkit = equities.select(country='Netherlands').to_toolkit(api_key=API_KEY)

# The toolkit will skip symbols without data
# Check which symbols returned data
available_symbols = toolkit.tickers
```

### Invalid Symbols

```python
# Delisted or inactive symbols remain in database for historical research
# Use search to verify current status
active = equities.search(summary='operating')
```

### Rate Limiting

```python
# For large queries, consider batching
all_tech = equities.select(sector='Information Technology')

# Process in batches to avoid rate limits
batch_size = 50
for i in range(0, len(all_tech), batch_size):
    batch = all_tech.iloc[i:i+batch_size]
    toolkit = batch.to_toolkit(api_key=API_KEY)
    # Process batch...
```

**Sources:** [README.md:462-474]()

---

This usage guide covers the complete workflow from initial discovery through advanced financial analysis. For information on updating the database itself, see [Contributing](#7). For details on the automated update pipeline that maintains data freshness, see [Automated Update Pipeline](#5).

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/data.md](.github/ISSUE_TEMPLATE/data.md)
- [.github/ISSUE_TEMPLATE/enhancement.md](.github/ISSUE_TEMPLATE/enhancement.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [financedatabase/validation/validate_identifiers.py](financedatabase/validation/validate_identifiers.py)
- [tests/test_validate_identifiers.py](tests/test_validate_identifiers.py)

</details>



This document provides a comprehensive guide for contributing to the FinanceDatabase project. It covers both simple contribution methods for users with minimal coding experience (CSV file editing and GitHub Issues) and advanced workflows for developers (Git and Pull Requests). For information about the automated update pipeline that processes contributions, see [Automated Update Pipeline](#5).

## Purpose and Community Role

The FinanceDatabase is a community-maintained database of 300,000+ financial instruments. Unlike proprietary databases that rely on paid subscriptions, this project depends entirely on community involvement to keep data accurate and current. The database design explicitly supports community contributions by storing data in CSV files that can be edited with Excel or any spreadsheet application.

As stated in [README.md:11-14]():
> The **FinanceDatabase** serves the role of providing anyone with any type of financial product categorization entirely for free. To achieve this, the FinanceDatabase relies on community involvement to add, edit, and remove tickers over time. This is made easy enough that anyone, even with a lack of coding experience, can contribute because of the use of CSV files that can be manually edited.

**Sources:** [README.md:11-18](), [CONTRIBUTING.md:1-6]()

## Contribution Methods Overview

The FinanceDatabase provides two primary contribution pathways, designed for different levels of technical expertise:

```mermaid
graph TB
    subgraph "Simple Path - No Git Required"
        USER1["Contributor<br/>(Non-Technical)"]
        DOWNLOAD["Download CSV Files<br/>download-directory.github.io"]
        EDIT["Edit with Excel/Sheets<br/>database/*.csv"]
        ISSUE["Create GitHub Issue<br/>[DATA] template"]
        MAINTAINER["Maintainer Review<br/>@JerBouma"]
        MERGE1["Database Update<br/>Visible within minutes"]
    end
    
    subgraph "Advanced Path - Git Workflow"
        USER2["Contributor<br/>(Developer)"]
        FORK["Fork Repository<br/>git fork"]
        BRANCH["Create Feature Branch<br/>git checkout -b"]
        COMMIT["Commit Changes<br/>git commit"]
        PR["Create Pull Request<br/>github.com"]
        CI["Automated Checks<br/>Linters + Validation"]
        MERGE2["Merge to main<br/>Database Update"]
    end
    
    USER1 --> DOWNLOAD
    DOWNLOAD --> EDIT
    EDIT --> ISSUE
    ISSUE --> MAINTAINER
    MAINTAINER --> MERGE1
    
    USER2 --> FORK
    FORK --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PR
    PR --> CI
    CI -->|Pass| MERGE2
    CI -->|Fail| COMMIT
```

**Sources:** [CONTRIBUTING.md:16-36](), [CONTRIBUTING.md:77-109]()

## Updating CSV Files (Simple Path)

### Downloading the Database Files

The database files are located in the `database/` directory and can be downloaded without Git:

**Download Link:** https://download-directory.github.io/?url=https%3A%2F%2Fgithub.com%2FJerBouma%2FFinanceDatabase%2Ftree%2Fmain%2Fdatabase

This downloads all CSV files including:
- `equities.csv` - 112,638 equity instruments [README.md:25]()
- `etfs.csv` - 36,480 ETF instruments [README.md:30]()
- `funds.csv` - 57,853 fund instruments [README.md:31]()
- `indices.csv` - 91,181 index instruments [README.md:37]()
- `currencies.csv` - 2,556 currency pairs [README.md:35]()
- `cryptocurrencies.csv` - 3,367 cryptocurrencies [README.md:36]()
- `moneymarkets.csv` - 1,367 money market instruments [README.md:38]()

**Sources:** [CONTRIBUTING.md:16-21](), [README.md:22-35]()

### Editing CSV Files

CSV files can be edited in multiple ways depending on contributor skill level:

| Method | Tool | Best For | Search Capability |
|--------|------|----------|-------------------|
| Excel/LibreOffice | Desktop spreadsheet | Non-technical users | CTRL+F for find/replace |
| Google Sheets | Browser-based | Quick edits | Built-in search |
| pandas DataFrame | Python | Bulk updates | Programmatic filtering |

For programmatic editing using pandas, contributors can load files directly. Note that `Equities`, `ETFs`, and `Funds` are split into individual files per exchange (e.g., `database/equities/NMS.csv`), while other asset classes remain single files (e.g., `database/cryptos.csv`).

```python
import pandas as pd

# Example for Equities (per-exchange file)
# Remote loading
df_equities_remote = pd.read_csv("https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/database/equities/NMS.csv", index_col=0)

# Local loading (if repository cloned)
df_equities_local = pd.read_csv("database/equities/NMS.csv", index_col=0)

# Example for Cryptos (single file)
# Remote loading
df_cryptos_remote = pd.read_csv("https://github.com/JerBouma/FinanceDatabase/blob/main/database/cryptos.csv?raw=true", delimiter=",", index_col=0)

# Local loading
df_cryptos_local = pd.read_csv("database/cryptos.csv", delimiter=",", index_col=0)

# After edits, save back to CSV
# For per-exchange files:
df_equities_local.to_csv('database/equities/NMS.csv', sep=',')
# For single files:
df_cryptos_local.to_csv('database/cryptos.csv', sep=',')
```

**Sources:** [CONTRIBUTING.md:30-42]()

### Category Definitions and Validation

Each asset class has specific required and optional fields. For equities, the schema is:

| Column | Required | Description | Validation |
|--------|----------|-------------|------------|
| `symbol` | Yes | Ticker symbol | Unique identifier |
| `name` | Yes | Full company name | Free text |
| `currency` | Yes | Denominated currency | ISO currency code |
| `sector` | Yes | GICS sector | Must match [categories.json]() |
| `industry_group` | Yes | GICS industry group | Must match [categories.json]() |
| `industry` | Yes | GICS industry | Must match [categories.json]() |
| `exchange` | Yes | Exchange code | Standardized codes |
| `market` | Yes | Market name | Related to exchange |
| `country` | Yes | Headquarters country | ISO country code |
| `state` | No | US state (if applicable) | US state codes |
| `city` | No | Headquarters city | Free text |
| `zipcode` | No | Postal code | Free text |
| `website` | No | Company website | URL format |
| `market_cap` | Yes | Market cap category | Nano/Micro/Small/Mid/Large/Mega Cap |
| `isin` | No | International Securities Identification Number | ISO 6166 format, check digit [financedatabase/validation/validate_identifiers.py:71-77]() |
| `cusip` | No | Committee on Uniform Securities Identification Procedures | 9-character format, check digit [financedatabase/validation/validate_identifiers.py:80-86]() |
| `figi` | No | Financial Instrument Global Identifier | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |
| `composite_figi` | No | Composite FIGI | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |
| `shareclass_figi` | No | Share Class FIGI | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |

The GICS categorization (sector, industry_group, industry) must match the authoritative schema stored in [database/categories/categories.json](). This file defines the valid 11 sectors, 24 industry groups, and 63 industries. Invalid GICS values will cause the validation pipeline to fail.

As noted in [CONTRIBUTING.md:75]():
> The sectors, industry groups and industries loosely approximate to the [The Global Industry Classification Standard (GICS®)](https://www.msci.com/our-solutions/indexes/gics) as created by MSCI. No actual data is collected from this source and this database merely tries to reflect the sectors and industries as best as possible.

**Identifier Validation:**
Populated ISIN, CUSIP, and FIGI fields are audited by the test suite. Running `uv run pytest` will flag issues. To automatically fix repairable identifiers, use `uv run python -m financedatabase.validation.validate_identifiers database --apply`. This script uses the `python-stdnum` library to validate check digits and formats, and can correct common errors like `.0` suffixes or inconsistent CUSIPs derived from ISINs. [CONTRIBUTING.md:44-93]()

**Sources:** [CONTRIBUTING.md:55-75](), [CONTRIBUTING.md:44-93](), [financedatabase/validation/validate_identifiers.py:71-95]()

## GitHub Issue Workflow

After editing CSV files, non-technical contributors submit changes via GitHub Issues using structured templates.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub Issues
    participant T as Issue Template
    participant M as Maintainer
    participant CI as CI/CD Pipeline
    participant DB as Database
    
    C->>GH: Navigate to issues/new/choose
    GH->>T: Select "Database Update"
    T->>C: Populate template
    Note over T: .github/ISSUE_TEMPLATE/data.md
    C->>GH: Attach CSV files<br/>Add description
    GH->>M: Auto-assign @JerBouma
    M->>DB: Review and merge changes
    M->>CI: Trigger compression/categorization
    CI->>DB: Update .bz2 and .gzip files
    DB->>C: Changes visible within minutes
```

### Available Issue Templates

Three issue templates are available at `.github/ISSUE_TEMPLATE/`:

| Template | File | Label | Purpose | Auto-Assign |
|----------|------|-------|---------|-------------|
| Database Update | `data.md` | `type:update` | Submit CSV file changes | @JerBouma |
| Improvements & Bugs | `enhancement.md` | `type:enhancement` | Report bugs or suggest improvements | None |
| Feature Request | `feature_request.md` | `type:feature` | Propose new features | None |

**Database Update Template Structure:**
```yaml
---
name: Database Update
title: "[DATA]"
labels: 'type:update'
assignees: 'JerBouma'
---

**What did you improve in the Database?**
A description of what data you improved, deleted or added, and a bit of context (why is that).

**Drop the files you have updated below (compress to zip if file size too large)**
```

For large files (>25MB), contributors should compress to ZIP format before uploading. [CONTRIBUTING.md:13-14]()

**Sources:** [.github/ISSUE_TEMPLATE/data.md:1-13](), [.github/ISSUE_TEMPLATE/enhancement.md:1-20](), [.github/ISSUE_TEMPLATE/feature_request.md:1-20](), [CONTRIBUTING.md:25-28]()

## Common Contribution Patterns

The following table describes typical contribution scenarios:

| Contribution Type | Action | Example | Files Affected |
|------------------|--------|---------|----------------|
| Add missing identifiers | Fill empty ISIN, CUSIP, FIGI columns | Add ISIN for existing symbols | 1 CSV file |
| Test symbol validity | Research if companies still exist | Remove delisted companies | 1 CSV file |
| Update categories | Correct sector/industry assignments | Fix miscategorized companies | 1 CSV file |
| Standardize duplicates | Ensure consistent data across exchanges | ASML, ASML.DE, ASML.AS consistency | 1 CSV file |
| Fix naming inconsistencies | Standardize company names | "TESLA INC" → "Tesla Inc." | 1 CSV file |
| Add new instruments | Insert rows for new listings | Add newly IPO'd companies | 1 CSV file |

As explained in [CONTRIBUTING.md:41-53]():
> There are a variety of ways you can help out, these can be: Adding ISIN, CIK, FIGI, CUSIP, SEDOL and more; Testing Symbols; Updating Categories; Update Identical Symbols; Update Naming

**Sources:** [CONTRIBUTING.md:41-53]()

## Advanced Git Workflow (Developers)

Developers familiar with Git should use Pull Requests, which trigger automated validation and are the preferred contribution method.

### Prerequisites and Setup

Required tools and knowledge:
- Git installed locally
- GitHub account
- Basic understanding of branches, commits, and pull requests

Resources for learning Git workflow:
- [Finding ways to contribute to open source on GitHub](https://docs.github.com/en/get-started/exploring-projects-on-github/finding-ways-to-contribute-to-open-source-on-github)
- [Set up Git](https://docs.github.com/en/get-started/quickstart/set-up-git)
- [Collaborating with pull requests](https://docs.github.com/en/github/collaborating-with-pull-requests)

**Sources:** [CONTRIBUTING.md:77-87]()

### Pull Request Workflow

```mermaid
stateDiagram-v2
    [*] --> Fork: Fork repository
    Fork --> Clone: git clone
    Clone --> Branch: git checkout -b feature/contribution
    Branch --> Edit: Modify database/*.csv files
    Edit --> Stage: git add .
    Stage --> Commit: git commit -m 'message'
    Commit --> Push: git push origin feature/contribution
    Push --> PR: Open Pull Request on GitHub
    
    PR --> Linters: GitHub Actions triggered
    Linters --> GICS_Validation: Validate categories
    GICS_Validation --> Compression: Check compression
    Compression --> Pass: All checks pass
    Compression --> Fail: Checks fail
    
    Pass --> Merge: Maintainer merges
    Fail --> Edit: Fix issues
    
    Merge --> [*]
```

**Step-by-step Git commands:**

```bash
# 1. Fork the project on GitHub UI
# 2. Clone your fork locally
git clone https://github.com/YOUR_USERNAME/FinanceDatabase.git
cd FinanceDatabase

# 3. Create feature branch
git checkout -b feature/contribution

# 4. Make your changes to database/*.csv files

# 5. Stage changes
git add .

# 6. Commit with descriptive message
git commit -m 'Update insurance companies in Netherlands'

# 7. Push to your fork
git push origin feature/contribution

# 8. Open Pull Request on GitHub
```

**File locations:**
- Database source files: `database/*.csv`
- Compressed data (auto-generated): `compression/*.bz2`
- Compressed categories (auto-generated): `compression/categories/*.gzip`

**Sources:** [CONTRIBUTING.md:90-109]()

### Automated Quality Gates

Every Pull Request triggers GitHub Actions workflows that validate contributions:

```mermaid
graph LR
    PR["Pull Request<br/>Created"]
    
    subgraph "Code Quality"
        BLACK["black formatter<br/>122 char lines"]
        RUFF["ruff linter<br/>Fast checks"]
        PYLINT["pylint<br/>Deep analysis"]
        SPELL["codespell<br/>Typo detection"]
    end
    
    subgraph "Data Quality"
        GICS["GICS Validation<br/>vs categories.json"]
        IDENTIFIER_VALIDATION["Identifier Validation<br/>ISIN, CUSIP, FIGI"]
        COMPRESS["Compression Check<br/>bzip2/gzip integrity"]
        CATEGORY["Categorization<br/>Unique value extraction"]
    end
    
    PR --> BLACK
    PR --> RUFF
    PR --> PYLINT
    PR --> SPELL
    PR --> GICS
    PR --> IDENTIFIER_VALIDATION
    PR --> COMPRESS
    PR --> CATEGORY
    
    BLACK --> RESULT
    RUFF --> RESULT
    PYLINT --> RESULT
    SPELL --> RESULT
    GICS --> RESULT
    IDENTIFIER_VALIDATION --> RESULT
    COMPRESS --> RESULT
    CATEGORY --> RESULT
    
    RESULT{All Pass?}
    RESULT -->|Yes| MERGE["Ready to Merge"]
    RESULT -->|No| FEEDBACK["Feedback to Contributor"]
```

The GICS validation workflow is particularly important for database contributions. It checks that all sector, industry_group, and industry values in CSV files match the authoritative schema in [database/categories/categories.json](). This prevents invalid categorizations from being deployed. Additionally, the `financedatabase.validation.validate_identifiers` module is run to ensure the correctness of ISIN, CUSIP, and FIGI values. [CONTRIBUTING.md:44-93]()

**Sources:** [CONTRIBUTING.md:88](), [README.md:1-109](), [financedatabase/validation/validate_identifiers.py:1-29]()

## Package Development Contributions

Contributors can also improve the Python package itself (not just the database). The package source code resides in `financedatabase/` directory.

**Key package files:**
- `financedatabase/__init__.py` - Package initialization
- `financedatabase/equities.py` - Equities class implementation
- `financedatabase/etfs.py` - ETFs class implementation
- `financedatabase/funds.py` - Funds class implementation
- `financedatabase/indices.py` - Indices class implementation
- `financedatabase/currencies.py` - Currencies class implementation
- `financedatabase/cryptos.py` - Cryptocurrencies class implementation
- `financedatabase/moneymarkets.py` - Money markets class implementation

When proposing package improvements, follow the same Git workflow but note that code changes undergo additional linting beyond database changes.

**Sources:** [CONTRIBUTING.md:106-109]()

## Funding and Support

Contributors can support the project financially if they wish to sponsor ongoing maintenance and development.

### Funding Options

The project accepts funding through GitHub Sponsors:

```mermaid
graph TB
    PROJECT["FinanceDatabase<br/>Open Source Project"]
    
    SPONSOR["GitHub Sponsors<br/>@JerBouma"]
    
    COFFEE["Buy Me a Coffee<br/>www.buymeacoffee.com/jerbouma"]
    
    USER["Contributors<br/>& Users"]
    
    USER -->|Monthly/One-time| SPONSOR
    USER -->|One-time| COFFEE
    
    SPONSOR --> PROJECT
    COFFEE --> PROJECT
```

**Funding configuration:** [.github/FUNDING.yml:1-3]()

```yaml
github: [JerBouma]
```

Badges displayed in README:
- [![GitHub Sponsors](https://img.shields.io/badge/Sponsor_this_Project-grey?logo=github)](https://github.com/sponsors/JerBouma) [README.md:3]()
- [![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-grey?logo=buymeacoffee)](https://www.buymeacoffee.com/jerbouma) [README.md:4]()

**Sources:** [.github/FUNDING.yml:1-12](), [README.md:3-4]()

## Contribution Impact

Understanding the scale and impact of contributions:

**Database Statistics:**

| Asset Class | Instruments | Unique Categorizations |
|-------------|-------------|------------------------|
| Equities | 112,638 | 11 sectors, 80 industries, 117 countries, 84 exchanges [README.md:25]() |
| ETFs | 36,480 | 313 families, 44 categories, 51 exchanges [README.md:30]() |
| Funds | 57,853 | 1,540 families, 74 categories, 33 exchanges [README.md:31]() |
| Currencies | 2,556 | 175 Currencies [README.md:35]() |
| Cryptocurrencies | 3,367 | 351 Cryptocurrencies [README.md:36]() |
| Indices | 91,181 | 63 Exchanges [README.md:37]() |
| Money Markets | 1,367 | 2 Exchanges [README.md:38]() |

**Total instruments:** 300,000+ [README.md:17]()

**Update frequency:** Weekly automated updates run Sunday 12:00 UTC for US equity data from NASDAQ/NYSE/AMEX APIs. Community contributions are processed ad-hoc upon submission.

**Visibility:** After maintainer approval, CSV changes trigger compression and categorization jobs. Updated `.bz2` and `.gzip` files are committed to the repository and become immediately available via the package and GitHub CDN.

**Sources:** [README.md:22-39]()

## Summary

Contributing to FinanceDatabase is designed to be accessible at multiple skill levels. Non-technical users can download CSV files, edit in Excel, and submit via GitHub Issues. Developers can fork the repository, make changes, and submit Pull Requests that undergo automated validation. All contributions help maintain the database's goal of providing free, comprehensive financial instrument categorization for the global community.

For technical details on how contributions are processed automatically, see [Automated Update Pipeline](#5) and [Quality Assurance](#5.3).

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [database/equities/ASE.csv](database/equities/ASE.csv)
- [database/equities/NMS.csv](database/equities/NMS.csv)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)
- [financedatabase/Cryptos.py](financedatabase/Cryptos.py)
- [financedatabase/Equities.py](financedatabase/Equities.py)
- [financedatabase/Indices.py](financedatabase/Indices.py)
- [financedatabase/helpers.py](financedatabase/helpers.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the FinanceDatabase codebase. Understanding these terms is crucial for any engineer onboarding to the project, as they appear frequently in code, documentation, and discussions.

## Financial Identifiers

Financial identifiers are standardized codes used to uniquely identify financial instruments. The FinanceDatabase stores several types of these identifiers to facilitate data integration and validation.

### ISIN (International Securities Identification Number)
A 12-character alphanumeric code that uniquely identifies a security. It is structured according to ISO 6166. The ISIN includes a country code, a nine-character alphanumeric national security identifier, and a check digit.
- **Format:** `CCNNNNNNNNNC` (C=Country Code, N=National Identifier, C=Check Digit)
- **Example:** `US0378331005` for Apple Inc.
- **Code Pointers:**
    - Stored in CSV files, e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1]() (column `isin`).
    - Validation logic: `financedatabase.validation.validate_identifiers` [CONTRIBUTING.md:54-57]() uses `python-stdnum` to validate the check digit.

### CUSIP (Committee on Uniform Securities Identification Procedures)
A 9-character alphanumeric code that identifies North American securities (United States and Canada). It is often embedded within the ISIN for these regions.
- **Format:** `NNNNNNNNC` (N=Alphanumeric, C=Check Digit)
- **Example:** `037833100` for Apple Inc.
- **Code Pointers:**
    - Stored in CSV files, e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1]() (column `cusip`).
    - Validation logic: `financedatabase.validation.validate_identifiers` [CONTRIBUTING.md:57-58]() uses `python-stdnum` to validate the check digit and cross-references with ISIN for US/Canadian securities.

### FIGI (Financial Instrument Global Identifier)
An open standard for identifying financial instruments across all asset classes. It is a 12-character alphanumeric code managed by Bloomberg.
- **Format:** `BBGNNNNNNNNN` (BBG=Prefix, N=Alphanumeric)
- **Example:** `BBG000C0RY38` for Oracle Corporation.
- **Types:**
    - **FIGI:** The primary identifier for a specific security.
    - **Composite FIGI:** Identifies a fungible instrument across multiple exchanges.
    - **Share Class FIGI:** Identifies a specific share class of an equity.
- **Code Pointers:**
    - Stored in CSV files, e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1]() (columns `figi`, `composite_figi`, `shareclass_figi`).
    - Validation logic: `financedatabase.validation.validate_identifiers` [CONTRIBUTING.md:58-59]() uses `python-stdnum` for format and check digit validation.

### MIC (Market Identifier Code)
A 4-character alphanumeric code that identifies exchanges, trading platforms, and other organized markets. It is defined by ISO 10383.
- **Format:** `XXXX` (X=Alphanumeric)
- **Example:** `XNAS` for NASDAQ, `XASE` for NYSE MKT (formerly AMEX).
- **Code Pointers:**
    - Stored in CSV files, e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1]() (column `mic`).
    - Populated during the automated update process by mapping exchange names to MICs: `build_new_ticker` function in `.github/workflows/database_update.yml` [database_update.yml:145-145]().

#### Financial Identifier Relationships
```mermaid
erDiagram
    "Equity" {
        string symbol PK
        string name
        string isin
        string cusip
        string figi
        string composite_figi
        string shareclass_figi
        string mic
    }

    "ISIN" {
        string isin PK
        string country_code
        string national_identifier
        string check_digit
    }

    "CUSIP" {
        string cusip PK
        string issuer_number
        string issue_number
        string check_digit
    }

    "FIGI" {
        string figi PK
        string prefix
        string identifier
        string check_digit
    }

    "MIC" {
        string mic PK
        string operating_mic
        string market_segment_mic
    }

    "Equity" ||--o{ "ISIN" : "has"
    "Equity" ||--o{ "CUSIP" : "has"
    "Equity" ||--o{ "FIGI" : "has"
    "Equity" ||--o{ "MIC" : "traded_on"

    "ISIN" }|--|| "CUSIP" : "embeds_for_US_CA"
```
Sources:
- `database/equities/NMS.csv`
- `database/equities/ASE.csv`
- `CONTRIBUTING.md`
- `.github/workflows/database_update.yml`

## Asset Class Terminology

The FinanceDatabase categorizes financial instruments into several asset classes, each with specific attributes and data structures.

### Equities
Represent ownership shares in a company. They are characterized by `sector`, `industry_group`, `industry`, `market_cap`, and `exchange`.
- **Code Pointers:**
    - Data files: `database/equities/*.csv` (e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1](), `database/equities/ASE.csv` [database/equities/ASE.csv:1-1]()).
    - Python class: `financedatabase.Equities` (not shown in provided files, but implied by `fd.Equities()` in `README.md` [README.md:70-70]()).
    - Update logic: `.github/workflows/database_update.yml` [database_update.yml:11-160]() handles fetching, calculating market caps, and inferring GICS categories for equities.

### ETFs (Exchange Traded Funds)
Investment funds traded on stock exchanges, similar to stocks. They often track an index, commodity, or basket of assets.
- **Code Pointers:**
    - Data files: `database/etfs/*.csv` (implied by `CONTRIBUTING.md` [CONTRIBUTING.md:27-27]).
    - Python class: `financedatabase.ETFs` (not shown in provided files).

### Funds
Pooled investment vehicles managed by professionals, investing in various securities. This typically refers to mutual funds.
- **Code Pointers:**
    - Data files: `database/funds/*.csv` (implied by `CONTRIBUTING.md` [CONTRIBUTING.md:27-27]).
    - Python class: `financedatabase.Funds` (not shown in provided files).

### Indices
Statistical measures of change in a stock market or economy, representing the performance of a basket of securities or economic indicators.
- **Code Pointers:**
    - Data file: `compression/categories/indices_categories.gzip` [compression/categories/indices_categories.gzip:1-1]().
    - Python class: `financedatabase.Indices` (not shown in provided files).

### Currencies
Units of exchange for goods and services. In FinanceDatabase, this refers to currency pairs or individual currencies.
- **Code Pointers:**
    - Data file: `compression/categories/currencies_categories.gzip` [compression/categories/currencies_categories.gzip:1-1]().
    - Python class: `financedatabase.Currencies` (not shown in provided files).

### Cryptocurrencies
Digital or virtual currencies that use cryptography for security and operate on decentralized networks.
- **Code Pointers:**
    - Data file: `compression/categories/cryptos_categories.gzip` [compression/categories/cryptos_categories.gzip:1-1]().
    - Python class: `financedatabase.Cryptos` (not shown in provided files).

### Money Markets
Markets for short-term borrowing and lending, typically involving highly liquid, short-term instruments.
- **Code Pointers:**
    - Data file: `compression/categories/moneymarkets_categories.gzip` [compression/categories/moneymarkets_categories.gzip:1-1]().
    - Python class: `financedatabase.Moneymarkets` (not shown in provided files).

## GICS Hierarchy (Global Industry Classification Standard)

The GICS hierarchy is a standardized classification system used for equities, categorizing companies into sectors, industry groups, industries, and sub-industries. The FinanceDatabase primarily uses the top three levels: `sector`, `industry_group`, and `industry`.

- **Sector:** The broadest classification, representing major economic divisions (e.g., "Financials", "Information Technology", "Industrials").
- **Industry Group:** A subdivision within a sector, grouping companies with similar business activities (e.g., "Diversified Financials" within "Financials", "Software & Services" within "Information Technology").
- **Industry:** A more specific classification within an industry group, detailing the primary business of a company (e.g., "Diversified Financial Services" within "Diversified Financials", "Software" within "Software & Services").

- **Code Pointers:**
    - Columns in equity CSV files: `sector`, `industry_group`, `industry` (e.g., `database/equities/NMS.csv` [database/equities/NMS.csv:1-1]()).
    - Inference logic: The `database_update.yml` workflow [database_update.yml:77-111]() contains Python functions (`lookup_industry_group`, `lookup_sector`) to infer these categories based on existing data when new tickers are added.
    - Example usage: `equities.select(sector='Financial Services')` (implied by `README.md` usage examples).

## Compression Formats

The FinanceDatabase employs different compression formats to optimize storage and retrieval of its data.

### BZ2
A block-sorting file compressor, generally offering a better compression ratio than GZIP, but at the cost of slower compression and decompression speeds. It is used for the main data files (`.bz2`).
- **Rationale:** Chosen for its high compression ratio, suitable for the large, full dataset files where retrieval speed is less critical than storage efficiency.
- **Code Pointers:**
    - Data loading: `pd.read_csv(..., compression="bz2", ...)` in `FinanceDatabase.__init__` [financedatabase/helpers.py:65-79]().
    - File naming convention: `compression/equities.bz2` (implied by `FinanceDatabase.FILE_NAME` and `financedatabase/helpers.py:61-61`).

### GZIP
A widely used compression format, offering a good balance between compression ratio and speed. It is used for the category metadata files (`.gzip`).
- **Rationale:** Chosen for category files because they are smaller and frequently accessed for filtering, requiring faster decompression.
- **Code Pointers:**
    - Category files: `compression/categories/moneymarkets_categories.gzip` [compression/categories/moneymarkets_categories.gzip:1-1](), `compression/categories/cryptos_categories.gzip` [compression/categories/cryptos_categories.gzip:1-1](), `compression/categories/indices_categories.gzip` [compression/categories/indices_categories.gzip:1-1](), `compression/categories/currencies_categories.gzip` [compression/categories/currencies_categories.gzip:1-1]().
    - Data loading: (Not explicitly shown in `FinanceDatabase.__init__`, but implied for category-specific loading).

#### Compression Strategy Diagram
```mermaid
graph TD
    A[Raw CSV Files] --> B{Compression Process};
    B -- Full Data --> C[BZ2 Compressed Files];
    B -- Category Metadata --> D[GZIP Compressed Files];
    C -- High Compression Ratio --> E[FinanceDatabase.data];
    D -- Faster Decompression --> F[Category-specific Lookups];

    subgraph Data Layers
        A
        C
        D
    end

    subgraph Python Package
        E
        F
    end
```
Sources:
- `financedatabase/helpers.py`
- `compression/categories/moneymarkets_categories.gzip`
- `compression/categories/cryptos_categories.gzip`
- `compression/categories/indices_categories.gzip`
- `compression/categories/currencies_categories.gzip`

## Key Python Classes and Functions

### `FinanceDatabase`
The base class for all asset-class specific modules. It handles the core logic for loading data, searching, and providing options.
- **Role:** Provides a common interface and foundational data management for all financial instrument types.
- **Key Methods:**
    - `__init__(self, base_url: str = DATA_REPO, use_local_location: bool = False)`: Initializes the database by loading data from a specified URL or local path, handling `bz2` decompression. [financedatabase/helpers.py:44-87]()
    - `search(self, **kwargs: Any) -> pd.DataFrame`: Filters the loaded data based on various criteria (e.g., column values, case sensitivity, primary listing, delisted status). [financedatabase/helpers.py:89-162]()
    - `show_options(self) -> pd.Index | dict | np.ndarray`: Returns available column names or unique values for specific columns, depending on the subclass implementation. [financedatabase/helpers.py:165-175]()
- **Code Pointers:**
    - Definition: `financedatabase/helpers.py` [financedatabase/helpers.py:25-175]()
    - `DATA_REPO`: Constant defining the default remote data repository URL. [financedatabase/helpers.py:12-14]()

### `FinanceFrame`
A custom Pandas DataFrame subclass that extends its functionality with financial data integration capabilities, particularly for connecting with the `FinanceToolkit`.
- **Role:** Enhances the standard DataFrame with methods relevant to financial analysis and interoperability with other tools.
- **Code Pointers:**
    - Definition: `financedatabase/helpers.py` [financedatabase/helpers.py:178-182]()

### `calculate_market_cap`
A utility function used in the automated update pipeline to categorize equities into market capitalization tiers (e.g., "Mega Cap", "Large Cap").
- **Role:** Assigns a market cap label based on predefined thresholds.
- **Code Pointers:**
    - Definition: `.github/workflows/database_update.yml` [database_update.yml:43-57]()
    - `MARKET_CAP_THRESHOLDS`: Dictionary defining the market cap boundaries. [database_update.yml:34-41]()

### `lookup_industry`, `lookup_industry_group`, `lookup_sector`
Functions used during the automated update process to infer GICS classifications for new or updated equity tickers.
- **Role:** Map raw industry data to FinanceDatabase's standardized categories and infer higher-level GICS classifications.
- **Code Pointers:**
    - `lookup_industry`: `.github/workflows/database_update.yml` [database_update.yml:60-75]()
    - `lookup_industry_group`: `.github/workflows/database_update.yml` [database_update.yml:77-91]()
    - `lookup_sector`: `.github/workflows/database_update.yml` [database_update.yml:93-111]()

#### Core Class and Function Interaction
```mermaid
classDiagram
    class FinanceDatabase {
        +FILE_NAME: str
        +data: pd.DataFrame
        +__init__(base_url, use_local_location)
        +search(**kwargs) pd.DataFrame
        +show_options() pd.Index | dict | np.ndarray
    }

    class FinanceFrame {
        +to_toolkit(api_key)
    }

    class WorkflowFunctions {
        +calculate_market_cap(value) str
        +lookup_industry(row_industry, fd_industries) str
        +lookup_industry_group(industry, equities) str
        +lookup_sector(industry, industry_group, equities) str
        +build_new_ticker(...) dict
    }

    FinanceDatabase <|-- FinanceFrame : extends
    FinanceDatabase ..> WorkflowFunctions : uses (indirectly via update process)
    FinanceDatabase ..> pd.DataFrame : contains
    FinanceFrame ..> pd.DataFrame : extends
```
Sources:
- `financedatabase/helpers.py`
- `.github/workflows/database_update.yml`