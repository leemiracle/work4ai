<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 2 Backtesting System · fetched 2026-11-12 -->

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/strategy.rst](doc/strategy.rst)
- [pyalgotrade/broker/__init__.py](pyalgotrade/broker/__init__.py)
- [pyalgotrade/broker/backtesting.py](pyalgotrade/broker/backtesting.py)
- [pyalgotrade/stratanalyzer/__init__.py](pyalgotrade/stratanalyzer/__init__.py)
- [pyalgotrade/strategy/__init__.py](pyalgotrade/strategy/__init__.py)
- [pyalgotrade/strategy/position.py](pyalgotrade/strategy/position.py)
- [pyalgotrade/utils/__init__.py](pyalgotrade/utils/__init__.py)
- [pyalgotrade/utils/stats.py](pyalgotrade/utils/stats.py)
- [testcases/broker_backtesting_test.py](testcases/broker_backtesting_test.py)
- [testcases/broker_test.py](testcases/broker_test.py)
- [testcases/drawdown_analyzer_test.py](testcases/drawdown_analyzer_test.py)
- [testcases/position_test.py](testcases/position_test.py)
- [testcases/sharpe_analyzer_test.py](testcases/sharpe_analyzer_test.py)
- [testcases/strategy_test.py](testcases/strategy_test.py)

</details>



The backtesting system is the core component of PyAlgoTrade that allows traders to test their strategies against historical market data. By simulating how a strategy would have performed in the past, traders can evaluate its effectiveness before risking real capital in live markets.

This document explains the architecture and components of the backtesting system, how orders are processed, and how performance is analyzed. For information about live trading, see [Live Trading](#6). For technical indicators used in strategies, see [Technical Indicators](#4).

## Backtesting System Architecture

The backtesting system in PyAlgoTrade follows an event-driven architecture where historical market data events (bars) drive the simulation. The system simulates order execution based on these events and tracks portfolio performance over time.

```mermaid
flowchart TB
    subgraph "Backtesting System"
        BF["BarFeed"]
        BK["Backtesting Broker"]
        ST["BacktestingStrategy"]
        AN["StrategyAnalyzers"]

        BF -- "1. Events" --> BK
        BF -- "2. Events" --> ST
        ST -- "3. Submit Orders" --> BK
        BK -- "4. Order Events" --> ST
        ST -- "5. Performance Data" --> AN
    end

    subgraph "External Components"
        DF["Data Sources"]
        DF --> BF
    end
```

Sources: [pyalgotrade/broker/backtesting.py:170-534](), [pyalgotrade/strategy/__init__.py:568-607]()

### Core Components and their Relationships

```mermaid
classDiagram
    class Broker {
        +getCash()
        +getShares()
        +submitOrder()
        +createMarketOrder()
        +createLimitOrder()
        +createStopOrder()
        +createStopLimitOrder()
        +cancelOrder()
    }

    class BacktestingBroker {
        -cash
        -shares
        -activeOrders
        -commission
        -barFeed
        +onBars()
        +processOrder()
        +commitOrderExecution()
    }

    class BacktestingStrategy {
        -broker
        -barFeed
        -analyzers
        +onBars()
        +run()
        +marketOrder()
        +limitOrder()
        +stopOrder()
        +stopLimitOrder()
        +enterLong()
        +enterShort()
    }

    class Order {
        -type
        -state
        -instrument
        -quantity
        -filled
        +isBuy()
        +isSell()
        +isActive()
        +getState()
    }

    class Position {
        -strategy
        -entryOrder
        -exitOrder
        -shares
        -state
        +isOpen()
        +exitMarket()
        +exitLimit()
        +exitStop()
        +getReturn()
        +getPnL()
    }

    class StrategyAnalyzer {
        +beforeAttach()
        +attached()
        +beforeOnBars()
    }

    Broker <|-- BacktestingBroker
    BacktestingStrategy --> BacktestingBroker: uses
    BacktestingStrategy --> StrategyAnalyzer: attaches
    BacktestingBroker --> Order: processes
    BacktestingStrategy --> Position: manages
    Position --> Order: contains
```

Sources: [pyalgotrade/broker/backtesting.py:170-534](), [pyalgotrade/broker/__init__.py:494-652](), [pyalgotrade/strategy/__init__.py:568-607](), [pyalgotrade/strategy/position.py:136-452](), [pyalgotrade/stratanalyzer/__init__.py:22-37]()

## Key Components

### Backtesting Broker

The backtesting broker is responsible for simulating order execution against historical data. It maintains the portfolio state (cash and shares) and processes orders as new bars arrive.

Key responsibilities:
- Managing cash and positions
- Processing orders
- Simulating fills based on bar data
- Calculating commissions
- Generating order events

```python
# Example of broker initialization
barFeed = yahoofeed.Feed()
barFeed.addBarsFromCSV("orcl", "orcl-2000-yahoofinance.csv")
cash = 10000
broker = backtesting.Broker(cash, barFeed)
```

Sources: [pyalgotrade/broker/backtesting.py:170-267]()

### Orders and Order Types

PyAlgoTrade supports several order types that are simulated by the backtesting broker:

1. **Market Orders**: Executed at the current price
2. **Limit Orders**: Executed only at specified price or better
3. **Stop Orders**: Convert to market orders when a price threshold is crossed
4. **Stop-Limit Orders**: Convert to limit orders when a price threshold is crossed

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> SUBMITTED: submitOrder()
    SUBMITTED --> ACCEPTED: onBars()
    ACCEPTED --> PARTIALLY_FILLED: onBars(), partial fill
    ACCEPTED --> FILLED: onBars(), complete fill
    PARTIALLY_FILLED --> PARTIALLY_FILLED: onBars(), partial fill
    PARTIALLY_FILLED --> FILLED: onBars(), complete fill
    INITIAL --> CANCELED: cancelOrder()
    SUBMITTED --> CANCELED: cancelOrder()
    ACCEPTED --> CANCELED: cancelOrder()
    PARTIALLY_FILLED --> CANCELED: cancelOrder()
    FILLED --> [*]
    CANCELED --> [*]
```

Sources: [pyalgotrade/broker/__init__.py:64-141](), [pyalgotrade/broker/backtesting.py:100-165]()

### Order Execution Process

The backtesting broker uses the following process to simulate order execution:

1. The broker receives new bars from the bar feed
2. For each active order:
   - Check if the order should expire
   - Process the order against the current bar
   - If fill conditions are met, generate execution info
   - Update portfolio (cash and positions)
   - Notify order events to the strategy

```mermaid
sequenceDiagram
    participant BF as BarFeed
    participant BK as BacktestingBroker
    participant ST as Strategy
    
    BF->>BK: onBars(dateTime, bars)
    activate BK
    BK->>BK: processActiveOrders()
    loop For each active order
        BK->>BK: processOrder(order, bar)
        opt Order fill conditions met
            BK->>BK: commitOrderExecution(order, fillInfo)
            BK->>ST: notifyOrderEvent(OrderEvent.FILLED)
        end
    end
    deactivate BK
    
    BF->>ST: onBars(bars)
    activate ST
    ST->>ST: Trading logic
    opt Create new order
        ST->>BK: submitOrder(order)
        BK->>BK: registerOrder(order)
        BK->>ST: notifyOrderEvent(OrderEvent.SUBMITTED)
    end
    deactivate ST
```

Sources: [pyalgotrade/broker/backtesting.py:437-479](), [pyalgotrade/strategy/__init__.py:500-517]()

### Commission Models

PyAlgoTrade provides several commission models to simulate trading costs:

1. **NoCommission**: No trading costs
2. **FixedPerTrade**: Fixed cost per trade regardless of size
3. **TradePercentage**: Cost as a percentage of trade value

```python
# Example of setting a commission model
broker.setCommission(backtesting.TradePercentage(0.001))  # 0.1% per trade
```

Sources: [pyalgotrade/broker/backtesting.py:31-94]()

## Strategy Implementation

Strategies in PyAlgoTrade inherit from `BacktestingStrategy` and implement the `onBars` method to define trading logic:

```python
# Example strategy implementation
class MyStrategy(strategy.BacktestingStrategy):
    def __init__(self, barFeed, cash=100000):
        super(MyStrategy, self).__init__(barFeed, cash)
        self.__position = None
        self.__instrument = "orcl"
        
    def onBars(self, bars):
        bar = bars[self.__instrument]
        if self.__position is None:
            # Enter long if we're not in the market
            self.__position = self.enterLong(self.__instrument, 10)
        elif bar.getClose() > self.__position.getEntryOrder().getExecutionInfo().getPrice() * 1.10:
            # Exit if we've gained 10%
            self.__position.exitMarket()
```

Sources: [pyalgotrade/strategy/__init__.py:568-607](), [testcases/strategy_test.py:37-136]()

### Position Management

PyAlgoTrade provides position classes that help manage entry and exit orders:

1. **LongPosition**: For buying and selling securities
2. **ShortPosition**: For short-selling securities

```mermaid
stateDiagram-v2
    state Position {
        [*] --> WaitingEntryState: Entry order submitted
        
        WaitingEntryState --> OpenState: Entry order filled
        WaitingEntryState --> ClosedState: Entry order canceled
        
        OpenState --> ClosedState: Exit order filled
        
        OpenState --> OpenState: Exit order canceled, can submit new exit
    }
```

Sources: [pyalgotrade/strategy/position.py:136-484]()

## Performance Analysis

PyAlgoTrade provides analyzers to evaluate strategy performance:

```mermaid
flowchart LR
    subgraph "Strategy Analyzers"
        R["Returns Analyzer"]
        S["Sharpe Ratio Analyzer"]
        D["Drawdown Analyzer"]
        T["Trades Analyzer"]
    end
    
    ST["Strategy"] --> R
    ST --> S
    ST --> D
    ST --> T
    
    R --> P["Performance Metrics"]
    S --> P
    D --> P
    T --> P
```

Common performance metrics:
- **Returns**: Calculates cumulative and period returns
- **Sharpe Ratio**: Measures risk-adjusted performance
- **Drawdown**: Tracks maximum drawdown and duration
- **Trades Analysis**: Analyzes winning/losing trades, profit factors, etc.

```python
# Example of attaching analyzers
strategy = MyStrategy(barFeed, 100000)
returnsAnalyzer = returns.Returns()
strategy.attachAnalyzer(returnsAnalyzer)
sharpeAnalyzer = sharpe.SharpeRatio()
strategy.attachAnalyzer(sharpeAnalyzer)
```

Sources: [pyalgotrade/stratanalyzer/__init__.py:22-37](), [testcases/sharpe_analyzer_test.py:35-143](), [testcases/drawdown_analyzer_test.py:180-263]()

## Running a Backtest

To run a backtest, you need to:
1. Load historical data into a bar feed
2. Create a strategy
3. Attach analyzers
4. Run the simulation
5. Analyze the results

```python
# Example of running a backtest
def run_backtest():
    # 1. Load the data
    barFeed = yahoofeed.Feed()
    barFeed.addBarsFromCSV("orcl", "orcl-2000-yahoofinance.csv")
    
    # 2. Create the strategy
    strategy = MyStrategy(barFeed, 100000)
    
    # 3. Attach analyzers
    returnsAnalyzer = returns.Returns()
    strategy.attachAnalyzer(returnsAnalyzer)
    
    # 4. Run the simulation
    strategy.run()
    
    # 5. Analyze the results
    print("Final portfolio value: $%.2f" % strategy.getResult())
    print("Cumulative returns: %.2f %%" % (returnsAnalyzer.getCumulativeReturns()[-1] * 100))
```

Sources: [pyalgotrade/strategy/__init__.py:512-519](), [testcases/strategy_test.py:79-91]()

## Backtesting System Limitations

While the backtesting system provides a realistic simulation, users should be aware of its limitations:

1. **Look-Ahead Bias**: Ensure your strategy doesn't use future information
2. **Survivorship Bias**: Be aware that delisted securities may not be in your datasets
3. **Liquidity Assumptions**: The system assumes you can always trade at the simulated price
4. **Slippage**: Real-world executions often occur at worse prices than expected
5. **Transaction Costs**: Commission models may not capture all real-world costs

The backtesting system attempts to mitigate some of these through volume limits, commission models, and slippage simulation, but perfect realism is impossible.

Sources: [pyalgotrade/broker/backtesting.py:221-292](), [pyalgotrade/broker/backtesting.py:339-394]()

## Conclusion

The backtesting system in PyAlgoTrade provides a powerful framework for developing and testing trading strategies. It simulates order execution, manages positions, calculates commissions, and analyzes performance, all in a realistic event-driven environment.

By understanding the components and behavior of the backtesting system, you can develop more effective trading strategies and better interpret their historical performance.

---

