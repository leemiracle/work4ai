<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page Risk Manager (trader-risk) · fetched 2026-11-12 -->

# Risk Manager (trader-risk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-risk/orders-reel.json](tests/fixtures/trader-risk/orders-reel.json)
- [tests/fixtures/trader-risk/orders-tsla.json](tests/fixtures/trader-risk/orders-tsla.json)
- [trader-risk/SKILL.md](trader-risk/SKILL.md)
- [trader-risk/check.py](trader-risk/check.py)

</details>



## Purpose and Scope

The Risk Manager (`trader-risk`) functions as the gatekeeper between order proposals (`trader/orders.json`) and the broker execution layer (`trader-broker`). It evaluates every proposed trade against account constraints, risk parameters, and market schedules defined in `trader/config.json` and portfolio states [trader-risk/SKILL.md:23-28](). A `BLOCK` verdict is terminal for that specific order proposal: it prevents the order from being presented to the user for confirmation and blocks it from reaching the broker [trader-risk/SKILL.md:23-25](). 

This leaf page documents the `check.py` implementation, rule validation hierarchy, entry-versus-exit handling, Pattern Day Trader (PDT) guard logic, timezone/calendar calculations, and validation fixtures.

Sources: [trader-risk/SKILL.md:1-28](), [trader-risk/check.py:1-60]()

---

## Core Architecture and Data Flow

The risk management pipeline reads proposed state artifacts and evaluates them sequentially. Orders are checked in file order as if each passed order had filled sequentially, ensuring cumulative batch limits are enforced properly [trader-risk/SKILL.md:59-60]().

```mermaid
graph TD
    subgraph "Proposal Artifacts"
        O["orders.json"]
        C["config.json"]
        P["portfolio.json"]
        Pr["prices.json"]
        Sb["state/broker.json"]
    end

    subgraph "Code Entity Space"
        CP["check.py main()"]
        ER["check_entry() / check_exit()"]
        RC["Rule Validators"]
    end

    subgraph "Output Artifacts"
        SR["state/risk.json"]
    end

    O --> CP
    C --> CP
    P --> CP
    Pr --> CP
    Sb --> CP
    CP --> ER
    ER --> RC
    RC --> SR
```
*Figure 1: Data flow from raw trader artifacts through `check.py` rule evaluation to `state/risk.json`.*

Sources: [trader-risk/SKILL.md:38-48](), [trader-risk/check.py:1-15]()

---

## Rule Validation Matrix

The risk engine classifies operations into **entries** (opening or adding to a position) and **exits** (reducing an existing position) [trader-risk/SKILL.md:51-56](). Exits are validated exclusively for format, asset class, and short-sale limits to ensure exiting a position is never blocked by day limits or trading windows [trader-risk/SKILL.md:52-56](). Entries undergo comprehensive rule checks.

| Check Category | Target | Blocking Condition / Rule Evaluation |
| --- | --- | --- |
| `format` | All Orders | Missing symbol/side, conflicting `qty`/`notional` attributes, non-market/non-day notional orders, limit orders without limit prices, or malformed bracket legs [trader-risk/SKILL.md:64](). |
| `asset` | All Orders | OCC option symbols when `allow_options` is false, cryptocurrencies, or non-US equity/ETF tickers [trader-risk/SKILL.md:65](). |
| `short` | All Orders | Selling short when holdings are insufficient and `allow_short` is false [trader-risk/SKILL.md:66](). |
| `blocked` | Entries | Ticker matching items in the `blocked` configuration list [trader-risk/SKILL.md:67](). |
| `size` | Entries | Order value below `min_order_usd` or exceeding `max_order_usd` [trader-risk/SKILL.md:68](). |
| `position` | Entries | Resulting position size exceeding `max_position_pct` of total account value [trader-risk/SKILL.md:69](). |
| `cash` | Entries | Buy orders breaching the cash buffer requirement or necessitating margin when `allow_margin` is false [trader-risk/SKILL.md:70](). |
| `stop` | Entries | Missing stop orders when `require_stop` is true (evaluated via bracket parameters or plan definitions), or stop prices placed on the incorrect side of the entry [trader-risk/SKILL.md:71](). |
| `loss` | Entries | Calculated risk (`qty` $\times$ `entry` - `stop`) exceeding `max_loss_per_trade_usd` [trader-risk/SKILL.md:72](). |
| `reward:risk` | Entries | Risk-reward ratio (`target` - `entry`) / (`entry` - `stop`) falling below `min_reward_risk` [trader-risk/SKILL.md:73](). |
| `daily loss` | Entries | Cumulative max losses of today's executed entries plus the candidate exceeding `max_daily_loss_usd` [trader-risk/SKILL.md:74](). |
| `trades` | Entries | Count of placed entries today meeting or exceeding `max_trades_per_day` [trader-risk/SKILL.md:75](). |
| `window` | Entries | Current New York time falling outside `no_entries_before` and `no_entries_after` boundaries, or market closure (weekends, holidays, early closes) [trader-risk/SKILL.md:76](). |
| `pdt` | Entries | Accumulating $\ge 3$ day trades within the trailing 5 business days while `pdt_guard` is enabled [trader-risk/SKILL.md:77](). |
| `duplicate` | Entries | Duplicate symbol/side combinations within the batch or already logged as placed today [trader-risk/SKILL.md:78](). |
| `daily limit` | Entries | Total daily orders meeting or exceeding `max_orders_per_day` [trader-risk/SKILL.md:79](). |

Sources: [trader-risk/SKILL.md:51-80](), [trader-risk/check.py:21-56]()

---

## Risk Measurement and Entry Price Determination

For risk calculations involving market orders, `check.py` establishes the reference entry price by taking the **higher** of the order plan's specified entry and a fresh price retrieved from `trader/prices.json` (provided the price timestamp is within 15 minutes) [trader-risk/SKILL.md:84-87](). This prevents stale plans from understating risk if the underlying asset's price has run up [trader-risk/SKILL.md:85-87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        SF["Stale Plan Entry"]
        FP["Fresh Price Feed"]
    end

    subgraph "Code Entity Space"
        CH["check.py: get_entry_price()"]
        MX["max(plan_entry, fresh_price)"]
        LK["Risk Calculation (qty * (entry - stop))"]
    end

    SF --> CH
    FP --> CH
    CH --> MX
    MX --> LK
```
*Figure 2: Mapping natural language price freshness constraints to `check.py` entry valuation logic.*

Sources: [trader-risk/SKILL.md:84-87](), [trader-risk/check.py:41-45]()

---

## Time, Calendar, and PDT Guard Implementation

`check.py` computes market hours and calendar restrictions entirely in New York time without relying on local machine timezone files [trader-risk/SKILL.md:91-93](). 

- **Daylight Saving Time**: Automatically shifts UTC offsets between `-4` (EDT) and `-5` (EST) based on US rule changes (second Sunday in November and first Sunday in March) [trader-risk/check.py:139-145]().
- **Holidays & Early Closes**: Pre-programmed dictionary lookups for NYSE holidays and 1:00 PM ET early closures (such as Christmas Eve and the day after Thanksgiving) [trader-risk/check.py:94-120]().
- **PDT Guard**: FINRA Regulatory Notice 26-10 (effective June 4, 2026) adjusted pattern day trader rules, but legacy broker enforcement can be mirrored by toggling `"pdt_guard": true` in configuration to track 5-day rolling windows of same-day round trips [trader-risk/SKILL.md:94-99]().

Sources: [trader-risk/SKILL.md:91-99](), [trader-risk/check.py:94-145]()

---

## Order Validation Fixtures

Test fixtures validate rule enforcement under deterministic payloads. For example, `orders-tsla.json` models a single TSLA opening-range breakout bracket order [tests/fixtures/trader-risk/orders-tsla.json:1-31]().

```json
{
  "created_by": "trader-budget",
  "status": "proposed",
  "orders": [
    {
      "symbol": "TSLA",
      "side": "buy",
      "qty": "8",
      "type": "market",
      "order_class": "bracket",
      "take_profit_limit_price": "370.04",
      "stop_loss_stop_price": "358.32"
    }
  ]
}
```

Batch proposals such as `orders-reel.json` test multi-order portfolio allocations across AAPL, AXP, GOOGL, KO, and BAC to verify sequential portfolio constraints and position caps [tests/fixtures/trader-risk/orders-reel.json:1-41]().

Sources: [tests/fixtures/trader-risk/orders-tsla.json:1-31](), [tests/fixtures/trader-risk/orders-reel.json:1-41]()

---

