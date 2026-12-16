<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 8 Glossary · fetched 2026-11-12 -->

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