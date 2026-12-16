<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/README.zh-CN.md](docs/architecture/README.zh-CN.md)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)

</details>



This document provides a high-level overview of NOFX's architectural design, core subsystems, and data flows enabling autonomous AI-driven trading. As a parent page, it summarizes high-level concepts and links to dedicated child pages for deep technical specifications.

For detailed technical analysis, see:
- **[Overall Architecture](#3.1)** — Frontend, Go API server, database, and external integrations; component relationships and initialization order.
- **[Data Flow & Decision Cycle](#3.2)** — The AI trading decision cycle: data collection, prompt generation, AI invocation, validation, throttling, execution and recording.
- **[Multi-Trader Competition Framework](#3.3)** — Running multiple traders, leaderboard calculation with caching, equity tracking and public competition endpoints.
- **[Database Architecture & Data Persistence](#3.4)** — store/ package: schema, entity relationships, PostgreSQL vs SQLite, migrations.

---

## Architectural Overview

NOFX implements a modular architecture separating presentation, core execution, and persistence layers [docs/architecture/README.md:11-17](). The system runs as a Go backend service initialized in `main.go` [main.go:23-167](), exposing REST endpoints via `api.Server` [api/server.go:21-31](), and orchestrating multiple trading instances via `manager.TraderManager` [manager/trader_manager.go:30-35]().

### Core Subsystems Summary

| Subsystem | Primary Package / File | Role |
| :--- | :--- | :--- |
| **API Server** | `api/server.go` [api/server.go:21-31]() | Routes HTTP requests, handles auth, and serves public market data. |
| **Trader Core** | `trader/auto_trader.go` [trader/auto_trader.go:166-175]() | Manages the individual trader runtime lifecycle and exchange loops. |
| **Strategy & Kernel** | `kernel/` [docs/architecture/README.md:79-92]() | Assembles market context, system prompts, and validates AI decisions. |
| **Persistence** | `store/` [docs/architecture/README.md:85]() | Manages GORM entities, database transactions, and encrypted storage. |

Title: "System Component Relationship"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace:PresentationAndEdge"
        UI["React SPA Frontend"]
        ExtExchanges["External CEX / DEX APIs"]
        AIModels["AI Model Providers"]
    end
    
    subgraph "CodeEntitySpace:Backend"
        Main["main.go"]
        Server["api.Server"]
        TM["manager.TraderManager"]
        AT["trader.AutoTrader"]
        SE["kernel.StrategyEngine"]
        Store["store.Store"]
    end

    Main --> Server
    Main --> TM
    TM --> AT
    AT --> SE
    AT --> Store
    Server --> TM
    AT --> ExtExchanges
    SE --> AIModels
    UI --> Server
```
Sources: [main.go:23-167](), [api/server.go:21-31](), [manager/trader_manager.go:30-35](), [trader/auto_trader.go:166-175]()

---

## Core Subsystems & Data Flow Overview

The system startup and initialization flow is coordinated in `main.go` [main.go:23-167](), where configuration is loaded through `config.MustInit()` [config/config.go:60-64](), followed by encryption service initialization via `crypto.NewCryptoService` [main.go:49-55]() and database setup via `store.NewWithConfig` [main.go:76-88]().

Title: "Initialization and Execution Flow"
```mermaid
sequenceDiagram
    participant M as "main.go"
    participant C as "config.Config"
    participant S as "store.Store"
    participant TM as "manager.TraderManager"
    participant API as "api.Server"

    M->>C: MustInit()
    M->>S: NewWithConfig()
    M->>TM: LoadTradersFromStore()
    M->>API: NewServer() & Start()
    TM->>TM: AutoStartRunningTraders()
```
Sources: [main.go:23-145](), [config/config.go:60-64](), [manager/trader_manager.go:118-159](), [api/server.go:33-63]()

---

## Child Page Routing & Navigation

To explore the architecture in depth, consult the respective child sections:

- For startup sequencing and configuration loading, refer to **[Overall Architecture](#3.1)**.
- For the mechanics of the decision cycle and AI prompt generation, refer to **[Data Flow & Decision Cycle](#3.2)**.
- For managing concurrent traders and leaderboard caching, refer to **[Multi-Trader Competition Framework](#3.3)**.
- For database models, GORM entities, and schema relationships, refer to **[Database Architecture & Data Persistence](#3.4)**.

Sources: [manager/trader_manager.go:1-196](), [trader/auto_trader.go:1-193](), [api/server.go:1-176](), [main.go:1-191]()

---

