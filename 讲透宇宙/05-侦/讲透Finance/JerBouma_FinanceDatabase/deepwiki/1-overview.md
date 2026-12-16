<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 1 Overview · fetched 2026-11-12 -->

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

