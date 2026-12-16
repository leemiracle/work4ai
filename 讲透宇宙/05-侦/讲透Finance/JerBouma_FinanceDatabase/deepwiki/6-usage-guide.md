<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 6 Usage Guide · fetched 2026-11-12 -->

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

