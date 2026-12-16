<!-- source: DeepWiki mcp.deepwiki.com · repo hugo2046/QuantsPlaybook · page 3 Factor Construction (因子构建) · fetched 2026-11-12 -->

# Factor Construction (因子构建)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Factor construction is a fundamental component in the QuantsPlaybook repository, focusing on building quantitative signals (factors) that can effectively identify stocks with potential for excess returns. This page documents the factor construction methodologies implemented in the codebase, their organization, and how they integrate with other components.

For information about market timing strategies that may use some of these factors, see [Market Timing Strategies (择时类)](#2).

## Overview of Factor Construction

Factor construction in QuantsPlaybook implements various methodologies from academic research and securities firms' reports, with a particular focus on the Chinese A-share market. These implementations serve as practical examples for quantitative researchers and traders.

```mermaid
flowchart TB
    subgraph "Factor Construction Process"
        Data["Data Sources"] --> Processing["Data Processing"]
        Processing --> FactorCalculation["Factor Calculation"]
        FactorCalculation --> FactorEvaluation["Factor Evaluation"]
        FactorEvaluation --> FactorOptimization["Factor Optimization"]
        FactorOptimization --> Application["Application in Strategies"]
    end

    subgraph "Data Sources"
        jqdata["jqdata API"]
        tushare["tushare API"]
        MarketData["Market Data"]
        FinancialData["Financial Data"]
        AlternativeData["Alternative Data"]
    end

    Data --- jqdata & tushare & MarketData & FinancialData & AlternativeData
    Application --> StockSelection["Stock Selection"]
    Application --> RiskManagement["Risk Management"]
```

Sources: README.md

## Factor Categories

The factor construction module is organized into several categories based on the underlying data and methodology:

```mermaid
graph TD
    subgraph "Factor Construction Categories"
        FC["Factor Construction<br>(因子构建)"] --> TF["Technical Factors<br>(技术因子)"]
        FC --> FF["Fundamental Factors<br>(基本面因子)"]
        FC --> BF["Behavioral Factors<br>(行为因子)"]
        FC --> AF["Alternative Data Factors<br>(另类数据因子)"]
    end

    subgraph "Technical Factors"
        TF --> PriceBased["Price-Based<br>Factors"]
        TF --> VolumeBased["Volume-Based<br>Factors"]
        TF --> PriceVolume["Price-Volume<br>Relationship"]
    end

    subgraph "Fundamental Factors" 
        FF --> Valuation["Valuation<br>Factors"]
        FF --> Growth["Growth<br>Factors"]
        FF --> Quality["Quality<br>Factors"]
    end

    subgraph "Behavioral Factors"
        BF --> Momentum["Momentum<br>Factors"]
        BF --> Reversal["Reversal<br>Factors"]
        BF --> Disposition["Disposition<br>Effect"]
        BF --> Salience["Salience<br>Theory"]
    end

    subgraph "Alternative Data Factors"
        AF --> AnalystRec["Analyst<br>Recommendations"]
        AF --> FundHoldings["Fund<br>Holdings"]
        AF --> NorthboundFlow["Northbound<br>Capital Flow"]
    end
```

Sources: README.md:224-387

### Technical Factors (技术因子)

Technical factors are derived from market data such as price and volume. They capture market dynamics and trading patterns.

#### Key Technical Factor Implementations:

1. **Upper/Lower Shadow Line Factors (上下影线因子)**
   - Based on candlestick patterns to identify potential market reversals
   - Implementation leverages both traditional candlestick analysis and Williams indicators

2. **High-Frequency Price-Volume Correlation (高频价量相关性)**
   - Analyzes the relationship between price movements and trading volume at high frequencies
   - Provides insights into market momentum and liquidity

3. **Volume-Price Relationship (量价关系)**
   - Measures buying and selling pressure based on volume and price movements
   - Helps identify potential divergences between price and volume

4. **Chip Distribution Factors (筹码分布因子)**
   - Analyzes the distribution of trading positions at different price levels
   - Helps identify support and resistance levels based on trading concentration

Sources: README.md:224-228, README.md:282-288, README.md:325-329, README.md:362-368

### Fundamental and Behavioral Factors

This category includes factors based on financial data and behavioral finance theories.

#### Key Fundamental Factor Implementations:

1. **Fund Manager Excess Return Factors**
   - Tracks the stock selections of successful fund managers
   - Captures the investment insights of professional investors

#### Key Behavioral Factor Implementations:

1. **Disposition Effect Factors (处置效应因子)**
   - Based on the tendency of investors to sell winners too early and hold losers too long
   - Implements Capital Gains Overhang (CGO) metrics to quantify this effect

2. **Salience Theory Factors (凸显度因子)**
   - Based on the behavioral tendency to overweight information that stands out
   - Implements STR (Salience Theory Return) factors that identify stocks with salient characteristics

3. **Team Coin Factors (球队硬币因子)**
   - Based on research from asset pricing and sports betting
   - Identifies momentum effects in individual stocks

4. **Smart Money Factors (聪明钱因子)**
   - Tracks the behavior of sophisticated institutional investors
   - Helps identify stocks with institutional interest

Sources: README.md:242-251, README.md:275-281, README.md:289-295, README.md:369-379, README.md:380-387

### Alternative Data Factors

This category leverages non-traditional data sources for factor construction.

#### Key Alternative Data Factor Implementations:

1. **Analyst Recommendation Probability Factors**
   - Analyzes probability patterns in analyst recommendations
   - Enhances traditional "Gold Stock" portfolio strategies

2. **Industry-Effective Volume-Price Factors**
   - Applies volume-price relationship analysis at the industry level
   - Used for industry rotation strategies

Sources: README.md:349-354, README.md:355-361

## Factor Implementation Process

The typical process for implementing factors in QuantsPlaybook follows these steps:

```mermaid
flowchart LR
    subgraph "Factor Implementation Process"
        Research["Research Paper<br>Analysis"] --> DataPrep["Data<br>Preparation"]
        DataPrep --> FactorCalc["Factor<br>Calculation"]
        FactorCalc --> FactorTest["Factor<br>Testing"]
        FactorTest --> PerformanceEval["Performance<br>Evaluation"]
        PerformanceEval --> Refinement["Refinement"]
    end
```

Sources: README.md:12-16

### Data Sources and Processing

The factor implementations in QuantsPlaybook primarily rely on two data sources:
- **jqdata API**: Provides comprehensive market and fundamental data for Chinese markets
- **tushare API**: Offers financial and market data for Chinese stocks and other assets

Data processing typically involves:
1. Fetching historical price, volume, and fundamental data
2. Cleaning and preprocessing data
3. Calculating relevant metrics needed for factor construction

Sources: README.md:14

### Factor Calculation Methods

```mermaid
graph TD
    subgraph "Factor Calculation Methods"
        Factor["Factor<br>Calculation"] --> Simple["Simple<br>Transformations"]
        Factor --> Statistical["Statistical<br>Models"]
        Factor --> ML["Machine Learning<br>Models"]
        Factor --> Composite["Composite<br>Methods"]
    end

    Simple --> Ratios["Financial<br>Ratios"]
    Simple --> Rankings["Cross-sectional<br>Rankings"]
    Simple --> Technical["Technical<br>Indicators"]

    Statistical --> Regression["Regression<br>Models"]
    Statistical --> TimeSeries["Time Series<br>Analysis"]
    Statistical --> IPCA["Instrumented<br>PCA"]

    ML --> SVM["Support Vector<br>Machines"]
    ML --> Clustering["Clustering<br>Algorithms"]

    Composite --> Ensembles["Ensemble<br>Methods"]
    Composite --> Weighting["Optimized<br>Weighting"]
    
    Weighting --> composition_factor["composition_factor<br>Algorithm"]
```

Sources: README.md:335-339

### Factor Evaluation and Optimization

Factors are typically evaluated through:
1. Single-factor backtest analysis
2. Information coefficient (IC) analysis
3. Factor turnover and transaction cost analysis
4. Performance metrics (Sharpe ratio, maximum drawdown, etc.)

Factor optimization techniques include:
1. Factor timing to identify optimal market conditions
2. Combining factors through methods like:
   - Simple weighted averaging
   - The `composition_factor` algorithm
   - Instrumented Principal Component Analysis (IPCA)

Sources: README.md:335-339, README.md:341-347

## Factor Applications

### Stock Selection

Factors are primarily used for stock selection, either as standalone signals or combined into multi-factor models. Implementation examples include:

1. **Multi-factor Index Enhancement**
   - Applies factor models to enhance index returns
   - Uses adaptive risk control methods for strategy optimization

2. **Industry-Specific Factor Rotation**
   - Applies factors for industry selection and rotation
   - Combines technical and fundamental factors to identify industry trends

Sources: README.md:260-266, README.md:355-361

### Factor Timing

Some implementations focus on timing factor exposures based on market conditions:

1. **Factor Timing Models**
   - Identifies favorable market environments for specific factors
   - Dynamically adjusts factor exposures based on market conditions

Sources: README.md:341-347

## Integration with Other System Components

The factor construction module integrates with other components of the QuantsPlaybook system:

```mermaid
graph TD
    subgraph "System Integration"
        FC["Factor Construction<br>(因子构建)"]
        MT["Market Timing<br>(择时类)"]
        QV["Quantitative Value<br>(量化价值类)"]
        PO["Portfolio Optimization<br>(组合优化类)"]
        
        FC <--> MT
        FC --> QV
        FC --> PO
        MT --> PO
        QV --> PO
    end
    
    FC --> F1["Technical<br>Factors"]
    FC --> F2["Fundamental<br>Factors"]
    FC --> F3["Behavioral<br>Factors"]
    FC --> F4["Alternative<br>Data Factors"]
    
    MT --> M1["Technical<br>Analysis"]
    MT --> M2["Statistical<br>Methods"]
    
    QV --> V1["Cash Flow<br>Models"]
    QV --> V2["Financial<br>Score Models"]
    
    PO --> P1["Risk Parity"]
    PO --> P2["Multi-task<br>Learning"]
```

Sources: README.md

### Factor Construction and Market Timing

Many factors developed in the factor construction module can be adapted for market timing purposes. For example:
- Technical factors can signal potential market turning points
- Behavioral factors can indicate market sentiment extremes
- Volume-price relationship factors can identify market regimes

### Factor Construction and Portfolio Optimization

Factors serve as inputs to portfolio optimization processes:
1. Providing expected return inputs for optimization algorithms
2. Helping to identify risk factors for risk management
3. Serving as constraints or objectives in optimization models

## Future Developments

The factor construction module in QuantsPlaybook is continuously evolving with the addition of new factor methodologies from academic research and industry practice. Future directions may include:

1. More advanced machine learning approaches for factor construction
2. Integration of alternative data sources beyond analyst recommendations
3. Improved factor timing methodologies
4. Enhanced factor combination techniques

For specific implementation examples of factor construction approaches, see [Factor Construction Implementation Examples](#6.2).

---

