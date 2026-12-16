<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 3 Trading Components · fetched 2026-11-12 -->

# Trading Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_blotter.py](tests/finance/test_blotter.py)
- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/risk/__init__.py](tests/risk/__init__.py)
- [tests/risk/test_risk_cumulative.py](tests/risk/test_risk_cumulative.py)
- [tests/risk/test_risk_period.py](tests/risk/test_risk_period.py)

</details>



This page documents the key components used in executing trading strategies in Catalyst. It provides an overview of how orders are processed, how market impact and costs are simulated, and how performance is tracked. For more details on specific aspects, see the child pages on [Order Management](#3.1), [Slippage and Commission Models](#3.2), and [Risk and Performance Metrics](#3.3).

## Component Architecture

The trading components in Catalyst form the execution engine that powers both backtesting and live trading. These components work together to create a realistic simulation of market behavior and track the performance of trading strategies.

**Trading Components Architecture**

```mermaid
graph TD
    subgraph "Trading Components"
        Blotter["Blotter / ExchangeBlotter"]
        SlippageModels["Slippage Models"]
        CommissionModels["Commission Models"]
        PerformanceTracker["PerformanceTracker"]
        RiskMetrics["Risk Metrics"]
    end

    subgraph "External Components"
        TradingAlgorithm["TradingAlgorithm"]
        CCXT["CCXT Adapter"]
        DataPortal["DataPortal"]
    end

    TradingAlgorithm -->|"Places orders"| Blotter
    Blotter -->|"Applies slippage"| SlippageModels
    Blotter -->|"Applies commission"| CommissionModels
    Blotter -->|"Executes orders via"| CCXT
    Blotter -->|"Reports transactions"| PerformanceTracker
    PerformanceTracker -->|"Calculates"| RiskMetrics
    DataPortal -->|"Provides market data"| SlippageModels
```

Sources: [tests/finance/test_blotter.py:1-100](), [tests/finance/test_slippage.py:33-40](), [tests/finance/test_commissions.py:10-19](), [tests/risk/test_risk_cumulative.py:50-61]()

## Order Management

The Blotter is the core component responsible for order management in Catalyst. It tracks open orders, handles order execution, and applies slippage and commission models to simulate realistic trading conditions.

**Order Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> OPEN: order()
    OPEN --> FILLED: get_transactions()
    OPEN --> CANCELLED: cancel()
    OPEN --> REJECTED: reject()
    OPEN --> HELD: hold()
    HELD --> OPEN: get_transactions()
    HELD --> CANCELLED: cancel()
    FILLED --> [*]
    CANCELLED --> [*]
    REJECTED --> [*]
```

Sources: [tests/finance/test_blotter.py:120-132](), [tests/finance/test_blotter.py:190-217](), [tests/finance/test_blotter.py:258-320]()

### Blotter

The `Blotter` class is the central order management system in Catalyst. It maintains collections of orders in various states and handles the progression of orders through their lifecycle.

Key features of the Blotter:
- Tracks open, filled, cancelled, and rejected orders
- Supports different order types (market, limit, stop, stop-limit)
- Applies slippage and commission models to simulate market impact and trading costs
- Interacts with exchanges (via CCXT) for live trading
- Manages cancel policies to control when orders should be cancelled

```mermaid
classDiagram
    class Blotter {
        +open_orders: dict
        +new_orders: list
        +orders: dict
        +order(asset, amount, style): Order
        +batch_order(order_arg_lists): list
        +cancel(order_id)
        +cancel_all_orders_for_asset(asset)
        +reject(order_id, reason)
        +hold(order_id, reason)
        +execute_cancel_policy(event)
        +get_transactions(bar_data): tuple
        +prune_orders(closed_orders)
    }
```

Sources: [tests/finance/test_blotter.py:45-411]()

### Order Types

Catalyst supports several order types to handle different trading strategies:

| Order Type      | Description                                               | Parameters                |
|-----------------|-----------------------------------------------------------|---------------------------|
| MarketOrder     | Execute at current market price                           | None                      |
| LimitOrder      | Execute only at specified price or better                 | limit_price               |
| StopOrder       | Becomes market order when price reaches stop              | stop_price                |
| StopLimitOrder  | Becomes limit order when price reaches stop               | limit_price, stop_price   |

Each order type has different execution behavior and is handled accordingly by the slippage models.

Sources: [tests/finance/test_blotter.py:23-28](), [tests/finance/test_blotter.py:105-117]()

### Cancel Policies

Cancel policies control when orders should be automatically cancelled:

| Policy     | Description                                      |
|------------|--------------------------------------------------|
| EODCancel  | Cancels orders at the end of the trading session |
| NeverCancel| Never automatically cancels orders               |

Sources: [tests/finance/test_blotter.py:21-22](), [tests/finance/test_blotter.py:153-188]()

## Slippage Models

Slippage models simulate the price impact of orders on the market. They account for the fact that large orders typically execute at less favorable prices than the current market price.

```mermaid
classDiagram
    class SlippageModel {
        +process_order(data, order): tuple
        +simulate(data, asset, orders): generator
    }
    
    class EquitySlippageModel {
        +allowed_asset_types: tuple
    }
    
    class FutureSlippageModel {
        +allowed_asset_types: tuple
    }
    
    class VolumeShareSlippage {
        +volume_limit: float
        +price_impact: float
        +simulate(data, asset, orders): generator
    }
    
    class VolatilityVolumeShare {
        +volume_limit: float
        +_get_window_data(data, asset, window_length): tuple
        +process_order(data, order): tuple
    }
    
    SlippageModel <|-- EquitySlippageModel
    SlippageModel <|-- FutureSlippageModel
    EquitySlippageModel <|-- VolumeShareSlippage
    VolumeShareSlippage <|-- VolatilityVolumeShare
```

Sources: [tests/finance/test_slippage.py:33-40](), [tests/finance/test_slippage.py:100-127](), [tests/finance/test_slippage.py:160-188](), [tests/finance/test_slippage.py:743-808]()

### VolumeShareSlippage

The `VolumeShareSlippage` model simulates price impact based on the percentage of volume an order represents. Key characteristics:

- Limits orders to a percentage of the bar's volume
- Adjusts price based on the order's volume share
- Considers order direction (buy/sell) for price adjustment
- Respects limit prices when provided

Sources: [tests/finance/test_slippage.py:160-188](), [tests/finance/test_slippage.py:634-698]()

### VolatilityVolumeShare

The `VolatilityVolumeShare` model extends `VolumeShareSlippage` to incorporate asset volatility into price impact calculation:

- Uses historical price data to calculate volatility
- Adjusts price impact based on asset volatility
- Falls back to a default impact level when historical data is unavailable

Sources: [tests/finance/test_slippage.py:743-861]()

## Commission Models

Commission models simulate the costs associated with trading. Catalyst provides a variety of models to represent different fee structures used by brokers and exchanges.

```mermaid
classDiagram
    class CommissionModel {
        +calculate(order, transaction): float
        +allowed_asset_types: tuple
    }
    
    class EquityCommissionModel {
        +allowed_asset_types: tuple
    }
    
    class FutureCommissionModel {
        +allowed_asset_types: tuple
    }
    
    class PerTrade {
        +cost: float
        +calculate(order, transaction): float
    }
    
    class PerShare {
        +cost: float
        +min_trade_cost: float
        +calculate(order, transaction): float
    }
    
    class PerDollar {
        +cost: float
        +calculate(order, transaction): float
    }
    
    class PerContract {
        +cost: float
        +exchange_fee: float
        +min_trade_cost: float
        +calculate(order, transaction): float
    }
    
    class PerFutureTrade {
        +cost: dict
        +calculate(order, transaction): float
    }
    
    CommissionModel <|-- EquityCommissionModel
    CommissionModel <|-- FutureCommissionModel
    EquityCommissionModel <|-- PerTrade
    EquityCommissionModel <|-- PerShare
    EquityCommissionModel <|-- PerDollar
    FutureCommissionModel <|-- PerContract
    FutureCommissionModel <|-- PerFutureTrade
```

Sources: [tests/finance/test_commissions.py:10-19](), [tests/finance/test_commissions.py:86-125]()

### Available Commission Models

Catalyst provides several commission models to simulate different fee structures:

| Model | Asset Type | Description | Parameters |
|-------|------------|-------------|------------|
| PerTrade | Equity | Fixed fee per trade | cost |
| PerShare | Equity | Cost per share with optional minimum | cost, min_trade_cost |
| PerDollar | Equity | Cost as percentage of trade value | cost |
| PerContract | Future | Cost per contract plus exchange fee | cost, exchange_fee, min_trade_cost |
| PerFutureTrade | Future | Fixed fee per future trade | cost |

Sources: [tests/finance/test_commissions.py:127-272]()

## Risk and Performance Metrics

Risk and performance metrics track and analyze the results of trading strategies. These metrics provide insights into the strategy's performance, risk profile, and behavior.

```mermaid
classDiagram
    class RiskMetricsCumulative {
        +algorithm_volatility: list
        +sharpe: list
        +sortino: list
        +information: list
        +beta: list
        +alpha: list
        +max_drawdowns: list
        +update(dt, returns, benchmark_returns, leverage): void
    }
    
    class RiskMetricsPeriod {
        +start_session: datetime
        +end_session: datetime
        +algorithm_period_returns: float
        +benchmark_period_returns: float
        +algorithm_volatility: float
        +benchmark_volatility: float
        +sharpe: float
        +sortino: float
        +information: float
        +beta: float
        +alpha: float
        +max_drawdown: float
    }
    
    class RiskReport {
        +month_periods: list
        +three_month_periods: list
        +six_month_periods: list
        +year_periods: list
    }
    
    RiskReport o-- RiskMetricsPeriod
```

Sources: [tests/risk/test_risk_cumulative.py:50-61](), [tests/risk/test_risk_period.py:59-65](), [tests/risk/test_risk_period.py:579-606]()

### Performance Metrics Tracked

The risk and performance tracking components calculate a wide range of metrics:

| Metric | Description |
|--------|-------------|
| Returns | Total returns for algorithm and benchmark |
| Volatility | Standard deviation of returns |
| Sharpe Ratio | Risk-adjusted return (return per unit of risk) |
| Sortino Ratio | Return per unit of downside risk |
| Information Ratio | Excess return per unit of tracking risk |
| Beta | Sensitivity to market movements |
| Alpha | Excess return beyond what would be predicted by beta |
| Maximum Drawdown | Largest peak-to-trough decline |
| Leverage | Use of borrowed funds to increase exposure |

Sources: [tests/risk/test_risk_cumulative.py:63-144](), [tests/risk/test_risk_period.py:73-187](), [tests/risk/test_risk_period.py:210-335]()

### Time Period Analysis

Risk metrics are calculated over multiple time periods to provide different perspectives:

- Monthly performance
- Quarterly performance (three-month periods)
- Semi-annual performance (six-month periods)
- Annual performance (year periods)

This multi-period approach allows traders to analyze strategy performance over different time horizons.

Sources: [tests/risk/test_risk_period.py:431-504]()

## Integration with Algorithm Execution

The trading components are integrated into the algorithm execution flow for both backtesting and live trading. Here's how they interact during the execution of a trading algorithm:

**Execution Flow with Trading Components**

```mermaid
sequenceDiagram
    participant Algorithm as "TradingAlgorithm"
    participant DataPortal as "DataPortal"
    participant Blotter as "Blotter"
    participant Slippage as "SlippageModel"
    participant Commission as "CommissionModel"
    participant Performance as "PerformanceTracker"
    
    Algorithm->>Algorithm: initialize(context)
    loop For each time step
        Algorithm->>DataPortal: get_market_data()
        DataPortal-->>Algorithm: return data
        Algorithm->>Algorithm: handle_data(context, data)
        Algorithm->>Blotter: order(asset, amount, style)
        Blotter->>Blotter: create order
        
        Algorithm->>Blotter: get_transactions(data)
        Blotter->>Slippage: simulate(data, asset, orders)
        Slippage-->>Blotter: return (order, transaction)
        Blotter->>Commission: calculate(order, transaction)
        Commission-->>Blotter: return commission
        Blotter-->>Algorithm: return transactions, positions, closed_orders
        
        Algorithm->>Performance: update_performance(dt, transactions, positions)
        Performance->>Performance: calculate metrics
    end
    Algorithm->>Algorithm: analyze(context, performance)
```

Sources: [tests/finance/test_blotter.py:241-261](), [tests/risk/test_risk_cumulative.py:50-61]()

### Backtesting vs. Live Trading

The trading components handle both backtesting and live trading scenarios, with some key differences:

| Component | Backtesting | Live Trading |
|-----------|-------------|--------------|
| Blotter | Simulates order execution | Sends orders to exchanges |
| Slippage Models | Simulate price impact | Applies pre-trade estimates |
| Commission Models | Calculate simulated costs | Calculate actual costs |
| Performance Tracker | Updates after each time step | Updates in real-time |

In backtesting mode, all execution is simulated using historical data. In live trading mode, the Blotter interfaces with exchanges (via CCXT) to execute real orders, while still using slippage and commission models to estimate costs before trading.

Sources: [tests/finance/test_blotter.py:377-410]()

This architecture enables Catalyst to provide a consistent interface between backtesting and live trading, allowing algorithms to move from simulation to production with minimal changes.

---

