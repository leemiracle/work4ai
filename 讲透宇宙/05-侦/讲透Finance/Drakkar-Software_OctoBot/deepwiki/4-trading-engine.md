<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 4 Trading Engine · fetched 2026-11-12 -->

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/commons/full_requirements.txt](packages/commons/full_requirements.txt)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py](packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py)
- [packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py](packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py)
- [packages/trading/octobot_trading/exchanges/traders/trader.py](packages/trading/octobot_trading/exchanges/traders/trader.py)
- [packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py](packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py)
- [packages/trading/octobot_trading/modes/abstract_trading_mode.py](packages/trading/octobot_trading/modes/abstract_trading_mode.py)
- [packages/trading/octobot_trading/personal_data/__init__.py](packages/trading/octobot_trading/personal_data/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/__init__.py](packages/trading/octobot_trading/personal_data/orders/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/order_util.py](packages/trading/octobot_trading/personal_data/orders/order_util.py)
- [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py](packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py)
- [packages/trading/octobot_trading/signals/signal_creation.py](packages/trading/octobot_trading/signals/signal_creation.py)
- [packages/trading/tests/exchanges/traders/test_trader.py](packages/trading/tests/exchanges/traders/test_trader.py)
- [packages/trading/tests/modes/test_abstract_trading_mode.py](packages/trading/tests/modes/test_abstract_trading_mode.py)
- [packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py](packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py)
- [packages/trading/tests/personal_data/orders/test_order_util.py](packages/trading/tests/personal_data/orders/test_order_util.py)

</details>



The Trading Engine is the core subsystem of OctoBot responsible for transforming market analysis (signals) into execution (orders) while managing the bot's financial state (portfolio, positions, and trades). It acts as the bridge between the **Evaluator System**, which suggests market directions, and the **Exchange Integration**, which interacts with real or simulated trading venues.

### Trading Logic Flow

The conversion of signals to orders follows a structured pipeline managed by the `Trader` and the active `Trading Mode`. The `ExchangeManager` coordinates the lifecycle of these components for each configured exchange.

Title: Signal to Order Execution Flow
```mermaid
graph TD
    subgraph "Evaluator Space [octobot_evaluators]"
        S["Evaluator Signal"] --> EM["EvaluatorMatrix"]
    end

    subgraph "Trading Engine Space [octobot_trading]"
        EM --> TM["AbstractTradingMode"]
        TM --> T["Trader"]
        T --> OM["OrdersManager"]
        T --> PM["PortfolioManager"]
        T --> PSM["PositionsManager"]
    end

    subgraph "Exchange Space [octobot_trading.exchanges]"
        OM --> EX["RestExchange / ExchangeSimulator"]
        EX --> OR["Exchange Order / Position"]
    end

    PM -.->|"Check Funds"| T
    OR -.->|"Fill/Cancel Update"| OM
    OM -.->|"Update Balance"| PM
    OR -.->|"Position Change"| PSM
```
Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46]()

---

### Core Components

The Trading Engine is composed of several specialized managers that handle the lifecycle of trading entities. These are initialized to maintain the bot's personal state across different markets.

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Trader** | `Trader` | Central orchestrator for an exchange account; handles order creation and risk [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](). |
| **Orders Manager** | `OrdersManager` | Tracks open, pending, and closed orders; manages order groups and compliance [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](). |
| **Portfolio Manager** | `PortfolioManager` | Manages balances, asset valuation, and profitability reference [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](). |
| **Trades Manager** | `TradesManager` | Maintains trade history and calculates realized PnL [packages/trading/octobot_trading/personal_data/__init__.py:228-230](). |
| **Positions Manager**| `PositionsManager` | Tracks margin/future positions, leverage, and liquidation prices [packages/trading/octobot_trading/personal_data/positions/positions_manager.py:213-213](). |
| **Trading Mode** | `AbstractTradingMode` | Strategy logic for entry/exit execution (e.g., DCA, Grid, AI) [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60](). |

Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60]()

---

### Order & Portfolio Interaction

The engine ensures that every order is compliant with exchange constraints and that the portfolio accurately reflects locked vs. available funds.

*   **Order Creation**: The `Trader` uses `OrderFactory` to generate order instances from raw exchange data or specific types [packages/trading/octobot_trading/personal_data/orders/order_factory.py:185-186]().
*   **Compliance**: `order_util.get_min_max_amounts` extracts exchange limits (min/max quantity, cost, price) from market data to validate orders before submission [packages/trading/octobot_trading/personal_data/orders/order_util.py:60-94]().
*   **Order Validation**: `order_util.check_cost` verifies if the total order price meets the exchange's minimum cost requirements [packages/trading/octobot_trading/personal_data/orders/order_util.py:97-118]().
*   **Precision Handling**: The `decimal_order_adapter` provides utilities like `decimal_adapt_quantity` and `decimal_adapt_price` to ensure orders match exchange-specific step sizes and decimal limits [packages/trading/octobot_trading/personal_data/orders/__init__.py:166-167]().
*   **Asset Conversion**: The engine provides utilities to convert between assets while respecting market status and liquidity via the `ValueConverter` [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:161-161]().

Title: Internal Entity Relationships
```mermaid
classDiagram
    class Trader {
        +risk: Decimal
        +is_enabled: bool
        +initialize_impl()
    }
    class PortfolioManager {
        +portfolio: Portfolio
        +portfolio_value_holder: PortfolioValueHolder
        +handle_balance_update_from_order()
    }
    class OrdersManager {
        +orders: OrderedDict
        +order_groups: dict
        +handle_order_update()
    }
    class OrderFactory {
        +create_order_from_raw()
        +create_order_instance()
    }
    class AbstractTradingMode {
        +exchange_manager: ExchangeManager
        +producers: list
        +consumers: list
    }
    
    Trader --> PortfolioManager : manages
    Trader --> OrdersManager : manages
    OrdersManager ..> OrderFactory : uses
    AbstractTradingMode --> Trader : triggers via ExchangeManager
```
Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:73-81]()

---

### Detailed Subsystems

For in-depth technical documentation on specific components of the Trading Engine, refer to the following child pages:

#### [Trader, Orders & Portfolio](#4.1)
Covers the internal mechanics of the `Trader` class, the state machine for `Order` objects (Open, Filled, Canceled), and how the `Portfolio` handles different asset types. It details the **OrdersManager** logic for tracking exchange IDs and the logic for splitting orders to meet exchange limits via `get_valid_split_orders` [packages/trading/octobot_trading/personal_data/orders/order_util.py:121-140]().
*   **Key Entities**: `Trader`, `Order`, `OrdersManager`, `PortfolioManager`, `TradesManager`, `PositionsManager`.

#### [Trading Modes](#4.2)
Explains the architecture of `AbstractTradingMode` and how signals from evaluators are processed by specific strategies. This section documents built-in modes like **Grid**, **DCA**, and the **AI Trading Mode**. It highlights how trading modes coordinate producers and consumers to handle market signals [packages/trading/octobot_trading/modes/abstract_trading_mode.py:107-111]().
*   **Key Entities**: `AbstractTradingMode`, `AbstractModeCreator`, `AbstractModeDecider`, `AbstractTradingModeConsumer`.

---
Sources: [packages/trading/octobot_trading/personal_data/orders/order_util.py:60-94](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:94-98]()

---

