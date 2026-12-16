<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 4 Backtesting System · fetched 2026-11-12 -->

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py](blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py](blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)
- [examples/settings.json](examples/settings.json)

</details>



The Backtesting System in Blankly Finance provides a comprehensive framework for simulating trading strategies using historical market data. It allows developers to test and evaluate their trading algorithms across different market conditions without risking real capital. The system accurately models order execution, account balances, fee structures, and market behavior to deliver realistic simulation results.

For information about analyzing backtest results specifically, see [Analyzing Backtest Results](#4.4).

## Core Architecture

The backtesting system consists of several interconnected components that work together to create a realistic trading simulation environment.

```mermaid
graph TD
    A["Strategy"] --> B["BackTestController"]
    B --> C["PaperTradeInterface"]
    C --> D["LocalAccount"]
    B --> E["Historical Price Data"]
    B --> F["Event Processing"]
    B --> G["BacktestResult"]
    G --> H["Performance Metrics"]
    
    subgraph "Core Backtesting"
        B
        C
        G
    end
    
    subgraph "Data Management"
        E
        F
    end
    
    subgraph "Account Simulation"
        D
    end
    
    subgraph "Analysis"
        H
    end
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-152](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-37](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-23](), [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-25]()

### Key Components

#### BackTestController

The `BackTestController` class is the central orchestrator of the backtesting process, responsible for:
- Managing historical price data
- Simulating the passage of time
- Triggering strategy execution at appropriate time steps
- Tracking account value and calculating performance metrics
- Processing events in chronological order

```mermaid
classDiagram
    class ABCBacktestController {
        <<abstract>>
    }
    
    class BackTestController {
        +prices: dict
        +events: list
        +traded_account_values: list
        +time: float
        +interface: PaperTradeInterface
        +sync_prices()
        +add_prices()
        +add_custom_prices()
        +add_custom_events()
        +advance_time_and_price_index()
        +sleep()
        +value_account()
        +run()
    }
    
    ABCBacktestController <|-- BackTestController
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-229]()

#### PaperTradeInterface

The `PaperTradeInterface` class simulates a trading interface by:
- Maintaining virtual account balances through a `LocalAccount` instance
- Processing market and limit orders without executing real trades
- Simulating order execution based on historical prices
- Tracking order history for later analysis and reporting

```mermaid
classDiagram
    class ABCExchangeInterface {
        <<abstract>>
        +market_order()
        +limit_order()
        +cancel_order()
        +get_price()
        +get_account()
    }
    
    class ExchangeInterface {
        +get_exchange_type()
        +get_products()
    }
    
    class BacktestingWrapper {
        +time()
        +receive_time()
        +receive_price()
        +backtesting: bool
    }
    
    class PaperTradeInterface {
        +paper_trade_orders: list
        +canceled_orders: list
        +executed_orders: list
        +local_account: LocalAccount
        +traded_assets: list
        +evaluate_limits()
        +override_local_account()
    }
    
    ABCExchangeInterface <|-- ExchangeInterface
    ExchangeInterface <|-- PaperTradeInterface
    BacktestingWrapper <|-- PaperTradeInterface
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-178]()

#### LocalAccount

The `LocalAccount` class manages the simulated trading account:
- Tracks available and held balances for each asset
- Validates trades based on available funds
- Updates account state after trades are executed
- Supports margin trading and shorting where configured

Sources: [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-227]()

#### BacktestResult

The `BacktestResult` class provides a container for comprehensive backtest results:
- Account history and returns data
- Performance metrics
- Trade details
- Methods for analyzing and visualizing results

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199]()

## Backtesting Process Flow

The complete backtesting process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController as BTC
    participant PaperTradeInterface as PTI
    participant LocalAccount
    
    User->>Strategy: strategy.backtest(to="1y")
    Strategy->>BTC: run()
    
    BTC->>BTC: Load backtest preferences
    BTC->>BTC: sync_prices()
    BTC->>BTC: parse_events()
    
    BTC->>PTI: Set initial account values
    PTI->>LocalAccount: Initialize account
    
    Note over BTC: Set initial time to user_start
    
    loop For each time step until user_stop
        BTC->>BTC: advance_time_and_price_index()
        BTC->>PTI: receive_time(current_time)
        BTC->>PTI: receive_price(symbol, price)
        
        BTC->>Strategy: Execute price events
        Strategy->>PTI: Place orders (if strategy logic triggers)
        
        alt If limit orders exist
            PTI->>PTI: evaluate_limits()
        end
        
        BTC->>BTC: value_account()
        BTC->>BTC: sleep(time_increment)
    end
    
    BTC->>BTC: Calculate performance metrics
    BTC->>Strategy: Return BacktestResult
    Strategy->>User: Return BacktestResult
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-792](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:208-326]()

### Initialization

When starting a backtest, the system:

1. Loads backtest preferences from configuration file
2. Initializes the `BackTestController` with the strategy model
3. Sets up the `PaperTradeInterface` with initial account values
4. Synchronizes historical price data for all requested symbols
5. Parses any custom events to be triggered during the backtest

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-846]()

### Historical Data Management

The backtesting system handles historical data through several sophisticated mechanisms:

1. **Caching**: Downloaded historical data is cached to disk for future use
2. **Split Detection**: The system intelligently detects which data ranges need to be downloaded versus which can be loaded from cache
3. **Custom Data Integration**: Support for custom price readers, event readers, and tick readers
4. **Data Synchronization**: All data is synchronized to ensure consistency during the simulation

```mermaid
graph TD
    A["add_prices()"] --> B["__add_prices()"]
    B --> C["__check_user_time_bounds()"]
    
    D["run()"] --> E["sync_prices()"]
    E --> F["parse_identifiers()"]
    F --> G["sort_identifiers()"]
    
    E --> H["split()"]
    H --> I["Check if data needs to be downloaded"]
    I -->|"Yes"| J["Download from exchange"]
    I -->|"No"| K["Read from cache"]
    
    J --> L["Merge and sort data"]
    K --> L
    
    M["add_custom_prices()"] --> N["Add PriceReader data"]
    O["add_custom_events()"] --> P["Add EventReader data"]
    Q["add_tick_events()"] --> R["Add TickReader data"]
    
    N --> L
    P --> S["parse_events()"]
    R --> S
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:276-491](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-579]()

### Order Execution Simulation

The system realistically simulates order execution through the `PaperTradeInterface`:

1. **Market Orders**: Executed immediately at the current simulated price
2. **Limit Orders**: Added to a queue and executed when price conditions are met
3. **Stop Loss Orders**: Similar to limit orders but with different execution conditions
4. **Order Management**: Tracking of pending, executed, and canceled orders

The system also simulates:
- Transaction fees based on exchange fee structures
- Order size and price constraints from exchange rules
- Account balance updates after order execution

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:208-468](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:485-625]()

## Performance Metrics

The backtesting system calculates a comprehensive set of financial performance metrics using functions in `blankly/exchanges/interfaces/paper_trade/metrics.py` and `blankly/metrics/portfolio.py`.

| Metric | Description | Function |
|--------|-------------|----------|
| CAGR | Compound Annual Growth Rate | `metrics.cagr()` |
| Cumulative Returns | Total percentage return | `metrics.cum_returns()` |
| Sortino Ratio | Risk-adjusted return focusing on downside risk | `metrics.sortino()` |
| Sharpe Ratio | Risk-adjusted return using standard deviation | `metrics.sharpe()` |
| Calmar Ratio | Return relative to maximum drawdown | `metrics.calmar()` |
| Volatility | Standard deviation of returns | `metrics.volatility()` |
| Maximum Drawdown | Largest peak-to-trough decline | `metrics.max_drawdown()` |
| Beta | Correlation with benchmark | `metrics.beta()` |
| Value at Risk (VaR) | Potential loss at given confidence level | `metrics.var()` |
| Conditional VaR (CVaR) | Expected loss beyond VaR | `metrics.cvar()` |

Sources: [blankly/exchanges/interfaces/paper_trade/metrics.py:23-104](), [blankly/metrics/portfolio.py:27-102]()

## Configuration

The backtesting system is configured through several settings in the backtest preferences file:

```json
{
  "settings": {
    "use_price": "close",
    "quote_account_value_in": "USD",
    "benchmark_symbol": "SPY",
    "show_tickers_with_zero_delta": true,
    "show_progress_during_backtest": true,
    "cache_location": "./price_caches",
    "continuous_caching": true,
    "simulate_margin": true,
    "global_shorting": false
  }
}
```

Key settings:
- `use_price`: Which price point to use (open, high, low, close)
- `quote_account_value_in`: The currency used for account valuation
- `benchmark_symbol`: Symbol to use as performance benchmark
- `cache_location`: Where to store cached price data
- `simulate_margin`: Whether to simulate margin trading
- `global_shorting`: Whether to enable shorting across all assets

Sources: [examples/settings.json:1-49](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-846]()

## Usage Examples

### Basic Backtest

```python
from blankly import Alpaca, Strategy

def price_event(price, symbol, state):
    # Simple strategy logic
    if price > state.variables["previous_price"]:
        state.interface.market_order(symbol, "buy", 1)
    else:
        state.interface.market_order(symbol, "sell", 1)
    state.variables["previous_price"] = price

def init(symbol, state):
    state.variables["previous_price"] = 0

# Create exchange and strategy
exchange = Alpaca()
strategy = Strategy(exchange)
strategy.add_price_event(price_event, "SPY", resolution="1d", init=init)

# Run backtest
results = strategy.backtest(to="1y", initial_values={"USD": 10000})
print(results)
```

### Risk On/Risk Off Strategy Example

Below is an example of a more complex strategy that switches between leveraged ETFs and treasury bonds based on market conditions:

```python
def compare_price_event(prices, symbols, state):
    # Calculate 60-day returns for risk assessment
    state.variables['cum_return_BND_60'] = cum_returns(state.variables['BND_history'][-60],
                                                      state.variables['BND_history'][-1])
    state.variables['cum_return_BIL_60'] = cum_returns(state.variables['BIL_history'][-60],
                                                      state.variables['BIL_history'][-1])

    # If bonds outperform T-bills -> risk-on mode
    if state.variables['cum_return_BND_60'] > state.variables['cum_return_BIL_60']:
        # Sell treasury bonds, buy leveraged S&P 500
        curr_value_IEF = trunc(state.interface.account['IEF'].available, 2)
        if curr_value_IEF > 0:
            state.interface.market_order(symbol='IEF', side='sell', size=curr_value_IEF)
            
        # Buy leveraged ETF with available cash
        price = state.variables['UPRO_history'][-1]
        size = trunc(state.interface.cash / price, 2)
        if size > 0:
            state.interface.market_order(symbol='UPRO', side='buy', size=size)
    else:
        # Risk-off mode: sell leveraged ETF, buy treasury bonds
        curr_value_UPRO = trunc(state.interface.account['UPRO'].available, 2)
        if curr_value_UPRO > 0:
            state.interface.market_order(symbol='UPRO', side='sell', size=curr_value_UPRO)
            
        # Buy treasury bonds with available cash
        price = state.variables['IEF_history'][-1]
        size = trunc(state.interface.cash / price, 2)
        if size > 0:
            state.interface.market_order(symbol='IEF', side='buy', size=size)
```

Sources: [examples/leveragedSPY.py:7-50]()

### Analyzing Results

```python
# Get account history
history = results.get_account_history()

# Get performance metrics
metrics = results.get_metrics()
print(f"Sharpe Ratio: {metrics['sharpe']['value']}")
print(f"Max Drawdown: {metrics['max_drawdown']['value']}%")

# Resample account value to different intervals
daily_values = results.resample_account("Account Value (USD)", "1d")

# Plot returns using Python visualization libraries
import matplotlib.pyplot as plt
plt.plot(history['time'], history['Account Value (USD)'])
plt.title('Backtest Performance')
plt.xlabel('Time')
plt.ylabel('Account Value ($)')
plt.show()
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:41-68](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:141-176]()

## Advanced Features

### Custom Data Integration

The backtesting system provides APIs for integrating custom data sources:

```python
from blankly.data.data_reader import PriceReader, EventReader

# Add custom price data
price_reader = PriceReader()
price_reader.add_prices("BTC-USD", my_dataframe)
controller.add_custom_prices(price_reader)

# Add custom events
event_reader = EventReader()
event_reader.add_events("news", news_dataframe)
controller.add_custom_events(event_reader)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:535-542]()

### Time Simulation Control

The backtesting system provides fine-grained control over time simulation:

1. **Resolution Control**: Set the granularity of time steps through the `resolution` parameter
2. **Time Range Control**: Define the backtest period using `to`, `start_date`, and `stop_date` parameters
3. **Event Timing**: Custom events can be scheduled at specific times during the backtest

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-542](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:762-776]()

### Multiple Asset Simulation

The system can simultaneously simulate trading across multiple assets:

1. **Multi-Symbol Backtesting**: Test strategies that trade across multiple symbols
2. **Arbitrage Strategies**: Test strategies that exploit price differences between assets
3. **Portfolio Rebalancing**: Test portfolio allocation and rebalancing strategies

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:600-691]()

## Integration with Blankly Framework

The backtesting system integrates seamlessly with the broader Blankly framework:

```mermaid
graph TD
    A["Strategy Class"] --> B["Backtesting System"]
    A --> C["Live Trading"]
    
    B --> D["BackTestController"]
    D --> E["PaperTradeInterface"]
    
    C --> F["Exchange Interface"]
    C --> G["Websocket Managers"]
    
    E -. "Implements same API" .-> F
    
    B --> H["BacktestResult"]
    H --> I["Metrics"]
    H --> J["Visualization"]
    
    K["Model Deployment"] -. "Uses same Strategy" .-> A
```

Key integration points:
- The `Strategy` class provides a unified interface for both backtesting and live trading
- The `PaperTradeInterface` implements the same API as live exchange interfaces, allowing strategies to function identically in both environments
- Models developed and backtested can be deployed directly to live trading without code changes
- The backtesting system shares data handling components with the rest of the framework

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-57](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-764]()

## Conclusion

The Blankly Finance backtesting system provides a robust and flexible framework for simulating trading strategies with high fidelity. By accurately modeling market conditions, order execution, and account management, it enables traders and developers to thoroughly test their strategies before deploying them to live markets. The system's integration with the broader Blankly framework ensures a seamless transition from strategy development to live deployment.

---

