<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 2 Stock Data · fetched 2026-11-12 -->

# Stock Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/__init__.py](adata/stock/__init__.py)
- [adata/stock/finance/__init__.py](adata/stock/finance/__init__.py)
- [adata/stock/finance/balance.py](adata/stock/finance/balance.py)
- [adata/stock/finance/cash_flow.py](adata/stock/finance/cash_flow.py)
- [adata/stock/finance/profit.py](adata/stock/finance/profit.py)
- [adata/stock/market/__init__.py](adata/stock/market/__init__.py)
- [adata/stock/market/concept_capital_flow/__init__.py](adata/stock/market/concept_capital_flow/__init__.py)
- [tests/adata_test/stock/finance_test.py](tests/adata_test/stock/finance_test.py)
- [tests/adata_test/stock/makert_test.py](tests/adata_test/stock/makert_test.py)

</details>



The Stock Data module is a core component of the `adata` package, providing comprehensive access to Chinese stock market data, stock information, and financial metrics. This module serves as a unified interface to retrieve various types of stock-related data from multiple external sources, including Eastmoney, Tonghuashun (THS), Baidu Finance, Sina Finance, and Tencent Finance.

For information about Fund and ETF data, see [Fund and ETF Data](#3). For sentiment analysis features, see [Sentiment Analysis](#5).

## Module Structure

The Stock Data module is organized into four main components that handle different aspects of stock-related data:

```mermaid
classDiagram
    class Stock {
        +info
        +index
        +market
        +finance
    }
    
    class Market {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
        +get_market_index()
        +get_concept()
        +get_capital_flow()
        +get_dividend()
    }
    
    class Info {
        +get_stock_list()
        +get_stock_code()
        +get_concept_list()
        +get_trading_calendar()
    }
    
    class Finance {
        +get_core_index()
        +get_balance_sheet()
        +get_income_statement()
        +get_cash_flow()
    }
    
    class Index {
        +get_index_list()
        +get_index_component()
    }
    
    Stock o-- Market
    Stock o-- Info
    Stock o-- Finance
    Stock o-- Index
```

**Components Overview:**

1. **Market**: Provides access to real-time and historical stock price data, index data, and capital flow information
2. **Info**: Offers metadata about stocks, including stock codes, concept classifications, and trading calendar information
3. **Finance**: Retrieves financial statements and core financial metrics for stocks
4. **Index**: Handles market index information and component stocks

Sources: [adata/stock/__init__.py:8-23](), [adata/stock/market/__init__.py:8-22]()

## Market Data

The Market component is the largest part of the Stock Data module, handling various types of market-related data through a facade pattern that combines several specialized classes:

```mermaid
classDiagram
    class Market {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarket {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketIndex {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketConcept {
        +get_concept()
        +all_concept_code()
        +concept_constituent()
    }
    
    class StockCapitalFlow {
        +get_capital_flow()
    }
    
    class ConceptCapitalFlow {
        +get_concept_capital_flow()
    }
    
    class StockDividend {
        +get_dividend()
    }
    
    Market --|> StockMarket
    Market --|> StockMarketIndex
    Market --|> StockMarketConcept
    Market --|> StockCapitalFlow
    Market --|> ConceptCapitalFlow
    Market --|> StockDividend
```

Sources: [adata/stock/market/__init__.py:8-22](), [adata/stock/market/concept_capital_flow/__init__.py:8]()

### Market Data Capabilities

The Market component provides the following key capabilities:

| Function | Description | Parameters | Data Source |
|----------|-------------|------------|------------|
| `get_market()` | Retrieves historical K-line data for stocks | stock_code, start_date, k_type | Multiple sources |
| `get_market_min()` | Gets minute-level stock data | stock_code | Multiple sources |
| `list_market_current()` | Returns real-time quotes for a list of stocks | code_list | Multiple sources |
| `get_market_five()` | Obtains five-level market depth data | stock_code | Multiple sources |
| `get_market_bar()` | Retrieves time-bar data | stock_code | Multiple sources |
| `get_market_index()` | Gets historical data for market indices | index_code, start_date, k_type | Multiple sources |
| `get_concept()` | Retrieves concept market data | concept_code, start_date | Multiple sources |
| `get_capital_flow()` | Gets capital flow data for stocks | stock_code | Multiple sources |
| `get_dividend()` | Retrieves dividend history | stock_code | Multiple sources |

Sources: [tests/adata_test/stock/makert_test.py:28-74]()

## Data Retrieval Pattern

The Stock Data module uses a multi-source fallback mechanism to ensure reliable data access, following a template method pattern for consistent data handling:

```mermaid
sequenceDiagram
    participant Client
    participant StockModule as "Stock Module"
    participant MarketFacade as "Market Facade"
    participant PrimarySource as "Primary Data Source"
    participant SecondarySource as "Secondary Data Source"
    
    Client->>StockModule: Request stock data
    StockModule->>MarketFacade: Forward request
    MarketFacade->>PrimarySource: Try primary source
    
    alt Primary source successful
        PrimarySource-->>MarketFacade: Return data
    else Primary source fails
        PrimarySource-->>MarketFacade: Error
        MarketFacade->>SecondarySource: Try secondary source
        SecondarySource-->>MarketFacade: Return data
    end
    
    MarketFacade-->>StockModule: Standardized data
    StockModule-->>Client: Return DataFrame
```

The implementation follows a clean architecture where:

1. Each data source has its own adapter implementation
2. The facade classes unify the interfaces
3. Data is standardized into consistent pandas DataFrames
4. Error handling and fallback logic is built into the system

Sources: [adata/stock/market/stock_market.py](), [tests/adata_test/stock/makert_test.py:28-74]()

## Financial Data

The Finance component provides access to core financial metrics and statements:

```mermaid
classDiagram
    class Finance {
        +get_core_index()
    }
    
    class Core {
        +get_core_index()
    }
    
    Finance --|> Core
```

The Finance component is structured to potentially include:
- Balance sheet data (from `balance.py`)
- Income statement data (from `profit.py`)
- Cash flow data (from `cash_flow.py`)

Currently, the main implemented functionality is `get_core_index()` which retrieves key financial metrics for a given stock.

Sources: [adata/stock/finance/__init__.py:8-18](), [adata/stock/finance/balance.py](), [adata/stock/finance/profit.py](), [adata/stock/finance/cash_flow.py](), [tests/adata_test/stock/finance_test.py:29-33]()

## Usage Examples

Here are some examples of how to use the Stock Data module:

### Getting Historical Stock Data

```python
import adata

# Get daily K-line data
daily_data = adata.stock.market.get_market(
    stock_code='000001',  # Ping An Bank
    start_date='2021-01-01',
    k_type=1  # 1=daily, 2=weekly, 3=monthly
)

# Get minute-level data
minute_data = adata.stock.market.get_market_min(stock_code='000001')

# Get real-time quotes for multiple stocks
current_quotes = adata.stock.market.list_market_current(
    code_list=['000001', '600001', '000795', '872925']
)
```

### Retrieving Financial Data

```python
import adata

# Get core financial metrics
financial_data = adata.stock.finance.get_core_index(stock_code='300059')
```

Sources: [tests/adata_test/stock/makert_test.py:28-74](), [tests/adata_test/stock/finance_test.py:29-33]()

## Integration with External Data Sources

The Stock Data module integrates with multiple external data sources to provide comprehensive and reliable data access:

```mermaid
flowchart LR
    Client["Client Code"] --> StockModule["Stock Module"]
    
    subgraph "Stock Data Components"
        StockModule --> Market["Market Component"]
        StockModule --> Info["Info Component"]
        StockModule --> Finance["Finance Component"]
        StockModule --> Index["Index Component"]
    end
    
    Market --> DataSources["Data Sources"]
    Info --> DataSources
    Finance --> DataSources
    Index --> DataSources
    
    subgraph "Data Sources"
        DataSources --> Eastmoney["Eastmoney"]
        DataSources --> THS["Tonghuashun (THS)"]
        DataSources --> Baidu["Baidu Finance"]
        DataSources --> Sina["Sina Finance"]
        DataSources --> Tencent["Tencent Finance"]
    end
```

Each data source provides different strengths in terms of:
- Data completeness
- Update frequency
- Historical depth
- Accuracy

The module's multi-source design allows it to leverage the strengths of each source while mitigating their individual limitations.

Sources: [adata/stock/__init__.py:8-23](), [adata/stock/market/__init__.py:8-22]()

---

