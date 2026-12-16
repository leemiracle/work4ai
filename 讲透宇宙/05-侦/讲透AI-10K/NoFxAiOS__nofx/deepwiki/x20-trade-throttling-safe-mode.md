<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Trade Throttling & Safe Mode · fetched 2026-11-19 -->

# Trade Throttling & Safe Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_onboarding.go](api/handler_onboarding.go)
- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [api/launch_preflight.go](api/launch_preflight.go)
- [api/launch_preflight_test.go](api/launch_preflight_test.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_decision.go](trader/auto_trader_decision.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [trader/runtime_health.go](trader/runtime_health.go)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

This page documents the trade throttling, anti-overtrading safeguards, and runtime safe-mode mechanisms implemented in the NOFX trading operating system. The system enforces deterministic guardrails directly within the automated trading loop (`AutoTrader`) to prevent impulsive model decisions, account erosion from rapid reentry, noise-band churning, and cascading failures caused by unresponsive or failing AI model providers.

Sources: `[trader/auto_trader_throttle.go:1-27]`, `[trader/runtime_health.go:1-50]()`

---

## 1. Trade Throttling Parameters & Mechanics

The throttling engine intercepts AI decisions before execution via `tradeThrottleReason`, applying strict time and price-move thresholds [trader/auto_trader_throttle.go:84-97](). These rules prevent the AI model from overtrading or exiting positions prematurely due to short-term market noise.

### Core Throttling Constants

*   **Minimum Hold Duration (`autopilotMinHoldDuration`)**: Set to `90 * time.Minute`. Positions cannot be closed before this window unless a protective stop-loss or take-profit bypass threshold is crossed [trader/auto_trader_throttle.go:17]().
*   **Noise Close Hold Duration (`autopilotNoiseCloseHoldDuration`)**: Set to `3 * time.Hour`. Flat or minor PnL trades held within the noise band are restricted until this window expires [trader/auto_trader_throttle.go:18]().
*   **Reentry Cooldown (`autopilotReentryCooldown`)**: Set to `4 * time.Hour`. Prevents immediate re-opening of a symbol that was recently closed, mitigating whip-saw losses [trader/auto_trader_throttle.go:21]().
*   **Bypass & Noise Thresholds**:
    *   Early close stop-loss bypass: `-3.0%` price move `[trader/auto_trader_throttle.go:22]()`.
    *   Early close take-profit bypass: `+8.0%` price move `[trader/auto_trader_throttle.go:23]()`.
    *   Noise close loss floor: `-2.0%` price move `[trader/auto_trader_throttle.go:24]()`.
    *   Noise close profit ceiling: `+3.0%` price move `[trader/auto_trader_throttle.go:25]()`.

```mermaid
graph TD
    "IncomingDecision" --> "CheckActionType"
    "CheckActionType" -->|"Open Action"| "openThrottleReason"
    "CheckActionType" -->|"Close Action"| "closeThrottleReason"
    "openThrottleReason" --> "CheckExistingPosition"
    "openThrottleReason" --> "CheckReentryCooldown"
    "closeThrottleReason" --> "CheckMinHoldDuration"
    "CheckMinHoldDuration" -->|"Under 90m & Within Noise"| "BlockClose"
    "CheckMinHoldDuration" -->|"Exceeds Stop/TP Bypass"| "AllowClose"
```
*Sources: `[trader/auto_trader_throttle.go:12-27]`, `[trader/auto_trader_throttle.go:84-121]()`*

---

## 2. Price-Move vs. Margin-Based PnL Normalization

Exchanges report unrealized PnL percentage based on allocated margin rather than the underlying asset price movement. At high leverage (e.g., 10x), a `-6%` margin loss represents only a `-0.6%` price move. The throttling engine normalizes this via `positionPricePnLPct` to ensure hard stops operate on true price metrics [trader/auto_trader_throttle.go:28-38]().

```mermaid
graph TD
    "PositionInfo" -->|"UnrealizedPnLPct & Leverage"| "positionPricePnLPct"
    "positionPricePnLPct" -->|"Leverage > 1"| "DivideByLeverage"
    "positionPricePnLPct" -->|"Leverage == 1"| "RawUnrealizedPnLPct"
    "DivideByLeverage" --> "TruePricePnL"
    "RawUnrealizedPnLPct" --> "TruePricePnL"
    "TruePricePnL" --> "EvaluateNoiseAndBypasses"
```
*Sources: `[trader/auto_trader_throttle.go:28-38]`, `[trader/auto_trader_throttle_test.go:49-78]()`*

---

## 3. Entry Controls and Position Uniqueness

When evaluating `open_long` or `open_short` decisions, `openThrottleReason` enforces two primary inventory rules:
1.  **Mutual Exclusivity**: A symbol cannot have conflicting positions opened simultaneously [trader/auto_trader_throttle.go:105-107]().
2.  **Reentry Lockout**: Non-Vergex strategies check recent close orders (`findRecentCloseOrder`) to enforce the 4-hour cooldown period [trader/auto_trader_throttle.go:110-118]().

Sources: `[trader/auto_trader_throttle.go:99-121]`, `[trader/auto_trader_throttle_test.go:103-134]()`

---

## 4. Safe Mode and Model Failure Recovery

When an AI model provider experiences repeated timeouts, rate limits, or invalid JSON payloads, the `AutoTrader` transitions into **Safe Mode** via runtime health monitoring [trader/runtime_health.go](). 

### Safe Mode Operational Rules:
*   **Circuit Breaking**: Consecutive failures increment an internal error counter. Once the failure threshold is breached, automated execution loops are suspended to prevent erratic trading on stale or corrupted model outputs.
*   **Fallback Behavior**: Existing open positions remain under code-enforced risk parameters (stop-loss/take-profit boundaries), but new entry generation is halted until successful health probes resume.

```mermaid
graph TD
    "RunCycle" --> "ExecuteModelCall"
    "ExecuteModelCall" -->|"Success"| "ResetFailureCounter"
    "ExecuteModelCall" -->|"Error / Parse Failure"| "IncrementFailureCount"
    "IncrementFailureCount" --> "CheckThreshold"
    "CheckThreshold" -->|"Exceeds Limit"| "EnterSafeMode"
    "CheckThreshold" -->|"Below Limit"| "RetryNextCycle"
    "EnterSafeMode" --> "SuspendNewEntries"
    "SuspendNewEntries" --> "MaintainExistingRiskGuards"
```
*Sources: `[trader/runtime_health.go:1-50]()`, `[trader/auto_trader_decision.go:1-60]()`*

---

## 5. Natural Language to Code Entity Architecture Mapping

The following diagram bridges natural language throttling/safe-mode concepts to their concrete Go functions and structs within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Minimum Hold Duration"]
        B["Noise Band Filtering"]
        C["Reentry Cooldown"]
        D["Safe Mode Activation"]
    end

    subgraph "CodeEntitySpace"
        E["AutoTrader.closeThrottleReason()"]
        F["positionPricePnLPct()"]
        G["AutoTrader.openThrottleReason()"]
        H["AutoTrader.handleModelFailure()"]
    end

    A --> E
    B --> E
    B --> F
    C --> G
    D --> H
```
*Sources: `[trader/auto_trader_throttle.go:84-190]`, `[trader/runtime_health.go:1-50]()`*

---

