<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 4 Trading Strategy Framework · fetched 2026-11-12 -->

# Trading Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBase.py](abupy/FactorBuyBu/ABuFactorBuyBase.py)
- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorBuyBu/__init__.py](abupy/FactorBuyBu/__init__.py)
- [abupy/FactorSellBu/ABuFactorSellBase.py](abupy/FactorSellBu/ABuFactorSellBase.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)

</details>



The Trading Strategy Framework is the core component of the Abu Quantitative Trading System that enables the creation, testing, and execution of quantitative trading strategies. It uses a factor-based approach where buy and sell factors can be combined to form a complete trading strategy. This page explains the architecture, components, and workflow of this framework.

For information about executing trades, see [Order Management and Execution](#5). For details on analyzing strategy performance, see [Performance Analysis](#6).

## Architecture Overview

The Trading Strategy Framework follows a modular factor-based architecture that separates trading logic into distinct components:

```mermaid
classDiagram
    class AbuFactorBuyBase {
        <<abstract>>
        +fit_day(today)
        +make_buy_order(day_ind)
        +buy_tomorrow()
        +buy_today()
    }
    
    class AbuFactorSellBase {
        <<abstract>>
        +fit_day(today, orders)
        +make_sell_order(order, day_ind)
        +sell_tomorrow(order)
        +sell_today(order)
        +support_direction()
    }
    
    class AbuOrder {
        +fit_buy_order(day_ind, factor_object)
        +fit_sell_order(day_ind, factor_object)
    }
    
    class AbuUmpManager {
        +ump_block(ml_feature_dict)
    }
    
    class BuyCallMixin {
        +buy_type_str: "call"
        +expect_direction: 1.0
    }
    
    class BuyPutMixin {
        +buy_type_str: "put"
        +expect_direction: -1.0
    }
    
    AbuFactorBuyBase <|-- AbuFactorBuyBreak
    AbuFactorBuyBase <|-- AbuDoubleMaBuy
    AbuFactorSellBase <|-- AbuFactorSellBreak
    AbuFactorSellBase <|-- AbuFactorSellNDay
    
    BuyCallMixin --> AbuFactorBuyBreak
    BuyCallMixin --> AbuDoubleMaBuy
    BuyPutMixin --> AbuFactorBuyPutBreak
    
    AbuFactorBuyBase --> AbuOrder: creates
    AbuFactorSellBase --> AbuOrder: updates
    AbuUmpManager --> AbuFactorBuyBase: refines decisions
    AbuUmpManager --> AbuFactorSellBase: refines decisions
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py](), [abupy/FactorSellBu/ABuFactorSellBase.py](), [abupy/TradeBu/ABuOrder.py]()

### Key Components

1. **Buy Factors**: Classes that inherit from `AbuFactorBuyBase` and determine when to enter a position
2. **Sell Factors**: Classes that inherit from `AbuFactorSellBase` and determine when to exit a position
3. **Umpire Decision System**: Represented by `AbuUmpManager`, it provides an additional layer of decision-making
4. **Order Management**: The `AbuOrder` class handles the lifecycle of a trade order

## The Factor System

### Buy Factors

Buy factors inherit from `AbuFactorBuyBase` and must be mixed with a direction class:
- `BuyCallMixin`: For long positions (expecting price increases)
- `BuyPutMixin`: For short positions (expecting price decreases)

```mermaid
flowchart TD
    A["Market Data (kl_pd)"] --> B["Buy Factor"]
    B --> C{"Signal Generated?"}
    C -->|Yes| D["buy_tomorrow() or buy_today()"]
    C -->|No| E["Return None"]
    D --> F["make_buy_order()"]
    F --> G["AbuOrder Created"]
    G --> H{"Umpire Block?"}
    H -->|Yes| I["Order Rejected"]
    H -->|No| J["Order Executed"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:63-212](), [abupy/FactorBuyBu/ABuFactorBuyBase.py:286-300]()

Key methods in `AbuFactorBuyBase`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_day(today)` | Called for each day to determine if a buy signal should be generated | [324-326]() |
| `buy_tomorrow()` | Creates an order for execution the next day | [286-292]() |
| `buy_today()` | Creates an order for execution the same day | [294-300]() |
| `make_buy_order(day_ind)` | Creates an `AbuOrder` object with proper slippage and position sizing | [213-241]() |
| `make_ump_block_decision(ml_feature_dict)` | Decides whether to block a trade based on ML features | [243-252]() |

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py]()

### Sell Factors

Sell factors inherit from `AbuFactorSellBase` and must implement the `support_direction()` method to specify which order directions they support.

```mermaid
flowchart TD
    A["Market Data (kl_pd)"] --> B["Sell Factor"]
    B --> C["Orders List"]
    C --> D{"Filter by direction"}
    D --> E["fit_day(today, filtered_orders)"]
    E --> F{"Signal Generated?"}
    F -->|Yes| G["sell_tomorrow(order) or sell_today(order)"]
    F -->|No| H["Keep Order"]
    G --> I["make_sell_order(order, day_ind)"]
    I --> J{"Umpire Block?"}
    J -->|Yes| K["Sell Rejected"]
    J -->|No| L["Order Closed"]
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:31-124](), [abupy/FactorSellBu/ABuFactorSellBase.py:95-109]()

Key methods in `AbuFactorSellBase`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_day(today, orders)` | Called for each day to determine if any orders should be closed | [117-119]() |
| `sell_tomorrow(order)` | Updates an order for execution the next day | [95-101]() |
| `sell_today(order)` | Updates an order for execution the same day | [103-109]() |
| `make_sell_order(order, day_ind)` | Updates an `AbuOrder` object with sell information | [126-147]() |
| `support_direction()` | Specifies which directions this factor supports | [122-124]() |

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py]()

## Order Lifecycle

The `AbuOrder` class handles the lifecycle of a trade order from creation to completion.

```mermaid
sequenceDiagram
    participant BF as Buy Factor
    participant O as AbuOrder
    participant SF as Sell Factor
    
    BF->>BF: fit_day()
    activate BF
    Note over BF: Buy signal detected
    BF->>BF: buy_tomorrow()
    BF->>O: make_buy_order()
    activate O
    O->>O: fit_buy_order()
    Note over O: Order created with buy information
    O->>BF: Return order object
    deactivate O
    deactivate BF
    
    SF->>SF: fit_day()
    activate SF
    Note over SF: Sell signal detected
    SF->>O: sell_tomorrow()
    activate O
    O->>O: fit_sell_order()
    Note over O: Order updated with sell information
    deactivate O
    deactivate SF
    
    Note over O: Order completed
```

Sources: [abupy/TradeBu/ABuOrder.py:40-232]()

The key methods in `AbuOrder`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_buy_order(day_ind, factor_object)` | Creates a buy order based on the factor | [53-181]() |
| `fit_sell_order(day_ind, factor_object)` | Updates an order with sell information | [182-220]() |

Sources: [abupy/TradeBu/ABuOrder.py]()

## Implementing Custom Strategies

### Creating a Custom Buy Factor

Here's how to create a custom buy factor:

```python
class MyCustomBuyFactor(AbuFactorBuyBase, BuyCallMixin):
    def _init_self(self, **kwargs):
        # Initialize parameters
        self.xd = kwargs['xd']  # Example parameter: look-back period
        self.factor_name = '{}:{}'.format(self.__class__.__name__, self.xd)
        
    def fit_day(self, today):
        # Check if we have enough historical data
        if self.today_ind < self.xd - 1:
            return None
            
        # Implement your buy logic here
        # Example: Buy if today's close is a new high in the period
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].max():
            return self.buy_tomorrow()
        return None
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-43]()

### Creating a Custom Sell Factor

Here's how to create a custom sell factor:

```python
class MyCustomSellFactor(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        # Initialize parameters
        self.xd = kwargs['xd']  # Example parameter: look-back period
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.xd)
        
    def support_direction(self):
        # Specify which directions this factor supports
        # Example: This factor only supports long positions
        return [ESupportDirection.DIRECTION_CAll.value]
        
    def fit_day(self, today, orders):
        # Implement your sell logic here
        # Example: Sell if today's close is a new low in the period
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
            for order in orders:
                self.sell_tomorrow(order)
```

Sources: [abupy/FactorSellBu/ABuFactorSellBreak.py:16-40]()

## Example Strategies

### Breakout Strategy

The breakout strategy buys when the price breaks above the highest price in a period and sells when it breaks below the lowest price.

**Buy Factor Implementation:**

```python
class AbuFactorBuyBreak(AbuFactorBuyBase, BuyCallMixin):
    def _init_self(self, **kwargs):
        self.xd = kwargs['xd']
        self.factor_name = '{}:{}'.format(self.__class__.__name__, self.xd)

    def fit_day(self, today):
        if self.today_ind < self.xd - 1:
            return None

        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].max():
            self.skip_days = self.xd
            return self.buy_tomorrow()
        return None
```

**Sell Factor Implementation:**

```python
class AbuFactorSellBreak(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        self.xd = kwargs['xd']
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.xd)

    def support_direction(self):
        return [ESupportDirection.DIRECTION_CAll.value]

    def fit_day(self, today, orders):
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
            for order in orders:
                self.sell_tomorrow(order)
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-43](), [abupy/FactorSellBu/ABuFactorSellBreak.py:16-40]()

### Fixed-Day Holding Strategy

This strategy buys based on any buy factor and sells after holding for a fixed number of days.

**Buy Factor Implementation:** Any buy factor can be used.

**Sell Factor Implementation:**

```python
class AbuFactorSellNDay(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        self.sell_n = kwargs['sell_n']
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.sell_n)

    def support_direction(self):
        return [ESupportDirection.DIRECTION_CAll.value, ESupportDirection.DIRECTION_PUT.value]

    def fit_day(self, today, orders):
        for order in orders:
            # Calculate how long the position has been held
            hold_days = self.today_ind - order.buy_day_ind
            
            # Sell if held for sell_n days
            if hold_days >= self.sell_n:
                self.sell_tomorrow(order)
```

## Advanced Features

### Specialized Selection and Selling

Buy factors can have specialized stock pickers and sell factors that only apply to positions created by that specific buy factor:

```mermaid
flowchart TD
    A["AbuFactorBuyBase"] --> B["Specialized Stock Pickers"]
    A --> C["Specialized Sell Factors"]
    
    B --> D["ps_week (Weekly Pickers)"]
    B --> E["ps_month (Monthly Pickers)"]
    
    C --> F["sell_factors"]
    
    D --> G["fit_ps_week(today)"]
    E --> H["fit_ps_month(today)"]
    
    F --> I["Applied only to orders created by this factor"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:148-203](), [abupy/FactorBuyBu/ABuFactorBuyBase.py:302-321]()

### Position Management and Slippage

The framework provides customizable position management and slippage modeling:

```mermaid
flowchart LR
    A["Buy Factor"] --> B["Position Management"]
    A --> C["Slippage Modeling"]
    
    B --> D["AbuAtrPosition (Default)"]
    B --> E["Custom Position Classes"]
    
    C --> F["AbuSlippageBuyMean (Default)"]
    C --> G["Custom Slippage Classes"]
    
    D --> H["Determines position size"]
    F --> I["Determines execution price"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:109-146]()

## Conclusion

The Trading Strategy Framework provides a flexible way to create trading strategies by combining buy and sell factors. The factor-based design allows strategies to be easily composed, tested, and refined.

For more information on specific components, see:
- [Buy Factors](#4.1) for details on implementing buy factors
- [Sell Factors](#4.2) for details on implementing sell factors
- [Strategy Examples](#4.3) for more example strategies
- [Umpire Decision System](#4.4) for details on the umpire system

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py](), [abupy/FactorSellBu/ABuFactorSellBase.py](), [abupy/TradeBu/ABuOrder.py](), [abupy/FactorBuyBu/ABuFactorBuyBreak.py](), [abupy/FactorSellBu/ABuFactorSellBreak.py]()

---

