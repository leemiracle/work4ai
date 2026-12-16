<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/handler_ai_model.go](api/handler_ai_model.go)
- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [docs/i18n/ja/README.md](docs/i18n/ja/README.md)
- [docs/i18n/ko/README.md](docs/i18n/ko/README.md)
- [docs/i18n/ru/README.md](docs/i18n/ru/README.md)
- [docs/i18n/uk/README.md](docs/i18n/uk/README.md)
- [docs/i18n/vi/README.md](docs/i18n/vi/README.md)
- [docs/i18n/zh-CN/README.md](docs/i18n/zh-CN/README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [screenshots/demo-cover.png](screenshots/demo-cover.png)
- [store/ai_charge.go](store/ai_charge.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [trader/hyperliquid/builder_fee_test.go](trader/hyperliquid/builder_fee_test.go)
- [trader/hyperliquid/client_init.go](trader/hyperliquid/client_init.go)
- [trader/hyperliquid/client_init_test.go](trader/hyperliquid/client_init_test.go)
- [trader/hyperliquid/trader.go](trader/hyperliquid/trader.go)
- [trader/hyperliquid/trader_sync.go](trader/hyperliquid/trader_sync.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



This glossary defines the core technical terms, domain-specific jargon, and architectural patterns used within the NOFX codebase. It serves as a reference for engineers to understand how trading concepts map to implementation details.

## Core System Terms

### Autopilot
A guided launch mode for new users that simplifies the setup of an AI trader. It involves funding an AI fee wallet, connecting an exchange, depositing funds, and then starting the AI. The process includes server-side preflight checks to ensure all prerequisites are met before the trader goes live. [README.md:40-41](), [docs/i18n/zh-CN/README.md:40-41](), [docs/i18n/ja/README.md:40-41](), [docs/i18n/ko/README.md:40-41](), [docs/i18n/uk/README.md:40-41](), [docs/i18n/ru/README.md:40-41]()

### AutoTrader
The central execution unit in NOFX. An `AutoTrader` instance represents a single autonomous bot bound to a specific user, exchange account, and AI model. It manages its own lifecycle, including the decision loop, position monitoring, and risk enforcement [trader/auto_trader_loop.go:147-185]().

### TraderManager
A singleton service responsible for the orchestration of all `AutoTrader` instances. It handles loading traders from the database, starting/stopping them, and aggregating data for the competition leaderboard [manager/trader_manager.go:30-35]().

### Decision Cycle
The recurring loop where the AI "perceives" the market and acts.
1.  **Data Collection**: Gathering K-lines and indicators via the `StrategyEngine`.
2.  **Prompt Construction**: Building the system and user prompts using `StrategyConfig`.
3.  **AI Invocation**: Calling the `mcp.AIClient` with formatted context.
4.  **Execution**: Parsing the JSON response and executing orders via the `Trader` interface [trader/auto_trader_loop.go:158-170]().

### x402 (Micropayment Protocol)
A decentralized payment protocol that allows the system to pay for AI inference per request using USDC on the Base network. It eliminates the need for centralized API keys by using wallet signatures as both identity and payment authorization [README.md:126-130](). The `mcp/payment/x402.go` file contains the implementation details for this protocol.

### Claw402
The primary AI gateway provider used by NOFX that implements the **x402** protocol. It provides access to multiple models (GPT, Claude, DeepSeek) through a single USDC-funded wallet [trader/auto_trader_loop.go:122-123](). The `mcp/payment/claw402.go` file defines the `Claw402Client` and related functionalities.

### Vergex
A data stack provider (`vergex.trade`) that supplies real-time market data, including a live direction board, per-symbol direction history, cost-basis and liquidation heatmaps, and real-time market net flow. NOFX uses this data for strategy decisions and execution context. [README.md:70-71](), [docs/i18n/zh-CN/README.md:70-71](), [docs/i18n/ja/README.md:70-71](), [docs/i18n/ko/README.md:70-71](), [docs/i18n/uk/README.md:70-71](), [docs/i18n/ru/README.md:70-71]()

### Safe Mode
A protection state where new entries are blocked due to repeated model failures or low AI wallet funds. This is a critical risk management feature. [README.md:81](), [docs/i18n/zh-CN/README.md:81](), [docs/i18n/ja/README.md:81](), [docs/i18n/ko/README.md:81](), [docs/i18n/uk/README.md:81](), [docs/i18n/ru/README.md:81]() The `AutoTrader` enters safe mode if the AI model repeatedly fails or if the AI wallet balance is insufficient [trader/auto_trader_loop.go:181]().

### Agent Wallet
A dedicated wallet, typically on the Base network, used to fund AI inference costs via the Claw402/x402 protocol. Users are guided to deposit USDC into this wallet during the Autopilot launch. [README.md:39](), [docs/i18n/zh-CN/README.md:39](), [docs/i18n/ja/README.md:39](), [docs/i18n/ko/README.md:39](), [docs/i18n/uk/README.md:39](), [docs/i18n/ru/README.md:39]()

### XYZ dex
A general term referring to decentralized exchanges (DEXs) that offer non-crypto perpetuals, such as Hyperliquid. This highlights the system's capability to trade on various types of exchanges beyond traditional crypto. [trader/hyperliquid/trader.go:1-10]()

### SzDecimals
A utility for handling decimal precision in trading calculations, ensuring accuracy across different exchanges and assets. This is crucial for correct order sizing and price representation. [go.mod:28]()

### PositionBuilder
A component responsible for tracking and managing open positions, including FIFO matching for partial closes, reconciliation, and maintaining position history and statistics. This ensures accurate P&L calculation and risk management.

### Throttle
A risk management mechanism that limits the frequency and size of trades. This includes minimum hold durations, re-entry cooldowns per symbol, and caps on entries per cycle or hour to prevent overtrading. [README.md:80](), [docs/i18n/zh-CN/README.md:80](), [docs/i18n/ja/README.md:80](), [docs/i18n/ko/README.md:80](), [docs/i18n/uk/README.md:80](), [docs/i18n/ru/README.md:80]() The `trader/auto_trader_throttle.go` file implements these throttling rules.

### Strategy Studio
A frontend UI component that allows users to configure and customize their AI trading strategies. This includes setting style presets, selecting coin sources, defining indicators, leverage, entry confidence, and custom prompts. [README.md:93](), [docs/i18n/zh-CN/README.md:93](), [docs/i18n/ja/README.md:93](), [docs/i18n/ko/README.md:93](), [docs/i18n/uk/README.md:93](), [docs/i18n/ru/README.md:93]() The `web/src/pages/StrategyStudioPage.tsx` file implements this functionality.

### Orchestration Topology
A visual representation on the Terminal Dashboard showing the relationships and status of various components within the trading system, such as traders, exchanges, and AI models. This helps users understand the overall health and activity of their trading operations. [web/src/components/terminal/TerminalDashboard.tsx:1-10]()

### Edge Profile
A feature on the Terminal Dashboard that provides insights into the performance and characteristics of the trading strategy, potentially including metrics related to entry/exit quality, win rates, and other performance indicators. [web/src/components/terminal/TerminalDashboard.tsx:1-10]()

### EncryptedString
A data type used in the backend to store sensitive information (like API keys) encrypted at rest. This ensures that credentials never leave the user's machine in plaintext. [store/user.go:1-10]()

### MCP (Model Context Protocol)
The internal abstraction layer (`mcp` package) for communicating with different AI providers (DeepSeek, Qwen, Gemini, Claude, OpenAI, etc.). It handles prompt building, API calls, streaming, and response parsing. [mcp/client.go:1-10]()

### Preflight
A series of checks performed before an AI trader can be launched. These checks verify model access, wallet funds, strategy validity, and exchange balances to prevent issues during live trading. [README.md:82](), [docs/i18n/zh-CN/README.md:82](), [docs/i18n/ja/README.md:82](), [docs/i18n/ko/README.md:82](), [docs/i18n/uk/README.md:82](), [docs/i18n/ru/README.md:82]() The `web/src/components/trader/AutopilotLaunchPanel.tsx` component handles the frontend aspect of these checks.

### Unified Account
A concept, particularly relevant for exchanges like Hyperliquid, where a single account can manage multiple assets and margin types. This simplifies account management for the trader. [trader/hyperliquid/trader.go:1-10]()

## Architectural Mapping: Concepts to Code

The following diagram maps high-level system concepts to their specific implementation entities in the Go backend and React frontend.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Trading Bot"]
        B["Trading Strategy"]
        C["Market Data"]
        D["AI Provider"]
        E["Exchange"]
        F["Autopilot Launch"]
        G["Strategy Studio UI"]
        H["AI Fee Wallet"]
        I["Risk Management"]
    end

    subgraph "Code Entity Space (Backend)"
        A1["trader.AutoTrader"]
        B1["store.StrategyConfig"]
        C1["kernel.StrategyEngine"]
        D1["mcp.AIClient"]
        E1["trader.Trader (Interface)"]
        F1["api.handleAutopilotLaunch"]
        I1["store.RiskControlConfig"]
        I2["trader.AutoTraderThrottle"]
    end

    subgraph "Code Entity Space (Frontend)"
        A2["web/src/components/trader/AITradersPage.tsx"]
        B2["web/src/pages/StrategyStudioPage.tsx"]
        E2["web/src/components/trader/ExchangeConfigModal.tsx"]
        F2["web/src/components/trader/AutopilotLaunchPanel.tsx"]
        H1["web/src/components/trader/ModelConfigModal.tsx (Claw402 option)"]
        I3["web/src/types/strategy.ts (RiskControlConfig)"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    E --- E1
    E --- E2
    F --- F1
    F --- F2
    H --- H1
    I --- I1
    I --- I2
    I --- I3
```
**Sources:** [trader/auto_trader_loop.go:147-158](), [store/strategy.go:36-135](), [manager/trader_manager.go:30-46](), [web/src/pages/StrategyStudioPage.tsx:1-223](), [web/src/components/trader/AutopilotLaunchPanel.tsx:1-10](), [web/src/components/trader/ModelConfigModal.tsx:1-10](), [trader/auto_trader_throttle.go:1-10](), [web/src/types/strategy.ts:1-10]()

## Domain Concepts & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Chain of Thought (CoT)** | The raw reasoning text generated by the AI before it outputs the structured JSON decision. | `aiThinking` in [web/src/i18n/translations.ts:67]() |
| **Coin Source** | The logic used to select which symbols the AI should analyze (e.g., AI500, OI Top, or Static list). | [store/strategy.go:149-223]() |
| **Grid Trading** | A specific strategy type that places buy and sell orders at regular intervals around a set price. | `gridState` in [trader/auto_trader_loop.go:177]() |
| **Isolated vs Cross** | Margin modes. Isolated limits risk to a single position; Cross uses the entire account balance. | `IsCrossMargin` in [trader/auto_trader_loop.go:136]() |
| **MCP (Model Context Protocol)** | The internal abstraction layer for communicating with different AI providers (DeepSeek, Qwen, etc.). | [trader/auto_trader_loop.go:156]() |
| **Scan Interval** | The frequency at which the `AutoTrader` wakes up to perform a decision cycle. | `ScanInterval` in [trader/auto_trader_loop.go:125]() |
| **Token Guard / Clamp** | Logic that restricts the number of coins or indicators sent to the AI to prevent exceeding context limits. | [store/strategy.go:14-33]() |
| **Safe Mode** | A protection state where new entries are blocked due to repeated model failures or low AI wallet funds. | `safeMode` in [trader/auto_trader_loop.go:181]() |

## Data Flow: AI Decision Logic

This diagram illustrates how data flows from the strategy configuration into the AI and results in an exchange action.

**Decision Flow Implementation**
```mermaid
sequenceDiagram
    participant TM as "manager.TraderManager"
    participant AT as "trader.AutoTrader"
    participant SE as "kernel.StrategyEngine"
    participant MCP as "mcp.AIClient"
    participant EX as "trader.Trader (Interface)"
    participant DB as "store.DB"

    TM->>AT: Run() loop triggered
    AT->>SE: GetMarketData(StrategyConfig)
    SE-->>AT: Returns Market Data Dictionary
    AT->>AT: BuildPrompt(DataDictionary)
    AT->>MCP: CallWithMessages(System, User)
    MCP-->>AT: Returns JSON Decision + CoT
    AT->>AT: ValidateDecision(Clamps)
    AT->>EX: ExecuteOrders(Decision)
    EX-->>AT: Order Execution Result
    AT->>DB: RecordDecision(Store)
```
**Sources:** [trader/auto_trader_loop.go:147-185](), [manager/trader_manager.go:92-105](), [store/strategy.go:36-135](), [api/server.go:21-31]()

## Technical Abbreviations

*   **ATR**: Average True Range. Used for calculating dynamic grid boundaries or volatility-based stops.
*   **CEX**: Centralized Exchange (e.g., Binance, Bybit, OKX, Bitget) [README.md:50-56]().
*   **DEX**: Decentralized Exchange (e.g., Hyperliquid, Aster, Lighter) [README.md:53-58]().
*   **FIFO**: First-In-First-Out. The standard matching algorithm used for calculating realized P&L on partial closes.
*   **JWT**: JSON Web Token. Used for securing the API between the React frontend and Go backend [api/handler_user.go:112-116]().
*   **OI**: Open Interest. A "Coin Source" filter used to find assets with high market activity [store/strategy.go:159-176]().
*   **PnL**: Profit and Loss. Tracked as `total_pnl` (absolute) and `total_pnl_pct` (percentage) [manager/trader_manager.go:183-184]().
*   **USDC**: The primary stablecoin used for trading collateral and AI micropayments [README.md:39]().

**Sources:** [api/handler_user.go:1-210](), [README.md:1-85](), [trader/auto_trader_loop.go:1-185](), [manager/trader_manager.go:1-200](), [store/strategy.go:1-181](), [web/src/i18n/translations.ts:1-205]().