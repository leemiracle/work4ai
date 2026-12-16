<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 2 Exchange Interfaces · fetched 2026-11-12 -->

# Exchange Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/okx/__init__.py](blankly/exchanges/interfaces/okx/__init__.py)
- [blankly/exchanges/interfaces/okx/okx.py](blankly/exchanges/interfaces/okx/okx.py)
- [blankly/exchanges/interfaces/okx/okx_api.py](blankly/exchanges/interfaces/okx/okx_api.py)
- [blankly/exchanges/interfaces/okx/okx_interface.py](blankly/exchanges/interfaces/okx/okx_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [setup.py](setup.py)
- [tests/exchanges/test_interface_homogeneity.py](tests/exchanges/test_interface_homogeneity.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Overview

Exchange Interfaces in Blankly Finance provide a uniform API layer for interacting with different cryptocurrency, stock, and forex exchanges. They serve as a critical abstraction layer that allows trading strategies to be written once and executed across multiple exchanges without modification. This page explains the architecture, design principles, and implementation details of the Exchange Interface system.

For information on specific strategies built on top of these interfaces, see [Strategy Development](#3).

## Purpose and Scope

The Exchange Interface system fulfills several key purposes:

1. **Abstraction**: Provides a consistent interface over different exchange APIs
2. **Normalization**: Transforms exchange-specific data formats into standardized formats
3. **Error Handling**: Gracefully handles exchange-specific errors and rate limits
4. **Type Safety**: Ensures consistent return types and data structures
5. **Extensibility**: Allows easy addition of new exchanges through the interface hierarchy

Sources: [blankly/exchanges/interfaces/exchange_interface.py:1-40](), [blankly/exchanges/interfaces/abc_exchange_interface.py:1-33]()

## Interface Architecture

The Exchange Interface system uses an inheritance hierarchy to provide consistent behavior across different exchanges while allowing for exchange-specific implementations.

### Class Hierarchy

```mermaid
classDiagram
    class ABCBaseExchangeInterface {
        <<abstract>>
        +get_exchange_type()
        +get_product_history()
        +history()
        +calculate_epochs()
        +cast_type()
    }
    
    class ABCExchangeInterface {
        <<abstract>>
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
        +take_profit_order()
        +stop_loss_order()
        +cancel_order()
        +get_open_orders()
        +get_order()
        +get_fees()
        +get_order_filter()
        +get_price()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        +account (property)
        +orders (property)
        +cash (property)
        +choose_order_specificity()
        +evaluate_multiples()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface
```

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:1-168](), [blankly/exchanges/interfaces/abc_exchange_interface.py:1-240](), [blankly/exchanges/interfaces/exchange_interface.py:1-268]()

### Abstract Base Interface

The `ABCBaseExchangeInterface` is the root abstract class that defines the most fundamental methods required by all exchange interfaces:

- `get_exchange_type()`: Returns a string identifier for the exchange (e.g., "coinbase_pro", "binance")
- `get_product_history()`: Retrieves historical price data for a specific product
- `history()`: A higher-level method that wraps `get_product_history` with additional functionality

This base interface is primarily concerned with retrieving and formatting market data, which is essential for both live trading and backtesting.

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:36-167]()

### Exchange Interface Abstract Class

The `ABCExchangeInterface` extends the base interface with methods for trading and account management:

- Account methods: `get_account()`, `get_fees()`
- Market data methods: `get_products()`, `get_price()`
- Order methods: `market_order()`, `limit_order()`, `cancel_order()`, etc.

This abstract class defines the contract that all concrete exchange implementations must fulfill, ensuring consistent behavior across different exchanges.

Sources: [blankly/exchanges/interfaces/abc_exchange_interface.py:31-240]()

### Concrete Exchange Interface

The `ExchangeInterface` provides common implementation details used across all exchange-specific interfaces:

- Authentication and API key management
- Error handling and response normalization
- Order validation and formatting
- Position tracking and management

Exchange-specific implementations (e.g., `AlpacaInterface`, `BinanceInterface`) inherit from this class and override methods as needed to handle exchange-specific behaviors.

Sources: [blankly/exchanges/interfaces/exchange_interface.py:27-268]()

## Data Flow

The following diagram illustrates how data flows through the Exchange Interface system when a user interacts with an exchange:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant ExchangeInterface
    participant ExchangeAPI
    
    User->>Strategy: strategy.market_order('BTC-USD', 'buy', 1)
    Strategy->>ExchangeInterface: interface.market_order('BTC-USD', 'buy', 1)
    ExchangeInterface->>ExchangeInterface: Format order parameters
    ExchangeInterface->>ExchangeInterface: Apply order protection
    ExchangeInterface->>ExchangeAPI: Submit order to exchange
    ExchangeAPI-->>ExchangeInterface: Raw exchange response
    ExchangeInterface->>ExchangeInterface: Normalize response format
    ExchangeInterface-->>Strategy: Return OrderObject
    Strategy-->>User: Return OrderObject
```

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:136-169](), [blankly/exchanges/interfaces/binance/binance_interface.py:274-342]()

## Interface Homogeneity

A core principle of the Exchange Interface system is "interface homogeneity" - ensuring that all exchanges provide the same API and return data in the same format, regardless of how their native APIs differ.

### Response Normalization

Each exchange-specific interface handles the task of converting exchange-specific responses into a standardized format. This typically involves:

1. Renaming fields to use consistent naming (e.g., converting "qty" to "size")
2. Converting data types to standard types (e.g., ensuring timestamps are in seconds since epoch)
3. Isolating exchange-specific details in an "exchange_specific" field
4. Ensuring all required fields are present, even if the exchange doesn't provide them

```mermaid
flowchart TD
    A["Exchange API Response"] --> B["Rename Fields"]
    B --> C["Convert Data Types"]
    C --> D["Add Missing Fields"]
    D --> E["Isolate Exchange-Specific Data"]
    E --> F["Standardized Response"]
```

Sources: [blankly/utils/utils.py:411-456](), [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:273-282]()

### Test Suite

The framework includes an extensive test suite (`test_interface_homogeneity.py`) that verifies consistent behavior across all exchange interfaces. This ensures that:

1. All exchanges return the same data structure for the same API call
2. Response fields have the same types and meanings across exchanges
3. Order operations (market, limit, etc.) behave consistently
4. Account information is formatted consistently

Sources: [tests/exchanges/test_interface_homogeneity.py:36-723]()

## Exchange Implementations

Blankly Finance supports a variety of exchanges across different asset classes:

| Exchange | Asset Type | Interface Class | Features |
|----------|------------|----------------|----------|
| Coinbase Pro | Cryptocurrency | CoinbaseProInterface | Market, limit, stop orders |
| Binance | Cryptocurrency | BinanceInterface | Market, limit, stop orders |
| Alpaca | Stocks | AlpacaInterface | Market, limit orders, fractional shares |
| Kucoin | Cryptocurrency | KucoinInterface | Market, limit, stop orders |
| OKX | Cryptocurrency | OkxInterface | Market, limit orders |
| Oanda | Forex | OandaInterface | Market, limit orders |
| FTX | Cryptocurrency | FTXInterface | Market, limit orders |

Each exchange implementation has specific features and limitations based on what the underlying exchange API supports.

Sources: [README.md:171-196]()

## Order Management

The Exchange Interface system provides a unified approach to order management across all supported exchanges.

### Order Types

The interface supports several common order types:

1. **Market Orders**: Immediately executed at current market price
2. **Limit Orders**: Executed when price reaches specified limit
3. **Stop Loss Orders**: Market sell when price falls below threshold
4. **Take Profit Orders**: Market sell when price rises above threshold

Each order type is represented by a corresponding order object that encapsulates the order details and provides methods for checking status and handling cancellations.

Sources: [blankly/exchanges/interfaces/abc_exchange_interface.py:89-144]()

### Order Objects

When an order is placed, the interface returns an order object (e.g., `MarketOrder`, `LimitOrder`) that provides methods for:

- Getting order status: `get_status()`
- Getting order details: `get_response()`, `get_id()`, `get_symbol()`, etc.
- Accessing exchange-specific details: `get_response()`

These order objects provide a consistent interface for interacting with orders, regardless of the underlying exchange.

```mermaid
flowchart TD
    A["Exchange Interface"] -->|"market_order()"| B["MarketOrder Object"]
    A -->|"limit_order()"| C["LimitOrder Object"]
    A -->|"stop_loss_order()"| D["StopLossOrder Object"]
    A -->|"take_profit_order()"| E["TakeProfitOrder Object"]
    
    B --> F["get_status()"]
    B --> G["get_id()"]
    B --> H["get_side()"]
    B --> I["get_size()"]
    B --> J["get_response()"]
    
    C --> K["...similar methods..."]
    D --> L["...similar methods..."]
    E --> M["...similar methods..."]
```

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:136-285](), [blankly/exchanges/interfaces/binance/binance_interface.py:274-456]()

## Account Management

The Exchange Interface provides a consistent way to access account information across exchanges.

### Account Properties

The `get_account()` method returns standardized account information, including:

- Available balance for each asset
- Amount on hold (in open orders) for each asset
- Total balance (available + hold) for each asset

The interface also provides convenience properties:

- `account`: Access account information as an attribute dictionary
- `cash`: Get available cash in the primary currency

Sources: [blankly/exchanges/interfaces/exchange_interface.py:176-188](), [blankly/exchanges/interfaces/binance/binance_interface.py:159-255]()

## Historical Data

The Exchange Interface provides methods for retrieving historical price data, which is essential for backtesting and strategy development.

### Data Retrieval

The `history()` method provides a flexible way to retrieve historical data with various parameters:

- `symbol`: The trading pair to retrieve data for
- `to`: Number of data points or time range (e.g., "1y" for 1 year)
- `resolution`: Time interval (e.g., "1d" for daily, "1h" for hourly)
- `start_date`, `end_date`: Specific date range to retrieve data for

Data is returned as a pandas DataFrame with columns for time, open, high, low, close, and volume.

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:46-97]()

## Using Exchange Interfaces

Exchange Interfaces are typically accessed through the higher-level `Exchange` objects:

```python
# Create exchange objects
coinbase = blankly.CoinbasePro()
alpaca = blankly.Alpaca()

# Access the interfaces
coinbase_interface = coinbase.get_interface()
alpaca_interface = alpaca.get_interface()

# Place orders using the interfaces
coinbase_interface.market_order('BTC-USD', 'buy', 0.1)
alpaca_interface.limit_order('AAPL', 'buy', 150.0, 10)
```

The interfaces provide a consistent API across exchanges, allowing strategies to be exchange-agnostic.

Sources: [README.md:52-67]()

## Integration with Other Components

The Exchange Interface system integrates with other components of the Blankly Finance framework:

```mermaid
flowchart TD
    A["User Trading Strategy"] --> B["Strategy Framework"]
    B --> C["Exchange Interface Layer"]
    C --> D["Live Exchanges"]
    C --> E["Paper Trading"]
    C --> F["Backtesting"]
    
    G["Historical Data"] --> C
    H["WebSocket Managers"] --> C
    
    C --> I["Order Objects"]
    I --> J["Order Status Tracking"]
    I --> K["Position Management"]
```

The Exchange Interface serves as the foundation for higher-level components such as the Strategy Framework, Paper Trading, and Backtesting, providing a consistent way to interact with exchanges across different modes of operation.

Sources: [blankly/exchanges/interfaces/exchange_interface.py:1-40]()

## Conclusion

The Exchange Interface system is a core component of the Blankly Finance framework, providing a uniform API for interacting with various exchanges. By abstracting away the differences between exchange APIs, it allows trading strategies to be written once and deployed across multiple exchanges, significantly simplifying the development of algorithmic trading systems.

Key features of the Exchange Interface system include:

- Consistent API across different exchanges
- Standardized response formats
- Support for various order types
- Historical data retrieval
- Account management
- Extensive testing for interface homogeneity

This abstraction enables the development of exchange-agnostic trading strategies and is a foundation for the higher-level components of the Blankly Finance framework.

---

