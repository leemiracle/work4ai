<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 6 Trading System Deep Dive · fetched 2026-11-19 -->

# Trading System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



This page provides a comprehensive high-level technical overview of NOFX's AI-driven trading system architecture, explaining how trading decisions flow from market data collection through AI analysis, risk validation, and execution across multiple exchanges.

**Navigation & Child Pages:**
- **[Decision Cycle Walkthrough](#6.1)** — RunCycle step-by-step: account snapshot, market data, strategy evaluation, AI call, decision parse, throttle, execute, and record.
- **[Strategy Configuration System](#6.2)** — StrategyConfig schema, AI vs grid sub-configs, normalization/clamping, defaults, persistence, and migration [store/strategy.go:76-184]().
- **[AI Model Integration](#6.3)** — How NOFX talks to AI providers, builds system/user prompts [kernel/engine_prompt.go:17-40](), and handles metered payments.
- **[Risk Management](#6.4)** — CODE ENFORCED vs AI GUIDED constraints, position sizing [store/strategy.go:137-149](), leverage limits, and trade throttling [trader/auto_trader_throttle.go:12-26]().
- **[Order Execution & Recording](#6.5)** — Order placement flow, exchange API calls, error handling, and database reconciliation.
- **[Grid Trading Mode](#6.6)** — Grid strategy configuration, kernel grid engine, regime detection, and automated grid cycles.

For exchange-specific implementations, see section 4.7. For overall system architecture, see section 3.1.

---

## System Architecture & Component Bridge

The NOFX trading system implements a **modular decision-execution pipeline** where each `trader.AutoTrader` instance operates independently, delegating strategy logic to a `kernel.StrategyEngine` and exchange operations to a `trader.Trader` interface implementation.

### Natural Language Space to Code Entity Space: Decision Pipeline

The diagram below maps the abstract trading concepts (Natural Language Space) to their concrete Go structs and execution methods (Code Entity Space).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Loop["Continuous Trading Loop"]
        NL_Strategy["Strategy Intelligence"]
        NL_AI["AI Inference & Prompting"]
        NL_Risk["Risk & Throttle Engine"]
        NL_Exec["Exchange Execution"]
    end

    subgraph "CodeEntitySpace"
        AT["trader.AutoTrader [trader/auto_trader_loop.go:19]"]
        SE["kernel.StrategyEngine [kernel/engine.go:1]"]
        AI["mcp.AIClient [mcp/client.go:1]"]
        Throttle["AutoTrader.tradeThrottleReason [trader/auto_trader_throttle.go:84]"]
        TraderInf["trader.Trader interface [trader/trader.go:1]"]
    end

    NL_Loop --> AT
    NL_Strategy --> SE
    NL_AI --> AI
    NL_Risk --> Throttle
    NL_Exec --> TraderInf
```

**Sources:** [trader/auto_trader_loop.go:19-113](), [kernel/engine.go:1-21](), [trader/auto_trader_throttle.go:84-121]()

---

## 6.1 Decision Cycle Walkthrough

Each `trader.AutoTrader` runs in an independent goroutine driven by a `time.Ticker` [trader/auto_trader_loop.go:19-50](). A single trading cycle (`runCycle`) fetches account snapshots, aggregates market data, evaluates strategy parameters via `kernel.StrategyEngine`, requests decisions from the AI model layer, validates risk constraints, and executes approved actions.

For full implementation details, see **[Decision Cycle Walkthrough](#6.1)**.

**Sources:** [trader/auto_trader_loop.go:19-113]()

---

## 6.2 Strategy Configuration System

Strategies define the core parameters of execution, utilizing the `store.StrategyConfig` structure [store/strategy.go:36-75](). This system supports both AI trading and grid trading sub-configs [web/src/types/strategy.ts:41-58](), complete with automated clamping via `ClampLimits()` [store/strategy.go:76-184]() and legacy migration routines like `MigrateLegacyAutopilotRiskDefaults()` [store/strategy.go:41-70]().

For configuration schemas and migration guides, see **[Strategy Configuration System](#6.2)**.

**Sources:** [store/strategy.go:36-184](), [web/src/types/strategy.ts:41-58]()

---

## 6.3 AI Model Integration

NOFX integrates with multiple AI providers (DeepSeek, OpenAI, Claude, Qwen, Gemini, etc.) through the `mcp` package. It constructs detailed system prompts via `BuildSystemPrompt()` [kernel/engine_prompt.go:17-40]() incorporating market data dictionaries, Vergex signal boards, and strict JSON output schemas.

For prompt construction details and x402 metered payments, see **[AI Model Integration](#6.3)**.

**Sources:** [kernel/engine_prompt.go:17-40]()

---

## 6.4 Risk Management

NOFX implements a multi-layered risk control matrix separating **CODE ENFORCED** limits from **AI GUIDED** parameters [store/strategy.go:14-33](). Hard boundaries govern position value ratios (`BTCETHMaxPositionValueRatio` capped at 5x equity) [store/strategy.go:37-38](), leverage limits [store/strategy.go:20-22](), and trade throttling rules enforcing minimum hold durations (`autopilotMinHoldDuration` = 90 minutes) [trader/auto_trader_throttle.go:17-26]().

For detailed throttle rules and drawdown handlers, see **[Risk Management](#6.4)**.

**Sources:** [store/strategy.go:14-33](), [trader/auto_trader_throttle.go:12-26]()

---

## 6.5 Order Execution & Recording

Once an AI decision passes risk validation and trade throttling checks, `executeDecisionWithRecord()` places orders via exchange API implementations of the `Trader` interface, handling position reconciliation and database persistence across decision and equity tables.

For execution flows and error handling, see **[Order Execution & Recording](#6.5)**.

**Sources:** [trader/auto_trader_loop.go:111-181]()

---

## 6.6 Grid Trading Mode

When `strategy_type` is configured as `grid_trading`, the trader bypasses the AI inference loop and engages the dedicated grid engine (`kernel/grid_engine.go`). This mode handles price bounds, level distribution, ATR-based regime detection, and automated grid rebalancing.

For grid configuration and execution specifics, see **[Grid Trading Mode](#6.6)**.

**Sources:** [web/src/types/strategy.ts:41-58](), [store/strategy.go:36-75]()

---

