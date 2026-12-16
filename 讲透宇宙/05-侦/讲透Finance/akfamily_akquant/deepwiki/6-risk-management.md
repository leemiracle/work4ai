<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 6 Risk Management · fetched 2026-11-12 -->

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/risk/common.rs](src/risk/common.rs)
- [src/risk/futures.rs](src/risk/futures.rs)
- [src/risk/manager.rs](src/risk/manager.rs)
- [src/risk/mod.rs](src/risk/mod.rs)
- [src/risk/portfolio.rs](src/risk/portfolio.rs)
- [src/risk/rule.rs](src/risk/rule.rs)
- [src/risk/stock.rs](src/risk/stock.rs)

</details>



## Purpose and Scope

This page documents the risk management system in AKQuant, including risk control rules, position limits, margin calculations, and market-specific trading constraints. The risk management system validates orders before execution and tracks portfolio margin requirements to prevent over-leveraging and rule violations.

As a parent page, this section provides a high-level overview of risk control structures and delegates detailed implementation specifics to its child pages. For information about order execution and matching, see [Order Management](#5). For portfolio performance metrics, see [Results Analysis](#4.4).

---

## Overview

AKQuant's risk management system operates as a gatekeeper in the event processing pipeline. All trading orders pass through the `RiskManager` before reaching the execution engine, ensuring compliance with configured risk rules and margin requirements.

### Risk Management Architecture

Diagram: Risk Manager Pipeline Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Strategy["Strategy"] --> Engine["Engine Pipeline"]
    end
    subgraph "CodeEntitySpace"
        Engine --> RiskManager["RiskManager<br/>src/risk/manager.rs"]
        RiskManager --> RestrictedList["RestrictedListRule<br/>src/risk/common.rs:41-63"]
        RiskManager --> MaxSize["MaxOrderSizeRule<br/>src/risk/common.rs:65-89"]
        RiskManager --> MaxPos["MaxPositionSizeRule<br/>src/risk/common.rs:125-160"]
        RiskManager --> CashRule["CashMarginRule<br/>src/risk/common.rs:164-221"]
        RiskManager --> StockRule["StockAvailablePositionRule<br/>src/risk/stock.rs:7-53"]
        RiskManager --> FuturesRule["FuturesMarginRule<br/>src/risk/futures.rs:10-96"]
    end
```

**Sources:** [src/risk/manager.rs:26-96](), [src/risk/common.rs:41-221](), [src/risk/stock.rs:7-53](), [src/risk/futures.rs:10-96]()

The risk manager intercepts orders and performs validation checks including:
- Order size and value limits (`MaxOrderSizeRule`, `MaxOrderValueRule`) [src/risk/common.rs:65-123]()
- Position size and percentage limits (`MaxPositionSizeRule`, `MaxPositionPercentRule`) [src/risk/common.rs:125-160](), [src/risk/portfolio.rs:11-78]()
- Restricted instrument lists (`RestrictedListRule`) [src/risk/common.rs:41-63]()
- Cash and margin sufficiency (`CashMarginRule`) [src/risk/common.rs:164-221]()
- Market-specific rules like T+1 available positions (`StockAvailablePositionRule`) [src/risk/stock.rs:7-53]()
- Account-level limits like Max Drawdown and Daily Loss (`MaxDrawdownRule`, `MaxDailyLossRule`) [src/risk/manager.rs:128-146]()

For details, see [RiskConfig and Risk Rules](#6.1).

---

## RiskConfig and Risk Rules

### RiskConfig Structure

The `RiskConfig` class defines all risk control parameters. It is configured at the strategy level and enforced by the Rust `RiskManager` [src/risk/manager.rs:26-28]().

Diagram: Portfolio and Margin Engine Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RiskParam["Risk Configuration"] --> RuleEval["Rule Evaluation"]
    end
    subgraph "CodeEntitySpace"
        RiskParam --> RiskConfig["RiskConfig<br/>src/risk/config.rs"]
        RuleEval --> Manager["RiskManager<br/>src/risk/manager.rs"]
        Manager --> Rules["RiskRule trait<br/>src/risk/rule.rs:52-74"]
    end
```

**Sources:** [src/risk/manager.rs:26-28](), [src/risk/rule.rs:52-74]()

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `active` | `bool` | Enable/disable risk checks globally |
| `safety_margin` | `float` | Multiplier for required margin buffer [src/risk/common.rs:187-199]() |
| `max_order_size` | `float` | Maximum quantity per order [src/risk/common.rs:75]() |
| `max_order_value` | `float` | Maximum notional value per order [src/risk/common.rs:101]() |
| `max_position_size` | `float` | Maximum total units per instrument [src/risk/common.rs:135]() |
| `max_position_pct` | `float` | Max position value as % of total equity [src/risk/portfolio.rs:11-13]() |
| `max_account_drawdown` | `float` | Reject orders if drawdown exceeds threshold [src/risk/manager.rs:128-136]() |
| `max_daily_loss` | `float` | Reject orders if daily loss exceeds limit [src/risk/manager.rs:138-146]() |

**Sources:** [src/risk/manager.rs:103-156](), [src/risk/common.rs:41-221](), [src/risk/portfolio.rs:11-78]()

For details, see [RiskConfig and Risk Rules](#6.1).

---

## Portfolio and Margin Management

### Portfolio Structure and Margin Calculations

The `Portfolio` class tracks cash, positions, and available positions using `rust_decimal::Decimal` to avoid floating-point errors. Required margin is calculated based on the `AssetType` and instrument configuration.

- **Stock/Fund**: Valued at 100% of contract value (`Quantity * Price`) [src/risk/common.rs:223-233]().
- **Futures**: Valued using maintenance ratios and multipliers via `FuturesMarginRule` [src/risk/futures.rs:10-96]().
- **Options**: Evaluated using Greek risk rules and single-leg/ratio margin calculations [src/risk/manager.rs:189-194]().

For details, see [Portfolio, Margin and Settlement](#6.2).

---

## Market Models and Trading Constraints

### T+1 vs T+0 Trading

Trading constraints are enforced based on the instrument type and market model:
- **T+1 (Stocks/Funds)**: Purchases are added to positions immediately but restricted in `available_positions` until settlement. `StockAvailablePositionRule` validates sell orders against available inventory [src/risk/stock.rs:7-53]().
- **T+0 (Futures/Options)**: Assets can be traded within the same session without settlement lockups.

For details, see [Market Models](#6.3).

---

## Child Pages

For more detailed technical documentation, see:
- [RiskConfig and Risk Rules](#6.1) — Detailed parameter definitions and custom rule implementation.
- [Portfolio, Margin and Settlement](#6.2) — Deep dive into the margin calculation engine, equity tracking, and settlement.
- [Market Models](#6.3) — Comparison of market models, broker profiles, and T+1 implementation details.

---

