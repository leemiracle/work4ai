<!-- source: DeepWiki mcp.deepwiki.com · repo FinMind/FinMind · page 6 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/backtest.md](example/backtest.md)

</details>



This document provides an overview of practical examples demonstrating common FinMind usage patterns. Examples are organized into two main categories: backtesting workflows and data analysis workflows. Each example demonstrates specific features using real code patterns from the FinMind ecosystem.

For step-by-step backtest tutorials with detailed explanations, see [Backtesting Walkthrough](#6.1). For data analysis and visualization examples, see [Data Analysis Examples](#6.2). For setting up a development environment to run these examples, see [Development Setup](#5.1).

## Example Organization

The example documentation is located in the `example/` directory and consists of tutorial markdown files demonstrating different FinMind capabilities. The examples cover the full workflow from data retrieval through strategy implementation to result interpretation.

```mermaid
graph TD
    subgraph "Example Documentation Structure"
        README["example/README.md<br/>Index of Tutorials"]
        BT["example/backtest.md<br/>Backtest Examples<br/>策略回測範例"]
        RT["example/real_time_data_subscription.md<br/>Real-time Subscription"]
    end
    
    subgraph "Core Components Demonstrated"
        DL["DataLoader<br/>Data Retrieval"]
        BTE["strategies.BackTest<br/>Simulation Engine"]
        STRAT["Strategy Classes<br/>KdCrossOver, custom"]
        SUB["DataSubscriber<br/>WebSocket Streaming"]
    end
    
    subgraph "Example Workflows"
        WF1["Pre-built Strategy<br/>Backtest"]
        WF2["Custom Strategy<br/>Backtest"]
        WF3["Real-time Data<br/>Streaming"]
    end
    
    README -->|links to| BT
    README -->|links to| RT
    
    BT -->|demonstrates| WF1
    BT -->|demonstrates| WF2
    RT -->|demonstrates| WF3
    
    WF1 -->|uses| DL
    WF1 -->|uses| BTE
    WF1 -->|uses| STRAT
    
    WF2 -->|uses| DL
    WF2 -->|uses| BTE
    WF2 -->|uses| STRAT
    
    WF3 -->|uses| SUB
```

**Diagram: Example Documentation Structure and Component Relationships**

The examples demonstrate three primary workflows: using pre-built strategies for backtesting, creating custom strategies, and subscribing to real-time data streams. Each workflow exercises different parts of the FinMind system.

Sources: [example/README.md:1-4](), [example/backtest.md:1-20]()

## Example Categories

### Backtesting Examples

The backtesting examples demonstrate how to simulate trading strategies against historical data using the `strategies.BackTest` engine. These examples cover both pre-built strategies and custom strategy implementations.

| Example Type | Description | Key Components | File Reference |
|-------------|-------------|----------------|----------------|
| Pre-built Strategy | Use existing strategies like `KdCrossOver`, `Bias`, `MacdCrossOver` | `strategies.BackTest`, `DataLoader` | [example/backtest.md:24-57]() |
| Custom Strategy | Implement custom logic by inheriting `Strategy` base class | `Strategy.create_trade_sign()`, signal generation | [example/backtest.md:59-112]() |

**Pre-built Strategy Pattern:**
```python
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(strategies.KdCrossOver)
bt.simulate()
```

**Custom Strategy Pattern:**
```python
from FinMind.strategies.base import Strategy

class customer_strategy(Strategy):
    buy_freq_day = 30
    
    def create_trade_sign(self, stock_price: pd.DataFrame) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price
```

Sources: [example/backtest.md:26-112]()

### Real-time Data Examples

The real-time examples demonstrate WebSocket subscription patterns for streaming tick data, bid/ask spreads, and order book updates. These examples use the `DataSubscriber` class for asynchronous data reception.

| Data Type | Stream Endpoint | Callback Pattern |
|-----------|----------------|------------------|
| Stock Tick | `stock_tick` | Process individual trades |
| Stock Bid/Ask | `stock_bid_ask` | Track best bid/offer |
| Futures Tick | `futures_tick` | Futures trade flow |
| Options Tick | `options_tick` | Options activity |

Sources: [example/README.md:4]()

## Common Usage Patterns

### Data Loading Pattern

All examples follow a consistent data loading pattern using the `DataLoader` class:

```mermaid
graph LR
    subgraph "Data Loading Workflow"
        INIT["DataLoader()<br/>Initialize"]
        TOKEN["Optional:<br/>api_token parameter"]
        METHOD["Call dataset method<br/>taiwan_stock_daily()"]
        DF["Returns:<br/>pandas.DataFrame"]
    end
    
    INIT --> TOKEN
    TOKEN --> METHOD
    METHOD --> DF
```

**Diagram: Standard Data Loading Pattern**

The `DataLoader` is instantiated once and reused across multiple data retrieval calls. An optional API token increases rate limits from 300 to 600 requests per hour.

Sources: [example/backtest.md:28-30](), [example/backtest.md:84]()

### Signal Generation Pattern

All backtesting examples implement the signal generation pattern where strategies output integer signals that control trading actions:

```mermaid
graph TD
    subgraph "Signal Flow in Backtest"
        PRICE["stock_price DataFrame<br/>OHLCV data"]
        STRATEGY["Strategy.create_trade_sign()<br/>Custom Logic"]
        SIGNAL["signal column<br/>-1, 0, or 1"]
        ACTION["Trader.action<br/>Trade Execution"]
    end
    
    subgraph "Signal Meanings"
        NEG["-1: Sell 1 unit<br/>Execute at open price"]
        ZERO["0: Hold<br/>No action"]
        POS["1: Buy 1 unit<br/>Execute at open price"]
    end
    
    PRICE --> STRATEGY
    STRATEGY --> SIGNAL
    SIGNAL --> ACTION
    
    SIGNAL -.->|"value = -1"| NEG
    SIGNAL -.->|"value = 0"| ZERO
    SIGNAL -.->|"value = 1"| POS
```

**Diagram: Signal Generation and Execution Flow**

The signal value (-1, 0, 1) determines the next day's action. Execution occurs at the opening price of the following trading day. This one-day lag reflects realistic trading conditions where signals are calculated after market close.

Sources: [example/backtest.md:7-11](), [example/backtest.md:61](), [example/backtest.md:77-81]()

### Backtest Results Pattern

All backtests generate four standardized output structures:

```mermaid
graph TB
    subgraph "BackTest Instance"
        BT["bt = strategies.BackTest()"]
        SIM["bt.simulate()"]
    end
    
    subgraph "Output Properties"
        TD["bt.trade_detail<br/>Transaction-level log"]
        CMD["bt.compare_market_detail<br/>Strategy vs TAIEX returns"]
        FS["bt.final_stats<br/>Performance metrics"]
        CMS["bt.compare_market_stats<br/>Annualized comparison"]
    end
    
    subgraph "Metrics in final_stats"
        FPP["FinalProfitPer<br/>Total Return %"]
        ARP["AnnualReturnPer<br/>Annualized Return %"]
        ML["MaxLoss<br/>Maximum Drawdown $"]
        MLP["MaxLossPer<br/>Max Drawdown %"]
    end
    
    BT --> SIM
    SIM --> TD
    SIM --> CMD
    SIM --> FS
    SIM --> CMS
    
    FS --> FPP
    FS --> ARP
    FS --> ML
    FS --> MLP
```

**Diagram: Standard Backtest Output Structure**

Each output serves a specific analysis purpose:
- `trade_detail`: Daily portfolio state including positions and P&L
- `compare_market_detail`: Cumulative returns comparison over time
- `final_stats`: Aggregate performance metrics (Sharpe ratio, drawdowns)
- `compare_market_stats`: Strategy vs benchmark annualized returns

Sources: [example/backtest.md:13-18](), [example/backtest.md:46-56](), [example/backtest.md:101-111]()

## Typical Example Structure

All FinMind examples follow a consistent five-step structure:

| Step | Action | Code Pattern |
|------|--------|--------------|
| 1. Import | Load required modules | `from FinMind import strategies`<br/>`from FinMind.data import DataLoader` |
| 2. Initialize | Create data loader | `data_loader = DataLoader()` |
| 3. Configure | Set up backtest parameters | `bt = strategies.BackTest(stock_id="0056", ...)` |
| 4. Execute | Add strategy and run simulation | `bt.add_strategy(strategies.KdCrossOver)`<br/>`bt.simulate()` |
| 5. Analyze | Extract results | `trade_detail = bt.trade_detail`<br/>`final_stats = bt.final_stats` |

This pattern appears consistently across both pre-built and custom strategy examples, making it easy to adapt examples for different use cases.

Sources: [example/backtest.md:26-44](), [example/backtest.md:66-99]()

## Custom Strategy Requirements

When creating custom strategies, the implementation must satisfy specific interface requirements:

```mermaid
graph TD
    subgraph "Strategy Base Class Contract"
        BASE["Strategy (base class)<br/>FinMind/strategies/base.py"]
        METHOD["create_trade_sign()<br/>Abstract method"]
    end
    
    subgraph "Custom Implementation"
        CUSTOM["class customer_strategy(Strategy)"]
        IMPL["def create_trade_sign(self, stock_price)"]
        SIGNAL["Add 'signal' column to DataFrame"]
    end
    
    subgraph "Signal Requirements"
        INT["Integer values only"]
        RANGE["-1, 0, or 1"]
        ALIGN["Index-aligned with stock_price"]
    end
    
    BASE --> METHOD
    METHOD -.->|"must implement"| IMPL
    CUSTOM --> IMPL
    IMPL --> SIGNAL
    
    SIGNAL --> INT
    SIGNAL --> RANGE
    SIGNAL --> ALIGN
```

**Diagram: Custom Strategy Interface Requirements**

The custom strategy must:
1. Inherit from `Strategy` base class ([FinMind/strategies/base.py]())
2. Implement `create_trade_sign(stock_price: pd.DataFrame) -> pd.DataFrame` method
3. Add a `signal` column to the input DataFrame containing integer values (-1, 0, 1)
4. Return the modified DataFrame with the signal column properly aligned to the index

Sources: [example/backtest.md:59-82]()

## Example Parameter Reference

The following table shows common parameter configurations used across examples:

| Parameter | Type | Example Value | Purpose |
|-----------|------|---------------|---------|
| `stock_id` | str | `"0056"` | Target security identifier |
| `start_date` | str | `"2018-01-01"` | Backtest start date (YYYY-MM-DD) |
| `end_date` | str | `"2019-01-01"` | Backtest end date (YYYY-MM-DD) |
| `trader_fund` | float | `500000.0` | Initial capital in TWD |
| `fee` | float | `0.001425` | Transaction fee rate (0.1425%) |
| `tax` | float | `0.003` | Securities transaction tax (default 0.3%) |
| `data_loader` | DataLoader | `DataLoader()` | Data source instance |

The `fee` parameter of 0.001425 represents Taiwan's standard brokerage commission of 0.1425%. The default `tax` of 0.003 (0.3%) applies to stock sales in Taiwan markets.

Sources: [example/backtest.md:31-38](), [example/backtest.md:85-92]()

## Quick Reference Guide

Use this guide to identify which example to reference for your specific use case:

```mermaid
graph TD
    START["What do you want to do?"]
    
    Q1["Backtest or<br/>Real-time data?"]
    Q2["Pre-built or<br/>Custom strategy?"]
    Q3["What data type?"]
    
    BT_PRE["Use Pre-built Strategy Example<br/>example/backtest.md:24-57"]
    BT_CUS["Use Custom Strategy Example<br/>example/backtest.md:59-112"]
    RT_STOCK["Stock Subscription Example<br/>example/real_time_data_subscription.md"]
    RT_DERIV["Derivatives Subscription Example<br/>example/real_time_data_subscription.md"]
    
    START --> Q1
    Q1 -->|"Backtest"| Q2
    Q1 -->|"Real-time"| Q3
    
    Q2 -->|"Pre-built"| BT_PRE
    Q2 -->|"Custom"| BT_CUS
    
    Q3 -->|"Stock tick/bid_ask"| RT_STOCK
    Q3 -->|"Futures/Options"| RT_DERIV
```

**Diagram: Example Selection Decision Tree**

For comprehensive step-by-step walkthroughs with result interpretation, see [Backtesting Walkthrough](#6.1). For data retrieval, merging, and visualization workflows, see [Data Analysis Examples](#6.2).

Sources: [example/README.md:1-4](), [example/backtest.md:1-4]()

---

