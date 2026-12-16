# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [static/images/awesome-systematic-trading.jpeg](static/images/awesome-systematic-trading.jpeg)

</details>



This document provides an introduction to the awesome-systematic-trading repository, a comprehensive collection of resources for systematic (quantitative) trading. The repository serves as a central hub for traders, researchers, and developers looking to explore, develop, and implement quantitative trading strategies.

## Purpose and Scope

The awesome-systematic-trading repository aims to collect and organize high-quality resources related to systematic trading, including software libraries, academic papers, books, videos, articles, and example implementations. The content spans the entire systematic trading workflow from data acquisition and analysis to strategy development, backtesting, and deployment.

Sources: [README.md:9-18]()

## Repository Content Overview

The repository includes the following major categories of resources:

| Category | Count | Description |
|----------|-------|-------------|
| Libraries and Packages | 97+ | Software tools for research and live trading |
| Trading Strategies | 40+ | Academic and institutional trading approaches |
| Books | 55+ | Literature covering all aspects of quantitative trading |
| Videos | 23+ | Interviews and educational content |
| Blogs and Courses | Various | Online learning resources and articles |

Sources: [README.md:12-18](), [README.md:83-84]()

## Repository Structure

The repository is primarily organized as a curated collection of resources, with the main README serving as the index. Additionally, it contains a collection of implemented trading strategies in the `static/strategies` directory.

```mermaid
graph TD
    Root["awesome-systematic-trading"] --> README["README.md (Resource Index)"]
    Root --> README_zh["README_zh.md (Chinese Version)"]
    Root --> Static["static/"]
    
    Static --> Strategies["strategies/ (Example Implementations)"]
    Static --> Images["images/ (Resource Images)"]
    
    README --> LibSection["Libraries Section"]
    README --> StratSection["Strategies Section"]
    README --> BooksSection["Books Section"]
    README --> MediaSection["Videos, Blogs, Courses"]
    
    Strategies --> StratImpl["Strategy Implementations (Python)"]
```

Sources: [README.md:1-80]()

## Resource Categories

### Libraries and Packages

The repository catalogs software tools for various aspects of systematic trading, organized by functionality:

```mermaid
graph TD
    Libraries["Libraries & Packages"] --> Backtesting["Backtesting Frameworks"]
    Libraries --> TradingBots["Trading Bots"]
    Libraries --> Analytics["Analytics Tools"]
    Libraries --> BrokerAPIs["Broker APIs"]
    Libraries --> DataSources["Data Sources"]
    Libraries --> DataScience["Data Science"]
    Libraries --> ML["Machine Learning"]
    
    Backtesting --> EventDriven["Event-Driven Frameworks
    (vnpy, zipline, backtrader, etc.)"]
    
    Backtesting --> VectorBased["Vector-Based Frameworks
    (vectorbt, pysystemtrade, bt, etc.)"]
    
    Backtesting --> CryptoFrameworks["Cryptocurrency Frameworks
    (Freqtrade, Jesse, OctoBot, etc.)"]
    
    Analytics --> Indicators["Technical Indicators
    (ta-lib, pandas-ta, finta, etc.)"]
    
    Analytics --> Metrics["Performance Metrics
    (quantstats, ffn, etc.)"]
    
    Analytics --> Optimization["Portfolio Optimization
    (PyPortfolioOpt, Riskfolio-Lib, etc.)"]
    
    Analytics --> Pricing["Asset Pricing
    (tf-quant-finance, FinancePy, etc.)"]
    
    Analytics --> Risk["Risk Analysis
    (pyfolio, etc.)"]
```

Sources: [README.md:31-52](), [README.md:82-302]()

### Trading Strategies

The repository provides a catalog of trading strategies organized by asset class. Each strategy includes information about performance metrics (Sharpe ratio, volatility), rebalancing frequency, and links to academic papers. Many strategies have example implementations in Python using the QuantConnect framework.

```mermaid
graph TD
    Strategies["Trading Strategies"] --> AssetClass["By Asset Class"]
    
    AssetClass --> MultiAsset["Multi-Asset Strategies"]
    AssetClass --> Bonds["Bond Strategies"]
    AssetClass --> Commodities["Commodity Strategies"]
    AssetClass --> Currencies["Currency Strategies"]
    AssetClass --> Equities["Equity Strategies"]
    AssetClass --> Crypto["Cryptocurrency Strategies"]
    
    MultiAsset --> TrendFollowing["Trend Following"]
    MultiAsset --> PairedSwitching["Paired Switching"]
    
    Equities --> MomentumFactors["Momentum Factors"]
    Equities --> ValueFactors["Value Factors"]
    Equities --> LowVolatility["Low Volatility"]
    
    StrategyComponent["Strategy Components"] --> Signal["Signal Generation"]
    StrategyComponent --> Allocation["Portfolio Allocation"]
    StrategyComponent --> Execution["Trade Execution"]
    StrategyComponent --> RiskMgmt["Risk Management"]
```

Sources: [README.md:52-63](), [README.md:303-414]()

### Educational Resources

The repository includes extensive educational resources categorized by type and experience level:

```mermaid
graph TD
    Education["Educational Resources"] --> Books["Books"]
    Education --> Videos["Videos & Interviews"]
    Education --> Blogs["Blogs"]
    Education --> Courses["Courses"]
    
    Books --> BookCategories["Categories"]
    
    BookCategories --> Beginner["Beginner Resources"]
    BookCategories --> Biography["Biographies"]
    BookCategories --> Coding["Programming Books"]
    BookCategories --> CryptoBooks["Cryptocurrency Books"]
    BookCategories --> General["General Trading Books"]
    BookCategories --> HFT["High-Frequency Trading"]
    BookCategories --> MLBooks["Machine Learning in Finance"]
```

Sources: [README.md:62-72](), [README.md:415-568]()

## Implementation Examples

The repository includes example implementations of various trading strategies using the QuantConnect algorithmic trading platform. These examples demonstrate how academic research can be translated into practical trading algorithms.

```mermaid
graph TD
    QCAlgorithm["QuantConnect QCAlgorithm"] --> Implementations["Strategy Implementations"]
    
    Implementations --> FedModel["FED Model"]
    Implementations --> ForexCarry["Forex Carry Trade"]
    Implementations --> ValueFactor["Value Factor CAPE Effect"]
    Implementations --> CrudeOil["Crude Oil Predicts Equity"]
    Implementations --> ValueMomentum["Value and Momentum Factors"]
    Implementations --> AssetClass["Asset Class Trend Following"]
    Implementations --> FSCore["Combining F-SCORE with Reversals"]
    Implementations --> PairedSwitch["Paired Switching"]
    
    DataProviders["Data Providers"] --> Implementations
    
    DataProviders --> Quantpedia["Quantpedia"]
    DataProviders --> Quandl["Quandl"]
    
    Quantpedia --> QPBR["Bond Yields"]
    Quantpedia --> QPFutures["Futures Data"] 
    Quantpedia --> QPCAPE["CAPE Ratios"]
    
    Quandl --> QDRF["Risk-Free Rates"]
    Quandl --> QDYield["Bond Yields"]
    Quandl --> QDEcon["Economic Data"]
```

Sources: [README.md:305-308]()

## Internationalization

The repository is available in multiple languages, including English and Chinese. The README_zh.md file provides a translated version of the resource index for Chinese-speaking users.

Sources: [README.md:7](), [README_zh.md:7-9]()

## How to Use This Repository

The repository serves as a reference and resource hub. Users can:

1. Explore curated lists of tools, libraries, and frameworks for systematic trading
2. Study academic strategies with performance metrics and implementation examples
3. Access reading lists and educational resources for learning systematic trading
4. Examine example implementations to understand practical applications

For more detailed information about specific categories of resources, please refer to the following wiki pages:
- For libraries and packages details, see [Libraries and Packages](#2.1)
- For trading strategies catalog, see [Trading Strategies](#2.2)
- For educational resources, see [Educational Resources](#2.3)
- For example strategy implementations, see [Example Strategy Implementations](#3)

Sources: [README.md:76-79]()

---

# Page: Resource Catalog

# Resource Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Resource Catalog serves as the central index of all systematic trading resources collected in the awesome-systematic-trading repository. This page provides an overview of the different types of resources available and how they're organized, helping both beginners and experienced quantitative traders locate relevant tools, strategies, and educational materials.

For specific details about individual libraries, see [Libraries and Packages](#2.1). For information about implemented trading strategies, see [Trading Strategies](#2.2). For books, videos, blogs, and courses, see [Educational Resources](#2.3).

## Overview of Resource Types

The awesome-systematic-trading repository catalogs over 200 distinct resources across multiple categories:

- **97+ libraries and packages** for research and live trading
- **40+ academic trading strategies** with implementations
- **55+ books** for traders at all experience levels
- **23+ videos** and expert interviews
- **Blogs and courses** for continuous learning

These resources are carefully categorized to help users find what they need based on their requirements, trading focus, or learning objectives.

Sources: [README.md:9-18]()

## Resource Organization Structure

The repository organizes resources hierarchically, with broad categories further divided into specialized subcategories. The following diagram illustrates this organizational structure:

### Resource Catalog Organization

```mermaid
graph TD
    RC["Resource Catalog"] --> LP["Libraries & Packages"]
    RC --> TS["Trading Strategies"]
    RC --> ER["Educational Resources"]
    
    LP --> BL["Backtesting & Live Trading"]
    LP --> TB["Trading Bots"]
    LP --> AN["Analytics"]
    LP --> BA["Broker APIs"]
    LP --> DS["Data Sources"]
    LP --> DSC["Data Science"]
    LP --> ML["Machine Learning"]
    LP --> TS2["TimeSeries Analysis"]
    
    BL --> ED["Event Driven Frameworks"]
    BL --> VB["Vector Based Frameworks"]
    BL --> CF["Crypto Frameworks"]
    
    AN --> IND["Indicators"]
    AN --> MET["Metrics Computation"]
    AN --> OPT["Optimization"]
    AN --> PRC["Pricing"]
    AN --> RSK["Risk Management"]
    
    TS --> TSA["By Asset Class"]
    TSA --> BCCE["Bonds, Commodities, Currencies, Equities"]
    TSA --> CE["Commodities, Equities"]
    TSA --> CR["Crypto"]
    TSA --> CU["Currencies"]
    TSA --> EQ["Equities"]
    
    ER --> BK["Books"]
    ER --> VD["Videos"]
    ER --> BG["Blogs"]
    ER --> CR2["Courses"]
    
    BK --> BKC["By Category"]
    BKC --> BEG["Beginner"]
    BKC --> BIO["Biography"]
    BKC --> COD["Coding"]
    BKC --> GEN["General"]
    BKC --> HFT["High Frequency Trading"]
    BKC --> MLB["Machine Learning"]
```

Sources: [README.md:31-72]()

## Libraries and Packages

The libraries and packages section includes tools for different aspects of the trading pipeline, from data acquisition to backtesting and execution. The collection is particularly rich in Python libraries, reflecting the language's popularity in quantitative finance.

### Backtesting Frameworks Comparison

| Framework Type | Popular Examples | Language | Key Features |
|----------------|------------------|----------|--------------|
| Event Driven | vnpy, zipline, backtrader | Python | Realistic event processing, good for microstructure |
| Vector Based | vectorbt, pysystemtrade, bt | Python | Fast performance, simpler API |
| Cryptocurrency-specific | Freqtrade, Jesse, OctoBot | Python, Go, Rust | Specialized for crypto markets |

Sources: [README.md:87-124]()

### Libraries Ecosystem

```mermaid
graph TD
    subgraph "Systematic Trading Workflow"
        DS["Data Sources"] --> DA["Data Analysis"]
        DA --> SM["Strategy Modeling"]
        SM --> BT["Backtesting"]
        BT --> OPT["Optimization"]
        OPT --> ET["Execution & Trading"]
        ET --> PM["Performance Monitoring"]
    end
    
    subgraph "Key Libraries By Function"
        DS1["yfinance, pandas-datareader,<br/>TuShare, Quandl, AkShare"]
        DA1["pandas, numpy, scipy"]
        SM1["ta-lib, pandas-ta, finta"]
        BT1["backtrader, zipline, vectorbt"]
        OPT1["PyPortfolioOpt, Riskfolio-Lib"]
        ET1["ccxt, Ib_insync"]
        PM1["quantstats, pyfolio"]
    end
    
    DS --- DS1
    DA --- DA1
    SM --- SM1
    BT --- BT1
    OPT --- OPT1
    ET --- ET1
    PM --- PM1
```

Sources: [README.md:160-167](), [README.md:172-174](), [README.md:179-183](), [README.md:196-197](), [README.md:205-208](), [README.md:217-226]()

## Trading Strategies

The repository contains implementations of academic trading strategies across different asset classes. Each strategy includes backtest results with metrics like Sharpe ratio and volatility, along with references to the original academic papers.

### Strategy Classification

```mermaid
graph TD
    TS["Trading Strategies"]
    
    TS --> AC["By Asset Class"]
    TS --> RF["By Risk/Return Profile"]
    TS --> TH["By Time Horizon"]
    TS --> ST["By Strategy Type"]
    
    AC --> MAS["Multi-Asset"]
    AC --> EQ["Equities"]
    AC --> CM["Commodities"]
    AC --> FX["Currencies"]
    AC --> CR["Crypto"]
    
    RF --> HS["High Sharpe >0.7"]
    RF --> MS["Medium Sharpe 0.3-0.7"]
    RF --> LS["Low Sharpe <0.3"]
    
    TH --> INR["Intraday"]
    TH --> DLY["Daily"]
    TH --> WLY["Weekly"]
    TH --> MTH["Monthly"]
    TH --> YLY["Yearly"]
    
    ST --> MOM["Momentum"]
    ST --> REV["Reversal"]
    ST --> VAL["Value"]
    ST --> VOL["Volatility"]
    ST --> CAR["Carry"]
    ST --> ARB["Arbitrage"]
```

Sources: [README.md:303-414]()

### Strategy Performance Spectrum

The following table shows examples of strategies from different asset classes with their performance metrics:

| Asset Class | Strategy Example | Sharpe Ratio | Volatility | Rebalancing |
|-------------|------------------|--------------|------------|-------------|
| Multi-Asset | Asset Class Trend-Following | 0.502 | 10.4% | Monthly |
| Equities | Asset Growth Effect | 0.835 | 10.2% | Yearly |
| Crypto | Overnight Seasonality in Bitcoin | 0.892 | 20.8% | Intraday |
| Currencies | FX Carry Trade | 0.254 | 7.8% | Monthly |
| Commodities | Skewness Effect | 0.482 | 17.7% | Monthly |

Sources: [README.md:324](), [README.md:354](), [README.md:361](), [README.md:344](), [README.md:370]()

## Educational Resources

The repository includes a wealth of educational resources to help users learn about systematic trading concepts and techniques.

### Learning Resources Distribution

```mermaid
graph TD
    subgraph "Educational Resources"
        BK["Books (55+)"]
        VD["Videos (23+)"]
        BG["Blogs"]
        CR["Courses"]
    end
    
    subgraph "Experience Levels"
        BEG["Beginner"]
        INT["Intermediate"]
        ADV["Advanced"]
    end
    
    subgraph "Specialization Areas"
        GEN["General Trading"]
        QNT["Quantitative Methods"]
        ML["Machine Learning"]
        HFT["High-Frequency Trading"]
        CRP["Crypto Trading"]
    end
    
    BK --> BEG
    BK --> INT
    BK --> ADV
    
    BK --> GEN
    BK --> QNT
    BK --> ML
    BK --> HFT
    BK --> CRP
    
    VD --> QNT
    VD --> ML
    
    BG --> GEN
    BG --> QNT
    
    CR --> GEN
    CR --> ML
```

Sources: [README.md:416-578]()

## How to Use the Catalog

The Resource Catalog is designed to be navigated in multiple ways:

1. **By Resource Type**: Start with the broad category (libraries, strategies, books, etc.)
2. **By Trading Focus**: Look for resources related to specific asset classes or trading approaches
3. **By Experience Level**: For educational materials, filter by beginner, intermediate, or advanced content

For implementation examples of trading strategies, see the [Example Strategy Implementations](#3) section of the wiki, which provides detailed explanations of selected strategies from the repository.

## Relation to Strategy Implementations

The Resource Catalog serves as a reference index, while the actual implementations of trading strategies can be found in the repository's `static/strategies` directory. These implementations showcase how the theoretical strategies can be coded using the libraries mentioned in the catalog.

```mermaid
graph LR
    subgraph "Resource Catalog"
        LP["Libraries & Packages"]
        TS["Trading Strategies Papers"]
        ER["Educational Resources"]
    end
    
    subgraph "Example Implementations"
        FED["FED Model"]
        VALF["Value Factor"]
        CRDO["Crude Oil Strategy"]
        FSCO["F-Score Strategy"]
        ASST["Asset Class Trend"]
    end
    
    LP --> FED
    LP --> VALF
    LP --> CRDO
    LP --> FSCO
    LP --> ASST
    
    TS --> FED
    TS --> VALF
    TS --> CRDO
    TS --> FSCO
    TS --> ASST
```

Sources: [README.md:303-308]()

The Resource Catalog is actively maintained and regularly updated with new resources. Users are encouraged to explore each category in depth by referring to the specialized wiki pages for [Libraries and Packages](#2.1), [Trading Strategies](#2.2), and [Educational Resources](#2.3).

---

# Page: Libraries and Packages

# Libraries and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the extensive collection of libraries and packages within the awesome-systematic-trading repository, which includes 97 different tools for systematic/quantitative trading implementation. These libraries cover everything from backtesting frameworks to data acquisition, analytics, trade execution, and visualization. The focus is primarily on Python-based tools, though libraries in other languages are also cataloged.

For information about implementing specific trading strategies, see [Trading Strategies](#2.2). For books, videos, and educational content, see [Educational Resources](#2.3).

## Library Ecosystem Overview

The systematic trading ecosystem consists of interconnected libraries serving different functions in the trading workflow. Below is a categorization of the key library types:

```mermaid
flowchart TD
    subgraph "Systematic Trading Library Ecosystem"
        BT["Backtesting & Live Trading"]
        TB["Trading Bots"]
        A["Analytics"]
        BA["Broker APIs"]
        DS["Data Sources"]
        DSC["Data Science"]
        DB["Databases"]
        GC["Graph Computation"]
        ML["Machine Learning"]
        TS["Time Series Analysis"]
        VIZ["Visualization"]
    end
    
    BT --> |"includes"| ED["Event-Driven\nvnpy, zipline, backtrader"]
    BT --> |"includes"| VB["Vector-Based\nvectorbt, pysystemtrade"]
    BT --> |"includes"| CF["Crypto Frameworks\nFreqtrade, Jesse"]
    
    A --> |"includes"| IND["Indicators\nta-lib, pandas-ta"]
    A --> |"includes"| MET["Metrics\nquantstats, ffn"]
    A --> |"includes"| OPT["Optimization\nPyPortfolioOpt"]
    A --> |"includes"| PRC["Pricing\nFinancePy, tf-quant-finance"]
    A --> |"includes"| RSK["Risk\npyfolio"]
```

Sources: [README.md:31-52]()

## Backtesting and Live Trading

Backtesting frameworks allow traders to test strategies on historical data before deploying them to real markets. The repository categorizes these frameworks into different approaches:

### Event-Driven Frameworks

Event-driven frameworks process market events sequentially to simulate realistic trading conditions, making them more accurate but computationally intensive.

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| vnpy | Python-based open source quantitative trading system framework | ![GitHub stars](https://badgen.net/github/stars/vnpy/vnpy) | Python |
| zipline | Pythonic algorithmic trading library (formerly used by Quantopian) | ![GitHub stars](https://badgen.net/github/stars/quantopian/zipline) | Python |
| backtrader | Event-driven Python backtesting library for trading strategies | ![GitHub stars](https://badgen.net/github/stars/mementum/backtrader) | Python |
| QuantConnect | Lean Algorithmic Trading Engine supporting Python and C# | ![GitHub stars](https://badgen.net/github/stars/QuantConnect/Lean) | Python, C# |

Sources: [README.md:89-112]()

### Vector-Based Frameworks

Vector-based frameworks process historical data as vectors, offering significantly faster backtesting at the expense of some realism.

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| vectorbt | Uses pandas and NumPy objects accelerated by Numba for high-speed backtesting | ![GitHub stars](https://badgen.net/github/stars/polakowski/vectorbt) | Python |
| pysystemtrade | Systematic trading library based on Rob Carver's book | ![GitHub stars](https://badgen.net/github/stars/robcarver17/pysystemtrade) | Python |
| bt | Flexible backtesting based on Algo and Strategy Tree patterns | ![GitHub stars](https://badgen.net/github/stars/pmorissette/bt) | Python |

Sources: [README.md:115-122]()

### Cryptocurrency-Specific Frameworks

Specialized frameworks for backtesting and trading cryptocurrency strategies:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Freqtrade | Free and open source crypto trading bot with backtesting, plotting and optimization | ![GitHub stars](https://badgen.net/github/stars/freqtrade/freqtrade) | Python |
| Jesse | Advanced crypto trading framework for strategy research and definition | ![GitHub stars](https://badgen.net/github/stars/jesse-ai/jesse) | Python |
| OctoBot | Cryptocurrency trading bot for TA, arbitrage and social trading | ![GitHub stars](https://badgen.net/github/stars/Drakkar-Software/OctoBot) | Python |

Sources: [README.md:124-136]()

### Backtesting Implementation Flow

The diagram below shows typical backtesting system architecture:

```mermaid
flowchart TD
    Data[("Historical Data")] --> Preprocess["Data Preprocessing"]
    Preprocess --> BTEngine["Backtesting Engine"]
    
    BTEngine --> |"For Event-Driven"| EventLoop["Event Loop"]
    EventLoop --> OrderProc["Order Processing"]
    OrderProc --> PerfCalc1["Performance Calculation"]
    
    BTEngine --> |"For Vector-Based"| VectorOps["Vector Operations"]
    VectorOps --> PerfCalc2["Performance Calculation"]
    
    PerfCalc1 --> Results["Performance Metrics\n(Returns, Sharpe, Drawdown)"]
    PerfCalc2 --> Results
    
    Results --> Visualization["Performance Visualization"]
    Results --> Optimization["Parameter Optimization"]
    Optimization --> |"Feedback"| BTEngine
```

Sources: [README.md:87-122]()

## Trading Bots

Trading bots are automated systems that execute trading strategies without human intervention. The repository includes several implementations:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Blackbird | Bitcoin arbitrage: long/short market-neutral strategy | ![GitHub stars](https://badgen.net/github/stars/butor/blackbird) | C++ |
| bitcoin-arbitrage | Bitcoin arbitrage opportunity detector | ![GitHub stars](https://badgen.net/github/stars/maxme/bitcoin-arbitrage) | Python |
| ThetaGang | IBKR bot for collecting premium through options strategies | ![GitHub stars](https://badgen.net/github/stars/brndnmtthws/thetagang) | Python |
| PyTrendFollow | Systematic futures trading using trend following | ![GitHub stars](https://badgen.net/github/stars/chrism2671/PyTrendFollow) | Python |

Sources: [README.md:138-151]()

## Analytics Libraries

Analytics libraries provide tools for market analysis, technical indicators, performance metrics, and portfolio optimization.

### Technical Indicators

Libraries that implement common technical analysis indicators:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| ta-lib | Python wrapper for TA-LIB with 150+ technical indicators | ![GitHub stars](https://badgen.net/github/stars/mrjbq7/ta-lib) | Python |
| pandas-ta | Pandas extension with 130+ indicators and candlestick patterns | ![GitHub stars](https://badgen.net/github/stars/twopirllc/pandas-ta) | Python |
| finta | Common financial technical indicators in Pandas | ![GitHub stars](https://badgen.net/github/stars/peerchemist/finta) | Python |
| ta-rust | Technical analysis library for Rust | ![GitHub stars](https://badgen.net/github/stars/greyblake/ta-rs) | Rust |

Sources: [README.md:154-165]()

### Metrics Computation

Libraries for calculating performance and risk metrics:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| quantstats | Portfolio analytics for quants | ![GitHub stars](https://badgen.net/github/stars/ranaroussi/quantstats) | Python |
| ffn | Financial function library for Python | ![GitHub stars](https://badgen.net/github/stars/pmorissette/ffn) | Python |

Sources: [README.md:166-174]()

### Optimization

Libraries for portfolio optimization and strategy parameter tuning:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| PyPortfolioOpt | Portfolio optimization including efficient frontier, Black-Litterman, HRP | ![GitHub stars](https://badgen.net/github/stars/robertmartin8/PyPortfolioOpt) | Python |
| Riskfolio-Lib | Portfolio optimization and quantitative strategic asset allocation | ![GitHub stars](https://badgen.net/github/stars/dcajasn/Riskfolio-Lib) | Python |
| empyrial | Python-based quantitative investment library | ![GitHub stars](https://badgen.net/github/stars/ssantoshp/Empyrial) | Python |
| Deepdow | Portfolio optimization using deep learning | ![GitHub stars](https://badgen.net/github/stars/jankrepl/deepdow) | Python |

Sources: [README.md:175-184]()

### Pricing

Libraries for pricing financial instruments:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| tf-quant-finance | High-performance TensorFlow library for quantitative finance from Google | ![GitHub stars](https://badgen.net/github/stars/google/tf-quant-finance) | Python |
| FinancePy | Library for pricing and risk-management of financial derivatives | ![GitHub stars](https://badgen.net/github/stars/domokane/FinancePy) | Python |
| PyQL | Python wrapper of the QuantLib pricing library | ![GitHub stars](https://badgen.net/github/stars/enthought/pyql) | Python |

Sources: [README.md:185-192]()

### Risk Assessment

Libraries for risk analysis:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| pyfolio | Portfolio and risk analytics in Python | ![GitHub stars](https://badgen.net/github/stars/quantopian/pyfolio) | Python |

Sources: [README.md:193-198]()

## Broker APIs

Broker APIs enable automated trading systems to connect to exchanges and brokers for order execution:

```mermaid
flowchart TD
    subgraph "Trading System"
        Strategy["Trading Strategy"] --> API["Broker API Library"]
    end
    
    API --> |"Orders"| Exchange1["Traditional Brokers\n(Interactive Brokers)"]
    API --> |"Orders"| Exchange2["Crypto Exchanges\n(100+ via ccxt)"]
    
    Exchange1 --> |"Executions\nAccount Data"| API
    Exchange2 --> |"Executions\nAccount Data"| API
```

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| ccxt | Cryptocurrency trading API for 100+ exchanges | ![GitHub stars](https://badgen.net/github/stars/ccxt/ccxt) | JS/Python/PHP |
| Ib_insync | Python sync/async framework for Interactive Brokers | ![GitHub stars](https://badgen.net/github/stars/erdewit/ib_insync) | Python |
| Coinnect | Rust library for crypto exchanges REST API | ![GitHub stars](https://badgen.net/github/stars/hugues31/coinnect) | Rust |
| PENDAX | SDK for trading with FTX, FTXUS, OKX, Bybit and more | ![GitHub stars](https://badgen.net/github/stars/CompendiumFi/PENDAX-SDK) | JavaScript |

Sources: [README.md:199-210]()

## Data Sources

Data is fundamental to systematic trading. The repository includes libraries for accessing various data sources:

### General Market Data

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| OpenBB Terminal | Investment research terminal | ![GitHub stars](https://badgen.net/github/stars/OpenBB-finance/OpenBBTerminal) | Python |
| TuShare | Utility for crawling historical data of China stocks | ![GitHub stars](https://badgen.net/github/stars/waditu/tushare) | Python |
| yfinance | Download market data from Yahoo Finance | ![GitHub stars](https://badgen.net/github/stars/ranaroussi/yfinance) | Python |
| pandas-datareader | Data access for pandas from various sources | ![GitHub stars](https://badgen.net/github/stars/pydata/pandas-datareader) | Python |
| Quandl | Access to millions of financial and economic datasets | ![GitHub stars](https://badgen.net/github/stars/quandl/quandl-python) | Python |
| Investpy | Financial data extraction from Investing.com | ![GitHub stars](https://badgen.net/github/stars/alvarobartt/investpy) | Python |

Sources: [README.md:212-227]()

### Cryptocurrency Data

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Cryptofeed | Cryptocurrency exchange websocket data feed handler | ![GitHub stars](https://badgen.net/github/stars/bmoscon/cryptofeed) | Python |
| Gekko-Datasets | Gekko trading bot dataset dumps in SQLite format | ![GitHub stars](https://badgen.net/github/stars/xFFFFF/Gekko-Datasets) | Python |
| CryptoInscriber | Download live historical trade data from crypto exchanges | ![GitHub stars](https://badgen.net/github/stars/Optixal/CryptoInscriber) | Python |
| Crypto Lake | High frequency order book & trade data for crypto | ![GitHub stars](https://badgen.net/github/stars/crypto-lake/lake-api) | Python |

Sources: [README.md:228-237]()

## Supporting Libraries

In addition to trading-specific libraries, the repository includes supporting libraries that are essential for building complete trading systems:

### Data Science

Core libraries for data manipulation and analysis:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| TensorFlow | Machine learning framework | ![GitHub stars](https://badgen.net/github/stars/tensorflow/tensorflow) | Python |
| Pytorch | Tensors and neural networks with GPU acceleration | ![GitHub stars](https://badgen.net/github/stars/pytorch/pytorch) | Python |
| Pandas | Data analysis and manipulation library | ![GitHub stars](https://badgen.net/github/stars/pandas-dev/pandas) | Python |
| Numpy | Fundamental package for scientific computing | ![GitHub stars](https://badgen.net/github/stars/numpy/numpy) | Python |
| Scikit-learn | Machine learning in Python | ![GitHub stars](https://badgen.net/github/stars/scikit-learn/scikit-learn) | Python |

Sources: [README.md:238-251]()

### Databases

Specialized databases for time-series financial data:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Marketstore | DataFrame server for financial timeseries data | ![GitHub stars](https://badgen.net/github/stars/alpacahq/marketstore) | Go |
| Tectonicdb | Fast, compressed database for order book ticks | ![GitHub stars](https://badgen.net/github/stars/0b01/tectonicdb) | Rust |
| ArcticDB | High performance datastore for time series data from Man Group | ![GitHub stars](https://badgen.net/github/stars/man-group/ArcticDB) | Python |

Sources: [README.md:252-261]()

### Graph Computation

Libraries for building computational graphs and parallel data processing:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Ray | Framework for building distributed applications | ![GitHub stars](https://badgen.net/github/stars/ray-project/ray) | Python |
| Dask | Parallel computing with task scheduling in Python | ![GitHub stars](https://badgen.net/github/stars/dask/dask) | Python |
| Incremental | Library for building complex computations that update efficiently | ![GitHub stars](https://badgen.net/github/stars/janestreet/incremental) | OCaml |
| Man MDF | Data-flow programming toolkit for Python | ![GitHub stars](https://badgen.net/github/stars/man-group/mdf) | Python |

Sources: [README.md:262-271]()

### Machine Learning

Libraries specialized for applying machine learning to trading:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| QLib | AI-oriented quantitative investment platform from Microsoft | ![GitHub stars](https://badgen.net/github/stars/microsoft/qlib) | Python |
| FinRL | Deep reinforcement learning framework for finance | ![GitHub stars](https://badgen.net/github/stars/AI4Finance-Foundation/FinRL) | Python |
| MlFinLab | Machine learning tools for finance | ![GitHub stars](https://badgen.net/github/stars/hudson-and-thames/mlfinlab) | Python |
| TradingGym | Trading environment for reinforcement learning | ![GitHub stars](https://badgen.net/github/stars/Yvictor/TradingGym) | Python |

Sources: [README.md:272-283]()

### Time Series Analysis

Libraries for time series forecasting and analysis:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| Prophet | Forecasting tool for time series from Facebook | ![GitHub stars](https://badgen.net/github/stars/facebook/prophet) | Python |
| statsmodels | Statistical models, tests, and data exploration | ![GitHub stars](https://badgen.net/github/stars/statsmodels/statsmodels) | Python |
| tsfresh | Automatic extraction of relevant features from time series | ![GitHub stars](https://badgen.net/github/stars/blue-yonder/tsfresh) | Python |
| pmdarima | ARIMA models in Python (equivalent to R's auto.arima) | ![GitHub stars](https://badgen.net/github/stars/alkaline-ml/pmdarima) | Python |

Sources: [README.md:284-293]()

### Visualization

Libraries for visualizing trading data and results:

| Library | Description | Stars | Language |
|---------|-------------|-------|----------|
| D-Tale | Flask + React tool for visualizing pandas data structures | ![GitHub stars](https://badgen.net/github/stars/man-group/dtale) | Python |
| mplfinance | Financial markets data visualization using Matplotlib | ![GitHub stars](https://badgen.net/github/stars/matplotlib/mplfinance) | Python |
| btplotting | Plotting for backtests and live data from backtrader | ![GitHub stars](https://badgen.net/github/stars/happydasch/btplotting) | Python |

Sources: [README.md:294-302]()

## End-to-End Trading System Example

The diagram below shows how different libraries might be integrated into a complete trading system:

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        yfinance["yfinance"] --> |"Raw Market Data"| pandas["Pandas"]
        Quandl["Quandl"] --> |"Economic Data"| pandas
    end
    
    subgraph "Analysis & Strategy"
        pandas --> |"Cleaned Data"| pandas_ta["pandas-ta"]
        pandas_ta --> |"Technical Indicators"| vectorbt["vectorbt"]
        pandas --> |"Price Data"| vectorbt
        Prophet["Prophet"] --> |"Forecasts"| vectorbt
    end
    
    subgraph "Backtesting & Optimization"
        vectorbt --> |"Backtest Results"| PyPortfolioOpt["PyPortfolioOpt"]
        vectorbt --> |"Performance Metrics"| quantstats["quantstats"]
        vectorbt --> |"Risk Analysis"| pyfolio["pyfolio"]
    end
    
    subgraph "Visualization"
        quantstats --> |"Reports"| mplfinance["mplfinance"]
        pyfolio --> |"Risk Charts"| mplfinance
    end
    
    subgraph "Execution"
        PyPortfolioOpt --> |"Optimized Weights"| Strategy["Trading Strategy"]
        Strategy --> |"Order Generation"| Ib_insync["Ib_insync"]
        Ib_insync --> |"Order Execution"| Broker["Interactive Brokers"]
    end
```

Sources: [README.md:82-302]()

This diagram demonstrates how various libraries can be combined to create a complete systematic trading workflow - from data acquisition through analysis, backtesting, optimization, and finally to live trading execution.

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the academic trading strategies cataloged in the awesome-systematic-trading repository. It describes how these strategies are organized and what performance metrics are tracked. For implementation details of specific strategies, see [Example Strategy Implementations](#3).

## Overview

The repository contains over 40 academic trading strategies, each categorized by asset class and ordered by performance metrics. These strategies are sourced from academic papers and institutional research, providing a rich foundation for systematic traders.

Trading strategies in the repository are implemented primarily using the QuantConnect algorithmic trading platform, with Python implementations available in the repository's static/strategies directory.

```mermaid
graph TD
    subgraph "Strategy Catalog Organization"
        strategies["Trading Strategies Catalog"]
        assetClasses["Asset Class Categories"]
        metrics["Performance Metrics"]
        implementation["Implementation Details"]
        papers["Academic Sources"]
        
        strategies --> assetClasses
        strategies --> metrics
        strategies --> implementation
        strategies --> papers
    end
    
    assetClasses --> multiAsset["Multi-Asset Strategies"]
    assetClasses --> singleAsset["Single-Asset Strategies"]
    
    multiAsset --> bc["Bonds+Commodities\nCurrencies+Equities"]
    multiAsset --> bce["Bonds+Commodities\nEquities+REITs"]
    multiAsset --> be["Bonds+Equities"]
    multiAsset --> ber["Bonds+Equities+REITs"]
    
    singleAsset --> com["Commodities"]
    singleAsset --> crypto["Cryptocurrencies"]
    singleAsset --> cur["Currencies"]
    singleAsset --> eq["Equities"]
    
    metrics --> sharpe["Sharpe Ratio"]
    metrics --> vol["Volatility"]
    metrics --> rebal["Rebalancing\nFrequency"]
    
    implementation --> qc["QuantConnect\nImplementations"]
    
    papers --> links["Academic Paper\nReferences"]
```

Sources: [README.md:53-63](), [README.md:303-307]()

## Strategy Metrics and Classification

Each strategy in the catalog is assessed using several key metrics:

| Metric | Description |
|--------|-------------|
| Sharpe Ratio | Risk-adjusted return measure (higher is better) |
| Volatility | Standard deviation of returns (measure of risk) |
| Rebalancing Frequency | How often the strategy adjusts positions (daily, weekly, monthly, etc.) |

Strategies are organized primarily by asset classes they trade and secondarily by performance (descending order of Sharpe ratio).

### Asset Class Distribution

The repository contains strategies across multiple asset class combinations, with the largest concentration in equity strategies.

```mermaid
pie
    title "Distribution of Strategies by Asset Class"
    "Equities" : 29
    "Commodities" : 5
    "Currencies" : 4
    "Cryptocurrencies" : 2
    "Bonds+Equities" : 2
    "Bonds+Commodities+Equities+REITs" : 2
    "Bonds+Commodities+Currencies+Equities" : 2
    "Bonds+Equities+REITs" : 1
```

Sources: [README.md:313-350](), [README.md:367-413]()

## Strategy Implementation Framework

Most strategies in the repository are implemented using QuantConnect's algorithmic trading platform. The implementations follow a consistent pattern, inheriting from the QCAlgorithm base class.

```mermaid
graph TD
    subgraph "Strategy Implementation Model"
        QCAlgorithm["QCAlgorithm\nBase Class"]
        Strategy["Specific Strategy\nImplementation"]
        DataSources["Data Sources\n(Quantpedia, Quandl, etc.)"]
        
        QCAlgorithm --> Strategy
        DataSources --> Strategy
        
        Strategy --> Initialize["Initialize()"]
        Strategy --> OnData["OnData(slice)"]
        Strategy --> plotting["Custom Analysis\nand Visualization"]
        
        Initialize --> universe["Universe Selection"]
        Initialize --> subscription["Data Subscription"]
        Initialize --> parameters["Strategy Parameters"]
        
        OnData --> signals["Signal Generation"]
        OnData --> position["Position Sizing"]
        OnData --> execution["Order Execution"]
    end
```

Sources: [README.md:315-317](), [README.md:368-370]()

### Example Strategy Categories

The following tables provide an overview of strategies in the repository, organized by asset class.

#### Multi-Asset Strategies

##### Bonds, Commodities, Currencies, Equities

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Time Series Momentum Effect | 0.576 | 20.5% | Monthly | QuantConnect |
| Short Term Reversal with Futures | -0.05 | 12.3% | Weekly | QuantConnect |

##### Bonds, Commodities, Equities, REITs

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Asset Class Trend-Following | 0.502 | 10.4% | Monthly | QuantConnect |
| Momentum Asset Allocation Strategy | 0.321 | 11% | Monthly | QuantConnect |

##### Bonds, Equities

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Paired Switching | 0.691 | 9.5% | Quarterly | QuantConnect |
| FED Model | 0.369 | 14.3% | Monthly | QuantConnect |

Sources: [README.md:313-332]()

#### Single-Asset Strategies

##### Commodities

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Skewness Effect in Commodities | 0.482 | 17.7% | Monthly | QuantConnect |
| Return Asymmetry Effect in Commodity Futures | 0.239 | 13.4% | Monthly | QuantConnect |
| Momentum Effect in Commodities | 0.14 | 20.3% | Monthly | QuantConnect |
| Term Structure Effect in Commodities | 0.128 | 23.1% | Monthly | QuantConnect |
| Trading WTI/BRENT Spread | -0.199 | 11.6% | Daily | QuantConnect |

##### Cryptocurrencies

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Overnight Seasonality in Bitcoin | 0.892 | 20.8% | Intraday | QuantConnect |
| Rebalancing Premium in Cryptocurrencies | 0.698 | 27.5% | Daily | QuantConnect |

Sources: [README.md:344-356]()

### Equity Strategies

Due to the large number of equity strategies in the repository, below is a sample of the highest-performing equity strategies based on Sharpe ratio:

| Strategy | Sharpe Ratio | Volatility | Rebalancing | Implementation |
|----------|--------------|------------|-------------|----------------|
| Asset Growth Effect | 0.835 | 10.2% | Yearly | QuantConnect |
| Short Term Reversal Effect in Stocks | 0.816 | 21.4% | Weekly | QuantConnect |
| Reversal During Earnings-Announcements | 0.785 | 25.7% | Daily | QuantConnect |
| Size Factor – Small Capitalization Stocks Premium | 0.747 | 11.1% | Yearly | QuantConnect |
| Low Volatility Factor Effect in Stocks | 0.717 | 11.5% | Monthly | QuantConnect |

Sources: [README.md:367-376]()

## Strategy Implementation Workflow

The repository provides a consistent implementation workflow for all strategies, as shown below:

```mermaid
flowchart TD
    subgraph "Strategy Implementation Workflow"
        A["Academic Paper"] --> B["Strategy Design"]
        B --> C["QuantConnect Implementation"]
        C --> D["Backtest"]
        D --> E["Performance Analysis"]
        
        B -.-> F["Data Requirements"]
        B -.-> G["Parameters"]
        B -.-> H["Signal Generation Logic"]
        
        C --> I["Initialize()"]
        C --> J["OnData()"]
        
        I --> K["Set universe"]
        I --> L["Subscribe data"]
        I --> M["Set parameters"]
        
        J --> N["Generate signals"]
        J --> O["Size positions"]
        J --> P["Execute orders"]
        
        D --> Q["Historical performance"]
        E --> R["Sharpe Ratio"]
        E --> S["Volatility"]
        E --> T["Drawdowns"]
    end
```

Sources: [README.md:315-317](), [README.md:368-370]()

## Strategy Location and Access

The trading strategies in the repository are organized as follows:

```mermaid
graph TD
    subgraph "Repository Structure"
        repo["awesome-systematic-trading"]
        static["static/"]
        strategies["strategies/"]
        
        repo --> static
        static --> strategies
        
        strategies --> strategyFiles["Individual Strategy\nImplementation Files"]
        
        strategyFiles --> FedModel["FED Model Strategy\n.py files"]
        strategyFiles --> ForexCarry["Forex Carry Trade\n.py files"]
        strategyFiles --> ValueFactor["Value Factor CAPE\n.py files"]
        strategyFiles --> CrudeOil["Crude Oil Strategy\n.py files"]
        strategyFiles --> AssetClass["Asset Class Trend\n.py files"]
        strategyFiles --> FSCore["F-Score Reversals\n.py files"] 
    end
```

Sources: [README.md:303-307](), [README.md:315-317]()

## Accessing Strategy Details

The repository provides links to both the academic sources (papers) and implementation code for each strategy. While the original implementation links were provided in the README, the strategies are now hosted at paperswithbacktest.com for a more comprehensive presentation.

For detailed examination of specific strategy implementations, refer to the [Example Strategy Implementations](#3) section which provides in-depth analysis of selected strategies from the repository.

Sources: [README.md:303-307](), [README.md:20-25]()

---

# Page: Educational Resources

# Educational Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Educational Resources section of the awesome-systematic-trading repository provides a comprehensive collection of learning materials for both beginners and advanced practitioners in systematic and quantitative trading. This section catalogs 55+ books across multiple categories, 23+ videos and interviews, various blogs, and online courses that cover systematic trading methodologies, quantitative analysis, algorithmic development, and machine learning applications in finance.

For trading strategy implementations and code examples, see [Example Strategy Implementations](#3), and for specific libraries and tools, refer to [Libraries and Packages](#2.1).

## Resource Structure

The educational resources in this repository are organized into four main categories:

```mermaid
graph TD
    Resource["Educational Resources"] --> Books["Books (55+)"]
    Resource --> Videos["Videos & Interviews (23+)"]
    Resource --> Blogs["Blogs & Articles"]
    Resource --> Courses["Online Courses"]
    
    Books --> BookCategories["Categories by Expertise Level<br/>and Domain Knowledge"]
    Videos --> VideoTopics["Topics: Machine Learning,<br/>Algorithmic Trading, Interviews"]
    Blogs --> BlogFocus["Focus: Trading Strategies,<br/>Market Analysis, Code Examples"]
    Courses --> CourseProviders["Providers: Universities,<br/>Private Organizations, Free Resources"]
    
    classDef default font-size:14px;
```

Sources: [README.md:62-73]()

## Books Collection

The repository contains 55+ books categorized by experience level and subject matter, helping users find appropriate resources for their specific learning needs.

### Book Categories

```mermaid
graph TD
    Books["Books Collection"] --> Beginner["Beginner Books"]
    Books --> Biography["Trading Biographies"]
    Books --> Coding["Programming & Implementation"]
    Books --> Crypto["Cryptocurrency Trading"]
    Books --> General["General Trading Strategies"]
    Books --> HFT["High Frequency Trading"]
    Books --> ML["Machine Learning in Finance"]
    
    Beginner --> BegGuides["Market Basics &<br/>Entry-Level Guides"]
    Coding --> PythonBooks["Python for Finance<br/>& Algorithmic Trading"]
    General --> StratBooks["Strategy Development<br/>& Optimization"]
    HFT --> MicroBooks["Market Microstructure<br/>& Execution"]
    ML --> MLBooks["ML Applications<br/>in Trading"]
    
    classDef default font-size:14px;
```

Sources: [README.md:62-70](), [README.md:416-517]()

### Highlighted Books by Category

| Category | Notable Titles | Focus Area |
|----------|---------------|------------|
| Beginner | "A Beginner's Guide to the Stock Market", "How to Day Trade for a Living" | Market fundamentals, basic trading concepts |
| Coding | "Python for Finance", "Algorithmic Trading with Python" | Implementation of trading strategies in code |
| General | "Systematic Trading", "Building Winning Algorithmic Trading Systems" | Strategy development and optimization |
| Machine Learning | "Advances in Financial Machine Learning", "Machine Learning for Algorithmic Trading" | AI applications in finance |
| High Frequency Trading | "Inside the Black Box", "Algorithmic and High-Frequency Trading" | Market microstructure and HFT systems |

Sources: [README.md:421-490]()

## Video Resources

The repository includes 23+ educational videos and interviews covering various aspects of algorithmic and systematic trading, with a strong focus on machine learning applications.

### Video Distribution by Topic

```mermaid
graph LR
    Videos["Video Resources"] --> ML["Machine Learning<br/>Applications"]
    Videos --> Interview["Expert Interviews"]
    Videos --> Tutorial["Tutorials & Webinars"]
    Videos --> Strategy["Strategy Development"]
    
    ML --> MLTS["ML for Time Series"]
    ML --> MLDL["Deep Learning<br/>for Finance"]
    ML --> MLRL["Reinforcement<br/>Learning"]
    
    Interview --> ChatTraders["Chat with Traders<br/>Episodes"]
    Interview --> BetterSys["Better System<br/>Trader Episodes"]
    
    Tutorial --> Implementation["Code Implementation"]
    Tutorial --> Backtest["Backtesting Techniques"]
    
    Strategy --> Algo["Algorithmic Strategies"]
    Strategy --> Crypto["Cryptocurrency Trading"]
    
    classDef default font-size:14px;
```

Sources: [README.md:519-545]()

### Key Video Resources

The repository catalogs videos from various content creators, including:

1. Instructional series like Sentdex's "Python programming for Finance" and "Machine Learning for Forex"
2. Webinars from QuantInsti and Quantopian
3. Interview series like "Chat with Traders" featuring industry professionals
4. Academic presentations on advanced topics like deep reinforcement learning

Many videos have high engagement (1,000+ likes), indicating their popularity and usefulness within the trading community.

Sources: [README.md:522-544]()

## Blog Resources

The repository maintains a curated list of blogs focused on systematic trading, quantitative analysis, and algorithmic development.

### Blog Categories and Content

```mermaid
graph TD
    Blogs["Blog Resources"] --> Quant["Quantitative Analysis<br/>Blogs"]
    Blogs --> Algo["Algorithmic Trading<br/>Blogs"]
    Blogs --> ML["Machine Learning<br/>in Finance Blogs"]
    Blogs --> Research["Research-Focused<br/>Blogs"]
    
    Quant --> QStrategy["Strategy Development"]
    Quant --> QBacktest["Backtesting Methodology"]
    
    Algo --> AImplementation["Implementation Examples"]
    Algo --> APlatforms["Trading Platforms"]
    
    ML --> MLModels["Model Development"]
    ML --> MLApplication["Real-world Applications"]
    
    Research --> RAcademic["Academic Research"]
    Research --> RIndustry["Industry Trends"]
    
    classDef default font-size:14px;
```

Sources: [README.md:548-562]()

Key blogs include:
- Quantstart for machine learning applications in trading
- RobotWealth for practical implementation examples
- AAA Quants and Blackarbs for research-focused content
- Proof Engineering for technical insights on trading platforms

Sources: [README.md:552-561]()

## Courses

The repository includes a selection of online courses from academic institutions, private organizations, and individual creators, covering various aspects of algorithmic trading.

### Course Providers and Topics

| Provider | Course Topics | Format |
|----------|---------------|--------|
| Universities (NYU, Georgia Tech) | Machine Learning in Finance, Reinforcement Learning | Academic coursework |
| Coursera | Guided Tour of ML in Finance, Reinforcement Learning | Online lectures with assignments |
| Udacity | AI for Trading, ML for Trading | Project-based learning |
| Specialized platforms | Algorithmic Trading for Cryptocurrencies, Systematic Trading | Focused practical courses |
| Research organizations | Hudson and Thames Quantitative Research | Research-based learning |

Sources: [README.md:564-578]()

## Using Educational Resources Effectively

To make the most of these educational resources, consider following this learning path:

1. **For beginners**: Start with introductory books like "A Beginner's Guide to the Stock Market" and beginner-focused videos
2. **For intermediate learners**: Progress to technical books on strategy development and Python implementation
3. **For advanced users**: Explore machine learning applications through specialized books, courses, and research blogs

The resources in this repository allow users to learn theoretical concepts and immediately apply them using the libraries and strategy implementations documented in other sections.

Sources: [README.md:12-18](), [README.md:419-446]()

## Integration with Repository Components

The educational resources complement other components of the awesome-systematic-trading repository:

```mermaid
graph TD
    Repository["awesome-systematic-trading<br/>Repository"] --> Resources["Educational Resources"]
    Repository --> Libraries["Libraries & Packages"]
    Repository --> Strategies["Trading Strategies"]
    Repository --> Examples["Example Implementations"]
    
    Resources --> Books["Books"]
    Resources --> Videos["Videos"]
    Resources --> Blogs["Blogs"]
    Resources --> Courses["Courses"]
    
    Libraries --> Backtesting["Backtesting Frameworks"]
    Libraries --> Analytics["Analytics Tools"]
    Libraries --> DataSources["Data Sources"]
    
    Strategies --> Papers["Academic Papers"]
    Strategies --> Implementation["Implementation Examples"]
    
    Examples --> Fed["FED Model Strategy"]
    Examples --> Momentum["Value & Momentum Strategies"]
    Examples --> Trend["Trend Following Strategies"]
    
    Books --> Implementation
    Videos --> Implementation
    Courses --> Implementation
    
    classDef default font-size:14px;
```

Sources: [README.md:9-18](), [README.md:31-53]()

The educational resources section serves as the knowledge foundation that helps users understand and effectively utilize the other components of the repository, creating a comprehensive ecosystem for systematic trading research and implementation.

---

# Page: Example Strategy Implementations

# Example Strategy Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [static/strategies/asset-class-momentum-rotational-system.py](static/strategies/asset-class-momentum-rotational-system.py)
- [static/strategies/asset-class-trend-following.py](static/strategies/asset-class-trend-following.py)
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py](static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py)
- [static/strategies/crude-oil-predicts-equity-returns.py](static/strategies/crude-oil-predicts-equity-returns.py)
- [static/strategies/fed-model.py](static/strategies/fed-model.py)
- [static/strategies/fx-carry-trade.py](static/strategies/fx-carry-trade.py)
- [static/strategies/paired-switching.py](static/strategies/paired-switching.py)
- [static/strategies/value-and-momentum-factors-across-asset-classes.py](static/strategies/value-and-momentum-factors-across-asset-classes.py)
- [static/strategies/value-factor-effect-within-countries.py](static/strategies/value-factor-effect-within-countries.py)

</details>



## Introduction

This page provides an overview of the sample trading strategies implemented in the awesome-systematic-trading repository. These implementations serve as practical examples of systematic trading strategies based on academic research, most of which are referenced from Quantpedia. Each strategy is implemented as a QuantConnect algorithm, providing a working example that can be backtested and potentially deployed.

For a catalog of academic trading strategy papers, see [Trading Strategies](#2.2).

## Implementation Framework

All the example strategies in this repository are implemented using the QuantConnect algorithmic trading platform. Each strategy inherits from the `QCAlgorithm` base class which provides the core functionality for strategy development and execution.

```mermaid
graph TD
    QCAlgorithm["QCAlgorithm Base Class"] --> FED["FEDModel"]
    QCAlgorithm --> Forex["ForexCarryTrade"]
    QCAlgorithm --> Value["ValueFactorCAPEEffect"]
    QCAlgorithm --> CrudeOil["CrudeOilPredictsEquity"]
    QCAlgorithm --> ValueMomentum["ValueandMomentumFactors"]
    QCAlgorithm --> AssetClass["AssetClassTrendFollowing"]
    QCAlgorithm --> MomentumRotation["MomentumAssetAllocation"]
    QCAlgorithm --> FScore["CombiningFSCOREShortTerm"]
    QCAlgorithm --> PairedSwitch["PairedSwitching"]
    
    subgraph "Common Strategy Components"
        QCAlgorithm --> Initialize["Initialize()"]
        QCAlgorithm --> OnData["OnData(data)"]
        Initialize --> ConfigSettings["Set Dates, Cash, Securities"]
        Initialize --> DataImport["Import Data Sources"]
        OnData --> SignalGen["Signal Generation"]
        OnData --> PortfolioConstruction["Portfolio Construction"]
        OnData --> OrderExecution["Order Execution"]
    end
```

Sources: [static/strategies/fed-model.py:14-152](), [static/strategies/fx-carry-trade.py:59-127](), [static/strategies/value-factor-effect-within-countries.py:15-96](), [static/strategies/crude-oil-predicts-equity-returns.py:305-388](), [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:79-299](), [static/strategies/value-and-momentum-factors-across-asset-classes.py:221-434](), [static/strategies/paired-switching.py:12-55](), [static/strategies/asset-class-trend-following.py:15-58](), [static/strategies/asset-class-momentum-rotational-system.py:12-56]()

## Common Structure of Strategies

Each strategy implementation follows a similar structure:

1. **Initialization**: Configure strategy parameters, import data, define symbols
2. **Data Processing**: Process incoming market data and calculate indicators
3. **Signal Generation**: Generate buy/sell signals based on the strategy rules
4. **Portfolio Construction**: Determine position sizes and portfolio allocations
5. **Execution**: Execute trades to implement the strategy

```mermaid
sequenceDiagram
    participant Algorithm as "QCAlgorithm"
    participant DataManager as "Data Manager"
    participant SignalGenerator as "Signal Generator"
    participant PortfolioManager as "Portfolio Manager"
    participant OrderProcessor as "Order Processor"
    
    Note over Algorithm: Strategy Lifecycle
    
    Algorithm->>Algorithm: Initialize()
    Algorithm->>DataManager: Configure Data Sources
    
    loop Monthly/Daily Execution
        DataManager->>Algorithm: OnData(data)
        Algorithm->>SignalGenerator: Process Signals
        SignalGenerator->>PortfolioManager: Generate Allocations
        PortfolioManager->>OrderProcessor: ExecuteTrades
        OrderProcessor->>Algorithm: UpdatePortfolio
    end
```

Sources: [static/strategies/fed-model.py:15-127](), [static/strategies/fx-carry-trade.py:59-127](), [static/strategies/value-factor-effect-within-countries.py:15-96](), [static/strategies/crude-oil-predicts-equity-returns.py:306-388]()

## Data Sources and Custom Data Classes

The strategies utilize various data sources, including:

1. **Quantpedia Data** - Custom data classes for accessing Quantpedia's backtesting datasets
2. **Quandl Data** - Access to economic and financial datasets via Quandl
3. **Market Data** - Price and volume data for various securities

Many strategies implement custom data classes to handle specific data formats:

| Data Class | Description | Used In |
|------------|-------------|---------|
| `QuantpediaFutures` | Futures contract data | Forex Carry Trade, Crude Oil Strategy, Value & Momentum |
| `QuantpediaBondYield` | Bond yield data | FED Model, Value & Momentum |
| `CAPE` | Cyclically Adjusted PE ratios | Value Factor CAPE Effect |
| `QuandlValue` | General value data from Quandl | Multiple strategies |
| `CountryPE` | Country-specific PE ratios | Value & Momentum |

Sources: [static/strategies/fed-model.py:131-160](), [static/strategies/fx-carry-trade.py:13-36](), [static/strategies/value-factor-effect-within-countries.py:97-140](), [static/strategies/crude-oil-predicts-equity-returns.py:32-137](), [static/strategies/value-and-momentum-factors-across-asset-classes.py:18-199]()

## Categorization of Strategies

The example strategies can be categorized into several groups based on their approach:

### 1. Macroeconomic Indicator Strategies

These strategies use macroeconomic indicators to predict market movements.

#### FED Model

This strategy uses the "Yield Gap" (difference between earnings yield and bond yields) to predict market returns. The implementation runs a monthly predictive regression and allocates to equities or cash based on the forecast.

```mermaid
graph TD
    subgraph "FED Model Implementation"
        YieldData["Bond Yield & Earnings Data"] --> YieldGap["Calculate Yield Gap"]
        YieldGap --> LinearRegression["Run Linear Regression"]
        LinearRegression --> Forecast["Forecast Market Returns"]
        Forecast --> Decision["Decision: Equity or Cash"]
        Decision -->|"Forecast > RF Rate"| EquityAllocation["Allocate to Equity"]
        Decision -->|"Forecast <= RF Rate"| CashAllocation["Allocate to Cash"]
    end
```

Key components:
- Uses both Treasury bond yield data and S&P 500 earnings yield
- Runs a rolling linear regression to predict future returns
- Makes binary allocation decisions (100% in equity or cash)

Sources: [static/strategies/fed-model.py:1-160]()

#### Crude Oil Predicts Equity Returns

This strategy uses the predictive relationship between oil price changes and equity returns. It performs a regression analysis to determine whether to invest in equities or cash.

Key components:
- Uses crude oil futures and equity futures data
- Performs linear regression between oil returns and lagged market returns
- Makes binary allocation decisions based on predicted returns vs. risk-free rate

Sources: [static/strategies/crude-oil-predicts-equity-returns.py:289-388]()

### 2. Value-Based Strategies

These strategies focus on valuation metrics to identify undervalued assets.

#### Value Factor CAPE Effect

This strategy selects countries with the lowest CAPE (Cyclically Adjusted Price-to-Earnings) ratios from a universe of 32 countries. It invests only in countries with CAPE below 15, focusing on the cheapest third of countries.

Key components:
- Uses country-specific CAPE data
- Applies value filtering (CAPE < 15)
- Equal-weight portfolio construction of the cheapest countries

Sources: [static/strategies/value-factor-effect-within-countries.py:1-146]()

### 3. Momentum and Trend Following Strategies

These strategies identify and follow price trends across various asset classes.

#### Asset Class Trend Following

This strategy holds asset class ETFs only when they are trading above their 10-month simple moving average, otherwise staying in cash.

```mermaid
graph TD
    subgraph "Asset Class Trend Following"
        PriceData["ETF Price Data"] --> CalculateSMA["Calculate 10-Month SMA"]
        CalculateSMA --> ComparePrice["Compare Price to SMA"]
        ComparePrice -->|"Price > SMA"| IncludeETF["Include ETF in Portfolio"]
        ComparePrice -->|"Price <= SMA"| ExcludeETF["Exclude ETF (Cash)"]
        IncludeETF --> EqualWeight["Equal Weight Portfolio"]
    end
```

Key components:
- Uses ETFs representing diverse asset classes (SPY, EFA, IEF, VNQ, GSG)
- Applies simple moving average as trend indicator
- Equal-weight portfolio construction for qualifying assets

Sources: [static/strategies/asset-class-trend-following.py:1-59]()

#### Asset Class Momentum Rotational System

This strategy selects the top 3 ETFs with the strongest 12-month momentum from a universe of 5 asset class ETFs, rebalancing monthly.

Key components:
- Uses the same ETF universe as the trend following strategy
- Ranks assets based on 12-month price momentum
- Select top 3 performers for equal-weight allocation

Sources: [static/strategies/asset-class-momentum-rotational-system.py:1-56]()

### 4. Multi-Factor Strategies

These strategies combine multiple factors to enhance return or reduce risk.

#### Value and Momentum Factors Across Asset Classes

This strategy ranks asset classes by valuation, 1-month momentum, and 12-month momentum, then weights these rankings to determine the final portfolio allocation. It goes long the top quartile and short the bottom quartile.

Key components:
- Uses 12 different asset class proxies (equity indices, bond futures, REITs)
- Combines three factors with different weights (50% value, 25% each for momentum factors)
- Long-short portfolio construction based on quartile rankings

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:206-440]()

#### Combining F-Score and Equity Short-Term Reversals

This strategy combines fundamental analysis (F-Score) with short-term price reversals to select stocks. It goes long past losers with strong fundamentals and short past winners with weak fundamentals.

Key components:
- Calculates F-Score based on 9 fundamental metrics
- Classifies stocks into strong (7-9), middle (4-6), and weak (0-3) fundamental categories
- Combines with short-term price performance to create a long-short portfolio

Sources: [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:56-342]()

### 5. Relative Performance Strategies

These strategies compare the relative performance of different assets to make allocation decisions.

#### Forex Carry Trade

This strategy exploits interest rate differentials between currencies. It goes long currencies with high interest rates and short currencies with low interest rates.

Key components:
- Uses currency futures contracts
- Ranks currencies by central bank interest rates
- Creates a long-short portfolio based on interest rate sorting

Sources: [static/strategies/fx-carry-trade.py:50-127]()

#### Paired Switching

This strategy switches between two inversely correlated assets based on their relative performance over the prior quarter.

```mermaid
graph TD
    subgraph "Paired Switching Implementation"
        PerformanceData["Quarterly Performance Data"] --> CompareAssets["Compare Asset Performance"]
        CompareAssets --> Decision["Select Highest Performer"]
        Decision --> SwitchPosition["Switch to Selected Asset"]
        SwitchPosition --> HoldQuarter["Hold for One Quarter"]
        HoldQuarter --> PerformanceData
    end
```

Key components:
- Uses equity (SPY) and bond (AGG) ETFs as the asset pair
- Calculates and compares quarterly returns
- Makes binary allocation decisions (100% in better performer)

Sources: [static/strategies/paired-switching.py:1-56]()

## Implementation Details and Best Practices

Several common patterns and best practices emerge across the example implementations:

1. **Monthly Rebalancing**: Most strategies use monthly rebalancing triggered by a month change check:
   ```python
   if self.Time.month == self.recent_month:
       return
   self.recent_month = self.Time.month
   ```

2. **Custom Fee Models**: Many strategies implement custom fee models to better represent real-world trading costs:
   ```python
   class CustomFeeModel(FeeModel):
       def GetOrderFee(self, parameters):
           fee = parameters.Security.Price * parameters.Order.AbsoluteQuantity * 0.00005
           return OrderFee(CashAmount(fee, "USD"))
   ```

3. **Data Warm-up**: Strategies that use indicators ensure proper warm-up periods:
   ```python
   self.SetWarmUp(self.period)
   ```

4. **Graceful Data Handling**: Strategies check for data availability and recency before making decisions:
   ```python
   if self.Securities[symbol].GetLastData() and (self.Time.date() - self.Securities[symbol].GetLastData().Time.date()).days < 5:
       # Process data
   ```

Sources: [static/strategies/fed-model.py:49-66](), [static/strategies/fx-carry-trade.py:40-44](), [static/strategies/value-factor-effect-within-countries.py:143-146](), [static/strategies/asset-class-trend-following.py:35-41]()

## Conclusion

The example strategy implementations in the awesome-systematic-trading repository demonstrate how to translate academic trading concepts into functional algorithmic trading strategies. They cover a wide range of approaches including value, momentum, trend following, and multi-factor strategies across different asset classes. Each implementation follows the QuantConnect framework, providing a consistent structure that can be studied, modified, and extended.

These examples serve as a bridge between theoretical trading concepts and practical implementation, allowing users to understand both the conceptual foundations and the technical details required to build systematic trading strategies.

---

# Page: FED Model and Value Factor Strategies

# FED Model and Value Factor Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [static/strategies/fed-model.py](static/strategies/fed-model.py)
- [static/strategies/fx-carry-trade.py](static/strategies/fx-carry-trade.py)
- [static/strategies/value-factor-effect-within-countries.py](static/strategies/value-factor-effect-within-countries.py)

</details>



## Purpose and Scope

This document details two quantitative trading strategies implemented in the awesome-systematic-trading repository: the FED Model strategy and the Value Factor (CAPE) strategy. Both strategies belong to the family of value-based investing approaches but employ different metrics and methodologies to make allocation decisions.

The FED Model strategy uses the yield gap between earnings yield and bond yield to allocate between equities and fixed income, while the Value Factor strategy uses the Cyclically Adjusted Price-to-Earnings (CAPE) ratio to select country ETFs for investment.

## FED Model Strategy Overview

The FED Model strategy is based on the relationship between stock market earnings yield and bond yields. This strategy employs a monthly rebalancing approach where allocation decisions are made based on the predictive regression of market returns using the yield gap as an independent variable.

### Core Strategy Logic

The yield gap is calculated as:
```
YG = EY - y
```
where:
- `EY` = ln(1 + E/P) is the logarithm of the earnings yield
- `y` = ln(1 + Y) is the logarithm of the 10-year Treasury bond yield

The strategy then:
1. Performs a linear regression of past yield gaps against market returns
2. Uses the latest yield gap to predict future market returns
3. Allocates 100% to the market (SPY) if predicted returns are positive
4. Otherwise, allocates 100% to short-term treasuries (SHY) as a cash equivalent

### Strategy Workflow Diagram

```mermaid
flowchart TD
    A["Calculate Yield Gap<br/>YG = ln(1+E/P) - ln(1+Y)"] --> B["Run Linear Regression<br/>Between Historical<br/>Yield Gaps and Returns"]
    B --> C["Predict Market Returns<br/>Using Current Yield Gap"]
    C --> D{"Predicted Return > 0?"}
    D -- "Yes" --> E["Allocate 100% to SPY<br/>(Market ETF)"]
    D -- "No" --> F["Allocate 100% to SHY<br/>(Treasury ETF)"]
```

Sources: [static/strategies/fed-model.py:1-10](), [static/strategies/fed-model.py:107-126]()

### Implementation Details

The FED Model is implemented as a class that extends the `QCAlgorithm` base class. Key components include:

- Data sources:
  - SPY (S&P 500 ETF) for market exposure
  - SHY (Short-Term Treasury ETF) for cash equivalent
  - FRED/DGS3MO (3-month Treasury rate) as risk-free rate
  - US10YT (10-year Treasury yield) from Quantpedia
  - MULTPL/SP500_EARNINGS_YIELD_MONTH (S&P 500 earnings yield) from Quandl

- The algorithm maintains deques (double-ended queues) for market data and yield gap values
- Monthly rebalancing is triggered when the current month differs from the last processed month
- Linear regression is performed using the `scipy.stats.linregress` function

```mermaid
classDiagram
    class QCAlgorithm {
        +Initialize()
        +OnData()
    }
    
    class FEDModel {
        -market: Symbol
        -cash: Symbol
        -risk_free_rate: Symbol
        -bond_yield: Symbol
        -sp_earnings_yield: Symbol
        -market_data: deque
        -yield_gap: deque
        -recent_month: int
        +Initialize()
        +OnData(data)
    }
    
    class QuantpediaBondYield {
        +GetSource()
        +Reader()
    }
    
    class QuandlValue {
        +ValueColumnName: string
    }
    
    QCAlgorithm <|-- FEDModel
    FEDModel ..> QuantpediaBondYield: uses
    FEDModel ..> QuandlValue: uses
```

Sources: [static/strategies/fed-model.py:14-126](), [static/strategies/fed-model.py:129-160]()

## Value Factor (CAPE) Strategy Overview

The Value Factor strategy applies the CAPE (Cyclically Adjusted Price-to-Earnings) ratio as a valuation metric to select country ETFs for investment. The strategy follows a value investing approach, selecting countries with the lowest CAPE ratios that are below a threshold of 15.

### Core Strategy Logic

The implementation:
1. Analyzes CAPE ratios for 25 countries at the end of each year
2. Filters for countries with CAPE ratios below 15
3. Ranks the qualifying countries and selects the cheapest third (lowest CAPE)
4. Constructs an equally weighted portfolio of ETFs representing these countries
5. Rebalances annually in December

### Strategy Workflow Diagram

```mermaid
flowchart TD
    A["Annual Check<br/>in December"] --> B["Collect CAPE Data<br/>for 25 Countries"]
    B --> C["Filter Countries<br/>with CAPE < 15"]
    C --> D["Sort Countries<br/>by Price"]
    D --> E["Select Cheapest<br/>Third of Countries"]
    E --> F["Construct Equal-Weighted<br/>Portfolio of Country ETFs"]
```

Sources: [static/strategies/value-factor-effect-within-countries.py:1-9](), [static/strategies/value-factor-effect-within-countries.py:62-95]()

### Implementation Details

The Value Factor strategy is implemented as the `ValueFactorCAPEEffectwithinCountries` class extending the `QCAlgorithm` base class:

- Maintains a dictionary of 25 countries and their corresponding ETF symbols
- Uses a custom `CAPE` data class to import CAPE ratios for each country
- Implements a fixed rebalancing schedule (annually in December)
- Applies filtering (CAPE < 15) and ranking (by price) to select investments
- Creates an equal-weighted portfolio of the selected country ETFs

```mermaid
classDiagram
    class QCAlgorithm {
        +Initialize()
        +OnData()
    }
    
    class ValueFactorCAPEEffectwithinCountries {
        -symbols: Dictionary
        -quantile: int
        -max_missing_days: int
        -cape_data: Symbol
        -recent_month: int
        +Initialize()
        +OnData(data)
    }
    
    class CAPE {
        +GetSource()
        +Reader()
    }
    
    class CustomFeeModel {
        +GetOrderFee()
    }
    
    QCAlgorithm <|-- ValueFactorCAPEEffectwithinCountries
    ValueFactorCAPEEffectwithinCountries ..> CAPE: uses
    ValueFactorCAPEEffectwithinCountries ..> CustomFeeModel: uses
```

Sources: [static/strategies/value-factor-effect-within-countries.py:15-96](), [static/strategies/value-factor-effect-within-countries.py:97-146]()

## Data Flow Architecture

Both strategies rely on external data providers for their decision-making processes. The following diagram illustrates the data flow:

```mermaid
flowchart TD
    subgraph "External Data Providers"
        A["Quantpedia<br/>Bond Yield Data"] 
        B["Quandl<br/>Earnings Yield & Risk-Free Rate"]
        C["Quantpedia<br/>CAPE Data by Country"]
    end
    
    subgraph "Data Classes"
        D["QuantpediaBondYield"]
        E["QuandlValue"] 
        F["CAPE"]
    end
    
    subgraph "Strategy Classes"
        G["FEDModel"]
        H["ValueFactorCAPEEffectwithinCountries"]
    end
    
    subgraph "Investment Decisions"
        I["Market/Cash<br/>Allocation"]
        J["Country ETF<br/>Selection"]
    end
    
    A --> D --> G --> I
    B --> E --> G
    C --> F --> H --> J
```

Sources: [static/strategies/fed-model.py:129-160](), [static/strategies/value-factor-effect-within-countries.py:97-140]()

## Key Components and Dependencies

### FED Model Components

1. **Data Collection**:
   - Market data (SPY prices) via `AddEquity`
   - Risk-free rate via `AddData(QuandlValue, "FRED/DGS3MO")`
   - 10-year Treasury yield via `AddData(QuantpediaBondYield, "US10YT")`
   - S&P 500 earnings yield via `AddData(QuandlValue, "MULTPL/SP500_EARNINGS_YIELD_MONTH")`

2. **Yield Gap Calculation**:
   - Computed as `yield_gap = np.log(sp_ey) - np.log(bond_yield)`
   - Stored in a deque for regression analysis

3. **Regression Analysis**:
   - Uses `scipy.stats.linregress` to perform linear regression
   - Predicts market returns based on current yield gap

4. **Portfolio Allocation**:
   - Allocates to SPY if predicted return is positive
   - Otherwise allocates to SHY

Sources: [static/strategies/fed-model.py:14-47](), [static/strategies/fed-model.py:89-126]()

### Value Factor Components

1. **Data Collection**:
   - Country ETFs via `AddEquity` for 25 different countries
   - CAPE data via `AddData(CAPE, 'CAPE')`

2. **Country Selection**:
   - Filters countries with CAPE < 15
   - Ranks by price and selects the cheapest third

3. **Portfolio Construction**:
   - Equal-weighted portfolio of selected country ETFs
   - Annual rebalancing in December

Sources: [static/strategies/value-factor-effect-within-countries.py:15-58](), [static/strategies/value-factor-effect-within-countries.py:62-95]()

## Implementation Considerations

### Monthly vs. Annual Rebalancing

- FED Model: Rebalances monthly based on yield gap predictions
- Value Factor: Rebalances annually in December based on CAPE data

### Data Requirements

- FED Model: Requires frequent earnings yield and bond yield data
- Value Factor: Requires comprehensive CAPE data across multiple countries

### Custom Data Classes

Both strategies implement custom data classes to import specialized data:

1. **FED Model**:
   - `QuantpediaBondYield`: Imports bond yield data from Quantpedia
   - `QuandlValue`: Imports various economic values from Quandl

2. **Value Factor**:
   - `CAPE`: Imports CAPE ratios for 25 countries

Sources: [static/strategies/fed-model.py:129-160](), [static/strategies/value-factor-effect-within-countries.py:97-140]()

## Relationship to Other Strategies

The FED Model and Value Factor strategies are part of a broader suite of systematic trading strategies implemented in the repository. These particular strategies focus on value metrics (yield gap and CAPE ratio), while other strategies in the repository may focus on different factors such as momentum, trend following, or carry.

For additional information on other implemented strategies, see:
- Crude Oil and F-Score Strategies [3.2](#3.2)
- Value, Momentum, and Paired Switching Strategies [3.3](#3.3)
- Asset Class Trend Following Strategies [3.4](#3.4)

---

# Page: Crude Oil and F-Score Strategies

# Crude Oil and F-Score Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py](static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py)
- [static/strategies/crude-oil-predicts-equity-returns.py](static/strategies/crude-oil-predicts-equity-returns.py)

</details>



## Purpose and Scope

This document provides a technical overview of two distinct systematic trading strategies implemented in the awesome-systematic-trading repository: the Crude Oil Predicts Equity Returns strategy and the Combining F-Score with Short-Term Reversals strategy. Both strategies represent alternative approaches to market prediction using different types of data inputs (commodity prices and fundamental financial metrics). For information about other strategies like Value and Momentum, see [Value, Momentum, and Paired Switching Strategies](#3.3).

## 1. Crude Oil Predicts Equity Returns

This strategy is based on the empirical relationship between crude oil price changes and subsequent equity market returns. It implements a systematic approach to market timing by using oil price changes to predict future equity performance.

### 1.1 Strategy Logic

The strategy employs a simple linear regression model where:
- Independent variable (X): Monthly crude oil returns
- Dependent variable (Y): Equity market returns

The model is re-estimated monthly, incorporating the latest data. Based on the regression results and the most recent oil price change, the strategy determines whether the expected stock market return exceeds the risk-free rate:
- If expected return > risk-free rate: Invest fully in the market (bullish stance)
- If expected return ≤ risk-free rate: Invest in cash (bearish stance)

```mermaid
flowchart TD
    subgraph "Data Collection"
        A["Collect Monthly Data"]
        B["Oil Prices (CME_CL1)"]
        C["Market Prices (CME_ES1)"]
        D["Risk-Free Rate (FRED/DGS3MO)"]
        A --> B
        A --> C
        A --> D
    end

    subgraph "Model Calculation"
        E["Calculate Returns"]
        F["Run Linear Regression"]
        G["Predict Expected Market Return"]
        E --> F
        F --> G
    end

    subgraph "Trading Decision"
        H["Compare Expected Return\nto Risk-Free Rate"]
        I["Expected > Risk-Free?"]
        J["Long Market (CME_ES1)"]
        K["Hold Cash (SHY)"]
        H --> I
        I -- "Yes" --> J
        I -- "No" --> K
    end

    B --> E
    C --> E
    D --> H
    G --> H
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:289-389]()

### 1.2 Implementation Details

The strategy is implemented in the `CrudeOilPredictsEquityReturns` class, which:
1. Initializes with futures data for E-mini S&P 500 and Crude Oil
2. Collects daily price data and organizes it monthly
3. Performs linear regression analysis using the `stats.linregress` function
4. Makes allocation decisions based on the predicted returns

**Key Components:**
- `CrudeOilPredictsEquityReturns` class: Main algorithm implementation
- `QuantpediaFutures`: Custom data class for accessing futures data
- `QuandlValue`: Data class for accessing risk-free rate data

**Code Structure:**
```mermaid
classDiagram
    class CrudeOilPredictsEquityReturns {
        +Initialize()
        +OnData(data)
        -data: Dictionary
        -symbols: List
        -cash: Symbol
        -risk_free_rate: Symbol
        -recent_month: int
    }
    
    class QuantpediaFutures {
        +GetSource()
        +Reader()
    }
    
    class QuandlValue {
        +ValueColumnName: String
    }
    
    CrudeOilPredictsEquityReturns --> QuantpediaFutures: uses
    CrudeOilPredictsEquityReturns --> QuandlValue: uses
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:305-389]()
- [static/strategies/crude-oil-predicts-equity-returns.py:119-137]()
- [static/strategies/crude-oil-predicts-equity-returns.py:32-40]()

### 1.3 Linear Regression Implementation

The strategy uses a simple linear regression model to predict market returns:
Y = α + (β * X)

Where:
- Y: Dependent variable (market returns)
- α: Y-intercept (constant)
- β: Slope of regression line
- X: Independent variable (oil returns)

The implementation uses the `stats.linregress` function from SciPy to fit the model and make predictions.

```
slope, intercept, r_value, p_value, std_err = stats.linregress(oil_returns[:-1], market_returns[1:])
X = oil_returns[-1]
expected_market_return = intercept + (slope * X)
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:380-383]()

## 2. Combining F-Score and Short-Term Reversals

This strategy combines fundamental analysis using Piotroski's F-Score with short-term price reversals to identify trading opportunities in equities.

### 2.1 Strategy Logic

The strategy employs a two-factor approach:
1. **Fundamental Factor**: F-Score (0-9) based on nine financial performance indicators
2. **Technical Factor**: Short-term price reversals (past month's performance)

The investment approach:
- Take **long positions** in past losers (negative returns) with favorable fundamentals (F-Score 7-9)
- Take **short positions** in past winners (positive returns) with unfavorable fundamentals (F-Score 0-3)
- Rebalance monthly

```mermaid
flowchart TD
    A["Select 500 Most Liquid Stocks\n(NYSE, AMEX, NASDAQ)"] --> B["Filter Market Cap\n(Top 40% by Size)"]
    B --> C["Calculate F-Score (0-9)\nfor Each Stock"]
    C --> D["Measure Past Month\nPerformance"]
    
    D --> E{"Sort By\nF-Score & Performance"}
    E --> F["Strong F-Score (7-9)\nNegative Performance"]
    E --> G["Weak F-Score (0-3)\nPositive Performance"]
    
    F --> H["LONG Positions\n(Equal Weight)"]
    G --> I["SHORT Positions\n(Equal Weight)"]
    
    H --> J["Monthly Rebalance"]
    I --> J
```

**Sources:**
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:56-73]()

### 2.2 F-Score Calculation

The F-Score is calculated by assigning one point for each of the following financial indicators:

| Factor | Criterion for 1 Point | Component |
|--------|---------------------|-----------|
| Profitability | Positive Return on Assets (ROA) | `roa > 0` |
| Profitability | Positive Operating Cash Flow | `cfo > 0` |
| Profitability | Increasing ROA | `roa > stock_data.ROA` |
| Profitability | Cash Flow > ROA | `cfo > roa` |
| Leverage/Liquidity | Decreasing Long-term Debt Ratio | `leverage < stock_data.Leverage` |
| Leverage/Liquidity | Increasing Current Ratio | `liquidity > stock_data.Liquidity` |
| Leverage/Liquidity | No New Share Issuance | `equity_offering < stock_data.Equity_offering` |
| Operating Efficiency | Increasing Gross Margin | `gross_margin > stock_data.Gross_margin` |
| Operating Efficiency | Increasing Asset Turnover | `turnover > stock_data.Turnover` |

**Sources:**
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:236-254]()

### 2.3 Implementation Details

The strategy is implemented in the `CombiningFSCOREShortTermReversals` class with the following key components:

1. **Universe Selection**:
   - `CoarseSelectionFunction`: Filters for 500 most liquid stocks above $5
   - `FineSelectionFunction`: Calculates F-Score and selects the top 40% by market cap

2. **Data Management**:
   - `StockData`: Stores fundamental financial data for each stock
   - `SymbolData`: Manages price data and calculates performance

3. **Position Management**:
   - Monthly rebalancing with equal weighting for long and short positions

```mermaid
classDiagram
    class CombiningFSCOREShortTermReversals {
        +Initialize()
        +OnSecuritiesChanged(changes)
        +CoarseSelectionFunction(coarse)
        +FineSelectionFunction(fine)
        +OnData(data)
        +Selection()
        -coarse_count: int
        -long: List
        -short: List
        -stock_data: Dictionary
        -data: Dictionary
        -period: int
        -selection_flag: boolean
    }
    
    class StockData {
        +Update(ROA, leverage, liquidity, eq_offering, gross_margin, turnover)
        -ROA: float
        -Leverage: float
        -Liquidity: float
        -Equity_offering: float
        -Gross_margin: float
        -Turnover: float
    }
    
    class SymbolData {
        +update(value)
        +is_ready(): boolean
        +performance(): float
        -Symbol: Symbol
        -Price: RollingWindow[float]
    }
    
    CombiningFSCOREShortTermReversals *-- StockData: contains
    CombiningFSCOREShortTermReversals *-- SymbolData: contains
```

**Sources:**
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:79-303]()
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:304-316]()
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:322-335]()

## 3. Common Components and Utilities

Both strategies leverage common utility functions and models:

### 3.1 Fee Model

Both strategies use a custom fee model that applies a 0.5 basis point fee on each trade:

```python
# Custom fee model
class CustomFeeModel(FeeModel):
    def GetOrderFee(self, parameters):
        fee = parameters.Security.Price * parameters.Order.AbsoluteQuantity * 0.00005
        return OrderFee(CashAmount(fee, "USD"))
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:26-30]()
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:16-20]()

### 3.2 Data Processing

Both strategies utilize similar functions for calculating returns and volatility:

```python
def Return(values):
    return (values[-1] - values[0]) / values[0]

def Volatility(values):
    values = np.array(values)
    returns = (values[1:] - values[:-1]) / values[:-1]
    return np.std(returns)
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:12-18]()
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:6-13]()

## 4. Integration with Repository Architecture

The Crude Oil and F-Score strategies are part of the broader systematic trading strategies implemented in the repository. They integrate with the overall architecture as follows:

```mermaid
flowchart TD
    subgraph "awesome-systematic-trading"
        A["Strategy Implementations"]
        B["Libraries and Utilities"]
        C["Data Sources"]
        
        A --> D["Crude Oil Predicts\nEquity Returns"]
        A --> E["F-Score with\nShort-Term Reversals"]
        A --> F["Other Strategies\n(See Other Wiki Pages)"]
        
        B --> G["Data Processing\nFunctions"]
        B --> H["Fee Models"]
        B --> I["Trade Management"]
        
        C --> J["Quantpedia Data"]
        C --> K["Quandl Data"]
        
        D --> G
        D --> H
        D --> J
        D --> K
        
        E --> G
        E --> H
        E --> J
    end
```

**Sources:**
- [static/strategies/crude-oil-predicts-equity-returns.py:1-389]()
- [static/strategies/combining-fundamental-fscore-and-equity-short-term-reversals.py:1-343]()

## 5. Summary

The Crude Oil and F-Score strategies demonstrate two different approaches to systematic trading:

1. **Crude Oil Predicts Equity Returns**: A macro-level strategy that uses the relationship between commodity prices and equity markets to time market exposure.

2. **F-Score with Short-Term Reversals**: A stock selection strategy that combines fundamental analysis with price patterns to identify specific long and short opportunities.

Both strategies are implemented using the QuantConnect framework (QCAlgorithm) and utilize custom data sources from Quantpedia and Quandl. They represent complementary approaches that could be used independently or potentially combined in a multi-strategy portfolio.

---

# Page: Value, Momentum, and Paired Switching Strategies

# Value, Momentum, and Paired Switching Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [static/strategies/paired-switching.py](static/strategies/paired-switching.py)
- [static/strategies/value-and-momentum-factors-across-asset-classes.py](static/strategies/value-and-momentum-factors-across-asset-classes.py)

</details>



## Purpose and Scope

This document provides a technical explanation of two systematic trading strategies implemented in the repository: the Value and Momentum Factors Across Asset Classes strategy and the Paired Switching strategy. Both strategies represent different approaches to asset allocation using quantitative signals but employ different methodologies and investment horizons. For information about other strategy implementations, such as trend following strategies, see [Asset Class Trend Following Strategies](#3.4).

## Overview

```mermaid
flowchart TD
    subgraph "Value and Momentum Strategy"
        VM["ValueandMomentumFactorsacrossAssetClasses"]
        VMData["Multiple Asset Classes"]
        VMSignals["Multiple Signals<br>(1M Momentum, 12M Momentum, Value)"]
        VMAllocation["Long Top Quartile<br>Short Bottom Quartile"]
        VM --> VMData
        VM --> VMSignals
        VM --> VMAllocation
    end
    
    subgraph "Paired Switching Strategy"
        PS["PairedSwitching"]
        PSData["Two Asset Classes<br>(SPY, AGG)"]
        PSSignals["Single Signal<br>(Quarterly Performance)"]
        PSAllocation["100% Allocation to<br>Better Performing Asset"]
        PS --> PSData
        PS --> PSSignals
        PS --> PSAllocation
    end
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:205-227](), [static/strategies/paired-switching.py:1-10]()

## Value and Momentum Factors Across Asset Classes

This strategy implements a multi-factor approach across a diverse set of asset classes, combining both value and momentum signals to create a portfolio that goes long the most attractive assets and short the least attractive ones.

### Strategy Logic

The strategy operates on the following principles:

1. Create an investment universe containing multiple asset classes
2. Rank assets using:
   - 12-month momentum (25% weight)
   - 1-month momentum (25% weight)
   - Valuation metrics (50% weight)
3. Combine rankings and take long positions in top quartile assets and short positions in bottom quartile assets
4. Rebalance monthly

### Implementation Details

```mermaid
flowchart TD
    subgraph "Data Collection"
        A1["Initialize"] --> A2["Define Assets Array"]
        A2 --> A3["Add Securities"]
        A3 --> A4["Add Yield Data"]
        A4 --> A5["Setup Rolling Windows"]
    end
    
    subgraph "Monthly Signal Calculation"
        B1["OnData"] --> B2["Monthly Check"]
        B2 --> B3["Calculate 1M Performance"]
        B3 --> B4["Calculate 12M Performance"]
        B4 --> B5["Calculate Valuation Metrics"]
    end
    
    subgraph "Portfolio Construction"
        C1["Calculate Combined Score"] --> C2["Sort Assets by Rank"]
        C2 --> C3["Identify Top/Bottom Quartiles"]
        C3 --> C4["Long Top Quartile"]
        C3 --> C5["Short Bottom Quartile"]
    end
    
    A5 --> B1
    B5 --> C1
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:221-433]()

#### Asset Universe

The strategy uses a diverse set of assets across multiple asset classes:

| Asset Symbol | Asset Class | Yield Data Source | Yield Adjustment |
|--------------|-------------|-------------------|------------------|
| SPY | US large-cap stocks | Earnings Yield | 0% |
| MDY | US mid-cap stocks | PE Ratio | 0% |
| IYR | US REITs | Dividend Yield | -2% |
| EWU | UK stocks | Country PE | 0% |
| EWJ | Japan stocks | Country PE | 0% |
| EEM | Emerging market stocks | PE Ratio | -1% |
| LQD | US Investment grade bonds | AAA Yield | -2% |
| HYG | US high yield bonds | High Yield | -6% |
| CME_TY1 | US bonds | 10Y Treasury Yield | -1% |
| EUREX_FGBL1 | Germany bonds | DE 10Y Yield | -1% |
| SGX_JB1 | Japan bonds | JP 10Y Yield | -1% |
| BIL | US cash | Short-Term Rate | 0% |

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:227-301]()

#### Data Sources and Processing

The strategy uses multiple data sources:

1. **Price Data**: For calculating momentum metrics
2. **Valuation Data**: 
   - Earnings yields for stocks
   - PE ratios for various market indices
   - Bond yields for fixed income instruments
   - Custom adjustments to normalize structural yields across asset classes

The `data_tools.py` portion defines several custom data classes to access this data:
- `QuandlAAAYield` and `QuandlHighYield` for bond yield data
- `QuantpediaBondYield` for treasury yield data
- `CountryPE` for country-specific PE ratios
- `QuantpediaFutures` for futures data

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:5-199]()

#### Signal Generation and Ranking

The strategy combines three signals for each asset:

1. **1-Month Momentum**: Calculates price return over the last month (25% weight)
2. **12-Month Momentum**: Calculates price return over the last year (25% weight)
3. **Valuation Metric**: Uses asset-specific valuation metrics with custom adjustments (50% weight)

These signals are combined to create a composite score for each asset. Assets are then ranked based on this score, with the top quartile selected for long positions and the bottom quartile for short positions.

```mermaid
flowchart TD
    A["Asset Data"] --> B["Performance Calculation"]
    B --> C1["1M Performance (25%)"]
    B --> C2["12M Performance (25%)"]
    A --> D["Valuation Calculation"]
    D --> E["Valuation Metric (50%)"]
    C1 --> F["Composite Score"]
    C2 --> F
    E --> F
    F --> G["Asset Ranking"]
    G --> H1["Top Quartile"]
    G --> H2["Bottom Quartile"]
    H1 --> I["Long Portfolio"]
    H2 --> J["Short Portfolio"]
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:356-433]()

#### Portfolio Construction

1. The algorithm rebalances monthly
2. Each asset in the top quartile receives equal weight in the long portfolio
3. Each asset in the bottom quartile receives equal weight in the short portfolio
4. Assets not in either quartile are liquidated

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:421-433]()

## Paired Switching Strategy

The Paired Switching strategy is a straightforward tactical asset allocation approach that switches between two negatively correlated assets based on their recent performance.

### Strategy Logic

1. Select two negatively correlated assets (in this case, SPY for equities and AGG for bonds)
2. At the end of each quarter:
   - Calculate the performance of both assets over the prior quarter
   - Invest 100% in the asset with the higher return
   - Hold for the next quarter
3. Repeat the process at the next quarter-end

```mermaid
flowchart TD
    A["Initialize<br>SPY and AGG"] --> B["Monthly Check"]
    B --> C{"Quarter End?"}
    C -->|"No"| B
    C -->|"Yes"| D["Calculate Performance<br>Over Last 90 Days"]
    D --> E{"SPY > AGG?"}
    E -->|"Yes"| F["100% Allocation to SPY"]
    E -->|"No"| G["100% Allocation to AGG"]
    F --> B
    G --> B
```

Sources: [static/strategies/paired-switching.py:12-55]()

### Implementation Details

The implementation is considerably simpler than the Value and Momentum strategy:

#### Asset Selection

The strategy uses just two ETFs:
- SPY: SPDR S&P 500 ETF (equity exposure)
- AGG: iShares Core U.S. Aggregate Bond ETF (bond exposure)

Sources: [static/strategies/paired-switching.py:17-18]()

#### Signal Calculation

At the end of each quarter (months 3, 6, 9, and 12):
1. Retrieve 90 days of historical data for both assets
2. Calculate performance as `(current_price - price_90_days_ago) / current_price`
3. Compare performance between the two assets

Sources: [static/strategies/paired-switching.py:26-45]()

#### Position Management

- If SPY outperforms AGG: Liquidate AGG (if held) and allocate 100% to SPY
- If AGG outperforms SPY: Liquidate SPY (if held) and allocate 100% to AGG

Sources: [static/strategies/paired-switching.py:48-55]()

## Comparing the Strategies

```mermaid
flowchart TD
    subgraph "Common Features"
        CF1["Quantitative Signals"]
        CF2["Relative Performance Assessment"]
        CF3["Rules-Based Allocation"]
    end
    
    subgraph "Value and Momentum Strategy"
        VM1["12 Asset Classes"]
        VM2["Multiple Factors"]
        VM3["Long-Short Implementation"]
        VM4["Monthly Rebalancing"]
    end
    
    subgraph "Paired Switching Strategy"
        PS1["2 Asset Classes"]
        PS2["Single Performance Factor"]
        PS3["Long-Only Implementation"]
        PS4["Quarterly Rebalancing"]
    end
    
    CF1 --- VM1
    CF1 --- PS1
    CF2 --- VM2
    CF2 --- PS2
    CF3 --- VM3
    CF3 --- PS3
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:221-433](), [static/strategies/paired-switching.py:12-55]()

### Key Differences

| Feature | Value and Momentum | Paired Switching |
|---------|-------------------|-----------------|
| Asset Universe | 12 diverse assets | 2 negatively correlated assets |
| Signal Types | Value + Momentum (1M & 12M) | Relative performance |
| Weighting | Equal weight within quartiles | Binary (100% allocation) |
| Position Types | Long and short | Long only |
| Rebalancing | Monthly | Quarterly |
| Implementation Complexity | High | Low |

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:221-433](), [static/strategies/paired-switching.py:12-55]()

## Technical Implementation Notes

### Class Structure and Relationships

```mermaid
classDiagram
    class QCAlgorithm {
        +Initialize()
        +OnData()
    }
    
    class ValueandMomentumFactorsacrossAssetClasses {
        -assets
        -data
        -country_pe_data
        -period
        -recent_month
        +Initialize()
        +OnData()
    }
    
    class PairedSwitching {
        -first_symbol
        -second_symbol
        -recent_month
        +Initialize()
        +OnData()
    }
    
    class CustomFeeModel {
        +GetOrderFee()
    }
    
    QCAlgorithm <|-- ValueandMomentumFactorsacrossAssetClasses
    QCAlgorithm <|-- PairedSwitching
    ValueandMomentumFactorsacrossAssetClasses --> CustomFeeModel
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:221-440](), [static/strategies/paired-switching.py:12-55]()

### Data Processing Components

```mermaid
classDiagram
    class PythonData {
        +GetSource()
        +Reader()
    }
    
    class PythonQuandl {
        -ValueColumnName
    }
    
    class QuandlAAAYield {
        -ValueColumnName: "BAMLC0A1CAAAEY"
    }
    
    class QuandlHighYield {
        -ValueColumnName: "BAMLH0A0HYM2EY"
    }
    
    class QuandlValue {
        -ValueColumnName: "Value"
    }
    
    class QuantpediaBondYield {
        +GetSource()
        +Reader()
    }
    
    class QuantpediaPERatio {
        +GetSource()
        +Reader()
    }
    
    class QuantpediaFutures {
        +GetSource()
        +Reader()
    }
    
    class CountryPE {
        +GetSource()
        +Reader()
    }
    
    PythonData <|-- CountryPE
    PythonData <|-- QuantpediaBondYield
    PythonData <|-- QuantpediaPERatio
    PythonData <|-- QuantpediaFutures
    
    PythonQuandl <|-- QuandlAAAYield
    PythonQuandl <|-- QuandlHighYield
    PythonQuandl <|-- QuandlValue
```

Sources: [static/strategies/value-and-momentum-factors-across-asset-classes.py:5-199]()

Both strategies are implemented as classes that inherit from QCAlgorithm, with the Value and Momentum strategy being considerably more complex in its data handling and signal generation.

---

# Page: Asset Class Trend Following Strategies

# Asset Class Trend Following Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [static/strategies/asset-class-momentum-rotational-system.py](static/strategies/asset-class-momentum-rotational-system.py)
- [static/strategies/asset-class-trend-following.py](static/strategies/asset-class-trend-following.py)

</details>



## Purpose and Scope

This document describes the implementation of trend following and momentum-based asset allocation strategies in the repository. These strategies utilize technical indicators to make tactical asset allocation decisions across multiple asset classes. The page covers two specific implementations: a simple moving average (SMA) based trend following system and a momentum-based rotational allocation system.

For information about value and momentum factor strategies, see [Value, Momentum, and Paired Switching Strategies](#3.3).

## Overview of Implemented Strategies

The repository implements two related tactical asset allocation strategies:

1. **Asset Class Trend Following** - A simple trend following strategy that holds assets only when they're above their long-term moving average
2. **Asset Class Momentum Rotational System** - A momentum-based strategy that selects the top-performing assets based on recent performance

Both strategies operate on the same universe of ETFs representing major asset classes:
- SPY - US stocks
- EFA - Foreign stocks
- IEF - US Treasury bonds
- VNQ - Real Estate Investment Trusts (REITs)
- GSG - Commodities

```mermaid
graph TD
    subgraph "Asset Class Strategies"
        A["Asset Class Trend Following"] --> C["SMA-based Selection"]
        B["Asset Class Momentum Rotational"] --> D["Momentum-based Selection"]
        
        C --> E["Hold if Price > SMA"]
        D --> F["Select Top 3 by Momentum"]
        
        E --> G["Equal-weight Portfolio"]
        F --> G
    end
    
    subgraph "Asset Universe"
        SPY["SPY (US Stocks)"]
        EFA["EFA (Foreign Stocks)"]
        IEF["IEF (Bonds)"]
        VNQ["VNQ (REITs)"]
        GSG["GSG (Commodities)"]
    end
    
    SPY --> A
    EFA --> A
    IEF --> A
    VNQ --> A
    GSG --> A
    
    SPY --> B
    EFA --> B
    IEF --> B
    VNQ --> B
    GSG --> B
```

Sources: [static/strategies/asset-class-trend-following.py:4-14](), [static/strategies/asset-class-momentum-rotational-system.py:4-10]()

## Strategy 1: Asset Class Trend Following with SMA

### Concept and Rules

The Asset Class Trend Following strategy is a straightforward implementation of trend following across multiple asset classes. The rules are:

1. Track 5 ETFs representing different asset classes
2. Calculate a 10-month Simple Moving Average (SMA) for each ETF
3. Hold an ETF only when its price is above its 10-month SMA, otherwise stay in cash
4. Rebalance monthly to equal weight all held positions

This strategy aims to participate in uptrends while avoiding downtrends by using the SMA as a trend filter.

### Implementation Details

The implementation is found in `AssetClassTrendFollowing` class and uses a 210-day SMA (10 months × 21 trading days).

```mermaid
flowchart TD
    subgraph "AssetClassTrendFollowing"
        Init["Initialize()"] --> |"Set up 210-day SMA"| OnData
        OnData["OnData()"] --> |"Monthly check"| Analyze["Analyze ETFs"]
        Analyze --> Decision{"Price > SMA?"}
        Decision -->|"Yes"| Hold["Hold ETF"]
        Decision -->|"No"| Cash["Stay in Cash"]
        Hold --> EqualWeight["Equal Weight Portfolio"]
    end
```

Sources: [static/strategies/asset-class-trend-following.py:15-58]()

### Key Components

#### Initialization

The strategy initializes by:
- Setting up tracking for the 5 ETF symbols
- Creating a 210-day SMA indicator for each symbol
- Setting up a warm-up period to ensure the SMA has enough data

```python
period = 10 * 21  # 10 months × 21 trading days
self.SetWarmUp(period, Resolution.Daily)

self.symbols = ["SPY", "EFA", "IEF", "VNQ", "GSG"]
# ...
for symbol in self.symbols:
    self.AddEquity(symbol, Resolution.Minute)
    self.sma[symbol] = self.SMA(symbol, period, Resolution.Daily)
```

Sources: [static/strategies/asset-class-trend-following.py:16-31]()

#### Asset Selection Logic

The core logic runs monthly and selects assets whose price is above their respective SMAs:

```python
long = [
    symbol
    for symbol in self.symbols
    if symbol in data
    and data[symbol]
    and self.sma[symbol].IsReady
    and data[symbol].Value > self.sma[symbol].Current.Value
]
```

Sources: [static/strategies/asset-class-trend-following.py:42-49]()

#### Portfolio Construction

The strategy:
1. Liquidates positions that don't meet the criteria
2. Sets equal weight allocations for the selected ETFs

```python
# Liquidate positions not in the long list
for symbol in invested:
    if symbol not in long:
        self.Liquidate(symbol)

# Set equal weights for selected ETFs
for symbol in long:
    self.SetHoldings(symbol, 1 / len(long))
```

Sources: [static/strategies/asset-class-trend-following.py:52-58]()

## Strategy 2: Momentum Asset Allocation Rotational System

### Concept and Rules

The Momentum Asset Allocation strategy implements a relative strength approach across the same asset classes. The rules are:

1. Calculate 12-month momentum (rate of change) for each of the 5 ETFs
2. Rank ETFs by momentum and select the top 3 performers
3. Allocate equally to the selected ETFs
4. Rebalance monthly

This strategy aims to capture performance from the strongest trending assets by focusing on relative performance.

### Implementation Details

The implementation is found in the `MomentumAssetAllocationStrategy` class and uses a 252-day (12 months × 21 trading days) rate of change (ROC) indicator to measure momentum.

```mermaid
flowchart TD
    subgraph "MomentumAssetAllocationStrategy"
        Init["Initialize()"] --> |"Set up 12-month ROC"| OnData
        OnData["OnData()"] --> |"Monthly check"| Calculate["Calculate Momentum"]
        Calculate --> Rank["Rank ETFs by Momentum"]
        Rank --> Select["Select Top 3 ETFs"]
        Select --> Rebalance["Equal Weight Top 3"]
    end
```

Sources: [static/strategies/asset-class-momentum-rotational-system.py:12-55]()

### Key Components

#### Initialization

Similar to the trend following strategy, but using ROC instead of SMA:

```python
period = 12 * 21  # 12 months × 21 trading days
self.SetWarmUp(period)
self.symbols = ["SPY", "EFA", "IEF", "VNQ", "GSG"]

for symbol in self.symbols:
    self.AddEquity(symbol, Resolution.Daily)
    self.data[symbol] = self.ROC(symbol, period, Resolution.Daily)
```

Sources: [static/strategies/asset-class-momentum-rotational-system.py:17-24]()

#### Asset Selection Logic

The key logic ranks the ETFs by momentum and selects the top 3:

```python
sorted_by_momentum = sorted(
    [
        x
        for x in self.data.items()
        if x[1].IsReady and x[0] in data and data[x[0]]
    ],
    key=lambda x: x[1].Current.Value,
    reverse=True,
)
count = 3
long = [x[0] for x in sorted_by_momentum][:count]
```

Sources: [static/strategies/asset-class-momentum-rotational-system.py:37-47]()

#### Portfolio Construction

The strategy follows the same portfolio construction pattern as the trend following strategy:

```python
# Liquidate positions not in the top 3
for symbol in invested:
    if symbol not in long:
        self.Liquidate(symbol)

# Set equal weights for the top 3 ETFs
for symbol in long:
    self.SetHoldings(symbol, 1 / len(long))
```

Sources: [static/strategies/asset-class-momentum-rotational-system.py:49-55]()

## Comparison of Strategies

Both strategies operate on the same universe of ETFs but use different technical approaches for asset selection:

| Feature | Asset Class Trend Following | Momentum Asset Allocation |
|---------|---------------------------|--------------------------|
| Technical Indicator | 10-month SMA (210 days) | 12-month ROC (252 days) |
| Selection Criteria | Price > SMA | Top 3 by momentum |
| Cash Allocation | Possible (when no assets meet criteria) | None (always fully invested in top 3) |
| Rebalance Frequency | Monthly | Monthly |
| Max Assets Held | 5 (all that pass filter) | 3 (fixed) |

Sources: [static/strategies/asset-class-trend-following.py:15-58](), [static/strategies/asset-class-momentum-rotational-system.py:12-55]()

## Common Design Patterns

Both strategies follow similar implementation patterns in the QuantConnect framework:

```mermaid
graph TD
    subgraph "Common Strategy Structure"
        A["Initialize()"] --> |"Set symbols & indicators"| B["OnData()"]
        B --> |"Monthly check"| C["Selection Logic"]
        C --> D["Portfolio Construction"]
        D --> E["Liquidate Positions"]
        D --> F["SetHoldings()"]
    end
    
    subgraph "Indicators"
        G["SMA - TrendFollowing"]
        H["ROC - MomentumRotation"]
    end
    
    G --> C
    H --> C
```

Sources: [static/strategies/asset-class-trend-following.py:15-58](), [static/strategies/asset-class-momentum-rotational-system.py:12-55]()

Key patterns include:
1. **Monthly rebalancing** - Both strategies check for rebalancing once per month
2. **Technical indicator-based selection** - Using indicators (SMA, ROC) to drive selection
3. **Equal-weight allocation** - Both use 1/N allocation for selected assets
4. **ETF universe** - Both operate on the same 5 asset class ETFs
5. **QCAlgorithm inheritance** - Both extend the QuantConnect base algorithm class

## Implementation Notes

- Both strategies use the `self.SetHoldings()` method for position sizing rather than explicit order placement
- The trend following strategy uses minute resolution data but daily resolution for the SMA calculation
- The momentum strategy consistently uses daily resolution for both data and indicators
- Both strategies implement a simple guard to prevent multiple rebalances within the same month

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This page provides instructions for setting up a development environment to work with the awesome-systematic-trading repository. For information about the implemented trading strategies, see [Example Strategy Implementations](#3).

## Environment Overview

The repository uses a standard Python development environment with VSCode as the recommended IDE and Miniconda for Python package management.

### Development Environment Architecture

```mermaid
graph TD
    Dev["Development Environment"] --> Git["Git"]
    Dev --> Python["Python (Miniconda)"]
    Dev --> VSCode["Visual Studio Code"]
    
    VSCode --> Extensions["VSCode Extensions"]
    Extensions --> PythonExt["Python Extension"]
    Extensions --> JupyterExt["Jupyter Extension"]
    
    VSCode --> Config["VSCode Configuration"]
    Config --> Settings["settings.json"]
    Config --> Launch["launch.json"]
    
    Python --> CondaEnv["Conda Environment"]
    CondaEnv --> Packages["Required Packages"]
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Prerequisites

Before setting up the development environment, ensure you have the following components installed:

| Component | Purpose | 
|-----------|---------|
| Git | Version control and repository management |
| Miniconda | Python distribution and package management |
| VSCode | Integrated development environment (IDE) |

## Python Environment Setup

The repository is configured to use Miniconda as the Python distribution:

1. **Install Miniconda**
2. **Create and activate a conda environment**:
   ```bash
   # Clone the repository
   git clone https://github.com/paperswithbacktest/awesome-systematic-trading.git
   cd awesome-systematic-trading
   
   # Create a conda environment
   conda create -n systrade python=3.8
   
   # Activate the environment
   conda activate systrade
   ```

Sources: [.vscode/settings.json:3]()

## VSCode Configuration

The repository includes VSCode configuration files that facilitate seamless development:

### Configuration Components

```mermaid
graph TD
    VSCode["VSCode Configuration"] --> Settings["settings.json"]
    VSCode --> Launch["launch.json"]
    
    Settings --> FormatOnSave["editor.formatOnSave: true"]
    Settings --> PythonPath["python.defaultInterpreterPath: ${env:HOME}/miniconda3/bin/python"]
    
    Launch --> DebugConfig["Debug Configuration"]
    DebugConfig --> PythonDebug["debugpy"]
    DebugConfig --> CurrentFile["program: ${file}"]
    DebugConfig --> Interpreter["python: ${env:HOME}/miniconda3/bin/python"]
    DebugConfig --> ThirdPartyCode["justMyCode: false"]
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

### settings.json

The repository includes the following VSCode settings:

- `editor.formatOnSave`: Set to `true` to enable automatic code formatting when saving files
- `python.defaultInterpreterPath`: Points to the Miniconda Python interpreter at `${env:HOME}/miniconda3/bin/python`

### launch.json

The debugging configuration includes:

- Configuration name: "Current file"
- Debugger type: `debugpy`
- Program to debug: The currently open file (`${file}`)
- Console: Integrated Terminal
- Python interpreter path: `${env:HOME}/miniconda3/bin/python`
- `justMyCode`: Set to `false` to allow stepping into third-party library code

To apply these configurations:

1. **Install required VSCode extensions**:
   - Python extension
   - Jupyter extension (if working with notebooks)

2. **Select the Python interpreter**:
   - Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on macOS)
   - Type "Python: Select Interpreter"
   - Select the interpreter from your conda environment

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Development Workflow

### Workflow Diagram

```mermaid
graph TD
    Start["Start Development"] --> Clone["Clone Repository"]
    Clone --> Setup["Set Up Python Environment"]
    Setup --> OpenVSCode["Open in VSCode"]
    OpenVSCode --> SelectPython["Select Python Interpreter"]
    SelectPython --> Develop["Develop/Modify Code"]
    Develop --> RunDebug["Run/Debug Code"]
    RunDebug --> ViewResults["View Results"]
    ViewResults --> Develop
```

### Steps:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/paperswithbacktest/awesome-systematic-trading.git
   cd awesome-systematic-trading
   ```

2. **Set up the Python environment**:
   ```bash
   conda create -n systrade python=3.8
   conda activate systrade
   ```

3. **Run and debug code**:
   - Open the file you want to run
   - Press F5 or use the Run and Debug panel in VSCode
   - Select the "Current file" configuration

Sources: [.vscode/launch.json:1-15]()

## Code-Repository Integration

This diagram illustrates how the development setup components connect to the actual code files in the repository:

```mermaid
graph TD
    Setup["Development Setup"] --> Git["Git Repository"]
    Setup --> Miniconda["Miniconda Python"]
    Setup --> VSCode["VSCode IDE"]
    
    Git --> RepoStructure["Repository Structure"]
    RepoStructure --> README["README.md"]
    RepoStructure --> Static["static/"]
    Static --> Strategies["strategies/"]
    
    VSCode --> VSCodeConfig["VSCode Configuration"]
    VSCodeConfig --> SettingsJson[".vscode/settings.json"]
    VSCodeConfig --> LaunchJson[".vscode/launch.json"]
    
    Miniconda --> CondaEnv["Conda Environment"]
    CondaEnv --> Packages["Required Packages"]
    
    Strategies --> Strategy1["FEDModel.py"]
    Strategies --> Strategy2["ForexCarryTrade.py"]
    Strategies --> Strategy3["ValueFactorCAPEEffect.py"]
    
    LaunchJson --> DebugSettings["Debug Settings"]
    DebugSettings --> Debugpy["debugpy"]
    DebugSettings --> CurrentFile["${file}"]
    
    DebugSettings --> |"Debug"| Strategy1
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Running Strategy Examples

The repository contains several trading strategy implementations that can be run and debugged:

```mermaid
graph TD
    Repo["awesome-systematic-trading"] --> Static["static/"]
    Static --> Strategies["strategies/"]
    
    Strategies --> FedModel["FEDModel"]
    Strategies --> ForexCarry["ForexCarryTrade"]
    Strategies --> ValueFactor["ValueFactorCAPEEffect"]
    Strategies --> CrudeOil["CrudeOilPredictsEquity"]
    Strategies --> ValueMomentum["ValueandMomentumFactors"]
    Strategies --> AssetClass["AssetClassTrendFollowing"]
    Strategies --> FSScore["CombiningFSCOREShortTerm"]
    Strategies --> PairedSwitching["PairedSwitching"]
    
    VSCode["VSCode with Debugger"] --> |"Debug"| Strategies
```

To run a strategy:

1. Navigate to the strategy file in the `static/strategies/` directory
2. Open the file in VSCode
3. Press F5 to run with the debugger
4. Observe the results in the debug console

## Required Packages

The repository may require several Python packages for systematic trading implementations:

| Package | Purpose |
|---------|---------|
| pandas | Data manipulation and analysis |
| numpy | Numerical computations |
| matplotlib | Data visualization |
| scikit-learn | Machine learning algorithms |
| pyfolio | Portfolio and risk analytics |
| ta-lib | Technical analysis indicators |
| quantstats | Portfolio analytics |
| backtrader | Backtesting framework |

## Cross-Platform Considerations

The repository supports multiple operating systems:

- **macOS**: The `.gitignore` file includes `.DS_Store`, a macOS-specific file
- **Windows/Linux**: The VSCode configuration uses environment variables to handle path differences

Sources: [.gitignore:1]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Python interpreter not found | Ensure Miniconda is installed and the path in `settings.json` matches your system |
| Missing packages | Install required packages with `conda install package_name` or `pip install package_name` |
| Debugging not working | Verify the debug configuration in `launch.json` and ensure debugpy is installed |
| Git issues | Check that Git is properly installed and configured |

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh.md](README_zh.md)
- [static/images/awesome-systematic-trading.jpeg](static/images/awesome-systematic-trading.jpeg)

</details>



## Overview

This document describes the internationalization (i18n) approach used in the awesome-systematic-trading repository. The repository primarily offers resources in English, with a parallel Chinese translation available for the main README content. Internationalization enables the systematic trading resources to reach a broader audience, particularly in Chinese-speaking regions where quantitative trading is gaining significant traction.

Sources: [README_zh.md:1-569]()

## Resource Availability by Language

The table below summarizes the current languages available in the repository and their corresponding content coverage:

| Language | Main README | Strategies Documentation | Resource Listings | Implementation Examples |
|----------|-------------|--------------------------|-------------------|-------------------------|
| English  | ✓           | ✓                        | ✓                 | ✓                       |
| Chinese  | ✓           | ✓                        | ✓                 | ✓                       |

Sources: [README_zh.md:1-10]()

## Translation Structure

### Content Organization

The internationalization approach maintains parallel document structures between languages. The Chinese translation preserves the same section hierarchy, categorization of resources, and overall organization as the English version, ensuring consistency across language versions.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["awesome-systematic-trading"]
        README["README.md\n(English Version)"]
        README_zh["README_zh.md\n(Chinese Version)"]
        Static["static/\n(Shared Resources)"]
        
        Root --> README
        Root --> README_zh
        Root --> Static
        
        Static --> Images["images/\n(Language-Neutral)"]
        Static --> Strategies["strategies/\n(Implementation Code)"]
    end
    
    style Root stroke-width:2px
    style README stroke-width:2px
    style README_zh stroke-width:2px
```

Sources: [README_zh.md:1-10]()

### Translation Mapping

The Chinese translation maintains strict content parity with the English version, with each section having a direct correspondence. The diagram below illustrates how content sections are mapped between languages:

```mermaid
graph LR
    subgraph "English Content (README.md)"
        E_Intro["Introduction"]
        E_Libs["Libraries and Packages"]
        E_Strat["Strategies"]
        E_Books["Books"]
        E_Videos["Videos"]
        E_Blogs["Blogs"]
        E_Courses["Courses"]
    end
    
    subgraph "Chinese Content (README_zh.md)"
        C_Intro["介绍"]
        C_Libs["库和包"]
        C_Strat["战略"]
        C_Books["书籍"]
        C_Videos["视频"]
        C_Blogs["博客"]
        C_Courses["课程"]
    end
    
    E_Intro --> C_Intro
    E_Libs --> C_Libs
    E_Strat --> C_Strat
    E_Books --> C_Books
    E_Videos --> C_Videos
    E_Blogs --> C_Blogs
    E_Courses --> C_Courses
```

Sources: [README_zh.md:11-63]()

## Chinese Version Content

The Chinese version (`README_zh.md`) includes translated content for all major sections of the repository:

1. Introduction and overview of resources
2. Libraries and packages (97 entries categorized by functionality)
3. Trading strategies (40+ strategies with performance metrics)
4. Books (55 books categorized by topic)
5. Videos (23 videos on systematic trading)
6. Blogs and courses

The translation maintains metadata such as GitHub stars, programming languages, and rating information for all resources.

Sources: [README_zh.md:7-16](), [README_zh.md:72-92]()

### Resource Categorization

Both language versions maintain the same hierarchical categorization system for resources. For instance, libraries and packages are organized into the following structure:

```mermaid
graph TD
    LibPkg["库和包\nLibraries and Packages"]
    
    LibPkg --> Backtest["回溯测试和真实交易\nBacktesting and Trading"]
    LibPkg --> TradingBots["交易机器人\nTrading Bots"]
    LibPkg --> Analytics["分析\nAnalytics"]
    LibPkg --> BrokerAPI["经纪人API\nBroker APIs"]
    LibPkg --> DataSrc["数据来源\nData Sources"]
    LibPkg --> DataSci["数据科学\nData Science"]
    LibPkg --> DB["数据库\nDatabases"]
    LibPkg --> Graph["图形计算\nGraph Computing"]
    LibPkg --> ML["机器学习\nMachine Learning"]
    LibPkg --> TimeSeries["时间序列分析\nTime Series Analysis"]
    LibPkg --> Viz["视觉化\nVisualization"]
    
    Backtest --> EventDriven["一般 - 事件驱动框架\nGeneral - Event-driven Frameworks"]
    Backtest --> VectorBased["一般 - 基于矢量的框架\nGeneral - Vector-based Frameworks"]
    Backtest --> Crypto["加密货币\nCryptocurrency"]
    
    Analytics --> Indicators["指标\nIndicators"]
    Analytics --> Metrics["度量衡计算\nMetrics"]
    Analytics --> Optimization["优化\nOptimization"]
    Analytics --> Pricing["定价\nPricing"]
    Analytics --> Risk["风险\nRisk"]
```

Sources: [README_zh.md:21-42](), [README_zh.md:72-187]()

## Implementation Details

### Filename Convention

The repository uses a simple filename suffix convention for internationalization:

- `README.md` - English version (default)
- `README_zh.md` - Chinese version

This pattern allows for potential expansion to other languages (e.g., `README_fr.md` for French) while maintaining a clear relationship to the original document.

Sources: [README_zh.md:1]()

### Translation Approach

The translation approach focuses on:

1. Maintaining consistent information architecture between language versions
2. Preserving technical terminology accuracy
3. Ensuring that all resource metadata (stars, ratings, etc.) remains consistent
4. Providing culturally appropriate explanations where necessary

For resource listings like libraries, books, and strategies, the repository maintains identical data structure across languages, changing only the descriptive text.

Sources: [README_zh.md:72-402]()

## Translation Example

Below is an example of how a resource entry is translated between English and Chinese versions:

**English Version:**
```
| [vectorbt](https://github.com/polakowo/vectorbt) | vectorbt takes a novel approach to backtesting: it operates entirely on pandas and NumPy objects, and is powered by Numba for speed. This allows for testing of thousands of strategies in seconds. | ![GitHub stars](https://badgen.net/github/stars/polakowo/vectorbt) | ![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg) |
```

**Chinese Version:**
```
| [vectorbt](https://github.com/polakowo/vectorbt) | vectorbt采取了一种新颖的回测方法：它完全在pandas和NumPy对象上运行，并由Numba加速，以速度和规模分析任何数据。这允许在几秒钟内对成千上万的策略进行测试。 | ![GitHub stars](https://badgen.net/github/stars/polakowo/vectorbt) | ![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg) |
```

Sources: [README_zh.md:109-110]()

## Strategy Documentation Internationalization

Trading strategies documentation maintains consistent structure between languages, with each strategy entry including the same performance metrics (Sharpe ratio, volatility, rebalancing frequency) in both languages. This ensures that quantitative information remains accurate and comparable regardless of language.

Sources: [README_zh.md:294-404]()

## Future Internationalization Considerations

While only Chinese translation is currently implemented, the repository structure readily supports expansion to additional languages. The content organization and naming conventions established with the Chinese version provide a template for future language additions.

For contributors interested in adding new language translations, the recommended approach would be to:

1. Create a new `README_[language_code].md` file
2. Maintain the same section structure and resource metadata
3. Translate descriptive content while preserving technical terminology
4. Keep links, badges, and code references identical to the original

Sources: [README_zh.md:65-68]()