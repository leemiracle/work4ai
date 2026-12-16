<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Stop Loss, Take Profit & Drawdown Auto-Close · fetched 2026-11-19 -->

# Stop Loss, Take Profit & Drawdown Auto-Close

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/optimize/.gitignore](scripts/optimize/.gitignore)
- [scripts/optimize/extract.py](scripts/optimize/extract.py)
- [scripts/optimize/search.py](scripts/optimize/search.py)
- [scripts/optimize/simulate.py](scripts/optimize/simulate.py)
- [store/position.go](store/position.go)
- [store/position_builder.go](store/position_builder.go)
- [store/position_reconcile.go](store/position_reconcile.go)
- [store/position_reconcile_test.go](store/position_reconcile_test.go)
- [store/strategy_autopilot_migration_test.go](store/strategy_autopilot_migration_test.go)
- [trader/auto_trader_risk.go](trader/auto_trader_risk.go)
- [trader/auto_trader_risk_test.go](trader/auto_trader_risk_test.go)
- [trader/hyperliquid/order_sync.go](trader/hyperliquid/order_sync.go)
- [trader/kucoin/order_sync_test.go](trader/kucoin/order_sync_test.go)
- [web/src/pages/TraderDashboardPage.tsx](web/src/pages/TraderDashboardPage.tsx)
- [web/src/utils/format.ts](web/src/utils/format.ts)

</details>



## Purpose and Scope

This document details how the NOFX trading operating system handles stop-loss (SL), take-profit (TP), and peak-giveback auto-close mechanisms. It covers the lifecycle of risk-mitigation orders, the code-enforced drawdown monitoring system (`trader/auto_trader_risk.go`), position builder and reconciliation workflows (`store/position_builder.go`, `trader/hyperliquid/order_sync.go`), and how strategies validate exit parameters.

For position sizing and leverage restrictions, see [Position Sizing & Leverage Limits](#6.4.1). For entry throttling and safe mode behavior, see [Trade Throttling & Safe Mode](#6.4.3).

---

## Overview & Risk Architecture

Stop-loss and take-profit enforcement in NOFX operates across two layers:

1. **AI-Guided Levels**: The AI decision engine outputs target `StopLoss` and `TakeProfit` price boundaries per position during decision cycles, parsed and validated into `StrategyConfig` structures [store/strategy.go:86-106]().
2. **Code-Enforced Safeguards**: Regardless of AI outputs, background routines and risk engines enforce absolute boundaries, mandatory trailing rules, and price-basis drawdown protection to prevent catastrophic drawdowns [trader/auto_trader_risk.go:13-31]().

Sources: [store/strategy.go:86-106](), [trader/auto_trader_risk.go:13-31]()

---

## SL/TP Lifecycle & Execution Flow

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    state "AIDecision" as AIDecision {
      [*] --> ParseJSON: "AI outputs SL/TP"
      ParseJSON --> ValidateLevels: "ClampLimits()"
    }
    state "ExchangeExecution" as ExchangeExecution {
      CancelOld --> PlaceMarketOrder: "Open Position"
      PlaceMarketOrder --> PlaceConditionalSL: "SetStopLoss()"
      PlaceConditionalSL --> PlaceConditionalTP: "SetTakeProfit()"
    }
    state "MonitoringLoop" as MonitoringLoop {
      Active --> CheckDrawdown: "checkPositionDrawdown()"
      Active --> TrailingAdjust: "Trailing stop update"
    }

    [*] --> AIDecision
    AIDecision --> ExchangeExecution: "Order approved"
    ExchangeExecution --> MonitoringLoop: "Orders active on book"
    MonitoringLoop --> Triggered: "Price hits SL/TP or drawdown giveback"
    Triggered --> PositionClosed: "emergencyClosePosition()"
    PositionClosed --> [*]
```

**Sources:** [trader/auto_trader.go:772](), [trader/auto_trader_risk.go:56-141]()

### Initial Placement Sequence

When an entry signal is validated and executed, the system immediately places protective bracket orders:

```mermaid
sequenceDiagram
    participant AT as "AutoTrader [trader/auto_trader.go]"
    participant AI as "AI Decision Engine [mcp/]"
    participant Trader as "Trader Interface [trader/interface.go]"
    participant Exchange as "Exchange API / DEX"
    
    AI->>AT: "Decision{StopLoss: 95000, TakeProfit: 105000}"
    AT->>Trader: "CancelAllOrders(symbol)"
    Trader->>Exchange: "DELETE /orders (Clear pending)"
    AT->>Trader: "OpenLong(symbol, qty, leverage)"
    Trader->>Exchange: "POST /order (Market fill)"
    Exchange-->>Trader: "Fill confirmed @ 100000"
    AT->>Trader: "SetStopLoss(symbol, side, qty, 95000)"
    Trader->>Exchange: "POST /order (STOP_MARKET)"
    AT->>Trader: "SetTakeProfit(symbol, side, qty, 105000)"
    Trader->>Exchange: "POST /order (TAKE_PROFIT_MARKET)"
```

**Sources:** [trader/auto_trader.go:772](), [trader/interface.go:70-87]()

---

## Peak-Giveback Drawdown Auto-Close Mechanism

In addition to static stop-loss orders, NOFX runs an automated background monitor (`startDrawdownMonitor`) that inspects open positions every minute to protect accumulated unrealized profits [trader/auto_trader_risk.go:34-54]().

### Price-Basis Drawdown Logic

The drawdown engine evaluates price-basis performance rather than leveraged margin-basis performance, ensuring trigger thresholds do not artificially tighten or distort as leverage scales [trader/auto_trader_risk.go:87-96]().

- **Arming Threshold (`drawdownClosePriceGainPct`)**: The monitor arms only once the underlying asset price has moved **+5.0%** in the position's favor [trader/auto_trader_risk.go:18-18]().
- **Giveback Threshold (`drawdownCloseGivebackPct`)**: Once armed, if the position gives back **40.0%** of its peak unrealized profit, an emergency close is triggered [trader/auto_trader_risk.go:19-31]().

```go
func shouldDrawdownClose(pricePnLPct, drawdownPct float64) bool {
	return pricePnLPct > drawdownClosePriceGainPct && drawdownPct >= drawdownCloseGivebackPct
}
```
*Source: [trader/auto_trader_risk.go:29-31]()*

### Drawdown Architecture & Code Entities

```mermaid
graph TB
    subgraph "AutoTrader Runtime [trader/auto_trader.go]"
        Run["Run() loop"]
        StartMon["startDrawdownMonitor()<br/>[trader/auto_trader_risk.go:34]"]
    end

    subgraph "Drawdown Ticker (1 min) [trader/auto_trader_risk.go]"
        GetPos["trader.GetPositions()<br/>[trader/auto_trader_risk.go:59]"]
        CalcPrice["Calculate pricePnLPct<br/>[trader/auto_trader_risk.go:91]"]
        PeakCache["UpdatePeakPnL()<br/>[trader/auto_trader_risk.go:178]"]
        Evaluate["shouldDrawdownClose()<br/>[trader/auto_trader_risk.go:29]"]
    end

    subgraph "Execution Action [trader/auto_trader_risk.go]"
        EmergClose["emergencyClosePosition()<br/>[trader/auto_trader_risk.go:144]"]
        ClearCache["ClearPeakPnLCache()<br/>[trader/auto_trader_risk.go:195]"]
    end

    Run --> StartMon
    StartMon --> GetPos
    GetPos --> CalcPrice
    CalcPrice --> PeakCache
    PeakCache --> Evaluate
    Evaluate -->|True| EmergClose
    EmergClose --> ClearCache
```

**Sources:** [trader/auto_trader_risk.go:34-163]()

---

## Position Building, Syncing & Reconciliation

When positions hit take-profit levels or are closed by exchange triggers, trade history must be synchronized and reconciled to prevent "zombie" open positions [trader/hyperliquid/order_sync.go:142-150]().

### Position Builder & Adaptive Rounding
The `PositionBuilder` processes trade fills, merging scaling orders into weighted averages and handling partial closes via FIFO matching [store/position_builder.go:11-41](). For high-precision or meme-coin assets with ultra-low prices, `adaptivePriceRound` adjusts rounding based on magnitude [store/position.go:16-48]().

```mermaid
graph LR
    Sync["SyncOrdersFromHyperliquid()<br/>[trader/hyperliquid/order_sync.go:18]"] --> Sort["Sort Trades Chronologically"]
    Sort --> PB["PositionBuilder.ProcessTrade()<br/>[store/position_builder.go:27]"]
    PB --> CheckAction{Action Type}
    CheckAction -->|open_*| HandleOpen["handleOpen()<br/>(Average Entry Price)<br/>[store/position_builder.go:45]"]
    CheckAction -->|close_*| HandleClose["handleClose()<br/>(Partial / Full Close)<br/>[store/position_builder.go:97]"]
    HandleClose --> Reconcile["reconcilePositions()<br/>[trader/hyperliquid/order_sync.go:155]"]
```

**Sources:** [store/position.go:16-48](), [store/position_builder.go:11-175](), [trader/hyperliquid/order_sync.go:18-174]()

---

## Simulation and Parameter Backtesting

Strategies and risk thresholds can be verified using historical decision replay tools (`scripts/optimize/simulate.py`), which mirror the live price-basis PnL semantics of `auto_trader_risk.go` [scripts/optimize/simulate.py:1-14]().

- **Price-Basis Parity**: Optimization scripts check threshold rules against underlying price moves rather than leveraged margins [scripts/optimize/simulate.py:1-9]().
- **Trigger Interception**: Exchange stop-loss and take-profit conditional orders are simulated against historical 15m OHLCV candle wicks (`scripts/optimize/simulate.py`) [scripts/optimize/simulate.py:180-187]().

**Sources:** [scripts/optimize/simulate.py:1-187]()

---

## Best Practices

1. **Leverage Independence**: Always verify that custom risk or drawdown formulas utilize price-basis percentage changes (`pricePnLPct`) rather than leveraged margin PnL to prevent premature triggers during high leverage usage [trader/auto_trader_risk.go:87-96]().
2. **Order Reconciliation**: Periodically run position reconciliation (`ReconcileOpenPositionsWithLive`) to ensure local store rows match live exchange state and prevent stuck zombie positions [store/position_reconcile.go](), [trader/hyperliquid/order_sync.go:155-174]().
3. **Adaptive Rounding**: When dealing with micro-priced tokens or meme coins, rely on `adaptivePriceRound` to preserve significant digits on exit pricing calculations [store/position.go:16-48]().

Sources: [store/position.go:16-48](), [trader/auto_trader_risk.go:87-96](), [trader/hyperliquid/order_sync.go:155-174]()

---

