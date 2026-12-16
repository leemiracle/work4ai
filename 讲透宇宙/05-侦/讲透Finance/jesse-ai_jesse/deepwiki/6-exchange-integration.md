<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 6 Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/enums/__init__.py](jesse/enums/__init__.py)
- [jesse/exceptions/__init__.py](jesse/exceptions/__init__.py)
- [jesse/info.py](jesse/info.py)
- [jesse/models/Exchange.py](jesse/models/Exchange.py)
- [jesse/models/FuturesExchange.py](jesse/models/FuturesExchange.py)
- [jesse/models/SpotExchange.py](jesse/models/SpotExchange.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/__init__.py](jesse/modes/import_candles_mode/drivers/Lighter/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py](jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py)
- [jesse/modes/import_candles_mode/drivers/__init__.py](jesse/modes/import_candles_mode/drivers/__init__.py)
- [jesse/modes/utils.py](jesse/modes/utils.py)
- [jesse/store/state_exchanges.py](jesse/store/state_exchanges.py)
- [jesse/store/state_positions.py](jesse/store/state_positions.py)
- [tests/test_exchange.py](tests/test_exchange.py)

</details>



Jesse provides an exchange abstraction layer that enables trading strategies to work across multiple cryptocurrency exchanges without modification. This abstraction handles the complexities of different exchange APIs, trading mechanisms (spot vs. futures), and data formats through a unified interface.

The exchange integration system consists of three main components:
1. **Exchange Models** — Abstract representations of exchanges that manage balance, margin, and order state.
2. **Exchange Drivers** — Exchange-specific implementations for data fetching and order execution.
3. **Exchange Configuration** — Static metadata defining capabilities, fees, and supported timeframes.

This page provides a high-level overview of the exchange abstraction layer. For detailed implementation information, see:
- [Exchange Configuration](#6.1) — Structure of `exchange_info`, supported exchanges, and fees.
- [Exchange Models and Margin Calculations](#6.2) — `FuturesExchange` and `SpotExchange` implementations.
- [Exchange Drivers](#6.3) — Driver pattern, `CandleExchange` interface, and specific exchange implementations.

## Exchange Abstraction Architecture

Jesse's exchange architecture separates exchange-specific logic from strategy logic, allowing strategies to be exchange-agnostic.

### Exchange Class Hierarchy

The exchange abstraction is built on an abstract base class with two concrete implementations:

```mermaid
classDiagram
    class Exchange {
        <<Abstract>>
        +name: str
        +starting_balance: float
        +fee_rate: float
        +type: str
        +assets: dict
        +starting_assets: dict
        +available_assets: dict
        +wallet_balance()*
        +available_margin()*
        +on_order_submission(order)*
        +on_order_execution(order)*
        +on_order_cancellation(order)*
    }
    
    class SpotExchange {
        +stop_orders_sum: dict
        +limit_orders_sum: dict
        +wallet_balance()
        +available_margin()
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    class FuturesExchange {
        +futures_leverage_mode: str
        +futures_leverage: int
        +_available_margin: float
        +_wallet_balance: float
        +wallet_balance()
        +available_margin()
        +charge_fee(amount)
        +add_realized_pnl(realized_pnl)
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    Exchange <|-- SpotExchange
    Exchange <|-- FuturesExchange
```

**Diagram: Exchange Model Class Hierarchy**

Sources: [jesse/models/Exchange.py:9-75](), [jesse/models/SpotExchange.py:10-147](), [jesse/models/FuturesExchange.py:13-185]()

The `Exchange` abstract base class at [jesse/models/Exchange.py:9-75]() defines the interface that all exchange implementations must provide. It declares abstract methods for:
- `wallet_balance()` — Returns the total account balance.
- `available_margin()` — Returns the available balance for new orders.
- `on_order_submission(order)` — Handles order submission state changes.
- `on_order_execution(order)` — Handles order execution state changes.
- `on_order_cancellation(order)` — Handles order cancellation state changes.

### Exchange Initialization Flow

Exchange instances are created during system startup based on the configuration:

```mermaid
flowchart TD
    Config["config['env']['exchanges']"]
    ExchangesState["ExchangesState.get_exchange(name)"]
    GetType["get_exchange_type(name)"]
    CheckType{"exchange_type?"}
    CreateSpot["SpotExchange(name, balance, fee)"]
    CreateFutures["FuturesExchange(name, balance, fee, mode, leverage)"]
    Store["store.exchanges.storage[name]"]
    
    Config --> ExchangesState
    ExchangesState --> GetType
    GetType --> CheckType
    CheckType -->|"'spot'"| CreateSpot
    CheckType -->|"'futures'"| CreateFutures
    CreateSpot --> Store
    CreateFutures --> Store
```

**Diagram: Exchange Instance Creation Process**

Sources: [jesse/store/state_exchanges.py:5-18](), [jesse/modes/utils.py:49-59]()

The `ExchangesState` class at [jesse/store/state_exchanges.py:5-18]() manages the lifecycle of exchange models. The `get_exchange_type()` helper at [jesse/modes/utils.py:49-59]() determines whether an exchange should use spot or futures logic based on `exchange_info` or user configuration.

## Spot vs. Futures Exchanges

Jesse supports both spot and futures exchanges, which have fundamentally different trading mechanics and balance management.

### Key Differences

| Aspect | Spot Exchange | Futures Exchange |
|--------|---------------|------------------|
| **Implementation** | `SpotExchange` | `FuturesExchange` |
| **Asset Ownership** | Direct ownership of assets | Contract-based (derivatives) |
| **Leverage** | No leverage (1x) | Configurable leverage (e.g., 10x, 20x) |
| **Balance Calculation** | Simple asset balance | Margin-based with PnL adjustments |
| **Order Validation** | Must own sufficient base/quote asset | Must have sufficient margin |
| **Settlement** | Immediate asset exchange | Mark-to-market settlement |
| **PnL Realization** | Realized on asset sale | Realized on position close |

Sources: [jesse/models/SpotExchange.py:10-147](), [jesse/models/FuturesExchange.py:13-185]()

For details on margin logic, see [Exchange Models and Margin Calculations](#6.2).

## Supported Exchanges and Configuration

Jesse supports a wide range of exchanges defined in `jesse/info.py`. Each entry in `exchange_info` specifies the capabilities of the exchange.

### Supported Exchanges (Selection)

| Exchange Name | Type | Backtesting | Live Trading | Fee |
|---------------|------|-------------|--------------|-----|
| `BINANCE_SPOT` | spot | True | True | 0.001 |
| `BINANCE_PERPETUAL_FUTURES` | futures | True | True | 0.0004 |
| `BYBIT_USDT_PERPETUAL` | futures | True | True | 0.00055 |
| `BYBIT_SPOT` | spot | True | True | 0.001 |
| `BITFINEX_SPOT` | spot | True | False | 0.002 |
| `HYPERLIQUID_PERPETUAL` | futures | True | True | 0.0001 |

Sources: [jesse/info.py:38-428](), [jesse/enums/__init__.py:66-96]()

### Exchange Timeframes

Each exchange has a list of supported timeframes. For example:
- **Binance**: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1D [jesse/info.py:16-17]()
- **Bybit**: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1D [jesse/info.py:14-15]()
- **Coinbase**: 1m, 5m, 15m, 1h, 6h, 1D [jesse/info.py:18-19]()

For details on configuration, see [Exchange Configuration](#6.1).

## Exchange Drivers System

Jesse uses a driver pattern to interface with external APIs. Drivers are primarily used for importing historical data and managing real-time candle updates.

```mermaid
graph TD
    A["Driver Registry"] -->|maps exchange to| B["Exchange-specific Drivers"]
    B -->|implements| C["CandleExchange Interface"]
    
    B --> D["Binance Drivers"]
    B --> E["Bybit Drivers"]
    B --> F["Lighter Drivers"]
    B --> G["Apex Drivers"]
    
    H["import_candles_mode"] -->|uses| A
    I["Live Session"] -->|uses| B
```

**Diagram: Exchange Driver Architecture**

Sources: [jesse/modes/import_candles_mode/drivers/__init__.py:24-47](), [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:10-21]()

Each driver (e.g., `LighterMain`) inherits from `CandleExchange` and implements:
- `get_available_symbols()`: Fetches list of tradable pairs [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:43-56]()
- `get_starting_time()`: Finds the oldest available candle [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:58-77]()
- `fetch()`: Retrieves a batch of candles [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:79-114]()

For details on drivers, see [Exchange Drivers](#6.3).

## Order Management and State

The Exchange models act as the source of truth for balances and order state during execution.

### Order Lifecycle Hooks

When an `Order` changes status, the corresponding exchange model is notified:
- `on_order_submission(order)`: Validates balance/margin before allowing the order. [jesse/models/FuturesExchange.py:106-129]()
- `on_order_execution(order)`: Adjusts assets and charges fees. [jesse/models/SpotExchange.py:75-106]()
- `on_order_cancellation(order)`: Reverses balance reservations. [jesse/models/FuturesExchange.py:149-166]()

### Error Handling

The system raises specific exceptions for exchange-related failures:
- `InsufficientMargin`: Raised by `FuturesExchange` when leverage-adjusted order size exceeds available capital. [jesse/exceptions/__init__.py:82-83]()
- `InsufficientBalance`: Raised by `SpotExchange` when the wallet lacks the required asset. [jesse/exceptions/__init__.py:86-87]()
- `ExchangeInMaintenance`: Raised during live trading if the API is unavailable. [jesse/exceptions/__init__.py:43-44]()

Sources: [jesse/exceptions/__init__.py:1-112]()

---

