<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Strategy Studio UI · fetched 2026-11-19 -->

# Strategy Studio UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_exchange_test.go](api/handler_exchange_test.go)
- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [docs/architecture/STRATEGY_MODULE.md](docs/architecture/STRATEGY_MODULE.md)
- [docs/architecture/STRATEGY_MODULE.zh-CN.md](docs/architecture/STRATEGY_MODULE.zh-CN.md)
- [kernel/engine_analysis.go](kernel/engine_analysis.go)
- [kernel/engine_position.go](kernel/engine_position.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [mcp/client_sse_test.go](mcp/client_sse_test.go)
- [store/strategy.go](store/strategy.go)
- [store/strategy_hyperliquid_defaults_test.go](store/strategy_hyperliquid_defaults_test.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/i18n/strategy-translations.ts](web/src/i18n/strategy-translations.ts)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

This document details the **Strategy Studio UI** (`web/src/pages/StrategyStudioPage.tsx`), the primary React workspace for authoring, configuring, and publishing AI and grid trading strategies in NOFX. The Strategy Studio translates user-defined style presets, multi-asset coin sources, technical indicators, direction boards, and prompt customizations into structured `StrategyConfig` objects consumed by the backend kernel and AI decision engine.

**Sources:** [web/src/pages/StrategyStudioPage.tsx:1-29](), [web/src/types/strategy.ts:1-58]()

---

## Strategy Studio Architecture & Component Hierarchy

The Strategy Studio is structured as a modular React page composed of specialized configuration editors that write directly to the underlying strategy configuration schema.

```mermaid
graph TB
    StrategyStudioPage["StrategyStudioPage.tsx"]
    PresetSelector["Style Presets\n(Careful, Balanced, Active)"]
    CoinSourceEditor["CoinSourceEditor\n(Claw402, AI500, Hyperliquid, Static)"]
    IndicatorEditor["IndicatorEditor\n(Klines, Timeframes, NofxOS Data)"]
    DirectionBoard["Direction Board & Heatmaps\n(Vergex/Claw402 Live Signals)"]
    PromptEditor["Prompt Customization\n(PromptSections & Custom Prompt)"]
    StrategyMarket["Strategy Market Iframe\n(Publishing & Community Clones)"]

    StrategyStudioPage -->|"applies"| PresetSelector
    StrategyStudioPage -->|"configures"| CoinSourceEditor
    StrategyStudioPage -->|"configures"| IndicatorEditor
    StrategyStudioPage -->|"renders"| DirectionBoard
    StrategyStudioPage -->|"customizes"| PromptEditor
    StrategyStudioPage -->|"integrates"| StrategyMarket

    PresetSelector -->|"updates"| StrategyConfig["store.StrategyConfig"]
    CoinSourceEditor -->|"updates"| CoinSourceConfig["CoinSourceConfig"]
    IndicatorEditor -->|"updates"| IndicatorConfig["IndicatorConfig"]
    DirectionBoard -->|"displays"| VergexData["VergexHeatmap & Signals"]
    PromptEditor -->|"updates"| PromptSectionsConfig["PromptSectionsConfig"]
    StrategyMarket -->|"publishes"| PublishConfig["PublishStrategyConfig"]

    subgraph "Natural Language Space"
        PresetSelector
        PromptEditor
    end

    subgraph "Code Entity Space (store/strategy.go)"
        StrategyConfig
        CoinSourceConfig
        IndicatorConfig
        PromptSectionsConfig
        PublishConfig
    end
```

**Sources:** [web/src/pages/StrategyStudioPage.tsx:75-147](), [web/src/types/strategy.ts:41-105](), [store/strategy.go:186-213]()

---

## Style Presets & Profile Management

The Strategy Studio provides three built-in execution profiles (`careful`, `balanced`, `active`) that instantly configure risk parameters, leverage, confidence thresholds, and timeframes [web/src/pages/StrategyStudioPage.tsx:75-147]():

| Profile | Max Positions | Leverage | Min Confidence | Timeframe | Primary Prompt Focus |
|---------|---------------|----------|----------------|-----------|----------------------|
| **Careful** | 1 | 10x | 82 | `1h` | Follow live Claw402 direction board strictly; use raw candles and heatmaps as context only [web/src/pages/StrategyStudioPage.tsx:93-110] |
| **Balanced** | 2 | 10x | 75 | `15m` | Prioritize top live direction-board symbols and hold while direction remains unchanged [web/src/pages/StrategyStudioPage.tsx:113-128] |
| **Active** | 3 | 10x | 68 | `5m` | Fast trend capture; follow board changes quickly and keep positions until board turns or becomes neutral [web/src/pages/StrategyStudioPage.tsx:130-146] |

**Sources:** [web/src/pages/StrategyStudioPage.tsx:75-147]()

---

## Coin Sources & Market Universe

The `CoinSourceEditor` configures the `CoinSourceConfig` struct, dictating how candidate symbols are fed into the AI decision loop [web/src/types/strategy.ts:107-128]():

1. **`vergex_signal` (Claw402)**: Pulls real-time momentum and signal rankings from the Vergex / Claw402 Signal Lab across Hyperliquid USDC perpetuals [web/src/pages/StrategyStudioPage.tsx:170-194](), [web/src/i18n/strategy-translations.ts:9-52]().
2. **`ai500`**: Uses AI500 smart-filtered popular coin rankings [web/src/i18n/strategy-translations.ts:36-37]().
3. **`oi_top` / `oi_low`**: Targets Open Interest increase (for long bias) or decrease (for short bias) [web/src/i18n/strategy-translations.ts:37-38]().
4. **`hyper_all` / `hyper_main` / `hyper_rank`**: Scans all or top-volume Hyperliquid USDC perpetual markets covering US equities, commodities, and crypto [web/src/i18n/strategy-translations.ts:39-41]().
5. **`static`**: Manually specified lists of custom symbols [web/src/i18n/strategy-translations.ts:28-30]().

**Sources:** [web/src/pages/StrategyStudioPage.tsx:163-194](), [web/src/types/strategy.ts:107-128](), [web/src/i18n/strategy-translations.ts:9-52]()

---

## Technical Indicators & Market Data

The `IndicatorEditor` manages the `IndicatorConfig` object, specifying OHLCV klines, technical indicators, and NofxOS quant data sources [web/src/types/strategy.ts:130-172]():

- **Kline Configuration**: Primary and secondary timeframes (`5m`, `15m`, `30m`, `1h`, `4h`, `1d`) with bar counts clamped between 10 and 30 to prevent AI token overflow [store/strategy.go:17-19](), [web/src/types/strategy.ts:174-182]().
- **Technical Switches**: Optional toggles for EMA, MACD, RSI, ATR, Bollinger Bands, Volume, Open Interest, and Funding Rate [web/src/types/strategy.ts:135-142]().
- **NofxOS Integration**: Unified API key authentication (`nofxos_api_key`) enabling quant fund flows, open interest rankings, netflow rankings, and price performance rankings [web/src/types/strategy.ts:151-172]().

**Sources:** [store/strategy.go:13-33](), [web/src/types/strategy.ts:130-172]()

---

## Direction Board, Heatmaps & Claw402 Signals

The Strategy Studio embeds real-time Vergex / Claw402 market telemetry widgets directly into the workspace:

- **Direction Board**: Displays current long/short consensus rankings, real-time momentum scores, and market type filters (`crypto`, `stock`, `commodity`, `index`, `forex`, `pre_ipo`) [web/src/pages/StrategyStudioPage.tsx:43-69]().
- **Cost / Liquidation Heatmaps**: Visualizes liquidation bands and average entry cost clusters across assets to guide AI risk evaluation [kernel/engine_prompt.go:23-26]().
- **State Machine Binding**: When `vergex_signal` source type is active, the backend kernel enforces a strict signal hold/exit state machine where positions are maintained until the Vergex board direction flips or neutralizes [kernel/engine_prompt_test.go:30-36]().

**Sources:** [web/src/pages/StrategyStudioPage.tsx:43-69](), [kernel/engine_prompt.go:23-26](), [kernel/engine_prompt_test.go:30-36]()

---

## Prompt Customization & AI Contract

The UI provides editable sections for prompt tuning via `PromptSectionsConfig` and `custom_prompt` [web/src/types/strategy.ts:34-39,52]:

- **Prompt Sections**: Modular editing for Role Definition, Trading Frequency, Entry Standards, and Decision Process [web/src/types/strategy.ts:34-39]().
- **Language Enforcement**: System prompts are strictly built in English to maintain language stability and predictable token parsing across international open-source deployments, regardless of localized UI settings [kernel/engine_prompt.go:21-25]().

**Sources:** [web/src/types/strategy.ts:34-39](), [kernel/engine_prompt.go:21-25]()

---

## Strategy Market & Publishing

Strategies can be published to the community Strategy Market via `PublishStrategyConfig` [web/src/types/strategy.ts:57,68-71]:

- **`is_public`**: Controls whether the strategy is listed in the public marketplace for cloning [web/src/types/strategy.ts:69]().
- **`config_visible`**: Determines whether the underlying risk controls and prompt configuration are publicly inspectable or hidden when cloned [web/src/types/strategy.ts:70]().
- **Market Iframe Integration**: The Strategy Studio mounts the marketplace interface for discovering top-performing community strategies and cloning them into the local account [web/src/types/strategy.ts:16-32]().

**Sources:** [web/src/types/strategy.ts:16-32,57,68-71]()

---

## Natural Language Space to Code Entity Space Mapping

The following diagram maps the Strategy Studio UI components to their corresponding backend Go structures and validation functions.

```mermaid
graph LR
    subgraph "Natural Language & UI Space (StrategyStudioPage.tsx)"
        U_Preset["Profile Selector\n(Careful, Balanced, Active)"]
        U_Coins["CoinSourceEditor\n(Claw402/Vergex, AI500)"]
        U_Ind["IndicatorEditor\n(Klines, NofxOS Data)"]
        U_Prompt["Prompt Customization\n(PromptSectionsConfig)"]
    end

    subgraph "Code Entity Space (store/strategy.go)"
        S_Risk["store.RiskControlConfig"]
        S_Coin["store.CoinSourceConfig"]
        S_Ind["store.IndicatorConfig"]
        S_Strat["store.StrategyConfig"]
    end

    subgraph "Engine Execution Space (kernel/)"
        K_Clamp["ClampLimits()\n[store/strategy.go]"]
        K_Prompt["BuildSystemPrompt()\n[kernel/engine_prompt.go]"]
        K_Validate["validateDecisions()\n[kernel/engine_position.go]"]
    end

    U_Preset -->|"sets risk limits"| S_Risk
    U_Coins -->|"sets source type"| S_Coin
    U_Ind -->|"sets timeframes"| S_Ind
    U_Prompt -->|"customizes text"| S_Strat

    S_Risk --> S_Strat
    S_Coin --> S_Strat
    S_Ind --> S_Strat

    S_Strat --> K_Clamp
    K_Clamp --> K_Prompt
    K_Prompt --> K_Validate
```

**Sources:** [web/src/pages/StrategyStudioPage.tsx:75-147](), [store/strategy.go:76-184](), [kernel/engine_prompt.go:17-40](), [kernel/engine_position.go:13-20]()

**Sources:** [web/src/pages/StrategyStudioPage.tsx:1-29](), [store/strategy.go:36-135](), [kernel/engine_prompt.go:17-40]()

---

