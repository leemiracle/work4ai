<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 2 Getting Started · fetched 2026-11-12 -->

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

