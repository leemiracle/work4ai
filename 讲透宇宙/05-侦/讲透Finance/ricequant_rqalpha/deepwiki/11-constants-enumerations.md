<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 11 Constants & Enumerations · fetched 2026-11-12 -->

# Constants & Enumerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)

</details>



## Overview

This page documents the constants and enumerations defined in [rqalpha/const.py]() that serve as standardized identifiers throughout RQAlpha. All enumerations inherit from `CustomEnum`, which extends Python's `Enum` with bidirectional lookup and string compatibility.

These constants are used for:
- Order and position state representation (`ORDER_STATUS`, `POSITION_EFFECT`)
- Instrument and account classification (`INSTRUMENT_TYPE`, `DEFAULT_ACCOUNT_TYPE`)
- Execution flow control (`EXECUTION_PHASE`, `RUN_TYPE`)
- Argument validation in trading APIs (see [rqalpha/utils/arg_checker.py]())

For trading API usage, see page 5. For account types, see page 7.

## CustomEnum Implementation

RQAlpha implements `CustomEnum` in [rqalpha/const.py:37-41]() to extend Python's standard `Enum` with bidirectional lookup and string compatibility.

```mermaid
classDiagram
    class EnumMeta {
        <<Python builtin>>
    }
    class Enum {
        <<Python builtin>>
    }
    class str {
        <<Python builtin>>
    }
    class CustomEnumMeta {
        +__new__(metacls, cls, bases, classdict)
        +__contains__(cls, member)
        +__getitem__(self, item)
        +_member_reverse_map: dict
    }
    class CustomEnum {
        +__repr__()
    }
    class ORDER_STATUS {
        +PENDING_NEW
        +ACTIVE
        +FILLED
        +REJECTED
        +PENDING_CANCEL
        +CANCELLED
    }
    
    EnumMeta <|-- CustomEnumMeta
    Enum <|-- CustomEnum
    str <|-- CustomEnum
    CustomEnumMeta -- CustomEnum : metaclass
    CustomEnum <|-- ORDER_STATUS : example
```

**CustomEnum Class Hierarchy and Example Usage**

Sources: [rqalpha/const.py:18-41](), [rqalpha/const.py:106-112]()

### CustomEnumMeta Metaclass

Defined in [rqalpha/const.py:21-34](). Creates `_member_reverse_map` dictionary for value-to-member lookups:

```python
# __new__ method builds reverse map
enum_class._member_reverse_map = {v.value: v for v in enum_class.__members__.values()}
```

Key behaviors:
- `__contains__`: Checks both `__members__` (name lookup) and `_member_reverse_map` (value lookup)
- `__getitem__`: Falls back to `_member_reverse_map` if name lookup fails

This enables:
```python
ORDER_STATUS.FILLED                    # Access by name
ORDER_STATUS["FILLED"]                 # Same as above
"FILLED" in ORDER_STATUS               # True (name lookup)
```

### CustomEnum Base Class

Defined in [rqalpha/const.py:37-41](). Inherits from `str` and `Enum`:

```python
class CustomEnum(str, Enum, metaclass=CustomEnumMeta):
    def __repr__(self):
        return "%s.%s" % (self.__class__.__name__, self._name_)
```

The `str` inheritance allows enum values to be used directly in string contexts without explicit conversion.

Sources: [rqalpha/const.py:37-41]()

## Enumeration Categories

All enumerations are defined in [rqalpha/const.py](). They are organized into three categories:

```mermaid
graph TB
    subgraph SystemFlow["System Flow Control"]
        EXECUTION_PHASE["EXECUTION_PHASE<br/>(lines 44-53)"]
        RUN_TYPE["RUN_TYPE<br/>(lines 57-64)"]
        PERSIST_MODE["PERSIST_MODE<br/>(lines 165-168)"]
        EXIT_CODE["EXIT_CODE<br/>(lines 178-181)"]
        EXC_TYPE["EXC_TYPE<br/>(lines 140-143)"]
    end
    
    subgraph TradingElements["Trading & Order Management"]
        ORDER_TYPE["ORDER_TYPE<br/>(lines 94-97)"]
        ORDER_STATUS["ORDER_STATUS<br/>(lines 106-112)"]
        SIDE["SIDE<br/>(lines 116-122)"]
        POSITION_EFFECT["POSITION_EFFECT<br/>(lines 125-130)"]
        POSITION_DIRECTION["POSITION_DIRECTION<br/>(lines 134-136)"]
        MATCHING_TYPE["MATCHING_TYPE<br/>(lines 83-90)"]
        COMMISSION_TYPE["COMMISSION_TYPE<br/>(lines 172-174)"]
        ALGO["ALGO<br/>(lines 100-102)"]
    end
    
    subgraph MarketStructure["Market & Instrument Types"]
        DEFAULT_ACCOUNT_TYPE["DEFAULT_ACCOUNT_TYPE<br/>(lines 68-79)"]
        INSTRUMENT_TYPE["INSTRUMENT_TYPE<br/>(lines 147-161)"]
        EXCHANGE["EXCHANGE<br/>(lines 197-206)"]
        TRADING_CALENDAR_TYPE["TRADING_CALENDAR_TYPE<br/>(lines 210-214)"]
        MARKET["MARKET<br/>(lines 219-221)"]
        HEDGE_TYPE["HEDGE_TYPE<br/>(lines 185-188)"]
    end
```

**Enumeration Categories with Source Line Numbers**

Sources: [rqalpha/const.py:44-221]()

## System Flow Control Enumerations

### EXECUTION_PHASE

Defined in [rqalpha/const.py:44-53](). Tracks the current execution phase of the strategy lifecycle:

| Value | String Representation | Usage Context |
|-------|----------------------|---------------|
| `GLOBAL` | "[全局]" | Global execution context |
| `ON_INIT` | "[程序初始化]" | During `init(context)` callback |
| `BEFORE_TRADING` | "[日内交易前]" | During `before_trading(context)` callback |
| `OPEN_AUCTION` | "[集合竞价]" | Open auction period |
| `ON_BAR` | "[盘中 handle_bar 函数]" | During `handle_bar(context, bar_dict)` callback |
| `ON_TICK` | "[盘中 handle_tick 函数]" | During `handle_tick(context, tick)` callback |
| `AFTER_TRADING` | "[日内交易后]" | During `after_trading(context)` callback |
| `FINALIZED` | "[程序结束]" | Strategy teardown phase |
| `SCHEDULED` | "[scheduler函数内]" | During scheduled function execution |

Used by Environment to track execution state and validate API calls at appropriate times.

Sources: [rqalpha/const.py:44-53]()

### RUN_TYPE

Defined in [rqalpha/const.py:57-64](). Specifies the operation mode:

| Value | Purpose |
|-------|---------|
| `BACKTEST` | Historical data simulation |
| `PAPER_TRADING` | Simulated trading with real-time data |
| `LIVE_TRADING` | Live trading with real broker |

Note: Line 58 includes a TODO comment suggesting this may be deprecated in favor of mod-based mode control.

Sources: [rqalpha/const.py:57-64]()

### DEFAULT_ACCOUNT_TYPE

Defined in [rqalpha/const.py:68-79](). Specifies standard account types:

| Value | Trading Instruments | Notes |
|-------|-------------------|-------|
| `STOCK` | Stocks, ETFs, LOFs, Funds | Unified account for XSHE/XSHG exchanges |
| `FUTURE` | Futures contracts | Chinese futures markets |
| `BOND` | Bonds, repos, convertibles | Bond trading account |

Comment in [rqalpha/const.py:70-72]() notes these represent Chinese trading accounts and do not distinguish between exchanges (e.g., XSHE vs XSHG both use STOCK account type).

Used by `account_type_str2enum()` in [rqalpha/utils/__init__.py:130-131]() for string conversion.

Sources: [rqalpha/const.py:68-79](), [rqalpha/utils/__init__.py:130-131]()

## Trading & Order Management Enumerations

### ORDER_TYPE

Defined in [rqalpha/const.py:94-97](). Specifies order execution type:

| Value | Usage |
|-------|-------|
| `MARKET` | Execute at market price immediately |
| `LIMIT` | Execute at specified limit price or better |
| `ALGO` | Execute using algorithmic strategy (TWAP/VWAP) |

Sources: [rqalpha/const.py:94-97]()

### ALGO

Defined in [rqalpha/const.py:100-102](). Specifies algorithmic order execution strategy:

| Value | Algorithm |
|-------|-----------|
| `TWAP` | Time-Weighted Average Price |
| `VWAP` | Volume-Weighted Average Price |

Used when `ORDER_TYPE.ALGO` is specified.

Sources: [rqalpha/const.py:100-102]()

### ORDER_STATUS

Defined in [rqalpha/const.py:106-112](). Tracks order lifecycle state:

| Value | State Description | Transitions From |
|-------|------------------|------------------|
| `PENDING_NEW` | Awaiting broker submission | (initial state) |
| `ACTIVE` | Accepted by broker, partially filled or unfilled | `PENDING_NEW` |
| `FILLED` | Completely filled | `ACTIVE` |
| `REJECTED` | Rejected by broker or validation | `PENDING_NEW` |
| `PENDING_CANCEL` | Cancellation request submitted | `ACTIVE` |
| `CANCELLED` | Successfully cancelled | `PENDING_CANCEL` |

Updated by SimulationBroker in order processing pipeline (see page 8.1).

Sources: [rqalpha/const.py:106-112]()

### SIDE

Defined in [rqalpha/const.py:116-122](). Specifies order direction:

| Value | Usage |
|-------|-------|
| `BUY` | Buy order for stocks/futures |
| `SELL` | Sell order for stocks/futures |
| `FINANCING` | Repo financing (正回购) |
| `MARGIN` | Reverse repo (逆回购) |
| `CONVERT_STOCK` | Convertible bond to stock conversion |

Used in conjunction with `POSITION_EFFECT` to determine `POSITION_DIRECTION` via `get_position_direction()` in [rqalpha/utils/__init__.py:196-206]().

Sources: [rqalpha/const.py:116-122](), [rqalpha/utils/__init__.py:196-206]()

### POSITION_EFFECT

Defined in [rqalpha/const.py:125-130](). Specifies how order affects positions (primarily for futures):

| Value | Effect |
|-------|--------|
| `OPEN` | Open new position |
| `CLOSE` | Close existing position (any) |
| `CLOSE_TODAY` | Close position opened today |
| `EXERCISE` | Exercise option position |
| `MATCH` | Match/offset existing positions |

Critical for futures trading where positions have direction. Used by smart order routing logic (see page 5.2).

Sources: [rqalpha/const.py:125-130]()

### POSITION_DIRECTION

Defined in [rqalpha/const.py:134-136](). Specifies position direction:

| Value | Direction |
|-------|-----------|
| `LONG` | Long position (buy to open, sell to close) |
| `SHORT` | Short position (sell to open, buy to close) |

Calculated by `get_position_direction(side, position_effect)` in [rqalpha/utils/__init__.py:196-206]():
- `BUY` + `OPEN` → `LONG`
- `SELL` + `OPEN` → `SHORT`
- `SELL` + `CLOSE` → `LONG`
- `BUY` + `CLOSE` → `SHORT`
- `None` position_effect → `LONG` (stocks default)

Sources: [rqalpha/const.py:134-136](), [rqalpha/utils/__init__.py:196-206]()

### MATCHING_TYPE

Defined in [rqalpha/const.py:83-90](). Configures order matching strategy in simulation:

| Value | Matching Logic | Use Case |
|-------|---------------|----------|
| `CURRENT_BAR_CLOSE` | Match at current bar close price | Default bar matching |
| `VWAP` | Match at volume-weighted average price | Reduce price impact |
| `COUNTERPARTY_OFFER` | Match at bid (sell) / ask (buy) | Conservative fill |
| `NEXT_BAR_OPEN` | Match at next bar open price | Avoid look-ahead bias |
| `NEXT_TICK_LAST` | Match at next tick's last price | Tick-level simulation |
| `NEXT_TICK_BEST_OWN` | Match at next tick's best own price | Best possible fill |
| `NEXT_TICK_BEST_COUNTERPARTY` | Match at next tick's best counterparty price | Immediate execution simulation |

Used by matcher implementations in sys_simulation mod (see page 8.2).

Sources: [rqalpha/const.py:83-90]()

### COMMISSION_TYPE

Defined in [rqalpha/const.py:172-174](). Specifies commission calculation method:

| Value | Calculation Basis |
|-------|------------------|
| `BY_MONEY` | Percentage of transaction value |
| `BY_VOLUME` | Fixed amount per share/contract |

Used by transaction cost deciders in sys_transaction_cost mod (see page 10.1).

Sources: [rqalpha/const.py:172-174]()

## Market & Instrument Type Enumerations

### INSTRUMENT_TYPE

Defined in [rqalpha/const.py:147-161](). Classifies financial instruments:

| Value | Instrument Type | Account Type |
|-------|----------------|--------------|
| `CS` | Common Stock | `STOCK` |
| `ETF` | Exchange-Traded Fund | `STOCK` |
| `LOF` | Listed Open-Ended Fund | `STOCK` |
| `INDX` | Index | `STOCK` |
| `PUBLIC_FUND` | Public Fund | `STOCK` |
| `REITs` | Real Estate Investment Trusts | `STOCK` |
| `FUTURE` | Futures Contract | `FUTURE` |
| `FutureArbitrage` | Futures Arbitrage Combination | `FUTURE` |
| `OPTION` | Options Contract | (varies) |
| `BOND` | Bond | `BOND` |
| `CONVERTIBLE` | Convertible Bond | `BOND` |
| `REPO` | Repurchase Agreement | `BOND` |
| `FUND` | Fund | (generic) |
| `SPOT` | Spot Commodity | (varies) |

The constant `INST_TYPE_IN_STOCK_ACCOUNT` in [rqalpha/utils/__init__.py:134-141]() lists types valid for stock accounts:
```python
INST_TYPE_IN_STOCK_ACCOUNT = [
    INSTRUMENT_TYPE.CS,
    INSTRUMENT_TYPE.ETF,
    INSTRUMENT_TYPE.LOF,
    INSTRUMENT_TYPE.INDX,
    INSTRUMENT_TYPE.PUBLIC_FUND,
    INSTRUMENT_TYPE.REITs
]
```

Used extensively by ArgumentChecker validation methods in [rqalpha/utils/arg_checker.py]() (e.g., `is_valid_instrument()`, `is_valid_stock()`, `is_valid_future()`).

Sources: [rqalpha/const.py:147-161](), [rqalpha/utils/__init__.py:134-141](), [rqalpha/utils/arg_checker.py:86-130]()

### EXCHANGE

Defined in [rqalpha/const.py:197-206](). Identifies trading exchanges:

| Value | Exchange Name | Market Type |
|-------|--------------|-------------|
| `XSHE` | Shenzhen Stock Exchange | Stocks |
| `XSHG` | Shanghai Stock Exchange | Stocks |
| `BJSE` | Beijing Stock Exchange | Stocks |
| `SHFE` | Shanghai Futures Exchange | Futures |
| `INE` | Shanghai International Energy Exchange | Futures |
| `DCE` | Dalian Commodity Exchange | Futures |
| `CZCE` | Zhengzhou Commodity Exchange | Futures |
| `CFFEX` | China Financial Futures Exchange | Financial Futures |
| `SGEX` | Singapore Exchange | International |

Stored in Instrument model's `exchange` field (see page 7.3).

Sources: [rqalpha/const.py:197-206]()

### TRADING_CALENDAR_TYPE

Defined in [rqalpha/const.py:210-217](). Specifies trading calendar types for different markets:

| Value | Calendar Type | Usage |
|-------|--------------|-------|
| `CN_STOCK` | Mainland China stocks | XSHE, XSHG, BJSE |
| `HK_STOCK` | Hong Kong stocks | HKEX |
| `SOUTHBOUND` | Southbound Stock Connect | Shanghai/Shenzhen-HK Connect |
| `INTER_BANK` | Interbank market | Bond repos |
| `EXCHANGE` | Alias for `CN_STOCK` | Backward compatibility (line 217) |

Used by ExchangeTradingCalendarStore and TradingDatesMixin (see page 6.3).

Sources: [rqalpha/const.py:210-217]()

### MARKET

Defined in [rqalpha/const.py:219-221](). Specifies market regions:

| Value | Market |
|-------|--------|
| `CN` | Mainland China |
| `HK` | Hong Kong |

Sources: [rqalpha/const.py:219-221]()

### HEDGE_TYPE

Defined in [rqalpha/const.py:185-188](). Specifies futures position purpose:

| Value | Chinese | Purpose |
|-------|---------|---------|
| `HEDGE` | "hedge" | Hedging existing positions |
| `SPECULATION` | "speculation" | Speculative trading |
| `ARBITRAGE` | "arbitrage" | Arbitrage trading |

Used in futures trading to declare position intent for regulatory reporting.

Sources: [rqalpha/const.py:185-188]()

## Additional Enumerations and Constants

### EXC_TYPE

Defined in [rqalpha/const.py:140-143](). Classifies exception origin:

| Value | Origin |
|-------|--------|
| `USER_EXC` | User strategy code |
| `SYSTEM_EXC` | RQAlpha system code |
| `NOTSET` | Not yet classified |

Set by `create_custom_exception()` in [rqalpha/utils/__init__.py:97-127]() based on traceback analysis.

Sources: [rqalpha/const.py:140-143](), [rqalpha/utils/__init__.py:97-127]()

### EXIT_CODE

Defined in [rqalpha/const.py:178-181](). Specifies system exit status:

| Value | Meaning |
|-------|---------|
| `EXIT_SUCCESS` | Normal completion |
| `EXIT_USER_ERROR` | User strategy error |
| `EXIT_INTERNAL_ERROR` | System error |

Used by main.run() to determine process exit code.

Sources: [rqalpha/const.py:178-181]()

### PERSIST_MODE

Defined in [rqalpha/const.py:165-168](). Controls state persistence timing:

| Value | Persistence Strategy |
|-------|---------------------|
| `ON_CRASH` | Save state only on abnormal termination |
| `REAL_TIME` | Continuously save state during execution |
| `ON_NORMAL_EXIT` | Save state only on normal completion |

Configures when portfolio/position state is written to disk.

Sources: [rqalpha/const.py:165-168]()

### DAYS_CNT

Defined in [rqalpha/const.py:192-194](). Day count constants for calculations:

| Constant | Value | Usage |
|----------|-------|-------|
| `DAYS_A_YEAR` | 365 | Calendar days per year |
| `TRADING_DAYS_A_YEAR` | 252 | Trading days per year in China markets |

Used for annualization in risk metric calculations (see page 9.1).

Sources: [rqalpha/const.py:192-194]()

## Usage of Constants in the System

```mermaid
sequenceDiagram
    participant "Strategy" as S
    participant "Trading API" as API
    participant "Order" as O
    participant "Position" as P
    participant "Broker" as B
    
    S->>API: place_order(side=SIDE.BUY)
    API->>O: create_order(...)
    Note over O: order.side = SIDE.BUY
    Note over O: order.status = ORDER_STATUS.PENDING_NEW
    O->>B: submit_order(order)
    B->>O: update_order_status(ORDER_STATUS.ACTIVE)
    B->>O: update_order_status(ORDER_STATUS.FILLED)
    B->>P: apply_trade(...)
    Note over P: position.direction = get_position_direction(side, position_effect)
```

**Diagram: Enumerations in Order Flow**

Sources: [rqalpha/utils/__init__.py:130-205]()

Constants and enumerations are used extensively throughout the RQAlpha system to represent states, types, and configuration settings. Here are some examples of their usage:

1. **Account Type Conversion**: The utility function `account_type_str2enum` converts string account types to the corresponding enumeration value.

   ```python
   def account_type_str2enum(type_str):
       return DEFAULT_ACCOUNT_TYPE[type_str]
   ```

   Sources: [rqalpha/utils/__init__.py:130-131]()

2. **Position Direction Determination**: The `get_position_direction` function determines the position direction based on the order side and position effect.

   ```python
   def get_position_direction(side, position_effect):
       # Determine position direction based on side and position_effect
       # ...
       return POSITION_DIRECTION.LONG or POSITION_DIRECTION.SHORT
   ```

   Sources: [rqalpha/utils/__init__.py:195-205]()

3. **Instrument Type Lists**: The system defines lists of instrument types for specific account types.

   ```python
   INST_TYPE_IN_STOCK_ACCOUNT = [
       INSTRUMENT_TYPE.CS,
       INSTRUMENT_TYPE.ETF,
       INSTRUMENT_TYPE.LOF,
       INSTRUMENT_TYPE.INDX,
       INSTRUMENT_TYPE.PUBLIC_FUND
   ]
   ```

   Sources: [rqalpha/utils/__init__.py:134-140]()

4. **Exception Handling**: The `create_custom_exception` function sets the error type based on where the exception occurred.

   ```python
   if filename == strategy_filename:
       error.error_type = EXC_TYPE.USER_EXC
   ```

   Sources: [rqalpha/utils/__init__.py:97-127]()

## Best Practices for Using Constants

1. **Use Enum Values Directly**: Always use the enumeration values directly rather than their string representations to benefit from compiler/linter checks.

   ```python
   # Correct
   order.side = SIDE.BUY
   
   # Not recommended
   order.side = "BUY"
   ```

2. **Membership Testing**: Use the `in` operator to check if a value is a valid enum member.

   ```python
   if side in SIDE:
       # Valid side
       pass
   ```

3. **Default Values**: Provide default values when declaring parameters that use enumerations.

   ```python
   def some_function(side=SIDE.BUY, order_type=ORDER_TYPE.LIMIT):
       # Function body
       pass
   ```

## Conclusion

Constants and enumerations in RQAlpha provide a standardized way to represent the various states, types, and configurations within the trading system. Understanding these values is essential for both using the system effectively and extending it with custom functionality.

The custom enumeration implementation extends Python's standard enumerations with additional features, making them more flexible and easier to use in a trading system context.

---

