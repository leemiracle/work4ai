<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Position Sizing & Leverage Limits · fetched 2026-11-19 -->

# Position Sizing & Leverage Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [scripts/optimize/.gitignore](scripts/optimize/.gitignore)
- [scripts/optimize/extract.py](scripts/optimize/extract.py)
- [scripts/optimize/search.py](scripts/optimize/search.py)
- [scripts/optimize/simulate.py](scripts/optimize/simulate.py)
- [store/strategy.go](store/strategy.go)
- [store/strategy_autopilot_migration_test.go](store/strategy_autopilot_migration_test.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_risk.go](trader/auto_trader_risk.go)
- [trader/auto_trader_risk_test.go](trader/auto_trader_risk_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

This document details the position sizing logic, concurrency restrictions, and leverage clamping mechanisms within NOFX. These systems enforce strict risk controls on the notional dollar value and leverage of individual positions to prevent token overflow in AI prompts, protect account equity, and maintain risk boundaries. Position sizing is governed by both **hardcoded product limits** (CODE ENFORCED) and **strategy-level configuration parameters**.

**Key Distinction**: Position size refers to the **notional value** of a trade (e.g., $5,000 USD of BTC), whereas leverage determines the margin required to back that notional position.

Sources: [store/strategy.go:13-33](), [trader/auto_trader_full_size_test.go:9-34]()

---

## Strategy-Level Limits & Clamping

To prevent "token explosion" in AI prompts and ensure system stability, NOFX enforces hard product-level limits on strategy configurations. These are managed via the `ClampLimits()` function in the `store` package [store/strategy.go:77-184]().

### Global Constraints & Hard Limits
| Parameter | Hard Limit | Purpose |
|:---|:---|:---|
| **Max Candidate Coins** | 10 | Limits the number of symbols sent to the AI for analysis [store/strategy.go:15]() |
| **Max Positions** | 8 | Limits the maximum number of concurrent open positions [store/strategy.go:16]() |
| **Max Timeframes** | 4 | Limits multi-timeframe analysis intervals [store/strategy.go:17]() |
| **Kline Count** | 10 - 30 | Ensures sufficient historical price data without bloat [store/strategy.go:18-19]() |
| **Max Leverage** | 20x | Global cap for BTC/ETH and Altcoins [store/strategy.go:21-22]() |
| **Position Value Ratio** | 0.5x - 10.0x | Bounds for single-position notional value relative to equity [store/strategy.go:23-24]() |

### Implementation Logic: `ClampLimits()`
When a strategy configuration is loaded or persisted, `ClampLimits()` normalizes and clamps out-of-bounds parameters [store/strategy.go:77-184](). For instance, coin source candidate limits (`AI500Limit`, `VergexLimit`) are capped at `MaxCandidateCoins` (10) [store/strategy.go:81-92](), and leverage clamps ensure BTC/ETH and altcoin leverage remain between `MinLeverage` (1) and their respective maximums [store/strategy.go:124-135]().

Furthermore, legacy risk configurations are automatically migrated via `MigrateLegacyAutopilotRiskDefaults()`, upgrading older books to the current default of 8 max positions and a 5.0x position value ratio [store/strategy.go:45-70]().

```mermaid
graph TD
    subgraph "store/strategy.go"
        SC["StrategyConfig"]
        CL["ClampLimits()"]
        ML["MigrateLegacyAutopilotRiskDefaults()"]
        RC["RiskControlConfig"]
        
        SC --> ML
        ML --> CL
        CL --> RC
    end

    subgraph "Constants & Bounds"
        MPC["MaxPositions = 8"]
        MPV["MaxPositionRatio = 10.0"]
        LEV["MaxBTCETHLeverage = 20"]
    end

    RC -.-> MPC
    RC -.-> MPV
    RC -.-> LEV
```
Sources: [store/strategy.go:13-74](), [store/strategy.go:77-184]()

---

## Position Sizing Logic & Leverage Clamps

NOFX uses specialized sizing logic and leverage rules depending on whether a strategy operates in automated Claw402 mode or standard custom mode.

### Autopilot Full-Size Sizing & Leverage
For Claw402 / Vergex signal autopilot strategies, the engine enforces specific leverage and position sizing rules via `applyAutopilotFullSizeOpen()` [trader/auto_trader_full_size_test.go:9-62]().
- **Leverage Enforcement**: Every autopilot open position is forced to use `10x` leverage [trader/auto_trader_full_size_test.go:28-30]() unless otherwise clamped.
- **Position Value Cap**: The maximum position value ratio is capped at `5.0x` equity per position, restricting total individual slot exposure while maintaining the 8-position concurrent book [store/strategy.go:36-37](), [trader/auto_trader_full_size_test.go:31-33]().

### Position Value Ratio Enforcement
The final order sizing is checked against equity limits using `enforcePositionValueRatio` [trader/auto_trader_full_size_test.go:85-95]().
1. **Ratio Retrieval**: Selects either `BTCETHMaxPositionValueRatio` or `AltcoinMaxPositionValueRatio`.
2. **Notional Cap**: Calculates `maxAllowedNotional = equity * ratio`.
3. **Clamping**: If requested size exceeds the equity multiplier cap, it is adjusted downward.

```mermaid
graph TD
    subgraph "trader/AutoTrader"
        Dec["kernel.Decision"]
        AP["applyAutopilotFullSizeOpen()"]
        EPV["enforcePositionValueRatio()"]
        Ex["Exchange Execution"]
        
        Dec --> AP
        AP --> EPV
        EPV --> Ex
    end

    subgraph "store/StrategyConfig"
        RConfig["RiskControlConfig"]
    end

    RConfig -- "BTCETHMaxPositionValueRatio" --> EPV
    RConfig -- "AltcoinMaxLeverage" --> AP
```
Sources: [trader/auto_trader_full_size_test.go:9-95]()

---

## Strategy Presets & UI Profiles

When a user initializes their environment, default strategies are populated with production-safe risk parameters [api/handler_user_default_strategy_test.go:10-68]().

### Default Preset Constraints
- **Leverage**: Set to `10x` for all assets in the default Claw402 auto strategy [api/handler_user_default_strategy_test.go:60-62]().
- **Position Value Ratio**: Fixed at `5.0x` equity per position [api/handler_user_default_strategy_test.go:63-66]().
- **Concurrent Positions**: `MaxPositions` is set to `8` [store/strategy.go:36](), [api/handler_user_default_strategy_test.go:57]().

### Strategy Studio UI Profiles
The frontend `StrategyStudioPage.tsx` offers pre-configured risk profiles that map user preferences to underlying configuration bounds [web/src/pages/StrategyStudioPage.tsx:93-147]():

| Profile | Max Positions | Leverage | Confidence Requirement |
|:---|:---|:---|:---|
| **Careful** | 1 | 10x | 82% [web/src/pages/StrategyStudioPage.tsx:99-102]() |
| **Balanced** | 2 | 10x | 75% [web/src/pages/StrategyStudioPage.tsx:117-120]() |
| **Active** | 3 | 10x | 68% [web/src/pages/StrategyStudioPage.tsx:135-138]() |

Sources: [api/handler_user_default_strategy_test.go:10-68](), [web/src/pages/StrategyStudioPage.tsx:93-147]()

---

