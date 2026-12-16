<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 8 Order Execution & Simulation · fetched 2026-11-12 -->

# Order Execution & Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py](rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py](rqalpha/mod/rqalpha_mod_sys_simulation/mod.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



This document details RQAlpha's order execution and simulation system, which is responsible for processing trading orders and simulating market behavior during backtesting. The system handles order matching, price determination, slippage, and volume limitations to provide realistic simulation of market mechanics.

This page focuses on the execution engine and simulation mechanisms. For information about order creation and portfolio management, see [Account & Portfolio System](#5), and for performance analysis of trades, see [Performance Analysis](#7).

## System Overview

The order execution system in RQAlpha is primarily implemented as a mod (module) called `rqalpha_mod_sys_simulation`. This system is responsible for:

1. Simulating market behavior during backtests
2. Processing orders based on configurable matching rules
3. Applying realistic constraints like slippage and volume limitations
4. Generating trade events based on matched orders

The system supports different backtest frequencies (tick, 1m, 1d) and offers various matching methods to simulate different market conditions.

```mermaid
flowchart TD
    subgraph "Strategy Layer"
        Strategy["User Strategy"]
    end

    subgraph "Order Processing"
        Broker["Simulation Broker"]
        Matchers["Order Matchers"]
        SlippageModel["Slippage Model"]
    end

    subgraph "Event System"
        EventSource["Simulation Event Source"]
        EventBus["Event Bus"]
    end

    Strategy -->|"submit_order()"| Broker
    EventSource -->|"publishes events"| EventBus
    EventBus -->|"triggers"| Broker
    Broker -->|"routes to"| Matchers
    Matchers -->|"applies"| SlippageModel
    Matchers -->|"publishes TRADE events"| EventBus
    EventBus -->|"notifies"| Strategy
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py]()

## Broker Implementation

RQAlpha provides two types of brokers for simulation:

1. **SimulationBroker**: Fully simulates order execution with matching, slippage, etc.
2. **SignalBroker**: Simplified broker that converts orders directly to trades (skips matching)

### SimulationBroker

The `SimulationBroker` is the primary broker for backtesting. It:

- Manages pending orders
- Routes orders to appropriate matchers based on instrument type
- Processes events like ticks and bars to trigger matching
- Handles order cancellations

```mermaid
classDiagram
    class AbstractBroker {
        <<interface>>
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
    }
    
    class SimulationBroker {
        -_open_orders: List
        -_open_auction_orders: List
        -_matchers: Dict
        -_match_immediately: bool
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
        +before_trading()
        +after_trading()
        +on_bar(event)
        +on_tick(event)
        -_match()
    }
    
    class SignalBroker {
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
        -_match()
    }
    
    AbstractBroker <|-- SimulationBroker
    AbstractBroker <|-- SignalBroker
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:36-186](), [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:35-129]()

When an order is submitted, the broker:

1. Validates the order
2. Adds it to open orders
3. Publishes an order creation event
4. Triggers matching immediately if configured to do so

The broker handles different types of orders based on the execution phase:
- Normal orders are added to `_open_orders`
- Open auction orders are added to `_open_auction_orders`
- Exercise orders are added to `_open_exercise_orders`

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:105-122]()

## Order Matching

The matching process is handled by different matcher implementations:

1. **DefaultBarMatcher**: Used for daily and minute bar data
2. **DefaultTickMatcher**: Used for tick data
3. **CounterPartyOfferMatcher**: Specialized matcher that simulates order book matching

### Matching Flow

The order matching process follows these general steps:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker as SimulationBroker
    participant Matcher as OrderMatcher
    participant EventBus
    participant Account

    Strategy->>Broker: submit_order(order)
    Broker->>EventBus: publish(ORDER_PENDING_NEW)
    Broker->>Broker: add to open_orders
    Broker->>EventBus: publish(ORDER_CREATION_PASS)
    
    alt match_immediately
        Broker->>Matcher: match(account, order)
        Matcher->>Matcher: determine_price()
        Matcher->>Matcher: apply_constraints()
        Matcher->>Account: calculate_commission()
        Matcher->>Order: fill(trade)
        Matcher->>EventBus: publish(TRADE)
    end
    
    EventBus->>Broker: BAR or TICK event
    Broker->>Matcher: update(event)
    Broker->>Matcher: match(account, order)
    Matcher->>Matcher: determine_price()
    Matcher->>Matcher: apply_constraints()
    Matcher->>Account: calculate_commission()
    Matcher->>Order: fill(trade)
    Matcher->>EventBus: publish(TRADE)
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:42-244](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:245-501]()

### Matching Types

RQAlpha supports multiple matching types to simulate different market conditions:

| Matching Type | Description | Applicable Frequencies |
|---------------|-------------|------------------------|
| `current_bar` | Uses current bar's closing price | Daily, Minute |
| `next_bar` | Uses next bar's opening price | Minute |
| `vwap` | Uses volume-weighted average price | Daily, Minute |
| `last` | Uses latest tick price | Tick |
| `best_own` | Uses best price on own side (bid for buy, ask for sell) | Tick |
| `best_counterparty` | Uses best price on counterparty side (ask for buy, bid for sell) | Tick |
| `counterparty_offer` | Progressive matching through order book levels | Tick |

The matching type is set in the configuration and determines the price at which orders are matched:

```mermaid
flowchart TD
    subgraph "Bar-based Matching"
        CB["current_bar"]
        NB["next_bar"]
        VWAP["vwap"]
    end

    subgraph "Tick-based Matching"
        LAST["last"]
        BO["best_own"]
        BC["best_counterparty"]
        CO["counterparty_offer"]
    end

    MT["Matching Type"] --> CB
    MT --> NB
    MT --> VWAP
    MT --> LAST
    MT --> BO
    MT --> BC
    MT --> CO

    CB -->|"Uses"| CurrentClose["Current Bar Close Price"]
    NB -->|"Uses"| NextOpen["Next Bar Open Price"]
    VWAP -->|"Uses"| VWAPCalc["Bar Turnover / Volume"]
    LAST -->|"Uses"| LastPrice["Latest Tick Price"]
    BO -->|"Uses"| BestOwn["Bid for Buy, Ask for Sell"]
    BC -->|"Uses"| BestCounter["Ask for Buy, Bid for Sell"]
    CO -->|"Uses"| MultiLevel["Level-by-Level Order Book"]
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-47](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:82-110]()

## Matching Constraints

The simulation applies various constraints to make the backtest more realistic:

### Price Limits

When enabled (`price_limit: True`), orders won't be filled if:
- For limit buy orders: the matching price is at or above the upper price limit
- For limit sell orders: the matching price is at or below the lower price limit
- For market orders: if the price hits the limit, the order is rejected

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:143-161](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:373-410]()

### Volume Limits

When enabled (`volume_limit: True`), orders are constrained by the trading volume:
- Each bar/tick has a maximum tradable volume (`volume_percent` of total volume)
- Orders exceeding this limit are partially filled or rejected (for market orders)
- This simulates the limited liquidity in real markets

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:170-192](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:412-452]()

### Liquidity Constraint

For tick-based backtesting, the `liquidity_limit` option prevents matching when there's no counterparty liquidity available:
- Buy orders can't be filled if there are no ask prices
- Sell orders can't be filled if there are no bid prices

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:379-383](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:398-410]()

### Inactive Security Constraint

When enabled (`inactive_limit: True`), orders for securities with no volume in the current bar will be canceled or not filled:

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:163-168]()

## Slippage Simulation

Slippage models simulate the price difference between expected execution price and actual fill price:

```mermaid
flowchart TD
    subgraph "Slippage Models"
        PRS["PriceRatioSlippage"]
        TSS["TickSizeSlippage"]
        Custom["Custom Slippage Model"]
    end

    SM["SlippageDecider"] --> PRS
    SM --> TSS
    SM --> Custom

    PRS -->|"Adjusts price by percentage"| Price
    TSS -->|"Adjusts price by tick count"| Price
    Custom -->|"Custom logic"| Price

    Price -->|"Affects"| Trade
```

The slippage setting affects how much the execution price deviates from the theoretical price:
- `PriceRatioSlippage`: Adjusts price by a percentage
- `TickSizeSlippage`: Adjusts price by a number of ticks
- Custom models can be implemented and configured

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:37-43](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:198](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:362]()

## Event-Driven Simulation

The order execution system is driven by the event system:

```mermaid
sequenceDiagram
    participant EventSource as SimulationEventSource
    participant EventBus
    participant Broker as SimulationBroker
    participant Matcher
    participant Strategy

    EventSource->>EventBus: BEFORE_TRADING
    EventBus->>Broker: BEFORE_TRADING
    Broker->>Strategy: before_trading()
    
    EventSource->>EventBus: BAR/TICK
    EventBus->>Broker: BAR/TICK
    Broker->>Matcher: update(event)
    Broker->>Matcher: match()
    Matcher->>EventBus: TRADE
    EventBus->>Strategy: handle_bar()/handle_tick()
    
    EventSource->>EventBus: AFTER_TRADING
    EventBus->>Broker: AFTER_TRADING
    Broker->>Broker: clear open orders
    Broker->>Strategy: after_trading()
```

### Event Source

The `SimulationEventSource` generates trading events based on the backtest configuration:
- For daily data: BEFORE_TRADING, OPEN_AUCTION, BAR, AFTER_TRADING events for each day
- For minute data: BEFORE_TRADING, OPEN_AUCTION, BAR (for each minute), AFTER_TRADING
- For tick data: BEFORE_TRADING, TICK (for each tick), AFTER_TRADING

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:29-202]()

### Event Processing

1. The broker subscribes to relevant events (BEFORE_TRADING, BAR, TICK, AFTER_TRADING)
2. When these events occur, the broker updates matchers and triggers matching
3. Events like TRADE are published when orders are filled
4. The broker cleans up orders at appropriate times (e.g., after trading)

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:55-62](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:138-182]()

## Configuration Options

The order execution and simulation system is highly configurable:

| Option | Description | Default |
|--------|-------------|---------|
| `signal` | Skip matching and convert orders directly to trades | False |
| `matching_type` | Method used for price matching | Depends on frequency |
| `price_limit` | Enforce price limits for orders | True |
| `liquidity_limit` | Prevent matching when no liquidity | False |
| `volume_limit` | Limit order size based on volume | True |
| `volume_percent` | Percentage of volume available for orders | 0.25 |
| `slippage_model` | Model used for slippage calculation | "PriceRatioSlippage" |
| `slippage` | Amount of slippage to apply | 0 |
| `inactive_limit` | Prevent trading when no volume | True |

These options can be set in the configuration file or via command-line arguments:

```
rqalpha run -f strategy.py --signal True --matching-type current_bar --slippage 0.001
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-47](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:62-111]()

## Signal Mode

RQAlpha provides a simplified "signal mode" for backtesting, which bypasses the matching process:

- When `signal: True` is set, the `SignalBroker` is used instead of `SimulationBroker`
- Orders are immediately converted to trades without going through matching
- Still applies slippage and price limit checks
- Useful for strategies that focus on signals rather than execution details

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:35-129](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:65-68]()

## System Architecture and Components

The following diagram shows the relationships between key components in the order execution system:

```mermaid
classDiagram
    class Environment {
        +broker
        +event_bus
        +price_board
        +set_broker()
        +set_event_source()
    }
    
    class AbstractBroker {
        <<interface>>
        +submit_order()
        +cancel_order()
        +get_open_orders()
    }
    
    class SimulationBroker {
        -_matchers
        -_open_orders
        +register_matcher()
        +on_bar()
        +on_tick()
        -_match()
    }
    
    class AbstractMatcher {
        <<interface>>
        +match()
        +update()
    }
    
    class DefaultBarMatcher {
        -_slippage_decider
        -_turnover
        -_volume_percent
        +match()
        +update()
    }
    
    class DefaultTickMatcher {
        -_slippage_decider
        -_turnover
        -_volume_percent
        +match()
        +update()
    }
    
    class CounterPartyOfferMatcher {
        -_a_volume
        -_b_volume
        -_a_price
        -_b_price
        +match()
        +update()
    }
    
    class SimulationEventSource {
        +events()
        -_get_trading_minutes()
    }
    
    Environment "1" --> "1" AbstractBroker
    AbstractBroker <|-- SimulationBroker
    AbstractMatcher <|-- DefaultBarMatcher
    AbstractMatcher <|-- DefaultTickMatcher
    DefaultTickMatcher <|-- CounterPartyOfferMatcher
    SimulationBroker "1" --> "*" AbstractMatcher
    Environment "1" --> "1" SimulationEventSource
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:36-186](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:33-664](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:29-202]()

## Order Execution Flow

The complete order execution flow is illustrated below:

```mermaid
flowchart TD
    subgraph "Order Creation"
        Strategy["User Strategy"] -->|"submit_order()"| Broker["SimulationBroker"]
        Broker -->|"validate"| Order["Order"]
        Broker -->|"publish"| CreationEvent["ORDER_CREATION_PASS Event"]
    end

    subgraph "Order Matching"
        EventBus["Event Bus"] -->|"BAR/TICK event"| Broker
        Broker -->|"match()"| Matcher["Appropriate Matcher"]
        Matcher -->|"get_deal_price()"| Price["Determine Price"]
        Price -->|"based on"| MatchingType["Matching Type"]
        Matcher -->|"apply"| Constraints["Constraints"]
        Constraints -->|"check"| PriceLimit["Price Limits"]
        Constraints -->|"check"| VolumeLimit["Volume Limits"]
        Constraints -->|"check"| InactiveLimit["Inactive Security"]
        Constraints -->|"check"| LiquidityLimit["Liquidity Limit"]
        Matcher -->|"apply"| Slippage["Slippage Model"]
        Matcher -->|"create"| Trade["Trade"]
        Matcher -->|"fill"| Order
        Matcher -->|"publish"| TradeEvent["TRADE Event"]
    end

    subgraph "Order Cleanup"
        EventBus -->|"AFTER_TRADING"| Broker
        Broker -->|"clear"| OpenOrders["Open Orders"]
    end

    Order -->|"status update"| EventBus
    TradeEvent -->|"notify"| Strategy
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:105-122](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:107-227](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:321-495]()

## Conclusion

The order execution and simulation system in RQAlpha provides a flexible and realistic way to simulate trading in backtests. By configuring the matching type, slippage, and various constraints, users can create simulations that closely match real-world trading conditions.

For more detailed information about specific components:
- See [Simulation Broker](#6.1) for details on the broker implementation
- See [Event System](#6.2) for more about the event-driven architecture

---

