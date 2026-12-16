<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Decision Parsing & Validation · fetched 2026-11-19 -->

# Decision Parsing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/decision.go](store/decision.go)
- [store/store.go](store/store.go)
- [trader/auto_trader_orders.go](trader/auto_trader_orders.go)
- [trader/auto_trader_signal_policy.go](trader/auto_trader_signal_policy.go)
- [trader/auto_trader_signal_policy_test.go](trader/auto_trader_signal_policy_test.go)
- [trader/gate/trader_account.go](trader/gate/trader_account.go)
- [trader/hyperliquid/trader_orders.go](trader/hyperliquid/trader_orders.go)
- [web/src/components/common/HyperliquidWalletConnect.test.tsx](web/src/components/common/HyperliquidWalletConnect.test.tsx)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)
- [web/src/lib/hyperliquidWallet.test.ts](web/src/lib/hyperliquidWallet.test.ts)

</details>



## Purpose & Scope

This document describes how AI model responses are parsed, validated, and prepared for execution in the NOFX trading system. After the AI model receives context and prompts (see [Prompt Engineering & Context Building](6.3.2)), it returns a structured response containing trading decisions. This page covers the extraction of decisions from AI responses, schema validation, signal policy enforcement, and the multi-layered risk control checks and throttles that occur before trade execution.

For information about how decisions are executed after validation, see [Order Execution & Recording](6.5). For details on the risk management parameters themselves, see [Risk Management](6.4).

Sources: `[kernel/engine.go:119-151]()`, `[trader/auto_trader_signal_policy.go:120-134]()`

---

## Response Format Overview

The AI model returns responses in a structured format designed to separate reasoning from executable decisions. The system expects a chain-of-thought (`cot_trace`) followed by structured JSON decisions mapping to `kernel.Decision` objects:

```json
{
  "cot_trace": "...Detailed Chain of Thought analysis...",
  "decisions": [
    {
      "symbol": "BTCUSDT",
      "action": "open_long",
      "leverage": 5,
      "position_size_usd": 1000,
      "stop_loss": 62000,
      "take_profit": 68000,
      "confidence": 85,
      "reasoning": "Strong support found at 61.5k with high volume."
    }
  ]
}
```

The system handles both standard trading actions (`open_long`, `open_short`, `close_long`, `close_short`, `hold`, `wait`) and grid-specific actions (`place_buy_limit`, `cancel_order`, etc.).

Sources: `[kernel/engine.go:118-151]()`, `[store/decision.go:81-96]()`

---

## Parsing & Validation Architecture

The data flow from raw AI output to validated executable decisions crosses from natural language token streams into strict Go code entities and policy enforcers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AIResponse["Raw AI Response String<br/>(Markdown/JSON text)"]
        CoT["Chain of Thought<br/>cot_trace field"]
    end

    subgraph "Code Entity Space"
        FullDec["kernel.FullDecision<br/>Struct"]
        DecList["[]kernel.Decision<br/>Parsed Slice"]
        
        subgraph "Validation & Policy Enforcers"
            SignalPolicy["applyVergexSignalPolicy()<br/>trader/auto_trader_signal_policy.go"]
            PriceVal["validateProtectionPrices()<br/>trader/auto_trader_signal_policy.go"]
            Throttle["tradeThrottleReason()<br/>trader/auto_trader_throttle.go"]
        end
        
        Execute["AutoTrader.executeDecisionWithRecord()<br/>trader/auto_trader_orders.go"]
    end

    AIResponse -->|"json.Unmarshal"| FullDec
    FullDec -->|"Extract decisions"| DecList
    
    DecList --> SignalPolicy
    SignalPolicy --> PriceVal
    PriceVal --> Throttle
    Throttle -->|"Validated Decisions"| Execute

    style AIResponse stroke-dasharray: 5 5
    style CoT stroke-dasharray: 5 5
```

Sources: `[kernel/engine.go:143-151]`, `[trader/auto_trader_signal_policy.go:120-134]`, `[trader/auto_trader_orders.go:27-49]()`

---

## Decision Schema & Field Validations

The `kernel.Decision` struct defines the parsed contract between the AI output schema and the execution engine.

| Field | Type | Description | Actions Used In |
|-------|------|-------------|-----------------|
| `symbol` | string | Normalized trading pair identifier | All |
| `action` | string | Action name (`open_long`, `open_short`, `close_long`, `close_short`, `hold`, `wait`) | All |
| `leverage` | int | Account leverage multiplier | Open actions |
| `position_size_usd` | float64 | Target position size in USDT | Open actions |
| `stop_loss` | float64 | Absolute price level for mandatory stop loss | Open actions |
| `take_profit` | float64 | Absolute price level for take profit | Open actions |
| `confidence` | int | Model confidence score (0-100) | Filtering entries |
| `reasoning` | string | Explanatory text logged to storage | All |

### Protection Price Validation
Before an opening decision is executed, `validateProtectionPrices` checks that stop-loss and take-profit prices conform to market rules relative to the current market price and signal policies:

* **Long Positions:** Stop loss must be strictly below the market price; take profit (if not signal-managed) must be above the market price.
* **Short Positions:** Stop loss must be strictly above the market price; take profit (if not signal-managed) must be below the market price.
* **Signal-Managed Mode:** When `usesSignalManagedExit()` is active (e.g. under Vergex signal policies), fixed take-profits must be disabled (`0`).

Sources: `[kernel/engine.go:119-140]`, `[trader/auto_trader_signal_policy.go:29-55]()`

---

## Signal Policy & State Machine Validation

When running strategies backed by external signals (such as the Vergex direction board), `applyVergexSignalPolicy` acts as a strict state machine interceptor on parsed decisions.

```mermaid
graph LR
    ParsedDecs["Parsed Decisions<br/>[]kernel.Decision"]
    CheckPos["Check Existing Positions<br/>ctx.Positions"]
    BoardBias["Verify Board Bias<br/>biasFor(symbol)"]
    
    ParsedDecs --> CheckPos
    CheckPos --> BoardBias
    
    BoardBias -->|Matches Bias| Hold["Force 'hold' / Validated"]
    BoardBias -->|Conflicts / Neutral| Exit["Override to 'close_long'/'close_short'"]
    BoardBias -->|New Open: Matches| Allow["Allow Open Action"]
    BoardBias -->|New Open: Conflicts| Block["Block Entry Decision"]

    style ParsedDecs stroke-dasharray: 3 3
```

Sources: `[trader/auto_trader_signal_policy.go:117-193]()`

---

## Decision Persistence & Database Logging

Every decision cycle is fully persisted for auditing, backtesting, and debugging through `DecisionStore`.

### Data Flow for Monitoring
```mermaid
graph LR
    Engine["AutoTrader<br/>trader/auto_trader.go"]
    Store["store.DecisionRecord<br/>store/decision.go"]
    DB[("PostgreSQL / SQLite<br/>decision_records Table")]
    UI["Frontend: PositionHistory.tsx<br/>web/src/components/"]

    Engine -->|"LogDecision()"| Store
    Store -->|"GORM persistence"| DB
    DB -->|"REST API endpoints"| UI
```

Sources: `[store/decision.go:38-57]`, `[store/decision.go:148-169]()`

---

## Summary of Key Validation Components

| Component | File & Line Reference | Responsibility |
|-----------|-----------------------|----------------|
| `Decision` Struct | `[kernel/engine.go:119-140]()` | Defines the Go schema matching the AI JSON response format. |
| `validateProtectionPrices` | `[trader/auto_trader_signal_policy.go:29-55]()` | Verifies stop-loss and take-profit pricing bounds relative to market prices. |
| `applyVergexSignalPolicy` | `[trader/auto_trader_signal_policy.go:117-193]()` | Enforces external directional signal rules over raw AI decisions. |
| `LogDecision` | `[store/decision.go:148-169]()` | Persists `DecisionRecord` objects including raw responses and execution logs. |

Sources: `[kernel/engine.go:119-140]`, `[trader/auto_trader_signal_policy.go:29-55]`, `[trader/auto_trader_signal_policy.go:117-193]`, `[store/decision.go:148-169]()`

---

