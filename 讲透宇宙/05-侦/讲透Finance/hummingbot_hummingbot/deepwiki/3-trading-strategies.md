<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 3 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/gateway/common_types.py](hummingbot/connector/gateway/common_types.py)
- [hummingbot/core/utils/fixed_rate_source.py](hummingbot/core/utils/fixed_rate_source.py)
- [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py](hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx)
- [hummingbot/strategy/amm_arb/amm_arb.py](hummingbot/strategy/amm_arb/amm_arb.py)
- [hummingbot/strategy/amm_arb/amm_arb_config_map.py](hummingbot/strategy/amm_arb/amm_arb_config_map.py)
- [hummingbot/strategy/amm_arb/data_types.py](hummingbot/strategy/amm_arb/data_types.py)
- [hummingbot/strategy/amm_arb/start.py](hummingbot/strategy/amm_arb/start.py)
- [hummingbot/strategy/amm_arb/utils.py](hummingbot/strategy/amm_arb/utils.py)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx)
- [hummingbot/strategy/avellaneda_market_making/start.py](hummingbot/strategy/avellaneda_market_making/start.py)
- [hummingbot/strategy/conditional_execution_state.py](hummingbot/strategy/conditional_execution_state.py)
- [hummingbot/strategy/data_types.py](hummingbot/strategy/data_types.py)
- [hummingbot/strategy/hanging_orders_tracker.py](hummingbot/strategy/hanging_orders_tracker.py)
- [hummingbot/strategy/pure_market_making/moving_price_band.py](hummingbot/strategy/pure_market_making/moving_price_band.py)
- [hummingbot/strategy/pure_market_making/pure_market_making.pxd](hummingbot/strategy/pure_market_making/pure_market_making.pxd)
- [hummingbot/strategy/pure_market_making/pure_market_making.pyx](hummingbot/strategy/pure_market_making/pure_market_making.pyx)
- [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py](hummingbot/strategy/pure_market_making/pure_market_making_config_map.py)
- [hummingbot/strategy/pure_market_making/start.py](hummingbot/strategy/pure_market_making/start.py)
- [hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml](hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml)
- [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml](hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml)
- [test/hummingbot/client/config/test_config_validators.py](test/hummingbot/client/config/test_config_validators.py)
- [test/hummingbot/core/utils/test_fixed_rate_source.py](test/hummingbot/core/utils/test_fixed_rate_source.py)
- [test/hummingbot/strategy/amm_arb/test_data_types.py](test/hummingbot/strategy/amm_arb/test_data_types.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py)
- [test/hummingbot/strategy/pure_market_making/test_moving_price_band.py](test/hummingbot/strategy/pure_market_making/test_moving_price_band.py)
- [test/hummingbot/strategy/test_conditional_execution_state.py](test/hummingbot/strategy/test_conditional_execution_state.py)
- [test/hummingbot/strategy/test_hanging_orders_tracker.py](test/hummingbot/strategy/test_hanging_orders_tracker.py)
- [test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py](test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py)

</details>



This page introduces the built-in trading strategies included in Hummingbot, covering their categories, shared infrastructure, and high-level behavioral descriptions. It is scoped to the strategy layer — the code that decides *what* to trade and *when*.

For the V1 strategy execution framework (`StrategyBase`, `OrderTracker`, tick model), see [Strategy Framework](#2.4).
For the V2 controller-executor framework, see [Strategy V2 Framework](#2.5).
For the Gateway-based DeFi connectors used by AMM strategies, see [Gateway System](#5).
For individual strategy deep-dives, see the sibling pages: [Pure Market Making](#3.1), [Cross Exchange Market Making](#3.2), [Perpetual Market Making](#3.3), [Avellaneda Market Making](#3.4), [AMM Arbitrage](#3.5), [V2 Controllers and Scripts](#3.6), and [Additional Strategies](#3.7).

---

## Strategy Categories

Hummingbot ships with strategies that fall into three broad categories:

| Category | Strategies | Primary Connectors |
|---|---|---|
| Single-venue market making | Pure Market Making, Avellaneda Market Making, Perpetual Market Making | Spot or derivative exchange |
| Cross-venue market making | Cross Exchange Market Making | Two spot exchanges (maker + taker) |
| Arbitrage | AMM Arbitrage | CEX + AMM/DEX via Gateway |

All strategies in the repository live under `hummingbot/strategy/`. Each strategy subdirectory follows a consistent layout:

```
hummingbot/strategy/<name>/
├── __init__.py
├── <name>.pyx          # Cython strategy implementation
├── <name>.pxd          # Cython declarations
├── <name>_config_map.py  or  <name>_config_map_pydantic.py
├── start.py            # wires config values to strategy.init_params()
└── data_types.py       # proposal/state data structures
```

Sources: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1-30](), [hummingbot/strategy/amm_arb/amm_arb.py:1-30](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1-50]()

---

## Strategy Class Hierarchy

**Strategy class relationships:**

```mermaid
classDiagram
    class StrategyBase["StrategyBase (strategy_base.pyx)"] {
        <<Cython>>
        +c_tick(timestamp)
        +c_start(clock, timestamp)
        +c_stop(clock)
        +buy_with_specific_market()
        +sell_with_specific_market()
    }
    class StrategyPyBase["StrategyPyBase (strategy_py_base.py)"] {
        <<Python>>
        +tick(timestamp)
        +start(clock, timestamp)
    }
    class PureMarketMakingStrategy["PureMarketMakingStrategy (pure_market_making.pyx)"] {
        +init_params(market_info, bid_spread, ask_spread, ...)
        +c_tick(timestamp)
        +c_create_base_proposal()
        +c_apply_order_price_modifiers()
        +c_apply_order_size_modifiers()
    }
    class AvellanedaMarketMakingStrategy["AvellanedaMarketMakingStrategy (avellaneda_market_making.pyx)"] {
        +init_params(config_map, market_info, ...)
        +c_tick(timestamp)
        +c_calculate_reservation_price_and_optimal_spread()
    }
    class AmmArbStrategy["AmmArbStrategy (amm_arb.py)"] {
        +init_params(market_info_1, market_info_2, ...)
        +tick(timestamp)
    }

    StrategyBase <|-- StrategyPyBase
    StrategyBase <|-- PureMarketMakingStrategy
    StrategyBase <|-- AvellanedaMarketMakingStrategy
    StrategyPyBase <|-- AmmArbStrategy
```

Sources: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:38-38](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:60-60](), [hummingbot/strategy/amm_arb/amm_arb.py:36-36]()

---

## Shared Infrastructure

Several components are reused across multiple strategies.

### MarketTradingPairTuple

`MarketTradingPairTuple` ([hummingbot/strategy/market_trading_pair_tuple.py]()) is a named 4-tuple `(market, trading_pair, base_asset, quote_asset)`. Every strategy holds one or more of these to identify what it is trading and on which connector.

### Proposal / PriceSize

`Proposal` and `PriceSize` ([hummingbot/strategy/data_types.py:34-50]()) are the intermediate data structures passed through the strategy's order-generation pipeline each tick:

- `PriceSize(price, size)` — a single order candidate [hummingbot/strategy/data_types.py:11-13]()
- `Proposal(buys: List[PriceSize], sells: List[PriceSize])` — the full set of orders to place [hummingbot/strategy/data_types.py:34-36]()

### HangingOrdersTracker

`HangingOrdersTracker` ([hummingbot/strategy/hanging_orders_tracker.py:44-44]()) is a helper class used by market making strategies to retain orders on one side of the book after the opposite side is filled. It:

- Listens to `MarketEvent.OrderCancelled`, `BuyOrderCompleted`, `SellOrderCompleted` events [hummingbot/strategy/hanging_orders_tracker.py:73-76]()
- Maintains `strategy_current_hanging_orders: Set[HangingOrder]` and `original_orders: Set[LimitOrder]` [hummingbot/strategy/hanging_orders_tracker.py:64-65]()
- Cancels hanging orders that drift more than `hanging_orders_cancel_pct` from the current mid price [hummingbot/strategy/hanging_orders_tracker.py:160-170]()

Sources: [hummingbot/strategy/hanging_orders_tracker.py:44-170](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:115-115](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:89-90]()

---

## Pure Market Making

**Class:** `PureMarketMakingStrategy`
**File:** `hummingbot/strategy/pure_market_making/pure_market_making.pyx`

This strategy maintains bid/ask orders around a reference price on a single exchange. It supports advanced features like inventory skew, hanging orders, and moving price bands.

**Key configuration parameters:**

| Parameter | Type | Description |
|---|---|---|
| `bid_spread` | Decimal | % below reference price for buy orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:98-98]() |
| `ask_spread` | Decimal | % above reference price for sell orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:99-99]() |
| `order_amount` | Decimal | Base asset amount per order [hummingbot/strategy/pure_market_making/pure_market_making.pyx:101-101]() |
| `inventory_skew_enabled` | bool | Skews order sizes to rebalance inventory [hummingbot/strategy/pure_market_making/pure_market_making.pyx:111-111]() |

For details, see [Pure Market Making](#3.1).

---

## Cross Exchange Market Making

**Class:** `CrossExchangeMarketMakingStrategy`
**File:** `hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.pyx`

This strategy places limit orders (maker) on one exchange and hedges fills by placing taker orders on a second exchange. For details, see [Cross Exchange Market Making](#3.2).

---

## Avellaneda Market Making

**Class:** `AvellanedaMarketMakingStrategy`
**File:** `hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx`

An implementation of the Avellaneda-Stoikov model. It uses `InstantVolatilityIndicator` and `TradingIntensityIndicator` to calculate a reservation price and optimal spread based on market volatility and order arrival rates.

**Indicator and Calculation Bridge:**

```mermaid
flowchart TD
    Trade["TradeEvent (OrderBook)"] --> TI["TradingIntensityIndicator (trading_intensity.pyx)"]
    Mid["MidPrice (OrderBook)"] --> IV["InstantVolatilityIndicator (instant_volatility.py)"]
    TI -- "alpha, kappa" --> AMM["AvellanedaMarketMakingStrategy.c_tick()"]
    IV -- "volatility" --> AMM
    AMM --> RP["_reservation_price"]
    AMM --> OS["_optimal_spread"]
    RP & OS --> Proposal["Proposal(buys, sells)"]
```

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:108-120](), [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:28-166]()

For details, see [Avellaneda Market Making](#3.4).

---

## AMM Arbitrage

**Class:** `AmmArbStrategy`
**File:** `hummingbot/strategy/amm_arb/amm_arb.py`

This strategy detects price discrepancies between two connectors and simultaneously submits taker orders when profit exceeds `min_profitability`.

**Data Model Mapping:**

```mermaid
classDiagram
    class ArbProposal["ArbProposal (amm_arb/data_types.py)"] {
        +first_side: ArbProposalSide
        +second_side: ArbProposalSide
        +profit_pct(rate_source, account_for_fee) Decimal
    }
    class ArbProposalSide["ArbProposalSide (amm_arb/data_types.py)"] {
        +market_info: MarketTradingPairTuple
        +is_buy: bool
        +quote_price: Decimal
        +order_price: Decimal
        +amount: Decimal
    }
    class AmmArbStrategy["AmmArbStrategy (amm_arb/amm_arb.py)"] {
        +_market_info_1: MarketTradingPairTuple
        +_market_info_2: MarketTradingPairTuple
        +init_params(market_info_1, market_info_2, ...)
    }
    AmmArbStrategy --> ArbProposal : "generates"
    ArbProposal *-- ArbProposalSide : "contains"
```

Sources: [hummingbot/strategy/amm_arb/data_types.py:21-170](), [hummingbot/strategy/amm_arb/amm_arb.py:36-118]()

For details, see [AMM Arbitrage](#3.5).

---

## Strategy Launch Flow

Each strategy's `start.py` is an async function that reads configuration and initializes the strategy instance.

```mermaid
sequenceDiagram
    participant App as "HummingbotApplication"
    participant Start as "pure_market_making/start.py"
    participant Strategy as "PureMarketMakingStrategy"
    participant Connector as "ExchangeBase"

    App->>Start: "start(self)"
    Start->>App: "initialize_markets(market_names)"
    App->>Connector: "connect and subscribe"
    Start->>Strategy: "PureMarketMakingStrategy()"
    Start->>Strategy: "init_params(market_info, ...)"
    Start->>App: "self.strategy = strategy"
    App->>Strategy: "clock.add_iterator(strategy)"
    loop "every tick"
        App->>Strategy: "c_tick(timestamp)"
    end
```

Sources: [hummingbot/strategy/pure_market_making/start.py:14-144](), [hummingbot/strategy/amm_arb/start.py:11-64]()

---

## Config File Templates

Strategies use YAML templates to populate configuration maps on startup.

| Strategy | Template file |
|---|---|
| Pure Market Making | `conf_pure_market_making_strategy_TEMPLATE.yml` |
| AMM Arbitrage | `conf_amm_arb_strategy_TEMPLATE.yml` |

Sources: [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml:1-148](), [hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml:1-59]()

---

