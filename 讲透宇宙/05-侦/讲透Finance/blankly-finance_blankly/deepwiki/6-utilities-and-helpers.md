<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 6 Utilities and Helpers · fetched 2026-11-12 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)

</details>



The Blankly Finance framework provides a comprehensive set of utilities and helper functions that support the core functionality of the trading platform. These utilities handle common tasks like configuration management, data processing, symbol standardization, and order management, enabling a consistent experience across different exchanges and reducing code duplication throughout the framework.

This page provides an overview of these utilities, their purpose, and how they're used within the Blankly ecosystem. For information about data management specifically, see [Data Management](#6.1), and for details about websocket management, see [Websocket Managers](#6.2).

## Core Utilities Architecture

The utilities in Blankly can be categorized into several functional areas that work together to support the framework's operations.

```mermaid
graph TD
    A["Settings Management"] --> B["Configuration Files"]
    B --> C["Default Settings"]
    B --> D["User Preferences"]
    
    E["Data Processing"] --> F["Symbol Conversion"]
    E --> G["Time Handling"]
    E --> H["Dictionary Processing"]
    
    I["Order Management"] --> J["Order Utilities"]
    I --> K["Price Processing"]
    
    L["User Feedback"] --> M["Progress Reporting"]
    L --> N["Email/Notifications"]
    
    O["Utility Decorators"] --> P["Order Protection"]
    O --> Q["Base Asset Enforcement"]
```

Sources: [blankly/utils/utils.py:1-869]()

## Settings Management System

The settings management system provides a way to load, validate, and cache configuration settings with default fallbacks. It's designed to make configuration straightforward while ensuring required settings are always available.

```mermaid
classDiagram
    class __BlanklySettings {
        -settings_cache: dict
        -default_path: str
        -default_settings: dict
        -not_found_err: str
        -allow_nonexistent: bool
        +load(override_path, override_allow_nonexistent): dict
        +write(json_information, override_path): void
        -__compare_dicts(default_settings, user_settings): dict
    }
    
    __BlanklySettings <|-- "general_settings"
    __BlanklySettings <|-- "backtest_settings"
    __BlanklySettings <|-- "notify_settings"
    __BlanklySettings <|-- "deployment_settings"
    
    class "UserCode" {
    }
    
    "UserCode" --> "general_settings" : load_user_preferences()
    "UserCode" --> "backtest_settings" : load_backtest_preferences()
    "UserCode" --> "notify_settings" : load_notify_preferences()
    "UserCode" --> "deployment_settings" : load_deployment_settings()
```

Sources: [blankly/utils/utils.py:141-246]()

The settings system consists of:

1. **`__BlanklySettings` Class**: A utility class that manages loading and caching settings files.
2. **Default Settings**: Predefined configuration dictionaries that serve as fallbacks if user settings are missing.
3. **Loading Functions**: Helper functions like `load_user_preferences()` that encapsulate the settings loading logic.

### Configuration Files

Blankly uses several configuration files:

| File | Purpose | Loading Function |
|------|---------|------------------|
| `settings.json` | General exchange settings | `load_user_preferences()` |
| `backtest.json` | Backtesting configuration | `load_backtest_preferences()` |
| `notify.json` | Email notification settings | `load_notify_preferences()` |
| `blankly.json` | Deployment configuration | `load_deployment_settings()` |

When a configuration file is loaded, missing settings are automatically populated with defaults, and warnings are issued to inform the user of any defaults being applied.

```python
# Example of loading settings
from blankly.utils.utils import load_user_preferences

# Load with default path
settings = load_user_preferences()

# Or with custom path
settings = load_user_preferences('path/to/custom/settings.json')
```

Sources: [blankly/utils/utils.py:232-246]()

## Symbol Handling

The framework provides utilities for standardizing and converting symbols between different exchange formats.

```mermaid
graph TD
    A["to_blankly_symbol()"] --> B["Standardized format (e.g., BTC-USD)"]
    C["to_exchange_symbol()"] --> D["Exchange-specific format (varies by exchange)"]
    E["get_base_asset()"] --> F["Extract base currency (e.g., BTC from BTC-USD)"]
    G["get_quote_asset()"] --> H["Extract quote currency (e.g., USD from BTC-USD)"]
```

Sources: [blankly/utils/utils.py:328-382]()

### Key Symbol Functions

- **`to_blankly_symbol(symbol, exchange, quote_guess=None)`**: Converts exchange-specific symbols to Blankly's standard format (e.g., `BTCUSDT` → `BTC-USDT`).
- **`to_exchange_symbol(blankly_symbol, exchange)`**: Converts Blankly symbols back to exchange-specific formats.
- **`get_base_asset(symbol)`**: Extracts the base asset from a symbol (e.g., `BTC` from `BTC-USD`).
- **`get_quote_asset(symbol)`**: Extracts the quote asset from a symbol (e.g., `USD` from `BTC-USD`).

```python
# Example usage
from blankly.utils.utils import to_blankly_symbol, get_base_asset

# Convert from Binance format to Blankly format
blankly_symbol = to_blankly_symbol('BTCUSDT', 'binance')  # Returns 'BTC-USDT'

# Extract the base asset
base = get_base_asset('BTC-USD')  # Returns 'BTC'
```

Sources: [blankly/utils/utils.py:328-382]()

## Dictionary Processing

Blankly includes several utilities for processing and transforming dictionaries, which are especially useful for handling exchange responses and ensuring a consistent interface.

```mermaid
graph TD
    A["rename_to()"] --> B["Renames dictionary keys"]
    C["isolate_specific()"] --> D["Extracts specific keys from dictionary"]
    E["compare_dictionaries()"] --> F["Checks for consistent structure"]
    G["AttributeDict"] --> H["Dot notation access to dictionary items"]
```

Sources: [blankly/utils/utils.py:384-550](), [blankly/utils/utils.py:669-687]()

### Key Dictionary Functions

- **`rename_to(keys_array, renaming_dictionary)`**: Renames keys in a dictionary according to a mapping.
- **`isolate_specific(needed, compare_dictionary)`**: Creates a new dictionary with only the specified keys.
- **`compare_dictionaries(dict1, dict2, force_exchange_specific=True)`**: Compares two dictionaries to check if they have the same structure.
- **`AttributeDict` class**: Extends the dictionary class to allow attribute-style access (e.g., `dict.key` instead of `dict['key']`).

These utilities are extensively used in exchange interfaces to normalize data between different exchanges.

Sources: [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:104](), [blankly/exchanges/interfaces/binance/binance_interface.py:156]()

## Time and Date Utilities

The framework provides functions for working with different time formats, which is crucial for historical data and scheduling.

```mermaid
graph TD
    A["epoch_from_iso8601()"] --> B["Converts ISO8601 string to epoch timestamp"]
    C["iso8601_from_epoch()"] --> D["Converts epoch timestamp to ISO8601 string"]
    E["convert_input_to_epoch()"] --> F["Flexible conversion of various formats to epoch"]
    G["convert_epochs()"] --> H["Normalizes epoch timestamps"]
    I["ceil_date()"] --> J["Rounds up a datetime to nearest interval"]
```

Sources: [blankly/utils/utils.py:262-278](), [blankly/utils/utils.py:460-468](), [blankly/utils/utils.py:664-667]()

### Key Time Functions

- **`epoch_from_iso8601(iso8601)`**: Converts an ISO8601 timestamp string to epoch time.
- **`iso8601_from_epoch(epoch)`**: Converts an epoch timestamp to ISO8601 format.
- **`convert_input_to_epoch(value)`**: Flexibly converts various time formats to epoch time.
- **`convert_epochs(epoch)`**: Normalizes epoch times that might include decimals.
- **`ceil_date(date, **kwargs)`**: Rounds up a datetime to the next interval.

These functions simplify working with the different time formats used across exchanges and within Blankly itself.

Sources: [blankly/utils/utils.py:262-278]()

## Order Management Utilities

Blankly provides utilities to simplify order creation and management across different exchanges.

```mermaid
graph TD
    A["build_order_info()"] --> B["Creates standardized order dictionary"]
    C["order_protection Decorator"] --> D["Prevents live orders in backtesting"]
    E["enforce_base_asset Decorator"] --> F["Ensures consistent handling of base assets"]
    G["trunc()"] --> H["Truncates values for precision requirements"]
```

Sources: [blankly/utils/utils.py:699-707](), [blankly/utils/utils.py:771-796](), [blankly/utils/utils.py:860-868]()

### Key Order Functions

- **`build_order_info(price, side, size, symbol, type_)`**: Creates a standardized order information dictionary.
- **`order_protection` decorator**: Prevents live orders from being executed in a backtesting environment.
- **`enforce_base_asset` decorator**: Ensures that functions like `get_account` always receive the base asset.
- **`trunc(number, decimals)`**: Truncates a number to a specified number of decimal places, which is useful for order sizing.

These utilities ensure consistent order handling across different exchange interfaces.

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:167-169](), [blankly/exchanges/interfaces/binance/binance_interface.py:331-332]()

## Data Processing and Analysis

Blankly includes utilities for processing and analyzing price data, which are essential for backtesting and strategy development.

```mermaid
graph TD
    A["split_df()"] --> B["Splits dataframe into groups"]
    C["get_ohlcv()"] --> D["Extracts OHLCV data from candles"]
    E["aggregate_candles()"] --> F["Aggregates 1m data to larger timeframes"]
    G["get_ohlcv_from_list()"] --> H["Creates OHLCV data from tick data"]
    I["trim_df_time_column()"] --> J["Filters dataframe by time range"]
```

Sources: [blankly/utils/utils.py:579-608](), [blankly/utils/utils.py:634-661](), [blankly/utils/utils.py:828-832]()

### Key Data Processing Functions

- **`split_df(df, n)`**: Splits a dataframe into groups of n rows.
- **`get_ohlcv(candles, n, from_zero)`**: Creates resampled OHLCV data from candles.
- **`aggregate_candles(history, aggregation_size)`**: Aggregates candle data to larger timeframes.
- **`get_ohlcv_from_list(tick_list, last_price)`**: Creates OHLCV data from a list of price ticks.
- **`trim_df_time_column(df, epoch_start, epoch_stop)`**: Filters a dataframe by time range.

These functions help with processing price data for analysis and backtesting.

Sources: [blankly/utils/utils.py:579-608]()

## User Feedback and Reporting

The framework includes utilities for providing feedback to users during execution.

```mermaid
graph TD
    A["update_progress()"] --> B["Displays console progress bar"]
    C["info_print()"] --> D["Prints information messages"]
    E["pretty_print_json()"] --> F["Formats JSON for display"]
    G["Email Class"] --> H["Simplifies sending email notifications"]
```

Sources: [blankly/utils/utils.py:553-576](), [blankly/utils/utils.py:710-716](), [blankly/utils/utils.py:252-259](), [blankly/utils/utils.py:719-747]()

### Key Feedback Functions

- **`update_progress(progress)`**: Displays a console progress bar.
- **`info_print(message)`**: Prints information messages to stderr.
- **`pretty_print_json(json_object, actually_print=True)`**: Formats and optionally prints JSON.
- **`Email` class**: Simplifies sending email notifications.

These utilities improve the user experience by providing feedback during long-running operations and enabling notifications.

Sources: [blankly/utils/utils.py:553-576](), [blankly/utils/utils.py:719-747]()

## Integration with Exchange Interfaces

The utilities are extensively used by exchange interfaces to ensure consistent behavior across different exchanges.

```mermaid
flowchart TD
    A["Utils and Helpers"] --> B["Standardization"]
    A --> C["Error Handling"]
    A --> D["Data Processing"]
    
    B --> E["Symbol Format"]
    B --> F["Response Format"]
    B --> G["Order Format"]
    
    C --> H["API Exceptions"]
    C --> I["Order Protection"]
    
    D --> J["Historical Data"]
    D --> K["Account Info"]
    
    E -.-> L["Exchange Interfaces"]
    F -.-> L
    G -.-> L
    H -.-> L
    I -.-> L
    J -.-> L
    K -.-> L
    
    L --> M["Coinbase Pro"]
    L --> N["Binance"]
    L --> O["Alpaca"]
    L --> P["Kucoin"]
    L --> Q["Other Exchanges"]
```

Sources: [blankly/exchanges/interfaces/exchange_interface.py:22](), [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:32](), [blankly/exchanges/interfaces/binance/binance_interface.py:24](), [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:24](), [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:24]()

### Example of Utility Usage in Exchange Interfaces

Exchange interfaces use utilities like `isolate_specific` to normalize responses, `to_blankly_symbol` to standardize symbols, and decorators like `order_protection` to add safety features.

```python
# Example from AlpacaInterface.market_order
@utils.order_protection
def market_order(self, symbol, side, size) -> MarketOrder:
    needed = self.needed['market_order']
    order = utils.build_order_info(0, side, size, symbol, 'market')
    
    response = self.calls.submit_order(symbol, side=side, type='market', time_in_force='day', qty=size)
    
    response = self._fix_response(needed, response)
    return MarketOrder(order, response, self)
```

These utilities ensure that despite differences in the underlying exchange APIs, Blankly provides a consistent interface to the user.

Sources: [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:214-224]()

## Conclusion

The utilities and helpers in Blankly Finance provide a foundation for the framework's functionality, enabling:

1. Consistent configuration through settings management
2. Standardized symbol handling across exchanges
3. Normalized dictionary processing for exchange responses
4. Consistent time and date handling
5. Safe order management with protections
6. Price data processing for analysis
7. User feedback and reporting

These utilities work behind the scenes to create a seamless trading experience across different exchanges, simplifying both live trading and backtesting workflows.

---

