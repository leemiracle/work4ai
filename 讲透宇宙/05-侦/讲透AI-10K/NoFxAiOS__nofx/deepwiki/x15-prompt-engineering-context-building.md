<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Prompt Engineering & Context Building · fetched 2026-11-19 -->

# Prompt Engineering & Context Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [docs/prompt-guide.md](docs/prompt-guide.md)
- [docs/prompt-guide.zh-CN.md](docs/prompt-guide.zh-CN.md)
- [docs/token-estimation.zh-CN.md](docs/token-estimation.zh-CN.md)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/formatter.go](kernel/formatter.go)
- [kernel/prompt_builder.go](kernel/prompt_builder.go)
- [kernel/prompt_builder_test.go](kernel/prompt_builder_test.go)
- [kernel/schema.go](kernel/schema.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

This page documents how NOFX constructs comprehensive trading context and engineers prompts for AI decision-making. The system gathers data from multiple sources—exchange APIs, market data providers, historical trades, and performance metrics—and assembles them into a structured context that is then transformed into natural language prompts for the AI models.

NOFX utilizes a strategy-driven prompt construction engine (`kernel.StrategyEngine`) that maintains an English-only model contract for stability, embeds a detailed data dictionary to ensure AI models correctly interpret complex trading metrics, and enforces strict limits and context guards to prevent token explosion.

Sources: [kernel/engine_prompt.go:17-40](), [store/strategy.go:76-184]()

---

## Context Building Architecture

The context building process occurs during each trading cycle and follows a structured pipeline. The `kernel.Context` struct serves as the primary data container for all information passed to the AI models via the MCP client layer.

Title: "TradingCycleContextAssembly"
```mermaid
graph TB
    subgraph "trader/auto_trader.go"
        RunCycle["AutoTrader.runCycle"]
    end
    
    subgraph "Context Assembly: kernel.Context"
        GetAcc["AccountInfo<br/>Equity,Balance,Margin"]
        GetPos["PositionInfo<br/>PnL,PeakPnL,Duration"]
        GetCands["CandidateCoin<br/>ai500,oi_top,static"]
        GetStats["TradingStats<br/>WinRate,Sharpe,Drawdown"]
        GetRecent["TraderOrder<br/>RealizedPnL,HoldDuration"]
        GetMarket["MarketDataMap<br/>MultiTFKlines,RSI,MACD"]
    end
    
    subgraph "Prompt Construction: kernel/engine_prompt.go"
        SysPrompt["StrategyEngine.BuildSystemPrompt"]
        UserPrompt["StrategyEngine.BuildUserPrompt"]
    end
    
    subgraph "AI Decision Flow"
        MCPClient["nofx/provider/mcp.Client"]
        Parse["kernel.FullDecision"]
    end
    
    RunCycle --> GetAcc
    RunCycle --> GetPos
    RunCycle --> GetCands
    RunCycle --> GetStats
    RunCycle --> GetMarket
    
    GetAcc & GetPos & GetCands & GetStats & GetMarket --> SysPrompt
    GetAcc & GetPos & GetCands & GetStats & GetMarket --> UserPrompt
    
    SysPrompt --> MCPClient
    UserPrompt --> MCPClient
    MCPClient --> Parse
```

Sources: [kernel/engine_prompt.go:18-40](), [trader/auto_trader_throttle.go:84-121]()

---

## Token Management & Limits

To prevent token explosion and ensure AI requests stay within model context windows, NOFX implements strict bounds checking and automated configuration clamping.

### Clamping Strategy Limits
The system enforces hard limits on strategy configurations before prompt generation using `StrategyConfig.ClampLimits()` in `store/strategy.go`:
- **Max Candidate Coins**: Bounded by `MaxCandidateCoins` (10) [store/strategy.go:15-33]().
- **Max Positions**: Capped at `MaxPositions` (8) to control cognitive load [store/strategy.go:16]().
- **Kline Count**: Bounded between `MinKlineCount` (10) and `MaxKlineCount` (30) [store/strategy.go:18-19]().
- **Timeframes**: Limited to `MaxTimeframes` (4) entries [store/strategy.go:17]().

Sources: [store/strategy.go:13-33](), [store/strategy.go:76-184]()

---

## System Prompt Construction & Code Entity Space Mapping

The system prompt defines the AI identity, hard constraints, data definitions, and behavioral rules. It is built modularly by `StrategyEngine.BuildSystemPrompt()` [kernel/engine_prompt.go:17-40](). 

### Natural Language to Code Entity Mapping: Data Dictionary
NOFX maps natural language metric descriptions directly to backend Go struct definitions and schema generator functions to keep the LLM contract aligned with operational variables.

Title: "DataDictionaryMapping"
```mermaid
graph LR
    subgraph "CodeEntitySpace: kernel/schema.go"
        Schema["GetSchemaPrompt"]
        Dict["DataDictionary"]
        AccM["AccountMetrics"]
        PosM["PositionMetrics"]
    end
    
    subgraph "NaturalLanguageSpace: Prompt"
        PromptOut["System Prompt Payload"]
        FieldDefs["Field Definitions & Formulas"]
    end
    
    Dict --> AccM
    Dict --> PosM
    AccM --> Schema
    PosM --> Schema
    Schema --> PromptOut
    PromptOut --> FieldDefs
```

Sources: [kernel/engine_prompt.go:41-45](), [kernel/schema.go:1-100]()

### Strategy Profiles and Prompt Variants
Prompt generation adapts based on strategy configurations, signal policies (such as `vergex_signal`), and user-defined prompt sections (`PromptSectionsConfig`) [kernel/engine_prompt.go:37-48]().

Title: "PromptVariantMapping"
```mermaid
graph TB
    subgraph "CodeEntitySpace: store/strategy.go"
        StratCfg["StrategyConfig"]
        RiskCtrl["RiskControlConfig"]
        PromptSec["PromptSectionsConfig"]
    end
    
    subgraph "NaturalLanguageSpace: kernel/engine_prompt.go"
        BuildSys["BuildSystemPrompt"]
        VergexPrompt["buildVergexSystemPrompt"]
        DefaultPrompt["Standard System Prompt"]
    end
    
    StratCfg --> PromptSec
    StratCfg --> RiskCtrl
    PromptSec --> BuildSys
    BuildSys -->|SourceType == vergex_signal| VergexPrompt
    BuildSys -->|Default| DefaultPrompt
```

Sources: [kernel/engine_prompt.go:17-62](), [store/strategy.go:41-70]()

---

## Throttling and Churn Control

The `AutoTrader` implements deterministic throttling logic that overrides AI decisions if they violate minimum hold times or churn thresholds [trader/auto_trader_throttle.go:12-32]().

### Throttling Parameters
- **Minimum Hold Duration**: `autopilotMinHoldDuration` is set to `90 minutes` [trader/auto_trader_throttle.go:17]().
- **Noise Close Hold Duration**: `autopilotNoiseCloseHoldDuration` is set to `3 hours` [trader/auto_trader_throttle.go:18]().
- **Re-entry Cooldown**: `autopilotReentryCooldown` is set to `4 hours` following a position close [trader/auto_trader_throttle.go:21]().
- **Noise Band Thresholds**: Price moves between `noiseCloseLossFloorPct` (-2.0%) and `noiseCloseProfitCeilingPct` (+3.0%) are classified as noise and restricted from early closing unless held past the noise window [trader/auto_trader_throttle.go:24-25]().

Sources: [trader/auto_trader_throttle.go:12-32](), [trader/auto_trader_throttle.go:123-190]()

---

## Decision Parsing & Validation

The AI outputs its decisions wrapped in structured XML and JSON formats. These responses are parsed into `kernel.FullDecision` and validated against product-level constraints (leverage caps, position size ratios, and confidence thresholds) before execution [kernel/engine_prompt.go:140-150]().

Sources: [kernel/engine_prompt.go:126-150](), [trader/auto_trader_full_size_test.go:9-35]()

---

