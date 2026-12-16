<!-- source: DeepWiki mcp.deepwiki.com · repo georgezouq/awesome-ai-in-finance · page 6 Data Sources · fetched 2026-11-12 -->

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chinese.md](chinese.md)

</details>



## Purpose and Scope

This document catalogs the financial data APIs and sources referenced in the Awesome AI in Finance repository. These data sources provide the raw market information that feeds into AI trading strategies, backtesting systems, and live trading platforms. The resources are organized into three categories: traditional market data (stocks, bonds, futures), cryptocurrency market data, and alternative data sources (unconventional signals).

For information about how these data sources integrate with trading systems, see [Trading Systems & Implementation](#5). For details on technical analysis libraries that process this data, see [Technical Analysis Libraries](#5.4). For exchange APIs used in live trading, see [Exchange APIs & Market Access](#5.5).

**Sources:** [README.md:160-177]()

---

## Data Sources Architecture

The following diagram illustrates how data sources fit into the AI trading system architecture and flow into strategy development and execution layers.

```mermaid
graph TB
    subgraph "Data Layer"
        TRAD["Traditional Market Data<br/>Quandl, Yahoo Finance<br/>Tushare, Financial Data"]
        CRYPTO["Cryptocurrency Data<br/>CryptoInscriber<br/>Gekko-Datasets"]
        ALT["Alternative Data<br/>Pizzint<br/>Events/Signals"]
    end
    
    subgraph "Processing Layer"
        TALIB["TA Libraries<br/>pandas_talib, finta"]
        PREPROCESS["Data Preprocessing<br/>Normalization, Features"]
    end
    
    subgraph "AI Model Layer"
        LLM["LLMs<br/>FinGPT, PIXIU"]
        RL["RL Training<br/>TensorTrade, FinRL"]
        AGENTS["Agents<br/>nofx, FinRobot"]
    end
    
    subgraph "Strategy Layer"
        TS["Time Series<br/>stockpredictionai"]
        PORT["Portfolio Mgmt<br/>PGPortfolio"]
        HFT["High Frequency<br/>Order Book Analysis"]
    end
    
    subgraph "Execution Layer"
        BT["Backtesting<br/>zipline, backtrader"]
        LIVE["Live Trading<br/>pylivetrader"]
    end
    
    TRAD --> PREPROCESS
    CRYPTO --> PREPROCESS
    ALT --> PREPROCESS
    
    PREPROCESS --> TALIB
    TALIB --> RL
    TALIB --> TS
    TALIB --> PORT
    
    TRAD --> LLM
    ALT --> LLM
    
    LLM --> AGENTS
    RL --> TS
    RL --> PORT
    RL --> HFT
    
    TS --> BT
    PORT --> BT
    HFT --> BT
    
    BT --> LIVE
```

**Data Flow Pattern:** Raw market data from traditional, crypto, and alternative sources flows through preprocessing and technical analysis libraries, then feeds into AI models (LLMs, RL agents) which power trading strategies. These strategies are validated through backtesting before deployment to live trading.

**Sources:** [README.md:160-177](), [README.md:23](), [README.md:189-256]()

---

## Data Source Categories and Capabilities

The repository organizes data sources into three primary categories based on asset class and data type:

| Category | Asset Classes | Data Types | Primary Use Cases |
|----------|--------------|------------|-------------------|
| **Traditional Markets** | Stocks, Bonds, Futures, Options | OHLCV, Fundamentals, Economics | Time series analysis, portfolio optimization, quantitative strategies |
| **Cryptocurrency Markets** | Bitcoin, Altcoins, DeFi tokens | Trade blotter, Order book, Historical dumps | Crypto arbitrage, volatility strategies, backtesting |
| **Alternative Data** | Geopolitical signals, Events | Real-time events, Unconventional indicators | Event-driven strategies, sentiment analysis, news-based trading |

**Sources:** [README.md:162-177]()

---

## Traditional Market Data Sources

Traditional market data sources provide access to historical and real-time information for stocks, bonds, futures, and options traded on regulated exchanges.

### Quandl

**Location:** [README.md:164]()

**Description:** Primary data aggregator providing millions of financial and economic datasets from hundreds of publishers through a unified API.

**Key Features:**
- Single API access to multiple data publishers
- Free tier available
- Extensive coverage: equities, futures, options, economics, alternative data
- Structured query interface

**Typical Usage:**
```
quandl.com/tools/api
```

**Integration Points:** Used extensively in backtesting frameworks like `zipline` [README.md:198]() and research tools like `pyfolio` [README.md:184](). Compatible with portfolio management strategies such as `PGPortfolio` [README.md:107]().

### yahoo-finance

**Location:** [README.md:165]()

**Repository:** `lukaszbanasiak/yahoo-finance`

**Description:** Python module for retrieving stock data from Yahoo! Finance API.

**Key Features:**
- Free access to historical stock prices
- OHLCV data (Open, High, Low, Close, Volume)
- Dividend and split information
- Python native implementation

**Integration Pattern:** Commonly used as data source in time series strategies like `stockpredictionai` [README.md:86]() and reinforcement learning environments like `stock_market_reinforcement_learning` [README.md:99]().

### Tushare

**Location:** [README.md:166]()

**Repository:** `waditu/tushare`

**Description:** Specialized crawler for historical data from Chinese stock markets.

**Key Features:**
- China-specific market data (SSE, SZSE)
- Historical price data
- Fundamental data for Chinese equities
- Free tier with registration

**Market Coverage:** Shanghai Stock Exchange (SSE), Shenzhen Stock Exchange (SZSE)

**Related Chinese Resources:** Pairs with Chinese trading tools like `easytrader` [chinese.md:18]() and `openctp` [chinese.md:19]() for accessing Chinese broker APIs.

### Financial Data API

**Location:** [README.md:167]()

**Service:** `financialdata.net`

**Description:** Stock market and financial data API service.

**Key Features:**
- RESTful API interface
- Real-time and historical data
- Multiple asset classes

**Sources:** [README.md:162-167]()

---

## Cryptocurrency Market Data Sources

Cryptocurrency data sources provide access to historical trades, order books, and price data from cryptocurrency exchanges, which operate 24/7 and have different data characteristics than traditional markets.

### CryptoInscriber

**Location:** [README.md:171]()

**Repository:** `Optixal/CryptoInscriber`

**Description:** Live cryptocurrency historical trade data blotter that downloads real-time trade execution data from cryptocurrency exchanges.

**Key Features:**
- Live historical trade data capture
- Multi-exchange support
- Trade-by-trade granularity
- Download and storage capabilities

**Data Granularity:** Individual trade executions (tick data) rather than aggregated OHLCV

**Use Cases:**
- High-frequency trading strategy development [README.md:111-115]()
- Order book analysis
- Microstructure research
- Training data for HFT algorithms like `SGX-Full-OrderBook-Tick-Data-Trading-Strategy` [README.md:114]()

### Gekko-Datasets

**Location:** [README.md:172]()

**Repository:** `xFFFFF/Gekko-Datasets`

**Description:** Pre-processed dataset dumps for the Gekko trading bot stored in SQLite format.

**Key Features:**
- Historical data in SQLite database format
- Pre-formatted for Gekko trading bot
- Ready-to-use history files
- No API rate limits (local storage)

**File Format:** SQLite database files containing OHLCV candles

**Integration:** Designed for use with Gekko bot and related strategies:
- `gekkoga` [README.md:127]() - Genetic algorithm optimization
- `Gekko_ANN_Strategies` [README.md:128]() - Neural network strategies
- `gekko-neuralnet` [README.md:129]() - Neural network strategy implementations
- `Gekko-BacktestTool` [README.md:223]() - Batch backtesting tool

**Storage Pattern:** Local SQLite files eliminate API dependencies during backtesting

**Sources:** [README.md:169-172]()

---

## Alternative Data Sources

Alternative data sources provide unconventional signals and information not typically found in traditional market data feeds, enabling event-driven and sentiment-based trading strategies.

### Pizzint (Pentagon Pizza Index)

**Location:** [README.md:176]()

**Service:** `pizzint.watch`

**Description:** Real-time Pentagon pizza tracker that monitors unusual activity at pizzerias near the Pentagon as a leading indicator for high-tempo military operations and potential breaking news.

**Signal Type:** Geopolitical event indicator

**Methodology:** Tracks order volume and patterns at Pentagon-area restaurants to identify late-night, high-tempo operational periods that historically align with major events.

**Use Cases:**
- Event-driven trading strategies [README.md:117-120]()
- Geopolitical risk modeling
- News anticipation algorithms
- Sentiment-based market positioning

**Historical Correlation:** Index has historically aligned with major breaking news and military operations

**Integration Pattern:** Feeds into event-driven strategies like `trump2cash` [README.md:120]() which trades based on real-world events, or LLM-based analysis systems like `AI Hedge Fund` [README.md:40]() that incorporate unconventional signals.

**Data Characteristics:**
- Real-time streaming data
- Boolean/threshold signals
- Event timestamps
- Intensity metrics

**Sources:** [README.md:174-176]()

---

## Data Source Integration Patterns

The following diagram maps how specific data sources connect to trading system components and code repositories referenced in the awesome list.

```mermaid
graph LR
    subgraph "Data Sources"
        QUANDL["Quandl API"]
        YAHOO["yahoo-finance<br/>Python module"]
        TUSHARE["Tushare<br/>Chinese markets"]
        CRYPTO_INS["CryptoInscriber"]
        GEKKO_DS["Gekko-Datasets<br/>SQLite files"]
        PIZZINT["Pizzint"]
    end
    
    subgraph "Processing Tools"
        TALIB["pandas_talib"]
        FINTA["finta<br/>70+ indicators"]
    end
    
    subgraph "Strategy Implementations"
        STOCKPRED["stockpredictionai"]
        FINRL["FinRL"]
        PERSONAE["Personae"]
        PGPORT["PGPortfolio"]
        HFT_SGX["SGX-Full-OrderBook"]
        TRUMP["trump2cash"]
        GEKKOGA["gekkoga"]
        GEKKO_ANN["Gekko_ANN_Strategies"]
    end
    
    subgraph "Backtesting Systems"
        ZIPLINE["zipline"]
        BACKTRADER["backtrader"]
        ZENBOT["zenbot"]
        CATALYST["catalyst"]
    end
    
    subgraph "Research Tools"
        PYFOLIO["pyfolio"]
        TENSOR["TensorTrade"]
    end
    
    QUANDL --> ZIPLINE
    QUANDL --> PYFOLIO
    YAHOO --> STOCKPRED
    YAHOO --> FINRL
    YAHOO --> BACKTRADER
    TUSHARE --> FINRL
    TUSHARE --> PERSONAE
    
    CRYPTO_INS --> HFT_SGX
    GEKKO_DS --> GEKKOGA
    GEKKO_DS --> GEKKO_ANN
    GEKKO_DS --> ZENBOT
    
    PIZZINT --> TRUMP
    
    QUANDL --> TALIB
    YAHOO --> TALIB
    CRYPTO_INS --> FINTA
    
    TALIB --> PGPORT
    FINTA --> CATALYST
    
    ZIPLINE --> TENSOR
    BACKTRADER --> TENSOR
```

**Integration Patterns:**

1. **Direct API Integration:** `Quandl` → `zipline`, `yahoo-finance` → `stockpredictionai`
2. **File-Based Integration:** `Gekko-Datasets` SQLite files → Gekko strategies
3. **Event Stream Integration:** `Pizzint` signals → event-driven strategies
4. **Technical Analysis Pipeline:** Data sources → TA libraries → strategies

**Sources:** [README.md:160-177](), [README.md:86-99](), [README.md:107-109](), [README.md:198-218]()

---

## Data Format and Structure Comparison

Different data sources provide data in various formats and structures, requiring different integration approaches:

| Data Source | Format | Update Frequency | Granularity | Access Method |
|-------------|--------|------------------|-------------|---------------|
| **Quandl** | JSON, CSV, XML | Varies by dataset | Daily to tick | REST API |
| **yahoo-finance** | Python objects | Daily after close | Daily OHLCV | Python library |
| **Tushare** | Pandas DataFrame | Daily | Daily OHLCV, fundamentals | Python library |
| **Financial Data** | JSON | Real-time capable | Configurable | REST API |
| **CryptoInscriber** | Custom blotter format | Real-time | Trade-by-trade | Live stream |
| **Gekko-Datasets** | SQLite | Static (historical) | 1min-1day candles | Local file |
| **Pizzint** | Event stream | Real-time | Event-based | Web service |

**OHLCV Format:** Most time series strategies expect Open, High, Low, Close, Volume format
**Tick Data:** High-frequency strategies like `SGX-Full-OrderBook-Tick-Data-Trading-Strategy` [README.md:114]() require individual trade records
**Event Data:** Event-driven strategies process discrete signals rather than continuous time series

**Sources:** [README.md:162-177]()

---

## Data Source Selection by Strategy Type

Different trading strategy types have specific data requirements:

```mermaid
graph TD
    STRATEGY_TYPE["Strategy Type"]
    
    STRATEGY_TYPE --> TS["Time Series<br/>LSTM, RNN"]
    STRATEGY_TYPE --> PORT["Portfolio<br/>Management"]
    STRATEGY_TYPE --> HFT["High Frequency<br/>Trading"]
    STRATEGY_TYPE --> EVENT["Event-Driven"]
    STRATEGY_TYPE --> CRYPTO["Cryptocurrency"]
    
    TS --> TS_DATA["Daily OHLCV<br/>Quandl, Yahoo"]
    PORT --> PORT_DATA["Multi-asset OHLCV<br/>Fundamentals<br/>Quandl"]
    HFT --> HFT_DATA["Tick data<br/>Order book<br/>CryptoInscriber"]
    EVENT --> EVENT_DATA["Alternative signals<br/>Pizzint, News"]
    CRYPTO --> CRYPTO_DATA["Crypto OHLCV<br/>Gekko-Datasets<br/>CryptoInscriber"]
    
    TS_DATA --> TS_IMPL["stockpredictionai<br/>Personae<br/>FinRL"]
    PORT_DATA --> PORT_IMPL["PGPortfolio<br/>DeepDow"]
    HFT_DATA --> HFT_IMPL["SGX-Full-OrderBook<br/>HFT_Bitcoin"]
    EVENT_DATA --> EVENT_IMPL["trump2cash"]
    CRYPTO_DATA --> CRYPTO_IMPL["gekkoga<br/>Gekko_ANN_Strategies"]
```

**Mapping Logic:**
- **Time Series Strategies** [README.md:82-101]() need consistent historical OHLCV → Quandl, yahoo-finance
- **Portfolio Management** [README.md:103-109]() needs multi-asset data → Quandl (cross-asset)
- **HFT Strategies** [README.md:111-115]() need microsecond tick data → CryptoInscriber
- **Event-Driven** [README.md:117-120]() needs alternative signals → Pizzint
- **Crypto Strategies** [README.md:122-130]() need crypto-specific data → Gekko-Datasets, CryptoInscriber

**Sources:** [README.md:80-159]()

---

## Chinese Market Data Considerations

For Chinese market-specific strategies documented in [chinese.md](), the data landscape differs significantly:

**Primary Data Source:** `Tushare` [README.md:166]() is the dominant Python library for Chinese stock data

**Market-Specific Requirements:**
- Shanghai Stock Exchange (SSE) data
- Shenzhen Stock Exchange (SZSE) data
- Chinese calendar (trading days)
- CNY denomination

**Integration with Chinese Tools:**
- `easytrader` [chinese.md:18]() - Automated trading for Chinese brokers
- `openctp` [chinese.md:19]() - CTP API for Chinese futures
- `wondertrader` [chinese.md:17]() - Integrated research and trading framework

**Regulatory Considerations:** Chinese markets have specific data access restrictions and real-time data licensing requirements

**Sources:** [README.md:166](), [chinese.md:15-19]()

---

## Data Sources for Backtesting vs Live Trading

The data requirements differ significantly between backtesting and live trading environments:

### Backtesting Data Requirements

**Characteristics:**
- Historical data (static datasets)
- High volume (years of history)
- Survivorship bias considerations
- Resampling capabilities

**Preferred Sources:**
- `Quandl` - Extensive historical coverage
- `Gekko-Datasets` - Pre-formatted SQLite files
- `yahoo-finance` - Free historical access

**Used By:**
- `zipline` [README.md:198]() - Uses Quandl as primary source
- `backtrader` [README.md:201]() - Supports multiple data feeds
- `Gekko-BacktestTool` [README.md:223]() - Uses Gekko-Datasets

### Live Trading Data Requirements

**Characteristics:**
- Real-time streaming
- Low latency critical
- Continuous updates
- Market hours synchronization

**Preferred Sources:**
- Exchange APIs [README.md:232-239]() for direct market access
- `CryptoInscriber` for real-time crypto trades
- `Pizzint` for real-time event signals

**Used By:**
- `pylivetrader` [README.md:207]() - Live trading with zipline interface
- `zenbot` [README.md:212]() - Real-time crypto trading
- `catalyst` [README.md:215]() - Live crypto trading

**Sources:** [README.md:189-223](), [README.md:232-239]()

---

## Data Quality and Preprocessing Considerations

Before feeding data into AI models and trading strategies, several preprocessing steps are typically required:

**Common Data Issues:**
1. **Missing Data:** Market holidays, trading halts, delisted securities
2. **Corporate Actions:** Stock splits, dividends require adjustment
3. **Survivorship Bias:** Historical datasets may exclude delisted stocks
4. **Look-Ahead Bias:** Using future information in historical analysis

**Preprocessing Pipeline:**

```mermaid
graph LR
    RAW["Raw Data<br/>Quandl/Yahoo/Tushare"]
    CLEAN["Data Cleaning<br/>Fill gaps, Remove outliers"]
    ADJ["Adjust Prices<br/>Splits, Dividends"]
    FEATURES["Feature Engineering<br/>TA indicators"]
    NORM["Normalization<br/>Scale for ML"]
    TRAIN["Training Dataset"]
    
    RAW --> CLEAN
    CLEAN --> ADJ
    ADJ --> FEATURES
    FEATURES --> NORM
    NORM --> TRAIN
    
    TALIB["pandas_talib<br/>finta<br/>tulipnode"]
    
    FEATURES --> TALIB
    TALIB --> NORM
```

**Tools for Preprocessing:**
- `pandas_talib` [README.md:227]() - TA indicators in Pandas
- `finta` [README.md:228]() - 70+ technical indicators
- `empyrical` [README.md:186]() - Risk metrics calculation
- `alphalens` [README.md:185]() - Alpha factor analysis

**Sources:** [README.md:225-230](), [README.md:184-186]()

---

## Summary: Data Source Ecosystem

The data sources in the Awesome AI in Finance repository provide comprehensive coverage across asset classes and trading styles:

**Traditional Markets (4 sources):** Cover stocks, bonds, futures with `Quandl` as the primary aggregator
**Cryptocurrency Markets (2 sources):** Provide both real-time tick data and historical dumps
**Alternative Data (1 source):** Offers unconventional signals for event-driven strategies

**Total Coverage:** 7 data sources feeding 200+ projects across 8 major categories

**Integration Depth:** Data sources connect through multiple layers:
1. Direct API → Strategy implementations
2. TA libraries → Preprocessed features
3. Backtesting systems → Historical analysis
4. Live trading → Real-time execution

**Regional Coverage:** Global markets plus China-specific data through `Tushare`

For implementing these data sources in your trading system, refer to:
- [Trading Systems & Implementation](#5) for backtesting frameworks
- [Technical Analysis Libraries](#5.4) for data preprocessing
- [Exchange APIs & Market Access](#5.5) for live trading integration

**Sources:** [README.md:160-177](), [README.md:1-277]()

---

