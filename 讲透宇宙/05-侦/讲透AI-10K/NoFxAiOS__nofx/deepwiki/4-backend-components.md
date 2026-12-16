<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 4 Backend Components · fetched 2026-11-19 -->

# Backend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the NOFX backend components implemented in Go. It covers the core services, data flow, and component interactions that power the AI trading system.

**Scope**: This page focuses on the Go backend architecture, component initialization, and service orchestration. For detailed information on specific subsystems, see:
- Detailed walkthrough of main.go: [Main Entry Point & Initialization](#4.1)
- HTTP server setup and routing: [API Server & Routing](#4.2)
- AutoTrader implementation and trading loop: [Auto Trader Core](#4.3)
- Integration with AI providers and MCP: [AI Decision Engine & MCP Client](#4.4)
- Trader lifecycle and management: [Trader Manager & Lifecycle](#4.5)
- Strategy configuration and prompt kernel: [Strategy Engine & Prompt Kernel](#4.6)
- Exchange integration architecture: [Exchange Integrations](#4.7)
- Position lifecycle and trade processing: [Order Recording & Position Tracking](#4.8)
- NOFXi agent and Telegram bot: [NOFXi Agent & Telegram Bot](#4.9)
- Market data aggregation and external providers: [Market Data & External Providers](#4.10)

---

## System Architecture Overview

The backend is organized into several key layers that work together to provide AI-driven trading capabilities:

### Backend Logic & Integration Flow
```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.go<br/>System Initialization"]
    end
    
    subgraph "Configuration Layer"
        Config["config.Config<br/>Environment Variables"]
        Crypto["crypto.CryptoService<br/>Encryption/Decryption"]
    end
    
    subgraph "API Layer"
        APIServer["api.Server<br/>Gin HTTP Server"]
        Routes["Route Handlers<br/>Protected + Public"]
        Auth["authMiddleware<br/>JWT Validation"]
    end
    
    subgraph "Business Logic Layer"
        TraderMgr["manager.TraderManager<br/>Trader Registry"]
        AutoTrader["trader.AutoTrader<br/>Trading Bot Instance"]
    end
    
    subgraph "Data Access Layer"
        Store["store.Store<br/>Database Gateway"]
        TraderStore["store.TraderStore"]
        StrategyStore["store.StrategyStore"]
    end
    
    subgraph "Integration Layer"
        MCPClient["mcp.AIClient<br/>AI API Abstraction"]
        TraderInterface["trader.Trader Interface<br/>Exchange Abstraction"]
    end
    
    subgraph "External Systems"
        DB[(GORM DB<br/>SQLite/PostgreSQL)]
        ExchangeAPIs[Exchange APIs]
        AIProviders[AI Model APIs]
    end
    
    Main --> Config
    Main --> Crypto
    Main --> Store
    Main --> TraderMgr
    Main --> APIServer
    
    APIServer --> Auth
    APIServer --> Routes
    Routes --> TraderMgr
    
    TraderMgr --> AutoTrader
    AutoTrader --> MCPClient
    AutoTrader --> TraderInterface
    
    Store --> DB
    TraderInterface --> ExchangeAPIs
    MCPClient --> AIProviders
```
**Sources:** [main.go:23-167](), [api/server.go:21-31](), [manager/trader_manager.go:30-35](), [trader/auto_trader.go:167-193]()

---

## Component Responsibilities

| Component | Primary Responsibility | Key Files |
|-----------|----------------------|-----------|
| `main.go` | System initialization, orchestration, graceful shutdown | [main.go:1-191]() |
| `config.Config` | Environment variable loading, global configuration | [config/config.go:26-56]() |
| `crypto.CryptoService` | AES encryption for sensitive data at rest | [main.go:50-55]() |
| `api.Server` | HTTP API routing, middleware, request handling | [api/server.go:21-31]() |
| `manager.TraderManager` | In-memory trader registry, lifecycle management | [manager/trader_manager.go:30-35]() |
| `trader.AutoTrader` | Individual trading bot instance, decision execution | [trader/auto_trader.go:167-193]() |
| `store.Store` | Database gateway, unified data access | [main.go:76-88]() |
| `trader.Trader` | Interface for multi-exchange support | [trader/auto_trader.go:175]() |

**Sources:** [main.go:23-167](), [api/server.go:20-31](), [manager/trader_manager.go:30-35](), [trader/auto_trader.go:167-193]()

---

## Main Entry Point & Initialization

The `main.go` file orchestrates system startup in a specific sequence to ensure dependencies are initialized correctly:

### Initialization Sequence
```mermaid
sequenceDiagram
    participant Main as main()
    participant Config as config.MustInit()
    participant Crypto as crypto.NewCryptoService()
    participant Store as store.NewWithConfig()
    participant TM as manager.TraderManager
    participant API as api.Server
    
    Main->>Config: Initialize global config
    Config-->>Main: Config ready
    
    Main->>Crypto: Initialize encryption service
    Crypto-->>Main: GlobalCryptoService ready
    
    Main->>Store: Initialize database (SQLite/Postgres)
    Store-->>Main: Store ready
    
    Main->>TM: Create TraderManager
    Main->>TM: LoadTradersFromStore(st)
    
    Main->>API: NewServer(traderManager, st, ...)
    
    Main->>API: Start() goroutine
    
    Note over Main: Wait for SIGINT/SIGTERM
    Main->>TM: StopAll()
```
**Sources:** [main.go:23-167]()

### Initialization Steps

1. **Environment & Config** [main.go:33-46](): Loads `.env` and initializes global `Config` via `config.MustInit()`.
2. **Encryption** [main.go:50-55](): Sets up `CryptoService` before DB to handle `EncryptedString` fields.
3. **Database** [main.go:71-89](): Connects to SQLite or PostgreSQL via GORM and runs migrations.
4. **Trader Management** [main.go:107-112](): Initializes `TraderManager` and hydrates memory from DB.
5. **API Server** [main.go:139-145](): Starts the HTTP server on the configured port.
6. **Graceful Shutdown** [main.go:154-166](): Listens for OS signals to stop traders and the server safely.

For details, see [Main Entry Point & Initialization](#4.1).

**Sources:** [main.go:23-167]()

---

## API Server & Routing

The `api.Server` struct [api/server.go:21-31]() manages the Gin-based HTTP interface. It handles both public data and protected trading operations.

### Route Organization

Routes are divided into functional groups [api/server.go:134-181]():

- **Public**: Health checks, system config, competition leaderboards, market data, and auth (login/register).
- **Protected**: User account management, trader CRUD, and operational controls (start/stop).
- **CORS**: Configurable via `CORS_ALLOWED_ORIGINS` environment variable [api/server.go:70-71]().

For details, see [API Server & Routing](#4.2).

**Sources:** [api/server.go:69-181]()

---

## Trader Manager & Lifecycle

The `manager.TraderManager` [manager/trader_manager.go:30-35]() is the central registry for all `AutoTrader` instances. It ensures that traders marked as `IsRunning` in the database are restored upon system restart [manager/trader_manager.go:119-159]().

| Method | Purpose |
|--------|---------|
| `StartAll()` | Iterates and calls `Run()` on all loaded traders [manager/trader_manager.go:92-105]() |
| `StopAll()` | Gracefully stops all active trading loops [manager/trader_manager.go:108-116]() |
| `AutoStartRunningTraders()` | Restores state for traders previously running [manager/trader_manager.go:119-159]() |
| `GetCompetitionData()` | Aggregates performance data for the leaderboard [manager/trader_manager.go:199-234]() |

For details, see [Trader Manager & Lifecycle](#4.5).

**Sources:** [manager/trader_manager.go:30-196]()

---

## Auto Trader Core

The `trader.AutoTrader` [trader/auto_trader.go:167-193]() is the primary execution unit. It encapsulates the exchange connection (`Trader` interface), the AI client (`mcp.AIClient`), and the strategy logic.

### Trading Loop
Each trader runs an autonomous loop governed by a `ScanInterval` [trader/auto_trader.go:145](). It collects market data, builds a prompt, queries the AI for a decision, and executes resulting orders.

For details, see [Auto Trader Core](#4.3).

**Sources:** [trader/auto_trader.go:72-193]()

---

## AI & Strategy Integration

NOFX decouples the "Decision Maker" (AI) from the "Executioner" (AutoTrader).
- **AI Decision Engine**: Integrates with models like DeepSeek, Qwen, or custom endpoints via an MCP client architecture [trader/auto_trader.go:133-143](). For details, see [AI Decision Engine & MCP Client](#4.4).
- **Strategy Engine**: Processes `StrategyConfig` [trader/auto_trader.go:162]() to provide the AI with filtered market data and quantitative indicators. For details, see [Strategy Engine & Prompt Kernel](#4.6).

**Sources:** [trader/auto_trader.go:133-193]()

---

## Security & Persistence

- **Encryption**: Sensitive API keys are encrypted at rest using `crypto.CryptoService` [main.go:50-55]().
- **Authentication**: Access to the API is secured via JWT with a mandatory minimum secret length of 32 bytes [config/config.go:17-94]().
- **Database**: Supports both SQLite (local) and PostgreSQL (production) via GORM [config/config.go:32-39]().

For details, see [Security & Encryption](#7) and [Database Architecture & Data Persistence](#3.4).

**Sources:** [main.go:50-55](), [config/config.go:14-101]()

---

