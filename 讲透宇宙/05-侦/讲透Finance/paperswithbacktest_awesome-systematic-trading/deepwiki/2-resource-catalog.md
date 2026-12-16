<!-- source: DeepWiki mcp.deepwiki.com · repo paperswithbacktest/awesome-systematic-trading · page 2 Resource Catalog · fetched 2026-11-12 -->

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

