<!-- source: DeepWiki mcp.deepwiki.com · repo je-suis-tm/quant-trading · page 2 Quant Trading Systems · fetched 2026-11-12 -->

# Quant Trading Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [preview/awesome asset.png](preview/awesome asset.png)
- [preview/awesome ma.png](preview/awesome ma.png)
- [preview/awesome positions.png](preview/awesome positions.png)
- [preview/bollinger bands bottom w pattern.png](preview/bollinger bands bottom w pattern.png)
- [preview/heikin-ashi asset value.png](preview/heikin-ashi asset value.png)
- [preview/heikin-ashi positions.png](preview/heikin-ashi positions.png)
- [preview/macd oscillator.png](preview/macd oscillator.png)
- [preview/macd positions.png](preview/macd positions.png)
- [preview/pair trading asset.png](preview/pair trading asset.png)
- [preview/pair trading eg two step.PNG](preview/pair trading eg two step.PNG)
- [preview/pair trading positions.png](preview/pair trading positions.png)

</details>



The Quant Trading Systems component encompasses the core quantitative trading strategies, technical indicators, and market data analysis tools within the repository. This system provides implementations of various trading approaches and indicators to facilitate quantitative analysis and algorithmic trading in financial markets.

For information about specific applications in specialized markets such as agriculture and oil, please refer to the [Smart Farmers Project](#3) and [Oil Money Project](#4) respectively.

## System Architecture

The Quant Trading Systems is structured around three main components: Trading Strategies, Technical Indicators, and Market Data. These components work together to provide a comprehensive framework for developing, testing, and implementing trading strategies.

```mermaid
flowchart TD
    QTS["Quant Trading Systems"] --> TS["Trading Strategies"]
    QTS --> TI["Technical Indicators"]
    QTS --> MD["Market Data"]
    
    TS --> PT["Pair Trading"]
    TS --> MT["Momentum Trading"]
    
    PT --> PT1["Asset Selection"]
    PT --> PT2["Correlation Analysis"]
    PT --> PT3["Signal Generation"]
    PT --> PT4["Position Management"]
    
    MT --> MT1["Technical Indicator Calculation"]
    MT --> MT2["Signal Generation"]
    MT --> MT3["Position Management"]
    
    TI --> HA["Heikin-Ashi"]
    TI --> MC["MACD"]
    TI --> AO["Awesome Oscillator"]
    TI --> BB["Bollinger Bands"]
    
    MD --> TYC["Treasury Yield Curve"]
    MD --> CME["CME Holidays"]
```

Sources: preview/pair trading positions.png, preview/heikin-ashi asset value.png, preview/heikin-ashi positions.png, preview/macd positions.png, preview/awesome asset.png

## Data Flow

The Quant Trading Systems follows a typical quantitative trading workflow, from data acquisition through signal generation to position management.

```mermaid
flowchart LR
    MD["Market Data Sources"] --> DA["Data Acquisition"]
    DA --> PP["Data Preprocessing"]
    PP --> TA["Technical Analysis"]
    TA --> SG["Signal Generation"]
    SG --> PM["Position Management"]
    PM --> PV["Performance Visualization"]
    
    subgraph "Technical Indicators"
    HA["Heikin-Ashi"]
    MACD["MACD"]
    AO["Awesome Oscillator"]
    BB["Bollinger Bands"]
    end
    
    TA --> HA
    TA --> MACD
    TA --> AO
    TA --> BB
    
    HA --> SG
    MACD --> SG
    AO --> SG
    BB --> SG
```

Sources: preview/pair trading positions.png, preview/macd oscillator.png

## Trading Strategies

The system implements multiple trading strategies, with the primary focus on Pair Trading and Momentum Trading.

### Pair Trading

Pair Trading (also known as statistical arbitrage) is a market-neutral strategy that involves trading two correlated securities based on their spread. The system implements this approach through several key steps:

1. **Asset Selection**: Identifies pairs of assets with historical correlation
2. **Correlation Analysis**: Analyzes the statistical relationship between assets
3. **Signal Generation**: Determines entry and exit points based on spread divergence
4. **Position Management**: Handles trade execution and risk management

The implementation uses a two-step approach, as visualized in the pair trading example:

```mermaid
flowchart TD
    Step1["Step 1: Statistical Analysis"] --> PCTest["Perform Cointegration Test"]
    PCTest --> SelectPairs["Select Suitable Pairs"]
    
    Step2["Step 2: Trading Process"] --> MonitorSpread["Monitor Spread Between Pairs"]
    MonitorSpread --> CalcZScore["Calculate Z-Score"]
    CalcZScore --> GenSignals["Generate Trading Signals"]
    GenSignals --> ExecTrade["Execute Trades Based on Signals"]
    
    subgraph "Position Management"
    Long["Long Undervalued Asset"]
    Short["Short Overvalued Asset"]
    MonitorMean["Monitor Mean Reversion"]
    ClosePos["Close Positions"]
    end
    
    ExecTrade --> Long
    ExecTrade --> Short
    Long --> MonitorMean
    Short --> MonitorMean
    MonitorMean --> ClosePos
```

Sources: preview/pair trading positions.png, preview/pair trading eg two step.PNG

### Momentum Trading

Momentum Trading leverages technical indicators to identify trending markets and generate signals based on the principle that securities that have performed well (or poorly) will continue that trend.

The system implements this strategy through:

1. **Technical Indicator Calculation**: Computing various indicators to identify trends
2. **Signal Generation**: Determining entry and exit points based on indicator signals
3. **Position Management**: Handling position sizing and risk control

Sources: preview/macd positions.png, preview/awesome asset.png

## Technical Indicators

The system implements several technical indicators that can be used independently or as part of trading strategies.

### Heikin-Ashi

The Heikin-Ashi technique is a modified candlestick charting method used to identify trends more easily by filtering out market noise. Unlike standard candlesticks, Heikin-Ashi candlesticks are calculated using average prices.

```mermaid
flowchart LR
    OD["Original Data"] --> HACalc["Heikin-Ashi Calculation"]
    HACalc --> HAChart["Heikin-Ashi Chart"]
    
    subgraph "Calculation Process"
    HAO["HA Open = (Previous HA Open + Previous HA Close)/2"]
    HAC["HA Close = (Open + High + Low + Close)/4"]
    HAH["HA High = MAX(High, HA Open, HA Close)"]
    HAL["HA Low = MIN(Low, HA Open, HA Close)"]
    end
    
    HACalc --> HAO
    HACalc --> HAC
    HACalc --> HAH
    HACalc --> HAL
    
    HAChart --> AV["Asset Value Visualization"]
    HAChart --> PV["Position Visualization"]
```

The system uses Heikin-Ashi charts for:
- Identifying trending markets
- Filtering out market noise
- Visual confirmation of trade signals

Sources: preview/heikin-ashi asset value.png, preview/heikin-ashi positions.png

### MACD (Moving Average Convergence Divergence)

MACD is a trend-following momentum indicator that shows the relationship between two moving averages of a security's price.

```mermaid
flowchart LR
    Price["Price Data"] --> MACD["MACD Calculation"]
    MACD --> MACDLine["MACD Line"]
    MACD --> SignalLine["Signal Line"]
    MACD --> Histogram["MACD Histogram"]
    
    subgraph "Calculation Process"
    MACDCalc["MACD Line = 12-period EMA - 26-period EMA"]
    SigCalc["Signal Line = 9-period EMA of MACD Line"]
    HistCalc["Histogram = MACD Line - Signal Line"]
    end
    
    MACD --> MACDCalc
    MACDCalc --> SigCalc
    MACDCalc --> HistCalc
    
    MACDLine --> SG["Signal Generation"]
    SignalLine --> SG
    Histogram --> OV["Oscillator Visualization"]
    SG --> PV["Position Visualization"]
```

The system uses MACD for:
- Identifying trends and momentum
- Determining potential reversal points
- Generating buy/sell signals based on crossovers

Sources: preview/macd positions.png, preview/macd oscillator.png

### Awesome Oscillator

The Awesome Oscillator (AO) is a momentum indicator that depicts the difference between a 5-period and a 34-period simple moving average of median prices.

```mermaid
flowchart LR
    Price["Price Data"] --> AO["Awesome Oscillator Calculation"]
    AO --> AOVAL["AO Value"]
    
    subgraph "Calculation Process"
    SMA5["5-period SMA of Median Price"]
    SMA34["34-period SMA of Median Price"]
    Diff["AO = SMA5 - SMA34"]
    end
    
    AO --> SMA5
    AO --> SMA34
    SMA5 --> Diff
    SMA34 --> Diff
    
    AOVAL --> SG["Signal Generation"]
    SG --> PV["Position Visualization"]
    AOVAL --> OV["Oscillator Visualization"]
```

The system utilizes the Awesome Oscillator for:
- Measuring market momentum
- Identifying potential reversals
- Confirming trend strength

Sources: preview/awesome asset.png

### Bollinger Bands

Bollinger Bands are volatility bands placed above and below a moving average, which help identify overbought or oversold conditions.

```mermaid
flowchart LR
    Price["Price Data"] --> BB["Bollinger Bands Calculation"]
    BB --> UpperBand["Upper Bollinger Band"]
    BB --> MiddleBand["Middle Bollinger Band (20-period SMA)"]
    BB --> LowerBand["Lower Bollinger Band"]
    
    subgraph "Calculation Process"
    SMA["20-period SMA"]
    STDEV["20-period Standard Deviation"]
    UB["Upper Band = SMA + (STDEV * 2)"]
    LB["Lower Band = SMA - (STDEV * 2)"]
    end
    
    BB --> SMA
    BB --> STDEV
    SMA --> UB
    STDEV --> UB
    SMA --> LB
    STDEV --> LB
    
    UpperBand --> VP["Volatility Pattern Recognition"]
    LowerBand --> VP
    VP --> WPattern["W Pattern Detection"]
    VP --> MPattern["M Pattern Detection"]
    VP --> SG["Signal Generation"]
```

The system employs Bollinger Bands for:
- Measuring market volatility
- Identifying potential breakouts
- Recognizing chart patterns such as the "W" bottom pattern

Sources: preview/bollinger bands bottom w pattern.png

## Market Data

The system incorporates various market data sources to support trading strategies and technical analysis:

### Treasury Yield Curve

The Treasury Yield Curve provides information about interest rates across different maturities of government debt. The system uses this data for:
- Economic analysis
- Interest rate forecasting
- Risk assessment

### CME Holidays

The system integrates CME (Chicago Mercantile Exchange) holiday calendar information for:
- Trading schedule management
- Data adjustment
- Backtesting normalization

## Implementation Components

The Quant Trading Systems is composed of several key implementation components that work together to facilitate the development and execution of trading strategies.

```mermaid
classDiagram
    class TradingSystem {
        +loadData()
        +processData()
        +generateSignals()
        +executeStrategy()
        +evaluatePerformance()
    }
    
    class TechnicalIndicator {
        +calculate()
        +visualize()
        +generateSignals()
    }
    
    class PairTrading {
        +findCointegration()
        +calculateSpread()
        +calculateZScore()
        +generateSignals()
        +managePositions()
    }
    
    class MomentumTrading {
        +calculateIndicators()
        +identifyTrend()
        +generateSignals()
        +managePositions()
    }
    
    class MarketData {
        +fetchData()
        +cleanData()
        +adjustForHolidays()
        +generateTimeSeries()
    }
    
    TradingSystem --> TechnicalIndicator
    TradingSystem --> PairTrading
    TradingSystem --> MomentumTrading
    TradingSystem --> MarketData
    
    TechnicalIndicator <|-- HeikinAshi
    TechnicalIndicator <|-- MACD
    TechnicalIndicator <|-- AwesomeOscillator
    TechnicalIndicator <|-- BollingerBands
    
    PairTrading --> TechnicalIndicator
    MomentumTrading --> TechnicalIndicator
```

Sources: preview/pair trading positions.png, preview/heikin-ashi asset value.png, preview/macd positions.png, preview/awesome asset.png

## Usage Examples

The Quant Trading Systems offers a range of capabilities for developing and implementing trading strategies. Below are typical usage patterns:

### Pair Trading Implementation Example

```
1. Identify potential pairs through correlation/cointegration analysis
2. Calculate spread and Z-score for selected pairs
3. Set entry/exit thresholds (typically based on standard deviations)
4. Generate trading signals when thresholds are crossed
5. Manage positions until mean reversion occurs
6. Track performance metrics
```

Sources: preview/pair trading positions.png, preview/pair trading eg two step.PNG

### Momentum Trading Implementation Example

```
1. Select appropriate technical indicators (MACD, Awesome Oscillator, etc.)
2. Calculate indicator values for price data
3. Identify trend direction and strength
4. Generate entry signals based on indicator crossovers or threshold values
5. Set stop-loss and take-profit levels
6. Manage positions according to indicator signals
7. Evaluate strategy performance
```

Sources: preview/macd positions.png, preview/awesome asset.png, preview/macd oscillator.png

## Summary

The Quant Trading Systems provides a comprehensive framework for developing, testing, and implementing quantitative trading strategies. By combining various technical indicators with sophisticated trading approaches like Pair Trading and Momentum Trading, the system enables data-driven trading decisions.

For more detailed information about specific components, please refer to:
- [Pair Trading Strategy](#2.1)
- [Technical Indicators](#2.2)
- [Heikin-Ashi Charts](#2.2.1)
- [MACD Indicator](#2.2.2)
- [Awesome Oscillator](#2.2.3)
- [Market Data](#2.3)

Sources: preview/pair trading positions.png, preview/heikin-ashi asset value.png, preview/heikin-ashi positions.png, preview/macd positions.png, preview/awesome asset.png, preview/macd oscillator.png, preview/bollinger bands bottom w pattern.png, preview/pair trading eg two step.PNG

---

