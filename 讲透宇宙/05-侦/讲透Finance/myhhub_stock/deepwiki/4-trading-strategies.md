<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 4 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/.gitignore](instock/.gitignore)
- [instock/core/strategy/backtrace_ma250.py](instock/core/strategy/backtrace_ma250.py)
- [instock/core/strategy/breakthrough_platform.py](instock/core/strategy/breakthrough_platform.py)
- [instock/core/strategy/high_tight_flag.py](instock/core/strategy/high_tight_flag.py)
- [instock/core/strategy/keep_increasing.py](instock/core/strategy/keep_increasing.py)
- [instock/core/strategy/low_atr.py](instock/core/strategy/low_atr.py)
- [instock/core/strategy/low_backtrace_increase.py](instock/core/strategy/low_backtrace_increase.py)
- [instock/core/strategy/parking_apron.py](instock/core/strategy/parking_apron.py)
- [instock/core/strategy/turtle_trade.py](instock/core/strategy/turtle_trade.py)
- [instock/trade/strategies/stratey1.py](instock/trade/strategies/stratey1.py)

</details>



## Overview

The Trading Strategies component of InStock provides a framework for implementing, testing, and executing various stock selection methodologies. This document details the available trading strategies, their implementation, and their role in the system's stock selection process. For information about backtesting these strategies, see [Backtesting](#4.2), and for details on automatic trading implementation, see [Automatic Trading](#4.3).

The InStock system includes multiple pre-built trading strategies that analyze stock patterns, indicators, and price movements to identify potential investment opportunities according to different methodologies.

Sources: [README.md:114-159]()

## Strategy Architecture

Trading strategies in InStock follow a consistent implementation pattern, allowing for easy addition of new strategies while maintaining compatibility with the stock selection, backtesting, and visualization components.

```mermaid
flowchart TD
    subgraph "Strategy Framework"
        StrategyInterface["Strategy Interface"]
        StrategyImplementation["Strategy Implementations"]
        StrategyExecution["Strategy Execution"]
        
        StrategyInterface --> StrategyImplementation
        StrategyImplementation --> StrategyExecution
    end
    
    subgraph "Data Layer"
        DB[(Database)]
        StockData["Stock Data"]
        IndicatorData["Technical Indicators"]
        PatternData["K-line Patterns"]
        
        StockData --> DB
        IndicatorData --> DB
        PatternData --> DB
    end
    
    subgraph "Selection & Analysis"
        StockSelection["Stock Selection"]
        Backtesting["Backtesting"]
        
        StockSelection --> Backtesting
    end
    
    DB --> StrategyInterface
    StrategyExecution --> StockSelection
    StrategyExecution --> DB
```

Each strategy follows a common interface pattern with a `check()` function that:
1. Accepts stock code, historical data, date parameters
2. Returns a boolean indicating whether the stock meets the strategy criteria

Sources: [instock/core/strategy/breakthrough_platform.py:13-49](), [instock/core/strategy/backtrace_ma250.py:12-87](), [instock/core/strategy/keep_increasing.py:11-38]()

## Available Trading Strategies

InStock comes with 10 built-in trading strategies that implement different technical analysis methodologies. Each strategy is registered in the system and can be individually selected for analysis.

| Strategy ID | Chinese Name | English Name | Focus Area |
|-------------|-------------|--------------|------------|
| enter | 放量上涨 | Volume-Based Increase | Volume and price analysis |
| keep_increasing | 均线多头 | MA Uptrend | Moving average trend analysis |
| parking_apron | 停机坪 | Parking Apron | Consolidation after rise pattern |
| backtrace_ma250 | 回踩年线 | MA250 Retracement | Yearly moving average support |
| breakthrough_platform | 突破平台 | Platform Breakthrough | Breakout from consolidation |
| low_backtrace_increase | 无大幅回撤 | No Significant Pullback | Steady growth pattern |
| turtle_trade | 海龟交易法则 | Turtle Trading Rules | Breakout based system |
| high_tight_flag | 高而窄的旗形 | High Tight Flag | Flag pattern identification |
| climax_limitdown | 放量跌停 | Volume Limit Down | Climax selling opportunities |
| low_atr | 低ATR成长 | Low ATR Growth | Low volatility growth |

Sources: [instock/core/tablestructure.py:368-391]()

### Strategy Implementations

Below are detailed descriptions of several key strategies:

#### Platform Breakthrough (突破平台)

This strategy identifies stocks that have broken through their 60-day moving average with increased volume, indicating potential upward momentum.

**Selection Criteria:**
1. Stock's closing price >= 60-day moving average > opening price within the last 60 days
2. The breakthrough day must show increased volume (using the volume increase criteria)
3. Before the breakthrough, the stock's closing price must have been within -5% to +20% of the 60-day moving average

```mermaid
sequenceDiagram
    participant "Price Data" as PriceData
    participant "breakthrough_platform.check()" as Strategy
    participant "Technical Indicators" as Indicators
    participant "Volume Analysis" as Volume
    
    PriceData->>Strategy: Stock price history
    Strategy->>Indicators: Calculate MA60
    Strategy->>Strategy: Find where close>=MA60>open
    Strategy->>Volume: Verify volume increase
    Strategy->>Strategy: Check prior price-MA60 relationship
    Strategy-->>PriceData: Return selection decision
```

Sources: [instock/core/strategy/breakthrough_platform.py:13-49]()

#### MA250 Retracement (回踩年线)

This strategy looks for stocks that have recently pulled back to their 250-day moving average (yearly line) after a strong uptrend, with decreased volume during the pullback indicating a potential buying opportunity.

**Selection Criteria:**
1. Divide analysis into two segments: before and after the highest closing price in the last 60 days
2. First segment must show breakthrough from below the 250-day moving average
3. Second segment must remain above the 250-day moving average
4. The time between the highest price and lowest price in the second segment must be 10-50 days
5. Volume at highest price must be at least twice the volume at the lowest price
6. The lowest price must be less than 80% of the highest price

Sources: [instock/core/strategy/backtrace_ma250.py:12-87]()

#### MA Uptrend (均线多头)

This strategy identifies stocks with consistently rising moving averages, indicating strong upward momentum.

**Selection Criteria:**
1. The 30-day moving average from 30 days ago < 20 days ago < 10 days ago < current day
2. The current 30-day moving average must be at least 20% higher than the 30-day moving average from 30 days ago

Sources: [instock/core/strategy/keep_increasing.py:11-38]()

## Strategy System Integration

The trading strategies are integrated into the InStock system workflow as shown below:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        StockFetch["Stock Fetch"]
        ETFFetch["ETF Fetch"]
    end
    
    subgraph "Data Processing"
        Database[(Database)]
        IndicatorCalc["Technical Indicator Calculation"]
        PatternRecog["K-line Pattern Recognition"]
    end
    
    subgraph "Strategy Application"
        StrategyModules["Strategy Modules"]
        StrategyExecute["strategy_data_daily_job.py"]
    end
    
    subgraph "Analysis & Presentation"
        StockSelection["Stock Selection"]
        Backtesting["Backtesting"]
        WebInterface["Web Interface"]
    end
    
    StockFetch --> Database
    ETFFetch --> Database
    Database --> IndicatorCalc
    Database --> PatternRecog
    
    IndicatorCalc --> StrategyModules
    PatternRecog --> StrategyModules
    Database --> StrategyModules
    
    StrategyModules --> StrategyExecute
    StrategyExecute --> Database
    
    Database --> StockSelection
    Database --> Backtesting
    StockSelection --> WebInterface
    Backtesting --> WebInterface
```

Sources: [instock/core/tablestructure.py:368-391]()

## Strategy Execution

The strategies are executed as part of the daily job system. Each strategy is applied to all stocks in the database, and the results are stored for further analysis, backtesting, and visualization.

### Execution Process

1. **Data Collection**: Historical price data is retrieved from the database
2. **Technical Indicators**: Required indicators are calculated (MA60, MA250, etc.)
3. **Strategy Application**: Each strategy's `check()` function is called
4. **Result Storage**: Results are stored in the database in strategy-specific tables
5. **Integration**: Results feed into the stock selection and backtesting systems

### Batch Processing

InStock supports batch processing of strategies across multiple time periods:

1. Current time: `python strategy_data_daily_job.py`
2. Specific date: `python strategy_data_daily_job.py 2022-03-01`
3. Multiple dates: `python strategy_data_daily_job.py 2022-01-01,2021-02-08,2022-03-12`
4. Date range: `python strategy_data_daily_job.py 2022-01-01 2022-03-01`

Sources: [README.md:187-206]()

## Data Model

Trading strategies results are stored in their respective tables in the database, following a consistent structure:

```mermaid
erDiagram
    CN_STOCK_SPOT ||--o{ CN_STOCK_STRATEGIES : "applies to"
    CN_STOCK_STRATEGIES ||--o{ CN_STOCK_BACKTEST_DATA : "feeds into"
    
    CN_STOCK_SPOT {
        date date
        code string
        name string
        open float
        close float
        high float
        low float
        volume float
    }
    
    CN_STOCK_STRATEGIES {
        date date
        code string
        name string
        strategy_result boolean
    }
    
    CN_STOCK_BACKTEST_DATA {
        date date
        code string
        name string
        rate_1 float
        rate_2 float
        rate_3 float
        rate_5 float
        rate_10 float
        rate_20 float
        rate_60 float
    }
```

Each strategy has its own table (e.g., `cn_stock_strategy_enter`, `cn_stock_strategy_turtle_trade`) created with the structure defined in `TABLE_CN_STOCK_STRATEGIES`. These tables include the foreign key columns plus the rate fields for backtesting.

Sources: [instock/core/tablestructure.py:368-391](), [instock/core/tablestructure.py:275-277]()

## Adding Custom Strategies

InStock's modular design allows for easy addition of new trading strategies. To add a custom strategy:

1. Create a new Python file in the `instock/core/strategy/` directory
2. Implement the `check()` function with the standard interface:
   ```python
   def check(code_name, data, date=None, threshold=60):
       # Strategy logic here
       return True/False
   ```
3. Add the strategy to the `TABLE_CN_STOCK_STRATEGIES` list in `tablestructure.py`

## Conclusion

The trading strategies in InStock provide a robust framework for implementing and testing various technical analysis approaches. The system's modular design allows for easy extension with custom strategies, while the integrated backtesting capabilities enable validation and refinement of these strategies.

For more information on how these strategies are validated through historical testing, refer to the [Backtesting](#4.2) documentation.

---

