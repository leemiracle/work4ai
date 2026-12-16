<!-- source: DeepWiki mcp.deepwiki.com · repo hugo2046/QuantsPlaybook · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



QuantsPlaybook is an open-source repository that replicates quantitative trading strategies from Chinese securities research reports using Python. It focuses primarily on market timing strategies (择时类) and factor construction methodologies (因子构建类), with additional implementations of quantitative value investing and portfolio optimization techniques. This overview introduces the repository's purpose, structure, and key components.

## Purpose and Scope

The primary goal of QuantsPlaybook is to systematically implement and test quantitative investment strategies documented in research reports published by Chinese securities firms. The repository serves as:

1. A practical reference for quantitative researchers and traders
2. A framework for testing and comparing different approaches
3. A collection of reusable components for strategy development

The repository specifically targets strategies relevant to the Chinese A-share market, leveraging data from services like jqdata and tushare.

Sources: [README.md:12-16]()

## Repository Structure

QuantsPlaybook is organized into four main categories of quantitative strategy implementations:

```mermaid
graph TD
    A["QuantsPlaybook Repository"] --> B["Market Timing<br>(择时类)"]
    A --> C["Factor Construction<br>(因子构建类)"]
    A --> D["Quantitative Value<br>(量化价值类)"]
    A --> E["Portfolio Optimization<br>(组合优化类)"]
    
    B --> B1["RSRS/QRS Timing"]
    B --> B2["HHT/Wavelet Analysis"]
    B --> B3["Technical Indicators"]
    B --> B4["Volatility-based Models"]
    B --> B5["SignalMaker Module"]
    
    C --> C1["Technical Factors"]
    C --> C2["Fundamental Factors"]
    C --> C3["Behavioral Factors"]
    C --> C4["Alternative Data Factors"]
    
    D --> D1["Cash Flow Selection"]
    D --> D2["Financial Score Models"]
    
    E --> E1["Risk Parity"]
    E --> E2["Multi-task Learning"]
```

Each implementation is typically accompanied by:
- The original research paper or report
- Jupyter notebooks containing the Python implementation
- Documentation of results and analysis

Sources: [README.md:18-418]()

## Data Dependencies and Processing

The implementations rely primarily on two data sources:

1. **jqdata** - A comprehensive financial data service for Chinese markets
2. **tushare** - An open-source financial data API

The typical data flow in the system follows this pattern:

```mermaid
flowchart LR
    subgraph "Data Sources"
        A1["jqdata API"]
        A2["tushare API"]
    end
    
    subgraph "Data Processing"
        B1["Historical Price Data"]
        B2["Fundamental Data"]
        B3["Trading Volume Data"]
        B4["Index Data"]
        B5["Volatility Metrics"]
    end
    
    subgraph "Strategy Implementation"
        C1["Factor Calculation"]
        C2["Signal Generation"]
        C3["Backtesting"]
        C4["Performance Evaluation"]
    end
    
    subgraph "Output"
        D1["Trading Signals"]
        D2["Portfolio Construction"]
        D3["Performance Metrics"]
    end
    
    A1 & A2 --> B1 & B2 & B3 & B4 & B5
    B1 & B2 & B3 & B4 & B5 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> D1 & D2 & D3
```

Sources: [README.md:14-16]()

## Market Timing Strategies (择时类)

Market timing strategies represent a significant portion of the repository, focusing on determining optimal entry and exit points for market positions. These are categorized into several subcategories:

| Category | Description | Examples |
|----------|-------------|----------|
| Technical Analysis | Based on price patterns and indicators | RSRS/QRS, Moving Averages, Alligator Lines |
| Volatility-based | Use measures of market volatility | C-VIX (Chinese VIX), Bull-Bear Indicators |
| Statistical/ML | Apply statistical methods or machine learning | HHT Models, Wavelet Analysis, Time-Varying Sharpe |
| Sentiment-based | Track investor sentiment | Investor Sentiment Indices, CCK Model |
| Microstructure-based | Analyze market microstructure | North-bound Capital Flow, Price-Volume Relationships |

For more detailed explanations of these strategies, see the [Market Timing Strategies](#2) page.

Sources: [README.md:27-39](), [README.md:40-43](), [README.md:45-48](), [README.md:60-65](), [README.md:78-81](), [README.md:82-89](), [README.md:90-102](), [README.md:106-108](), [README.md:109-112](), [README.md:115-118](), [README.md:121-128](), [README.md:130-139](), [README.md:142-149](), [README.md:152-162](), [README.md:164-167](), [README.md:169-172](), [README.md:175-184](), [README.md:186-189](), [README.md:191-194](), [README.md:198-200](), [README.md:204-207](), [README.md:209-212](), [README.md:214-217](), [README.md:219-222](), [README.md:232-234]()

## SignalMaker Module

The SignalMaker module is a core component that integrates various signal generation algorithms into a unified framework:

```mermaid
graph TB
    subgraph "SignalMaker System"
        HHT["HHT Signal Module"] 
        NoiseArea["Noise Area Module"]
        QRS["QRS Module"]
        Alligator["Alligator Indicator Module"]
        VMACD["VMACD MTM Module"]
        
        Utils["utils.py"] --> |"provides utilities for"| HHT & NoiseArea & QRS & Alligator & VMACD
    end
    
    MarketData["Market Data"] --> |"input to"| SignalMaker
    SignalMaker --> |"generates"| Signals["Trading Signals"]
    
    User["Client Code"] --> SignalMaker
```

The SignalMaker module supports multiple signal types:

1. **HHT Signals** - Based on Hilbert-Huang Transform for time-frequency analysis
2. **QRS Signals** - Evolution of the RSRS (Resistance Support Relative Strength) model
3. **Alligator Indicators** - Based on Williams' Alligator trading system
4. **Noise Area Signals** - For identifying market noise regions

For detailed information about the SignalMaker module, see the [SignalMaker Module](#4) page.

Sources: [README.md:40-43](), [README.md:214-217](), [README.md:232-234]()

## Factor Construction (因子构建类)

The factor construction component of QuantsPlaybook implements various factor models for stock selection:

| Factor Type | Description | Examples |
|-------------|-------------|----------|
| Technical Factors | Based on price and volume patterns | Price-Volume Relationships, Technical Indicators |
| Fundamental Factors | Based on company fundamentals | Financial Metrics, Growth Rates |
| Behavioral Factors | Based on investor behavior | Disposition Effect, CGO (Capital Gains Overhang) |
| Alternative Data Factors | Based on non-traditional data | Analyst Recommendations, Fund Holdings |

For comprehensive information on factor construction methodologies, see the [Factor Construction](#3) page.

Sources: [README.md:224-229](), [README.md:236-241](), [README.md:242-250](), [README.md:251-258](), [README.md:259-266](), [README.md:267-273](), [README.md:274-281](), [README.md:282-288](), [README.md:289-295](), [README.md:296-302](), [README.md:303-309](), [README.md:310-316](), [README.md:317-323](), [README.md:324-330](), [README.md:331-340](), [README.md:341-347](), [README.md:348-354](), [README.md:356-361](), [README.md:362-368](), [README.md:369-379](), [README.md:380-387]()

## Quantitative Value (量化价值类)

The quantitative value strategies implement systematic approaches to value investing:

1. **Excess Cash Flow Models** - Based on Robert Reick's excess cash flow selection methodology
2. **Financial Score Models** - Including the FFScore model (similar to Piotroski F-Score)

These strategies offer a structured approach to identifying undervalued securities.

Sources: [README.md:389-394](), [README.md:395-401]()

## Portfolio Optimization (组合优化类)

The portfolio optimization section includes techniques for constructing efficient portfolios:

1. **Evolutionary Algorithms** - Using Differential Evolution for portfolio optimization
2. **Multi-task Learning** - Leveraging machine learning for time-series momentum strategies

These methods focus on optimizing portfolio weights to achieve specific risk-return objectives.

Sources: [README.md:402-409](), [README.md:410-416]()

## Research Replication Process

The repository follows a structured process for replicating research from financial papers and reports:

```mermaid
graph TD
    A["Research Reports from<br>Securities Firms"] --> B["Strategy Understanding<br>& Analysis"]
    B --> C["Python Implementation<br>in Jupyter Notebooks"]
    C --> D["Signal Generation"]
    D --> E["Backtest & Performance<br>Evaluation"]
    E --> F["Strategy Refinement"]
    F -->|"Iterative Process"| C
    
    G["Reusable Components"] -->|"Used by"| C
    G --> G1["SignalMaker Module"]
    G --> G2["Configuration System"]
    G --> G3["Data Processing Utilities"]
    
    E -->|"If Promising"| H["Production-Ready<br>Implementation"]
```

Each implementation typically includes:
1. Original research documentation (papers or reports)
2. Jupyter notebooks with code implementation
3. Test results and performance analysis
4. Documentation of any modifications or improvements to the original strategies

Sources: [README.md:16-17]()

## Summary

QuantsPlaybook provides a comprehensive framework for implementing, testing, and comparing various quantitative investment strategies, with a particular focus on the Chinese A-share market. By systematically replicating research strategies, the repository offers practical insights into their effectiveness and potential modifications.

For more detailed explanations of specific components, please refer to the following pages:
- [Repository Structure](#1.1)
- [Research Replication Process](#1.2)
- [Market Timing Strategies](#2)
- [Factor Construction](#3)
- [SignalMaker Module](#4)
- [Data Management and Configuration](#5)
- [Implementation Examples](#6)

---

