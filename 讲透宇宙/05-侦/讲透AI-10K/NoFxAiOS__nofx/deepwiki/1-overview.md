<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/README.zh-CN.md](docs/architecture/README.zh-CN.md)
- [docs/i18n/ja/README.md](docs/i18n/ja/README.md)
- [docs/i18n/ko/README.md](docs/i18n/ko/README.md)
- [docs/i18n/ru/README.md](docs/i18n/ru/README.md)
- [docs/i18n/uk/README.md](docs/i18n/uk/README.md)
- [docs/i18n/vi/README.md](docs/i18n/vi/README.md)
- [docs/i18n/zh-CN/README.md](docs/i18n/zh-CN/README.md)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [screenshots/demo-cover.png](screenshots/demo-cover.png)
- [trader/auto_trader.go](trader/auto_trader.go)

</details>



## Purpose and Scope

This document introduces NOFX as an open-source AI trading operating system. NOFX is designed as an autonomous layer that perceives markets and executes trades with zero human intervention, where strategy execution is driven directly by language models [README.md:26-28](). Each trader runs a continuous loop—reading market structure, making decisions, executing orders, and recording reasoning—while a Go runtime clamps every order to hard risk limits that the model cannot override [README.md:26-28]().

Sources: [README.md:26-28]()

---

## Five-Layer Architecture

NOFX is organized into a modular five-layer architecture, connecting browser-based terminal controls down to exchange connectivity and AI model inference:

1. **Terminal (Frontend UI)**: React-based dashboard and control center located in `web/src/`.
2. **API Server**: Gin-based HTTP router, CORS handlers, and authentication middleware managed by `api.Server` [api/server.go:21-31]().
3. **Strategy, Autopilot & Risk Engines**: Autonomous loop controllers, strategy configurations (`kernel.StrategyEngine`), and code-enforced risk clamps.
4. **AI Model Layer**: Multi-provider client abstraction supporting DeepSeek, Claude, OpenAI, Qwen, Gemini, Grok, Kimi, MiniMax, and custom endpoints via `mcp.AIClient`.
5. **Exchange Connectivity**: Unified `Trader` interface supporting 9+ centralized and decentralized venues, including Binance, Bybit, OKX, and Hyperliquid [README.md:50-58](), [trader/auto_trader.go:175]().

### Architectural Overview Diagram
```mermaid
graph TB
    subgraph "Layer1_Terminal"
        UI["ReactSPA<br/>(web/src/)"]
    end

    subgraph "Layer2_APIServer"
        Server["api.Server<br/>(api/server.go)"]
    end

    subgraph "Layer3_Engines"
        TM["manager.TraderManager<br/>(manager/trader_manager.go)"]
        AT["trader.AutoTrader<br/>(trader/auto_trader.go)"]
        SE["kernel.StrategyEngine<br/>(kernel/strategy_engine.go)"]
    end

    subgraph "Layer4_AIModelLayer"
        AI["mcp.AIClient<br/>(nofx/mcp)"]
    end

    subgraph "Layer5_ExchangeConnectivity"
        Exchanges["TraderInterface<br/>(nofx/trader)"]
    end

    UI -- "REST / WebSocket" --> Server
    Server -- "Dispatches" --> TM
    TM -- "Manages" --> AT
    AT -- "Evaluates" --> SE
    SE -- "Invocations" --> AI
    AT -- "Submits Orders" --> Exchanges
```
Sources: [api/server.go:21-31](), [manager/trader_manager.go:30-35](), [trader/auto_trader.go:175](), [main.go:139-145]()

---

## Natural Language to Code Entity Mapping

To bridge conceptual AI trading operations with concrete implementation artifacts, the following diagram maps high-level system concepts to their respective Go code entities:

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Decision["Autonomous Decision Loop"]
        NL_Risk["Hard Risk Clamps"]
        NL_Config["Encrypted Credentials"]
    end

    subgraph "Code_Entity_Space"
        CE_Trader["trader.AutoTrader<br/>(trader/auto_trader.go)"]
        CE_Kernel["kernel.StrategyEngine<br/>(kernel/strategy_engine.go)"]
        CE_Crypto["crypto.CryptoService<br/>(nofx/crypto)"]
        CE_Store["store.Store<br/>(nofx/store)"]
    end

    NL_Decision --> CE_Trader
    NL_Decision --> CE_Kernel
    NL_Risk --> CE_Trader
    NL_Config --> CE_Crypto
    CE_Crypto --> CE_Store
```
Sources: [trader/auto_trader.go:166-193](), [manager/trader_manager.go:30-35]()

---

## Child Pages & Core Navigation

This parent page provides a high-level architectural summary of NOFX. For exhaustive technical details, configuration guidelines, and component deep dives, refer to the child pages:

- **[Repository Map & Community Docs](#1.1)** — Tour of top-level Go packages (`api`, `trader`, `kernel`, `store`, `mcp`, `provider`, `market`, `telegram`) and the `docs/` tree including i18n, legal, guides, and community materials. For details, see [Repository Map & Community Docs](#1.1).
- **[Key Concepts & Feature Tour](#1.2)** — Summarize headline features: Autopilot, Strategy Studio, Competition leaderboard, Terminal Dashboard, Claw402 metered AI, and risk engine guarantees. For details, see [Key Concepts & Feature Tour](#1.2).

Sources: [README.md:88-96](), [main.go:107-112]()

---

