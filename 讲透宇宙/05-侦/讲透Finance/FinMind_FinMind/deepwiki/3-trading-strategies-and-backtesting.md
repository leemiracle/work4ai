<!-- source: DeepWiki mcp.deepwiki.com · repo FinMind/FinMind · page 3 Trading Strategies and Backtesting · fetched 2026-11-12 -->

# Trading Strategies and Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [example/backtest.md](example/backtest.md)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



## Overview

The FinMind backtesting system simulates trading strategies against historical stock price data and evaluates performance using standardized metrics. The system consists of three primary classes: `BackTest` (orchestrates simulation), `Trader` (maintains portfolio state), and `Strategy` (generates trading signals). This page documents the backtesting architecture, pre-built strategy implementations, and the process for creating custom strategies. Related information: data retrieval is covered in [Data Access Layer](#2), and result visualization in [Visualization Tools](#4).

Sources: [FinMind/strategies/base.py:196-791](), [example/backtest.md:1-20]()

## System Architecture

The backtesting system comprises three classes that implement a separation between portfolio management, signal generation, and simulation orchestration.

```mermaid
classDiagram
    class Trader {
        +stock_id: str
        +trader_fund: float
        +hold_volume: float
        +hold_cost: float
        +fee: float
        +tax: float
        +board_lot: int
        +UnrealizedProfit: float
        +RealizedProfit: float
        +EverytimeProfit: float
        +buy(trade_price, trade_lots)
        +sell(trade_price, trade_lots)
        +no_action(trade_price)
        +trade(signal, trade_price)
        -__compute_realtime_status()
        -__confirm_trade_lots()
    }

    class Strategy {
        <<abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +load_strategy_data()*
        +create_trade_sign(stock_price)* DataFrame
        +buy(trade_price, trade_lots)
        +sell(trade_price, trade_lots)
        +no_action(trade_price)
    }

    class BackTest {
        +stock_id: str
        +start_date: str
        +end_date: str
        +trader_fund: float
        +fee: float
        +tax: float
        +trader: Trader
        +strategy: Strategy
        +stock_price: DataFrame
        +buy_rule_list: List
        +sell_rule_list: List
        +add_strategy(strategy)
        +add_indicators(indicators_info_list)
        +add_buy_rule(buy_rule_list)
        +add_sell_rule(sell_rule_list)
        +simulate()
        +plot()
        +final_stats: Series
        +trade_detail: DataFrame
        +compare_market_stats: Series
        -_create_trade_sign()
        -__init_base_data()
        -__compute_final_stats()
        -__compute_compare_market()
    }

    class DataLoader {
        +get_data(dataset, data_id, start_date, end_date)
    }

    BackTest *-- Trader : "creates & manages"
    BackTest --> Strategy : "instantiates"
    BackTest --> DataLoader : "loads data from"
    Strategy --> Trader : "delegates trades to"
    Strategy --> DataLoader : "loads additional data"
```

**Diagram: Class Structure of Backtesting System**

### Trader Class

The `Trader` class maintains portfolio state and executes trade operations. Key responsibilities:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `trader_fund` | float | Available cash balance |
| `hold_volume` | float | Number of shares currently held |
| `hold_cost` | float | Average cost per share |
| `UnrealizedProfit` | float | Mark-to-market profit on open positions |
| `RealizedProfit` | float | Profit from closed positions |
| `EverytimeProfit` | float | Sum of realized and unrealized profit |
| `fee` | float | Trading commission rate (e.g., 0.001425) |
| `tax` | float | Trading tax rate (varies by asset type) |
| `board_lot` | int | Trading unit size (default 1000 shares) |

The `Trader` implements three trading actions:
- `buy(trade_price, trade_lots)`: Deducts funds, increases `hold_volume`, updates `hold_cost` [FinMind/strategies/base.py:59-75]()
- `sell(trade_price, trade_lots)`: Adds funds, decreases `hold_volume`, realizes profit [FinMind/strategies/base.py:78-96]()
- `no_action(trade_price)`: Updates mark-to-market values without trading [FinMind/strategies/base.py:98-100]()

The `trade(signal, trade_price)` method routes to the appropriate action based on signal polarity [FinMind/strategies/base.py:102-108]().

### Strategy Class

The `Strategy` base class defines the interface for signal generation. Subclasses must implement:
- `create_trade_sign(stock_price)`: Returns DataFrame with `signal` column containing {-1, 0, 1} values [FinMind/strategies/base.py:159-194]()

Optional methods:
- `load_strategy_data()`: Load supplementary datasets needed for strategy logic [FinMind/strategies/base.py:175-176]()

### BackTest Class

The `BackTest` class orchestrates the simulation workflow:

1. **Initialization**: Creates `Trader` instance, loads price and dividend data via `DataLoader` [FinMind/strategies/base.py:197-238]()
2. **Configuration**: Accepts strategy class or indicator/rule-based configuration [FinMind/strategies/base.py:240-241](), [FinMind/strategies/base.py:280-386]()
3. **Simulation**: Iterates through trading days, executing signals at each step [FinMind/strategies/base.py:520-574]()
4. **Metrics Calculation**: Computes performance statistics and market comparison [FinMind/strategies/base.py:613-693]()

Output properties:
- `trade_detail`: DataFrame with per-day portfolio state [FinMind/strategies/base.py:706-713]()
- `final_stats`: Series with aggregate metrics [FinMind/strategies/base.py:699-703]()
- `compare_market_detail`: DataFrame comparing cumulative returns [FinMind/strategies/base.py:716-723]()
- `compare_market_stats`: Series comparing annual returns [FinMind/strategies/base.py:726-730]()

Sources: [FinMind/strategies/base.py:36-157](), [FinMind/strategies/base.py:159-194](), [FinMind/strategies/base.py:196-791]()

## Simulation Execution Flow

The `simulate()` method executes the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant BackTest
    participant Strategy
    participant Trader
    participant DataLoader

    User->>BackTest: BackTest(stock_id, start_date, end_date, trader_fund, fee)
    BackTest->>DataLoader: get_data(Dataset.TaiwanStockPrice)
    DataLoader-->>BackTest: stock_price DataFrame
    BackTest->>DataLoader: get_data(Dataset.TaiwanStockDividend)
    DataLoader-->>BackTest: dividend data
    BackTest->>BackTest: merge dividend data into stock_price
    
    User->>BackTest: add_strategy(StrategyClass) or add_indicators()
    User->>BackTest: simulate()
    
    alt Custom Strategy Provided
        BackTest->>Strategy: StrategyClass(trader, stock_id, start_date, end_date, data_loader)
        Strategy->>Strategy: load_strategy_data()
        BackTest->>Strategy: create_trade_sign(stock_price, additional_dataset_obj)
        Strategy-->>BackTest: stock_price with 'signal' column
    else Rule-Based Strategy
        BackTest->>BackTest: _create_trade_sign() using buy_rule_list & sell_rule_list
        BackTest->>BackTest: add 'signal' column to stock_price
    end
    
    loop For each day i in stock_price
        BackTest->>BackTest: signal = stock_price[i-1]['signal']
        BackTest->>BackTest: __compute_div_income(cash_div, stock_div)
        BackTest->>Trader: trade(signal, stock_price[i]['open'])
        alt signal > 0
            Trader->>Trader: buy(trade_price, trade_lots)
        else signal < 0
            Trader->>Trader: sell(trade_price, trade_lots)
        else signal == 0
            Trader->>Trader: no_action(trade_price)
        end
        Trader->>Trader: __compute_realtime_status()
        Trader-->>BackTest: Updated trader state
        BackTest->>BackTest: Append to _trade_detail_dict_list
    end
    
    BackTest->>BackTest: __compute_final_stats()
    BackTest->>BackTest: __compute_compare_market()
    BackTest-->>User: Simulation complete
    User->>BackTest: final_stats, trade_detail, compare_market_stats
```

**Diagram: simulate() Method Execution Sequence**

Key implementation details:

1. **Signal Lag**: Signals generated on day `i-1` are executed at day `i`'s open price [FinMind/strategies/base.py:545-551](). This prevents look-ahead bias.

2. **Dividend Processing**: Cash and stock dividends are distributed before trade execution on ex-dividend dates [FinMind/strategies/base.py:552-555](). Stock dividend fractional shares are converted to cash [FinMind/strategies/base.py:577-611]().

3. **Order Validation**: `Trader.__confirm_trade_lots()` checks fund availability for buys and share availability for sells [FinMind/strategies/base.py:132-156]().

4. **Cost Accounting**: Each trade incurs a fee (minimum 20 NTD or fee% of trade value) and sell-side tax [FinMind/strategies/base.py:66-67](), [FinMind/strategies/base.py:85-86]().

Sources: [FinMind/strategies/base.py:520-574](), [FinMind/strategies/base.py:545-565](), [FinMind/strategies/base.py:577-611]()

## Basic Backtesting Usage

### Initialization Parameters

The `BackTest` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stock_id` | str | "" | Stock or ETF identifier (e.g., "0056", "2330") |
| `start_date` | str | "" | Backtest start date in "YYYY-MM-DD" format |
| `end_date` | str | "" | Backtest end date in "YYYY-MM-DD" format |
| `trader_fund` | float | 0 | Initial capital in the base currency |
| `fee` | float | 0.001425 | Trading commission rate (Taiwan default: 0.1425%) |
| `strategy` | Strategy | None | Strategy class (not instance) to use |
| `data_loader` | DataLoader | None | DataLoader instance (creates new if None) |
| `token` | str | "" | FinMind API token for DataLoader |

The constructor automatically determines the appropriate `tax` rate by querying the asset's underlying type [FinMind/strategies/base.py:214-215]().

### Example: Pre-built Strategy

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

# Access results
trade_detail = bt.trade_detail
final_stats = bt.final_stats
compare_market_stats = bt.compare_market_stats
```

The `add_strategy()` method accepts a class reference (not an instance). The `BackTest` instantiates the strategy during `simulate()` [FinMind/strategies/base.py:240-241]().

Sources: [FinMind/strategies/base.py:197-238](), [example/backtest.md:26-57]()

## Performance Metrics

### final_stats Output

The `final_stats` property returns a pandas Series with the following fields:

| Metric | Calculation | Description |
|--------|-------------|-------------|
| `MeanProfit` | `mean(EverytimeProfit)` | Average daily profit [FinMind/strategies/base.py:614-616]() |
| `MaxLoss` | `min(EverytimeProfit)` | Maximum drawdown in absolute value [FinMind/strategies/base.py:617-619]() |
| `FinalProfit` | `EverytimeProfit[-1]` | Terminal portfolio profit [FinMind/strategies/base.py:620-622]() |
| `MeanProfitPer` | `(MeanProfit / trader_fund) * 100` | Mean profit as percentage [FinMind/strategies/base.py:623-625]() |
| `FinalProfitPer` | `(FinalProfit / trader_fund) * 100` | Final return percentage [FinMind/strategies/base.py:626-628]() |
| `MaxLossPer` | `(MaxLoss / trader_fund) * 100` | Maximum loss percentage [FinMind/strategies/base.py:629-631]() |
| `AnnualReturnPer` | `period_return2annual_return(FinalProfitPer/100, years) * 100` | Annualized return [FinMind/strategies/base.py:632-639]() |
| `AnnualSharpRatio` | `calculate_sharp_ratio(mean_return, std_return)` | Sharpe ratio (annualized) [FinMind/strategies/base.py:640-648]() |

### trade_detail Output

The `trade_detail` property returns a DataFrame with per-day portfolio state:

| Column | Description |
|--------|-------------|
| `date` | Trading date |
| `stock_id` | Asset identifier |
| `trader_fund` | Available cash |
| `hold_volume` | Shares held |
| `hold_cost` | Average cost per share |
| `trade_price` | Open price on this date |
| `signal` | Signal that triggered today's trade |
| `UnrealizedProfit` | Mark-to-market P&L on open position |
| `RealizedProfit` | Cumulative profit from closed trades |
| `EverytimeProfit` | Total profit (realized + unrealized) |
| `EverytimeTotalProfit` | `trader_fund + EverytimeProfit` |
| `CashEarningsDistribution` | Cash dividend received |
| `StockEarningsDistribution` | Stock dividend received |

### compare_market_stats Output

Compares strategy performance against TAIEX (Taiwan Stock Exchange Index):

| Metric | Description |
|--------|-------------|
| `AnnualTaiexReturnPer` | TAIEX annualized return over backtest period [FinMind/strategies/base.py:687-693]() |
| `AnnualReturnPer` | Strategy annualized return (same as `final_stats.AnnualReturnPer`) |

The comparison uses log returns and cumulative daily return calculation [FinMind/strategies/base.py:653-685]().

Sources: [FinMind/strategies/base.py:613-648](), [FinMind/strategies/base.py:706-713](), [FinMind/strategies/base.py:653-693]()


## Pre-built Strategy Implementations

FinMind provides 10+ pre-built strategy classes in the `FinMind.strategies` module:

| Strategy Class | Signal Logic | Parameters | Test Reference |
|----------------|--------------|------------|----------------|
| `ContinueHolding` | Holds position continuously | None | [tests/strategies/test_strategies.py:35-94]() |
| `Bias` | Buy: BIAS < -7<br>Sell: BIAS > 8 | `ma_days=24` | [tests/strategies/test_strategies.py:391-441]() |
| `NaiveKd` | Buy: K < 20<br>Sell: K > 80 | `k_days=9` | [tests/strategies/test_strategies.py:444-479]() |
| `KdCrossOver` | Buy: K crosses above D<br>Sell: K crosses below D | `k_days=9` | [tests/strategies/test_strategies.py:614-648]() |
| `MacdCrossOver` | Buy: MACD crosses above signal<br>Sell: MACD crosses below signal | `fast=12, slow=26, signal=9` | [tests/strategies/test_strategies.py:1079-1113]() |
| `MaCrossOver` | Buy: Short MA crosses above Long MA<br>Sell: Short MA crosses below Long MA | `short_term=10, long_term=30` | [tests/strategies/test_strategies.py:1152-1171]() |
| `InstitutionalInvestorsFollower` | Buy: Institutional net selling<br>Sell: Institutional net buying | None | [tests/strategies/test_strategies.py:747-781]() |
| `ShortSaleMarginPurchaseRatio` | Buy: Ratio < 0.3 & inst. sell<br>Sell: Ratio > 0.3 & inst. buy | None | [tests/strategies/test_strategies.py:935-969]() |
| `MaxMinPeriodBias` | Buy: Price at period low<br>Sell: Price at period high | `period_days=120` | [tests/strategies/test_strategies.py:1240-1259]() |

Usage pattern for all pre-built strategies:
```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(strategies.KdCrossOver)  # Pass class, not instance
bt.simulate()
```

Sources: [tests/strategies/test_strategies.py:35-1326]()

## Custom Strategy Development

### Strategy Base Class Interface

Custom strategies must inherit from `Strategy` and implement the `create_trade_sign()` method:

```mermaid
classDiagram
    class Strategy {
        <<abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +__init__(trader, stock_id, start_date, end_date, data_loader)
        +load_strategy_data()*
        +create_trade_sign(stock_price, additional_dataset_obj)* DataFrame
    }
    
    class CustomStrategy {
        +create_trade_sign(stock_price, additional_dataset_obj) DataFrame
        +load_strategy_data()
    }
    
    Strategy <|-- CustomStrategy : "inherits"
```

**Diagram: Custom Strategy Inheritance Pattern**

### Implementation Requirements

The `create_trade_sign()` method must:

1. Accept `stock_price` DataFrame as input [FinMind/strategies/base.py:530-532]()
2. Add a `signal` column with values in {-1, 0, 1}
3. Return the modified DataFrame

Signal semantics:
- `signal = 1`: Buy one lot (1000 shares) at next day's open
- `signal = 0`: No action
- `signal = -1`: Sell one lot at next day's open

### Example: Dollar-Cost Averaging Strategy

```python
import pandas as pd
from FinMind.strategies.base import Strategy

class DollarCostAveraging(Strategy):
    """Buy one lot every N days."""
    
    buy_freq_day = 30
    
    def load_strategy_data(self):
        # Optional: Load supplementary data
        pass
    
    def create_trade_sign(
        self, 
        stock_price: pd.DataFrame, 
        additional_dataset_obj=None
    ) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price
```

Usage:
```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=DataLoader(),
)
bt.add_strategy(DollarCostAveraging)
bt.simulate()
```

### Accessing Additional Data

The `additional_dataset_obj` parameter provides access to the `BackTest` instance, allowing strategies to access attributes like:
- `additional_dataset_obj.stock_price`: Base price data
- Any datasets loaded via `_additional_dataset()` [FinMind/strategies/base.py:462-472]()

Sources: [FinMind/strategies/base.py:159-194](), [example/backtest.md:65-111]()

## Rule-Based Strategy Configuration

The `BackTest` class supports creating strategies without custom code by combining technical indicators with threshold rules.

```mermaid
graph TD
    BackTest["BackTest Object"]
    add_indicators["add_indicators(indicators_info_list)"]
    add_buy_rule["add_buy_rule(buy_rule_list)"]
    add_sell_rule["add_sell_rule(sell_rule_list)"]
    _create_trade_sign["_create_trade_sign()"]
    _create_buy_sign["_create_buy_sign()"]
    _create_sell_sign["_create_sell_sign()"]
    stock_price["stock_price DataFrame with 'signal' column"]
    
    BackTest --> add_indicators
    add_indicators --> add_buy_rule
    add_buy_rule --> add_sell_rule
    add_sell_rule --> simulate["simulate()"]
    
    simulate --> _create_trade_sign
    _create_trade_sign --> _create_buy_sign
    _create_trade_sign --> _create_sell_sign
    _create_buy_sign --> merge["Combine buy_sign + sell_sign"]
    _create_sell_sign --> merge
    merge --> stock_price
```

**Diagram: Rule-Based Strategy Construction Flow**

### Configuration Methods

| Method | Parameters | Purpose |
|--------|------------|---------|
| `add_indicators()` | `indicators_info_list: List[IndicatorsInfo]` | Compute technical indicators on `stock_price` [FinMind/strategies/base.py:280-318]() |
| `add_buy_rule()` | `buy_rule_list: List[AddBuySellRule]` | Define conditions for buy signals [FinMind/strategies/base.py:330-357]() |
| `add_sell_rule()` | `sell_rule_list: List[AddBuySellRule]` | Define conditions for sell signals [FinMind/strategies/base.py:359-386]() |

### Rule Evaluation Logic

Buy and sell rules are combined with AND logic:
- `buy_signal_0 AND buy_signal_1 AND ... → buy_sign = 1` [FinMind/strategies/base.py:421-424]()
- `sell_signal_0 AND sell_signal_1 AND ... → sell_sign = -1` [FinMind/strategies/base.py:443-446]()
- Final signal: `signal = buy_sign + sell_sign` [FinMind/strategies/base.py:455-459]()

### Example: BIAS Threshold Strategy

```python
from FinMind import strategies
from FinMind.schema.indicators import AddBuySellRule, Indicators, IndicatorsInfo
from FinMind.schema.rule import Rule

backtest = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    token="your_token",
)

# Step 1: Calculate BIAS indicator with 24-day MA
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

# Step 2: Buy when BIAS < -7
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,  # or "<"
            threshold=-7,
        )
    ]
)

# Step 3: Sell when BIAS > 8
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,  # or ">"
            threshold=8,
        )
    ]
)

backtest.simulate()
```

### Example: Multi-Condition Strategy

Combining institutional investor data with margin trading ratio:

```python
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.InstitutionalInvestorsOverBuy),
        IndicatorsInfo(name=Indicators.ShortSaleMarginPurchaseRatio),
    ]
)

# Buy when: (1) Institutions are net selling AND (2) Margin ratio < 0.3
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.InstitutionalInvestorsOverBuy,
            more_or_less_than="<",
            threshold=0,
        ),
        AddBuySellRule(
            indicators=Indicators.ShortSaleMarginPurchaseRatio,
            more_or_less_than="<",
            threshold=0.3,
        ),
    ]
)

# Sell when: (1) Institutions are net buying AND (2) Margin ratio > 0.3
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.InstitutionalInvestorsOverBuy,
            more_or_less_than=">",
            threshold=0,
        ),
        AddBuySellRule(
            indicators=Indicators.ShortSaleMarginPurchaseRatio,
            more_or_less_than=">",
            threshold=0.3,
        ),
    ]
)
```

Both conditions must be true for the signal to trigger [FinMind/strategies/base.py:421-424]().

Sources: [FinMind/strategies/base.py:280-386](), [FinMind/strategies/base.py:405-460](), [tests/strategies/test_strategies.py:323-389](), [tests/strategies/test_strategies.py:1008-1076]()

## Result Visualization

The `BackTest.plot()` method generates a matplotlib figure with two subplots:

**Top Panel**: Profit and position tracking
- `UnrealizedProfit` line (left y-axis)
- `RealizedProfit` line (left y-axis)
- `EverytimeProfit` line (left y-axis)
- `hold_volume` bar chart (right y-axis, semi-transparent)

**Bottom Panel**: Price tracking
- `trade_price` (open price) line
- `hold_cost` (average cost) line

Method signature:
```python
bt.plot(
    title: str = "Backtest Result",
    x_label: str = "Time",
    y_label: str = "Profit",
    grid: bool = True,
)
```

Implementation uses `matplotlib.pyplot` and `matplotlib.gridspec` [FinMind/strategies/base.py:732-791](). The method requires matplotlib to be installed separately.

Sources: [FinMind/strategies/base.py:732-791]()

## Trade Signals and Execution

When backtesting, the system follows this signal convention:

| Signal Value | Action |
|--------------|--------|
| 1 | Buy one lot at tomorrow's open price |
| -1 | Sell one lot at tomorrow's open price |
| 0 | No action |

The `Trader` class executes trades based on these signals, taking into account:
- Available funds
- Current positions
- Trading costs (fees and taxes)
- Position sizing

Sources: [FinMind/strategies/base.py:36-157](), [example/backtest.md:7-12]()

## Performance Considerations

When running backtests, consider the following:

1. **Look-ahead bias**: Ensure your strategy doesn't use future data that wouldn't have been available at the time of trading.
2. **Overfitting**: Be cautious about optimizing strategies too specifically to historical data.
3. **Transaction costs**: The backtesting system accounts for fees and taxes, which significantly impact real-world performance.
4. **Dividend adjustments**: The system handles stock and cash dividends appropriately.

Sources: [FinMind/strategies/base.py:577-611]()

---

