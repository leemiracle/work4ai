<!-- source: DeepWiki mcp.deepwiki.com · repo paperswithbacktest/awesome-systematic-trading · page 3 Example Strategy Implementations · fetched 2026-11-12 -->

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

