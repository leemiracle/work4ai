<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 11 Technical Reference · fetched 2026-11-19 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)

</details>





This section provides complete technical specifications, API documentation, data schemas, and configuration references for the NOFX trading system. It serves as a comprehensive reference for developers integrating with NOFX, extending the system, or troubleshooting issues.

**Purpose**: Document all technical interfaces, data structures, and specifications in a concise, searchable format.

**Scope**: This page provides an overview of technical specifications with quick reference tables and diagrams. For detailed documentation of specific areas:
- API endpoint specifications → [API Endpoint Reference](#11.1)
- Database table schemas and relationships → [Database Schema](#11.2)
- Environment variables and config files → [Configuration Schema](#11.3)
- Exchange integration details → [Exchange-Specific Requirements](#11.4)
- Trading data field definitions → [Trading Data Schema Reference](#11.5)

---

## System Architecture Map

This diagram maps high-level system components to their code locations, bridging natural language concepts to actual code entities.

```mermaid
graph TB
    subgraph "Entry Points"
        MainGo["main.go<br/>System Bootstrap"]
        AppTsx["App.tsx<br/>Frontend Router"]
    end
    
    subgraph "Backend Core (Go)"
        APIServer["api.Server<br/>(api/server.go)"]
        TraderMgr["manager.TraderManager<br/>(manager/trader_manager.go)"]
        AutoTrader["trader.AutoTrader<br/>(trader/auto_trader.go)"]
        StrategyEngine["kernel.StrategyEngine<br/>(kernel/strategy_engine.go)"]
    end
    
    subgraph "Data Layer (Go)"
        StorePackage["store.Store<br/>(store/store.go)"]
        PositionStore["store.PositionStore<br/>(store/position.go)"]
        OrderStore["store.OrderStore<br/>(store/order.go)"]
        TraderStore["store.TraderStore<br/>(store/trader.go)"]
        StrategyStore["store.StrategyStore<br/>(store/strategy.go)"]
        DecisionStore["store.DecisionStore<br/>(store/decision.go)"]
    end
    
    subgraph "Exchange Integrations (Go)"
        TraderInterface["trader.Trader interface<br/>(trader/trader.go)"]
        BinanceImpl["binance.FuturesTrader<br/>(trader/binance/)"]
        HyperliquidImpl["hyperliquid.HyperliquidTrader<br/>(trader/hyperliquid/)"]
        OtherExchanges["OKX, Bybit, Bitget, Gate,<br/>KuCoin, Lighter, Aster, Indodax"]
    end
    
    subgraph "Frontend Core (React)"
        ApiLib["api.ts<br/>(web/src/lib/api.ts)"]
        TypesDef["strategy.ts<br/>(web/src/types/strategy.ts)"]
        StrategyStudio["StrategyStudioPage<br/>(web/src/pages/StrategyStudioPage.tsx)"]
        AITradersPage["AITradersPage<br/>(web/src/pages/)"]
    end
    
    MainGo --> APIServer
    MainGo --> TraderMgr
    APIServer --> StorePackage
    TraderMgr --> AutoTrader
    AutoTrader --> StrategyEngine
    AutoTrader --> TraderInterface
    TraderInterface --> BinanceImpl
    TraderInterface --> HyperliquidImpl
    TraderInterface --> OtherExchanges
    StorePackage --> PositionStore
    StorePackage --> OrderStore
    StorePackage --> TraderStore
    StorePackage --> StrategyStore
    StorePackage --> DecisionStore
    
    AppTsx --> ApiLib
    AppTsx --> StrategyStudio
    AppTsx --> AITradersPage
    ApiLib --> APIServer
    TypesDef -.defines types.-> ApiLib
```

**Sources**: [api/server.go:21-31](), [manager/trader_manager.go:30-35](), [trader/auto_trader.go:166-193](), [main.go:1-167]()

---

## API Route Structure

The following table maps core REST API endpoints to their handler functions, showing the API surface area defined in `api/server.go`.

| HTTP Method | Endpoint | Handler Function | Auth Required | Purpose |
|------------|----------|------------------|---------------|---------|
| **System & Health** |
| `ANY` | `/api/health` | `handleHealth` | No | Health check [api/server.go:137]() |
| `GET` | `/api/config` | `handleGetSystemConfig` | No | System configuration [api/server.go:146]() |
| `GET` | `/api/supported-models` | `handleGetSupportedModels` | No | List AI providers [api/server.go:142]() |
| `GET` | `/api/supported-exchanges` | `handleGetSupportedExchanges` | No | List supported exchange types [api/server.go:143]() |
| **Authentication** |
| `POST` | `/api/register` | `handleRegister` | No | User registration [api/server.go:210]() |
| `POST` | `/api/login` | `handleLogin` | No | User login [api/server.go:211]() |
| **Trader Management** |
| `GET` | `/api/my-traders` | `handleTraderList` | Yes | List user's traders [api/server.go:218]() |
| `POST` | `/api/traders` | `handleCreateTrader` | Yes | Create new trader [api/server.go:221]() |
| `PUT` | `/api/traders/:id` | `handleUpdateTrader` | Yes | Update trader config [api/server.go:223]() |
| **Market Data** |
| `GET` | `/api/klines` | `handleKlines` | No | Candlestick data [api/server.go:175]() |
| `GET` | `/api/symbols` | `handleSymbols` | No | Available symbols [api/server.go:176]() |
| **Competition** |
| `GET` | `/api/competition` | `handlePublicCompetition` | No | Leaderboard data [api/server.go:169]() |
| `GET` | `/api/top-traders` | `handleTopTraders` | No | Top traders [api/server.go:170]() |
| `GET` | `/api/traders` | `handlePublicTraderList` | No | Public trader list [api/server.go:168]() |
| `GET` | `/api/equity-history` | `handleEquityHistory` | No | Equity history for a trader [api/server.go:171]() |
| `POST` | `/api/equity-history-batch` | `handleEquityHistoryBatch` | No | Batch equity history for multiple traders [api/server.go:172]() |
| `GET` | `/api/traders/:id/public-config` | `handleGetPublicTraderConfig` | No | Public trader configuration [api/server.go:173]() |
| **Wallet & Crypto** |
| `POST` | `/api/wallet/validate` | `handleWalletValidate` | No | Validate wallet address [api/server.go:149]() |
| `POST` | `/api/wallet/generate` | `handleWalletGenerate` | No | Generate wallet address [api/server.go:150]() |
| `GET` | `/api/hyperliquid/connect-config` | `handleHyperliquidConnectConfig` | No | Get Hyperliquid builder authorization config [api/server.go:151]() |
| `GET` | `/api/hyperliquid/account` | `handleHyperliquidAccount` | No | Get Hyperliquid account balance summary [api/server.go:152]() |
| `GET` | `/api/hyperliquid/agent` | `handleHyperliquidAgent` | No | Get Hyperliquid approved agent wallets [api/server.go:153]() |
| `POST` | `/api/hyperliquid/submit-exchange` | `handleHyperliquidSubmitExchange` | No | Submit user-signed Hyperliquid approval action [api/server.go:154]() |
| `GET` | `/api/crypto/config` | `cryptoHandler.HandleGetCryptoConfig` | No | Get crypto config [api/server.go:164]() |
| `GET` | `/api/crypto/public-key` | `cryptoHandler.HandleGetPublicKey` | No | Get public key for encryption [api/server.go:165]() |

**Sources**: [api/server.go:134-176]()

---

## Core Data Models

### Database Entity Relationships

The system uses GORM for persistence, supporting both SQLite and PostgreSQL.

```mermaid
erDiagram
    USERS ||--o{ TRADERS : "owns"
    USERS ||--o{ STRATEGIES : "creates"
    
    TRADERS ||--o{ DECISION_RECORDS : "generates"
    TRADERS ||--o{ TRADER_ORDERS : "places"
    TRADERS ||--o{ EQUITY_SNAPSHOTS : "tracks"
    TRADERS }o--|| STRATEGIES : "follows"
    
    DECISION_RECORDS {
        int64 id PK
        string trader_id FK
        int cycle_number
        timestamp timestamp
        string decision_json
        bool success
    }
    
    TRADERS {
        string id PK
        string user_id FK
        string name
        string ai_model_id
        string exchange_id
        string strategy_id FK
        float initial_balance
        bool is_running
    }
```

**Sources**: [manager/trader_manager.go:30-35]()

---

## Technical Specifications

### Global Configuration
Global settings are loaded from environment variables and managed by the `config` package.

| Environment Variable | Description | Default / Requirement |
|----------------------|-------------|-----------------------|
| `JWT_SECRET` | Secret for signing auth tokens | Required (min 32 bytes) [config/config.go:94-101]() |
| `DB_TYPE` | Database driver | `sqlite` or `postgres` [config/config.go:127-129]() |
| `DB_PATH` | SQLite file location | `data/data.db` [config/config.go:81]() |
| `API_SERVER_PORT` | Backend port | `8080` [config/config.go:77]() |
| `TRANSPORT_ENCRYPTION`| Enable client-side RSA encryption | `false` [config/config.go:111-113]() |
| `EXPERIENCE_IMPROVEMENT`| Enable anonymous usage statistics | `true` [config/config.go:117-119]() |
| `ALPACA_API_KEY` | Alpaca API key | Optional [config/config.go:122]() |
| `ALPACA_SECRET_KEY` | Alpaca secret key | Optional [config/config.go:123]() |
| `TWELVEDATA_API_KEY` | TwelveData API key | Optional [config/config.go:124]() |
| `DB_HOST` | PostgreSQL host | `localhost` [config/config.go:82]() |
| `DB_PORT` | PostgreSQL port | `5432` [config/config.go:83]() |
| `DB_USER` | PostgreSQL user | `postgres` [config/config.go:84]() |
| `DB_PASSWORD` | PostgreSQL password | Optional [config/config.go:85]() |
| `DB_NAME` | PostgreSQL database name | `nofx` [config/config.go:86]() |
| `DB_SSLMODE` | PostgreSQL SSL mode | `disable` [config/config.go:87]() |

**Sources**: [config/config.go:26-56](), [config/config.go:75-170]()

### Decision Cycle Lifecycle
The `AutoTrader` manages the trading loop, which executes at defined intervals.

1.  **Trigger**: `ScanInterval` elapsed [trader/auto_trader.go:145]().
2.  **Data Collection**: `StrategyEngine` fetches market data and indicators.
3.  **AI Invocation**: MCP Client sends context to the configured `AIModel` [trader/auto_trader.go:170]().
4.  **Execution**: AI response is parsed into `DecisionAction` and executed via the `Trader` interface.
5.  **Persistence**: Results are logged to `DecisionStore`.

**Sources**: [trader/auto_trader.go:166-193]()

---

## Strategy Configuration Schema

The `StrategyConfig` structure defines the behavior of an AI trader, including data sources and risk parameters.

```typescript
interface StrategyConfig {
  strategy_type?: 'ai_trading' | 'grid_trading';
  language?: 'zh' | 'en';
  coin_source: CoinSourceConfig;
  indicators: IndicatorConfig;
  risk_control: RiskControlConfig;
  prompt_sections?: PromptSectionsConfig;
  grid_config?: GridStrategyConfig | null;
}
```

### Risk Control Constraints
The system distinguishes between code-enforced safety limits and AI-guided suggestions.

| Parameter | Code Enforcement | AI Guided |
|-----------|------------------|-----------|
| `max_positions` | Yes | No |
| `max_margin_usage` | Yes | No |
| `min_position_size` | Yes | No |
| `max_leverage` | No | Yes |
| `min_confidence` | No | Yes |

**Sources**: [trader/auto_trader.go:151-154]()

---

This technical reference provides a high-level overview of the NOFX system architecture and data schemas. For implementation details of specific modules, please refer to the child pages listed in the scope section.

---

