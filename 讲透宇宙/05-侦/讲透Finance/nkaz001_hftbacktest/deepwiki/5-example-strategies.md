<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 5 Example Strategies · fetched 2026-11-12 -->

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)

</details>



## Purpose and Scope

This page provides a reference guide to strategy implementation patterns in HftBacktest. It demonstrates how to structure high-frequency trading and market making algorithms using the framework's APIs, covering common patterns for order management, position control, alpha signal integration, and risk management. Each strategy type showcases specific techniques such as grid-based order placement, dynamic spread adjustment, multi-asset coordination, and order book imbalance modeling.

For implementation details of the Bot API methods used in these strategies, see [Bot API Reference](#3.3). For configuring backtest parameters and market models, see [Asset Configuration](#2.2). For transitioning strategies to live trading, see [Live Trading Overview](#4.1).

---

## Strategy Function Structure

All strategies in HftBacktest are implemented as functions decorated with `@njit` (Numba's no-python JIT compiler) that accept a `Bot` instance as their primary parameter. The function executes the trading logic in a loop, advancing time and responding to market events.

```mermaid
graph TB
    subgraph "Strategy Function Anatomy"
        NJIT["@njit Decorator<br/>Numba JIT Compilation"]
        FUNC["strategy_function(hbt: Bot)<br/>Main Entry Point"]
        INIT["Initialization<br/>Extract tick_size, lot_size<br/>Set parameters"]
        LOOP["Main Loop<br/>while hbt.elapse(interval) == 0"]
        LOGIC["Trading Logic<br/>Calculate signals<br/>Manage orders<br/>Control risk"]
        WAIT["Event Synchronization<br/>wait_order_response()<br/>wait_next_feed()"]
    end
    
    subgraph "Bot API Calls"
        TIME["Time Control<br/>elapse(nanos)<br/>current_timestamp"]
        MARKET["Market Data<br/>depth(asset_no)<br/>best_bid/ask<br/>mid_price"]
        STATE["Position State<br/>position(asset_no)<br/>orders(asset_no)"]
        ORDERS["Order Management<br/>submit_buy_order()<br/>submit_sell_order()<br/>cancel()"]
        UTIL["Utilities<br/>clear_inactive_orders()<br/>clear_last_trades()"]
    end
    
    NJIT --> FUNC
    FUNC --> INIT
    INIT --> LOOP
    LOOP --> LOGIC
    LOGIC --> TIME
    LOGIC --> MARKET
    LOGIC --> STATE
    LOGIC --> ORDERS
    LOGIC --> UTIL
    LOGIC --> WAIT
    WAIT --> LOOP
    
    style FUNC fill:#f9f9f9
    style LOOP fill:#f0f0f0
```

**Diagram: Strategy Function Call Flow**

The strategy function follows a standard pattern: initialization, main event loop, and periodic order management synchronized with market data updates and order responses.

Sources: [examples/Getting Started.ipynb:31-48](), [examples/High-Frequency Grid Trading.ipynb:41-118]()

---

## Common Strategy Components

The table below maps high-level strategy components to their corresponding Bot API methods and typical implementation patterns.

| Component | Bot API Methods | Purpose | Typical Usage Pattern |
|-----------|----------------|---------|----------------------|
| **Time Management** | `elapse(duration)`, `current_timestamp` | Control simulation advancement | `while hbt.elapse(100_000_000) == 0:` advances by 100ms [examples/High-Frequency Grid Trading.ipynb:51-51]() |
| **Market Data Access** | `depth(asset_no)`, `best_bid`, `best_ask`, `tick_size` | Read order book state | `depth = hbt.depth(0); mid = (depth.best_bid + depth.best_ask) / 2` [examples/Getting Started.ipynb:39-45]() |
| **Position Monitoring** | `position(asset_no)` | Track current position | `pos = hbt.position(asset_no)` [examples/High-Frequency Grid Trading.ipynb:56-56]() |
| **Order State Query** | `orders(asset_no)` | Retrieve active orders | `orders = hbt.orders(0); order_values = orders.values()` [examples/High-Frequency Grid Trading.ipynb:57-95]() |
| **Order Submission** | `submit_buy_order()`, `submit_sell_order()` | Place new orders | `hbt.submit_buy_order(asset_no, order_id, price, qty, GTX, LIMIT, False)` [examples/High-Frequency Grid Trading.ipynb:109-109]() |
| **Order Cancellation** | `cancel(asset_no, order_id, wait)` | Cancel existing orders | `hbt.cancel(asset_no, order.order_id, False)` [examples/High-Frequency Grid Trading.ipynb:104-104]() |
| **Event-Driven Updates** | `wait_next_feed(False, timeout)` | Wait for next market event | `while hbt.wait_next_feed(False, timeout) in [0, 2]:` [examples/Fusing Depth Data.ipynb:126-126]() |
| **Order Cleanup** | `clear_inactive_orders(asset_no)` | Remove filled/cancelled orders | `hbt.clear_inactive_orders(asset_no)` [examples/High-Frequency Grid Trading.ipynb:53-53]() |

Sources: [examples/High-Frequency Grid Trading.ipynb:41-118](), [examples/Getting Started.ipynb:31-48](), [examples/Fusing Depth Data.ipynb:110-151]()

---

## Strategy Pattern Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        MD["MarketDepth<br/>best_bid_tick<br/>best_ask_tick<br/>bid_depth[]<br/>ask_depth[]"]
        POS["Position State<br/>position<br/>balance<br/>fee"]
        ORDERS["Active Orders<br/>HashMap<br/>price_tick<br/>qty<br/>side"]
    end
    
    subgraph "Signal Generation Layer"
        ALPHA["Alpha Signals<br/>forecast<br/>imbalance<br/>basis<br/>APT factors"]
        VOL["Volatility Measures<br/>high-low range<br/>realized vol<br/>EWMA"]
        FAIR["Fair Value Estimation<br/>mid_price + alpha<br/>underlying + basis<br/>regression model"]
    end
    
    subgraph "Pricing Layer"
        RESERVE["Reservation Price<br/>fair_value - b*risk<br/>Inventory skew"]
        SPREAD["Spread Calculation<br/>half_spread = f(vol, inventory)<br/>GLFT model"]
        QUOTE["Quote Prices<br/>bid = reservation - spread<br/>ask = reservation + spread"]
    end
    
    subgraph "Order Management Layer"
        GRID["Grid Structure<br/>Multiple levels<br/>Queue positioning"]
        CANCEL["Cancel Logic<br/>Price moved<br/>Position limits<br/>Timeout"]
        SUBMIT["Submit Logic<br/>GTX/GTC/IOC/FOK<br/>Lot size rounding"]
    end
    
    subgraph "Risk Management Layer"
        POS_LIMIT["Position Limits<br/>max_position<br/>buy_limit_exceeded<br/>sell_limit_exceeded"]
        PRICE_PROTECT["Price Protection<br/>Stop loss triggers<br/>Market price checks"]
    end
    
    MD --> ALPHA
    MD --> VOL
    MD --> FAIR
    POS --> RESERVE
    FAIR --> RESERVE
    ALPHA --> FAIR
    
    RESERVE --> QUOTE
    VOL --> SPREAD
    SPREAD --> QUOTE
    
    QUOTE --> GRID
    QUOTE --> SUBMIT
    ORDERS --> CANCEL
    POS --> POS_LIMIT
    
    GRID --> SUBMIT
    CANCEL --> SUBMIT
    POS_LIMIT --> CANCEL
    POS_LIMIT --> SUBMIT
    
    style ALPHA fill:#f9f9f9
    style FAIR fill:#f9f9f9
    style RESERVE fill:#f0f0f0
    style POS_LIMIT fill:#f0f0f0
```

**Diagram: Strategy Component Data Flow**

This diagram illustrates the typical data flow in market making strategies, from market data inputs through signal generation, pricing, order management, and risk controls.

Sources: [examples/Market Making with Alpha - Order Book Imbalance.ipynb:101-224](), [examples/GLFT Market Making Model and Grid Trading.ipynb:106-218]()

---

## Strategy Types and Characteristics

| Strategy Type | Primary Mechanism | Key Parameters | Suitable Market Conditions |
|---------------|-------------------|----------------|---------------------------|
| **Basic Market Making** | Place bid/ask at fair price ± spread | `half_spread`, `skew` | Stable, liquid markets |
| **Grid Trading** | Multiple orders at fixed intervals | `grid_num`, `grid_interval`, `max_position` | Range-bound markets [examples/High-Frequency Grid Trading.ipynb:42-49]() |
| **GLFT Market Making** | Dynamic spread based on inventory and volatility | `gamma` (risk aversion), `sigma` (volatility), `A`, `k` (intensity) | Markets with variable volatility [examples/GLFT Market Making Model and Grid Trading.ipynb:36-62]() |
| **Multi-Asset Trading** | Coordinate orders across multiple assets | `asset_no` indexing, normalization | Diversification [examples/Making Multiple Markets.ipynb:12-20]() |
| **Order Book Imbalance** | Alpha signal from depth imbalance | `looking_depth`, `window` | Predictive depth dynamics [examples/Market Making with Alpha - Order Book Imbalance.ipynb:12-24]() |
| **APT-Based** | Fair value from arbitrage pricing theory | Factor loadings, spot-futures basis | Basis arbitrage [examples/Market Making with Alpha - APT.ipynb:12-12]() |
| **Accelerated** | Performance-optimized simulation | Precomputed fill conditions | Rapid parameter optimization [examples/Accelerated Backtesting.ipynb:11-17]() |

---

## GLFT Market Making Pattern

The Guéant–Lehalle–Fernandez-Tapia (GLFT) model implementation demonstrates dynamic pricing based on trading intensity calibration.

```mermaid
graph LR
    subgraph "Intensity Calibration"
        TRADE["last_trades(0)<br/>Market trade arrivals"]
        DEPTH_RECORDS["arrival_depth[]<br/>Record depths"]
        REGRESSION["Linear Regression<br/>Calibrate A and k"]
        VOLATILITY["Volatility Calculation<br/>np.nanstd(mid_price_chg)"]
    end
    
    subgraph "Pricing Logic"
        C_COEFF["compute_coeff()<br/>Calculate c1 and c2"]
        H_SPREAD["half_spread<br/>= c1 + 0.5*delta*c2*vol"]
        SKEW["skew<br/>= c2 * vol * adj"]
        QUOTE["Quotes<br/>bid = mid - (hs + skew*pos)<br/>ask = mid + (hs - skew*pos)"]
    end
    
    TRADE --> DEPTH_RECORDS
    DEPTH_RECORDS --> REGRESSION
    REGRESSION --> C_COEFF
    VOLATILITY --> C_COEFF
    C_COEFF --> H_SPREAD
    C_COEFF --> SKEW
    H_SPREAD --> QUOTE
    SKEW --> QUOTE
    
    style C_COEFF fill:#f9f9f9
    style QUOTE fill:#f0f0f0
```

**Diagram: GLFT Model Implementation Flow**

This pattern calibrates trading intensity from market trades and adjusts the spread and skew dynamically based on current volatility and inventory.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:106-218](), [examples/Impact of Order Latency.ipynb:44-84]()

---

## Order Management Loop Structure

```mermaid
graph TB
    START["Loop Start<br/>hbt.elapse(interval)"]
    CLEAR["clear_inactive_orders(asset_no)<br/>Remove filled/cancelled"]
    
    CALC["Calculate Prices<br/>bid_price_tick<br/>ask_price_tick"]
    
    ITERATE["Iterate Existing Orders<br/>orders = hbt.orders(asset_no)<br/>order_values = orders.values()"]
    
    CHECK_SIDE{"order.side"}
    
    BUY_LOGIC["Buy Order Logic<br/>Check if order_id in new_grid<br/>Mark update_bid = False if exists"]
    
    SELL_LOGIC["Sell Order Logic<br/>Check if order_id in new_grid<br/>Mark update_ask = False if exists"]
    
    CANCEL{"Needs cancel?<br/>order.cancellable AND<br/>order_id NOT in new_grid"}
    
    CANCEL_CALL["hbt.cancel(asset_no, order.order_id, False)"]
    
    SUBMIT_BID{"new_bid NOT in orders"}
    SUBMIT_ASK{"new_ask NOT in orders"}
    
    SUBMIT_BID_CALL["hbt.submit_buy_order(asset_no, id, px, qty, GTX, LIMIT, False)"]
    
    SUBMIT_ASK_CALL["hbt.submit_sell_order(asset_no, id, px, qty, GTX, LIMIT, False)"]
    
    NEXT["Next Iteration<br/>Continue loop"]
    
    START --> CLEAR
    CLEAR --> CALC
    CALC --> ITERATE
    ITERATE --> CHECK_SIDE
    
    CHECK_SIDE -->|"BUY"| BUY_LOGIC
    CHECK_SIDE -->|"SELL"| SELL_LOGIC
    
    BUY_LOGIC --> CANCEL
    SELL_LOGIC --> CANCEL
    
    CANCEL -->|"Yes"| CANCEL_CALL
    CANCEL -->|"No"| ITERATE
    CANCEL_CALL --> ITERATE
    
    ITERATE -->|"All processed"| SUBMIT_BID
    
    SUBMIT_BID -->|"Yes"| SUBMIT_BID_CALL
    SUBMIT_BID -->|"No"| SUBMIT_ASK
    SUBMIT_BID_CALL --> SUBMIT_ASK
    
    SUBMIT_ASK -->|"Yes"| SUBMIT_ASK_CALL
    SUBMIT_ASK -->|"No"| NEXT
    SUBMIT_ASK_CALL --> NEXT
    NEXT --> START
    
    style ITERATE fill:#f9f9f9
```

**Diagram: Grid Trading Order Management Flow**

The grid trading loop focuses on aligning working orders with a target price grid, canceling orders that fall outside the grid and submitting new ones to fill gaps.

Sources: [examples/High-Frequency Grid Trading.ipynb:51-118]()

---

## Strategy Examples Available

The framework provides extensive tutorial examples demonstrating these patterns:

| Tutorial | Strategy Type | Key Techniques |
|----------|---------------|----------------|
| [Basic Market Making](#5.1) | Basic market making | Simple BBO printing and order submission |
| [Grid Trading](#5.2) | Grid-based | Multiple price levels, fixed intervals |
| [GLFT Market Making](#5.3) | GLFT theoretical model | Trading intensity calibration, dynamic skew |
| [Multi-Asset Trading](#5.4) | Multi-asset | Order quantity normalization across assets |
| [Order Book Imbalance Alpha](#5.5) | Alpha integration | Standardized imbalance from market depth |
| [APT-Based Market Making](#5.6) | Factor-based pricing | Arbitrage pricing theory using spot-futures basis |
| [Data Fusion Techniques](#5.7) | Data fusion | Combining L1 BBO and L2 depth streams |
| [Accelerated Backtesting](#7.2) | Performance optimization | Precomputed fill conditions, no queue modeling |
| [Latency Impact Analysis](#7.3) | Risk analysis | Measuring strategy sensitivity to order latency |

Sources: [examples/Getting Started.ipynb](), [examples/High-Frequency Grid Trading.ipynb](), [examples/GLFT Market Making Model and Grid Trading.ipynb](), [examples/Making Multiple Markets.ipynb](), [examples/Market Making with Alpha - Order Book Imbalance.ipynb](), [examples/Market Making with Alpha - APT.ipynb](), [examples/Fusing Depth Data.ipynb](), [examples/Accelerated Backtesting.ipynb](), [examples/Impact of Order Latency.ipynb]()

---

## Key Implementation Considerations

### Order ID Management
- Use unique order IDs per order.
- A common pattern is using the price in ticks as the `order_id` for grid strategies [examples/High-Frequency Grid Trading.ipynb:79-80]().

### Position Limits
- Define `max_position` to prevent inventory blowup.
- Check current position before submitting new orders [examples/High-Frequency Grid Trading.ipynb:75-86]().

### Market Depth Implementation
- Select the appropriate market depth model (e.g., `ROIVectorMarketDepthBacktest` for strategies accessing a range of ticks) to optimize performance [examples/Fusing Depth Data.ipynb:189-189]().

### Floating Point Errors
- Prices are often 32-bit or 64-bit floats; be careful with equality checks. Rounding based on `tick_size` is recommended [examples/Getting Started.ipynb:128-128]().

Sources: [examples/High-Frequency Grid Trading.ipynb:42-118](), [examples/Getting Started.ipynb:31-48](), [examples/Fusing Depth Data.ipynb:110-151]()

---

