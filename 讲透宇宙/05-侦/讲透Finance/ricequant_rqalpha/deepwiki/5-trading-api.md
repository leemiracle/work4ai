<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 5 Trading API · fetched 2026-11-12 -->

# Trading API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/apis/api_abstract.py](rqalpha/apis/api_abstract.py)
- [rqalpha/apis/api_base.py](rqalpha/apis/api_base.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)

</details>



The Trading API provides the primary interface for strategy developers to place orders and manage positions in RQAlpha. This page provides an overview of the trading API architecture, dispatch mechanisms, and validation patterns. For detailed function documentation, see:

- [Stock Trading API](#5.1) - Stock-specific order functions
- [Futures Trading API](#5.2) - Futures-specific order functions  
- [Data Query API](#5.3) - Market data query functions

## API Architecture Overview

The Trading API uses a unified interface with instrument-type dispatch. Strategy code calls generic functions like `order_shares()`, which are automatically routed to type-specific implementations based on the instrument being traded.

**Trading API Architecture**

```mermaid
graph TB
    Strategy["Strategy Code<br/>order_shares('000001.XSHE', 100)"]
    
    subgraph "API Layer (api_abstract.py)"
        AbstractAPI["@instype_singledispatch<br/>order_shares()"]
        Dispatcher["Dispatch by<br/>INSTRUMENT_TYPE"]
    end
    
    subgraph "Type-Specific Implementations"
        StockImpl["stock_order_shares()<br/>api_stock.py"]
        FutureImpl["future_order()<br/>api_future.py"]
    end
    
    subgraph "Validation & Submission"
        Validator["@apply_rules<br/>verify_that()"]
        Submit["_submit_order()"]
        Env["Environment.submit_order()"]
    end
    
    Strategy --> AbstractAPI
    AbstractAPI --> Dispatcher
    Dispatcher -->|"INSTRUMENT_TYPE.CS/ETF/LOF"| StockImpl
    Dispatcher -->|"INSTRUMENT_TYPE.FUTURE"| FutureImpl
    StockImpl --> Validator
    FutureImpl --> Validator
    Validator --> Submit
    Submit --> Env
```

Sources:
- [rqalpha/apis/api_abstract.py:44-82]()
- [rqalpha/utils/functools.py:44-70]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-202]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-177]()

## Order Execution Flow

When you call a trading API function, it follows a specific flow through validation, order creation, and execution:

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant API as "Trading API"
    participant Validator as "API Validator"
    participant Env as "Environment"
    participant Broker as "Broker"
    participant Portfolio as "Portfolio"

    User->>API: order_shares("000001.XSHE", 100)
    API->>Validator: Validate instrument and parameters
    Validator-->>API: Validation result
    
    alt Validation fails
        API-->>User: Return error
    else Validation succeeds
        API->>API: Create Order object
        API->>Env: submit_order(order)
        Env->>Env: can_submit_order(order)
        
        alt Order is valid
            Env->>Broker: submit_order(order)
            Broker->>Portfolio: Update positions and cash
            Env-->>User: Return order object
        else Order is invalid
            Env->>Env: order_creation_failed()
            Env-->>User: Return None
        end
    end
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:99-126]()
- [rqalpha/environment.py:121-143]()
- [rqalpha/environment.py:204-218]()
- [rqalpha/utils/arg_checker.py:385-455]()

## Single Dispatch Mechanism

RQAlpha uses `@instype_singledispatch` to route API calls to instrument-specific implementations based on the instrument type. This pattern is defined in [rqalpha/utils/functools.py:44-70]().

**Dispatch Flow for order_shares**

```mermaid
graph TB
    Call["order_shares('000001.XSHE', 100)"]
    
    subgraph "Dispatch Logic"
        CheckType["Determine instrument type<br/>from order_book_id"]
        Route["Route to registered implementation"]
    end
    
    subgraph "Type Registry"
        StockTypes["INST_TYPE_IN_STOCK_ACCOUNT<br/>CS, ETF, LOF, INDX, etc."]
        FutureTypes["INSTRUMENT_TYPE.FUTURE"]
    end
    
    subgraph "Implementations"
        StockFunc["stock_order_shares()<br/>@register(INST_TYPE_IN_STOCK_ACCOUNT)"]
        FutureFunc["future_order()<br/>@register(INSTRUMENT_TYPE.FUTURE)"]
    end
    
    Call --> CheckType
    CheckType --> Route
    Route --> StockTypes
    Route --> FutureTypes
    StockTypes --> StockFunc
    FutureTypes --> FutureFunc
```

### Registration Pattern

Type-specific implementations register themselves using the `@register` decorator:

```python
# In api_abstract.py - define generic function
@instype_singledispatch
def order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    raise NotImplementedError

# In api_stock.py - register stock implementation
@order_shares.register(INST_TYPE_IN_STOCK_ACCOUNT)
def stock_order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    # Stock-specific implementation
    ...

# In api_future.py - register futures implementation  
@order.register(INSTRUMENT_TYPE.FUTURE)
def future_order(order_book_id, quantity, price_or_style=None, price=None, style=None):
    # Futures-specific implementation
    ...
```

The `INST_TYPE_IN_STOCK_ACCOUNT` constant includes multiple instrument types: `CS` (common stock), `ETF`, `LOF`, `INDX`, `CONVERTIBLE`, etc.

Sources:
- [rqalpha/utils/functools.py:44-70]()
- [rqalpha/apis/api_abstract.py:56-82]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-202]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-177]()
- [rqalpha/utils/__init__.py:30-31]()

## Argument Validation with apply_rules

All trading APIs use the `@apply_rules` decorator to validate arguments before execution. This provides consistent error handling and validation across all API functions.

**Validation Architecture**

```mermaid
graph TB
    APICall["API Function Call"]
    
    subgraph "Decorator Stack"
        ExportAPI["@export_as_api"]
        EnforcePhase["@ExecutionContext.enforce_phase"]
        ApplyRules["@apply_rules"]
    end
    
    subgraph "Validation Rules"
        PreCheck["Pre-check rules<br/>(before execution)"]
        PostCheck["Post-check rules<br/>(after error)"]
    end
    
    subgraph "Rule Types"
        InstCheck["verify_that('id_or_ins')<br/>.is_valid_instrument()"]
        NumCheck["verify_that('amount')<br/>.is_number()"]
        RangeCheck["verify_that('percent')<br/>.is_greater_than(0)"]
    end
    
    Execute["Execute Function"]
    Error["Handle Error"]
    Return["Return Result"]
    
    APICall --> ExportAPI
    ExportAPI --> EnforcePhase
    EnforcePhase --> ApplyRules
    ApplyRules --> PreCheck
    PreCheck --> InstCheck
    PreCheck --> NumCheck
    PreCheck --> RangeCheck
    InstCheck -->|"Valid"| Execute
    NumCheck -->|"Valid"| Execute
    RangeCheck -->|"Valid"| Execute
    InstCheck -->|"Invalid"| Error
    NumCheck -->|"Invalid"| Error
    RangeCheck -->|"Invalid"| Error
    Execute -->|"Success"| Return
    Execute -->|"Exception"| PostCheck
    PostCheck --> Error
```

### Validation Example

The `order_shares` function demonstrates the validation pattern:

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.SCHEDULED,
    EXECUTION_PHASE.GLOBAL
)
@apply_rules(
    verify_that('amount').is_number(),
    *common_rules
)
@instype_singledispatch
def order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    raise NotImplementedError
```

The `common_rules` include validation for deprecated parameters and price/style types:

```python
common_rules = (
    verify_that('price', pre_check=True)
        .deprecated("please use price_or_style instead.")
        .is_greater_than(0),
    verify_that('style', pre_check=True)
        .deprecated("please use price_or_style instead.")
        .is_instance_of((*ALL_ORDER_STYPES, type(None))),
    verify_that("price_or_style", pre_check=True)
        .is_instance_of((int, float, type(None), tuple, *ALL_ORDER_STYPES)),
)
```

### ArgumentChecker Methods

The `verify_that()` function returns an `ArgumentChecker` object with chainable validation methods:

| Method | Description |
|--------|-------------|
| `.is_instance_of(types)` | Validates type |
| `.is_number()` | Validates numeric value |
| `.is_greater_than(n)` | Validates range |
| `.is_valid_instrument()` | Validates instrument exists |
| `.is_valid_stock()` | Validates stock instrument |
| `.is_valid_future()` | Validates futures instrument |
| `.is_in(values)` | Validates value in set |
| `.deprecated(hint)` | Marks parameter as deprecated |

Sources:
- [rqalpha/utils/arg_checker.py:41-376]()
- [rqalpha/utils/arg_checker.py:442-455]()
- [rqalpha/apis/api_abstract.py:29-35]()
- [rqalpha/apis/api_abstract.py:52-82]()

## Core Trading Functions

RQAlpha provides a unified set of trading functions that work across instrument types through the dispatch mechanism described above. These functions fall into several categories:

### Order Placement Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `order_shares` | Order by number of shares/contracts | [Stock API](#5.1), [Futures API](#5.2) |
| `order_lots` | Order by lot size (stocks only) | [Stock API](#5.1) |
| `order_value` | Order by cash amount | [Stock API](#5.1) |
| `order_percent` | Order as percentage of portfolio | [Stock API](#5.1) |

### Position Adjustment Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `order_target_value` | Adjust to target position value | [Stock API](#5.1) |
| `order_target_percent` | Adjust to target percentage | [Stock API](#5.1) |
| `order_target_portfolio` | Adjust multiple positions | [Stock API](#5.1) |
| `order` | Smart order function | [Stock API](#5.1), [Futures API](#5.2) |
| `order_to` | Order to target quantity | [Stock API](#5.1), [Futures API](#5.2) |

### Futures-Specific Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `buy_open` | Open long position | [Futures API](#5.2) |
| `buy_close` | Close short position | [Futures API](#5.2) |
| `sell_open` | Open short position | [Futures API](#5.2) |
| `sell_close` | Close long position | [Futures API](#5.2) |

For detailed function signatures, parameters, and examples, see the respective sub-pages.

Sources:
- [rqalpha/apis/api_abstract.py:44-466]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-296]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-205]()

## Order Placement Patterns

### Basic Order Placement

The simplest pattern is to place an order using default market order execution:

```python
# Buy 100 shares at market price
order_shares('000001.XSHE', 100)

# Sell 100 shares at market price  
order_shares('000001.XSHE', -100)
```

### Target-Based Rebalancing

Target functions adjust positions to reach a desired state:

```python
# Adjust position to exactly ¥10,000 worth
order_target_value('000001.XSHE', 10000)

# Adjust position to 15% of portfolio
order_target_percent('000001.XSHE', 0.15)

# Rebalance entire portfolio in one call
order_target_portfolio({
    '000001.XSHE': 0.3,  # 30% of portfolio
    '000002.XSHE': 0.2,  # 20% of portfolio
    # Other positions will be closed
})
```

### Smart Order Logic (Futures)

The `order()` function for futures implements smart logic to close opposing positions before opening new ones:

```python
# Current state: SHORT 2 contracts
order('RB1710', 5)  # Result: Close 2 SHORT, then open 5 LONG

# Current state: LONG 3 contracts  
order('RB1710', -5)  # Result: Close 3 LONG, then open 5 SHORT
```

**Futures Smart Order Flow**

```mermaid
graph TB
    OrderCall["order('RB1710', quantity)"]
    
    CheckSign{"quantity > 0?"}
    
    subgraph "Positive Quantity (Long)"
        CloseShort["Close SHORT positions<br/>old_quantity first<br/>then today_quantity"]
        OpenLong["Open LONG positions<br/>remaining quantity"]
    end
    
    subgraph "Negative Quantity (Short)"
        CloseLong["Close LONG positions<br/>old_quantity first<br/>then today_quantity"]
        OpenShort["Open SHORT positions<br/>remaining quantity"]
    end
    
    OrderCall --> CheckSign
    CheckSign -->|"Yes"| CloseShort
    CloseShort --> OpenLong
    CheckSign -->|"No"| CloseLong
    CloseLong --> OpenShort
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:134-171]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:217-239]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:305-454]()

## Order Styles and Pricing

Orders can be placed with different execution styles controlled via the `price_or_style` parameter:

### Order Style Types

| Order Style | Description | Usage |
|-------------|-------------|-------|
| `MarketOrder()` | Execute at market price | Default when `price_or_style=None` |
| `LimitOrder(price)` | Execute at or better than price | `price_or_style=LimitOrder(10.5)` |
| `VWAPOrder(start, end)` | VWAP between times | `price_or_style=VWAPOrder(931, 945)` |
| `TWAPOrder(start, end)` | TWAP between times | `price_or_style=TWAPOrder(931, 945)` |

### Price Specification Shortcuts

The `price_or_style` parameter accepts multiple formats for convenience:

```python
# These are equivalent (limit order at ¥10)
order_shares('000001.XSHE', 100, price_or_style=10)
order_shares('000001.XSHE', 100, price_or_style=LimitOrder(10))

# Market order (default)
order_shares('000001.XSHE', 100)
order_shares('000001.XSHE', 100, price_or_style=MarketOrder())

# Algorithm orders
order_shares('000001.XSHE', 100, price_or_style=VWAPOrder(931, 945))
```

### Separate Open/Close Prices

Some functions accept tuples for different open and close prices:

```python
# Use ¥15 for opening, ¥14 for closing positions
order_target_value('000001.XSHE', 10000, price_or_style=(15, 14))

# Apply to portfolio rebalancing
order_target_portfolio({
    '000001.XSHE': 0.1,
    '000002.XSHE': 0.15
}, {
    '000001.XSHE': (15, 14),  # (open_price, close_price)
    '000002.XSHE': (27, 26)
})
```

Sources:
- [rqalpha/apis/api_abstract.py:28-41]()
- [rqalpha/apis/api_base.py:81-114]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:94-103]()
- [rqalpha/model/order.py:28-85]()

## Error Handling

When API calls fail validation or execution, RQAlpha follows a consistent error handling pattern:

### Validation Failure Flow

```mermaid
graph TB
    Call["API Call"]
    
    subgraph "Pre-Execution Validation"
        PhaseCheck["Execution Phase Check"]
        ArgCheck["Argument Validation<br/>(@apply_rules)"]
    end
    
    subgraph "Order Creation"
        CreateOrder["Create Order Object"]
        SubmitCheck["Environment.can_submit_order()"]
    end
    
    subgraph "Broker Validation"
        BrokerCheck["Broker Validation<br/>(cash, position, etc.)"]
        FrontendValidators["Frontend Validators<br/>CashValidator, etc."]
    end
    
    Success["Order Submitted"]
    
    Fail1["RQInvalidArgument<br/>Exception"]
    Fail2["order_creation_failed()<br/>Returns None"]
    Fail3["ORDER_CREATION_REJECT<br/>Event"]
    
    Call --> PhaseCheck
    PhaseCheck -->|"Invalid Phase"| Fail1
    PhaseCheck -->|"Valid"| ArgCheck
    ArgCheck -->|"Invalid Args"| Fail1
    ArgCheck -->|"Valid"| CreateOrder
    CreateOrder --> SubmitCheck
    SubmitCheck -->|"Can't Submit"| Fail2
    SubmitCheck -->|"OK"| BrokerCheck
    BrokerCheck --> FrontendValidators
    FrontendValidators -->|"Rejected"| Fail3
    FrontendValidators -->|"Accepted"| Success
```

### Common Failure Scenarios

| Failure Type | Cause | Result |
|--------------|-------|--------|
| Phase check | Called in wrong execution phase | `RQInvalidArgument` exception |
| Argument validation | Invalid instrument, negative price, etc. | `RQInvalidArgument` exception |
| Market data missing | No price data available | `order_creation_failed()`, returns `None` |
| Insufficient cash | Not enough cash for buy order | `ORDER_CREATION_REJECT` event, returns `None` |
| Insufficient position | Not enough shares to sell | `ORDER_CREATION_REJECT` event, returns `None` |

### Handling Failures in Strategy

Always check return values from order functions:

```python
def handle_bar(context, bar_dict):
    # Attempt to place order
    order = order_shares('000001.XSHE', 100)
    
    # Check if order was successfully created
    if order is None:
        logger.warning("Order creation failed")
        return
    
    # Check order status
    if order.status == ORDER_STATUS.REJECTED:
        logger.warning(f"Order rejected: {order.reject_reason}")
```

Sources:
- [rqalpha/core/execution_context.py:48-72]()
- [rqalpha/utils/arg_checker.py:411-439]()
- [rqalpha/environment.py:204-218]()
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:180-205]()

## Simple Example

Here's a minimal example demonstrating the trading API:

```python
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    # Get historical prices
    prices = history_bars(context.stock, 20, '1d', 'close')
    
    # Simple logic: buy if price increased
    if prices[-1] > prices[-2]:
        # Use 10% of portfolio to buy
        order_percent(context.stock, 0.1)
    
    # Sell if price decreased and we have position
    elif get_position(context.stock).quantity > 0:
        # Sell to close position
        order_target_percent(context.stock, 0)
```

For complete strategy examples, see [Getting Started](#3) and [Strategy Examples](#3.1).

## Best Practices

### Order Placement

1. **Use target functions for position management**:
   - `order_target_value` and `order_target_percent` are safer than `order_value` and `order_percent` because they account for existing positions

2. **Handle order failures**:
   ```python
   order = order_shares('000001.XSHE', 100)
   if order is None:
       # Order failed, take alternative action
       logger.warning("Order failed, trying alternative...")
   ```

3. **Batch portfolio adjustments**:
   - Use `order_target_portfolio` to efficiently adjust multiple positions at once instead of calling individual functions in a loop

### Performance Considerations

1. **Minimize API calls**:
   - Cache data and results where possible
   - Use batch operations like `order_target_portfolio` instead of multiple individual orders

2. **Use appropriate order styles**:
   - Use `MarketOrder` for immediacy when price is not critical
   - Use `LimitOrder` to control execution price

3. **Consider transaction costs**:
   - Always account for commissions, taxes and slippage in your strategy logic
   - Test with realistic transaction cost settings

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:387-389]()
- [tests/api_tests/test_api_stock.py:144-183]()

---

