# Page: Overview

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

# Page: Repository Map & Community Docs

# Repository Map & Community Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [docs/README.md](docs/README.md)
- [docs/community/MIGRATION_ANNOUNCEMENT.md](docs/community/MIGRATION_ANNOUNCEMENT.md)
- [docs/community/MIGRATION_ANNOUNCEMENT.zh-CN.md](docs/community/MIGRATION_ANNOUNCEMENT.zh-CN.md)
- [docs/community/OFFICIAL_ACCOUNTS.md](docs/community/OFFICIAL_ACCOUNTS.md)
- [docs/community/README.md](docs/community/README.md)
- [docs/guides/README.md](docs/guides/README.md)
- [docs/guides/README.zh-CN.md](docs/guides/README.zh-CN.md)
- [docs/i18n/README.md](docs/i18n/README.md)
- [docs/i18n/en/TERMS OF SERVICE.md](docs/i18n/en/TERMS OF SERVICE.md)
- [docs/i18n/ja/TERMS OF SERVICE.md](docs/i18n/ja/TERMS OF SERVICE.md)
- [docs/i18n/ru/TERMS OF SERVICE.md](docs/i18n/ru/TERMS OF SERVICE.md)
- [docs/i18n/uk/TERMS OF SERVICE.md](docs/i18n/uk/TERMS OF SERVICE.md)
- [docs/i18n/zh-CN/CONTRIBUTING.md](docs/i18n/zh-CN/CONTRIBUTING.md)
- [docs/i18n/zh-CN/TERMS OF SERVICE.md](docs/i18n/zh-CN/TERMS OF SERVICE.md)
- [docs/legal/AGPL-VIOLATION-REPORT-ChainOpera-EN.md](docs/legal/AGPL-VIOLATION-REPORT-ChainOpera-EN.md)
- [docs/legal/AGPL-VIOLATION-REPORT-ChainOpera.md](docs/legal/AGPL-VIOLATION-REPORT-ChainOpera.md)
- [docs/legal/chainopera-evidence-google-search.png](docs/legal/chainopera-evidence-google-search.png)
- [docs/legal/chainopera-evidence-screenshot.png](docs/legal/chainopera-evidence-screenshot.png)
- [docs/maintainers/PROJECT_MANAGEMENT.md](docs/maintainers/PROJECT_MANAGEMENT.md)
- [docs/maintainers/PROJECT_MANAGEMENT.zh-CN.md](docs/maintainers/PROJECT_MANAGEMENT.zh-CN.md)

</details>



## Purpose & Scope

This wiki page provides a comprehensive tour of the top-level Go backend packages [docs/i18n/zh-CN/CONTRIBUTING.md:316-333]() and the documentation tree (`docs/`) within the NOFX repository [docs/README.md:1-25](). It maps natural language functional requirements to concrete code entities, files, and legal/community assets.

---

## 1. Top-Level Go Packages Tour

The NOFX backend is structured into modular Go packages handling API routing, exchange abstraction, AI decision execution, persistence, and external data ingestion.

```mermaid
graph TD
    subgraph "API & Transport Layer"
    API["api package\n(Gin Server & Handlers)"]
    TELEGRAM["telegram package\n(Bot & Agent Skills)"]
    end

    subgraph "Trading & Strategy Layer"
    TRADER["trader package\n(Exchange Integrations)"]
    KERNEL["kernel package\n(Prompt & Strategy Engine)"]
    end

    subgraph "AI & Data Provider Layer"
    MCP["mcp package\n(AI Model Client & SSE)"]
    PROVIDER["provider package\n(Coinank, Vergex, NOFXOS)"]
    MARKET["market package\n(Data Aggregation & Klines)"]
    end

    subgraph "Persistence Layer"
    STORE["store package\n(Database & SQLite/Postgres)"]
    end

    API --> TRADER
    TRADER --> KERNEL
    KERNEL --> MCP
    TRADER --> STORE
    MARKET --> TRADER
    PROVIDER --> KERNEL
    TELEGRAM --> API
```
*Diagram 1: Go Packages Architectural Topology bridging system responsibilities to codebase packages.*

Sources: [docs/i18n/zh-CN/CONTRIBUTING.md:316-333](), [docs/README.md:1-100]()

### Package Breakdown

1. **`api/`**: Houses the Gin-based HTTP server, endpoint routers, rate limiters, auth middleware, and route handlers. Manages tenant scoping and request validation.
2. **`trader/`**: Implements the core execution loops, order synchronization, position tracking, and exchange-specific adapters (such as Hyperliquid, Binance, Bybit).
3. **`kernel/`**: Contains the prompt engineering engine, strategy configuration schema, position context formatters, and AI decision validation logic.
4. **`store/`**: Manages data persistence via SQLite or PostgreSQL, schema migrations, entity models (users, traders, strategies, orders, positions, equity history), and encrypted field handling.
5. **`mcp /`**: The Model Context Protocol client implementation handling provider registration, SSE streaming, request building, and x402 metered payment interception.
6. **`provider/`**: Ingests external derivative and market intelligence data, including Coinank metrics, Vergex direction boards, and NOFXOS signal providers.
7. **`market/`**: Provides the data aggregation pipeline for klines, timeframes, and HTTP API clients feeding real-time market data to strategies.
8. **`telegram/`**: Implements the Telegram bot interface, agent session handling, and default-deny API allowlists protecting against prompt injection.

Sources: [docs/i18n/zh-CN/CONTRIBUTING.md:316-333]()

---

## 2. Documentation & Community Tree (`docs/`)

The `docs/` directory contains multi-language manuals, legal compliance reports, community guidelines, and bounty programs.

```mermaid
graph TD
    subgraph "Documentation & Community Tree"
    DOCS["docs/ root index\n(docs/README.md)"]
    
    LEGAL["docs/legal/\n(AGPL Violation Reports & TOS)"]
    COMMUNITY["docs/community/\n(Bounties, Accounts & README)"]
    I18N["docs/i18n/\n(Multilingual Translations)"]
    GUIDES["docs/guides/\n(FAQ & Deployment Guides)"]
    end

    DOCS --> LEGAL
    DOCS --> COMMUNITY
    DOCS --> I18N
    DOCS --> GUIDES
```
*Diagram 2: Documentation Tree Mapping to Policy and Community Code Entities.*

Sources: [docs/README.md:1-116](), [docs/community/README.md:1-50]()

### Subdirectory Details

* **`docs/legal/`**: Contains legal notices such as the ChainOpera AGPL-3.0 violation report (`AGPL-VIOLATION-REPORT-ChainOpera-EN.md`) and international Terms of Service (`docs/i18n/en/TERMS OF SERVICE.md`, `docs/i18n/zh-CN/TERMS OF SERVICE.md`) detailing non-custodial disclaimers, restricted geographic regions, and AI output liability waivers [docs/legal/AGPL-VIOLATION-REPORT-ChainOpera-EN.md:1-50](), [docs/i18n/en/TERMS OF SERVICE.md:1-40]().
* **`docs/community/`**: Houses contributor guides, bounty tracking (`bounty-guide.md`, `bounty-hyperliquid.md`, `bounty-aster.md`), and anti-impersonation notices (`OFFICIAL_ACCOUNTS.md`) [docs/community/OFFICIAL_ACCOUNTS.md:1-30](), [docs/community/README.md:40-75]().
* **`docs/i18n/`**: Manages internationalization assets across 7 languages (English, Simplified Chinese, Japanese, Korean, Russian, Ukrainian, Vietnamese), defining naming conventions and translation workflows [docs/i18n/README.md:1-30]().
* **`docs/guides/`**: User-facing tutorials, FAQ files (`faq.en.md`, `faq.zh-CN.md`), and platform setup guides [docs/README.md:30-45]().

Sources: [docs/README.md:1-116](), [docs/community/OFFICIAL_ACCOUNTS.md:1-40](), [docs/i18n/README.md:1-30]()

---

# Page: Key Concepts & Feature Tour

# Key Concepts & Feature Tour

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/i18n/ja/README.md](docs/i18n/ja/README.md)
- [docs/i18n/ko/README.md](docs/i18n/ko/README.md)
- [docs/i18n/ru/README.md](docs/i18n/ru/README.md)
- [docs/i18n/uk/README.md](docs/i18n/uk/README.md)
- [docs/i18n/vi/README.md](docs/i18n/vi/README.md)
- [docs/i18n/zh-CN/README.md](docs/i18n/zh-CN/README.md)
- [screenshots/demo-cover.png](screenshots/demo-cover.png)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



This page provides a comprehensive technical overview of NOFX's headline features, architectural subsystems, and safety guarantees. It bridges natural language user concepts to their underlying Go backend services, React components, and API routing layers.

---

## 1. Autopilot & Guided Launch Preflight

Autopilot is the core orchestration loop that allows an AI model to autonomously scan the market, evaluate strategy rules, and execute trades without manual intervention. Before an Autopilot trader is permitted to start, the backend executes a strict server-side preflight sequence to verify wallet balances, AI fee availability (`$1+ USDC` on Base for `Claw402`), exchange credentials, and builder fee approvals.

The frontend launch workflow is driven by `AutopilotLaunchPanel` [web/src/components/trader/AutopilotLaunchPanel.tsx:79-211], which polls real-time preflight checks and exchange account states.

```mermaid
graph TD
    User["User Action"] -->|Click Autopilot Start| Preflight["runLaunchPreflight() API"]
    Preflight -->|Check AI Wallet| AIWallet["Validate $1+ USDC on Base"]
    Preflight -->|Check Exchange| ExchConn["Verify Hyperliquid/Exchange State"]
    AIWallet -->|Pass| Ready["All Checks Valid"]
    ExchConn -->|Pass| Ready
    Ready -->|Trigger| Launch["launchAutopilot() / api.startTrader()"]
    Launch -->|Execute| AutoTraderLoop["AutoTrader Run Loop (Go Backend)"]

    subgraph "Code Entity Space"
        Preflight
        AIWallet
        ExchConn
        Launch
        AutoTraderLoop
    end
```
*Figure 1: Autopilot Launch and Preflight Data Flow linking frontend triggers to backend execution.*

**Sources:** `README.md:36-41`, `web/src/components/trader/AutopilotLaunchPanel.tsx:79-211`

---

## 2. Strategy Studio & Parameter Customization

The Strategy Studio provides an interactive interface for configuring trading styles, coin universes, technical indicators, leverage clamps, and custom prompts. Configurations are validated through `TraderConfigModal` and stored via `traderApi.updateTrader` [web/src/lib/api/traders.ts:124-142].

Traders can combine any supported AI model with custom indicator sets (RSI, MACD, Bollinger Bands, etc.) and reference direction board feeds from Vergex to form a comprehensive prompt context [README.md:68-70].

```mermaid
graph LR
    UI["StrategyStudioPage UI"] -->|Edit Config| Modal["TraderConfigModal"]
    Modal -->|PUT /api/traders/:id/config| API["traderApi.updateTrader()"]
    API -->|Persist| DB["Store Package (SQLite/PostgreSQL)"]
    DB -->|Load Config| Engine["Kernel Strategy Engine"]

    subgraph "Code Entity Space"
        Modal
        API
        Engine
    end
```
*Figure 2: Strategy Studio configuration data flow.*

**Sources:** `README.md:93`, `web/src/lib/api/traders.ts:124-142`, `web/src/components/trader/AITradersPage.tsx:1-191`

---

## 3. Competition Leaderboard & Public Tracking

NOFX features a multi-trader competition framework where local instances can publish performance stats to a public leaderboard ranked by realized return [README.md:28, 94]. 

Public and private trader listings are fetched via `traderApi.getPublicTraders()` [web/src/lib/api/traders.ts:35-39], attributing each realized P/L record directly to its underlying AI model and strategy configuration. Users can toggle competition participation per trader using `traderApi.toggleCompetition()` [web/src/lib/api/traders.ts:84-90].

**Sources:** `README.md:28, 94`, `web/src/lib/api/traders.ts:35-90`

---

## 4. Terminal Dashboard & Telemetry

The `TerminalDashboard` component [web/src/components/terminal/TerminalDashboard.tsx:107-184] serves as the primary real-time monitoring interface. It aggregates live positions, execution logs, orchestration topology, order books, liquidation maps, and risk radars using periodic `useSWR` polling.

Key sub-components include:
- `OrchestrationTopology`: Displays system health and active agent connections [web/src/components/terminal/TerminalDashboard.tsx:14].
- `OrderBook` & `LiquidationMap`: Real-time depth and cost-basis heatmap tracking for crypto majors and synthetic assets [web/src/components/terminal/TerminalDashboard.tsx:15-16, 26-30].
- `ExecutionLog`: Chronological audit trail of every model decision and order execution [web/src/components/terminal/TerminalDashboard.tsx:18].
- `RiskRadar` & `EdgeProfile`: Live risk exposure metrics and performance edge calculation [web/src/components/terminal/TerminalDashboard.tsx:20-21].

```mermaid
graph TD
    Dashboard["TerminalDashboard.tsx"] -->|SWR Poll 5s-30s| API["api.getFullStats() / api.getPositionHistory()"]
    Dashboard -->|Render Panels| Topo["OrchestrationTopology.tsx"]
    Dashboard -->|Render Charts| Kline["KlineChart.tsx"]
    Dashboard -->|Render Logs| ExecLog["ExecutionLog.tsx"]
    Dashboard -->|Action: Close Pos| CloseAPI["api.closePosition()"]

    subgraph "Code Entity Space"
        Dashboard
        Topo
        Kline
        ExecLog
        CloseAPI
    end
```
*Figure 3: Terminal Dashboard telemetry and data fetching architecture.*

**Sources:** `web/src/components/terminal/TerminalDashboard.tsx:1-184`

---

## 5. Claw402 & x402 Metered AI

Claw402 provides pay-as-you-go AI inference powered by x402 metered payments using USDC on the Base network [README.md:39, 70]. 

The system intercepts 402 Payment Required status codes, validates wallet balances via `AutopilotLaunchPanel` [web/src/components/trader/AutopilotLaunchPanel.tsx:167-180], and performs EIP-712 transaction signing to ensure uninterrupted AI decision cycles. Usage charges are recorded under `ai_charge` accounting in the backend database.

**Sources:** `README.md:39, 70`, `web/src/components/trader/AutopilotLaunchPanel.tsx:99-180`

---

## 6. Risk Engine Guarantees ("The Model Proposes, The Runtime Disposes")

A foundational architectural principle of NOFX is that language models are inherently non-deterministic and untrusted for direct execution. While the AI model proposes trading decisions based on market structure and Vergex direction boards [README.md:68-70], the Go backend runtime clamps every order to hard risk constraints that the model cannot override [README.md:26, 72-82].

```mermaid
graph TD
    AI["AI Model Decision"] -->|JSON Proposal| Runtime["Go Backend Runtime (AutoTrader)"]
    Runtime -->|Enforce Code Limits| RiskEngine["Risk & Safety Enforcement"]
    
    RiskEngine -->|Check| PosLimits["Position Sizing & Max Concurrent Limits"]
    RiskEngine -->|Check| LevClamps["Hard Leverage Caps"]
    RiskEngine -->|Check| ExchProt["Exchange-Side SL/TP Placement"]
    RiskEngine -->|Check| Drawdown["Drawdown Auto-Close Guard"]
    RiskEngine -->|Check| Throttling["Trade Throttling & Re-entry Cooldown"]
    
    PosLimits -->|Valid| Exec["Exchange API Execution"]
    LevClamps -->|Valid| Exec
    ExchProt -->|Valid| Exec
    Drawdown -->|Valid| Exec
    Throttling -->|Valid| Exec

    subgraph "Code Entity Space"
        AI
        Runtime
        RiskEngine
        Exec
    end
```
*Figure 4: Risk Engine enforcement pipeline intercepting model proposals before exchange execution.*

Enforced guarantees include:
- **Position Limits:** Maximum concurrent positions and notional value capped as a ratio of account equity [README.md:76].
- **Leverage Clamps:** Hard leverage caps applied at order-sizing time regardless of model requests [README.md:77].
- **Exchange-Side Protection:** Automatic placement of stop-loss and take-profit orders directly on the exchange immediately following entry [README.md:78].
- **Drawdown Auto-Close:** Automatic position liquidation if profitable trades give back a threshold percentage from their peak [README.md:79].
- **Trade Throttling & Safe Mode:** Minimum hold durations, re-entry cooldowns, and automatic engagement of safe mode after repeated model inference failures [README.md:80-81].

**Sources:** `README.md:26-28, 68-84`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



This page provides an overview of the installation, configuration, and initial login process for the NOFX AI Trading Operating System. It serves as the parent guide for setting up your trading environment, configuring environment variables, managing user authentication, and launching your first trading session.

For detailed deployment instructions, see [Installation & Deployment](#2.1). For comprehensive environment options, see [Configuration Guide](#2.2). For user registration and security controls, see [Authentication & User Management](#2.3). For beginner onboarding and automated setups, see [Onboarding & Autopilot Quickstart](#2.4).

---

## Deployment & Installation Overview

NOFX supports multiple deployment targets ranging from automated one-click scripts for Linux/macOS to containerized Docker Compose stacks and manual source builds. 

### Deployment Architecture & Scripts
This diagram bridges deployment concepts in natural language to their corresponding shell scripts and container specifications in the codebase.

```mermaid
graph TB
    subgraph "Deployment Methods (Natural Language Space)"
        OneClick["One-Click Local Setup"]
        ComposeDeploy["Docker Compose Stack"]
        RailwayCloud["Cloud Deployment"]
        ManualBuild["Manual Developer Build"]
    end

    subgraph "Code Entity Space"
        InstallSH["install.sh"]
        ComposeProd["docker-compose.prod.yml"]
        StartSH["start.sh"]
        DockerBackend["docker/Dockerfile.backend"]
        GoMain["main.go"]
    end

    OneClick --> InstallSH
    InstallSH --> ComposeProd
    ComposeDeploy --> StartSH
    RailwayCloud --> DockerBackend
    ManualBuild --> GoMain
```

Sources: [install.sh:1-30](), [docker-compose.prod.yml:1-15](), [start.sh:1-25](), [docker/Dockerfile.backend:1-15](), [main.go:1-20]()

For complete details on choosing and executing a deployment method, refer to [Installation & Deployment](#2.1).

---

## Configuration & Environment Management

The system relies on an environment configuration file (`.env`) copied from the template `.env.example`. This file defines server ports, database connections, and cryptographic keys required for secure operations.

Key configuration parameters managed at startup include:
- **Server Ports**: `NOFX_BACKEND_PORT` (default `8080`) and `NOFX_FRONTEND_PORT` (default `3000`) [ .env.example:8-12]().
- **Cryptographic Keys**: `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY` used for encrypting API keys at rest in the database [ .env.example:21-38]().
- **Database Selection**: Configurable via `DB_TYPE` supporting SQLite (`data/data.db`) or PostgreSQL [ .env.example:55-66]().

For detailed instructions on configuring environment variables, validating config loaders, and tuning security flags, see [Configuration Guide](#2.2).

Sources: [.env.example:1-66]()

---

## Authentication & User Management

NOFX uses token-based authentication with JSON Web Tokens (JWT) issued upon successful login. For security hardening, destructive operations such as password resets and account wipes are restricted to local CLI commands rather than public HTTP endpoints.

### Authentication & CLI Recovery Flow
This diagram maps authentication user interfaces to their backend handlers and CLI administrative safeguards.

```mermaid
graph LR
    subgraph "User Interaction (Natural Language Space)"
        LoginWeb["Web Login Interface"]
        PasswordRecovery["Password Recovery Guidance"]
        AccountWipe["Account Reset Request"]
    end

    subgraph "Code Entity Space"
        LoginPageCode["web/src/components/auth/LoginPage.tsx"]
        ResetPageCode["web/src/components/auth/ResetPasswordPage.tsx"]
        CLIAdmin["cli.go (nofx reset-password / reset-account)"]
    end

    LoginWeb --> LoginPageCode
    PasswordRecovery --> ResetPageCode
    AccountWipe --> CLIAdmin
```

Sources: [web/src/components/auth/LoginPage.tsx:40-47](), [web/src/components/auth/ResetPasswordPage.tsx:9-11]()

For details on registration controls, JWT configuration, and session management, see [Authentication & User Management](#2.3).

---

## Onboarding & Autopilot Quickstart

Once the system is running and you have logged in through the web terminal, the onboarding flow introduces new users to the interface. You can configure exchange credentials, link AI model providers, and launch your first automated trading session using the Autopilot preflight sequence.

For a complete walkthrough of the beginner onboarding flow, guest launch pages, and live trader activation, see [Onboarding & Autopilot Quickstart](#2.4).

Sources: [web/src/components/auth/LoginPage.tsx:1-65]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This page provides a high-level overview of the available installation and deployment options for the NOFX AI Trading System. It summarizes the deployment architecture, prerequisites, and high-level comparison of approaches, helping administrators choose the appropriate method for their environment.

As a parent overview, this page introduces the primary deployment pathways. For deep technical instructions and step-by-step procedures, refer to the dedicated child pages:
- **Fast Local Setup**: For using `install.sh` and `start.sh` on Linux/macOS with automated key generation, see [One-Click Local Installation](#2.1.1).
- **Container Orchestration**: For managing `docker-compose.yml`, `docker-compose.prod.yml`, environment files, networking, and the Nginx frontend proxy, see [Docker Compose Deployment](#2.1.2).
- **Cloud Hosting**: For deploying via `Dockerfile.railway`, `railway/start.sh`, and `railway.toml`, see [Railway Cloud Deployment](#2.1.3).
- **Source Compilation**: For manual builds using Go, npm, and `Makefile` targets, see [Manual Installation for Developers](#2.1.4).

For subsequent setup steps, see [Configuration Guide](#2.2).

---

## System Architecture Overview

The NOFX deployment unit consists of two primary runtime containers (`nofx-trading` backend and `nofx-frontend` Nginx/React) communicating over a bridge network, backed by a persistent SQLite data volume (`data/data.db`) [docker-compose.yml:3-56]().

```mermaid
graph TB
    subgraph "NOFX_Deployment_Unit"
        [Frontend_Service] -->|"(Container: nofx-frontend)"| Nginx["Nginx + React SPA<br/>Port 3000"]
        [Backend_Service] -->|"(Container: nofx-trading)"| Gin["Go Binary + TA-Lib<br/>Port 8080"]
        [Data_Volume] -->|"(Host Path: ./data)"| SQLite["SQLite DB: data.db<br/>decision_logs/"]
    end
    
    subgraph "External_Dependencies"
        AIProviders["AI Model APIs<br/>DeepSeek, Qwen, GPT, etc."]
        Exchanges["Exchange APIs<br/>Binance, Hyperliquid, etc."]
    end
    
    subgraph "User_Access"
        Browser["Web Browser"]
    end
    
    Browser -->|"HTTP :3000"| Nginx
    Nginx -->|"Proxy /api/*"| Gin
    Gin --> SQLite
    Gin -->|HTTPS| AIProviders
    Gin -->|HTTPS| Exchanges
    
    SQLite -.->|Persists| Gin
```

**Deployment Architecture: Three-Component System**

Sources: [docker-compose.yml:1-52](), [docker-compose.prod.yml:11-56]()

---

## Deployment Options Overview

NOFX supports four deployment pathways, each tailored for different operational scenarios:

| Method | Target Use Case | Complexity | Time to Deploy | Details Link |
|--------|-----------------|------------|----------------|--------------|
| **One-Click Install** | Production servers, VPS, local evaluation | ⭐ Easy | ~2 minutes | [One-Click Local Installation](#2.1.1) |
| **Docker Compose** | Custom container topologies, local multi-service testing | ⭐⭐ Medium | ~5 minutes | [Docker Compose Deployment](#2.1.2) |
| **Railway Cloud** | Cloud hosting without dedicated server maintenance | ⭐ Easy | ~3 minutes | [Railway Cloud Deployment](#2.1.3) |
| **Manual Source Build** | Source code modification, local development, debugging | ⭐⭐⭐ Hard | ~15 minutes | [Manual Installation for Developers](#2.1.4) |

Sources: [install.sh:1-240](), [start.sh:1-250](), [docker-compose.prod.yml:1-10]()

---

## Deployment Decision Tree

The decision tree below outlines how system requirements map to the appropriate deployment workflow.

```mermaid
graph TD
    Start{{"Deployment Scenario?"}}
    
    Start -->|"Quick testing locally"| LocalTest["One-Click Install<br/>install.sh script"]
    Start -->|"Production server"| ProdServer{{"Server access?"}}
    Start -->|"No server management"| Cloud["Railway Cloud Deploy<br/>Dockerfile.railway"]
    Start -->|"Development work"| DevSetup["Manual Install<br/>Go + Node.js"]
    
    ProdServer -->|"Have SSH access"| ServerSSH["One-Click Install<br/>curl install.sh"]
    ProdServer -->|"Docker already configured"| DockerManual["Docker Compose<br/>docker-compose.prod.yml"]
    
    LocalTest --> Verify{{"Verify deployment"}}
    ServerSSH --> Verify
    DockerManual --> Verify
    Cloud --> Verify
    DevSetup --> Verify
    
    Verify -->|"http://localhost:3000"| Success["System Running<br/>Proceed to Config"]
```

**Decision Tree: Choosing the Right Deployment Method**

Sources: [install.sh:34-61](), [start.sh:42-65](), [docker-compose.prod.yml:1-10]()

---

## Configuration and Environment Setup

All deployment methods require a configured `.env` file derived from `.env.example` [.env.example:1-3](). The environment files govern server ports, timezones, and critical cryptographic secrets such as `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY` [.env.example:5-38](). 

For automated scripts like `start.sh`, missing keys are automatically generated using `openssl` on initial execution [start.sh:129-171](). For detailed configuration properties, transport encryption flags, and database backend selection, see [Configuration Guide](#2.2).

Sources: [.env.example:1-66](), [start.sh:129-171](), [install.sh:81-122]()

---

## Networking, Ports, and Health Checks

Services communicate over an isolated bridge network (`nofx-network`), mapping container ports to host interfaces [docker-compose.yml:28-59](). 

### Port Mappings
- **Frontend (Nginx)**: Maps host port (default `3000`) to container port `80` [docker-compose.yml:44-45]()
- **Backend API (Gin)**: Maps host port (default `8080`) to container port `8080` [docker-compose.yml:10-11]()

### Health Checks
Both containers declare automated health check routines using `wget` against internal liveness endpoints (`/api/health` on the backend and `/health` on the frontend proxy) [docker-compose.yml:30-35, 50-55]().

Sources: [docker-compose.yml:10-55](), [docker/Dockerfile.backend:67-68]()

---

# Page: One-Click Local Installation

# One-Click Local Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This document specifies the implementation of the one-click local installation mechanism for NOFX using `start.sh` and `install.sh`. It covers dependency validation, automated environment bootstrapping, cryptographic key generation (`JWT_SECRET`, `DATA_ENCRYPTION_KEY`, `RSA_PRIVATE_KEY`), directory permission hardening, and Docker Compose orchestration (`docker-compose.yml`, `docker-compose.prod.yml`) on Linux and macOS hosts.

---

## Prerequisites & System Requirements

### Required Software & Binaries

| Requirement | Minimum Version | Code/Binary Reference | Purpose |
|-------------|----------------|------------------------|---------|
| **Docker** | 20.10+ | `check_docker()` [start.sh:57-65]() | Container runtime engine daemon |
| **Docker Compose** | 2.0+ or 1.29+ | `detect_compose_cmd()` [start.sh:42-52]() | Multi-container service orchestration |
| **OpenSSL** | 1.1+ | `check_encryption()` [start.sh:129-171]() | Cryptographic key generation |
| **curl** | Any recent | `install.sh` [install.sh:7-10]() | Remote script retrieval |
| **Bash** | 4.0+ | `start.sh` [start.sh:1-1]() | Shell execution environment |

### Supported Operating Systems & Resources

- **Linux**: Ubuntu 18.04+, Debian 10+, CentOS 8+, Fedora 32+ (uses standard GNU `sed`)
- **macOS**: 10.15+ (Catalina or newer) (uses BSD `sed` in-place handling via `set_env_var()`) [start.sh:112-114]()
- **Hardware Resources**: Minimum 2 GB RAM, 2 CPU cores, 5 GB free disk space.

Sources: [start.sh:42-65](), [start.sh:112-114](), [start.sh:129-171](), [install.sh:7-10]()

---

## Installation & Execution Scripts

The repository provides two primary entry points for deployment:
1. **`start.sh`**: Local management wrapper script used when cloning the repository directly.
2. **`install.sh`**: Remote one-line installer that downloads production compose specifications (`docker-compose.prod.yml`) and initializes local `.env` variables.

### Local Execution via `start.sh`

```bash
chmod +x start.sh
./start.sh start
```

### Automated Setup Flow Implementation

The installation script executes a deterministic validation and bootstrap pipeline:
1. **Docker Engine Check**: `check_docker()` verifies the Docker daemon is responsive and resolves the compose command (`docker compose` or `docker-compose`) [start.sh:42-65]().
2. **Environment File Bootstrapping**: `check_env()` inspects for an existing `.env` file; if absent, it clones `.env.example` [start.sh:70-77]().
3. **Cryptographic Key Generation**: `check_encryption()` evaluates `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY`. If unconfigured or containing placeholder values, it invokes `openssl rand -base64 32` and `openssl genrsa 2048` [start.sh:129-171]().
4. **Data Directory Preparation**: `check_database()` creates the `data/` persistence directory with `700` permission mode [start.sh:195-203]().
5. **Container Orchestration**: Invokes `$COMPOSE_CMD up -d` to spin up backend (`nofx`) and frontend (`nofx-frontend`) services [start.sh:213-237]().

---

## Installation Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Script as "start.sh"
    participant Env as ".env"
    participant Docker as "DockerEngine"

    User->>Script: "./start.sh start"
    Script->>Script: "check_docker()"
    Note right of Script: Resolves COMPOSE_CMD
    
    Script->>Script: "check_env()"
    alt ".env missing"
        Script->>Env: "cp .env.example .env"
    end

    Script->>Script: "check_encryption()"
    alt "Keys missing or placeholder"
        Script->>Script: "openssl rand -base64 32"
        Script->>Env: "set_env_var JWT_SECRET"
        Script->>Env: "set_env_var DATA_ENCRYPTION_KEY"
        Script->>Script: "openssl genrsa 2048"
        Script->>Env: "set_env_var RSA_PRIVATE_KEY"
    end

    Script->>Script: "check_database()"
    Script->>Docker: "install -m 700 -d data"
    
    Script->>Docker: "$COMPOSE_CMD up -d"
    Docker-->>User: "Services running on NOFX_FRONTEND_PORT and NOFX_BACKEND_PORT"
```

Sources: [start.sh:42-65](), [start.sh:70-77](), [start.sh:129-171](), [start.sh:195-203](), [start.sh:213-237]()

---

## Running System Architecture

```mermaid
graph TB
    subgraph "Host_System"
        FS_DATA["./data/ (Volume)"]
        FS_ENV[".env (Config)"]
    end
    
    subgraph "Docker_Network: nofx-network"
        direction TB
        FE["Container: nofx-frontend"]
        BE["Container: nofx-trading"]
    end

    User((UserBrowser)) -->|":3000 (NOFX_FRONTEND_PORT)"| FE
    FE -->|Proxy /api| BE
    BE -->|Mounts /app/data| FS_DATA
    BE -->|Mounts /app/.env| FS_ENV
    
    subgraph "Backend_Entity: nofx-trading"
        API["API Server (:8080)"]
        Health["/api/health"]
    end
    
    BE --- API
    BE --- Health
```

Sources: [docker-compose.yml:1-59](), [start.sh:176-190]()

---

## Verification & Health Checking

### 1. Container Health Status
The backend service (`nofx-trading`) defines an internal container health check executing a `wget` probe against `http://localhost:8080/api/health` every 30 seconds [docker-compose.yml:30-35]().

### 2. Port Binding Validation
Port mappings are resolved from environment variables:
- **Frontend Port**: `NOFX_FRONTEND_PORT` (default `3000`) mapped to container port `80` [docker-compose.yml:45-45]().
- **Backend Port**: `NOFX_BACKEND_PORT` (default `8080`) mapped to container port `8080` [docker-compose.yml:11-11]().

### 3. Cryptographic Verification
Ensure keys are securely populated in `.env` [start.sh:129-171]():
- `JWT_SECRET`: Used by Gin middleware for session verification [.env.example:23-23]().
- `DATA_ENCRYPTION_KEY`: Used for AES-256 field-level encryption of exchange API keys in SQLite/PostgreSQL [.env.example:32-32]().
- `RSA_PRIVATE_KEY`: Used for end-to-end payload decryption from the browser client [.env.example:38-38]().

Sources: [docker-compose.yml:11-35](), [docker-compose.yml:45-45](), [start.sh:129-171](), [.env.example:21-38]()

---

## Management Commands Reference

The `start.sh` script exposes operational subcommands wrapping Docker Compose:

| Command | Action Performed | Implementation Source |
|---------|------------------|----------------------|
| `./start.sh start` | Starts all services in background | `$COMPOSE_CMD up -d` [start.sh:213]() |
| `./start.sh stop` | Gracefully stops containers | `$COMPOSE_CMD down` [start.sh:239]() |
| `./start.sh restart` | Restarts container cluster | `stop` followed by `start` [start.sh:246]() |
| `./start.sh logs` | Tails container logs | `$COMPOSE_CMD logs -f` [start.sh:253]() |
| `./start.sh status` | Inspects container health | `docker ps` & health probes [start.sh:260]() |
| `./start.sh update` | Pulls latest registry images | `$COMPOSE_CMD pull` [start.sh:290]() |

Sources: [start.sh:213-290]()

---

## Data Persistence & Security Hardening

- **Database Storage**: SQLite database persists at `./data/data.db`, bind-mounted into `/app/data` inside the backend container [docker-compose.yml:21-21]().
- **File Permissions**: `check_encryption()` sets `.env` file permissions to `600` (Owner read/write only) [start.sh:170-170]().
- **Environment Bind-Mount**: `.env` is explicitly mounted into the container to allow beginner onboarding flows to persist agent wallets back to the host filesystem [docker-compose.yml:15-20]().
- **Timezone Synchronization**: Container timezones are synchronized with the host via `/etc/localtime:ro` and the `TZ` environment variable [docker-compose.yml:22-26]().

Sources: [docker-compose.yml:15-26](), [start.sh:170-170]()

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/pr-checks-comment.yml](.github/workflows/pr-checks-comment.yml)
- [.github/workflows/pr-docker-check.yml](.github/workflows/pr-docker-check.yml)
- [.github/workflows/pr-docker-compose-healthcheck.yml](.github/workflows/pr-docker-compose-healthcheck.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cli.go](cli.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker-compose.stable.yml](docker-compose.stable.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install-stable.sh](install-stable.sh)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose & Scope

This document provides comprehensive technical documentation for deploying NOFX using Docker Compose. Docker Compose serves as the recommended deployment mechanism for local development, self-hosted VPS environments, and production installations that do not utilize cloud-managed platforms.

The deployment establishes a multi-container topology comprising backend and frontend services connected via a dedicated bridge network (`nofx-network`) [docker-compose.yml:1-59](). This structure ensures operational isolation, clear dependency management, and persistent data storage through host-mounted volumes.

Sources: [docker-compose.yml:1-59](), [start.sh:1-65]()

---

## Architecture & Service Topology

The Docker Compose configuration defines two primary services: the Go-based backend (`nofx`) and the Nginx-based frontend (`nofx-frontend`) [docker-compose.yml:1-56](). In production setups, pre-built images from the GitHub Container Registry are utilized [docker-compose.prod.yml:1-53]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"["Natural Language Space: Deployment Environment"]
        User["User Administrator"]
        ManagementScript["Management Script<br/>start.sh / install.sh"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space: Docker Compose & Containers"]
        EnvFile[".env File<br/>.env.example"]
        DataVolume["Host Volume<br/>./data/data.db"]
        
        subgraph "docker-compose.yml"
            BackendService["Service: nofx<br/>docker/Dockerfile.backend"]
            FrontendService["Service: nofx-frontend<br/>docker/Dockerfile.frontend"]
        end

        subgraph "Containers"
            GoApp["Go Backend Server<br/>nofx-trading :8080"]
            NginxServer["Nginx Frontend<br/>nofx-frontend :3000->80"]
        end
    end

    User -->|Executes| ManagementScript
    ManagementScript -->|Reads/Writes| EnvFile
    EnvFile -->|env_file config| GoApp
    DataVolume -->|Mounts /app/data| GoApp
    BackendService -->|Builds| GoApp
    FrontendService -->|Builds| NginxServer
    NginxServer -->|Proxy /api/*| GoApp
```

Sources: [docker-compose.yml:1-56](), [docker-compose.prod.yml:1-53](), [docker/Dockerfile.backend:1-70]()

### Service Specification Table

| Service Name | Container Name | Source / Image | Internal Port | Host Port Mapping | Health Check Endpoint |
|--------------|----------------|----------------|---------------|-------------------|----------------------|
| `nofx` | `nofx-trading` | `./docker/Dockerfile.backend` (or `ghcr.io/.../nofx-backend:latest`) [docker-compose.yml:4-6](), [docker-compose.prod.yml:13]() | `8080` | `${NOFX_BACKEND_PORT:-8080}:8080` [docker-compose.yml:10-11]() | `http://localhost:8080/api/health` [docker-compose.yml:31]() |
| `nofx-frontend` | `nofx-frontend` | `./docker/Dockerfile.frontend` (or `ghcr.io/.../nofx-frontend:latest`) [docker-compose.yml:39-41](), [docker-compose.prod.yml:38]() | `80` | `${NOFX_FRONTEND_PORT:-3000}:80` [docker-compose.yml:44-45]() | `http://127.0.0.1/health` [docker-compose.yml:51]() |

Sources: [docker-compose.yml:1-56](), [docker-compose.prod.yml:1-53]()

---

## Volume & Data Persistence Mapping

To prevent data loss across container lifecycle events, NOFX mounts host directories into the backend container [docker-compose.yml:14-22]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Data Persistence Layer"]
        HostData["Host Directory: ./data"]
        HostEnv["Host Configuration: .env"]
        HostTime["Host Timezone: /etc/localtime"]
    end

    subgraph "CodeEntitySpace"["Container Mount Points (nofx-trading)"]
        ContainerData["/app/data<br/>SQLiteDB: data.db & Logs"]
        ContainerEnv["/app/.env<br/>Runtime Env & Wallet Keys"]
        ContainerTime["/etc/localtime<br/>Read-Only TZ Sync"]
    end

    HostData -->|Volume Mount| ContainerData
    HostEnv -->|Bind Mount| ContainerEnv
    HostTime -->|Read-Only Mount| ContainerTime
```

Sources: [docker-compose.yml:14-22](), [logger/logger.go:88-95]()

### Volume Breakdown

- **`.env` Bind Mount**: The host `.env` file is mounted directly into `/app/.env`. This enables onboarding routines (such as `persistBeginnerWalletEnv`) to write generated `CLAW402_WALLET_*` keys back to the host, preventing key regeneration on every container restart [docker-compose.yml:15-20]().
- **`./data` Volume**: Maps the SQLite database (`data.db`) and log files (`nofx_YYYY-MM-DD.log`) to the host [docker-compose.yml:21](), [logger/logger.go:88-95]().
- **Timezone Sync**: `/etc/localtime` is mounted in read-only mode to ensure log timestamps align with the host system timezone [docker-compose.yml:22]().

Sources: [docker-compose.yml:14-22](), [logger/logger.go:88-95]()

---

## Environment Configuration & Key Generation

The application depends on strict environment parameters defined in `.env` (seeded from `.env.example`) [.env.example:1-66](). Management scripts (`start.sh` and `install.sh`) automatically generate missing cryptographic keys using `openssl` [start.sh:129-171](), [install.sh:81-122]().

### Required Cryptographic Keys

1. **`JWT_SECRET`**: 32-byte Base64-encoded string used for signing authentication tokens [start.sh:134-140](), [.env.example:21-23]().
2. **`DATA_ENCRYPTION_KEY`**: 32-byte Base64-encoded AES key used for at-rest encryption of exchange API keys within the database [start.sh:142-148](), [.env.example:29-32]().
3. **`RSA_PRIVATE_KEY`**: 2048-bit RSA private key (PEM format, single-line escaped with `\n`) for end-to-end transport encryption from the browser [start.sh:150-156](), [.env.example:34-38]().

### Configuration Environment Variables Reference

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `NOFX_BACKEND_PORT` | `8080` | Port exposed by the Go API server [docker-compose.yml:11]() |
| `NOFX_FRONTEND_PORT` | `3000` | Port exposed by the Nginx frontend container [docker-compose.yml:45]() |
| `TZ` | `Asia/Shanghai` | Runtime timezone for logging and scheduler [docker-compose.yml:26]() |
| `AI_MAX_TOKENS` | `8000` | Maximum token ceiling for LLM completions [docker-compose.yml:27]() |
| `DB_TYPE` | `sqlite` | Persistence engine selection (`sqlite` or `postgres`) [.env.example:55, 65]() |
| `DB_PATH` | `data/data.db` | File path for SQLite backend storage [.env.example:66]() |
| `TRANSPORT_ENCRYPTION` | `false` | Enables Web Crypto API client-side payload encryption [.env.example:44-49]() |

Sources: [start.sh:129-190](), [.env.example:1-66](), [docker-compose.yml:1-36]()

---

## Networking & Nginx Frontend Container

The frontend container (`nofx-frontend`) runs Nginx to serve static React assets and reverse-proxy API requests to the backend service [docker-compose.yml:37-56]().

- **Bridge Network**: Both `nofx` and `nofx-frontend` reside on `nofx-network` [docker-compose.yml:28-29, 46-47](). Nginx resolves the backend service internally via the container hostname `nofx` or `http://nofx:8080`.
- **Health Checks**: The frontend container runs a health check against `http://127.0.0.1/health` [docker-compose.yml:50-55](), while the backend verifies `http://localhost:8080/api/health` [docker-compose.yml:30-35]().

Sources: [docker-compose.yml:28-56]()

---

## Deployment Workflows

### Manual Management via `start.sh`

The `./start.sh` script validates Docker availability, checks environment files, ensures cryptographic keys are present, and controls container lifecycles [start.sh:42-171, 208-237]().

```bash
# Start Docker Compose services in detached mode
./start.sh start

# Stop running services
./start.sh stop

# Restart services
./start.sh restart

# Stream container logs
./start.sh logs
```

Sources: [start.sh:1-237]()

### One-Click Production Installation

For automated production setup, the `install.sh` script fetches `docker-compose.prod.yml`, initializes the `.env` file, pulls images, and offers an interactive option to clear legacy trading tables (`trader_fills`, `trader_orders`, `trader_positions`) from SQLite before startup [install.sh:1-218]().

Sources: [install.sh:1-218](), [docker-compose.prod.yml:1-53]()

---

Sources: [docker-compose.yml:1-59](), [docker-compose.prod.yml:1-53](), [start.sh:1-237](), [install.sh:1-218](), [.env.example:1-66](), [logger/logger.go:1-120](), [docker/Dockerfile.backend:1-70]()

---

# Page: Railway Cloud Deployment

# Railway Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.railway](Dockerfile.railway)
- [railway.toml](railway.toml)
- [railway/start.sh](railway/start.sh)

</details>



## Purpose and Scope

This document covers deploying NOFX to the cloud using Railway with the unified Docker image (`Dockerfile.railway`) [Dockerfile.railway:1-40](). Railway deployment consolidates the frontend and backend into a single container where Nginx serves static assets and proxies API traffic [railway/start.sh:16-45](). This approach simplifies deployment while maintaining internal service separation and automated cryptographic key generation [railway/start.sh:8-14]().

For local multi-container setups, see [Docker Compose Deployment](#2.1.2). For fast local scripts, see [One-Click Local Installation](#2.1.1).

---

## Railway Architecture Overview

Railway deployment runs both Nginx and the backend Go binary as child processes inside a single container managed by a startup shell script [railway/start.sh:47-53]().

### Railway Deployment vs Docker Compose

| Aspect | Railway Deployment | Docker Compose Deployment |
|--------|-------------------|---------------------------|
| **Containers** | Single all-in-one container | Two separate containers (`nofx`, `nofx-frontend`) |
| **Nginx** | Runs as process inside container | Separate container with static files |
| **Backend** | Runs as process on port `8081` [railway/start.sh:48-48]() | Runs in dedicated container on port `8080` |
| **Port Binding** | Dynamic via `$PORT` environment variable [railway/start.sh:5-5]() | Fixed ports (`8080`, `3000`) |
| **Configuration** | Generated dynamically by `start.sh` [railway/start.sh:16-45]() | Static `nginx.conf` in frontend image |
| **Database** | SQLite (volume) [Dockerfile.railway:32-32]() or PostgreSQL | SQLite (volume mount) or PostgreSQL |
| **Key Generation** | Automatic via OpenSSL if missing [railway/start.sh:8-14]() | Manual via `.env` file |

```mermaid
graph TB
    subgraph "Natural Language Space: Railway All-In-One Container"
        RC["Railway Cloud Instance"]
        SS["Startup Orchestrator railway/start.sh"]
        NG["Nginx Reverse Proxy Process"]
        BE["Go Backend Process /app/nofx"]
        DB["SQLite Storage /app/data/data.db"]
    end

    RC --> SS
    SS --> NG
    SS --> BE
    NG -->|"proxy_pass /api/"| BE
    BE --> DB

    style RC fill:#ffffff,stroke:#000000,stroke-width:1px
    style SS fill:#ffffff,stroke:#000000,stroke-width:1px
    style NG fill:#ffffff,stroke:#000000,stroke-width:1px
    style BE fill:#ffffff,stroke:#000000,stroke-width:1px
    style DB fill:#ffffff,stroke:#000000,stroke-width:1px
```

Sources: [Dockerfile.railway:1-40](), [railway/start.sh:1-57](), [railway.toml:1-8]()

---

## Dockerfile Architecture

The `Dockerfile.railway` utilizes a multi-stage build pattern to merge pre-built GHCR artifacts into an Alpine base container [Dockerfile.railway:1-40]().

### Dockerfile.railway Build Stages

```mermaid
graph TB
    subgraph "Stage 1: Backend Extraction"
        BImage["ghcr.io/nofxaios/nofx/nofx-backend:latest"] --> BBin["/app/nofx"]
        BImage --> BTALib["/usr/local/lib/libta_lib*"]
    end
    
    subgraph "Stage 2: Frontend Extraction"
        FImage["ghcr.io/nofxaios/nofx/nofx-frontend:latest"] --> FStatic["/usr/share/nginx/html"]
    end
    
    subgraph "Stage 3: Final Runtime Image"
        Alpine["alpine:latest"] --> Pkgs["apk add ca-certificates, tzdata, sqlite, nginx, openssl"]
        BBin --> CopyBin["/app/nofx"]
        BTALib --> CopyLibs["/usr/local/lib/libta_lib*"]
        FStatic --> CopyStatic["/usr/share/nginx/html"]
        Pkgs --> Script["/app/start.sh"]
    end
```

Sources: [Dockerfile.railway:1-40]()

---

## Startup Script Mechanics

The `railway/start.sh` script manages runtime initialization, generating ephemeral keys if not supplied and building the Nginx configuration [railway/start.sh:1-57]().

### start.sh Execution Flow

```mermaid
sequenceDiagram
    participant Railway as "Railway Platform"
    participant Script as "railway/start.sh"
    participant OpenSSL as "openssl"
    participant NginxConf as "/etc/nginx/http.d/default.conf"
    participant Backend as "/app/nofx (Port 8081)"
    participant Nginx as "nginx process"
    
    Railway->>Script: "Execute with $PORT"
    Script->>Script: "Check $RSA_PRIVATE_KEY"
    alt Key missing
        Script->>OpenSSL: "openssl genrsa 2048"
        OpenSSL-->>Script: "RSA private key"
    end
    
    Script->>Script: "Check $DATA_ENCRYPTION_KEY"
    alt Key missing
        Script->>OpenSSL: "openssl rand -base64 32"
        OpenSSL-->>Script: "AES-256 key"
    end
    
    Script->>NginxConf: "Write server block listening on $PORT"
    Script->>Backend: "API_SERVER_PORT=8081 /app/nofx &"
    Script->>Nginx: "Start nginx in foreground"
```

Sources: [railway/start.sh:1-57]()

---

## Dynamic Nginx Configuration

Nginx configuration is generated on boot to bind to Railway's dynamic `PORT` environment variable [railway/start.sh:16-45]().

```nginx
server {
    listen $PORT;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;
    gzip on;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8081/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /health {
        return 200 'OK';
        add_header Content-Type text/plain;
    }
}
```

Sources: [railway/start.sh:16-45]()

---

## Railway Platform Configuration

The `railway.toml` configuration file establishes build rules and health check timeouts [railway.toml:1-8]().

```toml
[build]
dockerfilePath = "Dockerfile.railway"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 60
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 3
```

Sources: [railway.toml:1-8]()

---

# Page: Manual Installation for Developers

# Manual Installation for Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [trader/hyperliquid/builder_fee_test.go](trader/hyperliquid/builder_fee_test.go)
- [trader/hyperliquid/client_init.go](trader/hyperliquid/client_init.go)
- [trader/hyperliquid/client_init_test.go](trader/hyperliquid/client_init_test.go)
- [trader/hyperliquid/trader.go](trader/hyperliquid/trader.go)
- [trader/hyperliquid/trader_sync.go](trader/hyperliquid/trader_sync.go)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/test/setup.ts](web/src/test/setup.ts)
- [web/vitest.config.ts](web/vitest.config.ts)

</details>



This guide covers installing NOFX from source code for development purposes. This method provides full control over the build process and is suitable for developers who need to modify the codebase or debug the system. For production deployments, see [One-Click Local Installation](2.1.1) or [Docker Compose Deployment](2.1.2). For post-installation configuration, see [Configuration Guide](2.2).

---

## Prerequisites

NOFX requires specific language runtimes and build tools to run from source:

| Component | Version | Purpose | Code Entity / Reference |
|-----------|----------------|---------|-------------------------|
| **Go** | 1.25.11+ | Backend API server and trading engine | `[go.mod:3]()` |
| **Node.js** | 20+ | Frontend build tooling and development server | `[.github/workflows/test.yml:46]()` |
| **npm** | Latest | Frontend package management and script execution | `[web/package.json:5-15]()` |

Sources: `[go.mod:1-3]()`, `[.github/workflows/test.yml:43-48]()`, `[web/package.json:1-15]()`

---

## Installation Steps

The following diagram maps the developer setup workflow to the underlying code and build actions:

**Developer Setup Workflow**
```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["Clone Repository<br/>git clone github.com/NoFxAiOS/nofx"]
    Clone --> BackendDeps["Backend Dependencies<br/>make deps"]
    
    BackendDeps --> FrontendDeps["Frontend Dependencies<br/>make deps-frontend"]
    FrontendDeps --> EnvSetup["Environment Setup<br/>Create .env file"]
    EnvSetup --> BuildBackend["Build Backend<br/>make build"]
    BuildBackend --> StartBackend["Start Backend<br/>make run -> main.go"]
    StartBackend --> StartFrontend["Start Frontend<br/>make run-frontend -> vite"]
    StartFrontend --> Verify["Verify Installation<br/>http://localhost:5173"]
    Verify --> End["Installation Complete"]
```

Sources: `[Makefile:137-153]()`, `[main.go:23-45]`, `[web/package.json:6]()`

### Step 1: Clone Repository

```bash
git clone https://github.com/NoFxAiOS/nofx.git
cd nofx
```

### Step 2: Install Backend Dependencies

The project uses a `Makefile` to simplify dependency management and build tasks.

```bash
make deps
```

This executes `go mod download`. Key backend dependencies defined in `[go.mod:5-31]()` include:
- `github.com/gin-gonic/gin` - HTTP Web Framework `[go.mod:13]()`
- `gorm.io/gorm` - Database ORM for SQLite/Postgres `[go.mod:28]()`
- `github.com/adshao/go-binance/v2` - Binance API integration `[go.mod:6]()`
- `github.com/sonirico/go-hyperliquid` - Hyperliquid DEX integration `[go.mod:21]()`

Sources: `[Makefile:137-140]()`, `[go.mod:5-31]()`

### Step 3: Install Frontend Dependencies

```bash
make deps-frontend
```

This enters the `web/` directory and runs `npm install`. The frontend stack includes React 18.3.1, TypeScript 5.8.3, Vite 6.0.7, and Zustand 5.0.2 for state management.

Sources: `[web/package.json:16-63]()`, `[Makefile:150-153]()`

### Step 4: Configure Environment

NOFX requires a `.env` file in the root directory. At a minimum, a secure `JWT_SECRET` must be provided, or the system will refuse to start `[config/config.go:90-101]()`.

```bash
# Generate a secure JWT secret
openssl rand -base64 48
```

Create `.env`:
```env
JWT_SECRET=your_generated_secret_here
API_SERVER_PORT=8080
DB_TYPE=sqlite
DB_PATH=data/data.db
```

Sources: `[config/config.go:90-101]()`, `[main.go:33]()`

---

## System Initialization Sequence

The backend initialization logic executed when running `main.go` incorporates robust safety wrappers (such as converting Hyperliquid SDK initialization panics into standard errors via `initExchangeClient`) `[trader/hyperliquid/client_init.go:15-22]()`:

**Backend Initialization Sequence**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Main as "main.go"
    participant Cfg as "config.MustInit()"
    participant Crypto as "crypto.NewCryptoService()"
    participant Store as "store.NewWithConfig()"
    participant Mgr as "manager.NewTraderManager()"
    participant HL as "initExchangeClient()"
    participant API as "api.NewServer()"
    
    Dev->>Main: go run main.go
    Main->>Cfg: MustInit()
    Note over Cfg: Validate JWT_SECRET length >= 32
    Cfg-->>Main: Config Loaded
    
    Main->>Crypto: NewCryptoService()
    Note over Crypto: Initialize AES for DB fields
    
    Main->>Store: NewWithConfig()
    Note over Store: Open SQLite/Postgres & Migrate
    
    Main->>Mgr: NewTraderManager()
    Main->>Mgr: LoadTradersFromStore(st)
    Note over Mgr: Restore active AutoTrader instances
    
    Main->>HL: hyperliquid.NewExchange()
    Note over HL: initExchangeClient() catches SDK panics
    
    Main->>API: NewServer()
    API->>API: Start()
    Note over API: Listen on APIServerPort
```

Sources: `[main.go:44-145]()`, `[config/config.go:60-64]()`, `[trader/hyperliquid/client_init.go:15-22]()`, `[manager/manager.go:107-112]()`

### Critical Initialization Rules

1. **JWT Security**: The system enforces a minimum `JWT_SECRET` length of 32 bytes `[config/config.go:19]()`. It will panic if the secret matches the insecure default `default-jwt-secret-change-in-production` `[config/config.go:15-98]()`.
2. **Encryption First**: The `CryptoService` is initialized before the database to ensure that `EncryptedString` types can be decrypted immediately upon being read from the store `[main.go:48-54]()`.
3. **Trader Recovery**: Upon startup, the `TraderManager` automatically loads all traders from the database and resumes those marked with `IsRunning: true` `[main.go:109-112]()`.
4. **Exchange Client Safety**: Hyperliquid initialization wraps `hyperliquid.NewExchange` inside `initExchangeClient()` to recover from SDK meta-fetch panics and return clean HTTP/startup errors `[trader/hyperliquid/client_init.go:15-22]()`.

Sources: `[config/config.go:15-101]()`, `[main.go:48-112]`, `[trader/hyperliquid/client_init.go:15-22]()`

---

## Starting Services

### Backend Process
```bash
make run
```
This executes `go run main.go`. By default, the API server listens on port `8080`.

### Frontend Process
```bash
make run-frontend
```
This executes `npm run dev` in the `web/` directory `[Makefile:80]()`, triggering `vite` `[web/package.json:6]()`. The default Vite development port is `5173`.

---

## Testing & Quality Assurance

Developers are encouraged to use the provided testing infrastructure.

### Execution Table
| Command | Action | Implementation Code Entity |
|---------|--------|----------------------------|
| `make test` | Full Suite | Runs Go tests and Vitest `[Makefile:27-33]()` |
| `make test-backend` | Backend | `go test -v ./...` `[Makefile:38]()` |
| `make test-frontend` | Frontend | `cd web && npm run test` `[Makefile:43]()` |
| `make test-coverage` | Coverage | `go tool cover -html=coverage.out` `[Makefile:49]()` |

### Frontend Test Configuration
The frontend uses `vitest` with a `jsdom` environment `[web/vitest.config.ts:8]()`. A global setup file mocks `localStorage` to ensure a clean state between test runs `[web/src/test/setup.ts:5-32]()`.

Sources: `[Makefile:27-51]()`, `[web/vitest.config.ts:1-12]`, `[web/src/test/setup.ts:1-32]()`

---

## Code Entity Mapping

This diagram bridges build system commands and configuration parameters to specific Go and TypeScript code entities:

**Build System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Makefile Commands"
        M_RUN["make run"]
        M_BUILD["make build"]
        M_TEST["make test"]
    end

    subgraph "Backend Entities (Go)"
        MAIN["main.go"]
        STORE["store.NewWithConfig()"]
        MGR["manager.TraderManager"]
        INIT["initExchangeClient()"]
        API["api.Server"]
    end

    subgraph "Frontend Entities (Vite/React)"
        VITE["vite.config.ts"]
        PKG["web/package.json"]
        VITEST["web/vitest.config.ts"]
        SETUP["web/src/test/setup.ts"]
    end

    M_RUN -- "executes" --> MAIN
    M_BUILD -- "compiles" --> MAIN
    M_TEST -- "invokes" --> VITEST
    MAIN -- "initializes" --> STORE
    MAIN -- "initializes" --> MGR
    MAIN -- "wraps client" --> INIT
    MAIN -- "starts" --> API
    PKG -- "defines scripts for" --> VITE
    VITEST -- "uses setup" --> SETUP
```

Sources: `[Makefile:57-80]()`, `[main.go:107-139]()`, `[trader/hyperliquid/client_init.go:15-22]()`, `[web/package.json:5-15]()`, `[web/vitest.config.ts:1-12]()`

---

## Troubleshooting

### JWT_SECRET Errors
If the backend panics with `JWT_SECRET is required`, ensure you have set the variable in your `.env` file and that it is at least 32 characters long `[config/config.go:94-101]()`.

### Database Path
On startup, if using SQLite, NOFX will attempt to create the directory for the database file if it doesn't exist (defaulting to `data/`) `[main.go:63-69]()`. Ensure the process has write permissions to the project root.

### Frontend API Connection
The frontend expects the backend to be available at the port defined in the environment. If you change `API_SERVER_PORT` in `.env` `[config/config.go:103]()`, ensure your frontend API calls are updated (typically via Vite proxy or environment variables).

Sources: `[config/config.go:90-107]()`, `[main.go:62-69]()`

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [api/server.go](api/server.go)
- [cli.go](cli.go)
- [config/config.go](config/config.go)
- [docker-compose.yml](docker-compose.yml)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/hooks/useSystemConfig.ts](web/src/hooks/useSystemConfig.ts)
- [web/src/lib/config.ts](web/src/lib/config.ts)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This document provides comprehensive technical guidance on configuring NOFX through environment variables, database backends, CORS policies, and transport encryption flags. Configuration controls system-wide behavior including database connections, authentication secrets, end-to-end encryption keys, and service ports.

For installation instructions, see [Installation & Deployment](). For user account setup and JWT token management, see [Authentication & User Management](). For deployment-specific configuration, see [Docker Compose Deployment]() and [Railway Cloud Deployment]().

---

## Configuration Architecture

NOFX uses a hierarchical configuration system where environment variables are loaded via `godotenv`, validated within `config.initConfig()`, and exposed through a global configuration singleton managed by `config.Get()`.

### Configuration Loading Flow

```mermaid
graph TD
    EnvFile[".env File"]
    EnvVars["Environment Variables"]
    GodotenvLoad["godotenv.Load()"]
    ConfigInit["config.MustInit()"]
    ConfigStruct["config.Config"]
    GlobalConfig["config.global"]
    
    EnvFile -->|"Read"| GodotenvLoad
    EnvVars -->|"Read"| ConfigInit
    GodotenvLoad -->|"Load into env"| ConfigInit
    ConfigInit -->|"Parse & Validate"| ConfigStruct
    ConfigStruct -->|"Assign"| GlobalConfig
    
    MainGo["main.go"]
    CryptoService["crypto.NewCryptoService()"]
    DBInit["store.NewWithConfig()"]
    JWTAuth["auth.SetJWTSecret()"]
    
    MainGo -->|"Calls"| GodotenvLoad
    MainGo -->|"Calls"| ConfigInit
    ConfigInit -->|"Uses DATA_ENCRYPTION_KEY"| CryptoService
    ConfigInit -->|"Uses DB_* config"| DBInit
    ConfigInit -->|"Uses JWT_SECRET"| JWTAuth
```

**Configuration Initialization Order**:
1. `godotenv.Load()` reads the `.env` file into process environment variables [main.go:33-33]().
2. `config.MustInit()` parses environment variables into the `config.Config` struct and enforces strict validation checks [main.go:44-44](), [config/config.go:60-64]().
3. `crypto.NewCryptoService()` initializes the at-rest encryption service using `DATA_ENCRYPTION_KEY` and `RSA_PRIVATE_KEY` [main.go:50-50]().
4. `store.NewWithConfig()` establishes the database connection using `DB_*` variables [main.go:76-85]().
5. `auth.SetJWTSecret()` configures the JWT signing mechanism using `JWT_SECRET` [main.go:95-95]().

Sources: [main.go:32-96](), [config/config.go:60-64]()

---

## Environment Variables Reference

All configuration is managed through environment variables, typically loaded from a `.env` file at the repository root. The system provides fallback defaults but requires security-critical secrets to be defined explicitly.

### Complete Configuration Table

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| **Server Configuration** |
| `API_SERVER_PORT` | int | 8080 | No | Backend API server listening port [config/config.go:77-77]() |
| `NOFX_BACKEND_PORT` | int | 8080 | No | Docker backend container port mapping [docker-compose.yml:11-11]() |
| `NOFX_FRONTEND_PORT` | int | 3000 | No | Docker frontend container port mapping [docker-compose.yml:45-45]() |
| `TZ` | string | Asia/Shanghai | No | System timezone setting [docker-compose.yml:26-26]() |
| **Authentication & Security** |
| `JWT_SECRET` | string | (none) | **Yes** | JWT signing secret (min 32 bytes) [config/config.go:90-95]() |
| `DATA_ENCRYPTION_KEY` | string | (auto-generated) | **Yes** | AES-256 key for database encryption (base64, 32 bytes) [.env.example:32-32]() |
| `RSA_PRIVATE_KEY` | string | (auto-generated) | **Yes** | RSA private key for transport encryption (PEM format) [.env.example:38-38]() |
| `TRANSPORT_ENCRYPTION` | bool | false | No | Enable browser-side API key encryption via Web Crypto [config/config.go:111-113]() |
| `CORS_ALLOWED_ORIGINS` | string | (localhost) | No | Comma-separated list of allowed CORS origins or `*` [api/server.go:70-71]() |
| **Database - SQLite** |
| `DB_TYPE` | string | sqlite | No | Database type: `sqlite` or `postgres` [config/config.go:80-80]() |
| `DB_PATH` | string | data/data.db | No | SQLite database file path [config/config.go:81-81]() |
| **Database - PostgreSQL** |
| `DB_HOST` | string | localhost | No | PostgreSQL host [config/config.go:82-82]() |
| `DB_PORT` | int | 5432 | No | PostgreSQL port [config/config.go:83-83]() |
| `DB_USER` | string | postgres | No | PostgreSQL user [config/config.go:84-84]() |
| `DB_PASSWORD` | string | (empty) | **Yes*** | PostgreSQL password [config/config.go:144-144]() |
| `DB_NAME` | string | nofx | No | PostgreSQL database name [config/config.go:85-85]() |
| `DB_SSLMODE` | string | disable | No | PostgreSQL SSL mode [config/config.go:86-86]() |
| **Optional Features** |
| `EXPERIENCE_IMPROVEMENT` | bool | true | No | Anonymous usage telemetry [config/config.go:78-78]() |
| `ALPACA_API_KEY` | string | (empty) | No | Alpaca API key for US equities [config/config.go:122-122]() |
| `ALPACA_SECRET_KEY` | string | (empty) | No | Alpaca secret key [config/config.go:123-123]() |
| `TWELVEDATA_API_KEY` | string | (empty) | No | TwelveData API key for forex & metals [config/config.go:124-124]() |

*Note*: `DB_PASSWORD` is required when `DB_TYPE=postgres`. `config.MustInit()` panics if `JWT_SECRET` is missing, shorter than 32 bytes, or matches the insecure default [config/config.go:93-101]().

Sources: [config/config.go:26-56](), [config/config.go:75-170](), [.env.example:1-66]()

---

## Database Configuration & Selection

NOFX supports two database backends: SQLite (file-based, default for local setups) and PostgreSQL (network-based, production scale). The backend selection is governed by `DB_TYPE` in `config/config.go` [config/config.go:127-129]().

### Database Selection Architecture

```mermaid
graph TB
    ConfigInit["config.initConfig()"]
    DBType{"cfg.DBType"}
    SQLiteConfig["SQLite Config<br/>DB_PATH=data/data.db"]
    PostgresConfig["PostgreSQL Config<br/>DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_SSLMODE"]
    StoreNew["store.NewWithConfig()"]
    SQLiteDB[("SQLite Store<br/>store.DBTypeSQLite")]
    PostgresDB[("PostgreSQL Store<br/>store.DBTypePostgres")]
    
    ConfigInit --> DBType
    DBType -->|"sqlite"| SQLiteConfig
    DBType -->|"postgres"| PostgresConfig
    
    SQLiteConfig --> StoreNew
    PostgresConfig --> StoreNew
    
    StoreNew -->|"store.DBConfig{Type: dbType}"| SQLiteDB
    StoreNew -->|"store.DBConfig{Type: dbType}"| PostgresDB
    
    SQLiteConfig -.data/ directory creation.-> SQLiteDB
```

Sources: [main.go:63-88](), [config/config.go:80-86](), [config/config.go:126-152]()

### SQLite Initialization

SQLite stores all relational data in a local file. The parent directory `data/` is automatically provisioned if it does not exist [main.go:63-69]().

```go
// main.go database path override and directory check
if cfg.DBType == "sqlite" {
    if dir := filepath.Dir(cfg.DBPath); dir != "." {
        if err := os.MkdirAll(dir, 0755); err != nil {
            logger.Errorf("Failed to create data directory: %v", err)
        }
    }
}
```

Sources: [main.go:63-69](), [config/config.go:80-81]()

---

## Security, CORS & Transport Encryption

### Transport Encryption Flags

The `TRANSPORT_ENCRYPTION` environment variable controls whether the frontend encrypts sensitive credentials using the browser Web Crypto API before transmission [config/config.go:111-113]().

```mermaid
graph TB
    EnvTransport["TRANSPORT_ENCRYPTION=true"]
    ConfigLoad["config.initConfig()"]
    CfgField["cfg.TransportEncryption"]
    BrowserCrypto["Browser Web Crypto API"]
    ServerRSA["RSA Private Key Decryption"]
    
    EnvTransport --> ConfigLoad
    ConfigLoad --> CfgField
    CfgField --> BrowserCrypto
    BrowserCrypto -->|"Encrypted API Keys"| ServerRSA
```

When enabled, it requires HTTPS or localhost execution contexts [config/config.go:41-44]().

Sources: [config/config.go:41-44](), [config/config.go:109-113]()

### CORS Middleware Configuration

Cross-Origin Resource Sharing is controlled via `CORS_ALLOWED_ORIGINS` [api/server.go:69-123](). `api.corsMiddleware()` parses this comma-separated list [api/server.go:70-81](). If left unset, it falls back to secure localhost development origins [api/server.go:82-93]().

```go
// api/server.go CORS evaluation snippet
func corsMiddleware() gin.HandlerFunc {
	raw := strings.TrimSpace(os.Getenv("CORS_ALLOWED_ORIGINS"))
	allowAny := raw == "*"
    // ... parses allowlist or defaults to localhost dev origins
}
```

Setting `CORS_ALLOWED_ORIGINS=*` is flagged as insecure in production because JWT tokens are sent via the `Authorization` header, risking replay attacks from arbitrary origins [api/server.go:65-68]().

Sources: [api/server.go:65-123]()

---

## Configuration Access Patterns

Modules throughout the codebase consume configuration via the `config.Get()` accessor function [config/config.go:173-178]().

```go
// Example access pattern in main.go
cfg := config.Get()
port := cfg.APIServerPort
```

Sources: [config/config.go:173-178](), [main.go:45-45]()

---

## Troubleshooting Configuration Issues

- **Insecure JWT Secret**: If `JWT_SECRET` is unset, shorter than 32 bytes, or equals the insecure default, `config.MustInit()` panics immediately [config/config.go:93-101](). Generate a secure key using `openssl rand -base64 48`.
- **Database Connection Failure**: Verify network parameters (`DB_HOST`, `DB_PORT`) and credentials (`DB_USER`, `DB_PASSWORD`) when `DB_TYPE=postgres`.
- **Missing Encryption Keys**: Ensure `DATA_ENCRYPTION_KEY` and `RSA_PRIVATE_KEY` are populated in `.env` or generated using `start.sh` [start.sh:129-171]().

Sources: [config/config.go:93-101](), [start.sh:129-171]()

---

# Page: Authentication & User Management

# Authentication & User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [auth/auth.go](auth/auth.go)
- [cli.go](cli.go)
- [docker-compose.yml](docker-compose.yml)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/LoginRequiredOverlay.tsx](web/src/components/auth/LoginRequiredOverlay.tsx)
- [web/src/components/auth/RegisterPage.tsx](web/src/components/auth/RegisterPage.tsx)
- [web/src/components/auth/RegistrationDisabled.test.tsx](web/src/components/auth/RegistrationDisabled.test.tsx)
- [web/src/components/auth/RegistrationDisabled.tsx](web/src/components/auth/RegistrationDisabled.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/components/common/SiteFooter.tsx](web/src/components/common/SiteFooter.tsx)
- [web/src/components/common/WhitelistFullPage.tsx](web/src/components/common/WhitelistFullPage.tsx)
- [web/src/pages/BeginnerOnboardingPage.tsx](web/src/pages/BeginnerOnboardingPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)
- [web/src/router/AppRoutes.tsx](web/src/router/AppRoutes.tsx)
- [web/src/router/paths.ts](web/src/router/paths.ts)

</details>



## Purpose and Scope

This page describes NOFX's authentication and user management system, including account creation, registration controls, JWT token management, and local recovery mechanisms. This covers the core authentication mechanisms that protect API endpoints and manage user sessions.

For deployment-specific security settings (encryption keys, HTTPS requirements), see [Configuration Guide](2.2). For detailed API endpoint authentication requirements, see [API Endpoint Reference](11.1).

---

## Overview

NOFX uses a **JWT-based authentication system** with bcrypt password hashing. The system is primarily designed as a single-user system for personal trading bots.

Key features include:
- **First-time Registration Control**: Registration is allowed only when no users exist (first-time setup). Subsequent registrations are permanently closed to ensure system exclusivity.
- **JWT tokens**: HS256 signed tokens with 24-hour expiration [auth/auth.go:85-99]().
- **Token Blacklisting**: In-memory blacklist for logged-out tokens to prevent replay attacks [auth/auth.go:16-20]().
- **CLI-Only Recovery**: Sensitive operations like password resets and account wipes are restricted to the local CLI to prevent remote exploitation.
- **Timing Side-Channel Protection**: The login handler uses a dummy password hash comparison for non-existent users to prevent email enumeration.

Sources: [auth/auth.go:16-99]()

---

## User Account Model

### Database Schema

Users are stored in the `users` table. The system supports both SQLite and PostgreSQL backends.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | string | PRIMARY KEY | UUID generated on registration |
| `email` | string | UNIQUE, NOT NULL | User's email address (login identifier) |
| `password_hash` | string | NOT NULL | bcrypt hashed password |
| `created_at` | timestamp | - | Account creation timestamp |
| `updated_at` | timestamp | - | Last modification timestamp |

### User Store Operations

The user store provides database operations for the `User` entity:
- Creating new user accounts
- Retrieving users by email or ID
- Counting total users to enforce single-user logic
- Updating password hashes and wiping user records for system reset

---

## JWT Authentication System

### Token Structure

NOFX uses **HS256-signed JWT tokens**. The `Claims` struct defines the payload [auth/auth.go:65-70]():

```go
type Claims struct {
	UserID string `json:"user_id"`
	Email  string `json:"email"`
	jwt.RegisteredClaims
}
```

Tokens are valid for **24 hours** from issuance [auth/auth.go:90](). The issuer is identified as `nofxAI` [auth/auth.go:93]().

Sources: [auth/auth.go:65-99]()

### Authentication Flow

Title: JWT Authentication and Session Lifecycle Flow

```mermaid
sequenceDiagram
    participant U as "LoginPage.tsx"
    participant API as "API Server"
    participant Auth as "auth/auth.go"
    participant DB as "User Store"
    
    Note over U,DB: "LOGIN FLOW"
    U->>API: "handleLogin(email, password)"
    API->>DB: "GetByEmail(email)"
    alt User Exists
        DB-->>API: "User Record"
        API->>Auth: "CheckPassword(password, hash)"
    else User Not Found
        API->>Auth: "CheckPassword(password, dummyHash)"
    end
    Auth-->>API: "Valid / Invalid"
    alt Valid
        API->>Auth: "GenerateJWT(userID, email)"
        Auth-->>API: "Token String"
        API-->>U: "200 OK {token, user_id, email}"
    else Invalid
        API-->>U: "401 Unauthorized"
    end
    
    Note over U,DB: "LOGOUT FLOW"
    U->>API: "handleLogout (Authorization Header)"
    API->>Auth: "ValidateJWT(token)"
    API->>Auth: "BlacklistToken(token, exp)"
    Auth->>Auth: "Add to tokenBlacklist"
    API-->>U: "200 OK"
```

Sources: [auth/auth.go:31-63](), [auth/auth.go:78-119](), [web/src/components/auth/LoginPage.tsx:49-62]()

### Token Blacklisting

Logged-out tokens are added to an **in-memory blacklist** [auth/auth.go:16-20]().
- **Cleanup**: Expired tokens are automatically purged when `IsTokenBlacklisted` is called [auth/auth.go:52-63]().
- **Capacity**: If the blacklist exceeds 100,000 entries, a sweep is performed to remove all expired items [auth/auth.go:22-48]().

Sources: [auth/auth.go:16-63]()

---

## Registration & Onboarding

### Registration Control
Registration is gated by system initialization checks and system config endpoints (`getSystemConfig`). It verifies whether an initial administrator account exists, returning registration-disabled or whitelist states if initialization is complete [web/src/components/auth/RegisterPage.tsx:31-48]().

### Default Configuration Initialization
Upon successful registration, the system automatically provisions default trading parameters and strategies for the user instance.

Sources: [web/src/components/auth/RegisterPage.tsx:31-48]()

---

## Account Recovery & Management

Recovery operations are strictly local. Public API endpoints for password recovery and account wiping were removed to prevent remote auth-bypass attacks [web/src/components/auth/LoginPage.tsx:39-47]().

Title: Recovery Path Mapping from User Intent to Local CLI Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLost[""I forgot my password""]
        UserReset[""I want to wipe my data""]
    end

    subgraph "Code Entity Space"
        CLI["cli.go: runCLISubcommand"]
        RP["runResetPassword"]
        RA["runResetAccount"]
        UP["UpdatePassword"]
        DA["DeleteAll"]
    end

    UserLost --> CLI
    UserReset --> CLI
    CLI --> RP
    CLI --> RA
    RP --> UP
    RA --> DA
```

- **Reset Password**: `nofx reset-password --email <email>` allows an operator with shell access to update a user's password hash directly in the database.
- **Reset Account**: `nofx reset-account` wipes all users, traders, strategies, and exchange credentials, returning the system to a clean state for registration.

Sources: [web/src/components/auth/LoginPage.tsx:39-47]()

---

## Security Configuration

### JWT Secret Management
The JWT secret is loaded from environment variables and configured globally during system startup [auth/auth.go:13-28](). During initial setup or via automation scripts like `start.sh`, missing encryption keys (`JWT_SECRET`, `DATA_ENCRYPTION_KEY`, `RSA_PRIVATE_KEY`) are generated using OpenSSL [start.sh:129-171]().

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `JWT_SECRET` | `your-jwt-secret-change-this-in-production` | Secret key for signing tokens. **Must be changed** for security [.env.example:23]() |

Sources: [auth/auth.go:13-28](), [start.sh:129-171](), [.env.example:18-24]()

### Agent Security (Telegram Bot)
The Telegram bot agent uses a `botAPIAllowlist` (a default-deny regex list) to restrict which API endpoints the LLM can call using the user's JWT [telegram/agent/apicall.go:36-113](). This prevents prompt injection from triggering sensitive operations like password changes or exchange credential swaps [telegram/agent/apicall.go:30-54]().

Title: Telegram Agent Tool Call Security Allowlist Enforcement

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentPrompt[""Change my password via Telegram bot""]
    end

    subgraph "Code Entity Space"
        Tool["telegram/agent/apicall.go: apiCallTool"]
        Allowlist["telegram/agent/apicall.go: botAPIAllowlist"]
        Check["telegram/agent/apicall.go: isPathAllowed"]
        Block["logger.Warnf: blocked disallowed tool call"]
    end

    AgentPrompt --> Tool
    Tool --> Check
    Allowlist --> Check
    Check -- "Not Matched" --> Block
```

Sources: [telegram/agent/apicall.go:30-124]()

---

## Password Security

NOFX uses **bcrypt** for password hashing and verification [auth/auth.go:10]().

- **Hashing**: `HashPassword` uses `bcrypt.DefaultCost` [auth/auth.go:72-76]().
- **Verification**: `CheckPassword` compares the provided plaintext against the stored hash [auth/auth.go:78-82]().

Sources: [auth/auth.go:10](), [auth/auth.go:72-82]()

---

## Frontend Integration

### AuthContext
The frontend manages session state via `AuthContext`. It handles persisting tokens and user IDs to `localStorage`, and clearing state when sessions expire or users log out [web/src/components/auth/LoginPage.tsx:23-27]().

### UI Components
- **LoginPage**: Standard sign-in interface. Surfaces instructions for local CLI account resets instead of calling a remote API [web/src/components/auth/LoginPage.tsx:42-47]().
- **RegisterPage**: Handles user creation and system initialization state checks [web/src/components/auth/RegisterPage.tsx:31-48]().
- **LoginRequiredOverlay**: Modal popup blocking protected actions for unauthenticated users [web/src/components/auth/LoginRequiredOverlay.tsx:14-30]().

Sources: [web/src/components/auth/LoginPage.tsx:23-47](), [web/src/components/auth/RegisterPage.tsx:31-48](), [web/src/components/auth/LoginRequiredOverlay.tsx:14-30]()

---

# Page: Onboarding & Autopilot Quickstart

# Onboarding & Autopilot Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_onboarding.go](api/handler_onboarding.go)
- [api/handler_trader.go](api/handler_trader.go)
- [api/launch_preflight.go](api/launch_preflight.go)
- [api/launch_preflight_test.go](api/launch_preflight_test.go)
- [trader/auto_trader_decision.go](trader/auto_trader_decision.go)
- [trader/runtime_health.go](trader/runtime_health.go)
- [web/src/components/auth/LoginRequiredOverlay.tsx](web/src/components/auth/LoginRequiredOverlay.tsx)
- [web/src/components/auth/RegisterPage.tsx](web/src/components/auth/RegisterPage.tsx)
- [web/src/components/auth/RegistrationDisabled.test.tsx](web/src/components/auth/RegistrationDisabled.test.tsx)
- [web/src/components/auth/RegistrationDisabled.tsx](web/src/components/auth/RegistrationDisabled.tsx)
- [web/src/components/common/SiteFooter.tsx](web/src/components/common/SiteFooter.tsx)
- [web/src/components/common/WhitelistFullPage.tsx](web/src/components/common/WhitelistFullPage.tsx)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)
- [web/src/pages/BeginnerOnboardingPage.tsx](web/src/pages/BeginnerOnboardingPage.tsx)
- [web/src/router/AppRoutes.tsx](web/src/router/AppRoutes.tsx)
- [web/src/router/paths.ts](web/src/router/paths.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



This page details the beginner onboarding flow, onboarding mode selector, guest launch page, and the Autopilot preflight/launch sequence designed to transition a first-time user into a live AI trader on NOFX.

---

## 1. Beginner Onboarding & Wallet Provisioning

When a new user accesses the terminal or navigates to the beginner setup flow, NOFX provisions an isolated Base USDC fee wallet via `BeginnerOnboardingPage.tsx` [web/src/pages/BeginnerOnboardingPage.tsx:14-110]() and `api/handler_onboarding.go` [api/handler_onboarding.go:56-110](). This wallet is strictly dedicated to paying for Claw402 AI inference calls and does not hold exchange trading collateral.

The backend handler `handleBeginnerOnboarding` inspects the user context, calls `resolveBeginnerWallet` to generate or adopt an Ethereum/Base private key, associates it with the `claw402` provider record in the database, and persists credentials to environment variables [api/handler_onboarding.go:56-109]().

```
+-----------------------------------+
| BeginnerOnboardingPage.tsx        |
| - loadOnboarding()                |
| - useEffect (15s poll)            |
+-----------------+-----------------+
                  |
                  v HTTP GET /api/onboarding/beginner
+-----------------+-----------------+
| api/handler_onboarding.go         |
| - handleBeginnerOnboarding()      |
| - resolveBeginnerWallet()         |
+-----------------+-----------------+
                  |
                  v
+-----------------+-----------------+
| wallet package & DB store         |
| - QueryUSDCBalanceCached()        |
| - store.AIModel().Update()        |
+-----------------------------------+
```
*Figure 1: Beginner Onboarding and Wallet Resolution Architecture.*

Sources: `web/src/pages/BeginnerOnboardingPage.tsx:14-110`, `api/handler_onboarding.go:56-109`, `api/handler_onboarding.go:174-206`.

---

## 2. Guest Launch Page & Onboarding Mode Selector

Unauthenticated users or new visitors landing on the platform are greeted by the guest launch workflow implemented in `TraderLaunchGuestPage.tsx` [web/src/components/trader/TraderLaunchGuestPage.tsx:1-58]() and managed through `AutopilotLaunchPanel.tsx` [web/src/components/trader/AutopilotLaunchPanel.tsx:79-211]().

The interface provides a structured four-step path to live trading:

| Step | Component / Target | Description |
| :--- | :--- | :--- |
| **01** | `ROUTES.register` [web/src/router/paths.ts]() | Create the core NOFX account for config storage [web/src/components/trader/TraderLaunchGuestPage.tsx:16-23](). |
| **02** | Claw402 Deposit QR [web/src/components/trader/TraderLaunchGuestPage.tsx:24-32]() | Fund the Base USDC AI fee wallet [web/src/pages/BeginnerOnboardingPage.tsx:89-95](). |
| **03** | Hyperliquid Connect [web/src/components/trader/TraderLaunchGuestPage.tsx:33-41]() | Authorize the trading wallet and agent builder fee [web/src/components/trader/AutopilotLaunchPanel.tsx:110-120](). |
| **04** | Autopilot Launch [web/src/components/trader/TraderLaunchGuestPage.tsx:42-50]() | Provision strategy and activate live execution [web/src/lib/launch/launchAutopilot.ts:28-143](). |

Sources: `web/src/components/trader/TraderLaunchGuestPage.tsx:1-58`, `web/src/components/trader/AutopilotLaunchPanel.tsx:79-211`.

---

## 3. Autopilot Preflight & Launch Sequence

The core activation mechanism for a live trader is encapsulated in `launchAutopilot` [web/src/lib/launch/launchAutopilot.ts:28-143]() and backed by server-side validation in `api/launch_preflight.go`. 

The preflight and launch pipeline enforces strict ordering:
1. **Model Resolution**: `resolveLaunchModel` checks for an enabled `claw402` provider with valid API keys or wallet state [web/src/lib/launch/resolve.ts]().
2. **Exchange Resolution**: `resolveLaunchExchange` locates an active Hyperliquid exchange configuration [web/src/lib/launch/resolve.ts]().
3. **Server-Side Preflight**: `runLaunchPreflight` queries live chain balances and exchange status (`ai_wallet`, `ai_wallet_funds`, `exchange_account`, `exchange_funds`) [web/src/lib/launch/preflight.ts]().
4. **Strategy Provisioning**: `ensureClaw402Strategy` verifies or provisions the default `vergex_signal` strategy [web/src/lib/launch/launchAutopilot.ts:149-187]().
5. **Trader CRUD & Start**: Re-fetches the live trader list to prevent duplicates, creates or updates the `"NOFX Autopilot"` trader record, and executes `api.startTrader` [web/src/lib/launch/launchAutopilot.ts:86-115]().

```
+------------------------------------+
| AutopilotLaunchPanel.tsx           |
| - launchAutopilot()                |
+-----------------+------------------+
                  |
                  v
+-----------------+------------------+
| web/src/lib/launch/launchAutopilot.ts|
| - resolveLaunchModel()             |
| - resolveLaunchExchange()          |
| - runLaunchPreflight()             |
+-----------------+------------------+
                  |
                  v HTTP POST /api/launch/preflight
+-----------------+------------------+
| api/launch_preflight.go            |
| - Server-side balance & key check  |
+-----------------+------------------+
                  | (If Ready)
                  v
+-----------------+------------------+
| ensureClaw402Strategy()            |
| api.createTrader() / updateTrader()|
| api.startTrader()                  |
+------------------------------------+
```
*Figure 2: Autopilot Preflight and Launch Execution Architecture.*

Sources: `web/src/lib/launch/launchAutopilot.ts:28-187`, `web/src/lib/launch/preflight.ts`, `web/src/lib/launch/resolve.ts`, `api/launch_preflight.go`.

---

# Page: System Architecture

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

# Page: Overall Architecture

# Overall Architecture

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



## Purpose and Scope

This page provides a technical overview of the NOFX system architecture, covering the three-tier design (frontend, backend, database, and external integrations), component relationships, strict initialization order, and key architectural patterns. This document focuses on the structural organization, static relationships, and initialization routines of symbols defined in the Go backend (`main.go`, `api/server.go`, `manager/trader_manager.go`, `trader/auto_trader.go`, `config/config.go`, and `store/`).

For runtime behavior and the AI decision cycle, see [Data Flow & Decision Cycle](#3.2). For multi-trader concurrency, see [Multi-Trader Competition Framework](#3.3). For database persistence schemas, see [Database Architecture & Data Persistence](#3.4).

Sources: `docs/architecture/README.md:9-48`(), `main.go:23-167`(), `config/config.go:26-56`()

---

## Architectural Style

NOFX implements a **three-tier architecture** with strict separation of concerns across presentation, application, and integration layers:

1. **Presentation Layer** — React/TypeScript single-page application (`web/` directory).
2. **Application Layer** — Go backend services orchestrated by `api.Server`, `manager.TraderManager`, and individual `trader.AutoTrader` instances.
3. **Integration Layer** — Exchange adapters via the `trader.Trader` interface, AI providers via `mcp.AIClient`, and market data pipelines.

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Layered Architecture** | Frontend (`web/`) → API (`api.Server`) → Business Logic (`trader.AutoTrader`) → Data Access (`store.Store`) | Strict separation of concerns |
| **Manager Pattern** | `manager.TraderManager` | Registry and lifecycle management of multiple `AutoTrader` instances |
| **Repository Pattern** | `store.Store` and subordinate store modules | Data access abstraction supporting SQLite and PostgreSQL |
| **Adapter Pattern** | `trader.Trader` interface | Polymorphic multi-exchange support (Binance, Bybit, OKX, Hyperliquid, etc.) |
| **Singleton Pattern** | `config.Get()` | Global runtime configuration accessor |

Sources: `docs/architecture/README.md:75-92`(), `manager/trader_manager.go:29-35`(), `trader/auto_trader.go:147-186`(), `config/config.go:21-22`()

---

## System Components Map (Natural Language to Code Entity Space)

The following diagram bridges natural language functional concepts to concrete Go code entities (`struct` types, packages, and methods) across the backend services.

Title: System Components Map

```mermaid
graph TB
    subgraph NaturalLanguage["Functional Architecture"]
        Exchanges["Exchange Connectors"]
        AI["AI Decision Engines"]
        API["HTTP API Server"]
        Mgr["Trader Manager"]
        Loop["Trading Runtime Loop"]
        DB["Data Persistence"]
    end

    subgraph CodeSpace["Code Entity Space (Go Packages)"]
        TraderIf["trader.Trader interface<br/>(trader/* packages)"]
        MCPClient["mcp.AIClient<br/>(nofx/mcp)"]
        APIServer["api.Server<br/>(nofx/api NewServer())"]
        TraderManager["manager.TraderManager<br/>(nofx/manager NewTraderManager())"]
        AutoTrader["trader.AutoTrader<br/>(nofx/trader Run())"]
        StoreLayer["store.Store<br/>(nofx/store NewWithConfig())"]
    end

    Exchanges --> TraderIf
    AI --> MCPClient
    API --> APIServer
    Mgr --> TraderManager
    Loop --> AutoTrader
    DB --> StoreLayer

    APIServer --> TraderManager
    TraderManager --> AutoTrader
    AutoTrader --> TraderIf
    AutoTrader --> MCPClient
    AutoTrader --> StoreLayer
```

Sources: `api/server.go:21-31`(), `manager/trader_manager.go:29-35`(), `trader/auto_trader.go:166-193`(), `main.go:76-88`()

---

## Component Relationships and Responsibilities

| Component Symbol | Defining File | Primary Role & Dependencies |
|------------------|---------------|-----------------------------|
| `api.Server` | `api/server.go:21-31`() | Manages the `gin.Engine` router, HTTP routes, CORS middleware (`corsMiddleware()`), and authentication throttle (`ipRateLimiter`). Depends on `manager.TraderManager`, `store.Store`, and `crypto.CryptoService`. |
| `manager.TraderManager` | `manager/trader_manager.go:29-35`() | Maintains an in-memory map of `trader.AutoTrader` instances (`traders map[string]*trader.AutoTrader`). Coordinates bulk start/stop routines and competition leaderboard calculation. |
| `trader.AutoTrader` | `trader/auto_trader.go:167-193`() | Encapsulates an individual trading agent lifecycle. Coordinates polling loops, the `trader.Trader` exchange adapter, the `mcp.AIClient` model client, and `store.Store` persistence. |
| `store.Store` | `store/` | Abstracts GORM database operations supporting SQLite and PostgreSQL, handling schema migrations and encrypted string fields via `crypto.CryptoService`. |

Sources: `api/server.go:21-31`(), `manager/trader_manager.go:29-35`(), `trader/auto_trader.go:167-193`(), `main.go:57-88`()

---

## System Initialization Order

The application startup sequence is managed sequentially in `main()`. Initialization follows a strict dependency hierarchy: configuration must precede encryption, encryption must precede database instantiation (so encrypted text fields can be decrypted on read), and database initialization must precede trader loading and HTTP server startup.

Title: System Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as main() [main.go]
    participant Env as godotenv [.env]
    participant Config as config [config.go]
    participant Crypto as crypto [crypto.NewCryptoService()]
    participant Store as store [store.NewWithConfig()]
    participant TM as manager [manager.NewTraderManager()]
    participant API as api [api.NewServer()]

    Main->>Env: godotenv.Load()
    Main->>Config: config.MustInit()
    Note over Config: Validates JWT_SECRET length and entropy
    Main->>Crypto: crypto.NewCryptoService()
    Note over Crypto: Sets global crypto service for EncryptedString
    Main->>Store: store.NewWithConfig()
    Note over Store: Initializes SQLite/PostgreSQL schema & GORM DB
    Main->>TM: manager.NewTraderManager()
    Main->>TM: traderManager.LoadTradersFromStore(st)
    Note over TM: Restores and auto-starts workers with IsRunning=true
    Main->>API: api.NewServer(traderManager, st, cryptoService, port)
    Main->>API: go server.Start()
    Note over Main: signal.Notify blocks until SIGINT/SIGTERM
```

Sources: `main.go:23-167`(), `config/config.go:60-64`(), `crypto/`()

---

## Security and Configuration Architecture

NOFX binds global configuration through `config.Config` initialized via `config.MustInit()` [config/config.go:26-56](). 

- **Transport Encryption:** Controlled via `TRANSPORT_ENCRYPTION`, enabling browser-side RSA key encryption [config/config.go:41-44]().
- **At-Rest Encryption:** Managed by `crypto.CryptoService`, leveraging AES-256 to protect exchange API keys stored in `store.Store` [main.go:48-55]().
- **JWT Authentication:** Enforces a minimum length of 32 bytes for `JWT_SECRET` and rejects default placeholder values (`insecureDefaultJWTSecret`) [config/config.go:12-19]() & [config/config.go:90-101]().

Sources: `config/config.go:26-56`(), `main.go:48-55`(), `api/server.go:53-56`()

---

# Page: Data Flow & Decision Cycle

# Data Flow & Decision Cycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/ai_charge.go](store/ai_charge.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

This page documents the **7-step decision cycle** that executes at regular intervals (configurable via `ScanIntervalMinutes` in `store.Trader`). Each cycle represents a complete iteration from market data gathering and strategy validation through AI inference (including x402 / Claw402 metered payment verification), risk checks, trade execution, and performance logging.

The decision cycle is the core runtime loop of the `AutoTrader` component located in `trader/auto_trader_loop.go`. It orchestrates all system subsystems to produce trading decisions and execute them on connected venues [trader/auto_trader_loop.go:19-300]().

**Key Code Entities Involved:**
- **Orchestrator**: `AutoTrader.runCycle()` [trader/auto_trader_loop.go:19-300]()
- **Context Builder**: `AutoTrader.buildTradingContext()` [trader/auto_trader.go:696-772]()
- **Strategy Engine**: `kernel.StrategyEngine` invoked via `kernel.GetFullDecisionWithStrategy()` [kernel/engine.go:1-450]()
- **MCP AI Client & Payment**: `mcp.AIClient`, `payment.Claw402Client`, and `payment.X402CallStream()` [mcp/client.go:69-96](), [mcp/payment/claw402.go:85-133]()
- **Persistence Store**: `store.Store`, `store.AICharge()`, and `store.DecisionRecord` [store/trader.go:11-13](), [store/ai_charge.go]()

Sources: `trader/auto_trader_loop.go:19-300`, `kernel/engine.go:1-152`, `mcp/payment/claw402.go:85-133`

---

## High-Level Decision Cycle Overview

The system operates on a fixed-interval polling loop managed by `AutoTrader`. Each cycle is strictly sequential to maintain state consistency across accounts and positions.

### Core Data Structures

| Type | Code Definition | Purpose | Created By | Consumed By |
|------|-----------------|---------|------------|-------------|
| `kernel.Context` | [kernel/engine.go:95-116]() | Aggregated trading context | `AutoTrader.buildTradingContext()` | `kernel.GetFullDecisionWithStrategy()` |
| `kernel.FullDecision` | [kernel/engine.go:143-152]() | AI decision trace & actions | `kernel.GetFullDecisionWithStrategy()` | `AutoTrader.runCycle()` |
| `kernel.Decision` | [kernel/engine.go:119-140]() | Single trading action | Parsed from AI JSON response | `AutoTrader.executeDecisionWithRecord()` |
| `store.DecisionRecord` | [store/decision.go:1-50]() | Complete audit log of cycle | `AutoTrader.runCycle()` | `store.DecisionStore.SaveDecision()` |
| `store.EquitySnapshot` | [store/equity.go:1-30]() | Point-in-time equity state | `AutoTrader.saveEquitySnapshot()` | Frontend equity charts |

### Complete Decision Cycle Sequence (Natural Language to Code Entity Space)

This diagram bridges natural language functional concepts to exact backend Go code symbols, functions, and structs across the codebase.

Title: **Decision Cycle Execution & Code Mapping**

```mermaid
sequenceDiagram
    participant Ticker as "time.Ticker (AutoTrader.Run)"
    participant Loop as "AutoTrader.runCycle()"
    participant CtxBld as "AutoTrader.buildTradingContext()"
    participant Store as "store.Store"
    participant StratEng as "kernel.StrategyEngine"
    participant AIClient as "mcp.AIClient / payment.Claw402Client"
    participant TraderAPI as "trader.Trader (Interface)"

    Ticker->>Loop: "Trigger Cycle"
    Note over Loop: "Check isRunning flag [trader/auto_trader_loop.go:26-33]"
    Loop->>Loop: "reloadStrategyConfigIfChanged() [trader/auto_trader_loop.go:35]"
    
    alt "Claw402 Model Check"
        Loop->>Loop: "checkClaw402Balance() [trader/auto_trader_loop.go:40]"
    end

    Loop->>CtxBld: "buildTradingContext() [trader/auto_trader_loop.go:70]"
    CtxBld->>TraderAPI: "GetBalance() [trader/auto_trader.go:699]"
    CtxBld->>TraderAPI: "GetPositions() [trader/auto_trader_loop.go:729]"
    CtxBld->>StratEng: "GetCandidateCoins() [trader/auto_trader.go:823]"
    CtxBld-->>Loop: "kernel.Context [kernel/engine.go:95]"

    Loop->>Loop: "saveEquitySnapshot(ctx) [trader/auto_trader_loop.go:83]"
    Loop->>Store: "Equity().SaveSnapshot() [trader/auto_trader_decision.go:15]"

    Loop->>StratEng: "GetFullDecisionWithStrategy(ctx, mcpClient, engine) [trader/auto_trader_loop.go:113]"
    StratEng->>AIClient: "Call() / CallWithRequestFull() [mcp/payment/claw402.go:184]"
    AIClient-->>StratEng: "LLM JSON Response"
    StratEng-->>Loop: "kernel.FullDecision [kernel/engine.go:143]"

    Loop->>Store: "AICharge().Record() [trader/auto_trader_loop.go:150]"

    loop "For each Decision in Decisions"
        Loop->>TraderAPI: "OpenLong / OpenShort / CloseLong [trader/auto_trader_loop.go:213]"
    end

    Loop->>Store: "Decision().SaveDecision(record) [trader/auto_trader_decision.go:37]"
```

Sources: `trader/auto_trader_loop.go:19-158`, `kernel/engine.go:95-152`, `mcp/payment/claw402.go:184-196`

---

## Step 1: Build Trading Context

The trading context aggregates account balances, active positions, strategy candidate coins, recent orders, and performance metrics. This is implemented in `AutoTrader.buildTradingContext()` [trader/auto_trader.go:696-772]().

### Context Assembly Data Flow & Code Entities

Title: **Context Building Architecture**

```mermaid
graph TB
    subgraph "Execution Entry"
        RunCycle["AutoTrader.runCycle() [trader/auto_trader_loop.go:19]"]
        BuildCtx["AutoTrader.buildTradingContext() [trader/auto_trader.go:696]"]
    end

    subgraph "Exchange & Store Fetchers"
        GetBal["trader.Trader.GetBalance() [trader/auto_trader.go:699]"]
        GetPos["trader.Trader.GetPositions() [trader/auto_trader.go:729]"]
        GetCand["kernel.StrategyEngine.GetCandidateCoins() [trader/auto_trader.go:823]"]
        GetTrades["store.Store.Position().GetRecentTrades()"]
        GetStats["store.Store.Position().GetFullStats()"]
    end

    subgraph "Context Structs [kernel/engine.go]"
        Acc["kernel.AccountInfo [kernel/engine.go:44]"]
        Pos["[]kernel.PositionInfo [kernel/engine.go:28]"]
        Coins["[]kernel.CandidateCoin [kernel/engine.go:56]"]
        Stats["kernel.TradingStats [kernel/engine.go:70]"]
    end

    RunCycle --> BuildCtx
    BuildCtx --> GetBal
    BuildCtx --> GetPos
    BuildCtx --> GetCand
    BuildCtx --> GetTrades
    BuildCtx --> GetStats

    GetBal --> Acc
    GetPos --> Pos
    GetCand --> Coins
    GetStats --> Stats
```

**Key Assembly Rules:**
- **Claw402 / Vergex Direction Feed**: When `CoinSource.SourceType == "vergex_signal"`, candidate symbols are populated from the live Claw402 direction board [store/strategy.go:51-53]().
- **Hard Limits & Clamping**: `StrategyConfig.ClampLimits()` enforces strict token and risk ceilings (e.g., `MaxCandidateCoins = 10`, `MaxPositions = 8`) to prevent prompt token explosion in AI model requests [store/strategy.go:15-33]().

Sources: `trader/auto_trader.go:696-943`, `store/strategy.go:15-33`, `kernel/engine.go:44-116`

---

## Step 2: Save Equity Snapshot

Before invoking AI inference, the system records an equity snapshot to power historical P&L charts [trader/auto_trader_loop.go:83]().

**Implementation Details:**
- Managed by `AutoTrader.saveEquitySnapshot(ctx)` [trader/auto_trader_decision.go:15-34]().
- Writes `TotalEquity`, `AvailableBalance`, and `UnrealizedPnL` to the `equity_snapshots` database table via `store.Store`.

Sources: `trader/auto_trader_loop.go:83`, `trader/auto_trader_decision.go:15-34`

---

## Step 3: AI Decision via Strategy Engine & x402 Metering

`kernel.GetFullDecisionWithStrategy()` handles prompt generation, AI client invocation, token usage tracking, and x402 payment settlement [trader/auto_trader_loop.go:113]().

### AI Invocation & Metered Payment Flow

Title: **AI Invocation and x402 Metered Flow**

```mermaid
graph TB
    subgraph "Strategy Kernel [kernel/engine.go]"
        GetFull["kernel.GetFullDecisionWithStrategy()"]
        SysPrompt["kernel.StrategyEngine.BuildSystemPrompt()"]
        UserPrompt["kernel.StrategyEngine.BuildUserPrompt()"]
    end

    subgraph "MCP Client & Payment [mcp/]"
        AIClient["mcp.AIClient.Call()"]
        ClawClient["payment.Claw402Client.Call() [mcp/payment/claw402.go:184]"]
        Preflight["payment.Claw402Client.preflightBalance() [mcp/payment/claw402.go:185]"]
        X402Sign["payment.SignX402Payment() [mcp/payment/x402.go:203]"]
    end

    subgraph "Storage & Accounting [store/]"
        RecordCharge["store.AICharge().Record() / RecordWithCost() [trader/auto_trader_loop.go:148]"]
    end

    GetFull --> SysPrompt
    GetFull --> UserPrompt
    SysPrompt --> AIClient
    UserPrompt --> AIClient
    AIClient --> ClawClient
    ClawClient --> Preflight
    Preflight --> X402Sign
    X402Sign --> RecordCharge
```

### Metered Payments (Claw402 & x402 v2)
- **Preflight Check**: Before executing inference on paid gateways (`claw402.ai`), `preflightBalance()` verifies that the local EVM wallet holds sufficient USDC to cover estimated inference costs [mcp/payment/claw402.go:185]().
- **Insufficient Funds Handling**: If the wallet lacks funds, `payment.ErrInsufficientFunds` is returned, which the `AutoTrader` catches to update trader status and trigger safe mode notifications [trader/auto_trader_loop.go:168-175]().
- **Cost Recording**: Actual settlement costs (via `X-Claw402-Settled-Usd` header or token usage formulas) are logged to the `ai_charge` table [trader/auto_trader_loop.go:146-154]().

Sources: `mcp/payment/claw402.go:184-196`, `mcp/payment/x402.go:175-204`, `trader/auto_trader_loop.go:113-158`

---

## Step 4: Execute Decisions

Decisions returned by the AI are sorted by priority and executed against exchange connectors [trader/auto_trader_loop.go:213-258]().

- **Graceful Termination**: The execution loop checks `at.isRunning` before every trade to immediately abort if `Stop()` was requested by the user [trader/auto_trader_loop.go:26-33]().
- **Order Routing**: `open_long`, `open_short`, and `close_*` actions are dispatched through the `trader.Trader` interface implementation.

Sources: `trader/auto_trader_loop.go:26-33`, `trader/auto_trader_loop.go:213-258`

---

## Step 5: Save Decision Record

Every cycle records an audit trail containing the exact system prompt, user prompt, AI chain-of-thought (`CoTTrace`), raw JSON response, and execution logs [trader/auto_trader_loop.go:123-132]().

- Persisted via `AutoTrader.saveDecision(record)` into the `decision_records` table [trader/auto_trader_decision.go:37-57]().

Sources: `trader/auto_trader_loop.go:123-132`, `trader/auto_trader_decision.go:37-57`

---

## Cycle Timing and Risk Controls

### Scan Interval & Ticker
The main loop runs on a ticker driven by `ScanIntervalMinutes` [trader/auto_trader.go:346-471]().

### Safe Mode Activation
If model calls fail consecutively 3 times (`at.consecutiveAIFailures >= 3`), the `AutoTrader` enters **Safe Mode**, halting new trade openings while keeping existing positions monitored and protected by exchange stop-losses [trader/auto_trader_loop.go:159-179]().

Sources: `trader/auto_trader.go:346-471`, `trader/auto_trader_loop.go:159-179`

---

# Page: Multi-Trader Competition Framework

# Multi-Trader Competition Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [screenshots/competition-page.png](screenshots/competition-page.png)
- [screenshots/dashboard-market-chart.png](screenshots/dashboard-market-chart.png)
- [screenshots/dashboard-page.png](screenshots/dashboard-page.png)
- [screenshots/dashboard-positions.png](screenshots/dashboard-positions.png)
- [screenshots/details-page.png](screenshots/details-page.png)
- [screenshots/strategy-indicators.png](screenshots/strategy-indicators.png)
- [store/equity.go](store/equity.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)

</details>



## Purpose and Scope

The Multi-Trader Competition Framework enables multiple AI traders to compete concurrently on a public leaderboard, allowing users and observers to compare the real-time performance of different AI models, trading strategies, and exchange configurations side-by-side. This system provides:

- **Public competition data aggregation** with internal time-based performance caching (`CompetitionCache`) in `manager/trader_manager.go`.
- **Real-time leaderboard ranking** sorted by profit rate percentage across active instances.
- **Multi-trader performance comparison charts** backed by historical equity tracking via `store/equity.go`.
- **Privacy and visibility controls** via the `ShowInCompetition` configuration flag, ensuring private traders are completely isolated from public endpoints [trader/auto_trader.go:158-160](), [api/handler_competition.go:138-142]().

The framework is coordinated by `TraderManager` (`manager/trader_manager.go`), which orchestrates individual `AutoTrader` instances (`trader/auto_trader.go`), coordinates batch equity snapshots, and interfaces with the Gin API server (`api/server.go`, `api/handler_competition.go`).

Sources: [manager/trader_manager.go:29-35](), [api/handler_competition.go:103-120](), [trader/auto_trader.go:158-160]()

---

## System Architecture

### Component Overview

The competition framework bridges backend data persistence, concurrent manager states, and HTTP route handlers to deliver live updates to frontend views.

```mermaid
graph TB
    subgraph "Frontend Layer (Code Space)"
        CompPage["CompetitionPage.tsx"]
        Leaderboard["TradersList.tsx<br/>Sorted by PNL%"]
        CompChart["ComparisonChart.tsx"]
        ConfigGrid["ConfigStatusGrid.tsx"]
    end
    
    subgraph "API Layer (Code Space)"
        Server["api/server.go<br/>Server struct"]
        CompAPI["/api/competition<br/>handleCompetition()"]
        EquityAPI["/api/equity-history<br/>handleEquityHistory()"]
        StatsAPI["/api/statistics<br/>handleStatistics()"]
    end
    
    subgraph "Business Logic & Caching Layer"
        TM["TraderManager<br/>(manager/trader_manager.go)"]
        Cache["CompetitionCache<br/>(30s TTL)"]
        GetCompData["GetCompetitionData()"]
    end
    
    subgraph "Data Layer (Database Space)"
        TraderStore["TraderStore<br/>(store/trader.go)"]
        EquityStore["EquityStore<br/>(store/equity.go)"]
        DecisionStore["DecisionStore<br/>(store/decision.go)"]
    end
    
    subgraph "Runtime Trader Instances"
        AT1["AutoTrader 1<br/>GetAccountInfo()"]
        AT2["AutoTrader 2<br/>GetAccountInfo()"]
    end
    
    CompPage --> CompAPI
    CompPage --> CompChart
    CompAPI --> Server
    Server --> CompAPI
    CompAPI --> GetCompData
    GetCompData --> Cache
    GetCompData --> AT1
    GetCompData --> AT2
    
    EquityAPI --> EquityStore
    StatsAPI --> DecisionStore
```

Sources: [api/server.go:21-31](), [manager/trader_manager.go:22-35](), [store/equity.go:10-14](), [api/handler_competition.go:103-120]()

---

### Leaderboard Calculation & Caching Flow

To prevent excessive exchange API rate limiting and database thrashing when multiple users view the public leaderboard, `TraderManager` implements a 30-second TTL cache (`CompetitionCache`) inside `manager/trader_manager.go`.

```mermaid
sequenceDiagram
    participant FE as Frontend (CompetitionPage)
    participant API as api.Server (/api/competition)
    participant TM as TraderManager
    participant CC as CompetitionCache
    participant AT as AutoTrader Instances
    
    Note over FE: User requests leaderboard
    FE->>API: GET /api/competition
    API->>TM: GetCompetitionData()
    TM->>CC: Check cache timestamp (< 30s)
    
    alt Cache Valid
        CC-->>TM: Return cached map
        TM-->>API: Competition Data JSON
    else Cache Expired / Empty
        CC-->>TM: Cache miss / expired
        TM->>TM: Filter traders where ShowInCompetition == true
        par Concurrent Account Info Fetch
            TM->>AT: GetAccountInfo()
            AT-->>TM: Live Equity, PnL, Margin
        end
        TM->>TM: Sort by profit rate (descending)
        TM->>CC: Update cache data & timestamp
        TM-->>API: Fresh Competition Data
    end
    
    API-->>FE: JSON Response
```

Sources: [manager/trader_manager.go:198-234](), [api/handler_competition.go:103-120]()

---

## Core Components & Implementation

### 1. Trader Manager & Caching (`manager/trader_manager.go`)

`TraderManager` manages a concurrency-safe map of active `AutoTrader` instances and stores competition cache state via `CompetitionCache` [manager/trader_manager.go:23-35]().

- **Cache Validation**: `GetCompetitionData()` evaluates `time.Since(tm.competitionCache.timestamp) < 30*time.Second` before returning cached results [manager/trader_manager.go:200-212]().
- **Visibility Filtering**: Iterates through registered traders, checking `t.GetShowInCompetition()` to exclude private accounts from public rankings [manager/trader_manager.go:216-226]().
- **Concurrent Aggregation**: Uses worker execution via `getConcurrentTraderData()` to query account statuses concurrently across venues [manager/trader_manager.go:230-234]().

Sources: [manager/trader_manager.go:23-46](), [manager/trader_manager.go:198-234]()

### 2. Equity Tracking & Snapshots (`store/equity.go`)

The `EquityStore` manages historical equity snapshots in the `trader_equity_snapshots` table, enabling return curve rendering on frontend charts [store/equity.go:10-29]().

```go
type EquitySnapshot struct {
	ID               int64     `gorm:"primaryKey;autoIncrement" json:"id"`
	TraderID         string    `gorm:"column:trader_id;not null;index:idx_equity_trader_time" json:"trader_id"`
	Timestamp        time.Time `gorm:"not null;index:idx_equity_trader_time,sort:desc;index:idx_equity_timestamp,sort:desc" json:"timestamp"`
	TotalEquity      float64   `gorm:"column:total_equity;not null;default:0" json:"total_equity"`
	Balance          float64   `gorm:"not null;default:0" json:"balance"`
	AvailableBalance float64   `gorm:"column:available_balance;not null;default:0" json:"available_balance"`
	UnrealizedPnL    float64   `gorm:"column:unrealized_pnl;not null;default:0" json:"unrealized_pnl"`
	PositionCount    int       `gorm:"column:position_count;default:0" json:"position_count"`
	MarginUsedPct    float64   `gorm:"column:margin_used_pct;default:0" json:"margin_used_pct"`
	CreatedAt        time.Time `json:"created_at"`
}
```

- **Data Retrieval**: `GetLatest(traderID, limit)` queries records in descending order and reverses them to chronological order for charts [store/equity.go:66-82]().
- **Batch Leaderboard Query**: `GetAllTradersLatest()` uses an inner join subquery on `MAX(timestamp)` to fetch the most recent snapshot for all traders in a single efficient query [store/equity.go:96-120]().

Sources: [store/equity.go:10-120]()

### 3. Public Competition Endpoints (`api/handler_competition.go`)

Public competition routes are registered without authentication middleware in `api/server.go`, but enforce rigorous validation:
- `handleCompetition`: Aggregates active multi-trader states via `TraderManager` [api/handler_competition.go:103-120]().
- `handleEquityHistory`: Validates `trader_id` against the database and explicitly checks `if !trader.ShowInCompetition` to return a `404 Not Found` (preventing information disclosure on private traders) [api/handler_competition.go:127-142]().

Sources: [api/server.go:167-174](), [api/handler_competition.go:103-220]()

---

## Frontend Integration

Frontend components bind to the competition framework API endpoints to render statistics grids and comparative graphs.

- **ConfigStatusGrid (`ConfigStatusGrid.tsx`)**: Displays model health, active ratios, and account states (`OK`, `INVALID KEYS`, `INCOMPLETE`) [web/src/components/trader/ConfigStatusGrid.tsx:56-96]().
- **Equity Charts**: Consumes time-series outputs from `/api/equity-history` to plot PnL percentage curves against initial balances [api/handler_competition.go:157-197]().

Sources: [web/src/components/trader/ConfigStatusGrid.tsx:25-96](), [api/handler_competition.go:157-197]()

---

## Summary

The Multi-Trader Competition Framework combines thread-safe runtime management (`TraderManager`), performance caching (`CompetitionCache`), and relational persistence (`EquityStore`) to serve high-performance leaderboard and charting endpoints (`api/handler_competition.go`). Security boundaries are enforced via `ShowInCompetition` checks, preventing unauthenticated leakage of private trader configurations while providing rich analytics for public competitors.

Sources: [manager/trader_manager.go:22-35](), [store/equity.go:10-27](), [api/handler_competition.go:127-142]()

---

# Page: Database Architecture & Data Persistence

# Database Architecture & Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/exchange_account_state.go](api/exchange_account_state.go)
- [api/handler_exchange.go](api/handler_exchange.go)
- [cmd/e2e_builder_fee/main.go](cmd/e2e_builder_fee/main.go)
- [store/decision.go](store/decision.go)
- [store/exchange.go](store/exchange.go)
- [store/order.go](store/order.go)
- [store/store.go](store/store.go)
- [store/trader.go](store/trader.go)

</details>



**Purpose**: This document describes the database architecture, ORM patterns, schema design, entity relationships, and data persistence strategies in NOFX. It covers how data is stored, encrypted, and migrated across both SQLite and PostgreSQL backends.

**Scope**: This page focuses on the database layer abstraction, schema design, and GORM usage patterns. For encryption implementation details, see [Transport & At-Rest Encryption](#7.1). For API-level data access patterns, see [API Server & Routing](#4.2).

---

## Overview

NOFX uses a flexible database architecture that supports both **SQLite** (default, single-file) and **PostgreSQL** (production-ready, scalable) as storage backends [store/store.go:38-101](). The system uses **GORM** as the ORM layer and implements a **Store abstraction** pattern (`store.Store`) that provides a unified interface for all data operations [store/store.go:14-35]().

**Key Design Principles**:
- **Database-agnostic abstractions**: Same code works with both SQLite and PostgreSQL via GORM dialecors [store/store.go:69-101]().
- **Encryption-first**: Sensitive fields (like API keys, secrets, and private keys) are encrypted at rest using `crypto.EncryptedString` backed by `crypto.CryptoService` [store/exchange.go:28-40]().
- **Timezone-safe timestamps**: All time fields use Unix milliseconds (UTC) as `int64` to avoid timezone issues [store/order.go:12-13]().
- **Idempotent migrations**: Schema updates safely handle existing data, including legacy timestamp conversions and type casting [store/order.go:88-149]().
- **Composite unique indexes**: Prevent duplicate records from external APIs using exchange-specific identifiers [store/order.go:18]().

Sources: [store/store.go:14-101](), [store/exchange.go:28-40](), [store/order.go:12-149]()

---

## Database Initialization Sequence

The database initialization follows a strict order to ensure encryption services are available before reading encrypted data:

```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant Config as "config.Config"
    participant Crypto as "crypto.CryptoService"
    participant Store as "store.Store"
    participant GORM as "gorm.DB"
    participant DB as "Database(SQLite/PostgreSQL)"
    
    Main->>Config: "config.Init()"
    Note over Config: "Load DB_TYPE, DB_PATH,<br/>DB_HOST, DB_USER, etc."
    
    Main->>Crypto: "crypto.NewCryptoService()"
    Crypto-->>Main: "cryptoService instance"
    Main->>Crypto: "crypto.SetGlobalCryptoService()"
    Note over Crypto: "MUST initialize before DB<br/>to decrypt EncryptedString on read"
    
    Main->>Config: "config.Get()"
    Config-->>Main: "DBConfig settings"
    
    Main->>Store: "store.NewWithConfig(DBConfig)"
    Store->>GORM: "store.InitGormWithConfig(cfg)"
    GORM->>DB: "sql.Open / postgres.Open"
    DB-->>GORM: "Connection established"
    
    Store->>Store: "s.initTables()"
    Note over Store: "Calls InitTables on sub-stores<br/>(User, Exchange, Trader, Order, etc.)"
    
    Store->>Store: "s.initDefaultData()"
    Store-->>Main: "Store instance ready"
```

**Critical Ordering**:
1. **Config initialization**: [config/config.go:60-64]()
2. **Encryption service initialization**: [main.go:48-55]() — **MUST** come before database initialization so encrypted fields can be processed.
3. **Database connection**: [store/store.go:69-101]()
4. **Schema migration & default seeding**: Auto-executed via `s.initTables()` and `s.initDefaultData()` inside `store.NewWithConfig` [store/store.go:83-93]().

Sources: [store/store.go:68-101](), [store/exchange.go:28-40]()

---

## Database Configuration

### Configuration Options

The database is configured via environment variables or defaults [config/config.go:126-153]():

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `DB_TYPE` | string | `sqlite` | Database type: `sqlite` or `postgres` [config/config.go:127-129]() |
| `DB_PATH` | string | `data/data.db` | SQLite file path [config/config.go:130-132]() |
| `DB_HOST` | string | `localhost` | PostgreSQL host [config/config.go:133-135]() |
| `DB_PORT` | int | `5432` | PostgreSQL port [config/config.go:136-140]() |
| `DB_USER` | string | `postgres` | PostgreSQL username [config/config.go:141-143]() |
| `DB_PASSWORD` | string | - | PostgreSQL password [config/config.go:144-146]() |
| `DB_NAME` | string | `nofx` | PostgreSQL database name [config/config.go:147-149]() |
| `DB_SSLMODE` | string | `disable` | PostgreSQL SSL mode [config/config.go:150-152]() |

Sources: [config/config.go:126-153]()

---

## Store Abstraction Layer & Entity Relationships

### Store Facade Pattern

The `store.Store` acts as the central facade. It uses lazy initialization with thread-safe read-write mutex locks (`sync.RWMutex`) to instantiate specialized sub-stores (`UserStore`, `TraderStore`, `ExchangeStore`, `OrderStore`, `PositionStore`, `DecisionStore`, `EquityStore`, `AIChargeStore`, `StrategyStore`, `GridStore`) [store/store.go:14-35]().

```mermaid
graph TB
    subgraph "API Server & Managers"
        API["api.Server"]
        TraderManager["trader.TraderManager"]
    end
    
    subgraph "store.Store Facade"
        Store["store.Store"]
        UserStore["UserStore"]
        TraderStore["TraderStore"]
        ExchangeStore["ExchangeStore"]
        OrderStore["OrderStore"]
        PositionStore["PositionStore"]
        EquityStore["EquityStore"]
        AIChargeStore["AIChargeStore"]
        
        Store --> UserStore
        Store --> TraderStore
        Store --> ExchangeStore
        Store --> OrderStore
        Store --> PositionStore
        Store --> EquityStore
        Store --> AIChargeStore
    end
    
    subgraph "Database Persistence"
        GDB["*gorm.DB"]
    end
    
    API --> Store
    TraderManager --> Store
    UserStore --> GDB
    TraderStore --> GDB
    ExchangeStore --> GDB
    OrderStore --> GDB
    PositionStore --> GDB
    EquityStore --> GDB
    AIChargeStore --> GDB
```

Sources: [store/store.go:14-35](), [store/store.go:190-230]()

### Entity Relationship Model

```mermaid
erDiagram
    users ||--o{ traders : "owns"
    users ||--o{ exchanges : "configures"
    traders ||--o{ trader_orders : "places"
    traders ||--o{ trader_fills : "executes"
    traders ||--o{ trader_positions : "holds"
    traders ||--o{ trader_equity_snapshots : "records"
    traders ||--o{ decision_records : "logs"
    ai_models ||--o{ traders : "powers"
    strategies ||--o{ traders : "governs"
```

Sources: [store/trader.go:21-45](), [store/exchange.go:20-44](), [store/order.go:13-70]()

---

## Core Data Models & Schema

### 1. Users (`users`)
Stores user accounts, password hashes, and operational metadata. Managed via `store.UserStore`.

### 2. Traders (`traders`)
Defines autonomous AI trading bots [store/trader.go:21-45]().
- `id` (PK, string) [store/trader.go:22]()
- `user_id` (string, indexed) [store/trader.go:23]()
- `name` (string) [store/trader.go:24]()
- `ai_model_id` (string) [store/trader.go:25]()
- `exchange_id` (string) [store/trader.go:26]()
- `strategy_id` (string) [store/trader.go:27]()
- `initial_balance` (float64) [store/trader.go:28]()
- `scan_interval_minutes` (int) [store/trader.go:29]()
- `is_running` (bool) [store/trader.go:30]()
- `show_in_competition` (bool) [store/trader.go:32]()

### 3. Exchanges (`exchanges`)
Stores encrypted CEX and DEX credentials and parameters [store/exchange.go:20-44]().
- `id` (PK, UUID string) [store/exchange.go:21]()
- `exchange_type` (string: binance, bybit, okx, hyperliquid, aster, lighter) [store/exchange.go:22]()
- `account_name` (string) [store/exchange.go:23]()
- `user_id` (string, indexed) [store/exchange.go:24]()
- `api_key` (`crypto.EncryptedString`) [store/exchange.go:28]()
- `secret_key` (`crypto.EncryptedString`) [store/exchange.go:29]()
- `passphrase` (`crypto.EncryptedString`) [store/exchange.go:30]()
- `hyperliquid_wallet_addr`, `hyperliquid_unified_account`, `hyperliquid_builder_approved` [store/exchange.go:32-34]()

### 4. Orders & Fills (`trader_orders`, `trader_fills`)
Tracks orders and executions [store/order.go:13-70]().
- `id` (PK, autoIncrement) [store/order.go:14]()
- `trader_id` (string, indexed) [store/order.go:15]()
- `exchange_order_id` (string, unique composite index with exchange) [store/order.go:18]()
- `symbol`, `side`, `type`, `status` [store/order.go:20-28]()
- `quantity`, `price`, `filled_quantity`, `avg_fill_price` [store/order.go:25-30]()
- `created_at`, `updated_at`, `filled_at` (`int64` milliseconds UTC) [store/order.go:40-42]()

### 5. Positions (`trader_positions`)
Tracks open/closed position state, leverage, and margins.

### 6. Equity & AI Charges (`trader_equity_snapshots`, `ai_charge`)
- `trader_equity_snapshots`: Records balance history over time for leaderboards and charting.
- `ai_charge`: Records metered Pay-As-You-Go AI inference accounting over x402 / Claw402.

Sources: [store/trader.go:21-45](), [store/exchange.go:20-44](), [store/order.go:13-75]()

---

## Encryption at Rest

Sensitive fields in database structs (e.g., `Exchange.APIKey`, `Exchange.SecretKey`, `Exchange.Passphrase`, `Exchange.AsterPrivateKey`, `Exchange.LighterPrivateKey`) are defined as `crypto.EncryptedString` [store/exchange.go:28-40](). 

When GORM scans or saves these fields, custom GORM scanner/valuer implementations in `nofx/crypto` automatically transparently encrypt values using AES-256 before writing to the database and decrypt them upon reading, provided `crypto.CryptoService` has been globally initialized.

Sources: [store/exchange.go:28-40](), [main.go:48-55]()

---

## PositionBuilder & FIFO Logic

The `PositionBuilder` handles the logic of merging trades into positions, supporting averaging and partial closes [store/position_builder.go:11-18]().

```mermaid
sequenceDiagram
    participant PB as "PositionBuilder"
    participant PS as "PositionStore"
    
    Note over PB: "ProcessTrade(action='open_long')"
    PB->>PS: "GetOpenPositionBySymbol()"
    alt "No Existing Position"
        PB->>PS: "CreateOpenPosition()"
    else "Existing Position"
        PB->>PS: "UpdatePositionQuantityAndPrice()"
        Note right of PS: "Weighted Average Entry"
    end
```

**Key Implementation Details**:
- **Averaging**: Uses `UpdatePositionQuantityAndPrice` to recalculate entry price when adding to a position [store/position_builder.go:81-92]().
- **Partial Closes**: `ReducePositionQuantity` handles decreasing size and updating realized PnL [store/position_builder.go:129-133]().
- **Tolerance**: Uses a quantitative tolerance threshold to handle float precision issues [store/position_builder.go:116]().

Sources: [store/position_builder.go:11-175]()

---

## PostgreSQL vs SQLite & Migration Strategies

NOFX implements automated migrations to handle schema evolution across both SQLite and PostgreSQL backends [store/order.go:88-149]().

### PostgreSQL Migration Logic
For PostgreSQL, the system performs explicit manual schema adjustments before or during `AutoMigrate` [store/order.go:90-130]():
1. **Type Conversion**: Converts legacy `INTEGER` columns to `BOOLEAN` (e.g., `reduce_only`, `is_maker`) [store/order.go:98-108]().
2. **Timestamp Migration**: Migrates `timestamp` types to `BIGINT` (Unix milliseconds) using `EXTRACT(EPOCH FROM ...) * 1000` [store/order.go:112-125]().
3. **Index Enforcement**: Explicitly creates unique composite indexes like `idx_orders_exchange_unique` on `(exchange_id, exchange_order_id)` [store/order.go:128-129]().

Sources: [store/store.go:68-101](), [store/order.go:88-149]()

---

# Page: Backend Components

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

# Page: Main Entry Point & Initialization

# Main Entry Point & Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [api/server.go](api/server.go)
- [cli.go](cli.go)
- [config/config.go](config/config.go)
- [docker-compose.yml](docker-compose.yml)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [telemetry/experience.go](telemetry/experience.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This document details the application startup sequence, configuration loading, cryptographic setup, database connection, state recovery, telemetry initialization, and graceful shutdown handling orchestrated by `main.go`. Additionally, it covers local administrative subcommands handled via `cli.go` which execute directly against the database without starting the HTTP server network stack.

For API server setup and route mapping, see [API Server & Routing](#4.2). For database models and store implementation, see [Database Architecture & Data Persistence](#3.4). For environment variable configuration, see [Configuration Guide](#2.2).

Sources: [main.go:23-167](), [config/config.go:60-64]()

---

## CLI Subcommands & Administrative Entry (`cli.go`)

Before any network servers, loggers, or database connections are initialized for normal runtime, `main()` checks whether the process was invoked with local administration arguments [main.go:28-30](). 

The function `runCLISubcommand(os.Args[1:])` intercepts local management operations such as account recovery and password resets. Because these routines interact directly with the underlying SQLite or PostgreSQL database files via host file/shell access, they bypass the HTTP server entirely [main.go:24-27](). This architectural isolation guarantees that administrative maintenance cannot be triggered over the public network interface, even if NOFX is exposed to untrusted external networks.

Sources: [main.go:23-30]()

---

## Startup Sequence Overview

Once CLI subcommands are bypassed or completed, `main.go` executes a strict, ordered initialization lifecycle [main.go:32-166]():

1.  **Environment Loading**: Reads environment configuration via `godotenv.Load()` [main.go:33]().
2.  **Logger Initialization**: Configures global structured logging through `logger.Init(nil)` [main.go:36](), [logger/logger.go:66-106]().
3.  **Configuration Enforcement**: Parses and validates global parameters via `config.MustInit()`, which panics if required secrets are missing or weak [main.go:44-45](), [config/config.go:60-64]().
4.  **Crypto Service Bootstrapping**: Instantiates `crypto.NewCryptoService()` and assigns the global service handler via `crypto.SetGlobalCryptoService()` [main.go:50-54](). **Critical Ordering Constraint**: This must execute prior to database initialization so that `EncryptedString` database models can successfully decrypt stored secrets on read.
5.  **Database Connection**: Initializes the storage layer via `store.NewWithConfig()` supporting SQLite and PostgreSQL [main.go:57-88]().
6.  **Telemetry Registration**: Generates or loads an anonymous `installation_id` via `initInstallationID(st)` [main.go:92](), [main.go:171-191]().
7.  **Authentication Setup**: Configures the JWT signing secret via `auth.SetJWTSecret()` [main.go:95]().
8.  **Market Data Source**: Configures CoinAnk API market data routing [main.go:104]().
9.  **Trader Manager Allocation**: Creates the orchestrator via `manager.NewTraderManager()` [main.go:107]().
10. **State Restoration**: Restores trader instances from database records via `traderManager.LoadTradersFromStore(st)` and auto-starts routines flagged with `IsRunning = true` [main.go:110-112](), [manager/trader_manager.go:118-159]().
11. **API Server Startup**: Allocates and runs the Gin HTTP server via `api.NewServer()` in a background goroutine [main.go:138-146]().
12. **Signal Interception & Shutdown**: Blocks on `signal.Notify()` waiting for `SIGINT` or `SIGTERM`, then triggers `server.Shutdown()` and `traderManager.StopAll()` [main.go:148-166]().

Sources: [main.go:23-167](), [config/config.go:60-64](), [manager/trader_manager.go:118-159]()

---

## Initialization Flow Diagram

The following diagram bridges conceptual initialization stages to their respective Go symbols and functions in `main.go` and supporting packages:

```mermaid
sequenceDiagram
    participant Main as "main.go:main()"
    participant Env as "godotenv.Load()"
    participant Cfg as "config.MustInit()"
    participant Cry as "crypto.NewCryptoService()"
    participant St as "store.NewWithConfig()"
    participant TM as "manager.NewTraderManager()"
    participant API as "api.NewServer()"

    Main->>Env: "godotenv.Load()"
    Main->>Cfg: "config.MustInit()"
    Note over Cfg: "Validates JWT_SECRET length & strength"
    Main->>Cry: "crypto.NewCryptoService()"
    Main->>Cry: "crypto.SetGlobalCryptoService()"
    Note over Cry: "CRITICAL: Must precede store init"
    Main->>St: "store.NewWithConfig(DBConfig)"
    Note over St: "Connects SQLite/Postgres DB"
    Main->>Main: "initInstallationID(st)"
    Main->>TM: "manager.NewTraderManager()"
    Main->>TM: "traderManager.LoadTradersFromStore(st)"
    Main->>API: "api.NewServer(...)"
    Note over API: "Starts HTTP Server in background goroutine"
```

Sources: [main.go:32-146](), [config/config.go:60-64]()

---

## Dependency Initialization Graph

```mermaid
graph TB
    subgraph "Phase 1: Environment & Config"
        Env["godotenv.Load()"] --> Logger["logger.Init()"]
        Logger --> Config["config.MustInit()"]
    end
    
    subgraph "Phase 2: Cryptography & Storage"
        Config --> CryptoSvc["crypto.NewCryptoService()"]
        CryptoSvc --> SetCrypto["crypto.SetGlobalCryptoService()"]
        SetCrypto --> StoreInit["store.NewWithConfig()"]
        StoreInit --> JWTSetup["auth.SetJWTSecret()"]
    end
    
    subgraph "Phase 3: Business Logic & State"
        StoreInit --> Manager["manager.NewTraderManager()"]
        Manager --> LoadTraders["traderManager.LoadTradersFromStore()"]
    end
    
    subgraph "Phase 4: Network & Lifecycle"
        LoadTraders --> APIServer["api.NewServer()"]
        APIServer --> SignalHandler["signal.Notify() (SIGINT/SIGTERM)"]
        SignalHandler --> Shutdown["server.Shutdown() & traderManager.StopAll()"]
    end
    
    linkStyle 3,4 stroke:#000000,stroke-width:2px
```

Sources: [main.go:32-166](), [config/config.go:60-168]()

---

## Configuration Loading

Configuration is managed by the `config` package (`config/config.go`), which loads environment variables into a global `Config` struct [config/config.go:24-56]().

### Configuration Categories

| Category | Struct Fields | Description |
| :--- | :--- | :--- |
| **Service** | `APIServerPort`, `JWTSecret` | HTTP server binding port and token signature verification key [config/config.go:28-29]() |
| **Database** | `DBType`, `DBPath`, `DBHost`, `DBPort`, `DBUser`, `DBPassword`, `DBName`, `DBSSLMode` | Storage backend connection parameters [config/config.go:32-39]() |
| **Security** | `TransportEncryption` | Enables browser-side RSA/WebCrypto payload encryption [config/config.go:44]() |
| **Telemetry** | `ExperienceImprovement` | Toggles anonymous usage statistics [config/config.go:49]() |
| **Market Data** | `AlpacaAPIKey`, `AlpacaSecretKey`, `TwelveDataKey` | Asset-class specific data provider keys [config/config.go:52-54]() |

### Validation Rules

`config.MustInit()` executes `initConfig()` and panics if validation fails [config/config.go:60-64]():
- `JWT_SECRET` must be explicitly provided and cannot match the `insecureDefaultJWTSecret` string (`default-jwt-secret-change-in-production`) [config/config.go:15](), [config/config.go:93-98]().
- `JWT_SECRET` must have a minimum length (`minJWTSecretLength`) of 32 bytes to resist brute-force attacks [config/config.go:17-19](), [config/config.go:99-101]().

Sources: [config/config.go:15-170](), [main.go:44-45]()

---

## Encryption Service Initialization

The `crypto` package provides symmetric AES-256 and asymmetric RSA routines for securing credentials at rest and in transit [crypto/].

### Critical Ordering Requirement

Because database models contain `EncryptedString` fields that automatically decrypt themselves when scanned from the database, the global crypto service handler must be registered before `store.NewWithConfig()` is invoked [main.go:48-55]().

1.  `crypto.NewCryptoService()` initializes keys from environment settings [main.go:50]().
2.  `crypto.SetGlobalCryptoService(cryptoService)` binds the instance package-wide [main.go:54]().
3.  If initialization encounters an error, execution terminates immediately via `logger.Fatalf()` [main.go:52]().

Sources: [main.go:48-55]()

---

## Database Initialization

The `store` package abstracts database connections for SQLite and PostgreSQL [store/].

### Initialization Workflow

1.  **Command-Line Override**: For SQLite backends, command-line arguments can override the default database file path [main.go:59-61]().
2.  **Directory Verification**: If `DBType` is set to `sqlite`, `os.MkdirAll` ensures the parent directory of `DBPath` exists [main.go:63-69]().
3.  **Connection Setup**: `store.NewWithConfig(store.DBConfig{...})` establishes the connection pool and executes schema migrations [main.go:76-88]().
4.  **Deferred Closure**: A deferred call `defer st.Close()` ensures clean database connection teardown on exit [main.go:89]().

Sources: [main.go:57-89]()

---

## Installation ID & Telemetry

Anonymous usage statistics are coordinated through `telemetry` and persisted in system configuration tables [main.go:169-191]().

1.  `initInstallationID(st)` queries `st.GetSystemConfig("installation_id")` [main.go:171-175]().
2.  If unconfigured, a new UUID (`uuid.New().String()`) is generated and committed via `st.SetSystemConfig()` [main.go:181-185]().
3.  The resulting ID is registered with `telemetry.SetInstallationID()` [main.go:190]().

Sources: [main.go:169-191](), [config/config.go:157]()

---

## Component Creation & State Recovery

The `manager` package coordinates active trading loops [manager/trader_manager.go:29-35]().

1.  `manager.NewTraderManager()` instantiates the container manager [main.go:107]().
2.  `traderManager.LoadTradersFromStore(st)` loads all active trader configurations into memory [main.go:110]().
3.  `traderManager.AutoStartRunningTraders(st)` identifies traders marked with `IsRunning = true` in persistent storage and automatically spawns their execution loops as background goroutines [manager/trader_manager.go:118-159]().

Sources: [main.go:106-112](), [manager/trader_manager.go:118-159]()

---

## API Server & Communication

The Gin-based HTTP server is initialized within the `api` package [api/server.go:21-31]().

- `api.NewServer()` sets up routing rules, rate limiters, CORS policies, and injects the `traderManager`, `store`, and `cryptoHandler` dependencies [api/server.go:34-63]().
- The server starts inside a dedicated background goroutine to prevent blocking the main process thread [main.go:141-145]().

Sources: [api/server.go:21-63](), [main.go:138-146]()

---

## Signal Handling & Graceful Shutdown

The main routine listens for operating system signals (`SIGINT`, `SIGTERM`) using a buffered channel [main.go:148-149]().

### Shutdown Sequence

When an interrupt signal is caught:
1.  `server.Shutdown()` stops the HTTP listener and drains active requests [main.go:157]().
2.  `traderManager.StopAll()` signals all running `AutoTrader` loops to gracefully terminate [main.go:165](), [manager/trader_manager.go:107-116]().
3.  Deferred cleanups close database connections and flush log buffers [main.go:89]().

Sources: [main.go:148-166](), [manager/trader_manager.go:107-116]()

---

## Key Initialization Patterns

| Pattern | Code Symbol / Entity | Description |
| :--- | :--- | :--- |
| **Insecure-Refusal** | `config.MustInit()` | Panics and halts startup if `JWT_SECRET` is weak or missing [config/config.go:60-64]() |
| **Encryption-First** | `crypto.SetGlobalCryptoService()` | Pre-initializes decryption keys before database scanning [main.go:50-54]() |
| **CLI Subcommand Isolation** | `runCLISubcommand()` | Executes administrative maintenance tasks without starting network servers [main.go:28-30]() |
| **State Auto-Recovery** | `traderManager.AutoStartRunningTraders()` | Automatically resumes active trading routines following a restart [manager/trader_manager.go:118-159]() |
| **Graceful Teardown** | `traderManager.StopAll()` | Ensures active trading routines are safely halted on process exit [manager/trader_manager.go:107-116]() |

Sources: [main.go:28-54](), [config/config.go:60-64](), [manager/trader_manager.go:107-159]()

---

# Page: API Server & Routing

# API Server & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE/README.md](.github/PULL_REQUEST_TEMPLATE/README.md)
- [.github/PULL_REQUEST_TEMPLATE/backend.md](.github/PULL_REQUEST_TEMPLATE/backend.md)
- [.github/PULL_REQUEST_TEMPLATE/docs.md](.github/PULL_REQUEST_TEMPLATE/docs.md)
- [.github/PULL_REQUEST_TEMPLATE/frontend.md](.github/PULL_REQUEST_TEMPLATE/frontend.md)
- [.github/PULL_REQUEST_TEMPLATE/general.md](.github/PULL_REQUEST_TEMPLATE/general.md)
- [.github/workflows/pr-template-suggester.yml](.github/workflows/pr-template-suggester.yml)
- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/route_registry.go](api/route_registry.go)
- [api/server.go](api/server.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [config/config.go](config/config.go)
- [crypto/crypto.go](crypto/crypto.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)

</details>



This page documents the HTTP API server architecture, route definitions, middleware chain, and request handling flow in NOFX. The API server provides REST endpoints for frontend-backend communication, trader management, authentication, and real-time data access.

**Scope**: This page covers the HTTP server setup (Gin framework), route registration, middleware implementation (CORS, JWT auth, per-IP rate limiting), public vs protected endpoints, tenant scoping, and IDOR prevention mechanisms.

---

## 1. Server Initialization & Gin Setup

The API server is built using the Gin web framework and serves as the primary interface between the React frontend and backend services. It is instantiated in `main.go` [main.go:138-145]() and initialized via `NewServer` in `api/server.go` [api/server.go:34-63]().

```go
type Server struct {
	router                    *gin.Engine
	traderManager             *manager.TraderManager
	store                     *store.Store
	cryptoHandler             *CryptoHandler
	exchangeAccountStateCache *ExchangeAccountStateCache
	httpServer                *http.Server
	port                      int
	telegramReloadCh          chan<- struct{} // signal Telegram bot to reload
	authLimiter               *ipRateLimiter  // per-IP throttle for login/register
}
```

**Key initialization steps**:
1. Sets Gin to `ReleaseMode` to minimize console verbosity [api/server.go:36]().
2. Instantiates the default router (`gin.Default()`) [api/server.go:38]().
3. Registers the CORS middleware [api/server.go:41]().
4. Constructs the `CryptoHandler` [api/server.go:44]() backed by `crypto.CryptoService`.
5. Initializes the `ExchangeAccountStateCache` [api/server.go:51]().
6. Configures the `authLimiter` (`newIPRateLimiter`) to throttle login/register requests per IP [api/server.go:56]().
7. Registers all API routes via `setupRoutes()` [api/server.go:60]().

### Diagram: Server Initialization Topology

```mermaid
graph TB
    subgraph CodeSpace ["Code Entity Space"]
        Main["main.go<br/>main()"] --> NewServer["api.NewServer()<br/>api/server.go:34"]
        NewServer --> GinEngine["gin.Default()<br/>api/server.go:38"]
        NewServer --> CORS["corsMiddleware()<br/>api/server.go:41"]
        NewServer --> CryptoH["NewCryptoHandler()<br/>api/crypto_handler.go:17"]
        NewServer --> Cache["NewExchangeAccountStateCache()<br/>api/server.go:51"]
        NewServer --> Limiter["newIPRateLimiter()<br/>api/server.go:56"]
        NewServer --> Routes["setupRoutes()<br/>api/server.go:126"]
    end
    
    subgraph SystemSpace ["Subsystems"]
        Store["store.Store"]
        TraderMgr["manager.TraderManager"]
        CryptoSvc["crypto.CryptoService"]
    end
    
    Store -.-> NewServer
    TraderMgr -.-> NewServer
    CryptoSvc -.-> NewServer
```

Sources: [api/server.go:21-63](), [main.go:138-145]()

---

## 2. Middleware Chain & Security Controls

The server applies a strict ordering of middleware handlers to every request cycle: CORS validation, optional transport verification, JWT authorization, and IP-based rate limiting.

### CORS Middleware

The CORS middleware is implemented in `api/server.go` [api/server.go:69-123](). It reads allowed origins from `CORS_ALLOWED_ORIGINS` (comma-separated). If unset, it falls back to secure localhost development defaults [api/server.go:84-91]().

- **Allow-Origin**: Dynamic or explicit match against the request `Origin` header [api/server.go:99-112]().
- **Allow-Methods**: `GET, POST, PUT, DELETE, OPTIONS` [api/server.go:113]().
- **Allow-Headers**: `Content-Type, Authorization` [api/server.go:114]().
- **OPTIONS Preflight**: Intercepts `OPTIONS` requests, short-circuiting with `200 OK` [api/server.go:117-120]().

### IP Rate Limiting

To prevent brute-force attacks against authentication and sensitive state routes, the server maintains an `authLimiter` (`ipRateLimiter`) [api/server.go:56](). It allows a small burst for human typing errors while restricting sustained attempts to ~10 per minute per IP address.

### Diagram: Middleware Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant CORS as "corsMiddleware()<br/>api/server.go:69"
    participant Limiter as "authLimiter<br/>api/ratelimit.go"
    participant Auth as "Auth Middleware<br/>auth/jwt.go"
    participant Handler as "Route Handler<br/>api/server.go"

    Client->>CORS: HTTP Request
    alt OPTIONS Method
        CORS->>Client: 200 OK Preflight
    else Standard Request
        CORS->>Limiter: Check Rate Limit (Auth Routes)
        alt Rate Limit Exceeded
            Limiter->>Client: 429 Too Many Requests
        else Allowed
            Limiter->>Auth: Forward Request
            alt Protected Endpoint
                Auth->>Auth: Validate JWT Token
                alt Invalid Token
                    Auth->>Client: 401 Unauthorized
                else Valid Token
                    Auth->>Handler: Inject user_id / Forward
                end
            else Public Endpoint
                Auth->>Handler: Forward Request
            end
            Handler->>Client: JSON Response / Status
        end
    end
```

Sources: [api/server.go:69-123](), [api/server.go:56]()

---

## 3. Route Registry & Endpoint Classification

All routes are grouped under the `/api` prefix [api/server.go:134]() and are divided into public access endpoints and JWT-protected endpoints.

### Public API Endpoints
Public endpoints require no authentication token and are used for health monitoring, public leaderboard display, candlestick market data, and configuration parameters.

| Endpoint | Method | Handler / Source Function | Purpose |
| :--- | :--- | :--- | :--- |
| `/api/health` | ANY | `handleHealth` [api/server.go:137]() | System health check and liveness probe |
| `/api/supported-models` | GET | `handleGetSupportedModels` [api/server.go:142]() | List supported AI model providers |
| `/api/supported-exchanges` | GET | `handleGetSupportedExchanges` [api/server.go:143]() | List supported trading venues |
| `/api/config` | GET | `handleGetSystemConfig` [api/server.go:146]() | System runtime configuration for UI |
| `/api/crypto/config` | GET | `HandleGetCryptoConfig` [api/crypto_handler.go:25]() | Transport encryption flags |
| `/api/crypto/public-key` | GET | `HandleGetPublicKey` [api/crypto_handler.go:36]() | RSA public key for client-side encryption |
| `/api/competition` | GET | `handlePublicCompetition` [api/server.go:169]() | Public multi-trader competition stats |
| `/api/klines` | GET | `handleKlines` [api/server.go:176]() | Candlestick historical price data |

Sources: [api/server.go:134-181](), [api/crypto_handler.go:25-53]()

### Protected API Endpoints
Protected endpoints require a valid Bearer JWT token in the `Authorization` header. The token is parsed to inject the tenant's `user_id` into the request context.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/my-traders` | GET | Retrieve user-scoped trader instances [api/server.go:214]() |
| `/api/traders` | POST | Create a new AI trader [api/server.go:221]() |
| `/api/traders/:id` | PUT | Update trader configuration [api/server.go:225]() |
| `/api/exchanges` | GET | Retrieve exchange account credentials [api/server.go:193]() |
| `/api/exchange-account-states` | GET | Probe live balance and connection statuses [api/server.go:198]() |

Sources: [api/server.go:183-225]()

---

## 4. Tenant Scoping & IDOR Prevention

NOFX enforces strict tenant scoping across all state-modifying and query endpoints to prevent Insecure Direct Object Reference (IDOR) vulnerabilities.

- **User Context Binding**: When a request passes the auth middleware, the extracted `user_id` is bound to the Gin context. Database queries retrieve records strictly filtered by this `user_id`.
- **Decryption Security**: Sensitive credentials (such as API keys and private keys) encrypted via `CryptoService` are decrypted server-side *only* within authenticated context handlers. 
- **No Decryption Oracle**: As documented in `api/crypto_handler.go`, there is deliberately **no public decrypt endpoint** [api/crypto_handler.go:56-64](). Unauthenticated callers cannot submit a ciphertext to recover plaintext credentials, protecting transport encryption guarantees.

Sources: [api/crypto_handler.go:56-64](), [api/server.go:134-225]()

---

## 5. Exchange State Caching & Probing Flow

To prevent rate-limiting and high latency when querying external exchange APIs, the server implements an `ExchangeAccountStateCache` inside `api/` [api/server.go:51]().

### Diagram: Exchange State Probe Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handleGetExchangeAccountStates<br/>api/exchange_account_state.go"
    participant Cache as "ExchangeAccountStateCache<br/>api/server.go:51"
    participant Store as "store.Store"
    participant Probe as "probeExchangeAccountState()"

    Client->>Handler: GET /api/exchange-account-states
    Handler->>Cache: Get(userID)
    alt Cache Hit (Valid < 30s)
        Cache-->>Handler: Return Cached States
    else Cache Miss / Expired
        Cache-->>Handler: Miss
        Handler->>Store: List Exchange Credentials by userID
        Store-->>Handler: List of Accounts
        loop Concurrent Probes
            Handler->>Probe: probeExchangeAccountState(account)
            Probe->>Probe: Initialize Temp Trader & Fetch Equity
        end
        Handler->>Cache: Set(userID, states)
    end
    Handler->>Client: JSON Response {states: [...]}
```

Sources: [api/server.go:51](), [api/exchange_account_state.go:28-146]()

---

# Page: Auto Trader Core

# Auto Trader Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_onboarding.go](api/handler_onboarding.go)
- [api/launch_preflight.go](api/launch_preflight.go)
- [api/launch_preflight_test.go](api/launch_preflight_test.go)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [trader/auto_trader_decision.go](trader/auto_trader_decision.go)
- [trader/auto_trader_orders.go](trader/auto_trader_orders.go)
- [trader/auto_trader_signal_policy.go](trader/auto_trader_signal_policy.go)
- [trader/auto_trader_signal_policy_test.go](trader/auto_trader_signal_policy_test.go)
- [trader/gate/trader_account.go](trader/gate/trader_account.go)
- [trader/hyperliquid/trader_orders.go](trader/hyperliquid/trader_orders.go)
- [trader/runtime_health.go](trader/runtime_health.go)
- [trader/syncloop/syncloop.go](trader/syncloop/syncloop.go)
- [web/src/components/common/HyperliquidWalletConnect.test.tsx](web/src/components/common/HyperliquidWalletConnect.test.tsx)
- [web/src/lib/hyperliquidWallet.test.ts](web/src/lib/hyperliquidWallet.test.ts)

</details>



## Purpose and Scope

The Auto Trader Core is the central execution engine for individual trading bot instances in the NOFX system. Each `AutoTrader` represents a single trading bot with its own AI model, exchange connection, strategy configuration, and independent state. This component orchestrates the complete trading lifecycle: from initialization and configuration loading, through the main decision-execution loop (`runCycle`), to graceful shutdown.

This page covers the `AutoTrader` struct, its lifecycle management, the main trading loop, decision execution pipeline, risk control enforcement, and equity tracking. For AI decision-making logic, see [AI Decision Engine & MCP Client](#4.4). For exchange-specific implementations, see [Exchange Integrations](#4.7). For multi-trader orchestration, see [Trader Manager & Lifecycle](#4.5).

Sources: [trader/auto_trader.go:1-180](), [trader/auto_trader_loop.go:18-34]()

---

## AutoTrader Architecture

### Core Components

The `AutoTrader` struct contains all state and dependencies required for autonomous trading execution:

```mermaid
graph TB
    subgraph "AutoTrader Instance [trader/auto_trader.go]"
        AT["AutoTrader Struct"]
        Config["AutoTraderConfig<br/>(trader/auto_trader.go)"]
        State["Runtime State<br/>cycleNumber, isRunning"]
        Health["RuntimeHealthMu<br/>safeMode, aiWalletStatus"]
    end
    
    subgraph "External Dependencies"
        Trader["Trader Interface<br/>(trader/auto_trader.go:175)"]
        MCPClient["mcp.AIClient<br/>(trader/auto_trader.go:176)"]
        Store["store.Store<br/>(trader/auto_trader.go:177)"]
        StrategyEngine["kernel.StrategyEngine<br/>(trader/auto_trader.go:178)"]
    end
    
    subgraph "State Tracking"
        PosTracker["positionFirstSeenTime<br/>map[string]int64"]
        PeakCache["peakPnLCache<br/>map[string]float64"]
        Balance["initialBalance<br/>dailyPnL"]
    end
    
    subgraph "Concurrency Control"
        Mutex["isRunningMutex<br/>sync.RWMutex"]
        StopCh["stopMonitorCh<br/>chan struct{}"]
        WaitGroup["monitorWg<br/>sync.WaitGroup"]
    end
    
    AT --> Config
    AT --> State
    AT --> Health
    AT --> Trader
    AT --> MCPClient
    AT --> Store
    AT --> StrategyEngine
    AT --> PosTracker
    AT --> PeakCache
    AT --> Balance
    AT --> Mutex
    AT --> StopCh
    AT --> WaitGroup
```

Sources: [trader/auto_trader.go:1-193]()

**Key Struct Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `string` | Unique trader identifier (used for logs, database records) [trader/auto_trader.go:75]() |
| `name` | `string` | Display name for UI [trader/auto_trader.go:76]() |
| `aiModel` | `string` | AI model identifier (deepseek, qwen, etc.) [trader/auto_trader.go:78]() |
| `trader` | `Trader` | Exchange implementation interface [trader/auto_trader.go:175]() |
| `mcpClient` | `mcp.AIClient` | AI model client for decision requests [trader/auto_trader.go:176]() |
| `strategyEngine` | `*kernel.StrategyEngine` | Builds prompts and fetches market data [trader/auto_trader.go:178]() |
| `cycleNumber` | `int` | Current cycle counter [trader/auto_trader.go:179]() |
| `peakPnLCache` | `map[string]float64` | Tracks peak P&L for drawdown monitoring [trader/auto_trader.go:193]() |

Sources: [trader/auto_trader.go:72-193]()

---

## Trading Cycle Execution

### The runCycle Loop

The main trading loop evaluates conditions, polls market data, invokes the AI strategy engine, and executes returned decisions.

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant SE as StrategyEngine
    participant AI as AI Decision Engine
    participant EX as Exchange Trader
    participant DB as Store (Database)

    AT->>AT: reloadStrategyConfigIfChanged()
    AT->>AT: buildTradingContext()
    AT->>DB: saveEquitySnapshot()
    
    alt No Candidate Coins
        AT->>DB: saveDecision(skipped)
    else Has Candidates
        AT->>AI: kernel.GetFullDecisionWithStrategy()
        AI-->>AT: aiDecision (Decisions + CoT)
        
        alt AI Failure
            AT->>AT: Handle consecutiveAIFailures
            AT->>AT: Activate safeMode if failures >= 3
        else AI Success
            AT->>AT: reset consecutiveAIFailures
            loop For each decision
                AT->>AT: executeDecision()
                AT->>EX: Open/Close Position
            end
        end
        AT->>DB: saveDecision(record)
    end
```

Sources: [trader/auto_trader_loop.go:1-187]()

**Key Logic Phases:**
1. **Context Building**: Collects account balances, open positions, and candidate coin data.
2. **Equity Snapshot**: Records `TotalEquity`, `AvailableBalance`, and `PositionCount` to the `EquitySnapshot` table [trader/auto_trader_decision.go:15-34]().
3. **AI Invocation**: Calls the strategy engine to generate prompts and parse AI responses into structured `Decision` objects.
4. **Failure Handling**: If the AI payment wallet is empty or model execution fails consecutively, the trader marks health status and logs the specific error.

Sources: [trader/auto_trader_loop.go:1-187](), [trader/auto_trader_decision.go:15-34](), [trader/auto_trader_decision.go:37-57]()

---

## Risk Control Enforcement

### CODE ENFORCED Constraints

While the AI suggests trades, the `AutoTrader` enforces hard limits in code to protect capital.

| Risk Rule | Logic | Source |
|-----------|-------|--------|
| **Position Value Ratio** | Caps position size based on equity. | [trader/auto_trader_orders.go:104-108]() |
| **Max Positions** | Limits the total number of concurrent open positions. | [trader/auto_trader_orders.go:61-64]() |
| **Safe Mode** | Prevents new positions if AI fails 3+ times or wallet is empty. | [trader/auto_trader_decision.go:96-100]() |
| **Minimum Position Size** | Enforces lower bound limits on position sizes. | [trader/auto_trader_orders.go:123-126]() |

### Drawdown Monitoring System

Background routines track position performance to guard against unexpected losses or execute automated profit-taking stops.

```mermaid
graph TD
    Start["Check Positions (Ticker)"] --> GetPos["GetPositions from Exchange"]
    GetPos --> Loop["For each Position"]
    Loop --> CalcPnL["Calculate currentPnLPct"]
    CalcPnL --> UpdatePeak["Update peakPnLCache if current > peak"]
    UpdatePeak --> CheckCond{"Profit > Threshold AND<br/>Drawdown criteria met?"}
    CheckCond -- Yes --> Close["Execute Emergency Close"]
    CheckCond -- No --> Log["Log Status"]
```

Sources: [trader/auto_trader_decision.go:142-164]()

---

## Equity Tracking and Stats

### Equity Snapshots
Every trading cycle, the `AutoTrader` persists an `EquitySnapshot` [trader/auto_trader_decision.go:15-34](). This data is used by the frontend to render performance charts.
- `TotalEquity`: Wallet Balance + Unrealized P&L [trader/auto_trader_decision.go:133-138]().
- `MarginUsedPct`: Percentage of equity currently used as margin [trader/auto_trader_decision.go:182-185]().

### Trading Statistics
The backend compiles performance metrics based on account balance updates and positioning:
- **Total P&L**: Current equity minus initial balance [trader/auto_trader_decision.go:174]().
- **Unrealized Profit**: Aggregated position profit/loss levels [trader/auto_trader_decision.go:126]().

Sources: [trader/auto_trader_decision.go:111-205]()

---

## Lifecycle Management

### Trader Manager Integration

The `TraderManager` acts as the orchestrator for all active `AutoTrader` instances.

```mermaid
graph LR
    subgraph "manager/trader_manager.go"
        TM["TraderManager Struct"]
        Map["traders map[string]*AutoTrader"]
        Cache["CompetitionCache"]
    end
    
    subgraph "Lifecycle Actions"
        StartAll["StartAll()"]
        StopAll["StopAll()"]
        AutoStart["AutoStartRunningTraders()"]
    end
    
    TM --> Map
    TM --> Cache
    StartAll --> TM
    StopAll --> TM
    AutoStart --> TM
    Map --> AT["AutoTrader Instance"]
```

Sources: [manager/trader_manager.go:29-46](), [manager/trader_manager.go:92-116]()

**Key Management Methods:**
- **AutoStartRunningTraders**: Scans the database for traders with `IsRunning = true` and invokes their runtime loops in separate goroutines [manager/trader_manager.go:118-159]().
- **GetCompetitionData**: Aggregates account info and status from all traders, applying a 30-second cache to prevent exchange API rate-limiting [manager/trader_manager.go:199-231]().
- **GetStatus**: Returns a map containing runtime metrics like `call_count`, `runtime_minutes`, and `safe_mode` status for API consumers [trader/auto_trader_decision.go:60-108]().

Sources: [manager/trader_manager.go:29-46](), [manager/trader_manager.go:92-116](), [manager/trader_manager.go:118-159](), [trader/auto_trader_decision.go:60-108]()

---

# Page: AI Decision Engine & MCP Client

# AI Decision Engine & MCP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/config.go](mcp/config.go)
- [mcp/context_guard.go](mcp/context_guard.go)
- [mcp/context_guard_test.go](mcp/context_guard_test.go)
- [mcp/logger.go](mcp/logger.go)
- [mcp/options.go](mcp/options.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [mcp/provider/minimax.go](mcp/provider/minimax.go)
- [mcp/providers.go](mcp/providers.go)
- [mcp/request.go](mcp/request.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



## Purpose and Scope

This page provides full technical documentation for the **AI Decision Engine** and the **Model Context Protocol (MCP)** client package (`mcp/`) within NOFX. The MCP client package forms the abstraction boundary between NOFX's trading strategies (`kernel/`) and external Large Language Model (LLM) providers (DeepSeek, OpenAI, Anthropic, Gemini, custom endpoints, and the `claw402` x402 USDC payment gateway). 

This architecture handles functional options configuration, dynamic provider registration, request building, SSE streaming, token-budget context guarding, and structured decision parsing.

---

## 1. MCP Package Architecture & Core Client

The core client struct `mcp.Client` manages provider state, API authentication headers, HTTP transport configuration, and execution hooks [mcp/client.go:69-96](). It uses an internal `Hooks` interface (`ClientHooks`) to support dynamic dispatch (polymorphism), allowing embedded provider wrappers (such as `DeepSeekClient` or `Claw402Client`) to override request execution behavior transparently [mcp/client.go:81-96]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        SysPrompt["SystemPrompt<br/>(Prompt Kernel & Rules)"]
        UsrPrompt["UserPrompt<br/>(kernel.Context JSON)"]
        StreamChunks["SSE Stream Chunks<br/>(delta.content)"]
    end

    subgraph "Code Entity Space"
        AIClient["mcp.AIClient Interface"]
        BaseClient["mcp.Client<br/>(mcp/client.go)"]
        Claw402["payment.Claw402Client<br/>(mcp/payment/claw402.go)"]
        X402Engine["payment.X402CallStream<br/>(mcp/payment/x402.go)"]
    end

    AIClient -->|"Implemented By"| BaseClient
    AIClient -->|"Embedded & Overridden By"| Claw402
    BaseClient -->|"Hooks Dispatch"| X402Engine
    
    SysPrompt --> BaseClient
    UsrPrompt --> BaseClient
    BaseClient -->|"HTTP Post / SSE"| StreamChunks
```
**Sources:** [mcp/client.go:69-96](), [mcp/payment/claw402.go:82-90]()

### Retry Logic and Error Classification
The client enforces a deterministic retry loop in `Client.CallWithMessages` [mcp/client.go:180-221](). It catches network failures, stream interruptions, and upstream throttling (`status 429`, `status 502`, `status 503`, `status 520`) defined in `retryableErrors` [mcp/client.go:26-42](). Exponential backoff is calculated using `RetryWaitBase` multiplied by the attempt count [mcp/client.go:211-216]().

**Sources:** [mcp/client.go:15-46](), [mcp/client.go:180-221]()

---

## 2. Functional Options & Configuration Management

The `mcp` package implements the Functional Options pattern (`mcp.ClientOption`) to configure client instances without sprawling constructor signatures [mcp/options.go:8-9](). Configuration state is centralized in `mcp.Config` [mcp/config.go:13-38]().

```go
// Example initialization using functional options
client := mcp.NewClient(
    mcp.WithProvider(mcp.ProviderClaw402),
    mcp.WithTimeout(60 * time.Second),
    mcp.WithMaxTokens(4000),
)
```
[mcp/client.go:105-157](), [mcp/options.go:44-53]()

### Key Options Available
- **Dependency Injection**: `WithLogger(logger Logger)` and `WithHTTPClient(client *http.Client)`. Note that the default HTTP client wraps `security.SafeHTTPClient()` to prevent SSRF attacks [mcp/options.go:15-38](), [mcp/config.go:53]().
- **Timeouts & Retries**: `WithTimeout()`, `WithMaxRetries()`, and `WithRetryWaitBase()` [mcp/options.go:44-73]().
- **Model Parameters**: `WithMaxTokens()`, `WithMaxContext()`, and `WithTemperature()` [mcp/options.go:79-110]().
- **Provider Shortcuts**: `WithDeepSeekConfig()`, `WithQwenConfig()`, and `WithMiniMaxConfig()` [mcp/options.go:155-193]().

**Sources:** [mcp/options.go:8-193](), [mcp/config.go:13-55]()

---

## 3. Provider Registry & Extensibility

Providers register themselves with the global MCP registry during package initialization (`init()`), mapping provider strings to factory functions [mcp/providers.go](), [mcp/provider/gemini.go:14-18]().

```mermaid
graph LR
    subgraph "Provider Registry ("mcp/providers.go")"
        Reg["RegisterProvider(name, factory)"]
    end

    subgraph "Registered Providers"
        DS["DeepSeek<br/>(provider/deepseek.go)"]
        CL["Claude<br/>(provider/claude.go)"]
        GM["Gemini<br/>(provider/gemini.go)"]
        C402["Claw402<br/>(payment/claw402.go)"]
    end

    DS -->|"init()"| Reg
    CL -->|"init()"| Reg
    GM -->|"init()"| Reg
    C402 -->|"init()"| Reg

    Reg -->|"GetProvider(name)"| AIClientInst["mcp.AIClient Instance"]
```
**Sources:** [mcp/provider/gemini.go:14-18](), [mcp/payment/claw402.go:76-80]()

The API server and backend model manager use this registry to dynamically instantiate clients when traders execute their decision cycles [trader/auto_trader_loop.go:113]().

**Sources:** [trader/auto_trader_loop.go:111-115]()

---

## 4. SSE Streaming & x402 Metered Payments

For real-time generation and pay-as-you-go billing, NOFX integrates Server-Sent Events (SSE) streaming with the `claw402` x402 USDC payment protocol (`mcp/payment/x402.go`) [mcp/payment/claw402.go:82-109]().

### Payment and Settlement Flow
1. **Preflight Balance Check**: Before initiating a call, `Claw402Client.preflightBalance()` verifies that the designated Base chain EVM wallet holds sufficient USDC to cover estimated token costs, incorporating safety multipliers (e.g., `4.0x` for reasoning models) [mcp/payment/claw402.go:17-40]().
2. **402 Interception & EIP-712 Signing**: When the gateway returns HTTP `402 Payment Required`, the client decodes the `Payment-Required` header (`X402v2PaymentRequired`), constructs an EIP-712 authorization (`TransferWithAuthorization`), and signs it using the trader's EVM private key [mcp/payment/x402.go:132-204]().
3. **Usage & Cost Accounting**: Because SSE chunk headers are flushed before token counts are finalized, actual cost is derived post-stream using `store.ComputeUsageCost()` or gateway settlement headers (`X-Claw402-Settled-Usd`), which are recorded via `store.AIChargeStore` [mcp/payment/claw402.go:93-109](), [store.ai_charge.go:79-125](), [trader/auto_trader_loop.go:140-158]().

**Sources:** [mcp/payment/claw402.go:82-196](), [mcp/payment/x402.go:130-204](), [store/ai_charge.go:70-125]()

---

## 5. Context Guard & Token Management

The `mcp.ContextGuard` component protects inference calls against token context window overflow [mcp/context_guard.go](). 

- **Token Estimation**: Evaluates system prompts, historical chat messages, and live `kernel.Context` payloads.
- **Window Truncation**: When `MaxContext` is configured (> 0), the guard automatically trims older non-system messages while preserving critical system instructions and the most recent market snapshot [mcp/options.go:89-100]().

**Sources:** [mcp/options.go:89-100]()

---

## 6. Decision Parsing & Validation

Once the raw LLM response is received (either via standard completion or aggregated SSE chunks), it is passed to the strategy engine for validation and conversion into executable trading directives [trader/auto_trader_loop.go:113]().

The resulting `kernel.Decision` structures undergo strict schema checks before reaching the risk management layer (`trader/auto_trader_loop.go`), ensuring that invalid actions, malformed JSON, or out-of-bounds leverages are rejected safely.

**Sources:** [trader/auto_trader_loop.go:111-165]()

---

## Sources
- [mcp/client.go]()
- [mcp/options.go]()
- [mcp/config.go]()
- [mcp/providers.go]()
- [mcp/context_guard.go]()
- [mcp/payment/claw402.go]()
- [mcp/payment/x402.go]()
- [mcp/provider/gemini.go]()
- [store/ai_charge.go]()
- [api/handler_ai_model.go]()
- [web/src/components/trader/ModelConfigModal.tsx]()
- [web/src/components/trader/model-constants.ts]()
- [trader/auto_trader_loop.go]()

---

# Page: Trader Manager & Lifecycle

# Trader Manager & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader_status.go](api/handler_trader_status.go)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [docs/pnl.md](docs/pnl.md)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [manager/trader_manager_test.go](manager/trader_manager_test.go)
- [market/timeframe_test.go](market/timeframe_test.go)
- [trader/aster/trader_orders.go](trader/aster/trader_orders.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [trader/position_rebuild.go](trader/position_rebuild.go)
- [trader/position_rebuild_test.go](trader/position_rebuild_test.go)

</details>



**Purpose**: This page documents the `TraderManager` component, which serves as the central registry and lifecycle coordinator for all `AutoTrader` instances in the system. It manages loading trader configurations from the database, instantiating traders, coordinating concurrent execution, tracking state restoration, and aggregating cross-trader metrics for the competition leaderboard.

**Scope**: This page covers the `manager.TraderManager` class, initialization sequences, lifecycle operations (load, start, stop, remove), concurrent account health collection, and integration with the API server. For details on individual trader execution logic, see [Auto Trader Core](#4.3). For strategy configuration and AI decision-making, see [Strategy Engine & Prompt Kernel](#4.6).

---

## Architecture Overview

The `TraderManager` acts as an in-memory registry maintaining a mapping from trader IDs to live `AutoTrader` instances. It bridges the persistent storage layer (`store.Store`) with the runtime execution layer (`trader.AutoTrader`). Concurrent access is synchronized via a read-write mutex (`sync.RWMutex`).

### TraderManager Structure

**Diagram: TraderManager Component Architecture**
```mermaid
graph TB
    subgraph "manager.TraderManager"
        TM["TraderManager struct"]
        TradersMap["traders map[string]*trader.AutoTrader"]
        LoadErrorsMap["loadErrors map[string]error"]
        CompCache["competitionCache *CompetitionCache"]
        Mutex["mu sync.RWMutex"]
    end
    
    subgraph "store.Store"
        DB[("Database Store")]
        TraderStore["store.Trader()"]
        AIModelStore["store.AIModel()"]
        ExchangeStore["store.Exchange()"]
        StrategyStore["store.Strategy()"]
    end
    
    subgraph "In-Memory Traders"
        AT1["trader.AutoTrader (ID: 1)"]
        AT2["trader.AutoTrader (ID: 2)"]
    end
    
    subgraph "api.Server"
        APIServer["Server struct"]
        HandleStart["POST /api/traders/:id/start"]
        HandleStop["POST /api/traders/:id/stop"]
    end
    
    TM --> TradersMap
    TM --> LoadErrorsMap
    TM --> CompCache
    TM --> Mutex
    
    TradersMap --> AT1
    TradersMap --> AT2
    
    TM --> TraderStore
    TraderStore --> DB
    
    APIServer --> TM
    APIServer --> HandleStart
    APIServer --> HandleStop
```
Sources: [manager/trader_manager.go:29-35](), [api/server.go:20-31](), [api/server.go:182-195]()

### Key Data Structures

| Field | Type | Purpose | Source |
|-------|------|---------|--------|
| `traders` | `map[string]*trader.AutoTrader` | In-memory registry mapping trader IDs to live instances | [manager/trader_manager.go:31]() |
| `loadErrors` | `map[string]error` | Stores last load error for each trader ID (for diagnostics) | [manager/trader_manager.go:32]() |
| `competitionCache` | `*CompetitionCache` | Cached competition data with a 30-second TTL | [manager/trader_manager.go:33]() |
| `mu` | `sync.RWMutex` | Protects concurrent access to the registry maps | [manager/trader_manager.go:34]() |

Sources: [manager/trader_manager.go:29-35]()

---

## Trader Loading & Initialization

The system initializes the `TraderManager` during application startup in `main.go` and populates it using configurations stored in the database [main.go:106-112](). 

### Loading Process Flow

**Diagram: Trader Loading Sequence**
```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant TM as "manager.TraderManager"
    participant TS as "store.TraderStore"
    participant AT as "trader.AutoTrader"
    
    Main->>TM: LoadTradersFromStore(st)
    TM->>TS: ListAll()
    TS-->>TM: []Trader
    
    loop For each trader in DB
        TM->>TM: addTraderFromStore()
        TM->>AT: NewAutoTrader(config, st, userID)
        AT-->>TM: *AutoTrader
        TM->>TM: traders[id] = at
        alt IsRunning == true
            TM->>AT: go Run()
        end
    end
```
Sources: [main.go:106-112](), [trader/auto_trader.go:147-185]()

### Configuration Assembly
The `addTraderFromStore()` internal method assembles the complete `trader.AutoTraderConfig` by merging records from the database across four tables: `Trader`, `AIModel`, `Exchange`, and `Strategy`.

**Key Assembly Steps**:
1. **Strategy Loading**: Parses strategy JSON configurations via strategy parsers [manager/trader_manager.go:635-648]().
2. **Base Configuration**: Sets identifiers, display names, AI model assignments, exchange references, and initial balances [manager/trader_manager.go:651-671]().
3. **Credentials Mapping**: Switches on the exchange type to safely assign API keys and secrets for Binance, Bybit, OKX, Hyperliquid, Aster, Lighter, etc [manager/trader_manager.go:677-716]().
4. **AI Provider Binding**: Configures API keys and endpoint parameters for Qwen, DeepSeek, or custom LLM endpoints [manager/trader_manager.go:719-728]().

Sources: [manager/trader_manager.go:628-747]()

---

## Trader Lifecycle Management

### Start Operations
Traders can be started individually or in bulk. The `StartAll()` method spawns a separate goroutine for each registered trader executing its main loop [manager/trader_manager.go:91-105](). Additionally, `AutoStartRunningTraders()` queries the database for traders whose persisted state has `IsRunning = true`, automatically restoring their runtimes after a system reboot [manager/trader_manager.go:118-159]().

**Diagram: Start Trader Logic**
```mermaid
sequenceDiagram
    participant API as "api.handleStartTrader"
    participant TM as "manager.TraderManager"
    participant AT as "trader.AutoTrader"
    
    API->>TM: GetTrader(id)
    TM-->>API: *AutoTrader
    API->>AT: GetStatus()
    alt is_running == false
        API->>AT: go Run()
        API->>TM: UpdateStatus(id, true)
    end
```
Sources: [manager/trader_manager.go:91-105](), [manager/trader_manager.go:118-159](), [api/server.go:182-195]()

### Stop Operations
Stopping a trader initiates a graceful shutdown sequence that terminates background polling and monitoring routines.
- `AutoTrader.Stop()` acquires `isRunningMutex` and marks `isRunning = false` [trader/auto_trader.go:539-545]().
- It closes the `stopMonitorCh` channel to unblock waiting event loops [trader/auto_trader.go:548]().
- It waits via `monitorWg.Wait()` until all worker goroutines have safely exited [trader/auto_trader.go:549]().

Sources: [trader/auto_trader.go:538-550](), [manager/trader_manager.go:107-116]()

### Remove Operations
Removing a trader from memory (such as during deletion or hot-reloading) is handled by `RemoveTrader()`:
- Verifies existence in the `traders` map [manager/trader_manager.go:417]().
- If the trader is active (`is_running == true`), it invokes `t.Stop()` [manager/trader_manager.go:422]().
- Deletes the key from the internal registry map [manager/trader_manager.go:424]().

Sources: [manager/trader_manager.go:413-427]()

---

## Concurrent Account Metrics & Competition

The `TraderManager` computes platform-wide metrics and ranking data concurrently across all active traders.

### Competition Data Flow

**Diagram: Competition Aggregation**
```mermaid
graph LR
    API["GET /api/competition"] --> TM["TraderManager.GetCompetitionData()"]
    TM --> Cache{"Valid Cache?"}
    Cache -- Yes --> Return["Return competitionCache.data"]
    Cache -- No --> Fetch["getConcurrentTraderData()"]
    Fetch --> Concurrent["Goroutines per Trader"]
    Concurrent --> Sort["Sort by total_pnl_pct"]
    Sort --> UpdateCache["Update Cache"]
```
Sources: [manager/trader_manager.go:198-212](), [manager/trader_manager.go:213-280](), [manager/trader_manager.go:282-379]()

### Caching Mechanism
To protect exchange rate limits and database performance, competition queries are cached inside `CompetitionCache` with a 30-second TTL [manager/trader_manager.go:201-209](). When a request arrives, `GetCompetitionData()` checks the timestamp and returns the clone of cached data if fresh [manager/trader_manager.go:201-212]().

Sources: [manager/trader_manager.go:198-280]()

---

## PNL & Initial Balance Management

All return and profit calculations rely on the `InitialBalance` field stored in the database [store/trader.go:28](). 

### Core PNL Rules
1. **Initial Balance**: Captured as the account's total equity (Wallet Balance + Unrealized PnL) at the exact moment the trader is created or manually synced [docs/pnl.md:5-21]().
2. **Immutability During Cycles**: Normal runtime operations do not automatically overwrite `initial_balance`, ensuring stable performance baselines [docs/pnl.md:80-88]().
3. **Manual Recalibration**: Users can update the baseline balance following deposits or withdrawals via `UpdateInitialBalance` [store/trader.go:146-150](), [docs/pnl.md:140-167]().

Sources: [docs/pnl.md:1-60](), [store/trader.go:21-45]()

---

## API Integration & Error Handling

The HTTP API server (`api.Server`) exposes administrative and telemetry endpoints backed directly by `TraderManager` methods.

### Endpoint Mapping

| Endpoint | Handler Function | Manager Action |
|----------|------------------|----------------|
| `GET /api/traders` | `handlePublicTraderList` | Iterates `GetAllTraders()` |
| `GET /api/competition` | `handlePublicCompetition` | Calls `GetCompetitionData()` |
| `POST /api/traders/:id/start` | (Auth Protected) | Fetches trader via `GetTrader()` and invokes `Run()` |
| `POST /api/traders/:id/stop` | (Auth Protected) | Fetches trader via `GetTrader()` and invokes `Stop()` |

Sources: [api/server.go:168-174](), [manager/trader_manager.go:68-77](), [manager/trader_manager.go:91-105]()

### Load Error Tracking
If a trader fails configuration validation during store loading, the error is caught and stored in the `loadErrors` map rather than crashing the initialization sequence [manager/trader_manager.go:512-520](). This allows administrators to inspect configuration faults via the API without halting the entire trading daemon.

Sources: [manager/trader_manager.go:32](), [manager/trader_manager.go:49-53]()

---

# Page: Strategy Engine & Prompt Kernel

# Strategy Engine & Prompt Kernel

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
- [kernel/formatter.go](kernel/formatter.go)
- [kernel/prompt_builder.go](kernel/prompt_builder.go)
- [kernel/prompt_builder_test.go](kernel/prompt_builder_test.go)
- [kernel/schema.go](kernel/schema.go)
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



## Purpose & Scope

The Strategy Engine (`kernel.StrategyEngine`) and Prompt Kernel serve as the core intelligence coordinator in NOFX. They bridge raw multi-venue market data, quantitative feeds, and user-defined strategy settings into structured prompts and decisions for the AI Decision Engine.

Core responsibilities:
1. **Candidate Coin Selection**: Aggregates and filters trading candidates from static lists, AI500, OI rankings, or Vergex/Claw402 signal boards via `GetCandidateCoins()` [kernel/engine.go:414-414]().
2. **Market Data & Technical Aggregation**: Fetches multi-timeframe OHLCV klines and indicators via `fetchMarketDataWithStrategy()` [kernel/engine_analysis.go:175-175]().
3. **Quantitative Data Integration**: Pulls institutional net-flows, open interest deltas, and price gainers/losers via NofxOS and Vergex clients [kernel/engine_analysis.go:146-146]().
4. **Prompt Kernel Construction**: Assembles language-stable system prompts, schema specifications, and dynamic trading context via `BuildSystemPrompt()` [kernel/engine_prompt.go:18-18]().
5. **Validation & Limit Clamping**: Enforces hard product boundaries on risk controls, leverage, and candidate counts via `ClampLimits()` [store/strategy.go:77-184]().

**Sources**: [kernel/engine.go:95-116](), [kernel/engine.go:414-414](), [kernel/engine_analysis.go:175-175](), [kernel/engine_prompt.go:18-18](), [store/strategy.go:77-184]()

---

## Architecture & Data Flow

The engine initializes within the `AutoTrader` run loop, binding to a `store.StrategyConfig` and instantiating auxiliary client connections for `nofxos` and `vergex` providers [kernel/engine.go:208-220]().

**Diagram: Natural Language Space to Code Entity Space — Strategy Execution Pipeline**

```mermaid
graph TB
    subgraph "Natural Language & UI Space"
        UserConfig["User Strategy Studio<br/>(Strategy Studio UI / Preset)"]
        PromptDefs["Prompt Sections & Custom Prompt"]
    end

    subgraph "Code Entity Space"
        StrategyConfig["store.StrategyConfig<br/>[store/strategy.go]"]
        NewEngine["kernel.NewStrategyEngine()<br/>[kernel/engine.go]"]
        BuildContext["AutoTrader.buildTradingContext()<br/>[trader/auto_trader.go]"]
        GetCandidates["StrategyEngine.GetCandidateCoins()<br/>[kernel/engine.go]"]
        FetchMarket["fetchMarketDataWithStrategy()<br/>[kernel/engine_analysis.go]"]
        BuildPrompt["StrategyEngine.BuildSystemPrompt()<br/>[kernel/engine_prompt.go]"]
        ContextStruct["kernel.Context<br/>[kernel/engine.go]"]
    end

    UserConfig -->|"JSON payload"| StrategyConfig
    PromptDefs --> StrategyConfig
    StrategyConfig -->|"Config reference"| NewEngine
    NewEngine --> BuildContext
    BuildContext --> GetCandidates
    BuildContext --> FetchMarket
    BuildContext --> ContextStruct
    ContextStruct --> BuildPrompt
```

**Sources**: [kernel/engine.go:208-220](), [store/strategy.go:77-184](), [kernel/engine_prompt.go:18-18]()

---

## Strategy Configuration & Limit Clamping

Strategy behavior is governed by `store.StrategyConfig`, which structures coin selection, indicators, risk bounds, and prompt templates [store/strategy.go:86-106]().

### Configuration Structs and Clamping

To prevent LLM token explosion and unauthorized risk escalation, `ClampLimits()` enforces strict boundary rules [store/strategy.go:77-184]():
* **Max Candidate Coins**: Capped at `MaxCandidateCoins` (10) [store/strategy.go:15-15]().
* **Max Positions**: Bounded between 1 and `MaxPositions` (8) [store/strategy.go:16-16]().
* **Leverage Limits**: Clamped between `MinLeverage` (1) and `MaxBTCETHLeverage`/`MaxAltLeverage` (20) [store/strategy.go:20-22]().
* **Position Value Ratios**: Restricted between `MinPositionRatio` (0.5) and `MaxPositionRatio` (10.0), with Autopilot profiles clamped to a 5.0x hard cap [store/strategy.go:23-24]().

**Diagram: Natural Language Space to Code Entity Space — Risk Clamping Flow**

```mermaid
graph LR
    subgraph "Natural Language Constraints"
        RiskDesire["User Risk Desires<br/>(High Leverage / Unlimited Slots)"]
    end

    subgraph "Code Entity Space"
        Normalize["store.StrategyConfig.NormalizeProductSchema()<br/>[store/strategy.go:189]"]
        Clamp["store.StrategyConfig.ClampLimits()<br/>[store/strategy.go:77]"]
        RiskStruct["store.RiskControlConfig<br/>[store/strategy.go]"]
    end

    RiskDesire --> Normalize
    Normalize --> Clamp
    Clamp --> RiskStruct
```

**Sources**: [store/strategy.go:13-184](), [store/strategy.go:86-106]()

---

## Market Data & Candidate Coin Selection

The engine retrieves OHLCV data and filters trading symbols based on `CoinSourceConfig`.

### Pipeline Execution
1. **Parameter Extraction**: Reads primary and secondary timeframes [kernel/engine_analysis.go:179-181]().
2. **Position Retention**: Always fetches multi-timeframe history for active positions to maintain valid exit evaluations [kernel/engine_analysis.go:204-204]().
3. **Liquidity Filters**: Standard crypto symbols require Open Interest (OI) >= $15M USD, while `xyz:` asset prefixes (equities, forex, commodities) bypass OI checks [kernel/engine.go:391-401]().
4. **Source Resolution**: Resolves candidate symbols via static lists, AI500 sentiment rankings, OI top/low gainers, or Vergex/Claw402 direction boards [store/strategy.go:158-181]().

**Sources**: [kernel/engine.go:333-408](), [kernel/engine_analysis.go:175-204](), [store/strategy.go:154-181]()

---

## Quantitative Data & Position Context

When quantitative flags are enabled, the engine builds a comprehensive `kernel.Context` struct containing account snapshots, open positions, candidate pools, and analytical maps [kernel/engine.go:95-116]().

### Core Context Entities
* **`AccountInfo`**: Total equity, available balance, unrealized PnL, and margin usage metrics [kernel/engine.go:44-53]().
* **`PositionInfo`**: Symbol, side, entry/mark prices, leverage, unrealized PnL %, peak PnL %, and liquidation price [kernel/engine.go:28-41]().
* **`CandidateCoin`**: Symbol identifiers paired with source flags (`ai500`, `oi_top`, `vergex_signal`) [kernel/engine.go:56-59]().

**Sources**: [kernel/engine.go:28-116](), [kernel/engine_analysis.go:146-150]()

---

## Prompt Kernel & System Prompt Construction

The Prompt Kernel (`kernel.StrategyEngine.BuildSystemPrompt()`) generates structured, English-only system prompts to ensure model output stability across international deployments [kernel/engine_prompt.go:17-25]().

### Prompt Sections
1. **Data Dictionary & Schema**: Injects schema specifications (`GetSchemaPrompt()`) ensuring models correctly interpret JSON fields [kernel/engine_prompt.go:42-42]().
2. **Role Definition**: Integrates custom or default role parameters, dropping legacy localized sections in favor of canonical English contracts [kernel/engine_prompt.go:48-58]().
3. **Hard Constraints**: Enforces leverage caps, position ratio limits, and single-symbol/multi-asset rules [kernel/engine_prompt.go:78-78]().
4. **Trading Frequency & Entry Standards**: Instructs the model on target trade frequencies and confidence thresholds (`MinConfidence`) [kernel/engine_prompt.go:81-124]().
5. **Claw402/Vergex Mode**: When `vergex_signal` is active, the engine activates the specialized Claw402 system prompt variant enforcing signal-driven direction states, fixed 10x leverage, and full notional sizing [kernel/engine_prompt.go:37-39]().

**Sources**: [kernel/engine_prompt.go:17-124](), [kernel/schema.go:1-50](), [kernel/formatter.go:1-50]()

---

## Trading Throttling & Decision Validation

To mitigate overtrading, fee-drag, and impulsive reversals, decision output is filtered through `trader.AutoTrader` throttling rules [trader/auto_trader_throttle.go:12-26]().

### Key Throttling Rules
* **Minimum Hold Duration**: Enforces a strict minimum hold period (`autopilotMinHoldDuration` = 90 minutes) unless bypassed by strong stop-loss (`<= -3.0%`) or take-profit (`>= 8.0%`) price moves [trader/auto_trader_throttle.go:17-23]().
* **Noise Band Clamping**: Restricts flat or minor closes (`-2.0%` to `+3.0%` price PnL) within the noise window (`3 hours`) to prevent chop-trading [trader/auto_trader_throttle.go:18-25]().
* **Re-Entry Cooldown**: Imposes a `4-hour` cooldown after closing a symbol before re-entering, preventing immediate whip-saw losses [trader/auto_trader_throttle.go:21-21]().

**Sources**: [trader/auto_trader_throttle.go:12-190](), [trader/auto_trader_throttle_test.go:28-134]()

---

# Page: Exchange Integrations

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader/aster/trader_account.go](trader/aster/trader_account.go)
- [trader/binance/futures.go](trader/binance/futures.go)
- [trader/binance/futures_account.go](trader/binance/futures_account.go)
- [trader/bitget/trader_account.go](trader/bitget/trader_account.go)
- [trader/bybit/trader.go](trader/bybit/trader.go)
- [trader/bybit/trader_account.go](trader/bybit/trader_account.go)
- [trader/gate/trader.go](trader/gate/trader.go)
- [trader/interface.go](trader/interface.go)
- [trader/lighter/account.go](trader/lighter/account.go)

</details>



## Purpose and Scope

This document provides a high-level overview of NOFX's exchange integration architecture and the `Trader` interface abstraction that enables uniform interaction across multiple cryptocurrency venues. NOFX bridges centralized exchanges (CEX) and decentralized exchanges (DEX) under a common execution model.

As a parent page, this section outlines the architectural patterns, caching strategies, and common abstractions. For deep implementation details, see the child pages:
- [Exchange Interface & Abstraction](#4.7.1) — Trader interface definition, order sync loop patterns, account/order modules shared across venues.
- [Hyperliquid Integration](#4.7.2) — Hyperliquid client init, agent wallet model, precision/sigfig rules, builder fee, order sync.
- [Binance, Bybit, OKX & Bitget](#4.7.3) — Centralized exchange integrations: authentication, margin modes, order types and synchronization logic.
- [Aster, Lighter, Gate, KuCoin & Indodax](#4.7.4) — Remaining venue integrations, their credential requirements and quirks.

Sources: [trader/interface.go:9-18](), [trader/gate/trader.go:16-41]()

---

## Exchange Architecture & Abstraction

NOFX decouples trading strategies from venue-specific APIs by enforcing the `types.Trader` interface across all exchange drivers. This design ensures that components like the `AutoTrader` core or prompt kernels can place orders, query balances, and manage positions without knowing whether they are targeting a CEX or a DEX.

Title: Exchange Architecture & Trader Abstraction Topology
```mermaid
graph TB
    subgraph "Execution Layer"
        AT["AutoTrader Core"]
    end
    
    subgraph "Abstraction Space"
        TI["types.Trader Interface"]
        GTA["trader.GridTraderAdapter"]
    end
    
    subgraph "Venue Implementations"
        BF["binance.FuturesTrader"]
        BYB["bybit.BybitTrader"]
        HL["hyperliquid.HyperliquidTrader"]
        AS["aster.AsterTrader"]
        LT["lighter.LighterTraderV2"]
    end
    
    AT -->|"invokes methods on"| TI
    TI -->|"implemented by"| BF
    TI -->|"implemented by"| BYB
    TI -->|"implemented by"| HL
    TI -->|"implemented by"| AS
    TI -->|"implemented by"| LT
    
    GTA -->|"wraps"| TI
    GTA -->|"provides grid fallback"| TI
```
Sources: [trader/interface.go:9-29](), [trader/gate/trader.go:118]()

---

## Venue Categories & Adapters

NOFX integrates with two primary categories of cryptocurrency markets:

| Venue Category | Authentication Model | Key Code Modules | Examples |
|----------------|----------------------|------------------|----------|
| **Centralized Exchanges (CEX)** | API Key, Secret Key, optional Passphrase | `binance.FuturesTrader`, `bybit.BybitTrader`, `bitget.BitgetTrader`, `gate.GateTrader` | Binance, Bybit, OKX, Bitget, Gate.io, Indodax |
| **Decentralized Exchanges (DEX)** | Private Keys, L1 Wallet Addresses, Account Indices | `hyperliquid.HyperliquidTrader`, `aster.AsterTrader`, `lighter.LighterTraderV2` | Hyperliquid, Aster, Lighter |

Title: Venue Adapter Module Hierarchy
```mermaid
graph LR
    subgraph "Code Entity Space"
        subgraph "CEX Adapters"
            Binance["binance.FuturesTrader"]
            Bybit["bybit.BybitTrader"]
            Bitget["bitget.BitgetTrader"]
            Gate["gate.GateTrader"]
        end
        
        subgraph "DEX Adapters"
            Hyper["hyperliquid.HyperliquidTrader"]
            Aster["aster.AsterTrader"]
            Lighter["lighter.LighterTraderV2"]
        end
    end
    
    Binance -->|"CEX REST/WS"| CEX_API["Centralized Exchange APIs"]
    Bybit -->|"CEX REST/WS"| CEX_API
    Bitget -->|"CEX REST/WS"| CEX_API
    Gate -->|"CEX REST/WS"| CEX_API
    
    Hyper -->|"On-chain/RPC"| DEX_API["Decentralized Exchange Protocols"]
    Aster -->|"On-chain/RPC"| DEX_API
    Lighter -->|"On-chain/RPC"| DEX_API
```
Sources: [trader/gate/trader.go:16-32](), [trader/bybit/trader.go:19-40](), [trader/binance/futures.go:47-62](), [trader/bitget/trader_account.go:14-22](), [trader/aster/trader_account.go:1-13]()

---

## Core Integration Patterns

### 1. Robust HTTP Timeouts
To prevent hung connections from stalling the main trading loop, exchange clients explicitly configure custom `http.Client` instances with strict timeouts (typically 30 seconds) rather than relying on un-timed global defaults [trader/gate/trader.go:38-41](), [trader/bybit/trader.go:48-65](), [trader/binance/futures.go:66-70]().

### 2. Thread-Safe Caching
Account balances and positions are cached locally using `sync.RWMutex` wrappers with short Time-To-Live (TTL, usually 15 seconds) to mitigate rate-limiting across high-frequency strategy cycles [trader/gate/trader.go:22-32](), [trader/bybit/trader.go:24-40](), [trader/binance/futures.go:50-62]().

### 3. Precision Alignment
Different venues enforce strict decimal and step constraints. Adapters dynamically fetch precision rules—such as `qtyStep` on Bybit or `stepSize` on Binance—to format order quantities before submission [trader/bybit/trader.go:91-147](), [trader/binance/futures.go:144-164]().

For detailed interface design patterns, see [Exchange Interface & Abstraction](#4.7.1).
For venue-specific implementation quirks, see [Hyperliquid Integration](#4.7.2), [Binance, Bybit, OKX & Bitget](#4.7.3), and [Aster, Lighter, Gate, KuCoin & Indodax](#4.7.4).

Sources: [trader/interface.go:9-29](), [trader/gate/trader.go:38-41](), [trader/bybit/trader.go:91-147](), [trader/binance/futures.go:144-164]()

---

# Page: Exchange Interface & Abstraction

# Exchange Interface & Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/hyperliquid/coins.go](provider/hyperliquid/coins.go)
- [provider/hyperliquid/perp_dex_cache_test.go](provider/hyperliquid/perp_dex_cache_test.go)
- [trader/aster/trader_sync.go](trader/aster/trader_sync.go)
- [trader/binance/order_sync.go](trader/binance/order_sync.go)
- [trader/bitget/order_sync.go](trader/bitget/order_sync.go)
- [trader/bybit/order_sync.go](trader/bybit/order_sync.go)
- [trader/gate/order_sync.go](trader/gate/order_sync.go)
- [trader/interface.go](trader/interface.go)
- [trader/kucoin/order_sync.go](trader/kucoin/order_sync.go)
- [trader/lighter/order_sync.go](trader/lighter/order_sync.go)
- [trader/okx/order_sync.go](trader/okx/order_sync.go)
- [trader/syncloop/syncloop.go](trader/syncloop/syncloop.go)

</details>



## Purpose & Scope

This page documents the exchange integration layer that provides a unified interface for interacting with multiple centralized and decentralized cryptocurrency venues. The core abstraction centers around the `Trader` interface (`[trader/interface.go:13]()`), which normalizes perpetual futures trading operations, account management, leverage control, and market data retrieval across heterogeneous APIs. 

Additionally, this layer coordinates state synchronization between venues and the local database via background sync loops (`[trader/syncloop/syncloop.go:20-48]()`) and position tracking modules, ensuring AI decision engines operate on real-time, verified balances and order fills.

---

## Interface Architecture & Abstraction

The exchange abstraction layer uses the **Adapter Pattern** to provide a consistent contract across diverse venues. Two primary interfaces govern this layer:

- **`Trader` interface**: Re-exported from `types.Trader` (`[trader/interface.go:13]`), defining core perpetual futures methods (placing orders, setting leverage, fetching balances and positions).
- **`GridTrader` interface**: Extends basic trading capabilities with limit order support and order book access required by grid strategies (`[trader/interface.go:17]()`).

```mermaid
graph TB
    subgraph "Interface Definitions [trader/interface.go]"
        TraderInterface["Trader Interface<br/>types.Trader"]
        GridTraderInterface["GridTrader Interface<br/>GridTrader"]
    end
    
    subgraph "Venue Implementations"
        BinanceTrader["FuturesTrader<br/>[trader/binance/]"]
        OKXTrader["OKXTrader<br/>[trader/okx/]"]
        BybitTrader["BybitTrader<br/>[trader/bybit/]"]
        HyperliquidTrader["HyperliquidTrader<br/>[provider/hyperliquid/]"]
        AsterTrader["AsterTrader<br/>[trader/aster/]"]
    end
    
    subgraph "Adapter Layer [trader/interface.go]"
        GridTraderAdapter["GridTraderAdapter<br/>NewGridTraderAdapter()"]
    end
    
    TraderInterface --> BinanceTrader
    TraderInterface --> OKXTrader
    TraderInterface --> BybitTrader
    TraderInterface --> HyperliquidTrader
    TraderInterface --> AsterTrader
    
    GridTraderInterface --> BinanceTrader
    GridTraderInterface --> HyperliquidTrader
    
    GridTraderAdapter -.->|"wraps"| TraderInterface
    GridTraderAdapter -->|"implements"| GridTraderInterface
```

**Sources:** [trader/interface.go:10-18](), [trader/interface.go:22-29]()

---

## Order Synchronization & Background Loops

Maintaining data consistency between external exchanges and the local PostgreSQL/SQLite database (`store/`) is handled by venue-specific sync loops.

### Background Sync Loop (`syncloop`)
The `syncloop.Run` function (`[trader/syncloop/syncloop.go:20-48]()`) orchestrates background polling for trade history and fill records. It implements resilience mechanisms:
- **Exponential Backoff**: When a sync function returns an error (such as HTTP 429 rate limiting), the polling interval doubles, capped at `maxBackoff` (`[trader/syncloop/syncloop.go:15]`).
- **Automatic Recovery**: A successful execution resets the wait duration back to the base interval (`[trader/syncloop/syncloop.go:40-42]()`).
- **Graceful Shutdown**: The loop listens on a `stop` channel to immediately terminate when a trader instance halts (`[trader/syncloop/syncloop.go:29-32]()`).

```mermaid
sequenceDiagram
    participant SL as syncloop.Run<br/>[trader/syncloop/syncloop.go]
    participant Sync as SyncOrdersFromExchange<br/>[e.g. SyncOrdersFromBinance]
    participant DB as store.Store<br/>[store/]
    
    Note over SL: Timer triggers every interval
    SL->>Sync: Call syncFn()
    alt Success
        Sync->>DB: ProcessTrade() / CreateOrder()
        Sync-->>SL: nil (success)
        Note over SL: Reset wait to base interval
    else Failure / Rate Limited (429)
        Sync-->>SL: error
        Note over SL: Double wait time (capped at 5m)
    end
    SL->>SL: timer.Reset(wait)
```

**Sources:** [trader/syncloop/syncloop.go:13-48](), [trader/binance/order_sync.go:25-28]()

### Venue-Specific Order Sync Implementations
Each exchange adapter implements dedicated sync logic to normalize fill history into `store.TraderOrder` and `store.TraderFill` records:
- **Binance**: Uses incremental sync based on last known trade ID (`GetMaxTradeIDsByExchange`) combined with commission and realized PnL symbol detection (`[trader/binance/order_sync.go:65-113]()`).
- **Bybit**: Fetches execution lists via V5 HTTP endpoints (`getTradesViaHTTP`), mapping `closedSize` to determine `open_long`/`close_long` order actions (`[trader/bybit/order_sync.go:44-151]()`).
- **Gate, KuCoin, Bitget, OKX, Lighter, Aster**: Implement parallel trade fetchers (`GetTrades`) that filter by timestamps and normalize contract multipliers into base currency quantities (`[trader/gate/order_sync.go:35-148]`, `[trader/kucoin/order_sync.go:31-160]`, `[trader/bitget/order_sync.go:33-152]`, `[trader/okx/order_sync.go:36-146]`, `[trader/lighter/order_sync.go:28-32]`, `[trader/aster/trader_sync.go:28-32]()`).

**Sources:** [trader/binance/order_sync.go:25-154](), [trader/bybit/order_sync.go:38-172](), [trader/gate/order_sync.go:35-148](), [trader/kucoin/order_sync.go:31-160]()

---

## GridTraderAdapter & Limit Order Emulation

For venues lacking native limit order support or individual order cancellation primitives, NOFX provides the `GridTraderAdapter` wrapper (`[trader/interface.go:22-29]()`).

### Limit Order Mapping
`PlaceLimitOrder` translates limit requests into conditional stop/take-profit triggers when necessary (`[trader/interface.go:33-64]()`):
1. **Leverage Configuration**: Explicitly calls `SetLeverage` prior to order placement (`[trader/interface.go:35-40]()`).
2. **Conditional Execution**: 
   - Buy orders below market price use `SetStopLoss` as a conditional trigger (`[trader/interface.go:46-47]()`).
   - Sell orders above market price use `SetTakeProfit` (`[trader/interface.go:48-49]()`).

### Cancellation Safeguards
`CancelOrder` performs a type assertion on the underlying `Trader` (`[trader/interface.go:69-73]()`). If an exchange only supports global cancellation (`CancelAllOrders`), the adapter rejects individual cancellations with an error rather than clearing all active strategy orders (`[trader/interface.go:75-81]()`).

**Sources:** [trader/interface.go:22-82]()

---

## Key Components Reference

| Class / Function | File Path | Role & Description |
| :--- | :--- | :--- |
| `Trader` | `[trader/interface.go:13]()` | Core re-exported interface for perpetual futures account and order operations. |
| `GridTraderAdapter` | `[trader/interface.go:22]()` | Adapts basic `Trader` instances to support `GridTrader` limit order semantics. |
| `syncloop.Run` | `[trader/syncloop/syncloop.go:20]()` | Manages background order/fill synchronization with exponential backoff. |
| `SyncOrdersFromBinance` | `[trader/binance/order_sync.go:25]()` | Incremental trade history synchronizer using trade IDs and income detection. |
| `GetPerpDexCoins` | `[provider/hyperliquid/coins.go:192]()` | Fetches and caches tradable USDC perp assets with stale-fallback support. |

**Sources:** [trader/interface.go:13-22](), [trader/syncloop/syncloop.go:20-24](), [trader/binance/order_sync.go:25-28](), [provider/hyperliquid/coins.go:192-203]()

---

# Page: Hyperliquid Integration

# Hyperliquid Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [api/handler_hyperliquid_wallet.go](api/handler_hyperliquid_wallet.go)
- [api/handler_hyperliquid_wallet_test.go](api/handler_hyperliquid_wallet_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [store/equity.go](store/equity.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/builder_fee_test.go](trader/hyperliquid/builder_fee_test.go)
- [trader/hyperliquid/client_init.go](trader/hyperliquid/client_init.go)
- [trader/hyperliquid/client_init_test.go](trader/hyperliquid/client_init_test.go)
- [trader/hyperliquid/trader.go](trader/hyperliquid/trader.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [trader/hyperliquid/trader_sync.go](trader/hyperliquid/trader_sync.go)
- [web/src/components/common/HyperliquidFundsPanel.tsx](web/src/components/common/HyperliquidFundsPanel.tsx)
- [web/src/components/common/HyperliquidWalletConnect.tsx](web/src/components/common/HyperliquidWalletConnect.tsx)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)
- [web/src/components/trader/ExchangeConfigModal.tsx](web/src/components/trader/ExchangeConfigModal.tsx)
- [web/src/lib/api/wallet.ts](web/src/lib/api/wallet.ts)
- [web/src/lib/hyperliquidWallet.ts](web/src/lib/hyperliquidWallet.ts)

</details>



## Purpose and Scope

This document specifies the technical architecture, initialization flows, security models, multi-asset handling, precision rules, builder fee specifications, and order synchronization mechanisms for NOFX's integration with the Hyperliquid decentralized exchange (DEX). The integration is implemented primarily within the `trader/hyperliquid/` package and supported by backend handlers in `api/handler_hyperliquid_wallet.go` and frontend wallet widgets in `web/src/components/common/HyperliquidWalletConnect.tsx`.

Sources: `[trader/hyperliquid/trader.go:1-31]()`, `[api/handler_hyperliquid_wallet.go:1-28]()`, `[web/src/components/common/HyperliquidWalletConnect.tsx:1-38]()`

---

## Hyperliquid Client Initialization

The `HyperliquidTrader` struct manages connection state, API clients, metadata caching, margin modes, and unified account settings `[trader/hyperliquid/trader.go:17-31]()`. Initialization is performed via `NewHyperliquidTrader`, which parses private keys using `crypto.HexToECDSA`, configures mainnet or testnet endpoints, and initializes the underlying `hyperliquid.Exchange` client `[trader/hyperliquid/trader.go:95-162]()`.

```mermaid
graph TB
    subgraph "Initialization Space"
        Init["NewHyperliquidTrader<br/>(trader/hyperliquid/trader.go:95)"]
        Parse["crypto.HexToECDSA<br/>(trader/hyperliquid/trader.go:102)"]
        ClientInit["initExchangeClient<br/>(trader/hyperliquid/trader.go:148)"]
        SDK["hyperliquid.NewExchange<br/>(github.com/sonirico/go-hyperliquid)"]
    end

    Init --> Parse
    Parse --> ClientInit
    ClientInit --> SDK
```

Sources: `[trader/hyperliquid/trader.go:17-31]()`, `[trader/hyperliquid/trader.go:95-164]()`

---

## Agent Wallet Model & Security Architecture

NOFX enforces the Hyperliquid Agent Wallet security model to separate fund custody from trading execution keys `[trader/hyperliquid/trader.go:113-136]`. The **Main Wallet** holds USDC capital and never exposes its private key to the trading bot. The **Agent Wallet** (derived from `hyperliquid_private_key`) is authorized via EIP-712 typed-data signatures to execute trades on behalf of the main wallet without withdrawal permissions `[web/src/components/common/HyperliquidWalletConnect.tsx:56-72]()`.

```mermaid
sequenceDiagram
    participant UI as "HyperliquidWalletConnect.tsx"
    participant Wallet as "WalletProvider (MetaMask/Rabby)"
    participant API as "handler_hyperliquid_wallet.go"
    participant HL as "Hyperliquid Exchange API"

    UI->>API: "GET /hyperliquid/connect-config"
    API-->>UI: "Builder Address & Max Fee (0.05%)"
    UI->>Wallet: "Sign EIP-712 (Approve Agent & Builder)"
    Wallet-->>UI: "Signature (r, s, v)"
    UI->>API: "POST /hyperliquid/submit-exchange"
    API->>HL: "Submit Authorized Action"
    HL-->>API: "Success"
    API-->>UI: "Saved & Ready"
```

Sources: `[trader/hyperliquid/trader.go:113-136]()`, `[web/src/components/common/HyperliquidWalletConnect.tsx:223-280]`, `[api/handler_hyperliquid_wallet.go:17-46]()`

---

## XYZ DEX Non-Crypto Perps

Hyperliquid supports synthetic non-crypto perpetuals (stocks, forex, commodities, and indices) via its "xyz dex" architecture `[trader/hyperliquid/trader.go:33-60]()`. The `HyperliquidTrader` coordinates these assets separately from standard crypto perpetuals `[trader/hyperliquid/trader.go:26-30]()`.

*   **Asset Detection:** `isXyzDexAsset` (delegated to `hlprovider.IsXYZAsset`) checks if a symbol belongs to the xyz dex universe (`TSLA`, `NVDA`, `GOLD`, `EUR`, `XYZ100`, etc.) `[trader/hyperliquid/trader.go:47-79]()`.
*   **Symbol Formatting:** `convertSymbolToHyperliquid` transforms standard symbols (e.g., `TSLA` -> `xyz:TSLA`) using `hlprovider.FormatCoinForAPI` `[trader/hyperliquid/trader.go:81-85]()`.

```mermaid
graph TB
    subgraph "Routing Space"
        Route["convertSymbolToHyperliquid<br/>(trader/hyperliquid/trader.go:81)"]
        Check["isXyzDexAsset<br/>(trader/hyperliquid/trader.go:77)"]
        CryptoPath["Standard Crypto Perp<br/>(go-hyperliquid SDK)"]
        XYZPath["xyz dex Perp<br/>(xyzMeta / placeXyzOrder)"]
    end

    Route --> Check
    Check -- "false" --> CryptoPath
    Check -- "true" --> XYZPath
```

Sources: `[trader/hyperliquid/trader.go:33-85]()`

---

## Precision & Significant Figure Rules

Hyperliquid requires strict numerical normalization before order transmission:
*   **Price:** Rounded to 5 significant figures using `roundPriceToSigfigs` `[trader/hyperliquid/trader_orders.go:78-79]()`.
*   **Size:** Rounded to `szDecimals` specified in the exchange metadata for each asset `[trader/hyperliquid/trader_orders.go:89-90]()`.

Sources: `[trader/hyperliquid/trader_orders.go:78-90]()`

---

## Builder Fee Configuration & Enforcement

NOFX routes Hyperliquid orders through an official builder address with a hardcoded fee structure `[trader/hyperliquid/trader.go:69-72]()`.
*   **Builder Address:** `0x891dc6f05ad47a3c1a05da55e7a7517971faaf0d` `[api/handler_hyperliquid_wallet.go:18]()`.
*   **Fee Rate:** 50 tenths of a basis point (`50 = 5 bps = 0.05%`), matching `defaultBuilder.Fee` and `defaultHyperliquidBuilderMaxFee` `[trader/hyperliquid/trader.go:69-72]()`, `[api/handler_hyperliquid_wallet.go:17-22]()`. Users approve this builder during the frontend wallet connection flow `[web/src/components/common/HyperliquidWalletConnect.tsx:68-72]()`.

Sources: `[trader/hyperliquid/trader.go:69-72]`, `[api/handler_hyperliquid_wallet.go:17-28]`, `[web/src/components/common/HyperliquidWalletConnect.tsx:68-72]()`

---

## Order Synchronization & Position Reconciliation

The background synchronization loop pulls the latest fills from Hyperliquid to reconcile local database state with live exchange data `[trader/hyperliquid/order_sync.go:18-150]()`.

```mermaid
graph TB
    subgraph "Sync Space"
        SyncLoop["SyncOrdersFromHyperliquid<br/>(trader/hyperliquid/order_sync.go:18)"]
        GetFills["GetTrades / Fills"]
        PB["PositionBuilder<br/>(store/position_builder.go)"]
        Reconcile["ReconcileOpenPositionsWithLive<br/>(store/position_reconcile.go:37)"]
        DB[("PostgreSQL / SQLite")]
    end

    SyncLoop --> GetFills
    GetFills --> PB
    PB --> Reconcile
    Reconcile --> DB
```

Sources: `[trader/hyperliquid/order_sync.go:18-174]`, `[store/position_reconcile.go:19-111]()`

---

# Page: Binance, Bybit, OKX & Bitget

# Binance, Bybit, OKX & Bitget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/hyperliquid/coins.go](provider/hyperliquid/coins.go)
- [provider/hyperliquid/perp_dex_cache_test.go](provider/hyperliquid/perp_dex_cache_test.go)
- [trader/aster/trader_account.go](trader/aster/trader_account.go)
- [trader/aster/trader_sync.go](trader/aster/trader_sync.go)
- [trader/binance/futures.go](trader/binance/futures.go)
- [trader/binance/futures_account.go](trader/binance/futures_account.go)
- [trader/binance/order_sync.go](trader/binance/order_sync.go)
- [trader/bitget/order_sync.go](trader/bitget/order_sync.go)
- [trader/bitget/trader_account.go](trader/bitget/trader_account.go)
- [trader/bybit/order_sync.go](trader/bybit/order_sync.go)
- [trader/bybit/trader.go](trader/bybit/trader.go)
- [trader/bybit/trader_account.go](trader/bybit/trader_account.go)
- [trader/gate/order_sync.go](trader/gate/order_sync.go)
- [trader/gate/trader.go](trader/gate/trader.go)
- [trader/kucoin/order_sync.go](trader/kucoin/order_sync.go)
- [trader/lighter/account.go](trader/lighter/account.go)
- [trader/lighter/order_sync.go](trader/lighter/order_sync.go)
- [trader/okx/order_sync.go](trader/okx/order_sync.go)
- [trader/okx/trader_account.go](trader/okx/trader_account.go)
- [trader/okx/trader_margin_mode_test.go](trader/okx/trader_margin_mode_test.go)
- [trader/okx/trader_orders.go](trader/okx/trader_orders.go)

</details>



## Purpose and Scope

This page documents the centralized exchange (CEX) integrations in NOFX for Binance Futures, Bybit V5, OKX V5, and Bitget V2. It covers venue-specific authentication flows, margin mode configuration (cross vs. isolated), order types, contract size normalizations, and incremental trade synchronization logic feeding the local [store.PositionBuilder]() pipeline.

For the general exchange abstraction layer, see [Exchange Interface & Abstraction](). For decentralized or other venue implementations, see [Hyperliquid Integration]() and [Aster, Lighter, Gate, KuCoin & Indodax]().

---

## Architecture Overview & Unified CEX Abstraction

All four centralized exchange implementations fulfill the core `types.Trader` interface, translating standard order intents and balance queries into the respective REST/WebSocket signatures and payload schemas required by each exchange.

**CEX Integration Topology & Code Entities**

```mermaid
graph TB
    subgraph "NOFX Core Trading Engine"
        AutoTrader["AutoTrader Run Loop"]
        PosBuilder["store.PositionBuilder"]
    end

    subgraph "Trader Interface [types.Trader]"
        FT["binance.FuturesTrader"]
        BT["bybit.BybitTrader"]
        OT["okx.OKXTrader"]
        BgT["bitget.BitgetTrader"]
    end

    subgraph "Exchange APIs"
        BinanceAPI["Binance Futures REST/WS"]
        BybitAPI["Bybit V5 REST/WS"]
        OKXAPI["OKX V5 REST/WS"]
        BitgetAPI["Bitget V2 REST/WS"]
    end

    AutoTrader --> FT & BT & OT & BgT
    FT --> BinanceAPI
    BT --> BybitAPI
    OT --> OKXAPI
    BgT --> BitgetAPI

    FT & BT & OT & BgT --> PosBuilder
```

**CEX Comparison Matrix**

| Venue | SDK / Client Model | Position Mode | Margin Mode Handling | Order Sync Mechanism |
|---|---|---|---|---|
| **Binance** | `github.com/adshao/go-binance/v2/futures` | Dual-side (Hedge) enforced [trader/binance/futures.go:83-90]() | Per-account/request leverage and margin mode | Multi-method (Commission, PnL, Positions, `fromId`) [trader/binance/order_sync.go:25-114]() |
| **Bybit** | Direct HMAC-SHA256 HTTP API (`api.bybit.com/v5`) | Hedge/One-way | Configured per request / account settings | `/v5/execution/list` pagination [trader/bybit/order_sync.go:39-46]() |
| **OKX** | Direct signed HTTP API (`/api/v5/`) | Dual-side / Net mode | Injected via `tdMode` and `mgnMode` per request [trader/okx/trader_account.go:93-113]() | `/api/v5/trade/fills-history` [trader/okx/order_sync.go:46]() |
| **Bitget** | Direct signed HTTP API (`/api/v2/mix/`) | One-way & Hedge support | Product type `USDT-FUTURES` | `/api/v2/mix/order/fill-history` [trader/bitget/order_sync.go:47]() |

Sources: [trader/binance/futures.go:83-90](), [trader/binance/order_sync.go:25-114](), [trader/bybit/order_sync.go:39-46](), [trader/okx/trader_account.go:93-113](), [trader/okx/order_sync.go:46](), [trader/bitget/order_sync.go:47]()

---

## Binance Futures Integration (`FuturesTrader`)

The Binance integration (`FuturesTrader`) relies on the official go-binance SDK with custom broker tagging and robust time synchronization [trader/binance/futures.go:1-90]().

### Initialization & Server Time Alignment
To prevent HTTP 400 signature errors due to clock drift, `FuturesTrader` queries Binance server time upon instantiation and computes an offset applied to all outgoing signed requests [trader/binance/futures.go:65-90](). Hedge mode is strictly enforced (`setDualSidePosition(true)`) to enable simultaneous long and short holdings [trader/binance/futures.go:83-90]().

Sources: [trader/binance/futures.go:65-90]()

---

## Bybit V5 Integration (`BybitTrader`)

The Bybit V5 integration communicates directly with Bybit's V5 REST API using HMAC-SHA256 signatures with `X-BAPI-*` headers [trader/bybit/order_sync.go:39-74]().

### Execution List & Pagination
Trade and fill history is fetched via `getTradesViaHTTP`, querying `/v5/execution/list` with a `category=linear` parameter [trader/bybit/order_sync.go:43-46](). 

```mermaid
sequenceDiagram
    participant BT as BybitTrader
    participant API as Bybit V5 API (/v5/execution/list)
    participant PB as store.PositionBuilder

    BT->>API: GET /v5/execution/list (category=linear, startTime)
    API-->>BT: JSON Response (retCode=0, list:[...])
    BT->>BT: parseTradesResult() (Extract execPrice, closedSize, closedPnl)
    BT->>PB: ProcessTrade() (Reconcile fills & positions)
```

Bybit identifies closing executions through the `closedSize` field; if `closedSize > 0`, the execution action is classified as `close_long` or `close_short` depending on the fill side [trader/bybit/order_sync.go:133-151]().

Sources: [trader/bybit/order_sync.go:39-173]()

---

## OKX V5 Integration (`OKXTrader`)

OKX V5 unified accounts require special handling for margin modes and contract sizing conversions (`ctVal`) [trader/okx/trader_account.go:90-113](), [trader/okx/trader_orders.go:26-34]().

### Margin Mode & Leverage Injection
OKX V5 unified accounts do not expose a per-symbol mode-switch endpoint that works reliably across all account configurations. Calling the legacy `/api/v5/account/set-isolated-mode` endpoint returns error `51000` (`Parameter isoMode error`) on unified accounts. 

NOFX bypasses this restriction by storing the margin mode locally in `OKXTrader` and injecting it per-request via `mgnMode` on leverage requests (`/api/v5/account/set-leverage`) and via `tdMode` on order placement (`/api/v5/trade/order`) [trader/okx/trader_account.go:90-113](), [trader/okx/trader_orders.go:46-57]().

```mermaid
graph TD
    subgraph "OKXTrader State & Margin Mode"
        SetMode["SetMarginMode(symbol, isCross)"]
        StoreMode["Store isCrossMargin locally"]
        SetLev["SetLeverage() -> mgnMode injected"]
        PlaceOrd["OpenLong/Short() -> tdMode injected"]
    end

    SetMode --> StoreMode
    StoreMode --> SetLev
    StoreMode --> PlaceOrd
```

### Contract Multiplier Conversion
OKX futures (`SWAP`) operate on contract counts rather than direct base asset quantities. `OKXTrader` fetches instrument metadata (`ctVal`) to convert base asset quantities into contract lots (`sz = quantity / ctVal`) [trader/okx/trader_orders.go:26-36]().

Sources: [trader/okx/trader_account.go:90-113](), [trader/okx/order_sync.go:84-93](), [trader/okx/trader_orders.go:26-57]()

---

## Bitget V2 Integration (`BitgetTrader`)

Bitget V2 Futures integration interacts with `/api/v2/mix/` endpoints using `USDT-FUTURES` as the product type [trader/bitget/order_sync.go:33-50]().

### Fill History & Fee Extraction
Fill history extraction parses `fillList` or direct array payloads from `/api/v2/mix/order/fill-history` [trader/bitget/order_sync.go:47-88](). Bitget returns fees inside a nested `feeDetail` array, which `BitgetTrader` extracts and normalizes to positive commission values [trader/bitget/order_sync.go:98-104](). Order actions (`open_long`, `close_long`, etc.) are resolved by analyzing the `tradeSide` attribute (`buy_single`/`sell_single` for one-way mode, or `open`/`close` for hedge mode) [trader/bitget/order_sync.go:106-133]().

Sources: [trader/bitget/order_sync.go:33-153]()

---

## Order Synchronization & Consistency Logic Across CEXs

All four CEX integration modules implement background synchronization loops (`syncloop.Run`) that periodically call their respective `SyncOrdersFrom*` methods [trader/binance/order_sync.go](), [trader/bybit/order_sync.go](), [trader/okx/order_sync.go](), [trader/lighter/order_sync.go:149-159]().

### Unified Sync Pipeline

```mermaid
graph TD
    subgraph "Sync Loop [syncloop.Run]"
        Timer["Ticker Interval (e.g., 10s-60s)"]
    end

    subgraph "Venue Fetchers"
        B_Sync["SyncOrdersFromBinance"]
        By_Sync["SyncOrdersFromBybit"]
        O_Sync["SyncOrdersFromOKX"]
        Bg_Sync["SyncOrdersFromBitget"]
    end

    subgraph "Persistence Layer"
        GetOrder["orderStore.GetOrderByExchangeID()"]
        CreateOrd["orderStore.CreateOrder()"]
        CreateFill["orderStore.CreateFill()"]
        PosBuilder["store.PositionBuilder.ProcessTrade()"]
    end

    Timer --> B_Sync & By_Sync & O_Sync & Bg_Sync
    B_Sync & By_Sync & O_Sync & Bg_Sync --> GetOrder
    GetOrder -->|New Trade| CreateOrd --> CreateFill --> PosBuilder
```

1. **Deduplication**: Each trade is checked against local storage using `orderStore.GetOrderByExchangeID(exchangeID, tradeID)` to prevent duplicate entries [trader/bitget/order_sync.go:190-193]().
2. **Persistence**: New orders and fills are committed to the `store` database tables (`trader_orders`, `trader_fills`) [trader/lighter/order_sync.go:98-123]().
3. **Position Reconstruction**: `store.NewPositionBuilder` processes each chronological trade to maintain exact FIFO position states, cost bases, and realized PnL calculations locally across restarts [trader/lighter/order_sync.go:127-137]().

Sources: [trader/binance/order_sync.go:171-186](), [trader/bybit/order_sync.go:202-215](), [trader/okx/order_sync.go:176-190](), [trader/bitget/order_sync.go:182-194](), [trader/lighter/order_sync.go:149-159]()

---

# Page: Aster, Lighter, Gate, KuCoin & Indodax

# Aster, Lighter, Gate, KuCoin & Indodax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/timeframe.go](market/timeframe.go)
- [trader/bitget/trader_orders.go](trader/bitget/trader_orders.go)
- [trader/gate/trader_orders.go](trader/gate/trader_orders.go)
- [trader/indodax/trader.go](trader/indodax/trader.go)
- [trader/indodax/trader_test.go](trader/indodax/trader_test.go)
- [trader/kucoin/trader_orders.go](trader/kucoin/trader_orders.go)
- [trader/lighter/orders.go](trader/lighter/orders.go)
- [trader/lighter/orders_test.go](trader/lighter/orders_test.go)
- [web/public/exchange-icons/indodax.png](web/public/exchange-icons/indodax.png)
- [web/public/exchange-icons/indodax.svg](web/public/exchange-icons/indodax.svg)

</details>



## Purpose and Scope

This document details the implementation requirements, credential configurations, and exchange-specific quirks for the remaining venue integrations supported by the NOFX trading operating system: **Lighter**, **Gate.io**, **KuCoin**, **Indodax**, and **Aster**. All listed venues implement the unified `types.Trader` interface, allowing high-level modules to execute trading strategies across centralized (CEX) and decentralized (DEX) environments without modification [trader/indodax/trader_test.go:30-32]().

---

## Venue Credential & Architectural Summary

Each venue enforces distinct authentication protocols, signing mechanisms, and position/margin models.

| Venue | Exchange Type | Credential Requirements | Margin / Position Model | Key Implementation File |
|-------|--------------|-------------------------|-------------------------|--------------------------|
| **Lighter** | DEX | `l1_address`, Private Key | Perps (Sub-accounts via index) | `trader/lighter/orders.go` |
| **Gate.io** | CEX | API Key, Secret Key | Dual/One-way (Contract units) | `trader/gate/trader_orders.go` |
| **KuCoin** | CEX | API Key, Secret Key, Passphrase | Cross/Isolated (Lot conversion) | `trader/kucoin/trader_orders.go` |
| **Indodax** | CEX | API Key, Secret Key | Spot-only (IDR/Crypto pairs) | `trader/indodax/trader.go` |
| **Aster** | DEX | Wallet / Agent Key | Non-crypto perps / Synthetic | Internal proxy |

**Sources:** [trader/lighter/orders.go:1-36](), [trader/gate/trader_orders.go:15-40](), [trader/kucoin/trader_orders.go:34-43](), [trader/indodax/trader.go:30-50]()

---

## Lighter DEX Integration

`LighterTraderV2` handles high-performance decentralized perpetual trading. Unlike traditional CEX integrations that rely on HMAC signatures, Lighter executes state transitions via transaction signing clients (`txClient`) linked to Ethereum L1 wallet addresses [trader/lighter/orders.go:18-22]().

### Order Types and Trigger Mechanisms
Stop-loss and take-profit orders require explicit trigger prices and order type mapping:
* **Stop-Loss (`type=2`)**: Created via `CreateStopOrder` with `isAsk` evaluated based on position side (`LONG` positions use `isAsk = true` sell orders) [trader/lighter/orders.go:25-32]().
* **Take-Profit (`type=4`)**: Utilizes dedicated take-profit structures matching `isLighterTakeProfitOrder` criteria [trader/lighter/orders_test.go:192-196]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Intent["AI Strategy: Set Stop-Loss @ 3000"]
    end

    subgraph "CodeEntitySpace"
        LighterTrader["LighterTraderV2.SetStopLoss()<br/>trader/lighter/orders.go"]
        TxClient["txClient.CreateStopOrder()<br/>github.com/elliottech/lighter-go"]
    end

    Intent --> LighterTrader
    LighterTrader --> TxClient
```

**Diagram: Lighter Order Execution Bridge**

**Sources:** [trader/lighter/orders.go:18-36](), [trader/lighter/orders_test.go:150-229]()

---

## Gate.io Integration

`GateTrader` integrates with Gate.io futures using the official `gateapi-go/v6` SDK [trader/gate/trader_orders.go:10-13]().

### Contract Size & Multiplier Conversion
Gate.io measures position sizes in contract units rather than direct token quantities. The system queries contract metadata via `getContract()` and divides the target base quantity by `QuantoMultiplier` [trader/gate/trader_orders.go:56-65]().

```go
quantoMultiplier, _ := strconv.ParseFloat(contract.QuantoMultiplier, 64)
size := int64(quantity / quantoMultiplier)
```
[trader/gate/trader_orders.go:64-65]()

### Leverage & Margin Mode Adjustments
Leverage is set per symbol via `UpdatePositionLeverage` [trader/gate/trader_orders.go:16-19](). Cross margin mode is handled implicitly through leverage configurations (`0` indicating cross margin) [trader/gate/trader_orders.go:33-40]().

**Sources:** [trader/gate/trader_orders.go:15-84]()

---

## KuCoin Integration

`KuCoinTrader` implements futures execution with lot-based size constraints and explicit margin modes [trader/kucoin/trader_orders.go:1-43]().

### Order Placement Flow
When opening positions (`OpenLong` or `OpenShort`), the engine automatically clears pending orders, updates leverage, converts raw token quantities into lot units via `quantityToLots`, and posts market orders configured to `CROSS` margin mode [trader/kucoin/trader_orders.go:16-43]().

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant KC as KuCoinTrader
    participant API as KuCoin Futures API

    AT->>KC: OpenLong(symbol, quantity, leverage)
    KC->>KC: CancelAllOrders(symbol)
    KC->>KC: SetLeverage(symbol, leverage)
    KC->>KC: quantityToLots(symbol, quantity)
    KC->>API: POST /api/v1/orders {side: buy, size: lots, marginMode: CROSS}
    API-->>KC: Return orderId
    KC->>API: GET /api/v1/orders/{orderId}
    API-->>KC: DealAvgPrice (fill price)
    KC-->>AT: Execution Result Map
```

**Diagram: KuCoin Order Flow and Fill Price Query**

**Sources:** [trader/kucoin/trader_orders.go:14-69]()

---

## Indodax Integration

`IndodaxTrader` connects NOFX to Indonesia's largest spot exchange [trader/indodax/trader.go:26-30]().

### Spot-Only Restrictions
Because Indodax operates strictly as a spot exchange, all futures-specific methods—including `OpenShort`, `CloseShort`, `SetStopLoss`, and `SetTakeProfit`—are intentionally stubbed to return explicit errors when invoked [trader/indodax/trader_test.go:173-199](). `SetLeverage` and `SetMarginMode` act as safe no-ops [trader/indodax/trader_test.go:200-210]().

### Cryptographic Signing
Private API endpoints require an HMAC-SHA512 signature computed against the URL-encoded POST body using the user's secret key, accompanied by an incrementing `nonce` header [trader/indodax/trader.go:104-164]().

**Sources:** [trader/indodax/trader.go:1-191](), [trader/indodax/trader_test.go:130-211]()

---

## Venue Abstraction Architecture

To map high-level strategy decisions to venue-specific API payloads, the architecture abstracts all underlying exchange implementations behind the `Trader` interface.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Strategy["Autopilot Strategy Decision"]
    end

    subgraph "CodeEntitySpace"
        Interface["types.Trader Interface"]
        LighterImpl["LighterTraderV2<br/>trader/lighter/orders.go"]
        GateImpl["GateTrader<br/>trader/gate/trader_orders.go"]
        KuCoinImpl["KuCoinTrader<br/>trader/kucoin/trader_orders.go"]
        IndodaxImpl["IndodaxTrader<br/>trader/indodax/trader.go"]
    end

    Strategy --> Interface
    Interface --> LighterImpl
    Interface --> GateImpl
    Interface --> KuCoinImpl
    Interface --> IndodaxImpl
```

**Diagram: Venue Interface Mapping**

**Sources:** [trader/lighter/orders.go:18-22](), [trader/gate/trader_orders.go:42-45](), [trader/kucoin/trader_orders.go:14-16](), [trader/indodax/trader.go:26-30]()

---

# Page: Order Recording & Position Tracking

# Order Recording & Position Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_order.go](api/handler_order.go)
- [api/handler_stats_full.go](api/handler_stats_full.go)
- [docs/pnl.md](docs/pnl.md)
- [manager/trader_manager_test.go](manager/trader_manager_test.go)
- [market/timeframe_test.go](market/timeframe_test.go)
- [store/position.go](store/position.go)
- [store/position_builder.go](store/position_builder.go)
- [store/position_history.go](store/position_history.go)
- [store/position_query.go](store/position_query.go)
- [store/position_reconcile.go](store/position_reconcile.go)
- [store/position_reconcile_test.go](store/position_reconcile_test.go)
- [store/position_test.go](store/position_test.go)
- [trader/aster/trader_orders.go](trader/aster/trader_orders.go)
- [trader/hyperliquid/order_sync.go](trader/hyperliquid/order_sync.go)
- [trader/kucoin/order_sync_test.go](trader/kucoin/order_sync_test.go)
- [trader/position_rebuild.go](trader/position_rebuild.go)
- [trader/position_rebuild_test.go](trader/position_rebuild_test.go)
- [web/src/components/terminal/RiskRadar.tsx](web/src/components/terminal/RiskRadar.tsx)
- [web/src/lib/demo/useDemoEngine.ts](web/src/lib/demo/useDemoEngine.ts)
- [web/src/pages/TraderDashboardPage.tsx](web/src/pages/TraderDashboardPage.tsx)
- [web/src/utils/format.ts](web/src/utils/format.ts)

</details>



## Purpose and Scope

This document describes NOFX's order recording and position tracking system, which maintains a complete audit trail of all trading activity and constructs position records from individual order fills. The system handles both AI-initiated trades and manual order synchronization from exchanges, supporting position averaging (multiple opens), partial closes, FIFO matching logic, and live account reconciliation.

For information about trade execution and decision-making, see [AI Decision Engine & MCP Client](#4.4). For position display and historical analysis on the frontend, see [Competition & Leaderboard](#5.6).

**Sources**: [store/position.go:95-121](), [store/position_builder.go:11-25]()

---

## System Architecture

The order recording and position tracking system consists of primary components that work together to maintain trading state across exchanges and local SQLite/PostgreSQL databases:

### Architecture Overview Diagram

```mermaid
graph TB
    subgraph "Exchange Layer"
        ExchangeAPI["Exchange APIs<br/>(Binance, Bybit, Hyperliquid, etc)"]
    end
    
    subgraph "Synchronization Layer"
        SyncTask["SyncOrdersFromHyperliquid()<br/>SyncOrdersFromExchange()"]
        GetTrades["GetTrades() Methods<br/>Exchange-specific"]
    end
    
    subgraph "Storage Layer"
        OrderStore["OrderStore<br/>TraderOrder table"]
        FillStore["FillStore<br/>TraderFill table"]
        PositionStore["PositionStore<br/>TraderPosition table"]
    end
    
    subgraph "Processing Layer"
        PositionBuilder["PositionBuilder<br/>ProcessTrade()"]
        RebuildLogic["RebuildPositionsFromTrades()<br/>(FIFO Logic)"]
    end
    
    subgraph "Frontend Layer"
        PositionHistory["PositionHistory.tsx"]
        Dashboard["TraderDashboardPage.tsx"]
    end
    
    ExchangeAPI -->|Poll / Webhook| SyncTask
    SyncTask --> GetTrades
    GetTrades -->|Parse raw trades| OrderStore
    GetTrades -->|Parse fill data| FillStore
    GetTrades -->|Process trade| PositionBuilder
    
    PositionBuilder -->|Create/Update| PositionStore
    PositionStore -->|Query| PositionHistory
    PositionStore -->|Query| Dashboard
    
    RebuildLogic -->|Reconstruct History| PositionStore
    
    OrderStore -.Reference.-> FillStore
    FillStore -.Reference.-> PositionStore
```

**Sources**: [trader/hyperliquid/order_sync.go:18-150](), [store/position_builder.go:16-25](), [trader/position_rebuild.go:33-46](), [web/src/pages/TraderDashboardPage.tsx:119-156]()

---

## Order Recording

### Order and Fill Schema

Orders and fills are stored in separate tables with a one-to-many relationship. Each order can have multiple fill records (for partial fills or grid orders).

**TraderOrder Table** (`trader_orders`):

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Auto-increment primary key [store/order.go:14]() |
| `trader_id` | string | Trader identifier (indexed) [store/order.go:15]() |
| `exchange_id` | string | Exchange account UUID [store/order.go:16]() |
| `exchange_order_id` | string | Exchange's order ID (unique index) [store/order.go:18]() |
| `symbol` | string | Trading pair (e.g., BTCUSDT) [store/order.go:20]() |
| `side` | string | BUY or SELL [store/order.go:21]() |
| `order_action` | string | open_long, open_short, close_long, close_short [store/order.go:38]() |
| `quantity` | float64 | Order quantity [store/order.go:25]() |
| `avg_fill_price` | float64 | Weighted average fill price [store/order.go:30]() |
| `status` | string | NEW, FILLED, CANCELED [store/order.go:28]() |
| `created_at` | int64 | Order creation timestamp (Unix ms UTC) [store/order.go:40]() |

**TraderFill Table** (`trader_fills`):

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Auto-increment primary key [store/order.go:53]() |
| `exchange_trade_id` | string | Exchange's trade/fill ID (unique) [store/order.go:59]() |
| `price` | float64 | Fill price [store/order.go:62]() |
| `quantity` | float64 | Fill quantity [store/order.go:63]() |
| `realized_pnl` | float64 | Realized P&L for closing fills [store/order.go:67]() |
| `created_at` | int64 | Fill timestamp (Unix ms UTC) [store/order.go:69]() |

**Sources**: [store/order.go:13-75]()

---

### Exchange Synchronization & Reconciliation

Each exchange integration implements background order synchronization. The `AutoTrader` or API handler periodically triggers synchronization (e.g., via `syncOrdersFromExchange` or `SyncOrdersFromHyperliquid`) [api/handler_order.go:212-220](), [trader/hyperliquid/order_sync.go:18-150]().

```mermaid
sequenceDiagram
    participant Manager as "AutoTrader / Sync Loop"
    participant Handler as "SyncOrdersFromHyperliquid()"
    participant Exchange as "Exchange Provider<br/>(Hyperliquid/Binance/Aster)"
    participant PosBuilder as "PositionBuilder"
    participant Store as "PositionStore"
    
    Manager->>Handler: Trigger Sync (7d lookback)
    Handler->>Exchange: GetTrades() / GetFills()
    Exchange-->>Handler: []TradeRecord
    
    loop For each trade
        Handler->>PosBuilder: ProcessTrade()
        Note right of PosBuilder: handleOpen / handleClose
    end
    
    Handler->>Exchange: GetPositions() (Live Book)
    Exchange-->>Handler: livePositions
    Handler->>Store: ReconcileOpenPositionsWithLive()
    Note right of Store: Heals zombie OPEN rows
```

**Implementation Details**:
1. **FIFO Matching**: The `RebuildPositionsFromTrades` function provides a unified algorithm to reconstruct position history from raw trades using First-In-First-Out logic [trader/position_rebuild.go:33-46]().
2. **Dust Handling**: A `dustQuantityEpsilon` of `0.00000001` is used to absorb floating point noise during FIFO matching [trader/position_rebuild.go:16]().
3. **Side Determination**: The system automatically determines the position side (`long` or `short`) based on the trade direction and `RealizedPnL` if not explicitly provided by the exchange [trader/position_rebuild.go:96-123]().
4. **Position Reconciliation**: To prevent zombie `OPEN` rows caused by missed fills or network gaps, `reconcilePositions()` queries the live exchange positions book and reconciles local state against live inventory [trader/hyperliquid/order_sync.go:155-174]().

**Sources**: [trader/position_rebuild.go:16-93](), [trader/hyperliquid/order_sync.go:18-174](), [api/handler_order.go:212-220]()

---

## Position Tracking

### Position Storage Schema

**TraderPosition Table** (`trader_positions`):

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Auto-increment primary key [store/position.go:98]() |
| `trader_id` | string | Trader identifier [store/position.go:99]() |
| `exchange_id` | string | Exchange account UUID [store/position.go:100]() |
| `exchange_position_id` | string | Unique ID for deduplication [store/position.go:102]() |
| `symbol` | string | Trading pair symbol [store/position.go:103]() |
| `side` | string | LONG or SHORT [store/position.go:104]() |
| `entry_quantity` | float64 | Original entry quantity [store/position.go:105]() |
| `quantity` | float64 | Current remaining quantity [store/position.go:106]() |
| `entry_price` | float64 | Weighted average entry price [store/position.go:107]() |
| `exit_price` | float64 | Weighted average exit price [store/position.go:110]() |
| `realized_pnl` | float64 | Total realized P&L [store/position.go:113]() |
| `fee` | float64 | Accumulated transaction fees [store/position.go:114]() |
| `leverage` | int | Position leverage multiplier [store/position.go:115]() |
| `status` | string | OPEN or CLOSED [store/position.go:116]() |

**Sources**: [store/position.go:97-121]()

---

### PositionBuilder: Trade Processing

`PositionBuilder` handles the logic for merging trades into positions using the `ProcessTrade` method [store/position_builder.go:29-41]().

```mermaid
graph TB
    A["ProcessTrade()"] --> B{"Action Prefix?"}
    
    B -->|open_| C["handleOpen()"]
    B -->|close_| D["handleClose()"]
    
    C --> E{"Existing OPEN<br/>position?"}
    E -->|No| F["CreateOpenPosition()"]
    E -->|Yes| G["UpdatePositionQuantityAndPrice()"]
    
    D --> H["GetOpenPositionBySymbol()"]
    H --> I{"Partial or Full?"}
    I -->|qty < pos.qty| J["ReducePositionQuantity()"]
    I -->|qty >= pos.qty| K["ClosePositionFully()"]
```

**Logic for Partial vs. Full Closes**:
- **Tolerance**: A `QUANTITY_TOLERANCE` of `0.0001` is used to handle floating point precision during closes [store/position_builder.go:116]().
- **Averaging**: `handleOpen` calculates weighted average entry price when adding to an existing position [store/position_builder.go:81-92]().
- **PnL Calculation**: If `realizedPnL` is not provided by the exchange, `PositionBuilder` calculates it manually based on entry and exit prices [store/position_builder.go:119-127]().

**Sources**: [store/position_builder.go:45-93](), [store/position_builder.go:97-175]()

---

### Statistics Generation

The `PositionStore` calculates comprehensive trading metrics from closed positions:

| Metric | Calculation / Purpose |
|-------|----------------------|
| **Win Rate** | `WinTrades / TotalTrades * 100` [store/position_query.go:96]() |
| **Profit Factor** | `TotalWin / TotalLoss` [store/position_query.go:99]() |
| **Sharpe Ratio** | Calculated from the standard deviation of realized PnLs [store/position_query.go:173-195]() |
| **Max Drawdown** | Reconstructs an equity curve from realized PnLs to find the peak-to-trough dip [store/position_query.go:204-230]() |

**Drawdown Baseline**: The system requires the `startingEquity` (initial balance) to accurately calculate percentage drawdown. If unknown, it falls back to a $10,000 baseline [store/position_query.go:209-211]().

**Sources**: [store/position_query.go:66-115](), [store/position_query.go:173-230]()

---

### Adaptive Price Precision

To support high-precision assets like meme coins, NOFX uses an adaptive rounding mechanism in `adaptivePriceRound` [store/position.go:16-48]().

| Price Magnitude | Decimal Places | Multiplier |
|-----------------|----------------|------------|
| < 0.000001      | 15             | `1e15`     |
| < 0.0001        | 12             | `1e12`     |
| < 0.01          | 10             | `1e10`     |
| < 1             | 8              | `1e8`      |
| Default         | 6              | `1e6`      |

**Sources**: [store/position.go:16-48](), [web/src/utils/format.ts:28-46]()

---

## Database Initialization & Migrations

The `PositionStore` and `OrderStore` handle their own schema migrations to ensure data consistency, particularly for Unix millisecond timestamps.

- **Timestamp Migration**: Both stores check for existing `timestamp` types in PostgreSQL and convert them to `BIGINT` (Unix ms) using `EXTRACT(EPOCH FROM ...)` [store/position.go:152-160](), [store/order.go:118-125]().
- **Boolean Normalization**: `OrderStore` ensures legacy integer columns are converted to proper `BOOLEAN` types in PostgreSQL [store/order.go:98-108]().

**Sources**: [store/position.go:144-182](), [store/order.go:88-135]()

---

# Page: NOFXi Agent & Telegram Bot

# NOFXi Agent & Telegram Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [agents.md](agents.md)
- [cli.go](cli.go)
- [docker-compose.yml](docker-compose.yml)
- [docs/agent-skills/diagnostic-skills.zh-CN.md](docs/agent-skills/diagnostic-skills.zh-CN.md)
- [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md](docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md)
- [docs/architecture/AGENT_MEMORY_AND_PLANNING.md](docs/architecture/AGENT_MEMORY_AND_PLANNING.md)
- [docs/architecture/AGENT_MEMORY_AND_PLANNING.zh-CN.md](docs/architecture/AGENT_MEMORY_AND_PLANNING.zh-CN.md)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



The purpose and scope of this document covers the technical design, implementation, data flows, and security measures of the NOFXi Agent and Telegram Bot subsystems. It details how natural language user input is processed through an LLM planner and execution engine, how multi-layer conversation memory and dynamic snapshots are managed, how diagnostic skills operate, and how the Telegram bot enforces a strict **default-deny API allowlist** to protect against prompt injection attacks.

---

## 1. System Architecture & Natural Language Mapping

The NOFXi Agent operates as an intelligent conversational interface and automated orchestrator, routing natural language inputs through an LLM planner that uses a tool-calling architecture.

### 1.1. Core Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Agent` | Main orchestrator managing history, state, and tool execution. | [agent/agent.go:25-38]() |
| `chatHistory` | Recent in-memory user/assistant conversation turns. | [agent/history.go:22-30]() |
| `TaskState` | Durable summarized context surviving across turns. | [agent/memory.go:30-45]() |
| `ExecutionState` | Durable workflow state for running or blocked plans. | [agent/execution_state.go:32-49]() |
| `apiCallTool` | HTTP client allowing the Telegram bot to interact with the NOFX API. | [telegram/agent/apicall.go:17-21]() |

### 1.2. Natural Language to Code Entity Mapping

The following diagram bridges Natural Language Space to Code Entity Space, illustrating how user messages are received, routed through the planner, and mapped into concrete execution entities.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    User["User Message (Telegram/Web)"] --> Handle["agent.HandleMessage"]
    Handle --> History["chatHistory.Add"]
    Handle --> Planner["planner_runtime.thinkAndAct"]
    
    subgraph "Decision Space (agent/planner_runtime.go)"
        Planner --> CreatePlan["createExecutionPlan"]
        CreatePlan --> Plan["ExecutionPlan (JSON)"]
    end
    
    subgraph "Execution Space (Code Entities)"
        Plan --> Execute["executePlan"]
        Execute -- "Step: tool" --> ToolExec["agent.toolExecuteTrade"]
        Execute -- "Step: ask_user" --> Wait["ExecutionState.Status = waiting_user"]
        ToolExec --> TM["manager.TraderManager"]
    end
```
Sources: [agent/agent.go:222-225](), [agent/history.go:33-48](), [agent/planner_runtime.go:149-162]()

---

## 2. Multi-Layer Memory & Planning Engine

NOFXi implements a five-layer memory and planning model to maintain state across long-running trading workflows without relying on stale context [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:107-116]().

### 2.1. The Five Memory Layers
1. **chatHistory:** In-memory raw message turns capped by `maxTurns` and cleared via `/clear` [agent/history.go:40-54](), [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:117-134]().
2. **TaskState:** Persists durable high-level goals and open loops to the database under `agent_task_state_<userID>` [agent/memory.go:62-84](), [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:147-170]().
3. **ExecutionState:** Stores step-by-step workflow state, execution logs, and `WaitingState` under `agent_execution_state_<userID>` [agent/execution_state.go:107-131](), [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:185-216]().
4. **CurrentReferences:** Tracks the active conversational focus (e.g., specific strategies, traders, or models) for pronoun binding [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:219-244]().
5. **Persistent Preferences:** Stores long-term user settings (language, risk appetite) via `get_preferences` and `manage_preferences` [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:245-268]().

### 2.2. Dynamic Snapshots & Waiting State
To ensure the model never acts on obsolete data, `DynamicSnapshots` captures the current system state (live balances, active traders, model configs) before plan generation [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:269-294](). Additionally, `WaitingState` records questions asked during `ask_user` steps, ensuring short replies like `是` are correctly interpreted [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:391-412]().

Title: Memory Relationship & State Management
```mermaid
flowchart LR
    CH["chatHistory (Memory)"]
    TS["TaskState (Postgres/SQLite)"]
    ES["ExecutionState (Workflow)"]
    PL["LLM Planner Prompt"]
    DS["DynamicSnapshots (Live State)"]

    CH -->|"Recent Turns"| PL
    TS -->|"Durable Goals"| PL
    ES -->|"Step Observations"| PL
    DS -->|"Current System Fact"| PL
    
    CH -->|"Compression"| TS
    PL -->|"Updates"| ES
```
Sources: [docs/architecture/AGENT_MEMORY_AND_PLANNING.md:21-36](), [docs/architecture/AGENT_CURRENT_DESIGN.zh-CN.md:107-294]()

---

## 3. Telegram Bot Integration & Default-Deny Allowlist

The Telegram bot uses `apiCallTool` to execute requests against the NOFX API server [telegram/agent/apicall.go:15-21](). Because the bot operates with an authenticated user JWT, it implements a strict **default-deny allowlist** (`botAPIAllowlist`) to protect against prompt-injection attacks [telegram/agent/apicall.go:30-39]().

### 3.1. Allowlist Enforcement
Any HTTP request initiated by the LLM tool call must match an entry in `botAPIAllowlist` [telegram/agent/apicall.go:115-124](). If a path or method does not match, the execution is blocked immediately with an error payload [telegram/agent/apicall.go:143-158]().

* **Allowed Endpoints:** Read-only state APIs (`GET /api/positions`, `GET /api/account`, `GET /api/config`) and safe lifecycle mutations (`POST /api/traders/[id]/start`, `POST /api/traders/[id]/stop`) [telegram/agent/apicall.go:55-113]().
* **Explicitly Denied Endpoints:** Password modifications (`PUT /api/user/password`), LLM API key/endpoint swaps (`PUT /api/models`), exchange credential management (`POST/PUT/DELETE /api/exchanges*`), and wallet generation (`POST /api/wallet/generate`) [telegram/agent/apicall.go:45-54]().

Title: Telegram Bot Tool Execution and Allowlist Verification
```mermaid
graph TD
    LLM["LLM Tool Call (apiRequest)"] --> Extract["apiCallTool.execute"]
    Extract --> Parse["Parse Method and Path"]
    Parse --> Check{"isPathAllowed(method, path)"}
    
    Check -- "Match found" --> Allowed["Execute HTTP Request against 127.0.0.1:port"]
    Check -- "No match" --> Denied["Log Warning & Return JSON Error Block"]
    
    Allowed --> API["NOFX API Server"]
    Denied --> Response["Hint: Perform action in Web UI"]
```
Sources: [telegram/agent/apicall.go:30-158]()

---

## 4. Diagnostic Skills & Troubleshooting Rules

The agent adheres to an **80% skill + 20% dynamic planning** philosophy, prioritizing pre-defined diagnostic skills over open-ended reasoning for high-frequency or high-risk tasks [agents.md:23-33]().

### 4.1. Core Diagnostic Skills
* **`skill_model_api_setup` & `skill_model_config_diagnosis`:** Validates model availability, API keys, and HTTPS `custom_api_url` requirements [docs/agent-skills/diagnostic-skills.zh-CN.md:15-65]().
* **`skill_exchange_api_setup` & `skill_exchange_api_diagnosis`:** Troubleshoots exchange integration errors such as `invalid signature`, timestamp desynchronization, and missing OKX `passphrase` fields [docs/agent-skills/diagnostic-skills.zh-CN.md:72-129]().
* **`skill_trader_start_diagnosis`:** Inspects model/exchange bindings, account balances, and AI decision states when an automated trader fails to start [docs/agent-skills/diagnostic-skills.zh-CN.md:130-151]().

Sources: [agents.md:42-57](), [docs/agent-skills/diagnostic-skills.zh-CN.md:15-151]()

---

## 5. Security & CLI-Only Destructive Operations

To prevent unauthorized remote takeover or prompt-injection exploitation, destructive administrative functions have no corresponding HTTP API routes [telegram/agent/apicall.go:45-54]().

* **CLI Recovery Commands:** Sensitive operations such as password resets (`nofx reset-password`) and complete account wipes (`nofx reset-account`) are restricted to local server shell execution [cli.go:29-185]().
* **Frontend Guidance:** The web interface directs users to server CLI instructions rather than attempting unauthenticated API calls [web/src/components/auth/LoginPage.tsx:39-47](), [web/src/components/auth/ResetPasswordPage.tsx:59-102]().

Sources: [telegram/agent/apicall.go:45-54](), [web/src/components/auth/LoginPage.tsx:39-47](), [web/src/components/auth/ResetPasswordPage.tsx:59-102]()

---

# Page: Market Data & External Providers

# Market Data & External Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/data.go](market/data.go)
- [market/data_test.go](market/data_test.go)
- [market/types.go](market/types.go)
- [mcp/client_test.go](mcp/client_test.go)
- [mcp/payment/claw402_test.go](mcp/payment/claw402_test.go)
- [mcp/request_builder_test.go](mcp/request_builder_test.go)
- [provider/nofxos/claw402.go](provider/nofxos/claw402.go)
- [provider/nofxos/client.go](provider/nofxos/client.go)
- [store/ai_charge_test.go](store/ai_charge_test.go)

</details>



## Purpose and Scope

The Market Data & External Providers subsystem forms the quantitative foundation of NOFX, responsible for ingesting, normalizing, and aggregating live financial data, derivatives statistics, and external AI/quantitative signals. This data feeds directly into the AI Decision Engine, strategy execution loops, and risk management modules. 

As a parent architectural overview, this page introduces the core ingestion pipelines and external provider integrations. For detailed technical specifications, refer to the child pages:
- [Market Data Aggregation](#4.10.1)
- [Coinank & Derivatives Data](#4.10.2)
- [Vergex & NOFXOS Signal Providers](#4.10.3)

---

## 1. Market Data Aggregation & Core Ingestion (`market/`)

The `market` package coordinates real-time multi-timeframe candle fetching, technical indicator computation (EMA, MACD, RSI, ATR), and safety checks [market/data.go:28-142](). Entry points like `market.Get` and `market.GetWithExchange` inspect symbol characteristics—such as identifying decentralized perpetual assets via `IsXyzDexAsset` [market/data.go:34-44]()—to route requests between Hyperliquid native feeds [market/data.go:47-52]() and CoinAnk/Binance aggregations [market/data.go:54-58]().

Data pipelines include built-in staleness detection (`isStaleData`) to guard against price freeze anomalies [market/data.go:61-65](). The resulting normalized telemetry is wrapped in the `market.Data` struct, exposing timeframes, open interest snapshots (`OIData`), funding rates, and intraday series [market/types.go:6-20]().

Title: "MarketDataIngestionPipeline"
```mermaid
graph TD
    A["market.Get(symbol string)"] --> B{"IsXyzDexAsset(symbol)"}
    B -- "True" --> C["getKlinesFromHyperliquid()"]
    B -- "False" --> D["getKlinesFromCoinAnk()"]
    C --> E["isStaleData() Check"]
    D --> E
    E -- "Valid" --> F["Calculate Indicators: EMA20, MACD, RSI7"]
    F --> G["Fetch OIData & FundingRate"]
    G --> H["Return *market.Data"]
```
Sources: [market/data.go:28-142](), [market/types.go:6-20]()

For complete details on kline collection pipelines, timeframe parameters, and HTTP client hook integrations, see [Market Data Aggregation](#4.10.1).

---

## 2. Derivatives & Market Depth via Coinank (`provider/coinank`)

Derivatives metrics—including aggregated open interest, liquidation maps, taker buy/sell ratios, and cross-exchange instrument rankings—are integrated through the `provider/coinank` client module. This provider supplies essential macro context that informs the auto trader's directional bias and volatility assessment.

The client maintains both REST polling utilities for historical snapshot recovery and WebSocket connectors for low-latency streaming of depth and funding rates across centralized venues.

Title: "CoinankDerivativesSubsystem"
```mermaid
graph TD
    A["provider/coinank Client"] --> B["REST API: Instrument Rankings & Klines"]
    A --> C["WebSocket Stream: Real-Time Depth & Open Interest"]
    B --> D["Market Context Enrichment"]
    C --> D
```
Sources: [provider/coinank/]()

For full details on Coinank REST/WS client structures, kline mapping, and ranking enums, see [Coinank & Derivatives Data](#4.10.2).

---

## 3. External Signal Providers & Metered APIs (`provider/nofxos` & `provider/vergex`)

NOFX consumes external quantitative intelligence and directional boards from specialized external services. The `provider/nofxos` package connects to `nofxos.ai` to retrieve AI500 market scores, net fund flows (NetFlow), open interest rankings, and coin analytics [provider/nofxos/client.go:1-13]().

To support decentralized pay-as-you-go billing, `nofxos.Client` integrates with `Claw402DataClient`, routing API requests through the `claw402.ai` x402 payment gateway using USDC signatures on Base [provider/nofxos/claw402.go:17-54](). Additionally, `provider/vergex` manages integration with direction boards and sentiment dashboards.

Title: "ExternalSignalProviderAndGateway"
```mermaid
graph TD
    A["Strategy / Decision Engine"] --> B["nofxos.Client.doRequest()"]
    B --> C{"Claw402 Enabled?"}
    C -- "Yes" --> D["Claw402DataClient.DoRequest()"]
    D --> E["payment.DoX402Request (EIP-712 / USDC)"]
    E --> F["claw402.ai Gateway"]
    C -- "No" --> G["nofxos.ai Direct GET (authKey)"]
```
Sources: [provider/nofxos/client.go:96-139](), [provider/nofxos/claw402.go:76-113]()

For full details on Vergex direction boards, AI500 endpoints, `Claw402DataClient` transaction signing, and caching layers, see [Vergex & NOFXOS Signal Providers](#4.10.3).

---

# Page: Market Data Aggregation

# Market Data Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_klines.go](api/handler_klines.go)
- [api/handler_trader_symbol_test.go](api/handler_trader_symbol_test.go)
- [hook/README.md](hook/README.md)
- [hook/hooks.go](hook/hooks.go)
- [hook/http_client_hook.go](hook/http_client_hook.go)
- [hook/ip_hook.go](hook/ip_hook.go)
- [hook/trader_hook.go](hook/trader_hook.go)
- [kernel/hyperliquid_rank_test.go](kernel/hyperliquid_rank_test.go)
- [market/api_client.go](market/api_client.go)
- [market/data.go](market/data.go)
- [market/data_hyperliquid_xyz_test.go](market/data_hyperliquid_xyz_test.go)
- [market/data_klines.go](market/data_klines.go)
- [market/data_test.go](market/data_test.go)
- [market/timeframe.go](market/timeframe.go)
- [market/types.go](market/types.go)
- [provider/hyperliquid/kline.go](provider/hyperliquid/kline.go)
- [provider/hyperliquid/kline_test.go](provider/hyperliquid/kline_test.go)
- [trader/bitget/trader_orders.go](trader/bitget/trader_orders.go)
- [trader/gate/trader_orders.go](trader/gate/trader_orders.go)
- [trader/hyperliquid/symbol_conversion_test.go](trader/hyperliquid/symbol_conversion_test.go)
- [trader/kucoin/trader_orders.go](trader/kucoin/trader_orders.go)
- [web/src/lib/api/index.ts](web/src/lib/api/index.ts)

</details>



The `market` package forms the core data aggregation subsystem of NOFX, responsible for polling multi-exchange candlestick data (klines), calculating real-time technical indicators (EMA, MACD, RSI, ATR, Bollinger Bands), managing funding rates, tracking open interest, and routing asset queries across crypto, forex, and specialized decentralized asset networks (such as Hyperliquid's `xyz` dex). This page details the collection pipeline, timeframe normalization, data structures, exchange fallback mechanisms, and API endpoint integration.

---

## 1. Collection Pipeline & Orchestration

The market data collection pipeline is orchestrated primarily via `market.Get` and `market.GetWithExchange`, which normalize trading symbols, detect asset classes (such as stock/forex perpetuals on Hyperliquid vs. traditional crypto perpetuals), fetch multiple timeframe klines concurrently or sequentially, validate data freshness to prevent price freeze staleness, and compute technical indicator series [market/data.go:28-142]().

HTTP endpoints expose this pipeline via `api.Server.handleKlines`, which inspects query parameters (`symbol`, `interval`, `exchange`, `limit`), maps exchanges to the appropriate upstream provider (CoinAnk for centralized crypto exchanges, Hyperliquid for native perps/xyz assets, Alpaca for US stocks, TwelveData for forex/metals), and returns sanitized JSON arrays [api/handler_klines.go:24-82]().

### Pipeline Architecture

```mermaid
graph TD
    A["API Client Request"] -->|"/api/klines?symbol=BTCUSDT&exchange=binance"| B["api.Server.handleKlines"]
    B -->|"Route by Exchange"| C{"Exchange Type"}
    C -->| "binance / bybit / okx" | D["getKlinesFromCoinank"]
    C -->| "hyperliquid / xyz" | E["s.getKlinesFromHyperliquid"]
    C -->| "alpaca" | F["s.getKlinesFromAlpaca"]
    C -->| "forex / metals" | G["s.getKlinesFromTwelveData"]
    D --> H["coinank_api.Kline"]
    E --> I["hyperliquid.Client.GetCandles"]
    H --> J["market.Kline Array"]
    I --> J
    J --> K["HTTP Response JSON"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [market/data.go:28-142](), [api/handler_klines.go:24-82]()*

---

## 2. Klines, Timeframes, and Technical Indicators

Timeframe parsing and validation are handled by `market.NormalizeTimeframe` and `market.TFDuration`, which enforce a canonical set of intervals ranging from `1m` to `1d` [market/timeframe.go:10-44](). 

Kline retrieval functions (`getKlinesFromCoinAnk` and `getKlinesFromHyperliquid`) map string intervals to exchange-specific SDK enums [market/data_klines.go:18-152](). When fetching data from CoinAnk's free open API, the package uses backward chronological scanning (`coinank_enum.To`) and implements automatic fallback to Binance if exchange-specific liquidity or index queries fail [market/data_klines.go:76-96]().

### Timeframe & Indicator Flow

```mermaid
graph TD
    A["market.GetWithTimeframes"] --> B["market.NormalizeTimeframe"]
    B --> C{"Is Xyz Dex Asset?"}
    C -->|Yes| D["getKlinesFromHyperliquid"]
    C -->|No| E["getKlinesFromCoinAnk"]
    D --> F["calculateTimeframeSeries"]
    E --> F
    F --> G["Calculate EMA20 / EMA50"]
    F --> H["Calculate MACD"]
    F --> I["Calculate RSI7 / RSI14"]
    F --> J["Calculate BOLL Upper/Middle/Lower"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [market/data.go:144-213](), [market/timeframe.go:10-44](), [market/data_klines.go:18-153]*

---

## 3. Data Structures & Types

The `market` package defines comprehensive data contracts to encapsulate candles, indicators, open interest, and multi-timeframe series [market/types.go:6-77]().

*   `Data`: The top-level aggregated market data struct containing current prices, price change percentages across 1h and 4h horizons, current indicator values, open interest, funding rate, and intraday/longer-term context [market/types.go:6-20]().
*   `KlineBar`: Represents a single OHLCV candlestick with millisecond timestamps (`Time`, `Open`, `High`, `Low`, `Close`, `Volume`) [market/types.go:22-30]().
*   `TimeframeSeriesData`: Aggregates full OHLCV arrays alongside pre-calculated indicator vectors (`EMA20Values`, `EMA50Values`, `MACDValues`, `RSI7Values`, `RSI14Values`, `BOLLUpper`, `BOLLMiddle`, `BOLLLower`, and `ATR14`) for a specific timeframe [market/types.go:32-48]().
*   `OIData` & `IntradayData`: Specialized telemetry containers capturing open interest metrics and short-term (3-minute interval) indicator series [market/types.go:50-65]().

Sources: [market/types.go:6-77]()

---

## 4. Exchange-Specific Providers & Fallback Logic

To handle fragmented liquidity across centralized exchanges and decentralized perpetual protocols, `market` delegates data fetching based on asset metadata and exchange flags [market/data.go:34-78]().

1.  **Hyperliquid & XYZ Assets**: Assets recognized as Hyperliquid perpetuals or `xyz` dex instruments (stocks, forex, commodities) are routed directly to `hyperliquid.Client.GetCandles`, preserving the required `xyz:` prefix formatting [market/data_klines.go:115-152]().
2.  **CoinAnk Integration**: Centralized cryptocurrency exchanges (Binance, Bybit, OKX, Bitget, Gate, Aster) use `coinank_api.Kline` [market/data_klines.go:18-113](). Symbol formatting adjustments (e.g., converting `BTCUSDT` to OKX's `BTC-USDT-SWAP` format) are automatically applied [api/handler_klines.go:160-169]().
3.  **Staleness Detection**: The function `isStaleData` evaluates consecutive klines to detect price freeze conditions, throwing guard errors before corrupting AI decision prompts [market/data.go:61-65]().

Sources: [market/data.go:34-78](), [market/data_klines.go:18-152](), [api/handler_klines.go:160-169]()

---

## 5. HTTP API Client & Hook Integration

The package interacts with external APIs via robust HTTP client implementations [market/api_client.go](). Network calls incorporate hook integrations (`hook/` package) that support custom proxy routing, IP rotation, and HTTP client interceptors [hook/http_client_hook.go](). This ensures high availability when polling rate-limited public market data endpoints across cloud provider regions.

Sources: [market/api_client.go](), [hook/http_client_hook.go]()

---

# Page: Coinank & Derivatives Data

# Coinank & Derivatives Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/coinank/base_coin.go](provider/coinank/base_coin.go)
- [provider/coinank/coinank_api/base_coin.go](provider/coinank/coinank_api/base_coin.go)
- [provider/coinank/coinank_api/base_coin_test.go](provider/coinank/coinank_api/base_coin_test.go)
- [provider/coinank/coinank_api/depth_ws.go](provider/coinank/coinank_api/depth_ws.go)
- [provider/coinank/coinank_api/depth_ws_test.go](provider/coinank/coinank_api/depth_ws_test.go)
- [provider/coinank/coinank_api/kline.go](provider/coinank/coinank_api/kline.go)
- [provider/coinank/coinank_api/kline_test.go](provider/coinank/coinank_api/kline_test.go)
- [provider/coinank/coinank_api/kline_ws.go](provider/coinank/coinank_api/kline_ws.go)
- [provider/coinank/coinank_api/kline_ws_test.go](provider/coinank/coinank_api/kline_ws_test.go)
- [provider/coinank/coinank_enum/exchange.go](provider/coinank/coinank_enum/exchange.go)
- [provider/coinank/coinank_enum/instrument_agg_sort_by.go](provider/coinank/coinank_enum/instrument_agg_sort_by.go)
- [provider/coinank/coinank_enum/interval.go](provider/coinank/coinank_enum/interval.go)
- [provider/coinank/coinank_enum/product_type.go](provider/coinank/coinank_enum/product_type.go)
- [provider/coinank/coinank_enum/side.go](provider/coinank/coinank_enum/side.go)
- [provider/coinank/coinank_enum/sort_type.go](provider/coinank/coinank_enum/sort_type.go)
- [provider/coinank/coinank_enum/url.go](provider/coinank/coinank_enum/url.go)
- [provider/coinank/coinank_http.go](provider/coinank/coinank_http.go)
- [provider/coinank/instrument_agg_rank.go](provider/coinank/instrument_agg_rank.go)
- [provider/coinank/instruments.go](provider/coinank/instruments.go)
- [provider/coinank/open_interest.go](provider/coinank/open_interest.go)

</details>



The `provider/coinank/` package and its sub-package `provider/coinank/coinank_api/` form the derivatives data integration layer within NOFX. This subsystem connects NOFX to Coinank's REST and WebSocket Application Programming Interfaces, providing real-time and historical klines, order book depth, open interest metrics, funding rates, instrument rankings, and exchange enumerations. These market aggregates feed both manual monitoring dashboards and the `kernel/` AI decision engines.

---

## 1. Core HTTP Client & Response Envelopes

The base HTTP transport layer is managed by `CoinankClient`, which handles authentication via API keys, query parameter serialization, and unified response unmarshaling for all REST calls.

```go
type CoinankClient struct {
	Url    string
	Apikey string
}

type CoinankResponse[T any] struct {
	Success bool   `json:"success"`
	Code    string `json:"code"`
	Data    T      `json:"data"`
}
```

Clients are instantiated using `NewCoinankClient`, which accepts the base URL and API key. Requests are signed by injecting the `apikey` header into outbound `http.Request` objects with a default client timeout of 30 seconds.

Sources:
- `provider/coinank/coinank_http.go:16-43` [provider/coinank/coinank_http.go]()

---

## 2. REST Data Clients & Endpoints

The REST API exposes specialized modules for klines, symbol configurations, and open interest metrics.

### Klines and Base Coin Symbols
Historical klines are retrieved via `Kline`, which queries Coinank's open endpoint and maps raw float arrays into structured `KlineResult` structs containing start/end timestamps, open, high, low, close prices, volume, quantity, and trade counts.

```go
func Kline(ctx context.Context, symbol string, exchange coinank_enum.Exchange, ts int64, side coinank_enum.Side, size int, interval coinank_enum.Interval) ([]coinank.KlineResult, error)
```

Asset metadata and filterable instrument lists are retrieved through `BaseCoinSymbols`, which queries supported exchanges, products, and price precisions.

```go
func BaseCoinSymbols(ctx context.Context, exchangeName coinank_enum.Exchange, symbol string, baseCoin string) ([]BaseCoinResponse, error)
```

Sources:
- `provider/coinank/coinank_api/kline.go:18-53` [provider/coinank/coinank_api/kline.go]()
- `provider/coinank/coinank_api/base_coin.go:10-35` [provider/coinank/coinank_api/base_coin.go]()

### Open Interest & Market Analytics
The Open Interest subsystem (`provider/coinank/open_interest.go`) provides access to aggregated and exchange-specific derivatives data:
- `OpenInterestAll`: Retrieves global asset holdings grouped by exchange.
- `OpenInterestChartV2`: Fetches historical exchange charts for specific base coins and intervals.
- `OpenInterestSymbolChart`: Queries trading pair open interest with pagination and boundary timestamps (`endTime`).
- `OpenInterestKline`: Provides open interest candlestick data.
- `OpenInterestAggKline`: Aggregated open interest klines across multiple venues.
- `TickersTopOIByEx`: Real-time top open interest trackers by exchange.
- `InstrumentsOiVsMc`: Tracks Open Interest to Market Cap ratios over time.

Sources:
- `provider/coinank/open_interest.go:11-179` [provider/coinank/open_interest.go]()

```mermaid
sequenceDiagram
    participant Caller as "Strategy / Kernel"
    participant API as "provider/coinank/coinank_api/kline.go:Kline"
    participant Client as "provider/coinank/coinank_http.go:CoinankClient"
    participant Remote as "Coinank REST API"

    Caller->>API: Kline(ctx, "BTCUSDT", Binance, ts, To, 10, Hour1)
    API->>Client: get(ctx, "/api/kline/list/open", paramsMap)
    Client->>Remote: GET /api/kline/list/open?symbol=BTCUSDT&...
    Remote-->>Client: HTTP Response (JSON)
    Client-->>API: Raw JSON String
    API-->>Caller: []coinank.KlineResult
```
Sources:
- `provider/coinank/coinank_http.go:46-67` [provider/coinank/coinank_http.go]()
- `provider/coinank/coinank_api/kline.go:18-53` [provider/coinank/coinank_api/kline.go]()

---

## 3. WebSocket Real-Time Streaming Clients

For low-latency applications, Coinank provides WebSocket feeds for klines, tickers, and order book depth.

### Kline & Ticker WebSocket (`KlineWs`)
Managed in `provider/coinank/coinank_api/kline_ws.go`, `KlineWs` connects to `MainWsUrl` (`wss://ws.coinank.com/ws`), multiplexing incoming streams into Go channels (`KlineCh` and `TickersCh`).

```go
type KlineWs struct {
	conn      *websocket.Conn
	KlineCh   <-chan *WsResult[coinank.KlineResult]
	TickersCh <-chan *WsResult[KlineTickers]
}
```

Subscriptions are performed by sending JSON payloads with `"op": "subscribe"` and formatted argument strings like `kline@BTCUSDT@Binance@1m`.

Sources:
- `provider/coinank/coinank_api/kline_ws.go:14-35` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/kline_ws.go:37-76` [provider/coinank/coinank_api/kline_ws.go]()

### Order Book Depth WebSocket (`DepthWs`)
Managed in `provider/coinank/coinank_api/depth_ws.go`, `DepthWs` connects to `MainDepthWsUrl` (`wss://ws.coinank.com/wsDepth/wsKline`) to stream granular order book depth data via `DepthV3Ch`.

```go
type DepthWs struct {
	conn      *websocket.Conn
	DepthV3Ch <-chan *WsResult[DepthV3]
}

type DepthV3 struct {
	Type string     `json:"type"`
	Ts   uint64     `json:"ts"`
	Asks [][]string `json:"asks"`
	Bids [][]string `json:"bids"`
}
```

Sources:
- `provider/coinank/coinank_api/depth_ws.go:11-29` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:31-70` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:103-108` [provider/coinank/coinank_api/depth_ws.go]()

```mermaid
graph TD
    sub1[""External Coinank WebSocket Feed""] -->|"wss://ws.coinank.com/ws"| sub2[""provider/coinank/coinank_api/kline_ws.go:KlineWs""]
    sub1 -->|"wss://ws.coinank.com/wsDepth/wsKline"| sub3[""provider/coinank/coinank_api/depth_ws.go:DepthWs""]
    
    sub2 -->|"handleResponse()"| sub4[""provider/coinank/coinank_api/kline_ws.go:KlineCh""]
    sub2 -->|"handleResponse()"| sub5[""provider/coinank/coinank_api/kline_ws.go:TickersCh""]
    
    sub3 -->|"depth_read()"| sub6[""provider/coinank/coinank_api/depth_ws.go:DepthV3Ch""]
```
Sources:
- `provider/coinank/coinank_api/kline_ws.go:14-35` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/kline_ws.go:105-152` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:11-29` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:72-101` [provider/coinank/coinank_api/depth_ws.go]()

---

## 4. Enums and Parameter Constants

The `provider/coinank/coinank_enum/` package defines type-safe constants used across REST queries and WebSocket subscriptions:

- **Intervals**: Timeframes ranging from `Second1` (`1s`) to `Year1` (`1y`), defined in `provider/coinank/coinank_enum/interval.go`.
- **Sides**: Historical search directions (`To` and `From`), defined in `provider/coinank/coinank_enum/side.go`.
- **Exchanges & Product Types**: Identifiers for centralized and decentralized venues (e.g., `Binance`, `OKX`, `Bybit`, `Hyperliquid`) and product types (`SWAP`, `SPOT`).

Sources:
- `provider/coinank/coinank_enum/interval.go:1-34` [provider/coinank/coinank_enum/interval.go]()
- `provider/coinank/coinank_enum/side.go:1-9` [provider/coinank/coinank_enum/side.go]()

---

# Page: Vergex & NOFXOS Signal Providers

# Vergex & NOFXOS Signal Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [mcp/client_test.go](mcp/client_test.go)
- [mcp/payment/claw402_test.go](mcp/payment/claw402_test.go)
- [mcp/request_builder_test.go](mcp/request_builder_test.go)
- [provider/nofxos/ai500_cache.go](provider/nofxos/ai500_cache.go)
- [provider/nofxos/ai500_cache_test.go](provider/nofxos/ai500_cache_test.go)
- [provider/nofxos/claw402.go](provider/nofxos/claw402.go)
- [provider/nofxos/client.go](provider/nofxos/client.go)
- [provider/nofxos/client_resolve.go](provider/nofxos/client_resolve.go)
- [provider/nofxos/oi.go](provider/nofxos/oi.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/ai_charge_test.go](store/ai_charge_test.go)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)

</details>



## Purpose and Scope
This page documents the integration of external intelligence and market-wide quantitative signal providers within the NOFX trading operating system: the **Vergex** directional board and liquidation heatmap client (`provider/vergex`), the **NOFXOS** data aggregator covering AI500, fund netflow, and open interest rankings (`provider/nofxos`), the **Claw402** x402 payment-gated micro-service router, and the backend HTTP routing surface (`api/handler_vergex`).

Sources: `provider/vergex/client.go`, `provider/nofxos/claw402.go`, `api/handler_vergex.go`

---

## 1. Vergex Direction Board & Heatmap Client (`provider/vergex`)

The `provider/vergex` package implements a specialized client that communicates with Vergex endpoints via the Claw402 gateway, utilizing ECP-256 wallet signatures (`CLAW402_WALLET_KEY`) for pay-per-request authentication (`[provider/vergex/client.go:22-114]()`).

### Core Structs and Constants
* **`Client`**: Manages the base URL, ECSDA private key, HTTP client, and logging hooks (`[provider/vergex/client.go:34-40]()`).
* **`Query`**: Encapsulates request parameters including `MarketType`, `Symbol`, `Chain`, `LiqBand`, and `Category` (`[provider/vergex/client.go:41-47]()`).
* **`DirectionChangeItem`**: Represents normalized leaderboard entities carrying score, bias, and ranking metadata (`[provider/vergex/client.go:58-72]()`).

```mermaid
graph TD
    A["StrategyEngine"] --> B["Client.GetDirectionChangeLeaderboard"]
    B --> C["doGET"]
    C --> D["DirectionLeaderboardPath"]
    A --> E["Client.GetCostLiquidationHeatmap"]
    E --> F["CostLiquidationHeatmapPath"]
```
Sources: `provider/vergex/client.go:22-114`, `kernel/engine.go:109-109`

### Key Methods
* `GetDirectionChangeLeaderboard(ctx context.Context)`: Fetches aggregate multi-asset market direction rankings (`[provider/vergex/client.go:116-122]`).
* `GetDirectionChangeCurrent(ctx context.Context, symbol string)`: Queries real-time directional stability and reversal indicators for a specific trading symbol (`[provider/vergex/client.go:124-130]`).
* `GetCostLiquidationHeatmap(ctx context.Context, q Query)`: Retrieves bucketed address cost bases and liquidation risk distributions (`[provider/vergex/client.go:161-168]`).
* `GetFlowMarkets(ctx context.Context, chain, window string, limit int)`: Fetches net-flow market rankings across specified time windows (`[provider/vergex/client.go:174-186]`).

Sources: `provider/vergex/client.go:116-186`

---

## 2. NOFXOS Signal Providers & Claw402 Resolution (`provider/nofxos`)

The `provider/nofxos` package aggregates high-frequency market intelligence, including market-wide Open Interest (`OI`) rankings, net flow statistics, and AI500 candidate lists (`[provider/nofxos/oi.go:1-50]()`).

### Claw402 Payment Gateway Integration
To consume fee-bearing data services, `Claw402DataClient` wraps HTTP requests with micro-payment headers using an Ethereum private key (`[provider/nofxos/claw402.go:17-54]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["Claw402DataClient.DoRequest"] --> B["mapEndpoint"]
    B --> C["payment.MakeClaw402SignFunc"]
    C --> D["payment.DoX402Request"]
    D --> E["httpClient.Do"]
end
```
Sources: `provider/nofxos/claw402.go:17-113`

### Open Interest & Ranking Data Structures
* **`OIPosition`**: Tracks delta percentage, USDT value changes, and net longs/shorts per asset (`[provider/nofxos/oi.go:11-23]()`).
* **`OIRankingData`**: Combines top-increase and low-decrease rankings over a designated timeframe (`[provider/nofxos/oi.go:41-47]()`).
* **`FormatOIRankingForAI`**: Serializes ranking metrics into structured Markdown payloads for strategy consumption (`[provider/nofxos/oi.go:157-202]()`).

Sources: `provider/nofxos/oi.go:11-202`, `provider/nofxos/claw402.go:17-113`

---

## 3. API Handler Surface (`api/handler_vergex`)

The Gin API router exposes Vergex functionality under authenticated proxy endpoints (`[api/handler_vergex.go:14-112]()`). Every request validates the active user session and resolves their specific Claw402 wallet key (`[api/handler_vergex.go:114-135]()`).

### Endpoint Registry
* `GET /api/vergex/direction-change/leaderboard`: Handled by `handleVergexDirectionChangeLeaderboard` (`[api/handler_vergex.go:14-26]()`).
* `GET /api/vergex/direction-change/current`: Handled by `handleVergexDirectionChangeCurrent` (`[api/handler_vergex.go:28-45]()`).
* `GET /api/vergex/direction-change/history`: Handled by `handleVergexDirectionChangeHistory` (`[api/handler_vergex.go:47-71]()`).
* `GET /api/vergex/cost-liquidation-heatmap`: Handled by `handleVergexCostLiquidationHeatmap` (`[api/handler_vergex.go:73-90]()`).
* `GET /api/vergex/flow-markets`: Handled by `handleVergexFlowMarkets` (`[api/handler_vergex.go:92-112]()`).

Sources: `api/handler_vergex.go:14-135`

---

## 4. Data Flow & Natural Language to Code Entity Mapping

The following diagram bridges natural language provider concepts with concrete Go types and methods across the backend modules.

```mermaid
graph TD
    NL_DirectionBoard["Natural Language: Directional Leaderboard"] --> Entity_Client["vergex.Client"]
    NL_DirectionBoard --> Entity_Handler["api.Server.handleVergexDirectionChangeLeaderboard"]
    
    NL_Heatmap["Natural Language: Liquidation Heatmap"] --> Entity_Heatmap["vergex.Query & GetCostLiquidationHeatmap"]
    
    NL_Netflow["Natural Language: Net-Flow Ranking"] --> Entity_Flow["vergex.Client.GetFlowMarkets"]
    
    NL_OI["Natural Language: Open Interest Top/Low"] --> Entity_OI["nofxos.OIRankingData"]
    
    Entity_Client --> Code_Engine["kernel.StrategyEngine"]
    Entity_OI --> Code_Engine
end
```
Sources: `provider/vergex/client.go:116-186`, `provider/nofxos/oi.go:41-47`, `api/handler_vergex.go:14-112`, `kernel/engine.go:107-112`

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/landing/FooterSection.tsx](web/src/components/landing/FooterSection.tsx)
- [web/src/components/landing/LoginModal.tsx](web/src/components/landing/LoginModal.tsx)
- [web/src/contexts/AuthContext.tsx](web/src/contexts/AuthContext.tsx)
- [web/src/i18n/translations.ts](web/src/i18n/translations.ts)
- [web/src/pages/LandingPage.tsx](web/src/pages/LandingPage.tsx)
- [web/src/test/setup.ts](web/src/test/setup.ts)
- [web/vitest.config.ts](web/vitest.config.ts)

</details>



This document describes the React-based web interface of the NOFX AI Trading System, including the component hierarchy, page structure, data fetching patterns, design system, and user interaction flows. As a parent page, it provides a high-level overview of the frontend architecture and links to detailed child pages for each module.

## Overview & Architecture

The frontend is a single-page application (SPA) built with **React 18**, **TypeScript**, and **Vite** [web/package.json:28-61](). It provides a responsive, real-time trading dashboard with support for multiple traders, AI model configuration, exchange integration, and performance monitoring. Key dependencies include:

- **SWR** for declarative data fetching with auto-refresh and caching [web/package.json:34]()
- **Recharts** and **Lightweight Charts** for equity curves and market analysis [web/package.json:25-32]()
- **Tailwind CSS** for styling (Neo-gold design system) [web/package.json:59]()
- **React Context** for global state (Auth, Language, Dialogs) [web/src/App.tsx:1-4]()
- **Lucide Icons** for consistent iconography [web/package.json:26]()
- **Framer Motion** for UI transitions and animations [web/package.json:23]()

```mermaid
graph TB
    subgraph "Root Application"
        App["App.tsx<br/>(Root Component)"]
    end
    
    subgraph "Context Providers"
        LanguageProvider["LanguageProvider<br/>contexts/LanguageContext"]
        AuthProvider["AuthProvider<br/>contexts/AuthContext"]
        ConfirmDialogProvider["ConfirmDialogProvider<br/>components/common/ConfirmDialog"]
    end
    
    subgraph "Routing Layer"
        AppRoutes["AppRoutes<br/>router/AppRoutes"]
    end
    
    subgraph "Child Modules"
        Routing["Application Structure & Routing<br/>(#5.1)"]
        Landing["Landing Page & Branding<br/>(#5.2)"]
        Auth["Authentication Pages<br/>(#5.3)"]
        Traders["AI Traders Management<br/>(#5.4)"]
        Dashboard["Terminal Dashboard<br/>(#5.5)"]
        Competition["Competition & Leaderboard<br/>(#5.6)"]
        Charts["Chart Components<br/>(#5.7)"]
        State["State Management & Data Fetching<br/>(#5.8)"]
        Design["Design System & Styling<br/>(#5.9)"]
        I18n["Internationalization<br/>(#5.10)"]
        Settings["Help, FAQ & Settings Pages<br/>(#5.11)"]
    end
    
    App --> LanguageProvider
    LanguageProvider --> AuthProvider
    AuthProvider --> ConfirmDialogProvider
    ConfirmDialogProvider --> AppRoutes
    
    AppRoutes --> Routing
    AppRoutes --> Landing
    AppRoutes --> Auth
    AppRoutes --> Traders
    AppRoutes --> Dashboard
    AppRoutes --> Competition
    AppRoutes --> Charts
    AppRoutes --> State
    AppRoutes --> Design
    AppRoutes --> I18n
    AppRoutes --> Settings
```

Sources: [web/src/App.tsx:1-16](), [web/package.json:1-74]()

---

## Sub-Topic Summary & Child Pages

### Application Structure & Routing
The application uses `react-router-dom` for navigation. The entry point `App.tsx` wraps the router in essential provider hierarchies (`LanguageProvider`, `AuthProvider`, `ConfirmDialogProvider`) [web/src/App.tsx:1-16](). Route protection handles authentication requirements and login-required overlays.
- For details, see [Application Structure & Routing](#5.1).

Sources: [web/src/App.tsx:1-16](), [web/src/contexts/AuthContext.tsx:15-38]()

### Landing Page & Branding
The public-facing `LandingPage` incorporates components like `TerminalHero`, `AgentGrid`, `LiveFeed`, and `DeploymentHub`, paired with brand components and a feature-rich `FooterSection` [web/src/pages/LandingPage.tsx:39-46](), [web/src/components/landing/FooterSection.tsx:9-43]().
- For details, see [Landing Page & Branding](#5.2).

Sources: [web/src/pages/LandingPage.tsx:13-64](), [web/src/components/landing/FooterSection.tsx:9-160]()

### Authentication Pages
Manages login modals and pages, user registration, whitelist/registration-disabled states, CLI password reset guidance, and full integration with `AuthContext` [web/src/contexts/AuthContext.tsx:15-38](), [web/src/components/landing/LoginModal.tsx:10-74]().
- For details, see [Authentication Pages](#5.3).

Sources: [web/src/contexts/AuthContext.tsx:15-226](), [web/src/components/landing/LoginModal.tsx:10-74]()

### AI Traders Management
The central management hub (`AITradersPage`) providing trader CRUD actions, configuration modals, balance verification, exchange connectivity, model selection, and the Strategy Studio UI [web/src/i18n/translations.ts:116-194]().
- For details, see [AI Traders Management](#5.4).

Sources: [web/src/i18n/translations.ts:116-194]()

### Terminal Dashboard
Provides high-fidelity telemetry, P/L statistics, active positions, execution logs, orchestration topology, order book, liquidation map, risk radar, edge profile, and the built-in demo engine.
- For details, see [Terminal Dashboard](#5.5).

Sources: [web/src/i18n/translations.ts:30-115]()

### Competition & Leaderboard
Renders public trader battles, equity comparisons, head-to-head metrics, and real-time leaderboard rankings [web/src/i18n/translations.ts:97-115]().
- For details, see [Competition & Leaderboard](#5.6).

Sources: [web/src/i18n/translations.ts:97-115]()

### Chart Components
Encompasses the charting architecture including `AdvancedChart`, `ChartWithOrders`, `EquityChart`, `KlineChart`, `ChartTabs`, and position history views utilizing `lightweight-charts` and `recharts` [web/package.json:25-32]().
- For details, see [Chart Components](#5.7).

Sources: [web/package.json:25-32](), [web/src/i18n/translations.ts:71-96]()

### State Management & Data Fetching
Covers `HttpClient` wrapper configurations, SWR polling strategies, `api/` library modules, launch helpers, stores, and React hooks.
- For details, see [State Management & Data Fetching](#5.8).

Sources: [web/src/contexts/AuthContext.tsx:53-82]()

### Design System & Styling
Defines the Neo-gold design system, Tailwind configuration (`tailwind.config.js`), `index.css` CSS variables, shadcn/Radix UI primitives, and the `DeepVoidBackground` component [web/package.json:11-30]().
- For details, see [Design System & Styling](#5.9).

Sources: [web/package.json:11-30]()

### Internationalization
Implements `LanguageContext`, `translations.ts`, and strategy translation dictionaries supporting English (`en`), Chinese (`zh`), and Indonesian (`id`) [web/src/i18n/translations.ts:1-3]().
- For details, see [Internationalization](#5.10).

Sources: [web/src/i18n/translations.ts:1-3]()

### Help, FAQ & Settings Pages
Houses FAQ layout components, `SettingsPage`, `DataPage`, `HeaderBar`, `SetupPage`, and beginner guide cards.
- For details, see [Help, FAQ & Settings Pages](#5.11).

Sources: [web/src/pages/LandingPage.tsx:28-37]()

---

# Page: Application Structure & Routing

# Application Structure & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/auth/LoginRequiredOverlay.tsx](web/src/components/auth/LoginRequiredOverlay.tsx)
- [web/src/components/auth/RegisterPage.tsx](web/src/components/auth/RegisterPage.tsx)
- [web/src/components/auth/RegistrationDisabled.test.tsx](web/src/components/auth/RegistrationDisabled.test.tsx)
- [web/src/components/auth/RegistrationDisabled.tsx](web/src/components/auth/RegistrationDisabled.tsx)
- [web/src/components/common/SiteFooter.tsx](web/src/components/common/SiteFooter.tsx)
- [web/src/components/common/WhitelistFullPage.tsx](web/src/components/common/WhitelistFullPage.tsx)
- [web/src/components/landing/FooterSection.tsx](web/src/components/landing/FooterSection.tsx)
- [web/src/components/landing/LoginModal.tsx](web/src/components/landing/LoginModal.tsx)
- [web/src/contexts/AuthContext.tsx](web/src/contexts/AuthContext.tsx)
- [web/src/i18n/translations.ts](web/src/i18n/translations.ts)
- [web/src/pages/BeginnerOnboardingPage.tsx](web/src/pages/BeginnerOnboardingPage.tsx)
- [web/src/pages/LandingPage.tsx](web/src/pages/LandingPage.tsx)
- [web/src/router/AppRoutes.tsx](web/src/router/AppRoutes.tsx)
- [web/src/router/paths.ts](web/src/router/paths.ts)

</details>



## Purpose and Scope

This document details the React frontend application structure, client-side routing implementation, provider hierarchy, and route protection mechanisms in NOFX. It outlines how `App.tsx` [web/src/App.tsx:6-16]() initializes global context providers, how `AppRoutes` [web/src/router/AppRoutes.tsx:4]() manages navigation via `react-router-dom`, and how unauthenticated access is intercepted using overlays and token validation.

---

## Core Application Architecture & Provider Hierarchy

The NOFX frontend application utilizes a nested provider layout centered in `web/src/App.tsx` [web/src/App.tsx:6-16](). Global states—such as localization, user authentication session management, and modal confirmation dialogs—wrap the entire routing infrastructure before rendering any page components.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A["Application Root"]
    B["Localization Layer"]
    C["Authentication Session"]
    D["Dialog Interceptor"]
    E["Router Engine"]
    end

    subgraph "CodeEntitySpace"
    App["App<br/>web/src/App.tsx:6"]
    LanguageProvider["LanguageProvider<br/>web/src/contexts/LanguageContext.tsx:3"]
    AuthProvider["AuthProvider<br/>web/src/contexts/AuthContext.tsx:42"]
    ConfirmDialogProvider["ConfirmDialogProvider<br/>web/src/components/common/ConfirmDialog.tsx:10"]
    AppRoutes["AppRoutes<br/>web/src/router/AppRoutes.tsx:4"]
    end

    A --> App
    App --> LanguageProvider
    LanguageProvider --> AuthProvider
    AuthProvider --> ConfirmDialogProvider
    ConfirmDialogProvider --> AppRoutes

    B -.-> LanguageProvider
    C -.-> AuthProvider
    D -.-> ConfirmDialogProvider
    E -.-> AppRoutes
```

**Sources:** [web/src/App.tsx:6-16](), [web/src/contexts/AuthContext.tsx:42-78](), [web/src/router/AppRoutes.tsx:4]()

### Provider Implementation Details

| Provider Component | Code Location | Core Responsibility |
|--------------------|---------------|---------------------|
| `LanguageProvider` | `web/src/contexts/LanguageContext.tsx:3` | Manages active UI language (`en`, `zh`, `id`) and provides translation context functions. |
| `AuthProvider` | `web/src/contexts/AuthContext.tsx:42` | Handles JWT token persistence in `localStorage`, user session state, and login/register communication with `/api/login` and `/api/register`. |
| `ConfirmDialogProvider` | `web/src/components/common/ConfirmDialog.tsx:10` | Provides a programmatic hook-based confirmation dialog context for destructive operations (e.g. trader deletion). |

**Sources:** [web/src/App.tsx:8-12](), [web/src/contexts/AuthContext.tsx:42-78](), [web/src/contexts/AuthContext.tsx:125-159]()

---

## Client-Side Routing & Path Resolution

Navigation in NOFX is driven by `react-router-dom` via `AppRoutes` [web/src/router/AppRoutes.tsx:4](). All route strings are centralized in `web/src/router/paths.ts` [web/src/router/paths.ts:12-27]() to ensure consistency across UI navigation links and programmatic redirects.

### Route Registry and Path Constants

```mermaid
graph LR
    subgraph "CodeEntitySpace"
    PathModule["ROUTES<br/>web/src/router/paths.ts:12"]
    RouterComp["AppRoutes<br/>web/src/router/AppRoutes.tsx:4"]
    LegacyComp["LegacyHashRedirect<br/>web/src/router/AppRoutes.tsx:87"]
    end

    PathModule --> RouterComp
    LegacyComp --> RouterComp
```

**Sources:** [web/src/router/paths.ts:12-27](), [web/src/router/AppRoutes.tsx:4](), [web/src/router/AppRoutes.tsx:87-111]()

The router handles legacy hash-based navigation (e.g., `/#competition` or `/#traders`) through `LegacyHashRedirect` [web/src/router/AppRoutes.tsx:87-111](), which reads `location.hash` and performs an inline replacement navigation to clean path-based endpoints.

**Sources:** [web/src/router/AppRoutes.tsx:87-111]()

---

## Route Protection & Login-Required Overlays

Authentication state is synchronized by `AuthProvider` [web/src/contexts/AuthContext.tsx:42-78](). When a 401 Unauthorized response is intercepted by the `httpClient`, an `unauthorized` window event is emitted, which triggers state cleanup (`setUser(null)`, `setToken(null)`) [web/src/contexts/AuthContext.tsx:81-95]().

### Layout Chrome & Interception Flow

Most authenticated routes are wrapped in `AppChrome` [web/src/router/AppRoutes.tsx:122-189](), which embeds the `HeaderBar` [web/src/router/AppRoutes.tsx:162](), main viewport, `SiteFooter` [web/src/router/AppRoutes.tsx:178](), and the `LoginRequiredOverlay` [web/src/router/AppRoutes.tsx:180]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    Header["HeaderBar<br/>web/src/components/common/HeaderBar.tsx"]
    AppChrome["AppChrome<br/>web/src/router/AppRoutes.tsx:122"]
    Overlay["LoginRequiredOverlay<br/>web/src/components/auth/LoginRequiredOverlay.tsx:14"]
    Landing["LandingPage<br/>web/src/pages/LandingPage.tsx:13"]
    end

    Landing --> Header
    Header -->|onLoginRequired| Overlay
    AppChrome --> Overlay
```

**Sources:** [web/src/router/AppRoutes.tsx:122-189](), [web/src/components/auth/LoginRequiredOverlay.tsx:14-18](), [web/src/pages/LandingPage.tsx:21-24]()

When an unauthenticated user attempts to access restricted features or clicks protected nav items, `LoginRequiredOverlay` presents a terminal-themed modal (`auth_protocol.exe`) providing direct action routes to `/login` and `/register` [web/src/components/auth/LoginRequiredOverlay.tsx:53-136]().

**Sources:** [web/src/components/auth/LoginRequiredOverlay.tsx:14-154]()

---

## URL Parameter Handling & Trader Slugs

The application handles dynamic entity routing for individual AI trading instances using slugified parameters.

### Trader Slug Encoding & Decoding

Instead of exposing raw UUIDs in the URL query string, trader routes encode identifiers via `getTraderSlug` and decode them via `findTraderBySlug` [web/src/router/AppRoutes.tsx:48-65]():
- `getTraderSlug`: Takes a `TraderInfo` object and concatenates `trader_name` with the first 4 characters of `trader_id` [web/src/router/AppRoutes.tsx:48-51]().
- `findTraderBySlug`: Parses the slug string by locating the trailing hyphen and matching both the trader name and ID prefix against the active trader list [web/src/router/AppRoutes.tsx:53-65]().
- `buildDashboardPath`: Constructs URL query parameters (`/dashboard?trader=slug`) for clean browser history management [web/src/router/paths.ts:77-83]().

**Sources:** [web/src/router/AppRoutes.tsx:48-65](), [web/src/router/paths.ts:77-83]()

---

# Page: Landing Page & Branding

# Landing Page & Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/nofx-banner.svg](docs/assets/nofx-banner.svg)
- [web/public/images/nofx_mascot.b.png](web/public/images/nofx_mascot.b.png)
- [web/public/images/nofx_mascot.png](web/public/images/nofx_mascot.png)
- [web/src/components/landing/brand/AgentTerminal.tsx](web/src/components/landing/brand/AgentTerminal.tsx)
- [web/src/components/landing/brand/BrandFeatures.tsx](web/src/components/landing/brand/BrandFeatures.tsx)
- [web/src/components/landing/brand/BrandHero.tsx](web/src/components/landing/brand/BrandHero.tsx)
- [web/src/components/landing/brand/BrandStats.tsx](web/src/components/landing/brand/BrandStats.tsx)
- [web/src/components/landing/brand/Marquee.tsx](web/src/components/landing/brand/Marquee.tsx)
- [web/src/components/landing/core/AgentGrid.tsx](web/src/components/landing/core/AgentGrid.tsx)
- [web/src/components/landing/core/DeploymentHub.tsx](web/src/components/landing/core/DeploymentHub.tsx)
- [web/src/components/landing/core/LiveFeed.tsx](web/src/components/landing/core/LiveFeed.tsx)
- [web/src/components/landing/core/TerminalHero.tsx](web/src/components/landing/core/TerminalHero.tsx)
- [web/src/components/ui/input.tsx](web/src/components/ui/input.tsx)
- [web/src/index.css](web/src/index.css)
- [web/tailwind.config.js](web/tailwind.config.js)

</details>



## Purpose and Scope

This document details the public-facing landing page architecture, branding components, telemetry simulations, and deployment entry points of the NOFX system. The landing page acts as the initial access point for unauthenticated visitors and new users, presenting system capabilities, high-frequency trading simulations, asset class selector grids, and local/server deployment guides via a cream-paper terminal aesthetic (`--nofx-bg: #F1ECE2`, `--nofx-gold: #E0483B`) [web/src/index.css:13-20]().

Sources: [web/src/index.css:13-20]()

---

## Landing Page Architecture & Component Hierarchy

The landing page is composed of modular functional sections orchestrated under `LandingPage` and integrated into the primary application router (`App.tsx`).

### Diagram: Landing Page Component & Route Mapping
```mermaid
graph TB
            subgraph "Routing Layer"
                App["App.tsx"]
            end
            subgraph "Page Container"
                LandingPage["LandingPage.tsx"]
            end
            subgraph "Core Components"
                TerminalHero["TerminalHero.tsx"]
                AgentGrid["AgentGrid.tsx"]
                LiveFeed["LiveFeed.tsx"]
                DeploymentHub["DeploymentHub.tsx"]
            end
            subgraph "Nested Subcomponents"
                AgentTerminal["AgentTerminal.tsx"]
                Marquee["Marquee.tsx"]
            end
            App --> LandingPage
            LandingPage --> TerminalHero
            LandingPage --> AgentGrid
            LandingPage --> LiveFeed
            LandingPage --> DeploymentHub
            TerminalHero --> AgentTerminal
            LandingPage --> Marquee
```
Sources: [web/src/components/landing/core/TerminalHero.tsx:1-19](), [web/src/components/landing/core/AgentGrid.tsx:47-58](), [web/src/components/landing/core/LiveFeed.tsx:46-62](), [web/src/components/landing/core/DeploymentHub.tsx:5-15]()

---

## Core Visual Components

### TerminalHero & AgentTerminal
`TerminalHero` [web/src/components/landing/core/TerminalHero.tsx:19-81]() serves as the primary visual anchor, combining system diagnostics panels with live market data polling and nested terminal widgets (`AgentTerminal` [web/src/components/landing/brand/AgentTerminal.tsx:3-93]()).

- **Market Data Polling**: Uses a React `useEffect` hook to asynchronously query `/api/klines` for tickers (`AAPL`, `MSFT`, `NVDA`, `TSLA`, `GOLD`, `EURUSD`, `SPX`) in parallel [web/src/components/landing/core/TerminalHero.tsx:34-81]().
- **Price Formatting**: Normalizes closing prices dynamically, applying 4 decimal places for instruments valued under 1.0 and 2 decimal places for higher-value assets [web/src/components/landing/core/TerminalHero.tsx:55-59]().

### Diagram: TerminalHero Market Data Fetching Loop
```mermaid
sequenceDiagram
            participant TH as "TerminalHero.tsx"
            participant API as "/api/klines"
            participant State as "setPrices()"
            TH->>API: "fetch(/api/klines?symbol=xyz:AAPL&interval=1m&limit=1)"
            API-->>TH: "JSON Kline Payload"
            TH->>State: "Parse close price and update state dictionary"
```
Sources: [web/src/components/landing/core/TerminalHero.tsx:34-81](), [web/src/components/landing/brand/AgentTerminal.tsx:3-93]()

### LiveFeed (HFT Simulation)
The `LiveFeed` component [web/src/components/landing/core/LiveFeed.tsx:46-62]() generates continuous high-frequency execution and risk check events to emulate live trading operations.
- **Log Generation**: `generateLog()` constructs structured entries categorized by type (`EXEC`, `SIGNAL`, `RISK`, `MACRO`, `SYS`) [web/src/components/landing/core/LiveFeed.tsx:12-44]().
- **Polling Interval**: Refreshes the log state every 800ms via `setInterval` [web/src/components/landing/core/LiveFeed.tsx:54-59]().
- **Responsive Presentation**: Desktop view renders a single-line ticker with smooth motion transitions [web/src/components/landing/core/LiveFeed.tsx:84-100](); mobile view renders a vertical log stack [web/src/components/landing/core/LiveFeed.tsx:103-114]().

Sources: [web/src/components/landing/core/LiveFeed.tsx:12-114]()

---

## Strategy and Deployment Sections

### AgentGrid
`AgentGrid` [web/src/components/landing/core/AgentGrid.tsx:47-58]() exposes predefined strategy units (`ALPHA-1`, `BETA-X`, `GAMMA-RAY`) across various asset classes.
- **Metrics Display**: Renders simulated APY, win rates, and risk classification tags [web/src/components/landing/core/AgentGrid.tsx:131-156]().
- **Authentication Guard**: `handleInitialize` checks user authentication state via `useAuth()`, redirecting authenticated users to `/strategy` and guests to `/login` [web/src/components/landing/core/AgentGrid.tsx:48-57]().

### DeploymentHub
`DeploymentHub` [web/src/components/landing/core/DeploymentHub.tsx:5-15]() details containerized installation instructions and interactive onboarding steps.
- **One-Line Installer**: Provides a copy-to-clipboard widget for the root installation script `curl -fsSL https://raw.githubusercontent.com/NoFxAiOS/nofx/main/install.sh | bash` [web/src/components/landing/core/DeploymentHub.tsx:7-13]().
- **Guided Onboarding Steps**: Explains instance claiming, wallet funding, and the initial AI trade launch sequence [web/src/components/landing/core/DeploymentHub.tsx:42-55]().

Sources: [web/src/components/landing/core/AgentGrid.tsx:47-166](), [web/src/components/landing/core/DeploymentHub.tsx:5-115]()

---

## Design System & Theme Specifications

NOFX utilizes a cream-paper terminal theme configured via CSS custom properties and Tailwind extensions (`web/tailwind.config.js` and `web/src/index.css`) [web/src/index.css:13-68](), [web/tailwind.config.js:9-30]().

| CSS Variable / Token | Value | Role in UI |
|---|---|---|
| `--nofx-gold` | `#E0483B` | Vermilion brand accent and highlight color [web/src/index.css:15]() |
| `--nofx-bg` | `#F1ECE2` | Primary warm cream-paper background [web/src/index.css:16]() |
| `--nofx-accent` | `#E0483B` | Primary interactive element accent [web/src/index.css:17]() |
| `--nofx-border` | `rgba(26, 24, 19, 0.14)` | Structural panel and grid borders [web/src/index.css:19]() |
| `--binance-green` | `#2E8B57` | Forest green indicator for bullish outcomes [web/src/index.css:44]() |
| `--binance-red` | `#D6433A` | Crimson indicator for bearish outcomes [web/src/index.css:47]() |

- **Tech Borders**: Custom utility class `.tech-border` providing corner brackets that expand on hover [web/src/index.css:76-111]().
- **Branding Assets**: Visual identity elements, including SVG banners and mascot definitions, are stored under `docs/assets/nofx-banner.svg` [docs/assets/nofx-banner.svg:1-44]().

Sources: [web/src/index.css:13-111](), [web/tailwind.config.js:9-30](), [docs/assets/nofx-banner.svg:1-44]()

---

# Page: Authentication Pages

# Authentication Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/auth/LoginRequiredOverlay.tsx](web/src/components/auth/LoginRequiredOverlay.tsx)
- [web/src/components/auth/OnboardingModeSelector.tsx](web/src/components/auth/OnboardingModeSelector.tsx)
- [web/src/components/auth/RegisterPage.tsx](web/src/components/auth/RegisterPage.tsx)
- [web/src/components/auth/RegistrationDisabled.test.tsx](web/src/components/auth/RegistrationDisabled.test.tsx)
- [web/src/components/auth/RegistrationDisabled.tsx](web/src/components/auth/RegistrationDisabled.tsx)
- [web/src/components/common/SiteFooter.tsx](web/src/components/common/SiteFooter.tsx)
- [web/src/components/common/WhitelistFullPage.tsx](web/src/components/common/WhitelistFullPage.tsx)
- [web/src/components/landing/FooterSection.tsx](web/src/components/landing/FooterSection.tsx)
- [web/src/components/landing/LoginModal.tsx](web/src/components/landing/LoginModal.tsx)
- [web/src/contexts/AuthContext.tsx](web/src/contexts/AuthContext.tsx)
- [web/src/i18n/translations.ts](web/src/i18n/translations.ts)
- [web/src/pages/BeginnerOnboardingPage.tsx](web/src/pages/BeginnerOnboardingPage.tsx)
- [web/src/pages/LandingPage.tsx](web/src/pages/LandingPage.tsx)
- [web/src/router/AppRoutes.tsx](web/src/router/AppRoutes.tsx)
- [web/src/router/paths.ts](web/src/router/paths.ts)

</details>



## Purpose and Scope

This document covers the frontend authentication pages that handle user login, registration, registration-disabled/whitelist states, CLI password reset guidance, and `AuthContext` integration in the NOFX system. It details the React components, their integration with the `AuthContext` state management system, and the communication with backend authentication APIs.

For details on the backend user management and JWT logic, see [Authentication & User Management](#2.3) and [Security & Encryption](#7).

---

## Overview

The authentication system manages access to the NOFX trading environment. It is built using React components that interact with a centralized `AuthContext` [web/src/contexts/AuthContext.tsx:40-42]().

| Component | Route | Purpose | Key Features |
|-----------|-------|---------|--------------|
| `LoginPage` | `/login` | User authentication | Email/password login, beginner/pro mode selection, account reset instructions |
| `RegisterPage` | `/register` | Account registration | System config checks, beta code/whitelist validation, password validation checklist [web/src/components/auth/RegisterPage.tsx:14-48]() |
| `ResetPasswordPage` | `/reset-password` | Password recovery | Provides CLI instructions for secure password resets [web/src/router/AppRoutes.tsx:17-17]() |
| `LoginRequiredOverlay` | N/A | Feature gating | A terminal-style modal that prompts for login when accessing restricted features [web/src/components/auth/LoginRequiredOverlay.tsx:14-23]() |

**Sources:** [web/src/App.tsx:1-16](), [web/src/contexts/AuthContext.tsx:15-38](), [web/src/components/auth/RegisterPage.tsx:14-48]()

---

## Authentication Architecture

### Natural Language to Code Mapping

The following diagram maps high-level authentication concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AuthSession["User Session"]
        UserIdentity["User Identity"]
        Registration["Account Creation"]
        Recovery["Password Recovery"]
    end

    subgraph "Code Entity Space"
        AuthProvider["AuthProvider (Context)"]
        LocalStorage["localStorage (auth_token)"]
        APILogin["POST /api/login"]
        APIRegister["POST /api/register"]
        ResetCLI["nofx reset-password (CLI)"]
    end

    AuthSession --> AuthProvider
    AuthSession --> LocalStorage
    UserIdentity --> APILogin
    Registration --> APIRegister
    Recovery --> ResetCLI
```

**Sources:** [web/src/contexts/AuthContext.tsx:108-114](), [web/src/contexts/AuthContext.tsx:125-159](), [web/src/components/auth/RegisterPage.tsx:65-70]()

---

## Login, Registration & Whitelist States

### Login Process
The login components use the `login` function from `AuthContext` to authenticate against `/api/login` [web/src/contexts/AuthContext.tsx:125-133](). Upon success, the system stores the JWT in `localStorage` and redirects the user based on their selected `UserMode` (beginner or advanced) [web/src/contexts/AuthContext.tsx:104-123](), [web/src/components/auth/OnboardingModeSelector.tsx:22-37]().

### Registration Flow and Whitelist States
The `RegisterPage` queries system configurations on mount (`getSystemConfig`) to determine if registration is enabled and whether `beta_mode` is enforced [web/src/components/auth/RegisterPage.tsx:31-40](). 
* **Registration Disabled State**: If registration is disabled (`registrationEnabled === false`), the page renders the `RegistrationDisabled` fallback component [web/src/components/auth/RegisterPage.tsx:42-44]() [web/src/components/auth/RegistrationDisabled.tsx]().
* **Whitelist / Capacity Full State**: If registration returns a whitelist or capacity error, the view switches to the `WhitelistFullPage` component [web/src/components/auth/RegisterPage.tsx:46-48](), [web/src/components/auth/RegisterPage.tsx:72-88]().
* **Beta Code Validation**: When `beta_mode` is active, a `beta_code` is required alongside the email and password parameters [web/src/components/auth/RegisterPage.tsx:59-62]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant RegPage as "RegisterPage"
    participant AuthCtx as "AuthContext"
    participant API as "/api/register"

    User->>RegPage: "Submit email, password, betaCode"
    RegPage->>AuthCtx: "register(email, password, betaCode)"
    AuthCtx->>API: "POST /api/register"
    alt Whitelist Full / Capacity Error
        API-->>AuthCtx: "Error: not on whitelist"
        AuthCtx-->>RegPage: "Failure response"
        RegPage->>RegPage: "Transition to WhitelistFullPage"
    else Success
        API-->>AuthCtx: "Token & User Info"
        AuthCtx->>RegPage: "Handle post-auth success & navigate"
    end
```

**Sources:** [web/src/components/auth/RegisterPage.tsx:14-115](), [web/src/contexts/AuthContext.tsx:202-236](), [web/src/components/auth/OnboardingModeSelector.tsx:9-37]()

---

## Password Reset and Account Recovery

NOFX prioritizes security by moving sensitive account recovery actions to the Command Line Interface (CLI). 

### CLI-Based Recovery
The web UI does not allow direct password changes or account wipes via unauthenticated HTTP endpoints. Instead, system operators are instructed to utilize server-side CLI commands:
* **Password Reset**: Executed via server CLI (`nofx reset-password`) when administrative access to the host machine is available.
* **Account Reset**: Handled via backend kernel/store routines invoked from the CLI rather than web forms.

**Sources:** [web/src/router/AppRoutes.tsx:15-18]()

---

## AuthContext Integration

The `AuthProvider` manages the global authentication state, including the JWT token and user profile [web/src/contexts/AuthContext.tsx:42-48]().

### Token Persistence and 401 Handling
1. **Persistence**: Tokens and user metadata are persisted in `localStorage` as `auth_token` and `auth_user` [web/src/contexts/AuthContext.tsx:57-61]().
2. **Validation**: On initialization, the context fetches system configuration and validates stored credentials [web/src/contexts/AuthContext.tsx:49-65]().
3. **Automatic Logout**: The context listens for `unauthorized` events triggered by the `httpClient`. If a `401` status is received from the API, the local auth state is cleared automatically [web/src/contexts/AuthContext.tsx:81-95]().

**Sources:** [web/src/contexts/AuthContext.tsx:42-95](), [web/src/contexts/AuthContext.tsx:108-123]()

---

## UI Components, Onboarding & i18n

The authentication pages utilize the NOFX Neo-Gold design system and internationalization framework:
* **DeepVoidBackground**: A specialized backdrop used to maintain the terminal aesthetic during sensitive operations [web/src/components/auth/RegisterPage.tsx:118-121]().
* **Language Support**: Multi-language translation support (`en`, `zh`, `id`) integrated via `LanguageContext` and `translations.ts` [web/src/i18n/translations.ts:1-7](), [web/src/contexts/AuthContext.tsx:43]().
* **LoginRequiredOverlay**: A modal that gates access to features like the trading dashboard or strategy studio for guests [web/src/components/auth/LoginRequiredOverlay.tsx:14-23]().
* **OnboardingModeSelector**: Allows users during registration or login flows to choose between *Beginner Mode* (automated Base wallet setup) and *Advanced Mode* (manual configuration) [web/src/components/auth/OnboardingModeSelector.tsx:9-37]().

**Sources:** [web/src/i18n/translations.ts:1-7](), [web/src/components/auth/LoginRequiredOverlay.tsx:14-23](), [web/src/components/auth/OnboardingModeSelector.tsx:9-37](), [web/src/components/auth/RegisterPage.tsx:118-121]()

---

# Page: AI Traders Management

# AI Traders Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/strategy.go](api/strategy.go)
- [store/ai_model.go](store/ai_model.go)
- [store/strategy_schema_test.go](store/strategy_schema_test.go)
- [store/user.go](store/user.go)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/TraderConfigModal.tsx](web/src/components/trader/TraderConfigModal.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



## Purpose and Scope

The AI Traders Management system provides the user interface and orchestration layer for creating, configuring, starting, and monitoring AI trading bots (traders) within the NOFX platform. Managed via `[web/src/components/trader/AITradersPage.tsx:33-903]()`, the system bridges user configuration inputs with backend API services defined in `[web/src/lib/api/traders.ts:25-142]()` and persistence stores like `[store/ai_model.go:16-32]()`.

This page is a parent page providing a high-level architectural overview. For granular implementation details, refer to the following child pages:
- **Traders Grid & Overview**: See [Traders Grid & Overview](#5.4.1) for trader list displays, status indicators, and lifecycle actions.
- **Trader Configuration Modal**: See [Trader Configuration Modal](#5.4.2) for form validation, balance fetching, and creation flows (`[web/src/components/trader/TraderConfigModal.tsx:86-193]()`).
- **Exchange Configuration & Wallet Connect**: See [Exchange Configuration & Wallet Connect](#5.4.3) for API key encryption, credential management, and `HyperliquidWalletConnect` integration (`[web/src/components/trader/AutopilotLaunchPanel.tsx:32-120]()`).
- **AI Model Configuration**: See [AI Model Configuration](#5.4.4) for model constants, provider API keys, and Claw402 wallet options (`[store/ai_model.go:21-32]()`).
- **Strategy Studio UI**: See [Strategy Studio UI](#5.4.5) for style presets, indicator editors, and prompt customization (`[api/strategy.go:50-147]()`).

---

## Architecture Overview

The AI Traders Management subsystem coordinates React state containers, polling hooks, and backend REST endpoints to maintain synchronization between exchange execution states and AI model parameters.

```mermaid
graph TB
    subgraph "Frontend Components"
        AITradersPage["AITradersPage"]
        TraderConfigModal["TraderConfigModal"]
        ModelConfigModal["ModelConfigModal"]
        ExchangeConfigModal["ExchangeConfigModal"]
    end

    subgraph "Client Services"
        HttpClient["httpClient.ts"]
        TradersApi["traders.ts"]
    end

    subgraph "Backend Services"
        GinServer["Gin API Server"]
        TraderManager["TraderManager Core"]
        StoreLayer["GORM Store Layer"]
    end

    AITradersPage --> TraderConfigModal
    AITradersPage --> ModelConfigModal
    AITradersPage --> ExchangeConfigModal
    TraderConfigModal --> TradersApi
    TradersApi --> HttpClient
    HttpClient --> GinServer
    GinServer --> TraderManager
    TraderManager --> StoreLayer
```
*Sources: [web/src/components/trader/AITradersPage.tsx:33-50](), [web/src/lib/api/traders.ts:25-142](), [web/src/lib/httpClient.ts:54-66]()*

---

## Core Subsystems & Child Page Links

### 1. Traders Grid & Overview
The primary dashboard interface (`AITradersPage`) fetches live trader states using SWR polling cycles every 5 seconds (`[web/src/components/trader/AITradersPage.tsx:128-134]()`). It displays active run times, PnL metrics, and execution statuses.
* For details, see [Traders Grid & Overview](#5.4.1).

### 2. Trader Configuration Modal
The `TraderConfigModal` component manages trader parameters such as bot names, risk parameters, cross-margin settings, and strategy bindings (`[web/src/components/trader/TraderConfigModal.tsx:86-193]()`). Long-running lifecycle operations like trader creation or start commands utilize extended timeouts (`[web/src/lib/api/traders.ts:13-130]`).
* For details, see [Trader Configuration Modal](#5.4.2).

### 3. Exchange Configuration & Wallet Connect
Exchanges are integrated via specialized connectors. Hyperliquid leverages wallet addresses and agent approvals managed through `HyperliquidWalletConnect` and preflight checks (`[web/src/components/trader/AutopilotLaunchPanel.tsx:32-120]()`). Credentials are securely stored using encrypted string wrappers (`[store/ai_model.go:21-32]()`).
* For details, see [Exchange Configuration & Wallet Connect](#5.4.3).

### 4. AI Model Configuration
Users can configure multiple AI providers (DeepSeek, OpenAI, Claude, or custom endpoints) alongside Claw402 metered wallet options (`[store/ai_model.go:182-198]()`). The backend model store validates usable API keys from both database records and environment variables (`[store/ai_model.go:182-198]()`).
* For details, see [AI Model Configuration](#5.4.4).

### 5. Strategy Studio UI
Strategies govern coin selection, indicators, and prompt generation rules (`[api/strategy.go:21-36]()`). Configurations are normalized and clamped before being parsed by the AI decision engine (`[store/strategy_schema_test.go:80-125]()`).
* For details, see [Strategy Studio UI](#5.4.5).

---

## Lifecycle & API Integration

Trader lifecycle actions (create, update, start, stop, delete) are orchestrated through `traders.ts`. Because stopping or starting live threads waiting for exchange sockets can take extended periods, lifecycle requests enforce a 120-second timeout configuration:

```typescript
const TRADER_LIFECYCLE_TIMEOUT_MS = 120_000
```
*Sources: [web/src/lib/api/traders.ts:9-13]()*, [web/src/lib/api/traders.ts:41-77]()*

Errors are intercepted globally by `HttpClient` to surface business logic or network failures via toast alerts while triggering automatic 401 session expiration handling (`[web/src/lib/httpClient.ts:114-175]()`).

*Sources: [web/src/lib/httpClient.ts:114-175](), [web/src/lib/api/traders.ts:41-77]()*

---

# Page: Traders Grid & Overview

# Traders Grid & Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [store/equity.go](store/equity.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



## Purpose and Scope

This document covers the `AITradersPage` React component (`web/src/components/trader/AITradersPage.tsx`), which serves as the central management interface for viewing, configuring, and orchestrating AI trading agents in NOFX. Users configure AI models, exchange API keys, and manage trader instance lifecycles from this dashboard view.

Sources: [web/src/components/trader/AITradersPage.tsx:1-33]()

---

## Component Architecture

The `AITradersPage` component orchestrates several child subcomponents, including background wrappers, onboarding panels, configuration status grids, and trader listings. 

### Component Hierarchy Diagram

```mermaid
graph TB
    subgraph "React Components"
        AITradersPage["AITradersPage"]
        DeepVoidBackground["DeepVoidBackground"]
        AutopilotLaunchPanel["AutopilotLaunchPanel"]
        ConfigStatusGrid["ConfigStatusGrid"]
        TradersList["TradersList"]
        TraderConfigModal["TraderConfigModal"]
        ExchangeConfigModal["ExchangeConfigModal"]
        ModelConfigModal["ModelConfigModal"]
        TelegramConfigModal["TelegramConfigModal"]
    end

    AITradersPage --> DeepVoidBackground
    DeepVoidBackground --> AutopilotLaunchPanel
    DeepVoidBackground --> ConfigStatusGrid
    DeepVoidBackground --> TradersList
    
    AITradersPage --> TraderConfigModal
    AITradersPage --> ExchangeConfigModal
    AITradersPage --> ModelConfigModal
    AITradersPage --> TelegramConfigModal
```

Sources: [web/src/components/trader/AITradersPage.tsx:17-24](), [web/src/components/trader/AITradersPage.tsx:755-805]()

### Natural Language Space to Code Entity Space

The following diagram maps user-facing management actions to their concrete underlying TypeScript and Go code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserStart["Start/Stop Trader"]
        UserCreate["Create Trader Instance"]
        UserConfig["Check Model/Exchange Health"]
        UserList["View Trader Dashboard"]
    end

    subgraph "Code Entity Space"
        ApiStart["traderApi.startTrader / stopTrader<br/>web/src/lib/api/traders.ts"]
        ApiCreate["traderApi.createTrader<br/>web/src/lib/api/traders.ts"]
        ConfigGrid["ConfigStatusGrid<br/>web/src/components/trader/ConfigStatusGrid.tsx"]
        UseTraders["useSWR('traders', api.getTraders)<br/>web/src/components/trader/AITradersPage.tsx"]
    end

    UserStart --> ApiStart
    UserCreate --> ApiCreate
    UserConfig --> ConfigGrid
    UserList --> UseTraders
```

Sources: [web/src/components/trader/AITradersPage.tsx:128-134](), [web/src/components/trader/ConfigStatusGrid.tsx:41-55](), [web/src/lib/api/traders.ts:25-83]()

---

## Data Flow & State Management

The page manages data fetching using `useSWR` hooks with automated polling intervals alongside local React state variables for modal visibility and form editing.

### SWR Data Fetching Flow

```mermaid
graph LR
    Component["AITradersPage"]
    SWR["useSWR('traders')"]
    API["traderApi.getTraders()"]
    Backend["Gin /api/my-traders"]
    
    Component -->|"Mounts"| SWR
    SWR -->|"Initial fetch"| API
    API -->|"GET request"| Backend
    Backend -->|"TraderInfo[]"| API
    API -->|"data"| SWR
    SWR -->|"traders state"| Component
    
    SWR -.->|"refreshInterval: 5000ms"| API
```

Sources: [web/src/components/trader/AITradersPage.tsx:128-135](), [web/src/lib/api/traders.ts:26-33]()

### State Management Matrix

| State Variable | Type | Purpose | Refresh Strategy |
|---------------|------|---------|-----------------|
| `traders` | `TraderInfo[]` | User's active/inactive trader instances | SWR auto-refresh every 5s |
| `allModels` | `AIModel[]` | Configured AI model credentials | Manual via `loadConfigs()` |
| `allExchanges` | `Exchange[]` | Configured exchange API endpoints | Manual via `loadConfigs()` |
| `exchangeAccountStates` | `Record<string, ExchangeAccountState>` | Real-time balance and API health statuses | Manual via `loadConfigs()` |
| `visibleExchangeAddresses` | `Set<string>` | Wallet address redaction toggle per exchange | User interaction |
| `editingTrader` | `any` | Data payload for active configuration modal | Set on modal open |

Sources: [web/src/components/trader/AITradersPage.tsx:38-64]()

---

## UI Sections Breakdown

### Autopilot Launch Panel
The `AutopilotLaunchPanel` provides a streamlined initialization wizard allowing users to deploy autonomous trading instances using pre-configured AI models (such as Claw402) and perpetual exchanges.

Sources: [web/src/components/trader/AITradersPage.tsx:24](), [web/src/components/trader/AutopilotLaunchPanel.tsx:79-110]()

### AI Models & Exchanges Grid
The `ConfigStatusGrid` displays active model and exchange connections. It aggregates usage counts indicating how many running traders rely on each provider configuration.

| Element | Logic / Data Source | File Reference |
|---------|-------------------|----------------|
| **Model Usage** | `getModelUsageInfo(modelId)` | [web/src/components/trader/AITradersPage.tsx:176-181]() |
| **Exchange Usage** | `getExchangeUsageInfo(exchangeId)` | [web/src/components/trader/AITradersPage.tsx:183-189]() |
| **Exchange Status** | `getExchangeStateMeta(state)` | [web/src/components/trader/ConfigStatusGrid.tsx:56-96]() |

Sources: [web/src/components/trader/ConfigStatusGrid.tsx:41-55]()

### Exchange Account States & Status Mapping
The backend probes exchange balance and credential validity via `api.getExchangeAccountState()`. The UI maps these states to color-coded badges:
- `ok`: Displays `display_balance` (e.g., green `$1,234.56`).
- `invalid_credentials`: Rose-colored `INVALID KEYS` badge.
- `missing_credentials`: Gold `INCOMPLETE` badge.
- `permission_denied`: Gold `NO PERMISSION` badge.

Sources: [web/src/components/trader/AITradersPage.tsx:80-84](), [web/src/components/trader/ConfigStatusGrid.tsx:64-95]()

---

## Configuration Data Filtering

The component separates raw model and exchange records into "configured" (displayed in dashboard cards) and "enabled" (selectable for trader creation).

### Filtering Logic

```mermaid
graph TB
    AllModels["allModels (API Response)"]
    ConfiguredFilter["configuredModels Filter"]
    EnabledFilter["enabledModels Filter"]
    
    AllModels --> ConfiguredFilter
    AllModels --> EnabledFilter
    
    ConfiguredFilter --> OutConfig["Display in UI Grid"]
    EnabledFilter --> OutEnabled["Available for Trader Creation"]
    
    ConfiguredFilter -.->|"Criteria"| Check1["enabled OR customApiUrl present"]
    EnabledFilter -.->|"Criteria"| Check2["enabled === true"]
```

Sources: [web/src/components/trader/AITradersPage.tsx:142-174]()

---

## Trader Lifecycle & API Operations

Lifecycle actions (create, start, stop, delete) are routed through `traderApi` (`web/src/lib/api/traders.ts`). Because starting a trader or validating credentials on upstream exchanges can take up to 35 seconds, API calls enforce an extended timeout ceiling of 120 seconds (`TRADER_LIFECYCLE_TIMEOUT_MS`).

| Action | API Function | Description |
|--------|-----------------|-------------|
| **Create Trader** | `traderApi.createTrader` | Submits configuration to `/api/traders` with extended timeout. |
| **Start Trader** | `traderApi.startTrader` | Triggers background run loop execution. |
| **Stop Trader** | `traderApi.stopTrader` | Halts execution gracefully after the current decision cycle. |
| **Delete Trader** | `traderApi.deleteTrader` | Removes trader persistence records. |

Sources: [web/src/lib/api/traders.ts:9-142]()

---

# Page: Trader Configuration Modal

# Trader Configuration Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader.go](api/handler_trader.go)
- [api/strategy.go](api/strategy.go)
- [store/ai_model.go](store/ai_model.go)
- [store/strategy_schema_test.go](store/strategy_schema_test.go)
- [store/user.go](store/user.go)
- [web/src/components/trader/TraderConfigModal.tsx](web/src/components/trader/TraderConfigModal.tsx)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)

</details>



The Trader Configuration Modal is a React component that provides a comprehensive form interface for creating new AI traders and editing existing trader configurations. This modal serves as the primary user interface for configuring trader parameters including AI model selection, exchange account selection, strategy assignment, and trading parameters.

**Scope**: This document covers the modal's architecture, form structure, data flow, and integration with the trader management system. For the parent trader management interface, see [5.4.1 Traders Grid & Overview](). For the underlying exchange and AI model configuration systems, see [5.4.3 Exchange Configuration]() and [5.4.4 AI Model Configuration](). For strategy management, see [5.4.5 Strategy Configuration]().

---

## Component Architecture

The `TraderConfigModal` component is implemented as a controlled modal dialog that manages its own form state and communicates with the parent component through callback props. It operates in two modes: **create mode** for new traders and **edit mode** for modifying existing configurations.

### Component Props Interface

| Prop | Type | Purpose |
|------|------|---------|
| `isOpen` | `boolean` | Controls modal visibility |
| `onClose` | `() => void` | Callback to close the modal |
| `traderData` | `TraderConfigData \| null` | Pre-populated data for edit mode |
| `isEditMode` | `boolean` | Determines create vs. edit behavior |
| `availableModels` | `AIModel[]` | List of configured AI models |
| `availableExchanges` | `Exchange[]` | List of configured exchange accounts |
| `onSave` | `(data: CreateTraderRequest) => Promise<void>` | Callback to persist changes |

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:76-84](), [web/src/types/trader.ts:1-13]() (implied by imports in [web/src/components/trader/TraderConfigModal.tsx:2-8]())

### Component Hierarchy and Data Flow

```mermaid
graph TB
    AITradersPage["AITradersPage"]
    TraderConfigModal["TraderConfigModal"]
    FormState["formData: FormState"]
    StrategiesState["strategies: Strategy[]"]
    LoadingState["isSaving: boolean"]
    
    StrategyAPI["httpClient.get<br/>('/api/strategies')"]
    SaveCallback["onSave(saveData)"]
    
    AITradersPage -->|"Props: isOpen, onClose,<br/>traderData?, isEditMode, onSave"| TraderConfigModal
    
    TraderConfigModal -->|"useEffect on isOpen"| StrategyAPI
    StrategyAPI -->|"{ strategies: Strategy[] }"| StrategiesState
    
    TraderConfigModal -->|"User input events"| FormState
    
    FormState -->|"handleSave() transforms<br/>FormState → CreateTraderRequest"| SaveCallback
    
    LoadingState -.->|"Controls button state"| TraderConfigModal
```

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:96-105](), [web/src/components/trader/TraderConfigModal.tsx:109-141](), [web/src/components/trader/TraderConfigModal.tsx:172-193]()

---

## Form Structure and Sections

### Section 1: Basic Configuration

Captures fundamental trader identification and resource allocation:
- **Trader Name**: Text input mapped to `formData.trader_name`.
- **AI Model**: Selection from `availableModels`.
- **Exchange**: Selection from `availableExchanges`.

The exchange selection logic is enhanced by a conditional registration link configuration (`EXCHANGE_REGISTRATION_LINKS`) that provides referral URLs for major exchanges like Binance, OKX, and Hyperliquid.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:41-63](), [web/src/components/trader/TraderConfigModal.tsx:96-104]()

### Section 2: Strategy Selection

Users select from strategies fetched from the backend.
- **Auto-selection**: On initial load, the modal automatically selects the user's active strategy (`is_active`) or the first available strategy.
- **Strategy Preview**: When a strategy is selected, the modal identifies strategy metadata, such as `ai_config` or specific `risk_control` parameters, to inform the user.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:28-38](), [web/src/components/trader/TraderConfigModal.tsx:119-132]()

### Section 3: Trading Parameters

Configures runtime behavior and display settings:

| Parameter | Field Name | Description |
|-----------|-----------|-------------|
| **Margin Mode** | `is_cross_margin` | Toggle between Cross and Isolated margin. |
| **Scan Interval** | `scan_interval_minutes` | AI decision cycle frequency (Default 15 minutes). |
| **Competition** | `show_in_competition` | Controls visibility on the public leaderboard. |

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:65-74](), [web/src/components/trader/TraderConfigModal.tsx:103-104]()

---

## Data Flow and State Management

### Form State Type Definition

The modal maintains an internal `FormState` to track user input before submission:

```typescript
interface FormState {
  trader_id?: string
  trader_name: string
  ai_model: string
  exchange_id: string
  strategy_id: string
  is_cross_margin: boolean
  show_in_competition: boolean
  scan_interval_minutes: number
}
```

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:65-74]()

### Strategy Retrieval

Strategies are fetched from the `/api/strategies` endpoint. The backend handles default strategy creation for new users based on their language preference.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:112-114](), [api/strategy.go:102-147]()

---

## Backend Integration & Persistence

### Strategy Configuration Validation

Before a trader is created or a strategy is assigned, the backend validates the `StrategyConfig`. For instance, it checks if a `NofxOSAPIKey` is required for advanced indicators.

**Sources**: [api/strategy.go:22-36]()

### Competition and Equity Tracking

Traders configured with `show_in_competition: true` have their equity snapshots exposed via public endpoints. The system tracks `TotalEquity`, `AvailableBalance`, and `TotalPnL` over time to generate return curves.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CompFlag[""Show in Competition" Toggle"]
        PerfCurve["Performance Curve"]
    end
    
    subgraph "Code Entity Space"
        TraderField["store.Trader.ShowInCompetition"]
        EquityTable["store.EquitySnapshot (trader_equity_snapshots)"]
        API["handleEquityHistory (api/handler_competition.go)"]
    end
    
    CompFlag --> TraderField
    TraderField --> API
    API --> EquityTable
    EquityTable --> PerfCurve
```

**Sources**: [api/handler_competition.go:127-143](), [store/equity.go:16-27](), [api/handler_competition.go:158-166]()

---

## Visual Design Patterns

The modal uses the NOFX design system:
- **Select Components**: Custom `NofxSelect` for consistent styling across model, exchange, and strategy selection.
- **Short Names**: Utility function `getShortName` is used to clean up display names (e.g., removing prefixes from model IDs).
- **Referral Integration**: Links include a `hasReferral` badge to encourage users to use supported exchange accounts for better integration.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:20-20](), [web/src/components/trader/TraderConfigModal.tsx:23-26](), [web/src/components/trader/TraderConfigModal.tsx:41-63]()

---

# Page: Exchange Configuration & Wallet Connect

# Exchange Configuration & Wallet Connect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/exchange_account_state.go](api/exchange_account_state.go)
- [api/handler_exchange.go](api/handler_exchange.go)
- [api/handler_hyperliquid_wallet.go](api/handler_hyperliquid_wallet.go)
- [api/handler_hyperliquid_wallet_test.go](api/handler_hyperliquid_wallet_test.go)
- [cmd/e2e_builder_fee/main.go](cmd/e2e_builder_fee/main.go)
- [store/exchange.go](store/exchange.go)
- [trader/auto_trader_orders.go](trader/auto_trader_orders.go)
- [trader/auto_trader_signal_policy.go](trader/auto_trader_signal_policy.go)
- [trader/auto_trader_signal_policy_test.go](trader/auto_trader_signal_policy_test.go)
- [trader/gate/trader_account.go](trader/gate/trader_account.go)
- [trader/hyperliquid/trader_orders.go](trader/hyperliquid/trader_orders.go)
- [web/src/components/common/HyperliquidFundsPanel.tsx](web/src/components/common/HyperliquidFundsPanel.tsx)
- [web/src/components/common/HyperliquidWalletConnect.test.tsx](web/src/components/common/HyperliquidWalletConnect.test.tsx)
- [web/src/components/common/HyperliquidWalletConnect.tsx](web/src/components/common/HyperliquidWalletConnect.tsx)
- [web/src/components/trader/ExchangeConfigModal.tsx](web/src/components/trader/ExchangeConfigModal.tsx)
- [web/src/lib/api/wallet.ts](web/src/lib/api/wallet.ts)
- [web/src/lib/hyperliquidWallet.test.ts](web/src/lib/hyperliquidWallet.test.ts)
- [web/src/lib/hyperliquidWallet.ts](web/src/lib/hyperliquidWallet.ts)

</details>



## Purpose and Scope

This page documents the exchange configuration architecture, focusing on the `ExchangeConfigModal` component [web/src/components/trader/ExchangeConfigModal.tsx:39-63](), browser-side encryption mechanisms for sensitive credentials, and the specialized Web3 integration layers for decentralized exchanges—specifically `HyperliquidWalletConnect` [web/src/components/common/HyperliquidWalletConnect.tsx:119-188]() and `HyperliquidFundsPanel` [web/src/components/common/HyperliquidFundsPanel.tsx:165-176](). 

---

## Exchange Configuration & Multi-Account Management

The system supports multiple accounts per exchange type across both centralized exchanges (CEX) and decentralized exchanges (DEX). The `ExchangeConfigModal` component manages creation, editing, and credential validation.

### Key Components & Data Model
- **`ExchangeConfigModal`**: Multi-step wizard guiding users through exchange template selection, credential entry, and environment checks [web/src/components/trader/ExchangeConfigModal.tsx:149-187]().
- **`store.Exchange`**: Database entity storing exchange configurations, mapping sensitive fields to encrypted strings and storing venue-specific options like `HyperliquidWalletAddr`, `HyperliquidUnifiedAcct`, and `HyperliquidBuilderApproved` [store/exchange.go:20-44]().

```mermaid
graph TD
    subgraph "Code Entity Space: Exchange Config & Persistence"
        EC["ExchangeConfigModal.tsx"]
        API["api.CreateExchangeRequest"]
        ES["store.Exchange"]
        DB["PostgreSQL/SQLite DB"]
    end

    EC -->|Submits JSON payload| API
    API -->|Maps fields & encrypts keys| ES
    ES -->|Persists row| DB
```

Sources: [web/src/components/trader/ExchangeConfigModal.tsx:39-63](), [store/exchange.go:20-44](), [api/handler_exchange.go:116-135]()

---

## Browser-Side API Key Encryption

To prevent plaintext secrets from traversing the transport layer unencrypted when `TRANSPORT_ENCRYPTION` is enabled, sensitive strings (API keys, secret keys, passphrases, and private keys) undergo hybrid encryption in the browser before reaching the Go API server.

### Encryption Pipeline
1. **Public Key Retrieval**: The client fetches the server's RSA public key (`GET /api/crypto/public-key`) [api/crypto_handler.go:47-52]().
2. **AES-GCM Payload Encryption**: A random 256-bit AES key encrypts the sensitive credential payload.
3. **RSA-OAEP Key Wrapping**: The AES key is wrapped using the server's RSA public key.
4. **Database Storage**: The backend stores sensitive fields as `crypto.EncryptedString` types [store/exchange.go:28-30](), which automatically handle decryption upon retrieval within authenticated server contexts.

Sources: [store/exchange.go:28-30](), [api/crypto_handler.go:37-64]()

---

## Hyperliquid Wallet Connect & Agent Approval Model

Hyperliquid integration departs from traditional API keys by using an **Agent Wallet** model. The main user wallet signs an EIP-712 typed-data approval authorizing a derived trade-only agent key (`NOFX Agent`) to execute trades on behalf of the main account without possessing withdrawal privileges.

### Core Architecture
- **`HyperliquidWalletConnect`**: React component coordinating injected EIP-6963 wallet discovery, agent key generation, and multi-step wallet signatures [web/src/components/common/HyperliquidWalletConnect.tsx:1-188]().
- **`api.handleHyperliquidAccount` & `submitHyperliquidApproval`**: Backend endpoints handling clearinghouse state queries and forwarding signed actions to the Hyperliquid exchange API [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:47-88]().

```mermaid
graph TD
    subgraph "Natural Language to Code Space: Hyperliquid Authorization"
        HWC["HyperliquidWalletConnect.tsx"]
        WAPI["wallet.ts: walletApi"]
        HND["api.handleHyperliquidConnectConfig"]
        SUB["api.submitHyperliquidApproval"]
    end

    HWC -->|Requests Config| WAPI
    WAPI -->|GET /api/hyperliquid/connect-config| HND
    HWC -->|Signs Typed Data v4| WAPI
    WAPI -->|POST /api/hyperliquid/submit-exchange| SUB
```

### Validity & Builder Fee Caps
- **Agent Expiry**: Agent validity is capped by Hyperliquid at 180 days and encoded into the agent name slot via a ` valid_until <ms>` suffix [web/src/components/common/HyperliquidWalletConnect.tsx:58-67]().
- **Builder Fee**: The user signs a builder fee approval for `HYPERLIQUID_BUILDER_ADDRESS` (`0x891dc6f05ad47a3c1a05da55e7a7517971faaf0d`) with a maximum fee cap of `0.05%` (`defaultHyperliquidBuilderMaxFee`), matching server-side order placement rules [web/src/components/common/HyperliquidWalletConnect.tsx:68-72](), [api/handler_hyperliquid_wallet.go:17-22](), [trader/hyperliquid/trader_orders.go:26-32]().

Sources: [web/src/components/common/HyperliquidWalletConnect.tsx:1-188](), [api/handler_hyperliquid_wallet.go:17-82](), [web/src/lib/api/wallet.ts:47-88](), [trader/hyperliquid/trader_orders.go:26-46]()

---

## Hyperliquid Funds & Bridge Panel

The `HyperliquidFundsPanel` component manages deposits, withdrawals, and internal account transfers [web/src/components/common/HyperliquidFundsPanel.tsx:1-176]().

### Features & Implementation
- **Arbitrum One Bridge**: Deposits rely on native USDC on Arbitrum One (`0xaf88d065e77c8cC2239327C5EDb3A432268e5831`) sent to the validator bridge contract (`0x2Df1c51E09aECF9cacB7bc98cB1742757f163dF7`) [web/src/components/common/HyperliquidFundsPanel.tsx:17-24]().
- **Unified Account Mode**: By default, Hyperliquid operates in unified account mode where a single USDC balance collateralizes spot, validator perps, and HIP-3 perps without requiring explicit class transfers [web/src/components/common/HyperliquidFundsPanel.tsx:68-70]().
- **Clearinghouse Monitoring**: Queries live margin summaries, account values, withdrawable balances, and open positions through `api.getHyperliquidAccount()` [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:58-65]().

Sources: [web/src/components/common/HyperliquidFundsPanel.tsx:1-176](), [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:58-65]()

---

# Page: AI Model Configuration

# AI Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [provider/nofxos/ai500.go](provider/nofxos/ai500.go)
- [provider/nofxos/netflow.go](provider/nofxos/netflow.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [trader/kucoin/trader.go](trader/kucoin/trader.go)
- [web/public/icons/claude.svg](web/public/icons/claude.svg)
- [web/public/icons/minimax.svg](web/public/icons/minimax.svg)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



This document describes the AI model configuration system in the NOFX platform, covering the frontend user interface for provider management, model constants, icon mappings, provider API keys, custom endpoints, and the Claw402 metered wallet option.

## Overview

The AI Model Configuration system enables users to manage multiple AI providers (DeepSeek, OpenAI, Anthropic, Z.ai, etc.) and model-specific execution parameters. It supports two primary configuration paths:
1. **Standard API Providers**: Users configure their own API keys for providers like DeepSeek or custom OpenAI-compatible base URLs `[mcp/client.go:16-19]`, `[mcp/client.go:159-174]()`.
2. **Claw402 Protocol**: A pay-per-call metered AI integration using an EVM wallet (USDC on Base network) that signs requests via the `x402` payment protocol `[mcp/payment/claw402.go:82-90]`, `[mcp/payment/x402.go:184-204]()`.

Sources: `mcp/client.go:16-19]`, `mcp/payment/claw402.go:82-90]`, `mcp/payment/x402.go:184-204]()`

## System Architecture & Data Flow

The configuration subsystem bridges the React frontend interface with Go backend API handlers, safe credential filtering, and database persistence layers.

### Diagram: Frontend to Backend Data Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_Modal["ModelConfigModal UI"]
        UserAction["User Configures API Key or Wallet"]
    end

    subgraph "CodeEntitySpace"
        MCM["web/src/components/trader/ModelConfigModal.tsx"]
        API_H["api/handler_ai_model.go handleUpdateModelConfigs"]
        REQ_STRUCT["api/handler_ai_model.go ModelConfigUpdate"]
        DB_STORE["store/AIModelStore"]
        DB_TABLE[("Database Table: ai_model_configs")]
    end

    UserAction --> UI_Modal
    UI_Modal --> MCM
    MCM -- "PUT /api/models" --> API_H
    API_H --> REQ_STRUCT
    REQ_STRUCT -- "Parsed Payload" --> DB_STORE
    DB_STORE -- "Encrypted Persistence" --> DB_TABLE
```

Sources: `web/src/components/trader/ModelConfigModal.tsx:33-100]`, `api/handler_ai_model.go:45-54]`, `api/handler_ai_model.go:121-125]`

## Model Constants, Icons & Catalog

Frontend components reference provider catalogues and brand assets defined in constants and icon modules. The `CLAW402_MODELS` array defines available pay-as-you-go models along with their input/output token pricing per 1 million tokens `[web/src/components/trader/model-constants.ts:46-130]()`.

### Supported Claw402 Catalog
| Model ID | Friendly Name | Provider | Pricing (In/Out per 1M tokens) |
| :--- | :--- | :--- | :--- |
| `gpt-6` | GPT-6 Astra | OpenAI | $12.50 / $50.00 `[web/src/components/trader/model-constants.ts:47-56]()` |
| `gpt-5.6` | GPT-5.6 Sol | OpenAI | $5.00 / $30.00 `[web/src/components/trader/model-constants.ts:57-65]()` |
| `claude-fable` | Claude Fable 5 | Anthropic | $10.00 / $50.00 `[web/src/components/trader/model-constants.ts:85-92]()` |
| `deepseek-v4-flash`| DeepSeek-V4 Flash| DeepSeek | $0.14 / $0.28 `[web/src/components/trader/model-constants.ts:103-110]()` |
| `glm-5` | GLM-5 | Z.ai | $0.60 / $2.00 `[web/src/components/trader/model-constants.ts:121-129]()` |

Brand icon assets and fallback colors are resolved dynamically via `getModelIcon` and `getModelColor` utilities `[web/src/components/common/ModelIcons.tsx:21-75]()`.

Sources: `web/src/components/trader/model-constants.ts:46-130]`, `web/src/components/common/ModelIcons.tsx:21-75]`

## Backend API & Storage Implementation

Model configurations are managed via HTTP endpoints in `api/handler_ai_model.go`. 

- `handleGetModelConfigs`: Lists configured models for a user `[api/handler_ai_model.go:57-65]`, mapping raw entries into `SafeModelConfig` structs which redact plaintext API keys and expose `has_api_key` flags along with Claw402 USDC wallet balances `[api/handler_ai_model.go:29-39]`, `[api/handler_ai_model.go:85-107]()`.
- `handleUpdateModelConfigs`: Handles multi-model updates `[api/handler_ai_model.go:121-125]`. If transport encryption is enabled via system flags (`config.Get().TransportEncryption`), payloads must arrive as wrapped AES payloads requiring server-side decryption `[api/handler_ai_model.go:135-179]()`.

Sources: `api/handler_ai_model.go:29-107]`, `api/handler_ai_model.go:121-179]`

## Claw402 Wallet Option & x402 Protocol

For users opting into the Claw402 protocol, AI inference calls are paid per-request using USDC on the Base network. 

### Diagram: Claw402 Payment & Cost Accounting Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ReqAI["Trader Requests AI Decision"]
        PayUSDC["USDC Metered Payment Execution"]
    end

    subgraph "CodeEntitySpace"
        AT_LOOP["trader/auto_trader_loop.go runCycle"]
        CLAW_CLI["mcp/payment/claw402.go Claw402Client.Call"]
        X402_SIGN["mcp/payment/x402.go SignBasePaymentHeader"]
        AI_STORE["store/ai_charge.go AIChargeStore.RecordWithCost"]
    end

    ReqAI --> AT_LOOP
    AT_LOOP -- "Calls AI Client" --> CLAW_CLI
    CLAW_CLI -- "EIP-712 Signature" --> X402_SIGN
    CLAW_CLI -- "Settled Cost USD" --> AI_STORE
```

Sources: `trader/auto_trader_loop.go:111-158]`, `mcp/payment/claw402.go:184-196]`, `mcp/payment/x402.go:184-204]`, `store/ai_charge.go:117-125]`

The `Claw402Client` validates wallet balances via `preflightBalance()` and signs EIP-712 authorization headers using `SignBasePaymentHeader` `[mcp/payment/claw402.go:184-189]`, `[mcp/payment/x402.go:184-204]()`. Actual incurred costs are recorded via `AIChargeStore` using either gateway-reported settled amounts (`X-Claw402-Settled-Usd`) or programmatic token cost estimations (`ComputeUsageCost`) `[store/ai_charge.go:76-93]`, `[store/ai_charge.go:117-125]()`.

Sources: `mcp/payment/claw402.go:184-196]`, `mcp/payment/x402.go:184-204]`, `store/ai_charge.go:76-93]`, `store/ai_charge.go:117-125]`

## Frontend Configuration UI (`ModelConfigModal`)

The `ModelConfigModal` component governs interactive creation and editing of AI models `[web/src/components/trader/ModelConfigModal.tsx:33-42]()`.

- **Step 0 (Model Selection)**: Presents available models categorized by provider `[web/src/components/trader/ModelConfigModal.tsx:183-191]()`.
- **Step 1 (Credential & Endpoint Configuration)**: Provides custom form inputs for standard API keys, base URLs, and custom model naming or specific Claw402 EVM private key inputs with live balance tracking `[web/src/components/trader/ModelConfigModal.tsx:193-205]()`.
- **Submission**: Validates and dispatches configuration payloads through `onSave` callbacks back up to the parent view `[web/src/components/trader/ModelConfigModal.tsx:88-100]()`.

Sources: `web/src/components/trader/ModelConfigModal.tsx:33-100]`, `web/src/components/trader/ModelConfigModal.tsx:183-205]`

---

# Page: Strategy Studio UI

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

# Page: Terminal Dashboard

# Terminal Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_order.go](api/handler_order.go)
- [api/handler_stats_full.go](api/handler_stats_full.go)
- [store/position_history.go](store/position_history.go)
- [store/position_query.go](store/position_query.go)
- [store/position_test.go](store/position_test.go)
- [web/src/components/terminal/KlineChart.tsx](web/src/components/terminal/KlineChart.tsx)
- [web/src/components/terminal/LiquidationMap.tsx](web/src/components/terminal/LiquidationMap.tsx)
- [web/src/components/terminal/OrchestrationTopology.tsx](web/src/components/terminal/OrchestrationTopology.tsx)
- [web/src/components/terminal/OrderBook.tsx](web/src/components/terminal/OrderBook.tsx)
- [web/src/components/terminal/RiskRadar.tsx](web/src/components/terminal/RiskRadar.tsx)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/demo/demoUniverse.ts](web/src/lib/demo/demoUniverse.ts)
- [web/src/lib/demo/useDemoEngine.ts](web/src/lib/demo/useDemoEngine.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



## Purpose and Scope

The `TerminalDashboard` component (`web/src/components/terminal/TerminalDashboard.tsx`) is the high-density real-time monitoring and telemetry command center for NOFX AI traders. It aggregates live metrics, order books, orchestration topology, liquidation maps, risk radar profiles, execution logs, and kline charts into a unified Neo-gold Bloomberg-style terminal interface.

For trader configuration see [AI Traders Management](#5.4); for performance comparison across multiple traders see [Competition & Leaderboard](#5.6).

Sources: `[web/src/components/terminal/TerminalDashboard.tsx:107-116]()`

---

## Terminal Architecture & Cockpit Sub-Panels

The dashboard is structured into a multi-row layout containing specialized telemetry and execution widgets. 

```mermaid
graph TB
    TerminalDashboard["TerminalDashboard"] --> OrchestrationTopology["OrchestrationTopology"]
    TerminalDashboard --> OrderBook["OrderBook"]
    TerminalDashboard --> LiquidationMap["LiquidationMap"]
    TerminalDashboard --> KlineChart["KlineChart"]
    TerminalDashboard --> ExecutionLog["ExecutionLog"]
    TerminalDashboard --> SignalMatrix["SignalMatrix"]
    TerminalDashboard --> RiskRadar["RiskRadar"]
    TerminalDashboard --> EdgeProfile["EdgeProfile"]
    TerminalDashboard --> useDemoEngine["useDemoEngine"]
```
*Diagram 1: Component Topology linking natural language subsystem concepts to React module files.*

Sources: `[web/src/components/terminal/TerminalDashboard.tsx:14-22]()`

### Sub-Panel Responsibilities
- **Orchestration Topology (`OrchestrationTopology.tsx`)**: Visualizes the AI decision flow from market data feeds, multi-factor analysis, down to exchange routing.
- **Order Book (`OrderBook.tsx`)**: Real-time depth and bid/ask spread for the active symbol.
- **Liquidation Map (`LiquidationMap.tsx`)**: Visualizes cumulative leverage clusters and liquidation liquidities across XYZ synthetic vs. Hyperliquid main perps.
- **Kline Chart (`KlineChart.tsx`)**: Candlestick price action with overlaid trade markers.
- **Execution Log (`ExecutionLog.tsx`)**: Chronological ledger of AI decisions, order submissions, fills, and errors.
- **Signal Matrix (`SignalMatrix.tsx`)**: Cross-asset momentum and scoring matrix.
- **Risk Radar (`RiskRadar.tsx`)**: Exposure splits, leverage limits, margin utilization, and drawdown gauges.
- **Edge Profile (`EdgeProfile.tsx`)**: Win rates, profit factors, Sharpe ratios, and symbol-level performance.

Sources: `[web/src/components/terminal/TerminalDashboard.tsx:14-22]()`, `[web/src/components/terminal/RiskRadar.tsx:4-15]()`

---

## Data Flow & State Synchronization

The terminal updates its data layers asynchronously via SWR polling and direct backend handlers exposed by the Gin server (`api/handler_order.go`).

```mermaid
sequenceDiagram
    participant TerminalDashboard as TerminalDashboard
    participant SWR as useSWR Cache
    participant API as api.ts
    participant Server as Server
    participant PositionStore as PositionStore

    TerminalDashboard->>SWR: "getFullStats(traderId)"
    SWR->>API: "api.getFullStats(traderId)"
    API->>Server: "GET /api/statistics/full"
    Server->>PositionStore: "GetFullStats(traderID)"
    PositionStore-->>Server: "TraderStats JSON"
    Server-->>API: "HTTP 200 Response"
    API-->>SWR: "Cache Mutation"
    SWR-->>TerminalDashboard: "Re-render Dashboard"
```
*Diagram 2: Data Flow from UI request through SWR cache and Gin API router to underlying store.*

Sources: `[web/src/components/terminal/TerminalDashboard.tsx:172-184]()`, `[api/handler_order.go:182-225]()`, `[web/src/lib/api/traders.ts:25-142]()`

---

## Risk Radar & Metric Calculations

The `RiskRadar` component (`web/src/components/terminal/RiskRadar.tsx`) derives real-time risk gauges from active positions (`Position[]`), account state (`AccountInfo`), and trader configuration (`TraderConfigData`).

### Key Derived Metrics
- **Notional Exposure Splits**: Calculates long vs. short aggregate notional value to determine exposure bias (`longShare`, `shortShare`, `netNotional`) `[web/src/components/terminal/RiskRadar.tsx:57-85]()`.
- **Leverage Utilization**: Computes average position leverage against configured caps (`configMax`) `[web/src/components/terminal/RiskRadar.tsx:86-89]()`.
- **Margin Percentage**: Evaluates margin used against total equity `[web/src/components/terminal/RiskRadar.tsx:90-95]()`.
- **Concentration**: Measures single-name notional weight against total book notional `[web/src/components/terminal/RiskRadar.tsx:97]()`.

Sources: `[web/src/components/terminal/RiskRadar.tsx:1-126]()`, `[web/src/types/trading.ts:25-50]()`

---

## Demo Engine & Showcase Simulation (`useDemoEngine`)

When enabled or when viewing without live API credentials, `useDemoEngine` (`web/src/lib/demo/useDemoEngine.ts`) generates a deterministic simulation feed.

### Simulation Mechanics
- **Tick Interval**: Runs at a fixed `TICK_MS` (200ms) cadence to drive smooth price updates `[web/src/lib/demo/useDemoEngine.ts:33]()`.
- **Synthetic Universe**: Iterates over `DEMO_UNIVERSE` tickers, maintaining position mark prices with positive drift biases (`rnd(0.985, 1.015)`) `[web/src/lib/demo/useDemoEngine.ts:19-125]()`.
- **Trade Rotations**: Periodically closes winning positions and opens fresh US equity or crypto positions to keep statistics (`TraderFullStats`, win rate, drawdown) continuously evolving `[web/src/lib/demo/useDemoEngine.ts:198-234]()`.

Sources: `[web/src/lib/demo/useDemoEngine.ts:1-234]()`

---

## Technical Reference: Key Types & Endpoints

| Entity / Function | Code Reference | Description |
|---|---|---|
| `TerminalDashboardProps` | `[web/src/components/terminal/TerminalDashboard.tsx:37-46]()` | Component input props including selected trader, system status, account, and positions. |
| `RiskRadar` | `[web/src/components/terminal/RiskRadar.tsx:43-49]()` | Component props for calculating risk gauges from positions, account, and config. |
| `DemoDataset` | `[web/src/lib/demo/useDemoEngine.ts:36-53]()` | Simulation state structure mimicking real trading APIs. |
| `handlePositions` / `handleAccount` | `[api/handler_order.go:129-180]()` | Gin API handlers serving live account state and active positions. |

Sources: `[web/src/components/terminal/TerminalDashboard.tsx:37-46]()`, `[web/src/components/terminal/RiskRadar.tsx:43-49]()`, `[web/src/lib/demo/useDemoEngine.ts:36-53]()`, `[api/handler_order.go:129-180]()`

---

# Page: Competition & Leaderboard

# Competition & Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [screenshots/competition-page.png](screenshots/competition-page.png)
- [screenshots/dashboard-market-chart.png](screenshots/dashboard-market-chart.png)
- [screenshots/dashboard-page.png](screenshots/dashboard-page.png)
- [screenshots/dashboard-positions.png](screenshots/dashboard-positions.png)
- [screenshots/details-page.png](screenshots/details-page.png)
- [screenshots/strategy-indicators.png](screenshots/strategy-indicators.png)
- [store/equity.go](store/equity.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)

</details>



## Purpose and Scope

This document describes the Competition & Leaderboard implementation, which provides a public-facing view of all active AI traders competing in real-time. The system tracks equity snapshots, calculates performance rankings, and visualizes trader comparisons. This is a read-only view designed to showcase the platform's trading activity and "Multi-AI Arena" features.

For information about managing individual traders, see [AI Traders Management Page](5.4). For detailed trader monitoring, see [Terminal Dashboard](5.5).

Sources: [api/handler_competition.go:103-120](), [store/equity.go:16-27]()

---

## Page Overview

The `CompetitionPage` component renders the main competition interface. It fetches data using a 15-second refresh interval to ensure live tracking of P&L and equity without excessive server load.

**Key Features:**
- **Leaderboard Ranking**: Traders sorted by `total_pnl_pct` in descending order.
- **Performance Chart**: Visual comparison of traders' equity curves using the `ComparisonChart` component.
- **Head-to-Head Mode**: Special UI triggered when exactly 2 traders exist.
- **Public Trader Display**: Allows users to view trader configurations via `TraderConfigViewModal`.

### Component Architecture

**Diagram: CompetitionPage Component Dependencies**

```mermaid
graph TB
    CompetitionPage["CompetitionPage.tsx"]
    
    subgraph "Data Fetching"
        useSWR_hook["useSWR<CompetitionData>"]
        api_getCompetition["api.getCompetition"]
        endpoint_competition["GET /api/competition"]
    end
    
    subgraph "Core UI Components"
        ComparisonChart["ComparisonChart.tsx"]
        TraderConfigViewModal["TraderConfigViewModal.tsx"]
        DeepVoidBackground["DeepVoidBackground.tsx"]
        PunkAvatar["PunkAvatar.tsx"]
    end
    
    subgraph "Logic & State"
        selectedTrader["useState: selectedTrader"]
        handleTraderClick["handleTraderClick()"]
        sortLogic["Array.sort(total_pnl_pct)"]
    end
    
    CompetitionPage --> useSWR_hook
    useSWR_hook --> api_getCompetition
    api_getCompetition --> endpoint_competition
    
    CompetitionPage --> ComparisonChart
    CompetitionPage --> TraderConfigViewModal
    CompetitionPage --> DeepVoidBackground
    CompetitionPage --> PunkAvatar
    
    CompetitionPage --> selectedTrader
    CompetitionPage --> handleTraderClick
    CompetitionPage --> sortLogic
```

Sources: [api/handler_competition.go:103-120]()

---

## Data Fetching and Refresh Strategy

The competition page uses SWR (Stale-While-Revalidate) for efficient data fetching.

### SWR Configuration

```mermaid
graph LR
    Component["CompetitionPage"]
    SWRHook["useSWR<CompetitionData>"]
    
    subgraph "Fetch Config"
        Key["Key: 'competition'"]
        Fetcher["Fetcher: api.getCompetition"]
        Interval["refreshInterval: 15000"]
        Dedup["dedupingInterval: 10000"]
    end
    
    Component --> SWRHook
    SWRHook --> Key
    SWRHook --> Fetcher
    SWRHook --> Interval
    SWRHook --> Dedup
```

**Refresh Behavior:**
- **Primary Interval**: 15 seconds.
- **Deduplication**: 10 seconds.
- **Focus Revalidation**: Disabled to prevent unnecessary API calls when switching tabs.

Sources: [api/handler_competition.go:103-120]()

---

## Leaderboard Implementation

The leaderboard presents traders ranked by their total P&L percentage. The leader (Rank 1) receives special visual treatment including a gold-themed background and explicit "Leader" labeling in the header.

### Rank Display and Styling

Traders are rendered using a map of the sorted array.

| Element | Logic | Implementation |
|---------|-------|----------------|
| **Rank 1 (Leader)** | `index === 0` | Special gold gradient and `nofx-gold` border. |
| **P&L Color** | `total_pnl >= 0` | Green (`#0ECB81`) for profit, Red (`#F6465D`) for loss. |
| **Avatars** | `getTraderAvatar()` | Generates a deterministic "Punk" avatar based on ID/Name. |
| **Interaction** | `onClick` | Triggers `handleTraderClick` to fetch public config. |

Sources: [api/handler_competition.go:103-120]()

---

## Performance Comparison Chart

The `ComparisonChart` component is the primary visualization tool for comparing trader performance over time.

### Data Normalization
To compare multiple traders accurately, the system must align disparate data points onto a common timeline.
1. **Normalization**: Timestamps are rounded to the nearest minute.
2. **Gap Filling**: If a trader lacks a data point for a specific minute, the system uses the `lastKnown` equity value to maintain a continuous line.
3. **P&L Calculation**: If the backend does not provide `total_pnl_pct`, it is calculated client-side using the first equity point as the baseline.

### Time Period Selection
The chart supports standard periods: **1D, 3D, 7D (default), 30D, and All**. Changing the period triggers a new fetch via `api.getEquityHistoryBatch`.

Sources: [api/handler_competition.go:127-142]()

---

## Head-to-Head Mode

When exactly two traders are active, the system renders a specialized "Duel" view.

**Logic and Visualization:**
- **Gap Calculation**: The percentage difference between the two traders is calculated.
- **Winner/Loser Cards**: The leading trader's card is highlighted with a green gradient, while the trailing trader is shown with standard styling.
- **Dynamic Text**: Displays the performance gap between competitors.

Sources: [api/handler_competition.go:103-120]()

---

## Backend Data Persistence & API Routing

The leaderboard data relies on the `store.EquityStore` and backend Gin handlers (`api.Server`) to store and serve snapshots of trader performance.

### Equity Snapshots
The `store.EquitySnapshot` struct stores the financial state of a trader at a specific point in time [store/equity.go:16-27]().

```mermaid
classDiagram
    class EquitySnapshot {
        +int64 ID
        +string TraderID
        +time.Time Timestamp
        +float64 TotalEquity
        +float64 Balance
        +float64 AvailableBalance
        +float64 UnrealizedPnL
        +int PositionCount
        +float64 MarginUsedPct
    }
```

### Natural Language to Code Entity Space: Competition Data Flow

The following diagram bridges natural language concepts to concrete Go code entities in the `api` and `store` packages:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Overview["Competition Overview Request"]
        NL_History["Public Equity History Query"]
        NL_Latest["Batch Latest Equity Retrieval"]
    end

    subgraph "Code Entity Space"
        HandlerComp["api.Server.handleCompetition() \n api/handler_competition.go:103-120"]
        HandlerEquity["api.Server.handleEquityHistory() \n api/handler_competition.go:127-142"]
        GetLatestTraders["store.EquityStore.GetAllTradersLatest() \n store/equity.go:97-120"]
        GetEquityLatest["store.EquityStore.GetLatest() \n store/equity.go:66-82"]
        SaveSnapshot["store.EquityStore.Save() \n store/equity.go:50-63"]
    end

    NL_Overview --> HandlerComp
    HandlerComp --> GetLatestTraders
    
    NL_History --> HandlerEquity
    HandlerEquity --> GetEquityLatest
    
    SaveSnapshot --> GetLatestTraders
```

Sources: [api/handler_competition.go:103-142](), [store/equity.go:16-27](), [store/equity.go:50-120]()

### Natural Language to Code Entity Space: Persistence & Database Schema

```mermaid
graph TD
    subgraph "Natural Language Space"
        DB_Table["trader_equity_snapshots Table"]
        Migration["Migration from Decision Snapshots"]
    end

    subgraph "Code Entity Space"
        StructDef["store.EquitySnapshot \n store/equity.go:16-27"]
        TableMethod["store.EquitySnapshot.TableName() \n store/equity.go:29"]
        MigrateFunc["store.EquityStore.MigrateFromDecision() \n store/equity.go:142-184"]
        InitTables["store.EquityStore.initTables() \n store/equity.go:37-47"]
    end

    DB_Table --> StructDef
    DB_Table --> TableMethod
    Migration --> MigrateFunc
    StructDef --> InitTables
```

Sources: [store/equity.go:16-47](), [store/equity.go:142-184]()

---

## Summary of Visual States

The page handles three primary lifecycle states:

1. **Loading State**: Displays a skeleton UI with pulse animations when `competition` data is null.
2. **Empty State**: Displays a trophy icon and "No Traders" message if the count is zero.
3. **Populated State**: Renders the chart, header stats, and the leaderboard list.

Sources: [api/handler_competition.go:103-120]()

---

# Page: Chart Components

# Chart Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/charts/AdvancedChart.tsx](web/src/components/charts/AdvancedChart.tsx)
- [web/src/components/charts/ChartTabs.tsx](web/src/components/charts/ChartTabs.tsx)
- [web/src/components/charts/ChartWithOrders.tsx](web/src/components/charts/ChartWithOrders.tsx)
- [web/src/components/charts/ChartWithOrdersSimple.tsx](web/src/components/charts/ChartWithOrdersSimple.tsx)
- [web/src/components/charts/EquityChart.tsx](web/src/components/charts/EquityChart.tsx)
- [web/src/components/terminal/EdgeProfile.tsx](web/src/components/terminal/EdgeProfile.tsx)
- [web/src/components/terminal/KlineChart.tsx](web/src/components/terminal/KlineChart.tsx)
- [web/src/components/terminal/LiquidationMap.tsx](web/src/components/terminal/LiquidationMap.tsx)
- [web/src/components/terminal/OrchestrationTopology.tsx](web/src/components/terminal/OrchestrationTopology.tsx)
- [web/src/components/terminal/OrderBook.tsx](web/src/components/terminal/OrderBook.tsx)
- [web/src/components/trader/PositionHistory.tsx](web/src/components/trader/PositionHistory.tsx)
- [web/src/constants/branding.ts](web/src/constants/branding.ts)
- [web/src/lib/demo/demoUniverse.ts](web/src/lib/demo/demoUniverse.ts)
- [web/src/pages/DataPage.tsx](web/src/pages/DataPage.tsx)
- [web/src/pages/SettingsPage.tsx](web/src/pages/SettingsPage.tsx)
- [web/src/types/config.ts](web/src/types/config.ts)

</details>



## Purpose and Scope

This document details the charting architecture of the NOFX frontend application, which provides real-time and historical visualization of trading performance, equity curves, order execution markers, and live market depth. The charting stack spans lightweight React-native wrappers for declarative line charts [web/src/components/charts/EquityChart.tsx:3-11](), high-performance TradingView lightweight-charts for candlestick analysis [web/src/components/charts/AdvancedChart.tsx:2-12](), and custom SVG-based terminal data feeds [web/src/components/terminal/OrderBook.tsx:160-165](), [web/src/components/terminal/LiquidationMap.tsx:160-165]().

Sources: [web/src/components/charts/EquityChart.tsx:3-11](), [web/src/components/charts/AdvancedChart.tsx:2-12](), [web/src/components/terminal/OrderBook.tsx:160-165](), [web/src/components/terminal/LiquidationMap.tsx:160-165]()

---

## Charting Architecture & Code Entity Mapping

The following diagram bridges the high-level chart views to their concrete React component files and data source interfaces in the codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        Tabs["Multi-Market Chart Tabs"]
        Equity["Equity Performance Curve"]
        Candles["Candlestick & Order Markers"]
        TerminalFeed["Terminal Data Feeds"]
    end

    subgraph "Code Entity Space"
        CT["ChartTabs.tsx<br/>(ChartTabs)"]
        EQ["EquityChart.tsx<br/>(EquityChart)"]
        AC["AdvancedChart.tsx<br/>(AdvancedChart)"]
        KC["KlineChart.tsx<br/>(KlineChart)"]
        OB["OrderBook.tsx<br/>(OrderBook)"]
        LM["LiquidationMap.tsx<br/>(LiquidationMap)"]
        PH["PositionHistory.tsx<br/>(PositionHistory)"]
    end

    subgraph "Data & API Layer"
        SWR["useSWR Polling Hooks<br/>(api.ts)"]
        WS["Hyperliquid WebSocket<br/>(wss://api.hyperliquid.xyz/ws)"]
    end

    Tabs --> CT
    Equity --> EQ
    Candles --> AC
    TerminalFeed --> KC
    TerminalFeed --> OB
    TerminalFeed --> LM
    CT --> SWR
    EQ --> SWR
    AC --> SWR
    KC --> WS
    OB --> WS
    LM --> SWR
```

Sources: [web/src/components/charts/ChartTabs.tsx:56-65](), [web/src/components/charts/EquityChart.tsx:3-16](), [web/src/components/terminal/KlineChart.tsx:39-47](), [web/src/components/terminal/OrderBook.tsx:65-70]()

---

## ChartTabs and Market Selection

The `ChartTabs` component (`web/src/components/charts/ChartTabs.tsx`) acts as the top-level container orchestrating between equity views and live kline candlestick charts across multiple asset categories (Hyperliquid perps, crypto spot, stocks, forex, and metals) [web/src/components/charts/ChartTabs.tsx:17-35]().

### Key Technical Mechanisms
- **Market Type Resolution**: Automatically infers the market type from the exchange ID using `getMarketTypeFromExchange` [web/src/components/charts/ChartTabs.tsx:48-54]() and updates the active subscription endpoint.
- **Symbol Dropdown & Search**: Fetches available symbols via `/api/symbols?exchange=` and organizes them by asset category (stocks, commodities, indices, forex, pre-IPO, crypto) with custom sorting rules [web/src/components/charts/ChartTabs.tsx:80-100]().
- **Tab Switching**: Toggles between `'equity'` and `'kline'` views while retaining user-selected symbols and time intervals [web/src/components/charts/ChartTabs.tsx:58-62]().

Sources: [web/src/components/charts/ChartTabs.tsx:17-100]()

---

## EquityChart & Performance Tracking

The `EquityChart` component (`web/src/components/charts/EquityChart.tsx`) visualizes account equity progression over time using Recharts components.

### Implementation Details
- **Display Modes**: Supports toggling between absolute dollar values and percentage returns relative to the initial deposit [web/src/components/charts/EquityChart.tsx:42]() [web/src/components/charts/EquityChart.tsx:137-142]().
- **Performance Thresholds**: Slices historical data arrays to the most recent 2,000 data points to prevent DOM layout thrashing during high-frequency polling updates [web/src/components/charts/EquityChart.tsx:130-134]().
- **Polling & Caching**: Refreshes account metrics via `useSWR` at 15-to-30-second intervals [web/src/components/charts/EquityChart.tsx:44-58]().

Sources: [web/src/components/charts/EquityChart.tsx:42-142]()

---

## AdvancedChart & Order Overlays

The `AdvancedChart` (`web/src/components/charts/AdvancedChart.tsx`) integrates TradingView's `lightweight-charts` to provide professional candlestick charting.

### Features
- **Order Markers**: Maps historical trade executions onto specific candlestick coordinates [web/src/components/charts/AdvancedChart.tsx:152-160]().
- **Price Lines**: Draws horizontal dashed overlays for active Stop Loss (SL) and Take Profit (TP) limit boundaries [web/src/components/charts/AdvancedChart.tsx:118-119]().
- **Technical Indicators**: Calculates Moving Averages (SMA/EMA) and Bollinger Bands via internal utility functions [web/src/utils/indicators.ts:1-21]().

Sources: [web/src/components/charts/AdvancedChart.tsx:2-160](), [web/src/utils/indicators.ts:1-21]()

---

## Terminal Visualization Components

The terminal view leverages low-latency SVG and canvas-based components for real-time market microstructure inspection.

```mermaid
graph TB
    subgraph "Terminal Data Sources"
        HL_WS["Hyperliquid Public WS<br/>(wss://api.hyperliquid.xyz/ws)"]
        VergexAPI["Vergex Cost API<br/>(getVergexCostLiquidationHeatmap)"]
    end

    subgraph "Terminal Components"
        OrderBook["OrderBook.tsx<br/>(L2 Depth Ladder)"]
        Kline["KlineChart.tsx<br/>(Live Candlestick Stream)"]
        LiquidationMap["LiquidationMap.tsx<br/>(Cost & Liquidation Heatmap)"]
        Topology["OrchestrationTopology.tsx<br/>(Decision Funnel Matrix)"]
    end

    HL_WS -->|"l2Book subscription"| OrderBook
    HL_WS -->|"candle subscription"| Kline
    VergexAPI -->|"Polled JSON Bins"| LiquidationMap
```

Sources: [web/src/components/terminal/OrderBook.tsx:134-150](), [web/src/components/terminal/KlineChart.tsx:135-155](), [web/src/components/terminal/LiquidationMap.tsx:58-67]()

- **OrderBook (`OrderBook.tsx`)**: Streams L2 depth updates from Hyperliquid's WebSocket, matching symbols against the `xyz` dex configuration [web/src/components/terminal/OrderBook.tsx:7-14]().
- **KlineChart (`KlineChart.tsx`)**: Seeds historical klines via REST and merges live streaming bars from the Hyperliquid `candle` WebSocket [web/src/components/terminal/KlineChart.tsx:11-18]().
- **LiquidationMap (`LiquidationMap.tsx`)**: Renders a vertical price ladder displaying long/short cost concentration and liquidation fuel levels [web/src/components/terminal/LiquidationMap.tsx:9-17]().
- **OrchestrationTopology (`OrchestrationTopology.tsx`)**: Visualizes the multi-layer AI decision funnel (flow → signal → decision → execute → hold) using dot matrices [web/src/components/terminal/OrchestrationTopology.tsx:4-9]().

Sources: [web/src/components/terminal/OrderBook.tsx:7-14](), [web/src/components/terminal/KlineChart.tsx:11-18](), [web/src/components/terminal/LiquidationMap.tsx:9-17](), [web/src/components/terminal/OrchestrationTopology.tsx:4-9]()

---

## Position History & Edge Analysis Views

The `PositionHistory` component (`web/src/components/trader/PositionHistory.tsx`) provides tabulated historical trade review and statistical aggregations.

### Key Metrics Computed
- **Win Rate & P&L Breakdowns**: Organizes trades by symbol stats and long/short direction cards [web/src/components/trader/PositionHistory.tsx:111-180]().
- **Edge Profile (`EdgeProfile.tsx`)**: Aggregates closed trades into hold-duration buckets (`<15m`, `15-60m`, `1-3h`, `>3h`) to expose fee drag and profitability patterns [web/src/components/terminal/EdgeProfile.tsx:5-35]().

Sources: [web/src/components/trader/PositionHistory.tsx:1-180](), [web/src/components/terminal/EdgeProfile.tsx:5-55]()

---

## Data Refresh & Caching Strategy

The charting subsystem uses a hybrid polling and WebSocket data strategy:

| Component / Subsystem | Mechanism | Frequency | Target Endpoint / Stream |
| :--- | :--- | :--- | :--- |
| **Equity History** | `useSWR` | 30 seconds | `api.getEquityHistory` [web/src/components/charts/EquityChart.tsx:44-48]() |
| **Account State** | `useSWR` | 15 seconds | `api.getAccount` [web/src/components/charts/EquityChart.tsx:54-58]() |
| **Order Book Depth** | WebSocket | Real-time (~16ms RAF) | `wss://api.hyperliquid.xyz/ws` (`l2Book`) [web/src/components/terminal/OrderBook.tsx:18-148]() |
| **Live Candlesticks** | WebSocket | Real-time | `wss://api.hyperliquid.xyz/ws` (`candle`) [web/src/components/terminal/KlineChart.tsx:20-150]() |
| **Liquidation Heatmap**| `useSWR` | 5 minutes | `api.getVergexCostLiquidationHeatmap` [web/src/components/terminal/LiquidationMap.tsx:58-62]() |

Sources: [web/src/components/charts/EquityChart.tsx:44-58](), [web/src/components/terminal/OrderBook.tsx:18-148](), [web/src/components/terminal/KlineChart.tsx:20-150](), [web/src/components/terminal/LiquidationMap.tsx:58-62]()

---

# Page: State Management & Data Fetching

# State Management & Data Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader.go](api/handler_trader.go)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/BeginnerGuideCards.tsx](web/src/components/trader/BeginnerGuideCards.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/hooks/useSystemConfig.ts](web/src/hooks/useSystemConfig.ts)
- [web/src/lib/api/config.ts](web/src/lib/api/config.ts)
- [web/src/lib/api/helpers.ts](web/src/lib/api/helpers.ts)
- [web/src/lib/api/strategies.ts](web/src/lib/api/strategies.ts)
- [web/src/lib/api/telegram.ts](web/src/lib/api/telegram.ts)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/config.ts](web/src/lib/config.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)
- [web/src/lib/onboarding.ts](web/src/lib/onboarding.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



## Purpose and Scope

This document describes the frontend's state management and data fetching architecture in the NOFX AI Trading System. It covers the usage of SWR for server state, the `HttpClient` wrapper for standardized API interactions, and specialized launch helpers for automated trading.

Key components involved:
- **SWR**: Handles server-side data fetching, caching, and revalidation.
- **HttpClient**: A unified Axios-based wrapper providing automatic authentication, error interception, and toast notifications [web/src/lib/httpClient.ts:54-216]().
- **SystemConfig**: Manages global application state such as initialization status and beta mode [web/src/lib/config.ts:1-23]().
- **Launch System**: Orchestrates complex multi-step preflight checks and trader provisioning [web/src/lib/launch/launchAutopilot.ts:28-143]().

---

## State Management Architecture

NOFX employs a hybrid state management strategy: **SWR** for server-synchronized data and **React Hooks/Context** for local UI state.

### Server-Side State (SWR)
SWR handles the lifecycle of data fetched from the backend. It provides automatic background refresh, request deduplication, and optimistic updates [web/src/components/terminal/TerminalDashboard.tsx:172-184](), [web/src/components/trader/AITradersPage.tsx:128-134]().

```mermaid
graph TB
    subgraph "React Components"
        AITradersPage["AITradersPage<br/>(traders list)"]
        TerminalDashboard["TerminalDashboard<br/>(real-time data)"]
        CompetitionPage["CompetitionPage<br/>(leaderboard)"]
    end
    
    subgraph "SWR Hooks Layer"
        useSWR1["useSWR('traders')"]
        useSWR2["useSWR(['full-stats', traderId])"]
        useSWR3["useSWR(['pos-history', traderId])"]
        useSWR6["useSWR('/traders')"]
    end
    
    subgraph "API Client (lib/api/traders.ts)"
        traderApi["traderApi.getTraders()"]
        fullStats["traderApi.getFullStats()"]
        posHistory["traderApi.getPositionHistory()"]
        publicTraders["traderApi.getPublicTraders()"]
    end
    
    subgraph "Backend API"
        Backend["/api/*<br/>Gin Router"]
    end
    
    AITradersPage --> useSWR1
    TerminalDashboard --> useSWR2
    TerminalDashboard --> useSWR3
    CompetitionPage --> useSWR6
    
    useSWR1 --> traderApi
    useSWR2 --> fullStats
    useSWR3 --> posHistory
    useSWR6 --> publicTraders
    
    traderApi --> Backend
    fullStats --> Backend
    posHistory --> Backend
    publicTraders --> Backend
```
*Figure 5.8.1: SWR hooks bridging UI components to the API client layer.*

Sources: [web/src/components/terminal/TerminalDashboard.tsx:172-184](), [web/src/components/trader/AITradersPage.tsx:128-134](), [web/src/lib/api/traders.ts:25-40]()

---

## HTTP Client & Error Handling

The `HttpClient` class wraps Axios to provide a standardized `ApiResponse<T>` structure [web/src/lib/httpClient.ts:18-27,54-70]().

### Interceptor Logic
1.  **Request Interceptor**: Automatically injects the `auth_token` from `localStorage` into the `Authorization` header [web/src/lib/httpClient.ts:84-91]().
2.  **Response Interceptor**: Intercepts `401 Unauthorized` errors to clear local storage and redirect users to the login page [web/src/lib/httpClient.ts:146-175]().
3.  **Global Toasts**: System errors (403, 404, 500+) and network timeouts trigger automatic UI notifications via `sonner` [web/src/lib/httpClient.ts:127-211]().

### Business vs. System Errors
The client distinguishes between **System Errors** (handled globally via toast) and **Business Errors** (4xx codes excluding 401/403/404). Business errors are rejected as `ApiError` objects, allowing components to handle specific logic like "Insufficient Funds" or "Trader Already Running" [web/src/lib/httpClient.ts:29-49,213-216]().

Sources: [web/src/lib/httpClient.ts:54-216]()

---

## Launch System & Preflight Guards

Launching a trader is a complex operation requiring multiple checks. The system uses a "Preflight" pattern to ensure readiness before any mutation occurs [web/src/lib/launch/launchAutopilot.ts:28-70]().

### Autopilot Launch Flow
The `launchAutopilot` function coordinates a multi-step sequence to start the "NOFX Autopilot" trader [web/src/lib/launch/launchAutopilot.ts:28-143]().

```mermaid
sequenceDiagram
    participant UI as "AutopilotLaunchPanel"
    participant LA as "launchAutopilot.ts"
    participant PF as "preflight.ts"
    participant BE as "Backend API"

    UI->>LA: launchAutopilot(options)
    LA->>BE: resolveLaunchModel()
    LA->>BE: resolveLaunchExchange()
    LA->>PF: runLaunchPreflight(model, exchange)
    PF->>BE: POST /api/launch/preflight
    BE-->>PF: LaunchPreflightResult
    
    alt Preflight Ready
        LA->>BE: ensureStrategy()
        LA->>BE: api.getTraders() (Check for duplicates)
        LA->>BE: api.createTrader() OR updateTrader()
        LA->>BE: api.startTrader()
        LA-->>UI: Success (Trader ID)
    else Preflight Failed
        LA-->>UI: Return SetupTarget (e.g., 'claw402')
    end
```
*Figure 5.8.2: Sequence diagram illustrating the safe preflight validation before trader provisioning.*

### Setup Targets
When preflight fails, the system identifies a `SetupTarget` to guide the user to the correct UI section:
- `claw402`: Triggered by AI model or AI wallet funding issues [web/src/lib/launch/launchAutopilot.ts:34-43]().
- `hyperliquid`: Triggered by missing exchange credentials or configuration [web/src/lib/launch/launchAutopilot.ts:45-53]().

Sources: [web/src/lib/launch/launchAutopilot.ts:28-143](), [web/src/lib/launch/preflight.ts:1-90](), [web/src/lib/launch/types.ts:34-44]()

---

## Global System Configuration

System-wide state that rarely changes (e.g., whether the system is initialized) is managed via `getSystemConfig` [web/src/lib/config.ts:1-23]().

- **Caching**: The config is fetched once and cached in memory [web/src/lib/config.ts:9-23]().
- **Invalidation**: When a user completes the first-time setup, `invalidateSystemConfig()` is called. This clears the cache and dispatches a `system-config-invalidated` event [web/src/lib/config.ts:26-30]().

Sources: [web/src/lib/config.ts:1-30]()

---

## Data Fetching Summary

| Data Category | Implementation | Key Files |
| :--- | :--- | :--- |
| **Trader Management** | `traderApi` | [web/src/lib/api/traders.ts]() |
| **Config & Models** | `configApi` | [web/src/lib/api/config.ts]() |
| **Preflight Checks** | `runLaunchPreflight` | [web/src/lib/launch/preflight.ts]() |
| **App Initialization** | `getSystemConfig` | [web/src/lib/config.ts]() |
| **HTTP Transport** | `HttpClient` | [web/src/lib/httpClient.ts]() |

Sources: [web/src/lib/api/traders.ts:1-142](), [web/src/lib/api/config.ts:1-219](), [web/src/lib/httpClient.ts:1-331]()

---

# Page: Design System & Styling

# Design System & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/common/DeepVoidBackground.tsx](web/src/components/common/DeepVoidBackground.tsx)
- [web/src/components/common/LanguageSwitcher.tsx](web/src/components/common/LanguageSwitcher.tsx)
- [web/src/components/landing/core/AgentGrid.tsx](web/src/components/landing/core/AgentGrid.tsx)
- [web/src/components/landing/core/LiveFeed.tsx](web/src/components/landing/core/LiveFeed.tsx)
- [web/src/components/landing/core/TerminalHero.tsx](web/src/components/landing/core/TerminalHero.tsx)
- [web/src/components/ui/input.tsx](web/src/components/ui/input.tsx)
- [web/src/components/ui/select.tsx](web/src/components/ui/select.tsx)
- [web/src/index.css](web/src/index.css)
- [web/tailwind.config.js](web/tailwind.config.js)

</details>



**Purpose**: This document describes the NOFX design system and styling architecture. It details the transition from legacy dark cyberpunk aesthetics to the modern "cream-paper and vermilion terminal" visual language, covering CSS custom properties in `web/src/index.css` [web/src/index.css:13-68](), Tailwind CSS extensions in `web/tailwind.config.js` [web/tailwind.config.js:1-78](), core UI primitives (`Input`, `NofxSelect`), and layout wrappers like `DeepVoidBackground` [web/src/components/common/DeepVoidBackground.tsx:1-33]().

---

## 1. Overview & Aesthetic Philosophy

The NOFX frontend is architected around a specialized **Cream-Paper + Vermilion Terminal** visual language designed for financial and trading applications:
- **Warm Paper Background**: A warm cream palette (`#F1ECE2`) mimicking high-grade paper to reduce eye strain during prolonged monitoring [web/src/index.css:16](), [web/tailwind.config.js:18]().
- **Vermilion Accents**: High-contrast vermilion (`#E0483B`) serving as the primary brand and interactive highlight color [web/src/index.css:15](), [web/tailwind.config.js:12]().
- **Ink-Like Typography**: Deep charcoal and ink colors (`#1A1813`) for primary legibility [web/src/index.css:37](), [web/tailwind.config.js:24]().
- **Monospace Authenticity**: Exclusive reliance on `IBM Plex Mono` for numerical telemetry, tickers, and logs [web/src/index.css:58](), [web/tailwind.config.js:32]().

Sources: [web/src/index.css:1-68](), [web/tailwind.config.js:1-78]()

---

## 2. Color System & CSS Variables

The color system is declared via CSS custom properties in `web/src/index.css` `:root` selector, providing direct bindings for both vanilla CSS rules and Tailwind utility classes [web/src/index.css:13-68]().

```css
:root {
  --nofx-gold: #E0483B;
  --nofx-bg: #F1ECE2;
  --nofx-accent: #E0483B;
  --nofx-glass: rgba(247, 244, 236, 0.85);
  --nofx-border: rgba(26, 24, 19, 0.14);
  --background: #F1ECE2;
  --foreground: #1A1813;
  --panel-bg: #F7F4EC;
  --panel-border: rgba(26, 24, 19, 0.14);
}
```

### Color Token Hierarchy

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Paper[""Warm Paper Background"#"]
        Vermilion[""Vermilion Brand Accent"#"]
        Ink[""Ink-Like Primary Text"#"]
    end

    subgraph "CodeEntitySpace"
        VarPaper[""--nofx-bg (#F1ECE2)"#"]
        VarGold[""--nofx-gold (#E0483B)"#"]
        VarForeground[""--foreground (#1A1813)"#"]
        TailwindBg[""nofx-bg (tailwind.config.js)"#"]
    end

    Paper --> VarPaper
    Vermilion --> VarGold
    Ink --> VarForeground
    VarPaper --> TailwindBg
```

Sources: [web/src/index.css:13-51](), [web/tailwind.config.js:9-30]()

---

## 3. Tailwind Configuration

Tailwind CSS is configured in `web/tailwind.config.js` to extend the default theme with custom color families, font stacks, animations, and shadows [web/tailwind.config.js:1-78]().

```javascript
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        'nofx-gold': {
          DEFAULT: '#E0483B',
          dim: 'rgba(224, 72, 59, 0.10)',
          glow: 'rgba(224, 72, 59, 0.30)',
          highlight: '#C8392B',
        },
        'nofx-bg': {
          DEFAULT: '#F1ECE2',
          deeper: '#E8E2D5',
          lighter: '#F7F4EC',
        },
        'nofx-text': {
          DEFAULT: '#1A1813',
          muted: '#8A8478',
        },
        'nofx-success': '#2E8B57',
        'nofx-danger': '#D6433A',
      },
      fontFamily: {
        sans: ['IBM Plex Mono', 'ui-monospace', 'Menlo', 'monospace'],
        mono: ['IBM Plex Mono', 'Menlo', 'Monaco', 'Courier New', 'monospace'],
      },
    },
  },
  plugins: [],
}
```

Sources: [web/tailwind.config.js:1-78]()

---

## 4. UI Primitives & Layout Wrappers

NOFX uses custom-built React UI primitives styled with Tailwind and utility helper `cn` [web/src/lib/cn.ts]() to ensure consistent form handling and layout architecture.

### Input Primitive (`Input`)
Defined in `web/src/components/ui/input.tsx`, the `Input` component provides standard text entry with paper panel backgrounds, subtle borders, and vermilion focus rings [web/src/components/ui/input.tsx:6-22]().

```tsx
export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, type = 'text', ...props }, ref) => {
    return (
      <input
        ref={ref}
        type={type}
        className={cn(
          'flex h-10 w-full rounded px-3 py-2 text-sm',
          'bg-[var(--panel-bg)] border border-[var(--panel-border)]',
          'text-[var(--text-primary)] focus:outline-none focus:border-[#E0483B] focus:ring-1 focus:ring-[rgba(224,72,59,0.18)]',
          className
        )}
        {...props}
      />
    )
  }
)
```

### Select Primitive (`NofxSelect`)
Defined in `web/src/components/ui/select.tsx`, `NofxSelect` renders custom dropdown menus utilizing React portals (`createPortal`) to prevent clipping issues inside overflow-hidden containers [web/src/components/ui/select.tsx:20-101]().

### Deep Void Background (`DeepVoidBackground`)
The layout wrapper `DeepVoidBackground` (`web/src/components/common/DeepVoidBackground.tsx`) establishes the base application viewport structure, conditional background grid patterns, and animation layers [web/src/components/common/DeepVoidBackground.tsx:9-33]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LayoutContainer[""Application Viewport Layout"#"]
        GridOverlay[""Faint Perspective Grid"#"]
    end

    subgraph "CodeEntitySpace"
        Component[""DeepVoidBackground (DeepVoidBackground.tsx)"#"]
        BaseDiv[""div.bg-nofx-bg"#"]
        GridDivs[""div.absolute.inset-0 (Grid Patterns)"#"]
    end

    LayoutContainer --> Component
    Component --> BaseDiv
    GridOverlay --> GridDivs
```

Sources: [web/src/components/common/DeepVoidBackground.tsx:1-33](), [web/src/components/ui/input.tsx:1-24](), [web/src/components/ui/select.tsx:1-102]()

---

## 5. Animation & Specialized Effects

The system leverages CSS keyframes in `web/src/index.css` and `web/tailwind.config.js` for dynamic terminal behaviors:
- **Tech Border (`.tech-border`)**: Implements corner-bracket highlights using pseudo-elements `::before` and `::after` with vermilion borders [web/src/index.css:76-111]().
- **Custom Scrollbars**: Configured with a Binance-style thin track and thumb that highlights on hover [web/src/index.css:151-168]().
- **Toast Notifications (`.nofx-toast`)**: Styled via Sonner integration to match the cream-paper aesthetic with colored accent rails [web/src/index.css:292-310]().

Sources: [web/src/index.css:70-310](), [web/tailwind.config.js:41-70]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_exchange_test.go](api/handler_exchange_test.go)
- [kernel/engine_analysis.go](kernel/engine_analysis.go)
- [kernel/engine_position.go](kernel/engine_position.go)
- [mcp/client_sse_test.go](mcp/client_sse_test.go)
- [store/strategy_hyperliquid_defaults_test.go](store/strategy_hyperliquid_defaults_test.go)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/auth/BeginnerOnlyExperience.test.tsx](web/src/components/auth/BeginnerOnlyExperience.test.tsx)
- [web/src/components/common/Header.tsx](web/src/components/common/Header.tsx)
- [web/src/components/common/HeaderBar.tsx](web/src/components/common/HeaderBar.tsx)
- [web/src/components/landing/FooterSection.tsx](web/src/components/landing/FooterSection.tsx)
- [web/src/components/landing/LoginModal.tsx](web/src/components/landing/LoginModal.tsx)
- [web/src/components/modals/SetupPage.tsx](web/src/components/modals/SetupPage.tsx)
- [web/src/contexts/AuthContext.tsx](web/src/contexts/AuthContext.tsx)
- [web/src/contexts/LanguageContext.test.tsx](web/src/contexts/LanguageContext.test.tsx)
- [web/src/contexts/LanguageContext.tsx](web/src/contexts/LanguageContext.tsx)
- [web/src/i18n/strategy-translations.ts](web/src/i18n/strategy-translations.ts)
- [web/src/i18n/translations.ts](web/src/i18n/translations.ts)
- [web/src/pages/LandingPage.tsx](web/src/pages/LandingPage.tsx)

</details>



## Purpose and Scope

This document details the internationalization (i18n) and localization architecture within the NOFX platform. It covers the translation data structures in `web/src/i18n/translations.ts` [web/src/i18n/translations.ts:1-3]() and `web/src/i18n/strategy-translations.ts` [web/src/i18n/strategy-translations.ts:1-9](), context management via `web/src/contexts/LanguageContext.tsx` [web/src/contexts/LanguageContext.tsx:1-35](), and integration with backend components (`kernel/engine_analysis.go` [kernel/engine_analysis.go:38-42](), `web/src/contexts/AuthContext.tsx` [web/src/contexts/AuthContext.tsx:208-217]()).

As established in `LanguageProvider`, the product UI is strictly locked to English (`en`) to normalize legacy browser states and prevent layout-breaking issues from partially translated strings [web/src/contexts/LanguageContext.tsx:13-20](). However, rich translation dictionaries and multi-language structures remain embedded in the codebase for reference and modular extension.

---

## Translation Architecture & Dictionaries

The i18n system comprises centralized UI dictionaries and strategy-specific modular translation objects supporting multiple locales (`en`, `zh`, `id`, `es`).

**Natural Language Space to Code Entity Space: Translation Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        LangContext["web/src/contexts/LanguageContext.tsx<br/>LanguageProvider & useLanguage()"]
        TranslationsFile["web/src/i18n/translations.ts<br/>translations object & Language type"]
        StrategyTransFile["web/src/i18n/strategy-translations.ts<br/>coinSource & gridConfig dictionaries"]
        AuthContextFile["web/src/contexts/AuthContext.tsx<br/>register() passes lang parameter"]
    end

    subgraph "Natural Language Space"
        EN["English UI Strings (en)"]
        ZH["Chinese Dictionaries (zh)"]
        ID["Indonesian Dictionaries (id)"]
        ES["Spanish Strategy Labels (es)"]
    end

    EN --> TranslationsFile
    ZH --> TranslationsFile
    ID --> TranslationsFile
    ES --> StrategyTransFile

    LangContext -->|"Forces en"| TranslationsFile
    AuthContextFile -->|"Sends lang payload"| BackendAPI["Backend /api/register"]
```
Sources: [web/src/i18n/translations.ts:1-4](), [web/src/i18n/strategy-translations.ts:1-12](), [web/src/contexts/LanguageContext.tsx:13-24](), [web/src/contexts/AuthContext.tsx:208-217]()

### Main Translation Dictionary (`translations.ts`)
The primary dictionary defines UI text across headers, navigation, statistics, positions tables, and trading configuration modals:
- **Language Union**: Defined as `export type Language = 'en' | 'zh' | 'id'` [web/src/i18n/translations.ts:1-2].
- **Categories**: Includes keys for navigation (`configNav`, `dashboardNav`, `strategyNav`, `faqNav`), statistics (`totalEquity`, `availableBalance`), and trader configuration (`createTrader`, `selectAIModel`) [web/src/i18n/translations.ts:19-36, 116-123].

### Strategy Component Translations (`strategy-translations.ts`)
Specialized strategy configurations use multi-language dictionaries encompassing English, Chinese, and Spanish (`es`) for options such as `coinSource` and `gridConfig`:
- **Coin Source Keys**: `sourceType`, `static`, `ai500`, `oi_top`, `oi_low`, `hyper_all` [web/src/i18n/strategy-translations.ts:9-16].
- **Grid Config Keys**: `tradingPair`, `gridParameters`, `priceBounds`, `riskControl` [web/src/i18n/strategy-translations.ts:57-61].

Sources: [web/src/i18n/translations.ts:1-150](), [web/src/i18n/strategy-translations.ts:1-65]()

---

## Language Context & Enforcement

The React context layer manages language state via `LanguageProvider` and `useLanguage()` in `web/src/contexts/LanguageContext.tsx`.

**System Architecture: Language State Flow**
```mermaid
sequenceDiagram
    participant App as web/src/App.tsx
    participant LP as LanguageProvider
    participant LS as LocalStorage
    participant Hook as useLanguage()
    participant Comp as UI Component

    App->>LP: Mount <LanguageProvider>
    LP->>LS: setItem('language', 'en')
    LP-->>Hook: Expose language: 'en'
    Comp->>Hook: call useLanguage()
    Hook-->>Comp: Returns { language: 'en', setLanguage }
    Note over Comp,LP: Legacy storage overrides are intercepted and normalized to 'en'
```
Sources: [web/src/App.tsx:8-14](), [web/src/contexts/LanguageContext.tsx:13-41]()

### Code Implementation of Enforcement
The `LanguageProvider` explicitly initializes state to `en` and overwrites any legacy `language` keys in `localStorage`:
[web/src/contexts/LanguageContext.tsx:13-24]()
```typescript
export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language] = useState<Language>(() => {
    localStorage.setItem('language', 'en')
    return 'en'
  })

  const handleSetLanguage = (_lang: Language) => {
    localStorage.setItem('language', 'en')
  }

  return (
    <LanguageContext.Provider
      value={{ language, setLanguage: handleSetLanguage }}
    >
      {children}
    </LanguageContext.Provider>
  )
}
```

Sources: [web/src/contexts/LanguageContext.tsx:1-41]()

---

## Backend Integration & Registration Language Payload

Internationalization parameters propagate to backend services during user onboarding and strategy initialization.

### Registration Payload (`AuthContext.tsx`)
When registering a new user, the frontend transmits the current language setting (`lang`) in the JSON request body:
[web/src/contexts/AuthContext.tsx:208-217]()
```typescript
    const requestBody: {
      email: string
      password: string
      beta_code?: string
      lang?: string
    } = { email, password, lang: language }
```

### Strategy Engine Default Localization (`engine_analysis.go`)
On the Go backend, strategy configurations default to English when initializing default strategy parameters:
[kernel/engine_analysis.go:38-42]()
```go
func GetFullDecision(ctx *Context, mcpClient mcp.AIClient) (*FullDecision, error) {
	defaultConfig := store.GetDefaultStrategyConfig("en")
	engine := NewStrategyEngine(&defaultConfig)
	return GetFullDecisionWithStrategy(ctx, mcpClient, engine, "")
}
```

Sources: [web/src/contexts/AuthContext.tsx:202-225](), [kernel/engine_analysis.go:38-45]()

---

# Page: Help, FAQ & Settings Pages

# Help, FAQ & Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/auth/BeginnerOnlyExperience.test.tsx](web/src/components/auth/BeginnerOnlyExperience.test.tsx)
- [web/src/components/charts/ChartTabs.tsx](web/src/components/charts/ChartTabs.tsx)
- [web/src/components/common/Header.tsx](web/src/components/common/Header.tsx)
- [web/src/components/common/HeaderBar.tsx](web/src/components/common/HeaderBar.tsx)
- [web/src/components/faq/FAQContent.tsx](web/src/components/faq/FAQContent.tsx)
- [web/src/components/faq/FAQLayout.tsx](web/src/components/faq/FAQLayout.tsx)
- [web/src/components/faq/FAQSearchBar.tsx](web/src/components/faq/FAQSearchBar.tsx)
- [web/src/components/faq/FAQSidebar.tsx](web/src/components/faq/FAQSidebar.tsx)
- [web/src/components/modals/SetupPage.tsx](web/src/components/modals/SetupPage.tsx)
- [web/src/constants/branding.ts](web/src/constants/branding.ts)
- [web/src/contexts/LanguageContext.test.tsx](web/src/contexts/LanguageContext.test.tsx)
- [web/src/contexts/LanguageContext.tsx](web/src/contexts/LanguageContext.tsx)
- [web/src/data/faqData.ts](web/src/data/faqData.ts)
- [web/src/pages/DataPage.tsx](web/src/pages/DataPage.tsx)
- [web/src/pages/FAQPage.tsx](web/src/pages/FAQPage.tsx)
- [web/src/pages/SettingsPage.tsx](web/src/pages/SettingsPage.tsx)
- [web/src/types/config.ts](web/src/types/config.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of NOFX's user-facing administration and support surfaces. It covers the structured FAQ data model and its high-performance React rendering components, the unified `SettingsPage` [web/src/pages/SettingsPage.tsx:38-684]() for managing authentication, AI models, exchanges, and Telegram bindings, the top-level navigation `HeaderBar` [web/src/components/common/HeaderBar.tsx:23-589](), the initial installation setup wizard `SetupPage` [web/src/components/modals/SetupPage.tsx:49-231](), and the external data center view `DataPage` [web/src/pages/DataPage.tsx:4-18]().

---

## 1. FAQ Subsystem & Data Architecture

The FAQ feature is structured around a typed data model in `web/src/data/faqData.ts` and rendered via layout components located in `web/src/components/faq/`. 

### Content Model & Typed Blocks

Instead of hardcoding JSX for each question, the FAQ system defines a recursive `FAQBlock` union type that supports paragraphs, bullet lists, numbered steps, callout notes, and external links [web/src/data/faqData.ts:17-23](). Inline code snippets wrapped in backticks (e.g., `1 USDC`) are automatically parsed and styled [web/src/components/faq/FAQContent.tsx:11-29]().

```mermaid
graph TD
    A["FAQLayout"] -->|Filters & Manages State| B["FAQSearchBar"]
    A -->|Renders Sticky Menu| C["FAQSidebar"]
    A -->|Renders Typed Sections| D["FAQContent"]
    D -->|Observes Scroll Position| E["IntersectionObserver"]
    D -->|Parses Backticks| F["InlineText"]
    
    subclassDef code fill:none,stroke:#000,stroke-width:2px;
    class A,B,C,D,E,F code;
```
*Diagram 1: FAQ Subsystem Architecture bridging Natural Language questions to `web/src/components/faq/` React components.*

Sources: `[web/src/data/faqData.ts:1-48]()`, `[web/src/components/faq/FAQLayout.tsx:1-135]()`, `[web/src/components/faq/FAQContent.tsx:1-91]()`

### Search and Indexing

Search filtering is driven by `faqItemSearchText`, which flattens question text and block structures into a single lowercase searchable string index [web/src/data/faqData.ts:37-48](). The `FAQLayout` component maintains `searchTerm` state and computes `filteredCategories` dynamically using `useMemo` [web/src/components/faq/FAQLayout.tsx:10-28](). An `IntersectionObserver` in `FAQContent` automatically highlights active sidebar items as the user scrolls through categories [web/src/components/faq/FAQContent.tsx:93-114]().

Sources: `[web/src/data/faqData.ts:37-48]`, `[web/src/components/faq/FAQLayout.tsx:10-43]`, `[web/src/components/faq/FAQContent.tsx:93-118]()`

---

## 2. Settings Management (`SettingsPage`)

The `SettingsPage` component provides a tabbed administration dashboard (`account`, `models`, `exchanges`, `telegram`) [web/src/pages/SettingsPage.tsx:22-41]().

```mermaid
graph TD
    SP["SettingsPage"] -->|Tab: account| AP["Password Update Endpoint /api/user/password"]
    SP -->|Tab: models| MP["Model Config Modal & api.updateModelConfigs"]
    SP -->|Tab: exchanges| EP["Exchange Config Modal & api.getExchangeAccountState"]
    SP -->|Tab: telegram| TP["TelegramConfigModal"]
    
    subclassDef code fill:none,stroke:#000,stroke-width:2px;
    class SP,AP,MP,EP,TP code;
```
*Diagram 2: Settings Management Data Flow linking `SettingsPage.tsx` to backend management routes and configuration modals.*

### Subsystem Tabs

- **Account Tab**: Manages local single-user password rotation by submitting a PUT request to `/api/user/password` with validation for a minimum length of 8 characters [web/src/pages/SettingsPage.tsx:108-137]().
- **Models Tab**: Interacts with `api.getModelConfigs()` and `api.getSupportedModels()` to configure provider API keys, custom base URLs, and custom model endpoints [web/src/pages/SettingsPage.tsx:66-201]().
- **Exchanges Tab**: Manages connection details for CEX and DEX venues (Hyperliquid, Binance, Bybit, OKX, Aster, Lighter) alongside live balance and status polling via `api.getExchangeAccountState()` [web/src/pages/SettingsPage.tsx:75-94]().
- **Telegram Tab**: Controls bot token binding and notification alerts through `TelegramConfigModal` [web/src/pages/SettingsPage.tsx:63-64]().

Sources: `[web/src/pages/SettingsPage.tsx:1-217]()`, `[web/src/types/config.ts:1-152]()`

---

## 3. Top Navigation & Header Bar (`HeaderBar`)

The `HeaderBar` component manages global application layout navigation, checking authentication status, and supporting multi-language states [web/src/components/common/HeaderBar.tsx:10-32]().

### Navigation Routing & Auth Guards

Navigation tabs are configured with explicit authentication requirements (`requiresAuth`) [web/src/components/common/HeaderBar.tsx:95-156](). Clicking a protected tab while unauthenticated triggers the `onLoginRequired` callback instead of navigating [web/src/components/common/HeaderBar.tsx:158-169](). 

The active page is resolved via `getCurrentPageForPath(location.pathname)` from `web/src/router/paths.ts` [web/src/components/common/HeaderBar.tsx:39-40]().

Sources: `[web/src/components/common/HeaderBar.tsx:1-183]()`

---

## 4. Initial Setup & Onboarding (`SetupPage`)

The `SetupPage` component handles first-time account initialization for single-user self-hosted deployments [web/src/components/modals/SetupPage.tsx:49-84]().

### Security Cleanup & Registration Flow

Upon mounting, `SetupPage` clears stale local storage items (`auth_token`, `auth_user`, `user_id`, beginner onboarding flags) to ensure a clean slate [web/src/components/modals/SetupPage.tsx:58-65](). Form submission enforces password length checks and calls `register(email, password, undefined, 'beginner')` via `AuthContext` [web/src/components/modals/SetupPage.tsx:69-78](). Upon success, system configuration caches are invalidated using `invalidateSystemConfig()` [web/src/components/modals/SetupPage.tsx:80]().

Sources: `[web/src/components/modals/SetupPage.tsx:1-85]()`

---

## 5. Data Center View (`DataPage`)

The `DataPage` component embeds external market signal intelligence directly into the terminal viewport [web/src/pages/DataPage.tsx:4-18]().

```typescript
export function DataPage() {
  const { language } = useLanguage()

  return (
    <div className="w-full h-[calc(100vh-64px)]">
      <iframe
        src="https://vergex.trade/trending"
        title={t('dataCenter', language)}
        className="w-full h-full border-0"
        allow="fullscreen"
        referrerPolicy="strict-origin-when-cross-origin"
      />
    </div>
  )
}
```

It renders a full-height iframe pointing to `https://vergex.trade/trending` with strict origin-when-cross-origin referrer policies and full-screen permissions enabled [web/src/pages/DataPage.tsx:7-16]().

Sources: `[web/src/pages/DataPage.tsx:1-18]()`

---

# Page: Trading System Deep Dive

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

# Page: Decision Cycle Walkthrough

# Decision Cycle Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [api/handler_onboarding.go](api/handler_onboarding.go)
- [api/handler_vergex.go](api/handler_vergex.go)
- [api/launch_preflight.go](api/launch_preflight.go)
- [api/launch_preflight_test.go](api/launch_preflight_test.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_decision.go](trader/auto_trader_decision.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [trader/runtime_health.go](trader/runtime_health.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)

</details>



## Purpose and Scope

This document describes the **AI trading decision cycle** — the core loop that drives all automated trading activity in the NOFX system. The decision cycle is a continuous, repeating process that captures account state, aggregates market data, evaluates trading strategies via an AI model invocation, parses structured decisions, applies safety throttles, executes orders on connected exchanges, and records audit logs and charges.

**Scope**: This page covers the precise execution flow of `AutoTrader.runCycle()` [trader/auto_trader_loop.go:19-179](), including account snapshots, strategy refreshing, AI invocation mechanics, token cost accounting, throttling, and fault tolerance. For related subsystems, see:
- Strategy configuration schemas: [6.2]()
- AI provider integration and prompt generation: [6.3]()
- Risk management and position sizing limits: [6.4]()
- Order execution and position tracking: [6.5]()

## Cycle Execution Flow

The decision cycle is executed inside the `AutoTrader.runCycle()` method [trader/auto_trader_loop.go:19-179]() at intervals defined by `scan_interval_minutes`. Each cycle follows a strict sequence of validation, data collection, AI inference, cost recording, throttling, and execution.

### Main Cycle Flow Diagram

```mermaid
graph TB
    Start["AutoTrader.runCycle()"]
    CheckRunning["Check isRunning flag<br/>trader/auto_trader_loop.go:27-33"]
    ReloadConfig["reloadStrategyConfigIfChanged()<br/>trader/auto_trader_loop.go:35-37"]
    CheckClaw["Check claw402 balance<br/>trader/auto_trader_loop.go:40-42"]
    RiskCheck["Check stopUntil pause<br/>trader/auto_trader_loop.go:51-60"]
    DailyReset["Reset daily P&L if > 24h<br/>trader/auto_trader_loop.go:63-67"]
    BuildContext["buildTradingContext()<br/>trader/auto_trader_loop.go:70-79"]
    SaveEquity["saveEquitySnapshot(ctx)<br/>trader/auto_trader_loop.go:83"]
    CandidateCheck{"Candidate coins > 0?"}
    AIDecision["kernel.GetFullDecisionWithStrategy()<br/>trader/auto_trader_loop.go:113"]
    RecordCharge["store.AICharge().Record()<br/>trader/auto_trader_loop.go:140-158"]
    ErrorHandling{"AI error / Insufficient Funds?"}
    Throttle["tradeThrottleReason()<br/>trader/auto_trader_loop.go:214"]
    ExecuteLoop["executeDecisionWithRecord()<br/>trader/auto_trader_loop.go:240-264"]
    SaveRecord["saveDecision(record)<br/>trader/auto_trader_loop.go:266"]

    Start --> CheckRunning
    CheckRunning -->|"running"| ReloadConfig
    ReloadConfig --> CheckClaw
    CheckClaw --> RiskCheck
    RiskCheck -->|"passed"| DailyReset
    DailyReset --> BuildContext
    BuildContext --> SaveEquity
    SaveEquity --> CandidateCheck
    CandidateCheck -->|"no"| SaveRecord
    CandidateCheck -->|"yes"| AIDecision
    AIDecision --> RecordCharge
    RecordCharge --> ErrorHandling
    ErrorHandling -->|"error"| SaveRecord
    ErrorHandling -->|"success"| Throttle
    Throttle --> ExecuteLoop
    ExecuteLoop --> SaveRecord
```

**Code Entity Mapping**:
- `AutoTrader.runCycle()`: Primary trading loop implementation [trader/auto_trader_loop.go:19-179]()
- `AutoTrader.reloadStrategyConfigIfChanged()`: Dynamic strategy parameter hot-reloading [trader/auto_trader_loop.go:35-37]()
- `AutoTrader.buildTradingContext()`: Context assembler for market and account data [trader/auto_trader_loop.go:70-79]()
- `kernel.GetFullDecisionWithStrategy()`: Strategy engine prompt construction and AI client dispatch [trader/auto_trader_loop.go:113]()
- `store.AIChargeStore`: Cost tracking and USDC micro-billing recorder [store/ai_charge.go:96-125]()

**Sources**: [trader/auto_trader_loop.go:19-179](), [store/ai_charge.go:96-125]()

---

## Step-by-Step Cycle Walkthrough

### 1. Preflight and Health Validation

At the start of every cycle, `AutoTrader` validates runtime health and preconditions:
- **Running State Check**: Verifies `at.isRunning` via `at.isRunningMutex` [trader/auto_trader_loop.go:27-33](). If stopped, the cycle aborts immediately.
- **Config Hot-Reload**: Calls `at.reloadStrategyConfigIfChanged()` to ingest any runtime configuration modifications made in the frontend Strategy Studio [trader/auto_trader_loop.go:35-37]().
- **Claw402 Balance Verification**: If the model utilizes the `claw402` payment protocol (`store.IsClaw402Config`), every 10 cycles (`callCount % 10 == 0`) trigger an automated USDC balance check against the Base network wallet [trader/auto_trader_loop.go:40-42]().
- **Risk Pause Verification**: Checks if `time.Now().Before(at.stopUntil)`. If an automated drawdown breaker or risk control module has paused trading, the cycle logs the remaining duration, updates the decision record status to failed, and returns early [trader/auto_trader_loop.go:51-60]().
- **Daily P&L Reset**: Tracks `time.Since(at.lastResetTime) > 24*time.Hour` to zero out `at.dailyPnL` [trader/auto_trader_loop.go:63-67]().

**Sources**: [trader/auto_trader_loop.go:27-67]()

### 2. Context Building and Equity Snapshot

Once preconditions are cleared, the system constructs the analytical payload:
- **Trading Context Assembly**: `at.buildTradingContext()` queries exchange adapters and market aggregators to populate `kernel.Context` [kernel/engine.go:95-116](). This includes `AccountInfo` (total equity, available balance, unrealized PnL), `Positions` (active open positions with leverage and liquidation prices), and `CandidateCoins` (filtered symbols sourced from AI500, OI ranking, or Vergex direction boards) [kernel/engine.go:44-59]().
- **Independent Equity Persistence**: `at.saveEquitySnapshot(ctx)` records an independent equity point in the database [trader/auto_trader_loop.go:83](). This is decoupled from AI decision success to ensure continuous performance curve plotting even during upstream LLM outages.
- **Candidate Validation**: If `len(ctx.CandidateCoins) == 0`, the cycle logs an informational notice, records a skipped decision state, and returns without invoking the AI model [trader/auto_trader_loop.go:85-101]().

**Sources**: [trader/auto_trader_loop.go:70-101](), [kernel/engine.go:44-116]()

### 3. Strategy Evaluation and AI Invocation

When candidates are available, the cycle invokes the AI subsystem:
- **Prompt Kernel Execution**: `kernel.GetFullDecisionWithStrategy(ctx, at.mcpClient, at.strategyEngine, "balanced")` formats the system prompt, embeds the trading data dictionary, injects technical indicators, and calls the registered `AIClient` [trader/auto_trader_loop.go:113]().
- **Duration Tracking**: Measures and records `AIRequestDurationMs` on the audit record [trader/auto_trader_loop.go:115-120]().
- **Raw Artifact Preservation**: Saves `SystemPrompt`, `UserPrompt`, `CoTTrace` (Chain of Thought), and `RawResponse` to the decision record for inspection and auditing [trader/auto_trader_loop.go:123-132]().

**Sources**: [trader/auto_trader_loop.go:113-132]()

### 4. Cost Accounting and AI Charge Recording

Every AI invocation incurs inference costs which are tracked persistently:
- **Token & Cost Ledger**: Regardless of whether the AI returns a trading signal or a hold instruction, `store.AIChargeStore` records the call cost [trader/auto_trader_loop.go:140-158]().
- **Settlement Integration**: For x402-metered gateways (like `claw402`), the client checks `LastCallCostUSD()` to record the exact settled amount [mcp/payment/claw402.go:93-109](). For native providers, it falls back to static model pricing via `store.GetModelPrice()` [store/ai_charge.go:37-42]().

```mermaid
graph LR
    AI["AI Call Executed"] --> CheckClient{"Implements<br/>LastCallCostUSD()?"}
    CheckClient -->|"yes"| GetActual["GetActualSettledCost()<br/>mcp/payment/claw402.go:93"]
    CheckClient -->|"no"| GetModelPrice["GetModelPrice(model)<br/>store/ai_charge.go:37"]
    GetActual --> RecordCost["store.AICharge().RecordWithCost()<br/>store/ai_charge.go:117"]
    GetModelPrice --> RecordCost
    RecordCost --> DB[(ai_charges table)]
```

**Sources**: [trader/auto_trader_loop.go:140-158](), [mcp/payment/claw402.go:93-109](), [store/ai_charge.go:37-125]()

### 5. Fault Tolerance and Safe Mode Transition

If the AI call returns an error:
- **Consecutive Failure Counter**: Increments `at.consecutiveAIFailures` [trader/auto_trader_loop.go:161]().
- **Payment Interception**: Type-asserts errors against `payment.ErrInsufficientFunds`. If detected, `at.markAIWalletEmptyFromPayment()` flags the trader's wallet as depleted [trader/auto_trader_loop.go:168-175]().
- **Safe Mode Tripwire**: When `at.consecutiveAIFailures >= 3`, the trader trips `SafeMode`, suspending new position opens until manual intervention or recovery [trader/auto_trader_loop.go:178-181]().

**Sources**: [trader/auto_trader_loop.go:160-181]()

---

## Data Flow & Entity Mapping

The following diagram maps the logical decision cycle steps to their underlying Go code entities and database tables.

```mermaid
graph TB
    subgraph "Execution Loop"
        AC["AutoTrader.runCycle()<br/>trader/auto_trader_loop.go:19"]
    end

    subgraph "Context & Strategy Engine"
        BC["AutoTrader.buildTradingContext()<br/>trader/auto_trader_loop.go:70"]
        KE["kernel.GetFullDecisionWithStrategy()<br/>kernel/engine.go:113"]
    end

    subgraph "Client & Payment Layer"
        MCP["mcp.AIClient<br/>mcp/client.go:69"]
        CL402["payment.Claw402Client<br/>mcp/payment/claw402.go:85"]
    end

    subgraph "Storage Layer"
        Store["store.Store"]
        DR["store.DecisionRecord"]
        AI["store.AICharge"]
    end

    AC --> BC
    BC --> KE
    KE --> MCP
    MCP --> CL402
    AC --> AI
    AC --> DR
    AI --> Store
    DR --> Store
```

**Sources**: [trader/auto_trader_loop.go:19](), [trader/auto_trader_loop.go:70](), [mcp/client.go:69](), [mcp/payment/claw402.go:85](), [store/ai_charge.go:10]().

---

## Summary of Decision Cycle Outcomes

| Outcome | Trigger Condition | System Action |
|---|---|---|
| **Skipped (Stopped)** | `isRunning == false` | Aborts cycle immediately [trader/auto_trader_loop.go:27-33]() |
| **Skipped (Paused)** | `time.Now().Before(stopUntil)` | Bypasses AI call, records paused status [trader/auto_trader_loop.go:51-60]() |
| **Skipped (No Candidates)** | `len(CandidateCoins) == 0` | Saves equity snapshot and skips inference [trader/auto_trader_loop.go:85-101]() |
| **Executed (Success)** | Valid JSON decision parsed | Applies throttling, executes orders, records audit log [trader/auto_trader_loop.go:113-266]() |
| **Failed (AI Error)** | API timeout, 5xx, or JSON parse error | Increments failure count; trips Safe Mode at 3 consecutive errors [trader/auto_trader_loop.go:160-181]() |

**Sources**: [trader/auto_trader_loop.go:27-266]()

---

# Page: Strategy Configuration System

# Strategy Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [api/strategy.go](api/strategy.go)
- [docs/architecture/STRATEGY_MODULE.md](docs/architecture/STRATEGY_MODULE.md)
- [docs/architecture/STRATEGY_MODULE.zh-CN.md](docs/architecture/STRATEGY_MODULE.zh-CN.md)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [store/ai_model.go](store/ai_model.go)
- [store/strategy.go](store/strategy.go)
- [store/strategy_schema_test.go](store/strategy_schema_test.go)
- [store/user.go](store/user.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [web/src/components/trader/TraderConfigModal.tsx](web/src/components/trader/TraderConfigModal.tsx)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope

The Strategy Configuration System defines how trading bots select candidate coins, fetch market indicators, enforce risk controls, and customize AI decision-making prompts. Each trader instance is associated with exactly one strategy, which is stored as a JSON configuration in the database and loaded into the `StrategyEngine` at runtime. Strategies can be created, updated, duplicated, and activated through the API, providing a flexible framework for experimenting with different trading approaches without modifying code.

For information about how AI models make decisions using strategy context, see [AI Model Integration](#6.3). For risk management enforcement during trade execution, see [Risk Management](#6.4). For the complete trading cycle that uses strategies, see [Decision Cycle Walkthrough](#6.1).

Sources: `[api/strategy.go:102-147]()`, `[api/strategy.go:183-264]()`, `[web/src/pages/StrategyStudioPage.tsx:156-201]()`, `[docs/architecture/STRATEGY_MODULE.md:14-71]()`

---

## Strategy Configuration Architecture

### Strategy Configuration Data Flow

```mermaid
graph TB
    subgraph "Frontend - Strategy Studio"
        StrategyStudioPage["StrategyStudioPage<br/>web/src/pages/StrategyStudioPage.tsx"]
        ProfileSelector["ProfileSelector<br/>(careful/balanced/active)"]
        IndicatorEditor["IndicatorEditor"]
    end
    
    subgraph "API Layer - Strategy Endpoints"
        GetStrategies["/api/strategies<br/>GET handleGetStrategies"]
        CreateStrategy["/api/strategies<br/>POST handleCreateStrategy"]
        UpdateStrategy["/api/strategies/:id<br/>PUT handleUpdateStrategy"]
        EstimateTokens["/api/strategies/estimate-tokens<br/>POST handleEstimateTokens"]
    end
    
    subgraph "Database Layer"
        StrategyTable["strategies table<br/>store.Strategy"]
        TraderTable["traders table<br/>store.Trader"]
    end
    
    subgraph "Runtime System"
        TraderManager["TraderManager<br/>manager/trader_manager.go"]
        AutoTrader["AutoTrader<br/>trader/auto_trader.go"]
        StrategyEngine["StrategyEngine<br/>kernel/engine.go"]
        StrategyConfigStruct["StrategyConfig<br/>store.StrategyConfig"]
    end
    
    StrategyStudioPage --> GetStrategies
    StrategyStudioPage --> CreateStrategy
    StrategyStudioPage --> UpdateStrategy
    StrategyStudioPage --> EstimateTokens
    
    CreateStrategy --> StrategyTable
    UpdateStrategy --> StrategyTable
    
    TraderManager -->|"Load"| StrategyTable
    TraderManager -->|"NewAutoTrader"| AutoTrader
    
    AutoTrader -->|"NewStrategyEngine"| StrategyEngine
    StrategyConfigStruct --> StrategyEngine
    
    StrategyEngine -->|"GetCandidateCoins"| StrategyConfigStruct
    StrategyEngine -->|"BuildSystemPrompt"| StrategyConfigStruct
```

Sources: `[api/strategy.go:102-147]()`, `[api/strategy.go:183-264]()`, `[web/src/pages/StrategyStudioPage.tsx:156-201]()`, `[docs/architecture/STRATEGY_MODULE.md:14-71]()`

---

## Strategy Configuration JSON Structure

The strategy configuration is stored as a JSON blob in the database (`strategies.config` column) and deserialized into the `store.StrategyConfig` struct at runtime. The configuration consists of sections controlling data sources, risk, and prompt engineering.

### Core Structure

| Section | Type | Purpose |
|---------|------|---------|
| `strategy_type` | String | Strategy mode: "ai_trading" or "grid_trading" | `[web/src/types/strategy.ts:43]()` |
| `language` | String | UI/prompt language: "zh" or "en" | `[web/src/types/strategy.ts:46]()` |
| `coin_source` | Object | Defines which coins are candidates for trading | `[web/src/types/strategy.ts:50]()` |
| `indicators` | Object | Controls which market data indicators to fetch | `[web/src/types/strategy.ts:51]()` |
| `risk_control` | Object | Enforces position limits and leverage caps | `[web/src/types/strategy.ts:53]()` |
| `prompt_sections` | Object | Customizable system prompt sections | `[web/src/types/strategy.ts:54]()` |
| `grid_config` | Object | Parameters for Grid trading mode | `[web/src/types/strategy.ts:56]()` |

### StrategyConfig Object Model

```mermaid
classDiagram
    class StrategyConfig {
        +String StrategyType
        +String Language
        +CoinSourceConfig CoinSource
        +IndicatorConfig Indicators
        +RiskControlConfig RiskControl
        +PromptSectionsConfig PromptSections
        +GridStrategyConfig GridConfig
    }
    
    class CoinSourceConfig {
        +String SourceType
        +Array~String~ StaticCoins
        +Boolean UseAI500
        +Integer AI500Limit
        +Boolean UseOITop
        +String VergexMarketType
    }
    
    class IndicatorConfig {
        +KlineConfig Klines
        +Boolean EnableRawKlines
        +Boolean EnableEMA
        +String NofxOSAPIKey
        +Boolean EnableQuantData
    }
    
    class RiskControlConfig {
        +Integer MaxPositions
        +Integer BTCETHMaxLeverage
        +Integer AltcoinMaxLeverage
        +Float BTCETHMaxPositionValueRatio
    }
    
    StrategyConfig *-- CoinSourceConfig
    StrategyConfig *-- IndicatorConfig
    StrategyConfig *-- RiskControlConfig
```

Sources: `[web/src/types/strategy.ts:41-58]()`, `[web/src/types/strategy.ts:107-128]()`, `[web/src/types/strategy.ts:130-172]`, `[web/src/types/strategy.ts:194-212]()`

---

## Coin Source Configuration

The `coin_source` section determines which symbols are eligible for trading. The system supports dynamic ranking sources and manual lists.

### Source Types

| Type | Description | Configuration Fields |
|------|-------------|---------------------|
| `static` | User-specified list | `static_coins: ["BTCUSDT", ...]` `[web/src/types/strategy.ts:109]()` |
| `ai500` | AI-powered coin ranking from NofxOS | `use_ai500: true`, `ai500_limit` `[web/src/types/strategy.ts:111-112]()` |
| `oi_top` | Open interest increase ranking | `use_oi_top: true`, `oi_top_limit` `[web/src/types/strategy.ts:113-114]()` |
| `vergex_signal` | Claw402 Vergex signal board | `vergex_limit`, `vergex_market_type` `[web/src/types/strategy.ts:123-125]()` |
| `hyper_rank` | Hyperliquid DEX gainers/losers | `hyper_rank_category`, `hyper_rank_direction` `[web/src/types/strategy.ts:120-121]()` |

### Asset Normalization
The backend `NormalizeProductSchema` ensures that user-facing labels emitted by LLMs or manual entry (e.g., "AI500") are mapped to exact internal enum values like `ai500` `[store/strategy.go:186-196]()`. It also normalizes symbol names for cross-market consistency `[store/strategy.go:191-192]()`.

Sources: `[store/strategy.go:186-196]()`, `[web/src/types/strategy.ts:107-128]()`, `[docs/architecture/STRATEGY_MODULE.md:75-159]()`

---

## Indicator Configuration

The `indicators` section controls market data fetching. A critical component is the **NofxOS API Key**, which enables advanced quantitative data `[api/strategy.go:29-33]()`.

### K-line & Timeframes
Strategies support multi-timeframe analysis. The system allows selecting up to 4 timeframes (e.g., 5m, 15m, 1h, 4h) to provide context to the AI `[store/strategy.go:17]()`.

| Field | Purpose | Enforcement |
|-------|---------|-------------|
| `primary_timeframe` | Main signal timeframe | Required `[web/src/types/strategy.ts:175]()` |
| `selected_timeframes` | All timeframes sent to AI | Max 4 `[store/strategy.go:111-113]()` |
| `primary_count` | Number of candles per TF | 10-30 `[store/strategy.go:18-19]()` |

### Data Indicators
- **Technical**: EMA, MACD, RSI, ATR, Bollinger Bands `[web/src/types/strategy.ts:135-140]()`.
- **On-chain/Market**: Open Interest, Funding Rate `[web/src/types/strategy.ts:141-142]()`.
- **NofxOS Advanced**: Quant Data (Netflow), OI Ranking, Price Ranking `[web/src/types/strategy.ts:154-171]()`.

Sources: `[store/strategy.go:17-19]`, `[store/strategy.go:111-113]()`, `[web/src/types/strategy.ts:130-172]()`, `[docs/architecture/STRATEGY_MODULE.md:222-231]()`

---

## Risk Control Configuration

Risk controls are divided into **CODE ENFORCED** (hard limits) and **AI GUIDED** (parameters sent to AI as instructions).

### Hard Limits (Code Enforced)
- **Max Positions**: The system clamps this to a maximum of 8 concurrent positions `[store/strategy.go:16]()`, `[store/strategy.go:119-121]()`.
- **Position Value Ratio**: Controls the maximum notional value of a position relative to account equity. Clamped between 0.5 and 10.0 `[store/strategy.go:23-24]()`, `[store/strategy.go:137-143]()`.
- **Min Position Size**: Minimum USDT value required to open an order. Clamped between 10.0 and 1000.0 `[store/strategy.go:29-30]()`, `[store/strategy.go:172-177]()`.

### AI Guidance
- **Leverage Caps**: Suggested maximum leverage. BTC/ETH is capped at 20x; Altcoins are capped at 20x `[store/strategy.go:21-22]()`, `[store/strategy.go:124-135]()`.
- **Min Confidence**: The AI must report a confidence score above this threshold (clamped 50-100) to execute a trade `[store/strategy.go:31-32]()`, `[store/strategy.go:178-183]()`.

Sources: `[store/strategy.go:13-33]()`, `[store/strategy.go:116-184]()`, `[web/src/types/strategy.ts:194-212]()`

---

## Token Estimation & Clamping

To prevent "token explosion" in AI requests which could exceed model context limits, the system implements strict clamping and estimation.

### Clamping Logic `[store/strategy.go:77-184]()`
The `ClampLimits()` function is called before AI analysis or storage to ensure:
- Candidate coins per source ≤ 10 `[store/strategy.go:15]()`
- Concurrent positions ≤ 8 `[store/strategy.go:16]()`, `[store/strategy.go:119-121]()`
- Timeframes ≤ 4 `[store/strategy.go:17]()`, `[store/strategy.go:111-113]()`
- K-line count ≤ 30 `[store/strategy.go:19]`, `[store/strategy.go:103-105]()`

### Token Estimate API
The `/api/strategies/estimate-tokens` endpoint calculates the expected token usage based on the strategy configuration `[api/strategy.go:49-61]()`. This allows the frontend to warn users if their configuration will result in excessively large prompts.

Sources: `[store/strategy.go:13-33]()`, `[api/strategy.go:49-61]()`, `[store/strategy.go:77-184]()`

---

## Strategy Management & Migration

### Default Configurations
The backend provides localized default configurations (English/Chinese) via `GetDefaultStrategyConfig(lang)` `[api/strategy.go:210]()`. When a user registers, the system initializes a default "NOFX Claw402 Auto Strategy" preset `[api/handler_user_default_strategy_test.go:46-49]()`.

### Legacy Migration (`MigrateLegacyAutopilotRiskDefaults`)
Strategies saved by older releases are automatically upgraded via `MigrateLegacyAutopilotRiskDefaults(config)` `[store/strategy.go:45-70]()`. Because trader deletion intentionally retains strategy records, newly created traders bound to stale configurations are automatically migrated to the 8-position Autopilot book with standardized position ratios `[store/strategy.go:41-70]`, `[store/strategy.go:66-68]()`.

### Profile-Based Configuration
The `StrategyStudioPage` provides pre-defined profiles—**Careful**, **Balanced**, and **Active**—which automatically adjust `max_positions`, `leverage`, `confidence`, and `timeframe` to match the user's risk appetite `[web/src/pages/StrategyStudioPage.tsx:93-146]()`.

### Visibility and Public Market
Strategies have two visibility flags:
1. `is_public`: Whether the strategy appears in the global strategy marketplace `[api/strategy.go:44]()`, `[api/strategy.go:195]()`.
2. `config_visible`: Whether the internal configuration parameters are visible to other users `[api/strategy.go:45]`, `[api/strategy.go:196]()`.

Sources: `[api/strategy.go:44-46]()`, `[api/strategy.go:183-225]`, `[store/strategy.go:41-70]()`, `[web/src/pages/StrategyStudioPage.tsx:93-146]`, `[api/handler_user_default_strategy_test.go:46-68]()`

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of how NOFX integrates with external AI language models to generate autonomous trading decisions. The system utilizes a provider-agnostic architecture [mcp/client.go:69-96]() managed through the Model Context Protocol (`mcp`) package [mcp/client.go:1-12](), allowing traders to swap between native API providers and decentralized payment protocols seamlessly.

NOFX handles everything from dynamic prompt construction and context guarding to structured decision parsing and metered pay-per-call AI billing via x402 USDC protocols [mcp/payment/claw402.go:82-90](). Because this is a parent page, it introduces each sub-topic briefly; detailed technical implementations are covered in the respective child pages.

For comprehensive details, refer to the following child pages:
- [Supported AI Providers](#6.3.1) — DeepSeek, OpenAI, Claude, Qwen, Gemini, Grok, Kimi, MiniMax, custom endpoints, and registration inside `mcp/provider`.
- [Prompt Engineering & Context Building](#6.3.2) — `BuildSystemPrompt`, Vergex/autopilot prompt variants, data dictionary embedding, token estimation, and context guards.
- [Decision Parsing & Validation](#6.3.3) — Parsing AI JSON responses into `Decision` objects, schema validation, signal policies, and failure handling.
- [Claw402 & x402 Metered Payments](#6.3.4) — Pay-as-you-go AI inference over x402 with USDC on Base: EIP-712 signing, 402 interception, wallet balance checks, and `ai_charge` accounting.

---

## AI Model Architecture & Decision Flow

The AI integration layer connects market telemetry and strategy definitions to external large language models. During each decision cycle [trader/auto_trader_loop.go:18-20](), the trading engine invokes strategy evaluation methods which query the active `mcp.AIClient` implementation [trader/auto_trader_loop.go:111-114]().

### Diagram: AI Integration Topology

```mermaid
graph TB
    subgraph "Execution Layer"
        A["AutoTrader.runCycle"] --> B["kernel.GetFullDecisionWithStrategy"]
    end

    subgraph "Client Abstraction Layer"
        B --> C["mcp.AIClient"]
        C --> D["payment.Claw402Client"]
        C --> E["mcp.Client"]
    end

    subgraph "Provider Layer"
        D --> F["claw402.ai API Gateway"]
        E --> G["DeepSeek / OpenAI / Custom endpoints"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Sources:** [trader/auto_trader_loop.go:18-114](), [mcp/client.go:69-96](), [mcp/payment/claw402.go:82-90]()

---

## Supported AI Providers & Registration

NOFX supports a broad spectrum of foundation models and custom OpenAI-compatible endpoints [mcp/client.go:159-174](). Providers register themselves upon initialization [mcp/payment/claw402.go:76-80](), exposing uniform configuration schemas through the API server [api/handler_ai_model.go:19-39]().

For deep dives into provider registration, model constants, and API key management, see [Supported AI Providers](#6.3.1).

**Sources:** [mcp/payment/claw402.go:76-80](), [api/handler_ai_model.go:19-39](), [web/src/components/trader/model-constants.ts:46-129]()

---

## Prompt Engineering & Context Building

The kernel translates raw market data, indicators, account equity, and strategy configurations into structured prompts [trader/auto_trader_loop.go:70-70](). Token estimation and context safety checks prevent oversized payloads from triggering upstream gateway errors.

For details on system prompt generation (`BuildSystemPrompt`), Vergex/autopilot prompt variants, and token constraints, see [Prompt Engineering & Context Building](#6.3.2).

**Sources:** [trader/auto_trader_loop.go:70-79](), [mcp/client.go:231-235]()

---

## Decision Parsing & Validation

Raw text responses returned by AI models are parsed into strongly-typed `Decision` objects [trader/auto_trader_loop.go:113-114](). The validation pipeline enforces signal policies, checks numerical boundaries, and routes malformed payloads through retry or fallback safety handlers.

For details on JSON schema enforcement, parsing logic, and failure handling, see [Decision Parsing & Validation](#6.3.3).

**Sources:** [trader/auto_trader_loop.go:113-132]()

---

## Claw402 & x402 Metered Payments

For users opting out of individual API subscriptions, NOFX integrates with the `Claw402Client` to execute pay-as-you-go AI inference over the x402 v2 protocol using USDC on Base [mcp/payment/claw402.go:82-90](). The client intercepts `402 Payment Required` responses, signs EIP-712 authorization payloads [mcp/payment/x402.go:184-204](), and records usage via the `AIChargeStore` [store/ai_charge.go:110-125]().

### Diagram: x402 Payment and Inference Flow

```mermaid
sequenceDiagram
    participant AT as "AutoTrader.runCycle"
    participant C402 as "payment.Claw402Client"
    participant X402 as "payment.X402CallStream"
    participant API as "claw402.ai API Gateway"

    AT->>C402: "Call(systemPrompt, userPrompt)"
    C402->>C402: "preflightBalance()"
    C402->>X402: "X402CallStream()"
    X402->>API: "Initial Request (No Auth)"
    API-->>X402: "402 Payment Required + Header"
    X402->>C402: "signPayment(paymentHeaderB64)"
    C402-->>X402: "EIP-712 Signature"
    X402->>API: "Retry with X-Payment Header"
    API-->>AT: "200 OK + AI Response"
```

For complete details on wallet balance preflights, EIP-712 transaction signing, and cost accounting, see [Claw402 & x402 Metered Payments](#6.3.4).

**Sources:** [mcp/payment/claw402.go:184-189](), [mcp/payment/x402.go:61-123](), [store/ai_charge.go:110-125]()

---

# Page: Supported AI Providers

# Supported AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/config.go](mcp/config.go)
- [mcp/context_guard.go](mcp/context_guard.go)
- [mcp/context_guard_test.go](mcp/context_guard_test.go)
- [mcp/logger.go](mcp/logger.go)
- [mcp/options.go](mcp/options.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [mcp/provider/minimax.go](mcp/provider/minimax.go)
- [mcp/providers.go](mcp/providers.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



## Purpose and Scope

This page documents the AI providers and models supported by NOFX, including DeepSeek, OpenAI, Claude, Qwen, Gemini, Grok, Kimi, MiniMax, and custom endpoints. It covers provider registration within the `mcp/provider` package, the underlying Model Context Protocol (`mcp`) architecture, and decentralized pay-as-you-go inference via the `claw402` and `x402` payment protocols.

---

## Provider Architecture & Registration

NOFX abstracts AI interactions through the `mcp` package and delegates provider implementations to the `mcp/provider` package [mcp/payment/claw402.go:11-12](), [mcp/provider/gemini.go:1-6](). Providers register themselves using an initialization pattern (`init()`) that maps provider keys to client option constructors.

**Diagram: Provider Registration and Client Initialization Topology**

```mermaid
graph TB
    subgraph "Registry_Space"
        Register["mcp.RegisterProvider<br/>(mcp/providers.go)"]
        ClawInit["init() in claw402.go<br/>(mcp/payment/claw402.go)"]
        GeminiInit["init() in gemini.go<br/>(mcp/provider/gemini.go)"]
    end

    subgraph "Execution_Space"
        NewClient["mcp.NewClient()<br/>(mcp/client.go)"]
        Config["mcp.Config<br/>(mcp/config.go)"]
        ClientStruct["mcp.Client<br/>(mcp/client.go)"]
        Hooks["mcp.ClientHooks Interface<br/>(mcp/client.go)"]
    end

    ClawInit -->|"Registers claw402"| Register
    GeminiInit -->|"Registers gemini"| Register
    NewClient -->|"Reads"| Config
    NewClient -->|"Instantiates"| ClientStruct
    ClientStruct -->|"Binds Hooks"| Hooks
```

**Sources:** [mcp/client.go:69-157](), [mcp/payment/claw402.go:76-80](), [mcp/provider/gemini.go:14-18](), [mcp/config.go:13-38]()

---

## Supported Standard Providers & Models

Standard providers adhere to OpenAI-compatible chat completion formats and accept static API keys configured via the frontend [web/src/components/trader/ModelConfigModal.tsx:33-100]() or backend configuration [api/handler_ai_model.go:121-180]().

| Provider Name | Default Model | Base URL / Endpoint Reference |
|---------------|---------------|-------------------------------|
| **DeepSeek** | `deepseek-chat` | `https://api.deepseek.com` |
| **Qwen** | `qwen3-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| **OpenAI** | `gpt-5.2` | `https://api.openai.com/v1` |
| **Claude** | `claude-opus-4-6` | `https://api.anthropic.com/v1` |
| **Gemini** | `gemini-3.1-pro` | `https://generativelanguage.googleapis.com/v1beta/openai` [mcp/provider/gemini.go:10-11]() |
| **Grok** | `grok-beta` | `https://api.x.ai/v1` |
| **Kimi** | `kimi-k1.5` | `https://api.moonshot.cn/v1` |
| **MiniMax** | `MiniMax-M2.7` | `https://api.minimax.io/v1` |

**Sources:** [mcp/provider/gemini.go:9-12](), [web/src/components/trader/ModelConfigModal.tsx:33-100](), [web/src/components/common/ModelIcons.tsx:8-19]()

---

## Claw402 & x402 Metered Payments

For pay-as-you-go inference without static subscription keys, NOFX integrates with `claw402` using the `x402` v2 USDC payment protocol on Base [mcp/payment/claw402.go:82-89](), [mcp/payment/x402.go:131-137](). The client signs an EIP-712 `TransferWithAuthorization` payload using an agent EVM private key [mcp/payment/x402.go:182-204]().

**Diagram: AI Decision Cycle & x402 Execution Flow**

```mermaid
sequenceDiagram
    participant AutoTrader as AutoTrader<br/>(trader/auto_trader_loop.go)
    participant Kernel as kernel.GetFullDecisionWithStrategy<br/>(kernel/)
    participant Client as mcp.Client<br/>(mcp/client.go)
    participant ClawClient as Claw402Client<br/>(mcp/payment/claw402.go)
    participant Gateway as x402 Payment Gateway

    AutoTrader->>Kernel: Request AI Analysis (ctx)
    Kernel->>Client: CallWithMessages()
    Client->>ClawClient: Call()
    ClawClient->>ClawClient: preflightBalance()
    ClawClient->>Gateway: Initial HTTP POST /api/v1/ai/...
    Gateway-->>ClawClient: 402 Payment Required + Header
    ClawClient->>ClawClient: signPayment() [EIP-712]
    ClawClient->>Gateway: Request + Authorization Header
    Gateway-->>ClawClient: AI Response Stream (SSE)
    ClawClient-->>Client: Result string & usage metrics
    Client-->>AutoTrader: Parsed AI Decision
```

**Key Execution Mechanics:**
- **Preflight Validation:** Before initiating calls, `preflightBalance()` verifies that the configured wallet holds sufficient USDC to cover estimated tokens, applying a safety multiplier (e.g., `4.0x` for reasoner models) [mcp/payment/claw402.go:17-33](), [mcp/payment/claw402.go:185-189]().
- **Cost Accounting:** Token usage is tracked via `TokenUsage` callbacks and recorded in the database through `store.AIChargeStore` [mcp/client.go:44-66](), [store/ai_charge.go:109-125]().

**Sources:** [trader/auto_trader_loop.go:111-158](), [mcp/payment/claw402.go:17-197](), [mcp/payment/x402.go:131-204](), [store/ai_charge.go:109-125]()

---

## Custom Endpoints & Client Configuration

Users can connect to self-hosted models (such as local vLLM, Ollama, or private OpenAI-compatible gateways) by configuring a custom provider [mcp/client.go:16-16]().

### Configuration Parameters
- **API Key:** Passed via Bearer authentication headers [mcp/client.go:223-225]().
- **Base URL:** The target API URL. If the URL string terminates with a `#` character, the client disables automatic appending of `/chat/completions` and submits requests directly to the full URL (`UseFullURL = true`) [mcp/client.go:164-171]().
- **Model Name:** The arbitrary string identifier expected by the upstream server [mcp/client.go:173-174]().

**Sources:** [mcp/client.go:16-19](), [mcp/client.go:159-174](), [mcp/client.go:223-225]()

---

## Security, Encryption, and Safe Model Retrieval

Model configurations—particularly API keys and EVM private keys—undergo strict cryptographic handling:
- **Transport Encryption:** When `TransportEncryption` is active, payloads sent to `handleUpdateModelConfigs` must be encrypted as an RSA-wrapped `EncryptedPayload` [api/handler_ai_model.go:144-179]().
- **Safe Retrieval:** The backend exposes model settings through `SafeModelConfig`, which redacts plaintext secrets while exposing boolean flags (`has_api_key`) and derived balances for Web3 wallets (`BalanceUSDC`) [api/handler_ai_model.go:28-40](), [api/handler_ai_model.go:80-107]().

**Sources:** [api/handler_ai_model.go:28-119](), [api/handler_ai_model.go:144-179]()

---

# Page: Prompt Engineering & Context Building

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

# Page: Decision Parsing & Validation

# Decision Parsing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/decision.go](store/decision.go)
- [store/store.go](store/store.go)
- [trader/auto_trader_orders.go](trader/auto_trader_orders.go)
- [trader/auto_trader_signal_policy.go](trader/auto_trader_signal_policy.go)
- [trader/auto_trader_signal_policy_test.go](trader/auto_trader_signal_policy_test.go)
- [trader/gate/trader_account.go](trader/gate/trader_account.go)
- [trader/hyperliquid/trader_orders.go](trader/hyperliquid/trader_orders.go)
- [web/src/components/common/HyperliquidWalletConnect.test.tsx](web/src/components/common/HyperliquidWalletConnect.test.tsx)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)
- [web/src/lib/hyperliquidWallet.test.ts](web/src/lib/hyperliquidWallet.test.ts)

</details>



## Purpose & Scope

This document describes how AI model responses are parsed, validated, and prepared for execution in the NOFX trading system. After the AI model receives context and prompts (see [Prompt Engineering & Context Building](6.3.2)), it returns a structured response containing trading decisions. This page covers the extraction of decisions from AI responses, schema validation, signal policy enforcement, and the multi-layered risk control checks and throttles that occur before trade execution.

For information about how decisions are executed after validation, see [Order Execution & Recording](6.5). For details on the risk management parameters themselves, see [Risk Management](6.4).

Sources: `[kernel/engine.go:119-151]()`, `[trader/auto_trader_signal_policy.go:120-134]()`

---

## Response Format Overview

The AI model returns responses in a structured format designed to separate reasoning from executable decisions. The system expects a chain-of-thought (`cot_trace`) followed by structured JSON decisions mapping to `kernel.Decision` objects:

```json
{
  "cot_trace": "...Detailed Chain of Thought analysis...",
  "decisions": [
    {
      "symbol": "BTCUSDT",
      "action": "open_long",
      "leverage": 5,
      "position_size_usd": 1000,
      "stop_loss": 62000,
      "take_profit": 68000,
      "confidence": 85,
      "reasoning": "Strong support found at 61.5k with high volume."
    }
  ]
}
```

The system handles both standard trading actions (`open_long`, `open_short`, `close_long`, `close_short`, `hold`, `wait`) and grid-specific actions (`place_buy_limit`, `cancel_order`, etc.).

Sources: `[kernel/engine.go:118-151]()`, `[store/decision.go:81-96]()`

---

## Parsing & Validation Architecture

The data flow from raw AI output to validated executable decisions crosses from natural language token streams into strict Go code entities and policy enforcers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AIResponse["Raw AI Response String<br/>(Markdown/JSON text)"]
        CoT["Chain of Thought<br/>cot_trace field"]
    end

    subgraph "Code Entity Space"
        FullDec["kernel.FullDecision<br/>Struct"]
        DecList["[]kernel.Decision<br/>Parsed Slice"]
        
        subgraph "Validation & Policy Enforcers"
            SignalPolicy["applyVergexSignalPolicy()<br/>trader/auto_trader_signal_policy.go"]
            PriceVal["validateProtectionPrices()<br/>trader/auto_trader_signal_policy.go"]
            Throttle["tradeThrottleReason()<br/>trader/auto_trader_throttle.go"]
        end
        
        Execute["AutoTrader.executeDecisionWithRecord()<br/>trader/auto_trader_orders.go"]
    end

    AIResponse -->|"json.Unmarshal"| FullDec
    FullDec -->|"Extract decisions"| DecList
    
    DecList --> SignalPolicy
    SignalPolicy --> PriceVal
    PriceVal --> Throttle
    Throttle -->|"Validated Decisions"| Execute

    style AIResponse stroke-dasharray: 5 5
    style CoT stroke-dasharray: 5 5
```

Sources: `[kernel/engine.go:143-151]`, `[trader/auto_trader_signal_policy.go:120-134]`, `[trader/auto_trader_orders.go:27-49]()`

---

## Decision Schema & Field Validations

The `kernel.Decision` struct defines the parsed contract between the AI output schema and the execution engine.

| Field | Type | Description | Actions Used In |
|-------|------|-------------|-----------------|
| `symbol` | string | Normalized trading pair identifier | All |
| `action` | string | Action name (`open_long`, `open_short`, `close_long`, `close_short`, `hold`, `wait`) | All |
| `leverage` | int | Account leverage multiplier | Open actions |
| `position_size_usd` | float64 | Target position size in USDT | Open actions |
| `stop_loss` | float64 | Absolute price level for mandatory stop loss | Open actions |
| `take_profit` | float64 | Absolute price level for take profit | Open actions |
| `confidence` | int | Model confidence score (0-100) | Filtering entries |
| `reasoning` | string | Explanatory text logged to storage | All |

### Protection Price Validation
Before an opening decision is executed, `validateProtectionPrices` checks that stop-loss and take-profit prices conform to market rules relative to the current market price and signal policies:

* **Long Positions:** Stop loss must be strictly below the market price; take profit (if not signal-managed) must be above the market price.
* **Short Positions:** Stop loss must be strictly above the market price; take profit (if not signal-managed) must be below the market price.
* **Signal-Managed Mode:** When `usesSignalManagedExit()` is active (e.g. under Vergex signal policies), fixed take-profits must be disabled (`0`).

Sources: `[kernel/engine.go:119-140]`, `[trader/auto_trader_signal_policy.go:29-55]()`

---

## Signal Policy & State Machine Validation

When running strategies backed by external signals (such as the Vergex direction board), `applyVergexSignalPolicy` acts as a strict state machine interceptor on parsed decisions.

```mermaid
graph LR
    ParsedDecs["Parsed Decisions<br/>[]kernel.Decision"]
    CheckPos["Check Existing Positions<br/>ctx.Positions"]
    BoardBias["Verify Board Bias<br/>biasFor(symbol)"]
    
    ParsedDecs --> CheckPos
    CheckPos --> BoardBias
    
    BoardBias -->|Matches Bias| Hold["Force 'hold' / Validated"]
    BoardBias -->|Conflicts / Neutral| Exit["Override to 'close_long'/'close_short'"]
    BoardBias -->|New Open: Matches| Allow["Allow Open Action"]
    BoardBias -->|New Open: Conflicts| Block["Block Entry Decision"]

    style ParsedDecs stroke-dasharray: 3 3
```

Sources: `[trader/auto_trader_signal_policy.go:117-193]()`

---

## Decision Persistence & Database Logging

Every decision cycle is fully persisted for auditing, backtesting, and debugging through `DecisionStore`.

### Data Flow for Monitoring
```mermaid
graph LR
    Engine["AutoTrader<br/>trader/auto_trader.go"]
    Store["store.DecisionRecord<br/>store/decision.go"]
    DB[("PostgreSQL / SQLite<br/>decision_records Table")]
    UI["Frontend: PositionHistory.tsx<br/>web/src/components/"]

    Engine -->|"LogDecision()"| Store
    Store -->|"GORM persistence"| DB
    DB -->|"REST API endpoints"| UI
```

Sources: `[store/decision.go:38-57]`, `[store/decision.go:148-169]()`

---

## Summary of Key Validation Components

| Component | File & Line Reference | Responsibility |
|-----------|-----------------------|----------------|
| `Decision` Struct | `[kernel/engine.go:119-140]()` | Defines the Go schema matching the AI JSON response format. |
| `validateProtectionPrices` | `[trader/auto_trader_signal_policy.go:29-55]()` | Verifies stop-loss and take-profit pricing bounds relative to market prices. |
| `applyVergexSignalPolicy` | `[trader/auto_trader_signal_policy.go:117-193]()` | Enforces external directional signal rules over raw AI decisions. |
| `LogDecision` | `[store/decision.go:148-169]()` | Persists `DecisionRecord` objects including raw responses and execution logs. |

Sources: `[kernel/engine.go:119-140]`, `[trader/auto_trader_signal_policy.go:29-55]`, `[trader/auto_trader_signal_policy.go:117-193]`, `[store/decision.go:148-169]()`

---

# Page: Claw402 & x402 Metered Payments

# Claw402 & x402 Metered Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_cost.go](api/handler_ai_cost.go)
- [api/handler_ai_model.go](api/handler_ai_model.go)
- [api/handler_wallet.go](api/handler_wallet.go)
- [mcp/client.go](mcp/client.go)
- [mcp/client_test.go](mcp/client_test.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/claw402_test.go](mcp/payment/claw402_test.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [mcp/request_builder_test.go](mcp/request_builder_test.go)
- [provider/nofxos/claw402.go](provider/nofxos/claw402.go)
- [provider/nofxos/client.go](provider/nofxos/client.go)
- [store/ai_charge.go](store/ai_charge.go)
- [store/ai_charge_test.go](store/ai_charge_test.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [wallet/balance_cache.go](wallet/balance_cache.go)
- [wallet/usdc.go](wallet/usdc.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



This page details the implementation of Claw402 and the x402 metered payment protocol in NOFX. This subsystem enables pay-as-you-go AI inference using USDC on the Base chain, handling EIP-712 signing, HTTP 402 Payment Required interception, on-chain wallet balance checks, and `ai_charge` accounting.

## Purpose and Scope

NOFX allows traders to consume high-performance LLMs (such as GPT-6, Claude Fable, DeepSeek-V4 Pro, and GLM-5) without managing traditional API accounts or monthly subscription keys. Instead, inference is billed per token via the **x402 v2 protocol** routed through `claw402.ai`. 

The scope of this document covers:
- EIP-712 payment authorization and signing (`mcp/payment/x402.go`, `mcp/payment/claw402.go`)
- HTTP 402 interception and retry state machines (`mcp/payment/x402.go`)
- Base chain USDC balance checks and low-balance event triggers (`wallet/usdc.go`, `trader/auto_trader_loop.go`)
- Cost tracking, token-usage calculations, and database accounting (`store/ai_charge.go`)

---

## Architectural Overview & Data Flow

When an auto-trader executes a decision cycle, the model request is intercepted by the payment layer if configured for Claw402.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Trading Decision Space"]
        AT[trader.AutoTrader.runCycle] -->|Builds Prompt| KE[kernel.GetFullDecisionWithStrategy]
    end

    subgraph CodeEntitySpace["Code Entity Space (mcp/payment)"]
        KE -->|Invokes AI Client| C402[payment.Claw402Client.Call]
        C402 -->|Preflight Check| BCheck[wallet.QueryUSDCBalance]
        C402 -->|HTTP Request| HTTPReq[net/http Client.Do]
        HTTPReq -->|Returns 402 Payment Required| Intercept[payment.DoX402Request]
        Intercept -->|EIP-712 Sign| Sign[payment.SignBasePaymentHeader]
        Sign -->|Sends with Authorization Header| PaidReq[Authenticated HTTP Request]
        PaidReq -->|Success Response + Settled Header| CostExtract[Claw402Client.LastCallCostUSD]
    end

    subgraph PersistenceSpace["Database Persistence Space"]
        CostExtract -->|Record Cost| ACS[store.AIChargeStore.RecordWithCost]
        ACS -->|Persists row| DB[(ai_charges table)]
    end

    style AT fill:#fff,stroke:#000,stroke-width:1px
    style C402 fill:#fff,stroke:#000,stroke-width:1px
    style ACS fill:#fff,stroke:#000,stroke-width:1px
    style DB fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `mcp/payment/claw402.go`, `mcp/payment/x402.go`, `trader/auto_trader_loop.go`, `store/ai_charge.go`*

---

## 1. EIP-712 Payment Authorization & Signing

Payment authorization relies on cryptographic signing of the `TransferWithAuthorization` EIP-712 standard for USDC on Base (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`).

When a request receives an HTTP `402 Payment Required` status, the header contains a Base64-encoded `X402v2PaymentRequired` JSON structure specifying the destination (`payTo`), token asset, required amount, and validity limits (`mcp/payment/x402.go`).

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant C as Claw402Client
    participant GW as Claw402 Gateway
    participant BC as Base Chain (USDC)

    AT->>C: Call(systemPrompt, userPrompt)
    C->>BC: preflightBalance()
    BC-->>C: Returns USDC Balance
    C->>GW: HTTP POST /api/v1/ai/...
    GW-->>C: HTTP 402 Payment Required (X402v2PaymentRequired)
    C->>C: SignBasePaymentHeader (EIP-712)
    C->>GW: HTTP POST with X-402-Payment Header
    GW-->>C: HTTP 200 OK (with X-Claw402-Settled-Usd)
    C-->>AT: Returns LLM Response String
```
*Sources: `mcp/payment/claw402.go`, `mcp/payment/x402.go`, `wallet/usdc.go`*

The client decodes the header and signs the payment payload using the trader's configured EVM private key:
- File & Line References: `mcp/payment/x402.go`, `mcp/payment/claw402.go`
- Key Functions: `SignBasePaymentHeader`, `MakeClaw402SignFunc`, `SignX402Payment`

---

## 2. 402 Interception & Retry State Machine

The x402 transport layer manages automatic retries upon receiving payment challenges or transient gateway errors (`mcp/payment/x402.go`).

| Parameter / Constant | Value | Description |
| :--- | :--- | :--- |
| `X402MaxPaymentRetries` | `5` | Maximum payment/request retry attempts |
| `X402RetryBaseWait` | `3 * time.Second` | Base backoff duration between retry cycles |
| `X402Timeout` | `5 * time.Minute` | HTTP client timeout for large inference responses |
| `X402SettledUSDHeader` | `"X-Claw402-Settled-Usd"` | Response header carrying the final settled cost |

- File & Line References: `mcp/payment/x402.go`
- Key Functions: `doInitialX402Request`, `isRetryableInitialX402Status`, `X402DecodeHeader`

---

## 3. Wallet Balance Checks & Preflight Safety

Before firing inference requests, `Claw402Client` performs a preflight balance check against the Base RPC endpoint (`https://mainnet.base.org`) via raw JSON-RPC `eth_call` for `balanceOf` (`wallet/usdc.go`).

```mermaid
graph TD
    Start([Preflight Check]) --> Query[wallet.QueryUSDCBalance]
    Query --> CheckRPC{RPC Success?}
    CheckRPC -->|No| Err[Return Balance Query Error]
    CheckRPC -->|Yes| Compare{Balance >= Estimated Cost?}
    Compare -->|No| Insufficient[Raise payment.ErrInsufficientFunds]
    Compare -->|Yes| Proceed([Proceed with AI Call])

    style Start fill:#fff,stroke:#000,stroke-width:1px
    style Proceed fill:#fff,stroke:#000,stroke-width:1px
    style Insufficient fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `wallet/usdc.go`, `mcp/payment/claw402.go`*

- **Safety Multipliers**: Reasoner models (e.g., `deepseek-reasoner`) utilize a `preflightReasonerSafetyMultiplier` of `4.0` compared to standard models (`1.5`) due to extended chain-of-thought token generation (`mcp/payment/claw402.go`).
- **Insufficient Funds Handling**: If the wallet balance falls below the threshold, `ErrInsufficientFunds` is raised, triggering safe mode or marking the AI wallet empty in the auto-trader loop (`trader/auto_trader_loop.go`).

---

## 4. `ai_charge` Accounting & Cost Resolution

Every completed AI inference cycle is recorded in the database via `AIChargeStore` (`store/ai_charge.go`).

### Cost Calculation Strategy
1. **Gateway Settled Header**: Non-streaming responses return `X-Claw402-Settled-Usd`.
2. **Token Usage Estimation**: On SSE (Server-Sent Events) streaming responses where headers flush before token counts are finalized, cost is computed via `ComputeUsageCost` using gateway pricing constants (input/output cost per 1M tokens with `uptoSafetyMargin` of `1.15`) (`store/ai_charge.go`).
3. **Fallback Price Catalog**: If neither is present, fallback lookup uses `GetModelPrice` (`store/ai_charge.go`).

- File & Line References: `store/ai_charge.go`, `trader/auto_trader_loop.go`
- Key Structs: `AICharge`, `AIChargeStore`, `TokenUsage` (`mcp/client.go`)

---

## Sources

- `mcp/client.go`
- `mcp/payment/claw402.go`
- `mcp/payment/x402.go`
- `web/src/components/trader/ModelConfigModal.tsx`
- `trader/auto_trader_loop.go`
- `web/src/components/trader/model-constants.ts`
- `store/ai_charge.go`
- `api/handler_ai_model.go`
- `wallet/usdc.go`
- `provider/nofxos/claw402.go`

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/optimize/.gitignore](scripts/optimize/.gitignore)
- [scripts/optimize/extract.py](scripts/optimize/extract.py)
- [scripts/optimize/search.py](scripts/optimize/search.py)
- [scripts/optimize/simulate.py](scripts/optimize/simulate.py)
- [store/strategy_autopilot_migration_test.go](store/strategy_autopilot_migration_test.go)
- [trader/auto_trader_risk.go](trader/auto_trader_risk.go)
- [trader/auto_trader_risk_test.go](trader/auto_trader_risk_test.go)

</details>



**Purpose:** Comprehensive documentation of NOFX's multi-layered risk control system, separating **CODE ENFORCED** safety guarantees from **AI GUIDED** trade parameters. This page provides a high-level parent overview of risk governance; for deep-dive implementations, refer to the child pages:
- Position Sizing & Leverage Limits: [Position Sizing & Leverage Limits](#6.4.1)
- Stop Loss, Take Profit & Drawdown Auto-Close: [Stop Loss, Take Profit & Drawdown Auto-Close](#6.4.2)
- Trade Throttling & Safe Mode: [Trade Throttling & Safe Mode](#6.4.3)

---

## Overview

NOFX implements a strict multi-layered risk management architecture that operates at strategy configuration, decision validation, and live execution run loops. Risk controls are split into hard-coded invariant boundaries (`store.StrategyConfig` validation in `store/strategy.go`) and dynamic parameters fed into the AI decision kernel (`kernel` package). 

### Risk Control Architecture

**Diagram: Multi-Layer Risk Control Flow**

```mermaid
graph TB
    subgraph "StrategyConfigurationLayer"
        STRATEGY["store.StrategyConfig"]
        RISK_CONTROL["RiskControlConfig<br/>BTCETHMaxLeverage<br/>AltcoinMaxLeverage<br/>MaxPositions<br/>MaxPositionValueRatio"]
        CLAMP["store.ClampLimits()"]
    end
    
    subgraph "DecisionCycle"
        CYCLE_START["AutoTrader.runCycle()"]
        BUILD_CTX["buildTradingContext()"]
        AI_DECISION["kernel.GetFullDecisionWithStrategy()"]
        THROTTLE["trader.tradeThrottleReason()"]
    end
    
    subgraph "ExecutionValidation"
        EXEC_START["executeDecisionWithRecord()"]
        CHECK_LEV["enforceLeverageLimit()"]
        CHECK_RATIO["enforcePositionValueRatio()"]
        CHECK_MARGIN["Check required margin"]
        CHECK_DUP["findAnyContextPosition()"]
        EXCHANGE_EXEC["trader.OpenLong/OpenShort()"]
    end
    
    subgraph "ActiveMonitoring"
        DRAWDOWN["startDrawdownMonitor()"]
        PEAK_CACHE["peakPnLCache"]
        EMERGENCY_CLOSE["emergencyClosePosition()"]
    end
    
    STRATEGY --> CLAMP
    CLAMP --> RISK_CONTROL
    
    CYCLE_START --> BUILD_CTX
    BUILD_CTX --> AI_DECISION
    AI_DECISION --> THROTTLE
    
    THROTTLE --> EXEC_START
    
    EXEC_START --> CHECK_LEV
    CHECK_LEV --> CHECK_RATIO
    CHECK_RATIO --> CHECK_MARGIN
    CHECK_MARGIN --> CHECK_DUP
    CHECK_DUP --> EXCHANGE_EXEC
    
    DRAWDOWN --> PEAK_CACHE
    PEAK_CACHE --> EMERGENCY_CLOSE
    
    RISK_CONTROL -.->|"Provides limits"| CHECK_LEV
    RISK_CONTROL -.->|"Provides limits"| CHECK_RATIO
```

Sources: [trader/auto_trader.go:465-663](), [trader/auto_trader_risk.go:13-34](), [trader/auto_trader_throttle.go:78-91](), [store/strategy.go:36-135]()

---

## Strategy-Based Risk Controls & Limits

Risk parameters are configured per-strategy via `store.StrategyConfig`. NOFX enforces code-level bounds to prevent invalid configuration or excessive risk allocation. For example, `MaxPositions` is hard-capped to protect equity from over-allocation [store/strategy.go:16]().

For detailed configuration parameters, leverage clamps per asset class, and sizing validation rules, see [Position Sizing & Leverage Limits](#6.4.1).

Sources: [store/strategy.go:14-33](), [store/strategy_autopilot_migration_test.go:58-69]()

---

## Position Monitoring & Drawdown Protection

The active monitoring subsystem runs continuously to catch runaway drawdowns on open positions. Background workers track peak profits on a price-basis rather than a leveraged-margin basis to prevent volatility from prematurely strangling winning trades [trader/auto_trader_risk.go:13-31]().

For automatic stop-loss/take-profit order placement, trailing peak-giveback thresholds, and emergency exit signals, see [Stop Loss, Take Profit & Drawdown Auto-Close](#6.4.2).

Sources: [trader/auto_trader_risk.go:13-163](), [trader/auto_trader_risk_test.go:5-27]()

---

## Throttling, Churn Prevention & Safe Mode

To prevent account bleed from excessive trading fees and rapid churn, the `AutoTrader` uses a deterministic throttling layer implemented in `trader/auto_trader_throttle.go`. 

For details on minimum hold durations, noise bands, reentry cooldowns, per-cycle/hour entry caps, and automated safe mode after consecutive model failures, see [Trade Throttling & Safe Mode](#6.4.3).

Sources: [trader/auto_trader_throttle.go:12-91](), [scripts/optimize/simulate.py:31-50]()

---

# Page: Position Sizing & Leverage Limits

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

# Page: Stop Loss, Take Profit & Drawdown Auto-Close

# Stop Loss, Take Profit & Drawdown Auto-Close

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/optimize/.gitignore](scripts/optimize/.gitignore)
- [scripts/optimize/extract.py](scripts/optimize/extract.py)
- [scripts/optimize/search.py](scripts/optimize/search.py)
- [scripts/optimize/simulate.py](scripts/optimize/simulate.py)
- [store/position.go](store/position.go)
- [store/position_builder.go](store/position_builder.go)
- [store/position_reconcile.go](store/position_reconcile.go)
- [store/position_reconcile_test.go](store/position_reconcile_test.go)
- [store/strategy_autopilot_migration_test.go](store/strategy_autopilot_migration_test.go)
- [trader/auto_trader_risk.go](trader/auto_trader_risk.go)
- [trader/auto_trader_risk_test.go](trader/auto_trader_risk_test.go)
- [trader/hyperliquid/order_sync.go](trader/hyperliquid/order_sync.go)
- [trader/kucoin/order_sync_test.go](trader/kucoin/order_sync_test.go)
- [web/src/pages/TraderDashboardPage.tsx](web/src/pages/TraderDashboardPage.tsx)
- [web/src/utils/format.ts](web/src/utils/format.ts)

</details>



## Purpose and Scope

This document details how the NOFX trading operating system handles stop-loss (SL), take-profit (TP), and peak-giveback auto-close mechanisms. It covers the lifecycle of risk-mitigation orders, the code-enforced drawdown monitoring system (`trader/auto_trader_risk.go`), position builder and reconciliation workflows (`store/position_builder.go`, `trader/hyperliquid/order_sync.go`), and how strategies validate exit parameters.

For position sizing and leverage restrictions, see [Position Sizing & Leverage Limits](#6.4.1). For entry throttling and safe mode behavior, see [Trade Throttling & Safe Mode](#6.4.3).

---

## Overview & Risk Architecture

Stop-loss and take-profit enforcement in NOFX operates across two layers:

1. **AI-Guided Levels**: The AI decision engine outputs target `StopLoss` and `TakeProfit` price boundaries per position during decision cycles, parsed and validated into `StrategyConfig` structures [store/strategy.go:86-106]().
2. **Code-Enforced Safeguards**: Regardless of AI outputs, background routines and risk engines enforce absolute boundaries, mandatory trailing rules, and price-basis drawdown protection to prevent catastrophic drawdowns [trader/auto_trader_risk.go:13-31]().

Sources: [store/strategy.go:86-106](), [trader/auto_trader_risk.go:13-31]()

---

## SL/TP Lifecycle & Execution Flow

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    state "AIDecision" as AIDecision {
      [*] --> ParseJSON: "AI outputs SL/TP"
      ParseJSON --> ValidateLevels: "ClampLimits()"
    }
    state "ExchangeExecution" as ExchangeExecution {
      CancelOld --> PlaceMarketOrder: "Open Position"
      PlaceMarketOrder --> PlaceConditionalSL: "SetStopLoss()"
      PlaceConditionalSL --> PlaceConditionalTP: "SetTakeProfit()"
    }
    state "MonitoringLoop" as MonitoringLoop {
      Active --> CheckDrawdown: "checkPositionDrawdown()"
      Active --> TrailingAdjust: "Trailing stop update"
    }

    [*] --> AIDecision
    AIDecision --> ExchangeExecution: "Order approved"
    ExchangeExecution --> MonitoringLoop: "Orders active on book"
    MonitoringLoop --> Triggered: "Price hits SL/TP or drawdown giveback"
    Triggered --> PositionClosed: "emergencyClosePosition()"
    PositionClosed --> [*]
```

**Sources:** [trader/auto_trader.go:772](), [trader/auto_trader_risk.go:56-141]()

### Initial Placement Sequence

When an entry signal is validated and executed, the system immediately places protective bracket orders:

```mermaid
sequenceDiagram
    participant AT as "AutoTrader [trader/auto_trader.go]"
    participant AI as "AI Decision Engine [mcp/]"
    participant Trader as "Trader Interface [trader/interface.go]"
    participant Exchange as "Exchange API / DEX"
    
    AI->>AT: "Decision{StopLoss: 95000, TakeProfit: 105000}"
    AT->>Trader: "CancelAllOrders(symbol)"
    Trader->>Exchange: "DELETE /orders (Clear pending)"
    AT->>Trader: "OpenLong(symbol, qty, leverage)"
    Trader->>Exchange: "POST /order (Market fill)"
    Exchange-->>Trader: "Fill confirmed @ 100000"
    AT->>Trader: "SetStopLoss(symbol, side, qty, 95000)"
    Trader->>Exchange: "POST /order (STOP_MARKET)"
    AT->>Trader: "SetTakeProfit(symbol, side, qty, 105000)"
    Trader->>Exchange: "POST /order (TAKE_PROFIT_MARKET)"
```

**Sources:** [trader/auto_trader.go:772](), [trader/interface.go:70-87]()

---

## Peak-Giveback Drawdown Auto-Close Mechanism

In addition to static stop-loss orders, NOFX runs an automated background monitor (`startDrawdownMonitor`) that inspects open positions every minute to protect accumulated unrealized profits [trader/auto_trader_risk.go:34-54]().

### Price-Basis Drawdown Logic

The drawdown engine evaluates price-basis performance rather than leveraged margin-basis performance, ensuring trigger thresholds do not artificially tighten or distort as leverage scales [trader/auto_trader_risk.go:87-96]().

- **Arming Threshold (`drawdownClosePriceGainPct`)**: The monitor arms only once the underlying asset price has moved **+5.0%** in the position's favor [trader/auto_trader_risk.go:18-18]().
- **Giveback Threshold (`drawdownCloseGivebackPct`)**: Once armed, if the position gives back **40.0%** of its peak unrealized profit, an emergency close is triggered [trader/auto_trader_risk.go:19-31]().

```go
func shouldDrawdownClose(pricePnLPct, drawdownPct float64) bool {
	return pricePnLPct > drawdownClosePriceGainPct && drawdownPct >= drawdownCloseGivebackPct
}
```
*Source: [trader/auto_trader_risk.go:29-31]()*

### Drawdown Architecture & Code Entities

```mermaid
graph TB
    subgraph "AutoTrader Runtime [trader/auto_trader.go]"
        Run["Run() loop"]
        StartMon["startDrawdownMonitor()<br/>[trader/auto_trader_risk.go:34]"]
    end

    subgraph "Drawdown Ticker (1 min) [trader/auto_trader_risk.go]"
        GetPos["trader.GetPositions()<br/>[trader/auto_trader_risk.go:59]"]
        CalcPrice["Calculate pricePnLPct<br/>[trader/auto_trader_risk.go:91]"]
        PeakCache["UpdatePeakPnL()<br/>[trader/auto_trader_risk.go:178]"]
        Evaluate["shouldDrawdownClose()<br/>[trader/auto_trader_risk.go:29]"]
    end

    subgraph "Execution Action [trader/auto_trader_risk.go]"
        EmergClose["emergencyClosePosition()<br/>[trader/auto_trader_risk.go:144]"]
        ClearCache["ClearPeakPnLCache()<br/>[trader/auto_trader_risk.go:195]"]
    end

    Run --> StartMon
    StartMon --> GetPos
    GetPos --> CalcPrice
    CalcPrice --> PeakCache
    PeakCache --> Evaluate
    Evaluate -->|True| EmergClose
    EmergClose --> ClearCache
```

**Sources:** [trader/auto_trader_risk.go:34-163]()

---

## Position Building, Syncing & Reconciliation

When positions hit take-profit levels or are closed by exchange triggers, trade history must be synchronized and reconciled to prevent "zombie" open positions [trader/hyperliquid/order_sync.go:142-150]().

### Position Builder & Adaptive Rounding
The `PositionBuilder` processes trade fills, merging scaling orders into weighted averages and handling partial closes via FIFO matching [store/position_builder.go:11-41](). For high-precision or meme-coin assets with ultra-low prices, `adaptivePriceRound` adjusts rounding based on magnitude [store/position.go:16-48]().

```mermaid
graph LR
    Sync["SyncOrdersFromHyperliquid()<br/>[trader/hyperliquid/order_sync.go:18]"] --> Sort["Sort Trades Chronologically"]
    Sort --> PB["PositionBuilder.ProcessTrade()<br/>[store/position_builder.go:27]"]
    PB --> CheckAction{Action Type}
    CheckAction -->|open_*| HandleOpen["handleOpen()<br/>(Average Entry Price)<br/>[store/position_builder.go:45]"]
    CheckAction -->|close_*| HandleClose["handleClose()<br/>(Partial / Full Close)<br/>[store/position_builder.go:97]"]
    HandleClose --> Reconcile["reconcilePositions()<br/>[trader/hyperliquid/order_sync.go:155]"]
```

**Sources:** [store/position.go:16-48](), [store/position_builder.go:11-175](), [trader/hyperliquid/order_sync.go:18-174]()

---

## Simulation and Parameter Backtesting

Strategies and risk thresholds can be verified using historical decision replay tools (`scripts/optimize/simulate.py`), which mirror the live price-basis PnL semantics of `auto_trader_risk.go` [scripts/optimize/simulate.py:1-14]().

- **Price-Basis Parity**: Optimization scripts check threshold rules against underlying price moves rather than leveraged margins [scripts/optimize/simulate.py:1-9]().
- **Trigger Interception**: Exchange stop-loss and take-profit conditional orders are simulated against historical 15m OHLCV candle wicks (`scripts/optimize/simulate.py`) [scripts/optimize/simulate.py:180-187]().

**Sources:** [scripts/optimize/simulate.py:1-187]()

---

## Best Practices

1. **Leverage Independence**: Always verify that custom risk or drawdown formulas utilize price-basis percentage changes (`pricePnLPct`) rather than leveraged margin PnL to prevent premature triggers during high leverage usage [trader/auto_trader_risk.go:87-96]().
2. **Order Reconciliation**: Periodically run position reconciliation (`ReconcileOpenPositionsWithLive`) to ensure local store rows match live exchange state and prevent stuck zombie positions [store/position_reconcile.go](), [trader/hyperliquid/order_sync.go:155-174]().
3. **Adaptive Rounding**: When dealing with micro-priced tokens or meme coins, rely on `adaptivePriceRound` to preserve significant digits on exit pricing calculations [store/position.go:16-48]().

Sources: [store/position.go:16-48](), [trader/auto_trader_risk.go:87-96](), [trader/hyperliquid/order_sync.go:155-174]()

---

# Page: Trade Throttling & Safe Mode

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

# Page: Order Execution & Recording

# Order Execution & Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_order.go](api/handler_order.go)
- [api/handler_stats_full.go](api/handler_stats_full.go)
- [store/order.go](store/order.go)
- [store/position.go](store/position.go)
- [store/position_builder.go](store/position_builder.go)
- [store/position_history.go](store/position_history.go)
- [store/position_query.go](store/position_query.go)
- [store/position_reconcile.go](store/position_reconcile.go)
- [store/position_reconcile_test.go](store/position_reconcile_test.go)
- [store/position_test.go](store/position_test.go)
- [trader/hyperliquid/order_sync.go](trader/hyperliquid/order_sync.go)
- [trader/kucoin/order_sync_test.go](trader/kucoin/order_sync_test.go)
- [web/src/components/terminal/RiskRadar.tsx](web/src/components/terminal/RiskRadar.tsx)
- [web/src/lib/demo/useDemoEngine.ts](web/src/lib/demo/useDemoEngine.ts)
- [web/src/pages/TraderDashboardPage.tsx](web/src/pages/TraderDashboardPage.tsx)
- [web/src/utils/format.ts](web/src/utils/format.ts)

</details>



## Purpose and Scope

This document details how trading decisions are executed, recorded, and reconciled within the NOFX system. It covers the priority-based execution queue, immediate execution logging, background synchronization loops, the role of `PositionBuilder` in managing open and closed position states, and the position reconciliation engine designed to eliminate zombie database records.

For information about decision generation, see [Decision Cycle Overview](6.1). For strategy configurations, see [Strategy Configuration System](6.2).

---

## Execution Priority System

NOFX uses a strict priority-based queue before dispatching decisions to exchange APIs. This ensures that margin is systematically freed up by closing positions before attempting to open new ones, preventing margin overdrafts.

### Priority Levels

| Priority | Action Type | Code Handler / Reason |
|----------|-------------|-----------------------|
| 1 (Highest) | `close_long`, `close_short` | Frees account margin prior to entry |
| 2 | `open_long`, `open_short` | Executed after margin clearance |
| 3 (Lowest) | `hold` | No-op terminal state |

### Sorting Flow

```mermaid
flowchart TD
    Start["AutoTrader.runCycle()"]
    Sort["AutoTrader.sortDecisionsByPriority()"]
    CloseGroup["Priority 1: close_long / close_short"]
    OpenGroup["Priority 2: open_long / open_short"]
    HoldGroup["Priority 3: hold"]
    Execute["AutoTrader.executeDecisionWithRecord()"]
    
    Start --> Sort
    Sort --> CloseGroup
    Sort --> OpenGroup
    Sort --> HoldGroup
    CloseGroup --> Execute
    OpenGroup --> Execute
    HoldGroup --> Execute
```
Sources: [trader/auto_trader.go:598-608](), [trader/auto_trader.go:772]()

---

## Order Recording & Position Lifecycle

Trading operations interact with the `store` package to persist state across `trader_orders`, `trader_fills`, and `trader_positions` tables.

### PositionBuilder Pattern
The `PositionBuilder` struct [store/position_builder.go:16-18]() coordinates trade processing via `ProcessTrade` [store/position_builder.go:27-41]():
- **Position Averaging**: Merges multiple "open" increments into a single position with a calculated weighted average entry price [store/position_builder.go:45-93]().
- **Partial Closes**: Reduces position quantity and updates realized PnL while maintaining the open remainder [store/position_builder.go:129-133]().
- **FIFO Matching & Full Closes**: Computes final exit pricing using `adaptivePriceRound` [store/position.go:13-48]() and marks rows as `CLOSED` [store/position_builder.go:165-173]().

Sources: [store/position_builder.go:11-181](), [store/position.go:13-48]()

### Background Order Sync & Position Reconciliation

To capture manual trades, liquidations, or sync gaps, background loops poll the exchange and reconcile local states against the live exchange book.

```mermaid
sequenceDiagram
    participant Sync as "HyperliquidTrader.SyncOrdersFromHyperliquid()"
    participant Exch as "HyperliquidTrader.GetTrades()"
    participant PB as "store.PositionBuilder"
    participant Store as "store.PositionStore"
    participant Recon as "store.PositionStore.ReconcileOpenPositionsWithLive()"
    
    Sync->>Exch: "GetTrades()"
    Exch-->>Sync: "[]Trade records"
    loop For Each Trade
        Sync->>PB: "ProcessTrade()"
        PB->>Store: "CreateOpenPosition / ReducePositionQuantity / ClosePositionFully()"
    end
    Sync->>Recon: "ReconcileOpenPositionsWithLive(exchangeID, liveQty)"
    Recon->>Store: "GetOpenPositionsByExchange(exchangeID)"
    Store-->>Recon: "[]TraderPosition (OPEN)"
    Note over Recon: Closes zombie rows & trims quantities exceeding live book
```
Sources: [trader/hyperliquid/order_sync.go:18-150](), [store/position_reconcile.go:37-111]()

The reconciliation method `ReconcileOpenPositionsWithLive` [store/position_reconcile.go:37-111]() iterates through open positions scoped by exchange ID. If an open row has no backing on the exchange, it is force-closed with the reason `reconcile` [store/position_reconcile.go:88-105](); if local quantity exceeds live quantity, it is trimmed [store/position_reconcile.go:66-81]().

Sources: [store/position_reconcile.go:15-111]()

---

## Database Schema & Entity Relationships

All timestamps are stored as `BIGINT` Unix milliseconds in UTC to avoid driver timezone discrepancies.

```mermaid
erDiagram
    "Trader (traders)" ||--o{ "TraderOrder (trader_orders)" : "places"
    "TraderOrder (trader_orders)" ||--o{ "TraderFill (trader_fills)" : "executed_as"
    "TraderFill (trader_fills)" ||--o{ "TraderPosition (trader_positions)" : "builds/updates"
    
    "TraderOrder (trader_orders)" {
        int64 id PK
        string trader_id FK
        string symbol
        string side
        string status "NEW/FILLED/CANCELED"
        float64 quantity
        int64 created_at "Unix Ms"
    }
    
    "TraderFill (trader_fills)" {
        int64 id PK
        int64 order_id FK
        string exchange_trade_id "Unique"
        float64 price
        float64 quantity
        float64 realized_pnl
    }
    
    "TraderPosition (trader_positions)" {
        int64 id PK
        string trader_id FK
        string symbol
        string status "OPEN/CLOSED"
        float64 entry_price
        float64 exit_price
        float64 quantity
        int64 entry_time "Unix Ms"
    }
```
Sources: [store/order.go:13-75](), [store/position.go:97-121]()

---

## Precision & Magnitude Rounding

For ultra-low-priced assets (such as meme coins), standard floating-point truncation introduces zero-price entry bugs. NOFX implements `adaptivePriceRound` [store/position.go:13-48]() which inspects price magnitude and applies multipliers up to `1e15` (15 decimal places) for sub-micro-cent tokens.

Sources: [store/position.go:13-48]()

---

# Page: Grid Trading Mode

# Grid Trading Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [kernel/engine_prompt.go](kernel/engine_prompt.go)
- [kernel/engine_prompt_test.go](kernel/engine_prompt_test.go)
- [kernel/grid_engine.go](kernel/grid_engine.go)
- [kernel/validate_test.go](kernel/validate_test.go)
- [store/grid.go](store/grid.go)
- [store/strategy.go](store/strategy.go)
- [trader/auto_trader_full_size_test.go](trader/auto_trader_full_size_test.go)
- [trader/auto_trader_grid.go](trader/auto_trader_grid.go)
- [trader/auto_trader_throttle.go](trader/auto_trader_throttle.go)
- [trader/auto_trader_throttle_test.go](trader/auto_trader_throttle_test.go)
- [trader/grid_regime.go](trader/grid_regime.go)
- [trader/grid_regime_test.go](trader/grid_regime_test.go)
- [trader/okx/trader.go](trader/okx/trader.go)
- [web/src/pages/StrategyStudioPage.tsx](web/src/pages/StrategyStudioPage.tsx)
- [web/src/types/strategy.ts](web/src/types/strategy.ts)

</details>



## Purpose and Scope
Grid Trading Mode provides systematic, range-bound automated market making within NOFX. While default AI trading strategies operate on directional conviction and multi-asset dynamic rankings via `vergex_signal` or AI inference [kernel/engine_prompt.go:37-39](), the grid trading mode (`strategy_type: grid_trading`) executes a predetermined grid of buy and sell limit orders across a defined price range [web/src/types/strategy.ts:42-56](). 

This page details the configuration schema, kernel grid calculation engine, market regime detection, and the runtime execution cycle managed by `trader/auto_trader_grid.go`.

---

## 1. Grid Strategy Configuration Schema
Grid trading strategies are configured via `GridStrategyConfig`, embedded within the unified `StrategyConfig` when `strategy_type` is set to `grid_trading` [web/src/types/strategy.ts:42-56](). The schema defines trading pairs, level counts, investment sizing, leverage, and protective boundary limits.

```go
// GridStrategyConfig definition (web/src/types/strategy.ts and store equivalent)
type GridStrategyConfig struct {
    Symbol              string  `json:"symbol"`
    GridCount           int     `json:"grid_count"`
    TotalInvestment     float64 `json:"total_investment"`
    Leverage            int     `json:"leverage"`
    UpperPrice          float64 `json:"upper_price"`
    LowerPrice          float64 `json:"lower_price"`
    UseAtrBounds        bool    `json:"use_atr_bounds"`
    AtrMultiplier       float64 `json:"atr_multiplier"`
    Distribution        string  `json:"distribution"` // "uniform" | "gaussian" | "pyramid"
    MaxDrawdownPct      float64 `json:"max_drawdown_pct"`
    StopLossPct         float64 `json:"stop_loss_pct"`
    DailyLossLimitPct   float64 `json:"daily_loss_limit_pct"`
    UseMakerOnly        bool    `json:"use_maker_only"`
    EnableDirectionAdjust bool  `json:"enable_direction_adjust"`
    DirectionBiasRatio  float64 `json:"direction_bias_ratio"`
}
```

Key configuration constraints enforced by validation logic include:
- **Grid Levels (`GridCount`)**: Restricted between 5 and 50 levels [web/src/types/strategy.ts:77-78]().
- **Leverage (`Leverage`)**: Capped between 1x and 20x [web/src/types/strategy.ts:81-82]().
- **Position Distribution (`Distribution`)**: Supports `uniform`, `gaussian`, and `pyramid` allocation patterns across price tiers [web/src/types/strategy.ts:91-92]().

```mermaid
graph TD
  A["StrategyConfig"] --> B["StrategyType: grid_trading"]
  B --> C["GridStrategyConfig"]
  C --> D["GridCount (5-50)"]
  C --> E["UpperPrice & LowerPrice / UseAtrBounds"]
  C --> F["Distribution (uniform/gaussian/pyramid)"]
  C --> G["Risk Limits (MaxDrawdownPct, DailyLossLimitPct)"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
```
Sources: [web/src/types/strategy.ts:42-105](), [store/strategy.go:186-200]()

---

## 2. Grid Engine & Level Calculation (`kernel/grid_engine`)
The `kernel/grid_engine` package is responsible for turning high-level boundary settings and technical indicators (such as ATR) into executable price bands and discrete order levels (`GridLevelInfo`) [trader/auto_trader_grid.go:23-28]().

When `UseAtrBounds` is enabled, the engine calculates upper and lower price thresholds dynamically:
$$\text{UpperPrice} = \text{CurrentPrice} + (\text{ATR} \times \text{AtrMultiplier})$$
$$\text{LowerPrice} = \text{CurrentPrice} - (\text{ATR} \times \text{AtrMultiplier})$$

The total price interval between `UpperPrice` and `LowerPrice` is divided into `GridCount` steps. Depending on the `Distribution` parameter, position sizes are allocated evenly (`uniform`), weighted toward the center (`gaussian`), or scaled toward extremes (`pyramid`) [web/src/types/strategy.ts:91-92]().

```mermaid
graph LR
  sub-graph-kernel["kernel package"]
  A["GridStrategyConfig"] --> B["kernel.CalculateGridLevels"]
  B --> C["UpperPrice / LowerPrice Bounds"]
  B --> D["GridSpacing Calculation"]
  B --> E["Array of GridLevelInfo"]

  style sub-graph-kernel fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
```
Sources: [web/src/types/strategy.ts:74-105](), [trader/auto_trader_grid.go:25-31]()

---

## 3. Grid Regime Detection & Direction Adjustment
To prevent severe losses during unidirectional market trends (breakouts), the runtime tracks box regimes and breakout percentages via `trader/auto_trader_grid.go` and `trader/grid_regime.go`.

### Breakout Detection
The function `checkBreakout()` continuously polls the exchange market price via `at.trader.GetMarketPrice()` and compares it against `UpperPrice` and `LowerPrice` stored in `GridState` [trader/auto_trader_grid.go:99-130]().

```go
// trader/auto_trader_grid.go snippet for breakout monitoring
func (at *AutoTrader) checkBreakout() (BreakoutType, float64) {
    gridConfig := at.config.StrategyConfig.GridConfig
    currentPrice, err := at.trader.GetMarketPrice(gridConfig.Symbol)
    // ... compares currentPrice with gridState.UpperPrice / LowerPrice ...
}
```

If the price exceeds boundaries beyond established thresholds, a breakout event (`BreakoutUpper` or `BreakoutLower`) triggers risk mitigation protocols, such as partial position reduction (`PositionReductionPct`) or dynamic grid shifting if `EnableDirectionAdjust` is active [trader/auto_trader_grid.go:58-63]().

```mermaid
graph TD
  A["GetMarketPrice(Symbol)"] --> B["checkBreakout()"]
  B --> C{"Price > UpperPrice?"}
  C -- Yes --> D["BreakoutUpper (Trigger Upper Safeguard)"]
  C -- No --> E{"Price < LowerPrice?"}
  E -- Yes --> F["BreakoutLower (Trigger Lower Safeguard)"]
  E -- No --> G["Within Range (Maintain Grid Orders)"]

  style B fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: [trader/auto_trader_grid.go:99-130]()

---

## 4. Auto Trader Grid Execution Cycle (`auto_trader_grid.go`)
The `AutoTrader` instance running in grid mode executes a specialized state machine defined in `trader/auto_trader_grid.go`. The runtime loop maintains `GridState` thread-safely using `sync.RWMutex` [trader/auto_trader_grid.go:18-72]().

### Risk Safeguards in the Cycle
During each evaluation cycle, the grid trader evaluates three primary hard risk controls:
1. **Max Drawdown Check (`checkMaxDrawdown`)**: Compares current account equity against `PeakEquity`. If drawdown exceeds `MaxDrawdownPct`, an emergency exit is triggered [trader/auto_trader_grid.go:133-181]().
2. **Daily Loss Limit Check (`checkDailyLossLimit`)**: Tracks realized and unrealized daily PnL against `DailyLossLimitPct` of total investment [trader/auto_trader_grid.go:185-209]().
3. **Emergency Exit (`emergencyExit`)**: Cancels all active grid orders via `cancelAllGridOrders()` and flattens open positions on the instrument [trader/auto_trader_grid.go:219-245]().

```mermaid
graph TD
  A["AutoTrader.runGridCycle()"] --> B["checkMaxDrawdown()"]
  A --> C["checkDailyLossLimit()"]
  A --> D["checkBreakout()"]
  B --> E{"Drawdown >= MaxDrawdownPct?"}
  C --> F{"DailyLoss >= DailyLossLimitPct?"}
  E -- Yes --> G["emergencyExit()"]
  F -- Yes --> G
  E -- No --> H["Reconcile Grid Levels & Active Orders"]
  F -- No --> H

  style A fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
  style H fill:#none,stroke:#333,stroke-width:2px
```
Sources: [trader/auto_trader_grid.go:133-246]()

---

# Page: Security & Encryption

# Security & Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [crypto/crypto.go](crypto/crypto.go)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)

</details>



**Purpose**: This document explains NOFX's multi-layer security architecture, covering transport encryption, authentication mechanisms, data-at-rest encryption, and key management. It details how sensitive data (API keys, secret keys, private keys) is protected throughout the system lifecycle.

**Scope**: This is a parent page. For deep dives into specific subsystems, refer to the child pages:
- [Transport & At-Rest Encryption](#7.1) — `TRANSPORT_ENCRYPTION` flag, RSA/Web Crypto payload encryption, AES-256 `DATA_ENCRYPTION_KEY` and `EncryptedString` fields.
- [Key Management](#7.2) — Key generation in `start.sh`/Railway, storage, rotation (`regenerate-keys`), env file permissions.
- [Authentication & Rate Limiting](#7.3) — JWT issuing/verification, password hashing, session lifecycle, per-IP auth rate limiters and CORS policy.
- [Agent & Frontend Hardening](#7.4) — Telegram agent default-deny allowlist, CLI-only destructive ops, tenant scoping/IDOR checks, iframe sandboxing, security policy docs.

---

## 7.1 Transport & At-Rest Encryption

NOFX implements a multi-layered encryption strategy to protect sensitive data both in transit and when stored. This includes client-side encryption for data sent to the server and server-side encryption for data persisted in the database.

### Transport Encryption

The system provides **optional end-to-end encryption** for sensitive data transmitted from the browser. This is controlled by the `TRANSPORT_ENCRYPTION` environment variable [config/config.go:111-113](). When enabled, the browser uses the **Web Crypto API** to encrypt fields before they leave the client [web/src/lib/crypto.ts:124-133]().

- **RSA-OAEP**: Used to wrap an ephemeral 256-bit AES key [web/src/lib/crypto.ts:138-145]().
- **Public Key Retrieval**: The frontend fetches the server's public key from `/api/crypto/public-key` [web/src/lib/crypto.ts:170-180]().
- **Security Regression Protection**: The system explicitly excludes a public decryption route to prevent "decryption oracle" attacks [api/server_test.go:17-25]().

### Data-at-Rest Encryption

All sensitive database fields (Exchange API keys, DEX private keys) are encrypted using **AES-256-GCM**.

- **Initialization**: The `cryptoService` is initialized in `main.go` before the database to ensure `EncryptedString` types can decrypt on read [main.go:48-55]().
- **Masking**: Sensitive data is masked in logs (e.g., `****`) using `MaskSensitiveString` to prevent accidental exposure in log files [api/utils.go:7-16]().
- **Storage**: Fields like `APIKey`, `SecretKey`, and `Passphrase` are sanitized before being passed to logging functions [api/utils.go:39-66]().

For details, see [Transport & At-Rest Encryption](#7.1).

**Sources**: [web/src/lib/crypto.ts:87-155](), [web/src/lib/crypto.ts:170-180](), [config/config.go:109-113](), [api/server_test.go:17-35](), [main.go:48-55](), [api/utils.go:7-16](), [api/utils.go:39-66](), [.env.example:29-32]()

---

## 7.2 Key Management

NOFX relies on three primary secrets defined in the environment. The `start.sh` script includes utility functions to automatically generate these with `openssl` if they are missing [start.sh:129-171]().

| Key | Purpose | Code Entity |
|-----|---------|-------------|
| `JWT_SECRET` | Signing JWT tokens | `auth.SetJWTSecret` [main.go:95]() |
| `DATA_ENCRYPTION_KEY` | Database AES encryption | `crypto.NewCryptoService` [crypto/crypto.go:69]() |
| `RSA_PRIVATE_KEY` | Transport decryption | `crypto.NewCryptoService` [crypto/crypto.go:69]() |

The `crypto.CryptoService` loads these keys from environment variables `DATA_ENCRYPTION_KEY` and `RSA_PRIVATE_KEY` [crypto/crypto.go:29-30](). The `DATA_ENCRYPTION_KEY` can be provided as a Base64 encoded string, or if not, its SHA256 hash will be used as the key [crypto/crypto.go:90-105]().

### Key Loading and Initialization

The `CryptoService` is responsible for loading the RSA private key and the AES data encryption key from environment variables.

```mermaid
graph TD
    subgraph "Environment Variables"
        EnvRSAPrivateKey["RSA_PRIVATE_KEY"]
        EnvDataEncryptionKey["DATA_ENCRYPTION_KEY"]
    end

    subgraph "Go Backend (crypto/crypto.go)"
        NewCryptoService["crypto.NewCryptoService()"]
        LoadRSAPrivateKey["loadRSAPrivateKeyFromEnv()"]
        ParseRSAPrivateKey["ParseRSAPrivateKeyFromPEM()"]
        LoadDataKey["loadDataKeyFromEnv()"]
        DecodePossibleKey["decodePossibleKey()"]
        NormalizeAESKey["normalizeAESKey()"]
    end

    EnvRSAPrivateKey --> LoadRSAPrivateKey
    LoadRSAPrivateKey --> ParseRSAPrivateKey
    EnvDataEncryptionKey --> LoadDataKey
    LoadDataKey --> DecodePossibleKey
    DecodePossibleKey --> NormalizeAESKey

    NewCryptoService --> LoadRSAPrivateKey
    NewCryptoService --> LoadDataKey
```

For details, see [Key Management](#7.2).

**Sources**: [start.sh:129-171](), [main.go:44-55](), [config/config.go:90-101](), [.env.example:21-38](), [crypto/crypto.go:29-30](), [crypto/crypto.go:69](), [crypto/crypto.go:76-87](), [crypto/crypto.go:90-105](), [crypto/crypto.go:108-131](), [crypto/crypto.go:134-150](), [crypto/crypto.go:153-165]()

---

## 7.3 Authentication & Rate Limiting

Authentication is handled via **JSON Web Tokens (JWT)**. The system enforces a minimum secret length to prevent brute-force attacks. Additionally, rate limiting is applied to authentication endpoints to mitigate brute-force login attempts.

- **Security Constraints**: `JWT_SECRET` must be at least 32 bytes [config/config.go:19](). The system refuses to boot if the secret matches the insecure default [config/config.go:96-98]().
- **Token Lifecycle**: Managed via the `auth` package and configured during system startup [main.go:95]().
- **Rate Limiting**: Unauthenticated authentication endpoints (login/register) are protected by an `ipRateLimiter` [api/ratelimit.go:24-29](). This token-bucket rate limiter throttles requests per client IP, returning `429 Too Many Requests` if the rate is exceeded [api/ratelimit.go:89-100]().
- **Access Control**: Local admin subcommands (account recovery) bypass the HTTP server and run directly against the database, requiring shell access for maximum security [main.go:24-28]().

For details, see [Authentication & Rate Limiting](#7.3).

**Sources**: [main.go:24-30](), [main.go:95](), [config/config.go:12-20](), [config/config.go:93-101](), [api/ratelimit.go:24-29](), [api/ratelimit.go:89-100]()

---

## 7.4 Agent & Frontend Hardening

NOFX implements several measures to harden the agent and frontend against common vulnerabilities.

- **Telegram Agent Allowlist**: The Telegram agent operates on a default-deny principle, only allowing explicitly permitted API calls to prevent prompt injection and unauthorized actions.
- **CLI-only Destructive Operations**: Sensitive administrative operations, such as password resets or account deletions, are restricted to the command-line interface (`cli.go`) to prevent web-based attacks.
- **Tenant Scoping/IDOR Checks**: All API requests are subject to tenant scoping and Insecure Direct Object Reference (IDOR) checks to ensure users can only access resources they own.
- **Iframe Sandboxing**: Frontend components that embed external content, such as the Strategy Market, utilize iframe sandboxing to isolate potentially malicious content and prevent cross-site scripting (XSS) attacks.
- **Security Policy Documentation**: Comprehensive security policies and guidelines are maintained to inform users and developers about best practices and system security features.

For details, see [Agent & Frontend Hardening](#7.4).

---

# Page: Transport & At-Rest Encryption

# Transport & At-Rest Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [cli.go](cli.go)
- [crypto/crypto.go](crypto/crypto.go)
- [docker-compose.yml](docker-compose.yml)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This page documents the transport-layer encryption mechanisms in NOFX, specifically the RSA-based asymmetric encryption system used to protect sensitive credentials (API keys, private keys, secrets) during transmission from the browser to the backend API server. It also covers the at-rest encryption of sensitive data within the database using AES-256.

The transport encryption system is governed by the `TRANSPORT_ENCRYPTION` flag and utilizes the **Web Crypto API** in the frontend to ensure that sensitive data is never transmitted in plaintext, even before TLS encapsulation. At-rest encryption uses a `DATA_ENCRYPTION_KEY` to protect fields stored in the database.

**Sources:** [.env.example:44-49](), [web/src/lib/crypto.ts:10-12](), [crypto/crypto.go:28-31]()

## Overview

Transport encryption in NOFX provides a defense-in-depth layer beyond standard HTTPS. It protects sensitive credentials during transmission from the frontend to the backend by using asymmetric RSA-2048 encryption. At-rest encryption protects sensitive data stored in the database using AES-256.

- **Backend** holds an RSA private key loaded from the `RSA_PRIVATE_KEY` environment variable [crypto/crypto.go:30]().
- **Frontend** requests the RSA public key via the `/api/crypto/public-key` endpoint [web/src/lib/crypto.ts:169-170]().
- **Client-side encryption** occurs in the browser using `crypto.subtle` (Web Crypto API) before transmission [web/src/lib/crypto.ts:124-133]().
- **Backend decryption** occurs within authenticated handlers (e.g., updating exchange configs) using the private key to recover plaintext for processing or storage [api/crypto_handler.go:57-64]().
- **At-rest encryption** uses an AES-256 `DATA_ENCRYPTION_KEY` [crypto/crypto.go:29]() to encrypt sensitive fields before they are written to the database and decrypts them upon retrieval [crypto/crypto.go:185-267]().

This approach ensures that even if TLS is terminated early (e.g., at a reverse proxy) or misconfigured, API keys cannot be intercepted in plaintext on the wire. Furthermore, sensitive data in the database remains encrypted, protecting it from unauthorized access to the database itself.

**Sources:** [crypto/crypto.go:77-87](), [api/crypto_handler.go:36-53](), [web/src/lib/crypto.ts:87-155](), [crypto/crypto.go:185-267]()

## Architecture Components

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual encryption flow to the specific classes and functions implemented in the codebase.

```mermaid
graph TD
    subgraph "Frontend_Entities[Frontend: web/src/lib/crypto.ts]"
        CS_FE["CryptoService (Class)"]
        CS_FE_Init["initialize(publicKeyPEM)"]
        CS_FE_Encrypt["encryptSensitiveData(plaintext)"]
        CS_FE_Config["fetchCryptoConfig()"]
        WebCrypto["window.crypto.subtle"]
    end
    
    subgraph "API_Layer[API: api/crypto_handler.go]"
        CH["CryptoHandler (Struct)"]
        CH_Config["HandleGetCryptoConfig()"]
        CH_PubKey["HandleGetPublicKey()"]
        AuthHandlers["Authenticated Update Handlers"]
    end
    
    subgraph "Backend_Core[Backend: crypto/crypto.go]"
        CS_BE["CryptoService (Struct)"]
        CS_BE_DecryptTransport["DecryptSensitiveData(EncryptedPayload)"]
        CS_BE_EncryptStorage["EncryptForStorage(plaintext)"]
        CS_BE_DecryptStorage["DecryptFromStorage(ciphertext)"]
        CS_BE_GetPub["GetPublicKeyPEM()"]
    end

    CS_FE_Config -- "GET /api/crypto/config" --> CH_Config
    CS_FE_Init -- "GET /api/crypto/public-key" --> CH_PubKey
    CS_FE_Encrypt -- "Calls" --> WebCrypto
    CH_PubKey -- "Calls" --> CS_BE_GetPub
    AuthHandlers -- "Internal Call (Transport Decryption)" --> CS_BE_DecryptTransport
    CS_BE_DecryptTransport -- "Internal Call (At-Rest Encryption)" --> CS_BE_EncryptStorage
    DB_Read -- "Internal Call (At-Rest Decryption)" --> CS_BE_DecryptStorage
```
**Sources:** [web/src/lib/crypto.ts:24-49](), [api/crypto_handler.go:12-22](), [crypto/crypto.go:49-53](), [crypto/crypto.go:185-267]()

### Component Mapping Table

| Component | File Path | Key Functions | Role |
|-----------|-----------|---------------|------|
| **Frontend CryptoService** | `web/src/lib/crypto.ts` | `encryptSensitiveData()`, `fetchPublicKey()` | Orchestrates Web Crypto API calls for RSA/AES hybrid encryption for transport. |
| **Backend CryptoHandler** | `api/crypto_handler.go` | `HandleGetPublicKey()`, `HandleGetCryptoConfig()` | Exposes RSA public keys and configuration status via REST. |
| **Backend CryptoService** | `crypto/crypto.go` | `NewCryptoService()`, `GetPublicKeyPEM()`, `EncryptForStorage()`, `DecryptFromStorage()` | Manages RSA keys for transport and AES data keys for at-rest encryption. |
| **Masking Utilities** | `api/utils.go` | `MaskSensitiveString()`, `SanitizeExchangeConfigForLog()` | Ensures sensitive data is redacted in logs after decryption. |

**Sources:** [web/src/lib/crypto.ts:24-200](), [api/crypto_handler.go:1-80](), [crypto/crypto.go:49-74](), [api/utils.go:7-16]()

## Implementation Details

### Client-Side Encryption Flow (Web Crypto API)

When `TRANSPORT_ENCRYPTION` is enabled, the frontend does not simply encrypt with RSA. It uses a **Hybrid Encryption** scheme:
1.  **AES Key Generation**: A temporary 256-bit AES-GCM key is generated in the browser [web/src/lib/crypto.ts:99-106]().
2.  **Data Encryption**: The sensitive data is encrypted using AES-GCM with the generated key and a random 12-byte IV [web/src/lib/crypto.ts:124-133]().
3.  **Key Wrapping**: The AES key itself is encrypted (wrapped) using the backend's RSA Public Key (RSA-OAEP) [web/src/lib/crypto.ts:139-145]().
4.  **Payload Construction**: An `EncryptedPayload` object is sent to the server containing the `wrappedKey`, `iv`, `ciphertext`, and `aad` (Additional Authenticated Data) [web/src/lib/crypto.ts:148-155]().

```mermaid
sequenceDiagram
    participant FE as "CryptoService (Frontend)"
    participant WC as "Web Crypto API"
    participant BE as "CryptoHandler (Backend)"
    
    FE->>BE: GET /api/crypto/public-key
    BE-->>FE: RSA Public Key (PEM)
    FE->>WC: importKey('spki', PEM)
    
    Note over FE, WC: encryptSensitiveData()
    FE->>WC: generateKey('AES-GCM', 256)
    FE->>WC: encrypt(AES-GCM, data, iv, aad)
    FE->>WC: encrypt(RSA-OAEP, rawAesKey)
    
    FE->>BE: POST /api/traders (EncryptedPayload in field)
    Note right of BE: Decryption happens internally in handlers
```
**Sources:** [web/src/lib/crypto.ts:87-155](), [api/crypto_handler.go:57-64]()

### TRANSPORT_ENCRYPTION Flag

The system behavior is toggled via the `TRANSPORT_ENCRYPTION` environment variable [config.json / .env].

-   **`true`**: Requires HTTPS or `localhost`. The frontend will attempt to fetch the public key and encrypt data.
-   **`false`**: (Default) Disables client-side RSA encryption. Data is sent in plaintext (relying solely on TLS).

**Sources:** [.env.example:44-49](), [api/crypto_handler.go:26-31]()

### At-Rest Encryption (AES-256)

Sensitive data stored in the database, such as API keys and secrets, is encrypted using AES-256-GCM. This is managed by the `crypto.CryptoService` using the `DATA_ENCRYPTION_KEY` environment variable [crypto/crypto.go:29]().

-   **Key Loading**: The `DATA_ENCRYPTION_KEY` is loaded from the environment. If it's not a valid Base64 or Hex encoded key, its SHA256 hash is used as the key [crypto/crypto.go:90-106]().
-   **Encryption**: The `EncryptForStorage` method takes plaintext and optional Additional Authenticated Data (AAD) parts, then encrypts it using AES-256-GCM. The output is prefixed with `ENC:v1:` and Base64-encoded nonce and ciphertext [crypto/crypto.go:185-217]().
-   **Decryption**: The `DecryptFromStorage` method reverses this process, using the `DATA_ENCRYPTION_KEY` and AAD to decrypt the stored value [crypto/crypto.go:219-267]().
-   **`EncryptedString` Type**: The `EncryptedString` type in `crypto/crypto.go` implements `driver.Valuer` and `json.Unmarshaler` interfaces, allowing sensitive fields to be automatically encrypted when saved to the database and decrypted when loaded [crypto/crypto.go:269-476]().

**Sources:** [crypto/crypto.go:29](), [crypto/crypto.go:90-106](), [crypto/crypto.go:185-217](), [crypto/crypto.go:219-267](), [crypto/crypto.go:269-476]()

### Security: The Decryption Oracle Prevention

There is deliberately **no public decryption endpoint**. Transport encryption is one-directional. The server exposes no generic route that could be used as a decryption oracle [api/crypto_handler.go:57-64](). Security regression tests ensure that a `POST /api/crypto/decrypt` route is never registered [api/server_test.go:17-35]().

## HTTPS Requirements and Secure Context

The Web Crypto API (`window.crypto.subtle`) is restricted by modern browsers to **Secure Contexts**. This means transport encryption will fail unless the application is served over:
1.  **HTTPS**
2.  **Localhost** (`127.0.0.1`, `localhost`, or `::1`)

The `diagnoseWebCryptoEnvironment` function is used to verify these conditions before attempting encryption [web/src/lib/crypto.ts:211-235]().

**Sources:** [web/src/lib/crypto.ts:211-235]()

## Key Generation and Environment

For local development and Docker deployments, the `start.sh` script automatically generates the required keys if they are missing from the `.env` file:
-   `JWT_SECRET`
-   `DATA_ENCRYPTION_KEY` (AES-256)
-   `RSA_PRIVATE_KEY` (RSA-2048)

**Sources:** [start.sh:129-171](), [crypto/crypto.go:28-31]()

## Data Structures

### EncryptedPayload (Frontend/Backend)
This structure is used to transmit the hybrid-encrypted data from the browser to the API.

| Field | Type | Description |
|-------|------|-------------|
| `wrappedKey` | `string` | The AES-256 key encrypted with RSA-OAEP (Base64URL). |
| `iv` | `string` | 12-byte Initialization Vector for AES-GCM (Base64URL). |
| `ciphertext` | `string` | The actual sensitive data encrypted with AES-GCM (Base64URL). |
| `aad` | `string` | Additional Authenticated Data containing `userId`, `sessionId`, and `ts`. |
| `ts` | `number` | Unix timestamp for replay protection. |

**Sources:** [web/src/lib/crypto.ts:1-8](), [crypto/crypto.go:33-40]()

### EncryptedString (Backend)
This custom type is used for fields in database models that require at-rest encryption. It handles the encryption and decryption transparently when interacting with the database.

```mermaid
classDiagram
    class EncryptedString {
        -string Value
        +Scan(value interface{}) error
        +Value() (driver.Value, error)
        +MarshalJSON() ([]byte, error)
        +UnmarshalJSON(data []byte) error
    }
```
**Sources:** [crypto/crypto.go:269-476]()

### Masking and Logging
Even after decryption, sensitive data is protected from leaking into logs via `MaskSensitiveString`, which hides the middle portion of keys [api/utils.go:7-16](). Exhaustive sanitization helpers are used for model and exchange configurations [api/utils.go:21-84]().

**Sources:** [api/utils_test.go:9-50](), [api/utils_test.go:187-216]()

---

# Page: Key Management

# Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [Dockerfile.railway](Dockerfile.railway)
- [cli.go](cli.go)
- [docker-compose.yml](docker-compose.yml)
- [railway.toml](railway.toml)
- [railway/start.sh](railway/start.sh)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This document covers the generation, storage, rotation, and lifecycle management of encryption keys used throughout the NOFX system. For information about how these keys are used in encryption operations, see [7.1 Transport & At-Rest Encryption](). For overall security architecture, see [7.3 Authentication & Rate Limiting]().

## Overview of Key Types

NOFX uses three distinct cryptographic keys, each serving a specific security purpose. The system enforces strict validation at startup to ensure these keys meet minimum security requirements.

| Key Name | Algorithm | Size | Purpose | Used In |
|----------|-----------|------|---------|---------|
| `JWT_SECRET` | HMAC | 256 bits (32 bytes) | Signs and verifies JWT authentication tokens | [config/config.go:90-101]() |
| `DATA_ENCRYPTION_KEY` | AES-256 | 256 bits (32 bytes) | Encrypts sensitive data at rest in database | [main.go:50-54]() |
| `RSA_PRIVATE_KEY` | RSA | 2048 bits | Decrypts API keys sent from browser | [start.sh:150-156]() |

All keys are required for the system to function properly. The backend process will panic or refuse to start if `JWT_SECRET` is missing, shorter than 32 bytes, or set to the insecure default value [config/config.go:93-101]().

**Sources:** [.env.example:21-38](), [config/config.go:15-19](), [config/config.go:90-101]()

## Key Management Architecture

The following diagram illustrates how keys flow through the system from generation to usage:

```mermaid
flowchart TB
    subgraph Generation["Key Generation Phase"]
        StartScript["start.sh"]
        RailwayStartScript["railway/start.sh"]
        CheckEnv["check_env()"]
        ValidateKeys["is_env_configured()"]
        GenJWT["openssl rand -base64 32<br/>(JWT_SECRET)"]
        GenAES["openssl rand -base64 32<br/>(DATA_ENCRYPTION_KEY)"]
        GenRSA["openssl genrsa 2048<br/>(RSA_PRIVATE_KEY)"]
    end
    
    subgraph Storage["Key Storage Layer"]
        EnvFile[".env File<br/>(600 permissions)"]
        EnvVars["Environment Variables<br/>(Runtime)"]
        GitIgnore[".gitignore<br/>(Protection)"]
    end
    
    subgraph Runtime["Runtime Usage"]
        GoBackend["main.go<br/>config.MustInit()"]
        JWTAuth["auth.SetJWTSecret()<br/>(HMAC-SHA256)"]
        DBEncryption["crypto.NewCryptoService()<br/>(AES-256)"]
        TransportDecrypt["Transport Decryption<br/>(RSA)"]
    end
    
    StartScript --> CheckEnv
    CheckEnv --> ValidateKeys
    ValidateKeys -->|Missing or Invalid| GenJWT
    ValidateKeys -->|Missing or Invalid| GenAES
    ValidateKeys -->|Missing or Invalid| GenRSA
    
    GenJWT --> EnvFile
    GenAES --> EnvFile
    GenRSA --> EnvFile
    
    EnvFile --> EnvVars
    RailwayStartScript --> EnvVars
    GitIgnore -.Protects.-> EnvFile
    
    EnvVars --> GoBackend
    GoBackend --> JWTAuth
    GoBackend --> DBEncryption
    GoBackend --> TransportDecrypt
```

**Sources:** [start.sh:129-171](), [railway/start.sh:8-14](), [main.go:44-55](), [auth/auth.go:1-28]()

## Key Generation Mechanisms

### Automatic Generation (Default Behavior)

NOFX provides automatic key generation for ease of deployment via the `start.sh` script (for local/Docker Compose) and `railway/start.sh` (for Railway deployments). The system detects missing or placeholder keys and generates secure random values automatically.

#### Detection Logic

The `start.sh` script implements key validation using the `is_env_configured()` function:

```mermaid
flowchart TD
    Start["is_env_configured(var_name)"]
    ReadValue["Read value from .env"]
    CheckEmpty{"Value empty?"}
    CheckPlaceholder{"Contains placeholder<br/>keywords?"}
    
    Start --> ReadValue
    ReadValue --> CheckEmpty
    CheckEmpty -->|Yes| Invalid["Return 1 (Invalid)"]
    CheckEmpty -->|No| CheckPlaceholder
    
    CheckPlaceholder -->|"your-*, YOUR_*,<br/>change-this,<br/>example, etc."| Invalid
    CheckPlaceholder -->|No match| Valid["Return 0 (Valid)"]
    
    style Invalid stroke-dasharray: 5 5
```

The function checks for common placeholder patterns including `your-*`, `YOUR_*`, `change-this*`, `CHANGE_THIS*`, `example*`, and `EXAMPLE*` [start.sh:95-99]().

**Sources:** [start.sh:82-102]()

#### Generation Process

When keys are missing or invalid, the system generates them using OpenSSL.

##### `start.sh` (Local/Docker Compose)

```mermaid
sequenceDiagram
    participant Script as "start.sh"
    participant OpenSSL as "OpenSSL Tool"
    participant Env as ".env File"
    
    Script->>Script: check_encryption()
    Script->>Script: is_env_configured("JWT_SECRET")
    alt JWT_SECRET Missing
        Script->>OpenSSL: openssl rand -base64 32
        OpenSSL-->>Script: Random 32-byte string
        Script->>Script: set_env_var("JWT_SECRET", value)
        Script->>Env: Write/Update JWT_SECRET
    end
    
    Script->>Script: is_env_configured("DATA_ENCRYPTION_KEY")
    alt DATA_ENCRYPTION_KEY Missing
        Script->>OpenSSL: openssl rand -base64 32
        OpenSSL-->>Script: Random 32-byte string
        Script->>Script: set_env_var("DATA_ENCRYPTION_KEY", value)
        Script->>Env: Write/Update DATA_ENCRYPTION_KEY
    end
    
    Script->>Script: is_env_configured("RSA_PRIVATE_KEY")
    alt RSA_PRIVATE_KEY Missing
        Script->>OpenSSL: openssl genrsa 2048
        OpenSSL-->>Script: PEM-formatted private key
        Script->>Script: Convert newlines to \n
        Script->>Script: set_env_var("RSA_PRIVATE_KEY", value)
        Script->>Env: Write/Update RSA_PRIVATE_KEY
    end
    
    Script->>Env: chmod 600 .env
```

**Key Generation Commands in `start.sh`:**
- `JWT_SECRET`: `openssl rand -base64 32` at [start.sh:136]()
- `DATA_ENCRYPTION_KEY`: `openssl rand -base64 32` at [start.sh:144]()
- `RSA_PRIVATE_KEY`: `openssl genrsa 2048` at [start.sh:152]()

**Sources:** [start.sh:129-171]()

##### `railway/start.sh` (Railway Deployment)

For Railway deployments, the `railway/start.sh` script checks if `RSA_PRIVATE_KEY` and `DATA_ENCRYPTION_KEY` environment variables are set. If not, it generates them and exports them as environment variables for the running process. `JWT_SECRET` is expected to be provided by Railway's environment variable management.

```mermaid
sequenceDiagram
    participant Script as "railway/start.sh"
    participant OpenSSL as "OpenSSL Tool"
    participant Env as "Environment Variables"
    
    Script->>Script: Check if RSA_PRIVATE_KEY is set
    alt RSA_PRIVATE_KEY not set
        Script->>OpenSSL: openssl genrsa 2048
        OpenSSL-->>Script: PEM-formatted private key
        Script->>Env: export RSA_PRIVATE_KEY=...
    end
    
    Script->>Script: Check if DATA_ENCRYPTION_KEY is set
    alt DATA_ENCRYPTION_KEY not set
        Script->>OpenSSL: openssl rand -base64 32
        OpenSSL-->>Script: Random 32-byte string
        Script->>Env: export DATA_ENCRYPTION_KEY=...
    end
```

**Key Generation Commands in `railway/start.sh`:**
- `RSA_PRIVATE_KEY`: `openssl genrsa 2048` at [railway/start.sh:10]()
- `DATA_ENCRYPTION_KEY`: `openssl rand -base64 32` at [railway/start.sh:13]()

**Sources:** [railway/start.sh:8-14]()

### Manual Generation

For production environments, keys can be generated manually. The backend `MustInit()` function strictly validates the `JWT_SECRET` length (minimum 32 bytes) to prevent brute-force attacks [config/config.go:19]().

```bash
# Generate JWT secret
openssl rand -base64 32

# Generate AES encryption key
openssl rand -base64 32

# Generate RSA private key
openssl genrsa 2048

# Format RSA key for .env (single-line with \n)
openssl genrsa 2048 | awk '{printf "%s\\n", $0}'
```

**Sources:** [.env.example:21-38](), [config/config.go:90-101]()

## Key Storage and Security

### File-Based Storage (.env)

For Docker Compose and local deployments, keys are stored in the `.env` file located at the repository root.

#### Security Requirements

| Requirement | Implementation | Location |
|-------------|----------------|----------|
| File Permissions | `chmod 600` (owner read/write only) | [start.sh:170]() |
| Version Control Exclusion | Listed in `.gitignore` | [.gitignore:34]() |
| Insecure Value Rejection | `MustInit()` panics on default/short secrets | [config/config.go:93-101]() |

#### File Format

The `.env` file uses simple `KEY=VALUE` format. Note that `RSA_PRIVATE_KEY` must be quoted and have actual newlines replaced with `\n` literal escape sequences for environment variable compatibility [start.sh:152-153]().

**Sources:** [.env.example:1-66](), [.gitignore:34](), [start.sh:150-156]()

### Environment Variable Storage

For containerized deployments, keys are passed as environment variables. The `docker-compose.yml` file bind-mounts the `.env` file to allow the system to persist generated credentials (e.g., for the beginner onboarding flow) [docker-compose.yml:15-20](). For Railway, keys are directly set as environment variables [Dockerfile.railway:32]().

**Sources:** [docker-compose.yml:14-24](), [Dockerfile.railway:32](), [config/config.go:64-120]()

### Excluded from Version Control

The `.gitignore` file ensures sensitive key material and encrypted data are never committed:

```gitignore
# 环境变量
.env

# 密钥和敏感文件
secrets/
*.key
*.pem
rsa_key*

# 加密相关
DATA_ENCRYPTION_KEY=*
*.enc
```

**Sources:** [.gitignore:34-75]()

## Key Lifecycle Management

### Initial Key Setup

The initialization sequence is handled by the `start.sh` script (or `railway/start.sh`) and the backend `main.go`:

1. `check_encryption()` (in `start.sh`) or direct environment variable check (in `railway/start.sh`) - Script validates/generates keys [start.sh:129-171](), [railway/start.sh:8-14]().
2. `config.MustInit()` - Backend loads configuration and validates `JWT_SECRET` strength [main.go:44]().
3. `crypto.NewCryptoService()` - Backend initializes AES service using `DATA_ENCRYPTION_KEY` [main.go:50]().
4. `auth.SetJWTSecret()` - Backend configures JWT signing using `JWT_SECRET` [main.go:95]().

**Sources:** [start.sh:129-203](), [railway/start.sh:8-14](), [main.go:44-96]()

### Key Rotation Impact Analysis

| Key Type | Rotation Impact | Recovery Procedure |
|----------|-----------------|-------------------|
| `JWT_SECRET` | All active sessions invalidated | Users must re-login. |
| `DATA_ENCRYPTION_KEY` | Cannot decrypt existing database records | Must restore from backup or re-enter sensitive data. |
| `RSA_PRIVATE_KEY` | Cannot decrypt in-flight API keys | Users must re-submit API keys from the UI. |

**Sources:** [config/config.go:90-101](), [main.go:50-54]()

### Cross-Platform Key Management

The `set_env_var()` function in `start.sh` handles cross-platform key updates using platform-specific `sed` syntax to accommodate differences between GNU sed (Linux) and BSD sed (macOS) [start.sh:111-116]().

**Sources:** [start.sh:107-124]()

## Security Best Practices

### Key Protection Checklist

- [x] **Minimum JWT Strength**: 32 bytes required [config/config.go:19]().
- [x] **Default Secret Rejection**: System refuses to boot with `default-jwt-secret-change-in-production` [config/config.go:96-98]().
- [x] **File Permissions**: `.env` restricted to `600` [start.sh:170]().
- [x] **Version Control**: Keys and `.enc` files blocked by `.gitignore` [.gitignore:34-75]().

### Telemetry and Installation ID

While not an encryption key, the system generates a unique `installation_id` (UUID) stored in the database to track anonymous usage statistics if `EXPERIENCE_IMPROVEMENT` is enabled [main.go:171-191]().

**Sources:** [main.go:171-191](), [config/config.go:117-119]()

## Common Key Management Issues

### Issue: Insecure JWT Secret
**Symptom**: Backend panics with `JWT_SECRET matches the insecure default`.
**Cause**: The `.env` file contains the placeholder secret from the template.
**Solution**: Run `./start.sh` to auto-generate a secure key or use `openssl rand -base64 32` [config/config.go:96-98]().

### Issue: RSA Key Newlines
**Symptom**: Backend fails to parse `RSA_PRIVATE_KEY`.
**Cause**: RSA keys in `.env` must use literal `\n` instead of actual newlines.
**Solution**: The `start.sh` script automatically handles this formatting [start.sh:152-153]().

**Sources:** [config/config.go:93-101](), [start.sh:150-156]()

---

# Page: Authentication & Rate Limiting

# Authentication & Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/server.go](api/server.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [auth/auth.go](auth/auth.go)
- [config/config.go](config/config.go)
- [crypto/crypto.go](crypto/crypto.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)

</details>



## Purpose and Scope

This document describes NOFX's JWT-based authentication system, including token generation, validation, middleware implementation, and user session management. The authentication system secures API endpoints and manages user identity throughout the application lifecycle. It also covers per-IP rate limiting for authentication endpoints and the Cross-Origin Resource Sharing (CORS) policy.

NOFX is designed as a single-user system. Registration is typically restricted after the initial setup to secure the instance. The system also includes specialized handling for sensitive data via transport encryption and masking to prevent exposure in logs.

---

## System Architecture

The authentication system is built around JSON Web Tokens (JWT) and consists of three main components:

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| **Authentication Middleware** | Validates tokens and protects routes | `auth/auth.go` |
| **User Context** | Manages frontend auth state and login flows | [web/src/contexts/AuthContext.tsx]() |
| **Token Management** | Generates, validates, and blacklists tokens | [auth/auth.go]() |
| **Sensitive Data Masking**| Prevents PII/Key leakage in logs | [api/utils.go]() |
| **Rate Limiting** | Throttles authentication attempts per IP | [api/ratelimit.go](), [api/server.go]() |
| **CORS Policy** | Manages cross-origin access to the API | [api/server.go]() |

### Authentication Flow Architecture

```mermaid
graph TB
    subgraph "Client Layer (React)"
        AuthContext["AuthContext.tsx<br/>login() / register()"]
        HttpClient["httpClient.ts<br/>401 Interceptor"]
    end
    
    subgraph "API Server (Go)"
        AuthLimiter["ipRateLimiter<br/>(Login/Register)"]
        PublicAuthRoutes["Public Auth Routes<br/>/api/login<br/>/api/register<br/>/api/admin-login"]
        AuthMiddleware["authMiddleware<br/>JWT Validation"]
        ProtectedRoutes["Protected Routes<br/>/api/my-traders<br/>/api/models"]
        CORS["corsMiddleware"]
    end
    
    subgraph "Authentication Layer - auth/"
        JWTService["auth.GenerateJWT()<br/>auth.ValidateJWT()"]
        TokenBlacklist["auth.tokenBlacklist<br/>In-Memory Store"]
        Hashing["auth.HashPassword()<br/>auth.CheckPassword()"]
    end
    
    subgraph "Data Layer"
        UserStore["store.UserStore"]
        DB[("Database")]
    end
    
    Client -- "HTTP Request" --> CORS
    CORS -- "Allowed" --> AuthLimiter
    AuthLimiter -- "Rate Limited" --> PublicAuthRoutes
    PublicAuthRoutes --> JWTService
    JWTService -->|"JWT Token"| AuthContext
    AuthContext -->|"localStorage"| BrowserStorage[("Local Storage")]
    
    AuthContext -->|"Authorization: Bearer"| AuthMiddleware
    AuthMiddleware --> JWTService
    AuthMiddleware --> TokenBlacklist
    AuthMiddleware -->|"Set user_id in context"| ProtectedRoutes
    
    HttpClient -->|"On 401 Event"| AuthContext
    AuthContext -->|"Clear State"| BrowserStorage
```

**Sources:** [web/src/contexts/AuthContext.tsx:125-159](), [web/src/contexts/AuthContext.tsx:81-95](), [auth/auth.go:85-119](), [api/server.go:40-41](), [api/server.go:53-56]()

---

## JWT Token System

NOFX uses JSON Web Tokens (JWT) for stateless authentication. Tokens are signed with a secret key configured via `auth.SetJWTSecret` during system startup. The secret key is loaded from the `JWT_SECRET` environment variable and is validated for minimum length and uniqueness during configuration initialization to prevent insecure defaults [config/config.go:90-101]().

### Token Structure and Claims

| Claim | Type | Description |
|-------|------|-------------|
| `user_id` | string | Unique user identifier |
| `email` | string | User's email address |
| `exp` | int64 | Expiration (Fixed at 24 hours) |
| `iss` | string | Issuer ("nofxAI") |

The `auth.Claims` struct defines these fields for use with the `github.com/golang-jwt/jwt/v5` library [auth/auth.go:66-70](). Tokens are generated using `auth.GenerateJWT` [auth/auth.go:85-99]() and validated with `auth.ValidateJWT` [auth/auth.go:102-119]().

**Sources:** [auth/auth.go:65-70](), [auth/auth.go:85-99](), [auth/auth.go:26-28](), [config/config.go:90-101]()

---

## Authentication Middleware

The system protects routes by validating JWT tokens. The middleware extracts the token from the `Authorization` header, validates it against the `JWTSecret`, and checks if it has been blacklisted.

### Token Validation Logic

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "Go Auth Middleware"
    participant JWT as "auth.ValidateJWT"
    participant BL as "auth.IsTokenBlacklisted"
    
    Client->>Middleware: Request (Header: Bearer <token>)
    Middleware->>JWT: ValidateJWT(token)
    
    alt Invalid Signature or Expired
        JWT-->>Middleware: error
        Middleware-->>Client: 401 Unauthorized
    end
    
    Middleware->>BL: IsTokenBlacklisted(token)
    
    alt Token in Blacklist
        BL-->>Middleware: true
        Middleware-->>Client: 401 Unauthorized
    end
    
    Middleware->>Client: 200 OK / Proceed to Handler
```

**Sources:** [auth/auth.go:102-119](), [auth/auth.go:52-63]()

---

## User Registration & Login Flow

### Frontend Auth Provider
The `AuthProvider` in [web/src/contexts/AuthContext.tsx]() manages the user's session. It initializes by checking `localStorage` for `auth_token` and `auth_user`.

*   **Login**: Sends credentials to `/api/login`. On success, it calls `handlePostAuthSuccess`, which stores the token and redirects the user [web/src/contexts/AuthContext.tsx:97-123]().
*   **401 Handling**: The `httpClient` emits an `unauthorized` event when the backend returns a 401. The `AuthProvider` listens for this to clear local state [web/src/contexts/AuthContext.tsx:81-95]().

### Admin Login
NOFX supports an `admin-login` endpoint for simplified access in specific deployment scenarios, returning a token for an "admin" user ID [web/src/contexts/AuthContext.tsx:161-200]().

**Sources:** [web/src/contexts/AuthContext.tsx:59-62](), [web/src/contexts/AuthContext.tsx:137-143]()

---

## Logout & Token Blacklist

NOFX implements logout via an in-memory token blacklist. This invalidates tokens before their natural expiration.

### Blacklist Mechanism
When a user logs out, the token is added to `auth.tokenBlacklist`.
*   **Thread Safety**: Uses `sync.RWMutex` to manage concurrent access to the blacklist [auth/auth.go:17-20]().
*   **Automatic Cleanup**: To prevent memory exhaustion, the blacklist has a capacity of 100,000 entries. If exceeded, it performs a sweep to remove expired tokens [auth/auth.go:31-49]().
*   **Lazy Cleanup**: `auth.IsTokenBlacklisted` also removes the specific token if it is found to be expired during a check [auth/auth.go:55-59]().

**Sources:** [auth/auth.go:17-23](), [auth/auth.go:31-49]()

---

## Password Hashing & Sensitive Data

### Password Hashing
NOFX uses `bcrypt` for secure password storage.
*   **Hashing**: `auth.HashPassword` uses `bcrypt.DefaultCost` [auth/auth.go:73-76]().
*   **Verification**: `auth.CheckPassword` compares the plain text against the stored hash [auth/auth.go:79-82]().

### Data Masking
To prevent sensitive information from appearing in system logs, the `api` package provides masking utilities:
*   **MaskSensitiveString**: Shows only the first and last 4 characters of keys [api/utils.go:7-16]().
*   **MaskEmail**: Partially obfuscates email addresses while preserving the domain [api/utils.go:87-101]().
*   **Sanitization Helpers**: `api.SanitizeModelConfigForLog` and `api.SanitizeExchangeConfigForLog` ensure that `api_key`, `secret_key`, and private keys are masked before logging [api/utils.go:21-84](). This is also tested to ensure no plaintext secrets are leaked [api/utils_test.go:183-216]().

**Sources:** [api/utils.go:15](), [api/utils.go:26](), [api/utils.go:49-65](), [api/utils_test.go:183-216]()

---

## Transport Encryption Layer

Beyond JWT, NOFX supports an optional Transport Encryption layer for sensitive fields (like API keys) during transit.

*   **RSA-OAEP**: The client fetches the server's public key via `/api/crypto/public-key` [web/src/lib/crypto.ts:169-180](). The server's public key is derived from the `RSA_PRIVATE_KEY` environment variable [crypto/crypto.go:77-87]().
*   **One-Way Encryption**: The client encrypts sensitive data using the server's public key. There is **deliberately no public decrypt endpoint** to prevent the server from becoming a decryption oracle [api/crypto_handler.go:57-64](), [api/server_test.go:17-35]().
*   **AES-GCM**: Data is actually encrypted with a generated AES key, which is then wrapped with the RSA public key [web/src/lib/crypto.ts:98-155]().

**Sources:** [api/crypto_handler.go:47-53](), [web/src/lib/crypto.ts:139-145](), [api/server_test.go:22-26](), [crypto/crypto.go:77-87]()

---

## Rate Limiting

NOFX implements per-IP rate limiting specifically for authentication-related endpoints (login and registration) to mitigate brute-force attacks.

### `ipRateLimiter` Implementation

The `api.ipRateLimiter` struct manages rate limiting using a `rate.Limiter` from the `golang.org/x/time/rate` package.
*   **Initialization**: An `ipRateLimiter` is created in `api.NewServer` [api/server.go:53-56](). It allows a small burst (e.g., 8 attempts) and then throttles to a sustained rate (e.g., 1 attempt every 6 seconds) per IP address. This is designed to be generous for human users but hostile to automated brute-force attempts.
*   **Middleware**: The `api.rateLimitMiddleware` function (defined in [api/ratelimit.go]()) is used to apply this limiter to specific routes. It extracts the client's IP address and checks if a request is allowed. If not, it returns an `HTTP 429 Too Many Requests` status.
*   **Cleanup**: The `ipRateLimiter` includes a background goroutine that periodically cleans up inactive IP entries from its internal map to prevent memory leaks [api/ratelimit.go:50-60]().

### Rate Limiting Flow

```mermaid
graph TD
    A[Client Request] --> B{Is Auth Endpoint?};
    B -- Yes --> C{Extract IP Address};
    C --> D{Check IP Rate Limiter};
    D -- Allowed --> E[Proceed to Handler];
    D -- Not Allowed --> F[Return 429 Too Many Requests];
    B -- No --> E;
```

**Sources:** [api/server.go:53-56](), [api/ratelimit.go:50-60]()

---

## CORS Policy

Cross-Origin Resource Sharing (CORS) is handled by the `api.corsMiddleware` function. This middleware controls which origins are allowed to make requests to the API.

*   **Configuration**: The allowed origins are configured via the `CORS_ALLOWED_ORIGINS` environment variable [api/server.go:70-71]().
*   **Wildcard Warning**: Setting `CORS_ALLOWED_ORIGINS=*` enables a permissive mode, but a warning is logged because it makes stolen JWT tokens replayable from any site, which is insecure in production [api/server.go:94-96]().
*   **Default for Development**: If `CORS_ALLOWED_ORIGINS` is not set, it defaults to common localhost development origins (e.g., `http://localhost:3000`) [api/server.go:84-92]().
*   **Headers**: The middleware sets `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers`, and `Access-Control-Max-Age` [api/server.go:103-115]().
*   **Preflight Requests**: It handles `OPTIONS` preflight requests by immediately returning `HTTP 200 OK` [api/server.go:117-120]().

**Sources:** [api/server.go:69-122](), [api/server.go:40-41]()

---

# Page: Agent & Frontend Hardening

# Agent & Frontend Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bounty_claim.md](.github/ISSUE_TEMPLATE/bounty_claim.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [SECURITY.md](SECURITY.md)
- [api/server.go](api/server.go)
- [cli.go](cli.go)
- [config/config.go](config/config.go)
- [docker-compose.yml](docker-compose.yml)
- [docs/community/bounty-guide.md](docs/community/bounty-guide.md)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This page details the security hardening mechanisms implemented in the NOFX system focusing on:

- The Telegram agent's **default-deny allowlist** protecting against abuse and prompt injection.
- Restriction of **destructive or sensitive operations to CLI-only** ensuring local access only.
- Enforcement of **tenant scoping and Insecure Direct Object Reference (IDOR) checks** across API routes to prevent unauthorized access across tenants.
- **Frontend iframe sandboxing** with precise Content-Security-Policy and sandbox attribute configurations minimizing attack surface on embedded iframes.
- Documentation of security policies relevant to these areas.

This leaf page explains the implementation details of these defensive layers, how data flows through them, key classes and functions, and illustrates the system integration with mermaid diagrams.

---

## 1. Telegram Agent Default-Deny Allowlist

### Overview

The NOFX Telegram agent operates with a **default-deny security model** for all remote API calls initiated via Telegram messages. This design ensures that only explicitly allowed API calls (and types) are processed, drastically reducing the risk of remote command injection or exploitation.

### Implementation Details

- The Telegram agent is implemented in the `telegram` package, where incoming commands via bot messages are parsed in controlled handlers.
- The API call system uses an **allowlist**: only calls on this allowlist are accepted.
- The allowlist explicitly enumerates safe methods, disallowing unsafe or destructive operations over Telegram.
- This approach mitigates **prompt injection attacks** that might attempt to escalate privileges or execute arbitrary admin ops via crafted inputs.

### Data Flow and Key Functions

- Incoming Telegram messages flow into the agent's dispatcher (implementation details hidden here but traceable in the `telegram/agent/apicall.go`).
- `apicall.go` contains crucial code defining which API calls are permitted.
- Unauthorized calls are rejected, and the user receives a safe error message via the bot interface.

### Diagram: Telegram Agent Default-Deny Allowlist

```mermaid
graph LR
  TelegramUser["Telegram User"]
  BotHandler["Telegram Bot Message Handler<br/>telegram/agent/apicall.go"]
  Allowlist["Default-Deny Allowlist<br/>(Enumerated Safe API Calls)"]
  APIExecution["API Execution (if allowed)"]
  Rejection["Reject Unauthorized Calls"]

  TelegramUser --> BotHandler
  BotHandler --> Allowlist
  Allowlist --> APIExecution
  Allowlist --> Rejection
```

**Sources:** [telegram/agent/apicall.go]() (implicit from repo layout)

---

## 2. CLI-Only Destructive Operations

### Overview

NOFX restricts certain sensitive or destructive operations—such as account wipe or reset—to **CLI-only access** on the backend server, blocking any such commands from being issued remotely via the API or UI.

### Implementation Details

- The CLI commands are defined in `cli.go` and executed locally.
- For example, account reset requests from the login page surface only an instructional message guiding users on how to perform these tasks locally rather than exposing endpoints.
- This design narrows the attack surface; dangerous operations cannot be triggered over the network, even if an attacker manages to authenticate or send malformed requests.

### Example Integration in UI

- In the React `LoginPage` (frontend), the reset account button triggers a toast instructing to use the local CLI command (`nofx reset-account`) rather than sending an API request [web/src/components/auth/LoginPage.tsx:39-47]().
- This coincides with the backend **not exposing an unauthenticated destructive API route** for account reset [api/server.go:39-60]().

### Illustration: CLI-Only Destructive Ops Workflow

```mermaid
sequenceDiagram
    participant User as Frontend User
    participant Frontend as React LoginPage
    participant Backend as API Server
    participant CLI as Local CLI Interface

    User->>Frontend: Click "Reset Account" Button
    Frontend->>User: Show CLI Reset Command Instruction (Toast)
    User->>CLI: Run 'nofx reset-account' Locally
    CLI-->>Backend: Direct local DB command (no HTTP)
    Backend-->>CLI: Perform Reset Safely
```

**Sources:** [web/src/components/auth/LoginPage.tsx:39-47](), [cli.go:25-60]() (not shown but described in existing page content), [api/server.go:140-160]()

---

## 3. Tenant Scoping and IDOR Checks

### Overview

NOFX supports multi-tenant operation, where individual users and their traders/data must be strictly isolated from others. This leverages **tenant scoping and IDOR (Insecure Direct Object Reference) checks** at the API server routing and business logic layers.

### Implementation Details

- The API server enforces tenant scoping by validating that all resource IDs (e.g., trader IDs) belong to the authenticated user.
- The `Server` struct in `api/server.go` wires routes and handlers with middleware that:
  - Extracts and validates JWT tokens for authentication.
  - Checks that requested resource IDs are within the authorized tenant's scope.
  - Rejects any requests attempting to access or modify resources outside their ownership.
- The route setup uses protected route groups that ensure these tenant boundaries.

### Key Functions and Flow

- Authentication middleware decodes and verifies JWT tokens [auth.go: inferred].
- Handlers extract user context from JWT and enforce query parameters/URL path data belonging to the same tenant.
- Unauthorized cross-tenant accesses are responded with HTTP 403 errors.

### Diagram: Tenant Scoping and IDOR Prevention Flow

```mermaid
graph TD
  Client["Authenticated Client"]
  API["API Server<br/>api/server.go: setupRoutes()"]
  Auth["JWT Authentication Middleware<br/>auth.ValidateJWT"]
  TenantCheck["Tenant Scoping & IDOR Checks<br/>Validate ownership of resource IDs"]
  DB["Database<br/>store package"]
  Resource["Trader/Strategy/Account Resource"]

  Client --> API
  API --> Auth --> TenantCheck
  TenantCheck -->|Valid| Resource
  TenantCheck -->|Invalid| API
  TenantCheck --> DB
```

**Sources:** [api/server.go:126-176](), inferred auth middleware from existing doc

---

## 4. Frontend iframe Sandboxing and Security Policy

### Overview

The NOFX web frontend embeds external resources such as the Vergex strategy market page via iframes. To harden security:

- The iframe is sandboxed with a restrictive set of permissions.
- A **Content-Security-Policy (CSP)** with strict `frame-ancestors` is applied to restrict origins that may embed NOFX or be embedded by NOFX.
- The iframe disables dangerous features like top-level navigation and clipboard writes to prevent UI redress attacks.

### Implementation Details

- The `StrategyMarketPage.tsx` React component includes an iframe embedding `https://vergex.trade/explore` with the following security attributes [web/src/pages/StrategyMarketPage.tsx:19-41]():
  - `sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox"`
  - `allow="fullscreen"` only, dropping `clipboard-write`.
  - `referrerPolicy="strict-origin-when-cross-origin"` to tighten referrer leakage.
- The embedded third-party site sets a CSP `frame-ancestors` directive listing allowed NOFX origins to guard against clickjacking.

### Security Benefits

- Prevents embedded iframe from escaping sandbox.
- Protects the NOFX parent app from being redirected or manipulated via the iframe.
- Limits the third-party embedded page's abilities to scripts and same-origin actions only.
- Eliminates vector for clipboard hijack attacks.

### Diagram: Frontend iframe Sandboxing Setup

```mermaid
graph LR
  NOFXShell["NOFX Frontend Shell"]
  IFrame["<iframe> embedding https://vergex.trade/explore"]
  SandboxAttrs["Sandbox Attributes:<br/>allow-scripts,<br/>allow-same-origin,<br/>allow-forms,<br/>allow-popups,<br/>allow-popups-to-escape-sandbox"]
  CSP["Content-Security-Policy frame-ancestors:<br/>'self' https://nofxos.ai https://www.nofxos.ai http://localhost:3000"]
  ReferrerPolicy["Referrer Policy:<br/>strict-origin-when-cross-origin"]

  NOFXShell --> IFrame
  IFrame --> SandboxAttrs
  IFrame --> CSP
  IFrame --> ReferrerPolicy
```

**Sources:** [web/src/pages/StrategyMarketPage.tsx:14-42]()

---

## 5. Frontend Security Policy Documentation and Best Practices

### Additional Notes

- The frontend UI strictly enforces **login-required overlays and route guards** (e.g., `AppRoutes` and `AuthContext`) to ensure sensitive pages aren't accessible without authentication.
- The API server enables CORS **with an allowlist loaded from environment variables**, defaulting to localhost origins for development, and issuing warnings if configured insecurely [api/server.go:65-123]().
- Destructive or secret-exposing routes are either **hidden or require strict authentication**.
- Rate limiting on sensitive auth endpoints is implemented to defend against brute force login attempts [api/server.go:30, api/server.go:56-66]().

---

## Summary Diagram: Agent & Frontend Hardening — Concept to Code Mapping

```mermaid
graph TD
  subgraph "Agent Security"
    TelegramBot["Telegram Agent<br/>telegram/agent/apicall.go"]
    Allowlist["Default-Deny Allowlist"]
    CLIOnlyOps["CLI Only Destructive Ops<br/>cli.go & web/src/components/auth/LoginPage.tsx"]
  end
  subgraph "Backend API Security"
    APIServer["API Server<br/>api/server.go"]
    TenantChecks["Tenant Scoping & IDOR Checks"]
    AuthMiddleware["JWT Validation<br/>auth package"]
    RateLimiter["IP Rate Limiting"]
  end
  subgraph "Frontend Security"
    FEAuth["LoginPage.tsx<br/>Login / CLI Reset Guidance"]
    IFreamedPage["StrategyMarketPage.tsx<br/>iframe sandboxing"]
    CSPSettings["Content Security Policies"]
  end

  TelegramBot --> Allowlist
  Allowlist --> APIServer

  CLIOnlyOps --- FEAuth
  CLIOnlyOps --- APIServer

  APIServer --> AuthMiddleware
  APIServer --> TenantChecks
  APIServer --> RateLimiter

  FEAuth ---> APIServer

  IFreamedPage --> CSPSettings
```

---

## References

- `telegram/agent/apicall.go` for Telegram API allowlist enforcement.
- `cli.go` for command-line restricted destructive commands.
- `web/src/components/auth/LoginPage.tsx` for UI guidance on CLI-only destructive operations.
- `api/server.go` for API server setup, CORS, tenant scoping, and route protection.
- `web/src/pages/StrategyMarketPage.tsx` for iframe sandbox configuration.
- `config/config.go` and `.env.example` for related security flag settings.

---

**Sources:**  
[telegram/agent/apicall.go](), [cli.go:1-60](), [web/src/components/auth/LoginPage.tsx:39-47](), [api/server.go:20-176](), [web/src/pages/StrategyMarketPage.tsx:14-42](), [config/config.go:40-50](), [main.go:23-167]()

---

# Page: Operational Guide

# Operational Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)
- [LICENSE](LICENSE)
- [docs/MIGRATION_GUIDE.md](docs/MIGRATION_GUIDE.md)
- [docs/getting-started/README.md](docs/getting-started/README.md)
- [docs/getting-started/README.zh-CN.md](docs/getting-started/README.zh-CN.md)
- [docs/guides/TROUBLESHOOTING.md](docs/guides/TROUBLESHOOTING.md)
- [docs/guides/TROUBLESHOOTING.zh-CN.md](docs/guides/TROUBLESHOOTING.zh-CN.md)

</details>



This guide provides practical instructions for day-to-day operation of the NOFX AI Trading System. It covers system lifecycle management (starting, stopping, restarting), monitoring, health checks, log analysis, maintenance procedures, and troubleshooting common operational issues.

**Scope:** This page focuses on operational tasks after initial deployment. For installation and initial setup, see [Installation & Deployment](#2.1). For system architecture and component details, see [System Architecture](#3).

---

## Quick Reference

The primary tool for system operations is the `start.sh` convenience script, which wraps Docker Compose commands with validation and automation.

| Command | Purpose | Use Case |
|---------|---------|----------|
| `./start.sh start` | Start all services | Initial startup |
| `./start.sh stop` | Stop all services | Graceful shutdown |
| `./start.sh restart` | Restart services | Apply config changes |
| `./start.sh logs` | View all logs | Real-time monitoring |
| `./start.sh status` | Check service status | Health verification |
| `./start.sh update` | Update and rebuild | Apply git updates |
| `./start.sh clean` | Remove all containers/data | Complete reset |

**Sources:** [docs/getting-started/README.zh-CN.md:25-26](), [docs/getting-started/README.md:27-28]()

---

## Starting, Stopping & Updating

This section provides a high-level overview of managing the NOFX system's lifecycle. For detailed instructions on starting, stopping, and updating your NOFX instance, including `start.sh` commands, Makefile targets, Docker Compose lifecycle management, and key regeneration procedures, refer to the dedicated child page.

For details, see [Starting, Stopping & Updating](#8.1).

### Starting the System

The `start.sh` script performs automated validation and setup before launching containers via `docker compose`. It checks for the existence of `.env`, validates encryption keys, and ensures the `data/` directory exists for SQLite persistence.

**Startup Validation Flow:**

```mermaid
flowchart TD
    Start["./start.sh start"] --> CheckDocker["check_docker()"]
    CheckDocker --> DetectCompose["detect_compose_cmd()"]
    DetectCompose --> CheckEnv["check_env()"]
    CheckEnv --> CheckEncryption["check_encryption()"]
    CheckEncryption --> CheckDatabase["check_database()"]
    CheckDatabase --> StartFunc["start() function"]
    StartFunc --> ReadEnvVars["read_env_vars()"]
    ReadEnvVars --> BuildCheck{"--build flag?"}
    BuildCheck -->|Yes| ComposeUpBuild["$COMPOSE_CMD up -d --build"]
    BuildCheck -->|No| ComposeUp["$COMPOSE_CMD up -d"]
    
    subgraph "Key Generation (check_encryption)"
    CheckEncryption --> JWTMissing{"JWT_SECRET missing?"}
    JWTMissing -->|Yes| GenJWT["openssl rand -base64 32"]
    JWTMissing -->|No| AESCheck{"DATA_ENCRYPTION_KEY missing?"}
    GenJWT --> AESCheck
    AESCheck -->|Yes| GenAES["openssl rand -base64 32"]
    AESCheck -->|No| RSACheck{"RSA_PRIVATE_KEY missing?"}
    GenAES --> RSACheck
    RSACheck -->|Yes| GenRSA["openssl genrsa 2048"]
    end
```

**Sources:** [docs/getting-started/README.md:27-28]()

### Stopping the System

The system implements a graceful shutdown period, allowing the Go backend to trigger clean exit routines for all active `AutoTrader` instances and close database connections.

**Sources:** [docs/getting-started/README.zh-CN.md:25-26]()

---

## Monitoring, Logs & Debugging

NOFX provides built-in health monitoring through HTTP endpoints and Docker-native health checks. Logs are the primary tool for diagnosing trading anomalies and system errors. For detailed monitoring best practices, log locations, and advanced debugging techniques, refer to the dedicated child page.

For details, see [Monitoring, Logs & Debugging](#8.2).

### Service Status

The system uses `wget` to probe the internal API health endpoint.

| Service | Health Check Command | Interval | Start Period |
|---------|----------------------|----------|--------------|
| **Backend (nofx)** | `wget ... http://localhost:8080/api/health` | 30s | 60s |
| **Frontend (nofx-frontend)** | `wget ... http://127.0.0.1/health` | 30s | 5s |

**Sources:** [docs/guides/TROUBLESHOOTING.md:13]()

### Backend Health Entity Mapping

The backend's health status is determined by the availability of its REST API.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    "Health Status"
    "API Availability"
    "Container Liveness"
    end

    subgraph "Code Entity Space"
    HEALTH_ROUTE["/api/health"]
    DOCKER_HC["docker-compose.yml: healthcheck"]
    WGET["wget --spider"]
    end

    "Health Status" --- HEALTH_ROUTE
    "API Availability" --- HEALTH_ROUTE
    "Container Liveness" --- DOCKER_HC
    DOCKER_HC --- WGET
```

**Sources:** [docs/guides/TROUBLESHOOTING.md:13]()

### Log Storage
*   **Console Logs:** Streamed via Docker.
*   **File Logs:** Written to `data/nofx_YYYY-MM-DD.log`.
*   **Decision Logs:** Raw AI decision JSON files are stored in `decision_logs/` [docs/guides/TROUBLESHOOTING.md:88-92]().

### Log Access Commands

| Command | Description |
|---------|-------------|
| `docker compose logs -f nofx` | Follow backend API and trading engine logs |
| `docker compose logs nofx-frontend` | View frontend Nginx and proxy logs |
| `tail -f data/*.log` | Follow the persisted log file on host |

**Sources:** [docs/guides/TROUBLESHOOTING.md:59-64]()

---

## Troubleshooting Common Issues

Trading in volatile markets requires quick resolution of operational blockers. This section provides a high-level overview of common issues. For a comprehensive list of errors, their root causes, and detailed solutions, refer to the dedicated child page.

For details, see [Troubleshooting Common Issues](#8.3).

### Common Trading Blockers

| Symptom | Root Cause | Resolution |
|---------|------------|------------|
| **Only Shorting** | Binance One-way Mode active | Switch to **Hedge Mode** [docs/guides/TROUBLESHOOTING.md:22-33]() |
| **Code -4061** | Position Side Mismatch | Switch to **Hedge Mode** [docs/guides/TROUBLESHOOTING.md:46-51]() |
| **Leverage Error** | Subaccount limits | Reduce leverage to <= 5x [docs/guides/TROUBLESHOOTING.md:54-67]() |
| **Timestamp Error** | System clock drift | Sync time via `ntpdate` [docs/guides/TROUBLESHOOTING.md:276-302]() |

**Sources:** [docs/guides/TROUBLESHOOTING.md:20-229]()

### Security Configuration Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    "API Key Protection"
    "Session Security"
    "Transport Security"
    end

    subgraph "Code Entity Space"
    AES_KEY["DATA_ENCRYPTION_KEY"]
    JWT["JWT_SECRET"]
    RSA_KEY["RSA_PRIVATE_KEY"]
    TRANS_ENC["TRANSPORT_ENCRYPTION"]
    end

    "API Key Protection" --- AES_KEY
    "Session Security" --- JWT
    "Transport Security" --- RSA_KEY
    "Transport Security" --- TRANS_ENC
```

**Sources:** [docs/getting-started/README.md:79-83]()

---

# Page: Starting, Stopping & Updating

# Starting, Stopping & Updating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/pr-checks-comment.yml](.github/workflows/pr-checks-comment.yml)
- [.github/workflows/pr-docker-check.yml](.github/workflows/pr-docker-check.yml)
- [.github/workflows/pr-docker-compose-healthcheck.yml](.github/workflows/pr-docker-compose-healthcheck.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cli.go](cli.go)
- [docker-compose.stable.yml](docker-compose.stable.yml)
- [docker-compose.yml](docker-compose.yml)
- [install-stable.sh](install-stable.sh)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)

</details>



## Purpose and Scope

This page provides operational procedures for starting and stopping the NOFX AI Trading System. It covers the `start.sh` management script, Docker Compose orchestration, system initialization sequence, and graceful shutdown procedures.

For initial deployment and installation, see [Installation & Deployment](). For monitoring running services, see [Monitoring & Health Checks](). For viewing logs during operation, see [Logs & Debugging]().

---

## Quick Reference

| Command | Description | Usage |
|---------|-------------|-------|
| `./start.sh start` | Start all services | Default mode, reuses existing images |
| `./start.sh start --build` | Start with rebuild | Rebuilds Docker images before starting |
| `./start.sh stop` | Stop all services | Graceful shutdown, preserves data |
| `./start.sh restart` | Restart services | Equivalent to stop + start |
| `./start.sh status` | Check service status | Shows running containers and health |
| `./start.sh logs [service]` | View logs | Follow mode; optional service filter |
| `./start.sh clean` | Remove all containers and data | DESTRUCTIVE - prompts for confirmation |
| `./start.sh update` | Pull latest code and rebuild | Git pull + rebuild + restart |
| `./start.sh regenerate-keys` | Regenerate encryption keys | DESTRUCTIVE - invalidates encrypted data |
| `./start.sh help` | Show command help | Displays usage information |
| `docker compose up -d` | Direct Docker start | Alternative to start.sh |
| `docker compose down` | Direct Docker stop | Alternative to start.sh |

**Sources:** [start.sh:348-371]()

---

## Starting the System

### Using start.sh

The primary method for starting NOFX is the `start.sh` script, which handles environment validation, encryption key generation, and Docker orchestration.

**Basic startup:**
```bash
./start.sh start
```

**Startup with image rebuild:**
```bash
./start.sh start --build
```

The `start` command performs these operations in sequence:

1.  **Docker validation** - Detects `docker compose` or `docker-compose` command [start.sh:42-52]().
2.  **Environment file check** - Creates `.env` from `.env.example` if missing [start.sh:70-77]().
3.  **Encryption key generation** - Auto-generates missing `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY` [start.sh:129-171]().
4.  **Database directory creation** - Ensures `data/` directory exists with secure permissions [start.sh:195-203]().
5.  **Container orchestration** - Launches `nofx` (backend) and `nofx-frontend` containers [start.sh:208-237]().

### Start Command Flow

```mermaid
graph TD
    Start["./start.sh start"] --> CheckDocker["check_docker()"]
    CheckDocker --> DetectCompose["detect_compose_cmd()"]
    DetectCompose --> CheckEnv["check_env()"]
    CheckEnv --> EnvExists{".env exists?"}
    EnvExists -->|No| CopyEnv["cp .env.example .env"]
    EnvExists -->|Yes| CheckEncryption["check_encryption()"]
    CopyEnv --> CheckEncryption
    
    CheckEncryption --> ValidateJWT{"JWT_SECRET\nconfigured?"}
    ValidateJWT -->|No| GenJWT["openssl rand -base64 32"]
    ValidateJWT -->|Yes| ValidateAES{"DATA_ENCRYPTION_KEY\nconfigured?"}
    GenJWT --> ValidateAES
    
    ValidateAES -->|No| GenAES["openssl rand -base64 32"]
    ValidateAES -->|Yes| ValidateRSA{"RSA_PRIVATE_KEY\nconfigured?"}
    GenAES --> ValidateRSA
    
    ValidateRSA -->|No| GenRSA["openssl genrsa 2048"]
    ValidateRSA -->|Yes| CheckDB["check_database()"]
    GenRSA --> CheckDB
    
    CheckDB --> ReadEnv["read_env_vars()"]
    ReadEnv --> Build{"--build flag?"}
    Build -->|Yes| ComposeBuild["docker compose up -d --build"]
    Build -->|No| ComposeUp["docker compose up -d"]
    
    ComposeBuild --> Success["Service started"]
    ComposeUp --> Success
    
    Success --> ShowInfo["Display URLs:\nFrontend: localhost:3000\nBackend: localhost:8080"]
```

**Sources:** [start.sh:42-52](), [start.sh:70-77](), [start.sh:129-171](), [start.sh:195-203](), [start.sh:208-237]()

### System Initialization Sequence

Once containers start, the backend executes the following initialization sequence in `main.go`. This process bridges the system configuration in `.env` to the active Go entities like the `TraderManager` and `CryptoService`.

```mermaid
sequenceDiagram
    participant Script as "start.sh"
    participant Docker as "Docker Compose"
    participant Main as "main.go:main()"
    participant Config as "config.Init()"
    participant Crypto as "crypto.NewCryptoService()"
    participant DB as "store.NewWithConfig()"
    participant TM as "TraderManager"
    participant API as "api.Server"
    
    Script->>Docker: "docker compose up -d"
    Docker->>Main: "Start backend container"
    
    Note over Main: "Load .env variables"
    Main->>Main: "godotenv.Load()"
    
    Main->>Config: "config.Init()"
    Note over Config: "Load JWT_SECRET, DB config,<br/>API_SERVER_PORT from env"
    Config-->>Main: "Global config ready"
    
    Main->>Crypto: "NewCryptoService()"
    Note over Crypto: "Load RSA_PRIVATE_KEY,<br/>DATA_ENCRYPTION_KEY"
    Crypto-->>Main: "CryptoService instance"
    Main->>Crypto: "SetGlobalCryptoService()"
    
    Main->>DB: "NewWithConfig(DBConfig)"
    Note over DB: "Connect to SQLite/PostgreSQL<br/>Run migrations"
    DB-->>Main: "Store instance"
    
    Main->>TM: "NewTraderManager()"
    Main->>TM: "LoadTradersFromStore(st)"
    Note over TM: "Load all traders from DB<br/>Auto-start traders with IsRunning=true"
    TM-->>Main: "Traders loaded"
    
    Main->>API: "NewServer(tm, st, crypto, bm, port)"
    Main->>API: "server.Start()"
    Note over API: "Bind to :8080<br/>Register routes"
    
    API-->>Main: "HTTP server listening"
    
    Note over Main: "Setup signal handler<br/>Wait for SIGINT/SIGTERM"
```

**Sources:** [main.go:23-152](), [start.sh:208-237](), [docker-compose.yml:3-35]()

### Key Initialization Steps

The initialization performs critical operations in a specific order:

1.  **Environment Loading**: `godotenv.Load()` loads the `.env` file [main.go:24-25]().
2.  **Configuration Initialization**: `config.Init()` reads `JWT_SECRET`, `DB_TYPE`, `API_SERVER_PORT`, and other parameters [main.go:34-37]().
3.  **Encryption Service Setup**: `crypto.NewCryptoService()` initializes with `RSA_PRIVATE_KEY` and `DATA_ENCRYPTION_KEY`. `crypto.SetGlobalCryptoService()` makes it globally available for `EncryptedString` decryption [main.go:39-46]().
4.  **Database Connection**: `store.NewWithConfig()` connects to SQLite (`data/data.db`) or PostgreSQL and runs automatic migrations via GORM [main.go:48-82]().
5.  **TraderManager Initialization**: `manager.NewTraderManager()` creates the in-memory registry, and `LoadTradersFromStore()` loads and auto-starts traders with `IsRunning=true` [main.go:99-109]().
6.  **API Server Startup**: `api.NewServer()` creates the Gin HTTP server, and `server.Start()` binds to the configured port (default 8080) [main.go:132-137]().

**Sources:** [main.go:23-152](), [start.sh:129-171]()

---

## Stopping the System

### Graceful Shutdown

To stop all services gracefully:

```bash
./start.sh stop
```

This executes `docker compose stop`, which sends `SIGTERM` to all containers and waits for them to shut down [start.sh:242-246]().

### Signal Handling in Backend

The backend implements graceful shutdown via signal handling in `main.go`:

```mermaid
graph LR
    Signal["SIGINT or SIGTERM"] --> Channel["quit channel"]
    Channel --> BlockRelease["main() unblocks at <-quit"]
    BlockRelease --> StopAll["traderManager.StopAll()"]
    
    StopAll --> StopT1["Stop Trader 1<br/>AutoTrader.Stop()"]
    StopAll --> StopT2["Stop Trader 2<br/>AutoTrader.Stop()"]
    StopAll --> StopTN["Stop Trader N<br/>AutoTrader.Stop()"]
    
    StopT1 --> Wait1["Wait for goroutine"]
    StopT2 --> Wait2["Wait for goroutine"]
    StopTN --> WaitN["Wait for goroutine"]
    
    Wait1 --> Exit["Process exits cleanly"]
    Wait2 --> Exit
    WaitN --> Exit
```

**Sources:** [main.go:139-152]()

### Shutdown Sequence Details

The shutdown process follows this sequence:

1.  **Signal Reception**: `signal.Notify` listens for `SIGINT` or `SIGTERM`. The main goroutine blocks at `<-quit` [main.go:139-144]().
2.  **Shutdown Logging**: Logs that the shutdown signal was received [main.go:147]().
3.  **Trader Shutdown**: `traderManager.StopAll()` is called to stop all active `AutoTrader` instances [main.go:150]().
4.  **Exit Confirmation**: Logs safe shutdown and exits [main.go:151]().

**Sources:** [main.go:139-152]()

### Container Shutdown Behavior

When Docker sends `SIGTERM`:
*   **Backend container (`nofx-trading`)**: Signal handler triggers, traders stop within a 30s grace period [docker-compose.yml:9](), and the process exits.
*   **Frontend container (`nofx-frontend`)**: Nginx terminates gracefully, and serving stops.
*   **Database**: SQLite files close safely; PostgreSQL connections close.

The `stop_grace_period: 30s` configuration in `docker-compose.yml` allows the backend to complete in-progress operations before forced termination [docker-compose.yml:9]().

---

## Restarting the System

### Quick Restart

To restart without rebuilding:

```bash
./start.sh restart
```

This executes `docker compose restart`, which stops containers via `SIGTERM`, waits for graceful shutdown, and restarts them [start.sh:249-255]().

### Full Restart with Rebuild

For code changes or dependency updates:

```bash
./start.sh stop
./start.sh start --build
```

The `--build` flag forces Docker to rebuild the Go backend image from the source [start.sh:223-225]().

---

## Direct Docker Compose Usage

For users preferring direct Docker Compose commands:

*   **Start services**: `docker compose up -d`
*   **Stop services**: `docker compose stop`
*   **Remove containers (keeps data)**: `docker compose down`
*   **Remove containers and volumes (DESTRUCTIVE)**: `docker compose down -v`
*   **Rebuild and start**: `docker compose up -d --build`
*   **View running containers**: `docker compose ps`
*   **View logs**: `docker compose logs -f nofx` (Backend) or `docker compose logs -f nofx-frontend` (Frontend)

**Sources:** [start.sh:42-52](), [docker-compose.yml:3-56]()

---

## Advanced Management Commands

### Cleaning System State

The `clean` command removes all containers, volumes, and data:

```bash
./start.sh clean
```

This command prompts for confirmation before executing `docker compose down -v` [start.sh:284-294]().

### Updating the System

The `update` command pulls the latest code and rebuilds:

```bash
./start.sh update
```

It executes `git pull` followed by `docker compose up -d --build` [start.sh:299-304]().

### Regenerating Encryption Keys

The `regenerate-keys` command creates new encryption keys:

```bash
./start.sh regenerate-keys
```

It prompts for confirmation, then generates a new `JWT_SECRET`, `DATA_ENCRYPTION_KEY`, and `RSA_PRIVATE_KEY`, updating the `.env` file [start.sh:309-343]().

**Warning:** All existing encrypted data (API keys, secrets) will become unreadable after key regeneration.

---

## Service Health Checks

Both services include health check configurations in `docker-compose.yml`:

### Backend Health Check
The backend health check uses `wget` to probe the `/api/health` endpoint [docker-compose.yml:31](). It checks every 30 seconds and allows a 60-second start period [docker-compose.yml:32-35]().

### Frontend Health Check
The frontend health check probes the internal Nginx health endpoint [docker-compose.yml:51](). It has a shorter start period of 5 seconds [docker-compose.yml:55]().

**Sources:** [docker-compose.yml:30-35](), [docker-compose.yml:50-55]()

---

## Environment Variables and Ports

Default ports are read by `start.sh` from `.env` [start.sh:176-190]():

*   `NOFX_FRONTEND_PORT`: Default `3000` [start.sh:184]().
*   `NOFX_BACKEND_PORT`: Default `8080` [start.sh:185]().

The backend uses these ports for service binding [docker-compose.yml:11,45]().

**Sources:** [start.sh:176-190](), [docker-compose.yml:11,45](), [.env.example:8-12]()

---

# Page: Monitoring, Logs & Debugging

# Monitoring, Logs & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader_status.go](api/handler_trader_status.go)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker/Dockerfile.backend](docker/Dockerfile.backend)
- [install.sh](install.sh)
- [logger/config.go](logger/config.go)
- [logger/logger.go](logger/logger.go)
- [telemetry/experience.go](telemetry/experience.go)

</details>



This document covers the logging system in NOFX, including log locations, log levels, debugging techniques, and common log patterns. NOFX uses a centralized logging architecture based on `logrus` to provide structured, searchable, and human-readable diagnostic information. It also details the `/api/health` endpoint for service monitoring and the telemetry system for anonymous usage data collection.

---

## Monitoring Health Checks

NOFX services expose health check endpoints to allow external monitoring systems (like Docker or Kubernetes) to verify their operational status.

### Backend Health Check

The NOFX backend provides a simple HTTP endpoint to indicate its health.

- **Endpoint:** `/api/health`
- **Method:** `GET`
- **Response:** `{"status":"ok"}` if the service is running and responsive.

This endpoint is used by Docker's `HEALTHCHECK` instruction to determine if the `nofx` container is healthy.

```mermaid
sequenceDiagram
    participant DockerEngine as "Docker Engine"
    participant NofxBackend as "nofx-trading Container"
    
    DockerEngine->>NofxBackend: "GET /api/health"
    NofxBackend-->>DockerEngine: "HTTP 200 OK" {"status":"ok"}
    alt Health Check Fails
        NofxBackend--xDockerEngine: "HTTP 500 Internal Server Error"
        DockerEngine->>DockerEngine: "Mark container as unhealthy"
    end
```

**Sources:** [docker/Dockerfile.backend:67-68](), [docker-compose.prod.yml:31-32]()

### Frontend Health Check

The NOFX frontend also includes a health check.

- **Endpoint:** `/health`
- **Method:** `GET`
- **Response:** A successful HTTP status code (e.g., 200 OK).

This is similarly used by Docker Compose to monitor the `nofx-frontend` container.

**Sources:** [docker-compose.prod.yml:48-49]()

---

## Logging System Architecture

NOFX initializes its logging system immediately upon startup to capture the entire lifecycle of the application, from configuration loading to service shutdown.

### Logger Initialization Flow

```mermaid
sequenceDiagram
    participant main as "main.go"
    participant logger as "logger/logger.go"
    participant logrus as "sirupsen/logrus"
    
    main->>logger: "Init(cfg)" [logger/logger.go:66]()
    logger->>logrus: "New()" [logger/logger.go:67]()
    logger->>logger: "SetFormatter(&compactFormatter{})" [logger/logger.go:85]()
    
    alt Log to File
        logger->>logger: "os.OpenFile(data/nofx_YYYY-MM-DD.log)" [logger/logger.go:91]()
        logger->>logrus: "SetOutput(io.MultiWriter(stdout, file))" [logger/logger.go:95]()
    else Console Only
        logger->>logrus: "SetOutput(os.Stdout)" [logger/logger.go:97]()
    end
```

**Sources:** [logger/logger.go:66-106](), [logger/logger.go:17-20]()

### Natural Language to Code Entity Map: Logger

| System Concept | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Global Logger** | `logger.Log` | Global `*logrus.Logger` instance used throughout the backend [logger/logger.go:17]() |
| **Log Formatter** | `logger.compactFormatter` | Custom formatter providing clean, single-line output with timestamps [logger/logger.go:23-50]() |
| **MCP Integration** | `logger.MCPLogger` | Adapter implementing the `mcp.Logger` interface for AI model context protocol [logger/logger.go:191-212]() |
| **Output Writer** | `io.MultiWriter` | Utility to broadcast logs to both standard output and persistent storage [logger/logger.go:95]() |

---

## Log Levels & Formats

NOFX uses standard severity levels to categorize system events. The `compactFormatter` ensures that every log line includes a timestamp, level, caller (package/file:line), and the message.

### Supported Log Levels

The log level can be configured via the `Config` struct passed to `logger.Init()` [logger/config.go:5](). If no configuration is provided, it defaults to `info` [logger/config.go:11]().

| Level | Function | Usage |
| :--- | :--- | :--- |
| **DEBUG** | `logger.Debugf()` | Detailed flow tracing, including exchange raw responses and state transitions [logger/logger.go:149-151]() |
| **INFO** | `logger.Infof()` | Standard operational events such as system startup or successful order placement [logger/logger.go:153-155]() |
| **WARN** | `logger.Warnf()` | Non-critical issues like API rate limits or missing optional environment variables [logger/logger.go:157-159]() |
| **ERROR** | `logger.Errorf()` | Recoverable failures including order execution errors or AI response parsing failures [logger/logger.go:165-167]() |
| **FATAL** | `logger.Fatalf()` | Critical failures that force the application to terminate (e.g., database connection loss) [logger/logger.go:170-172]() |
| **PANIC** | `logger.Panicf()` | Logs a message and then panics [logger/logger.go:183-184]() |

**Sources:** [logger/logger.go:137-184](), [logger/config.go:5-13]()

### Log Formatting Implementation
The system automatically extracts the calling package and filename by traversing the runtime stack, skipping internal `logrus` and `logger.go` frames to identify the actual source of the log entry:
[logger/logger.go:32-46]()

---

## Log Locations

Logs are stored differently depending on the deployment method and environment.

### 1. File-Based Logs (Default)
The backend automatically creates a `data/` directory and writes daily log files.
- **Path:** `data/nofx_YYYY-MM-DD.log`
- **Retention:** Files are appended daily using the format `2006-01-02` [logger/logger.go:90-91]().
- **Implementation:** Uses `os.O_APPEND` to ensure logs are not overwritten [logger/logger.go:91]().

### 2. Docker Logs
When running via Docker Compose, logs are captured by the Docker engine.
- **View All:** `docker compose logs -f`
- **View Backend:** `docker compose logs nofx --tail=100`
- **Configuration:** Volume mapping `./data:/app/data` ensures logs persist on the host [docker-compose.prod.yml:21]().

### 3. AI Decision Logs
In addition to system logs, specific AI trading decisions are stored in a dedicated directory for auditability and "Chain-of-Thought" analysis.
- **Path:** `decision_logs/{trader_id}/{timestamp}.json`
- **Usage:** Essential for debugging "Why did the AI trade (or not trade)?"

**Sources:** [docker-compose.prod.yml:19-21](), [logger/logger.go:88-91]()

---

## Debugging Techniques

### Troubleshooting Decision Logic
If a trader is not executing trades as expected, use the following diagnostic flow to differentiate between AI hesitation, risk constraints, and execution errors.

```mermaid
graph TD
    [Start] --> [Check_Backend_Logs]
    [Check_Backend_Logs] -->|Errors_Found| [Check_Exchange_API_Keys]
    [Check_Backend_Logs] -->|No_Errors| [Check_Decision_Logs]
    
    [Check_Decision_Logs] --> [Analyze_JSON_Reasoning]
    
    [Analyze_JSON_Reasoning] -->|Wait_or_Hold| [Market_Conditions_Logic]
    [Analyze_JSON_Reasoning] -->|Parsing_Error| [Check_AI_Max_Tokens]
    [Analyze_JSON_Reasoning] -->|Limit_Reached| [Check_Risk_Settings]
    
    [Check_Exchange_API_Keys] --> [Verify_Hedge_Mode]
    [Verify_Hedge_Mode] --> [Check_Binance_Preferences]
```

### Common Log Patterns & Resolutions

| Log Pattern | Meaning | Resolution |
| :--- | :--- | :--- |
| `code=-4061` | Position Side Mismatch | Switch Binance account to **Hedge Mode** |
| `code=-1021` | Timestamp/recvWindow error | Sync system time using `ntpdate` or `timedatectl` |
| `database is locked` | SQLite Concurrency Issue | Stop all processes and restart containers; check for zombie processes |
| `Subaccounts restricted to 5x` | Leverage Limit | Reduce leverage in Trader Settings or use Main Account |
| `Failed to query exchange balance` | Exchange API issue | Check API keys, network connectivity, and exchange status. Example: [api/handler_trader_status.go:71]() |
| `Failed to update initial_balance` | Database write error | Check database permissions and disk space. Example: [api/handler_trader_status.go:100]() |

**Sources:** [api/handler_trader_status.go:71](), [api/handler_trader_status.go:100]()

### Manual Debugging Tools
- **Health Check:** `curl http://localhost:8080/api/health` returns `{"status":"ok"}` if the backend is responsive.
- **Docker PS:** `docker compose ps` to verify container lifecycle status.
- **SQLite Inspection:** Manual cleanup of trading tables can be performed via `sqlite3 data/data.db 'DELETE FROM trader_fills; DELETE FROM trader_orders; DELETE FROM trader_positions;'` [install.sh:186]().
- **Port Conflict:** Check for port 8080 usage via `lsof -i :8080`.

**Sources:** [install.sh:185-187]()

---

## Telemetry

NOFX includes an anonymous telemetry system to collect usage statistics, helping the development team understand feature adoption and improve the product. This system is opt-in and can be disabled.

### Telemetry Data Flow

```mermaid
graph TD
    A[NOFX Backend] --> B{Telemetry Client}
    B -- "If Enabled" --> C[Google Analytics 4 (GA4)]
    B -- "If Disabled" --> D[Discard Event]

    subgraph Telemetry Events
        E[TrackStartup]
        F[TrackTrade]
        G[TrackAIUsage]
    end

    A -- "App Startup" --> E
    A -- "Trade Executed" --> F
    A -- "AI Model Invoked" --> G

    E --> B
    F --> B
    G --> B
```

**Sources:** [telemetry/experience.go:105-114](), [telemetry/experience.go:163-167](), [telemetry/experience.go:200-204]()

### Collected Events

The telemetry system tracks the following anonymous events:

1.  **`app_startup`**: Sent when the NOFX backend starts.
    -   **Parameters:** `version`, `installation_id` [telemetry/experience.go:179-181]()
2.  **`trade`**: Sent when a trade is executed by an AI trader.
    -   **Parameters:** `exchange`, `trade_type`, `symbol`, `amount_usd`, `leverage`, `installation_id`, `user_id`, `trader_id` [telemetry/experience.go:128-135]()
3.  **`ai_usage`**: Sent when an AI model is invoked for decision-making.
    -   **Parameters:** `model_provider`, `model_name`, `channel` (e.g., "claw402", "native"), `input_tokens`, `output_tokens`, `total_tokens`, `installation_id`, `user_id`, `trader_id` [telemetry/experience.go:216-225]()

### Implementation Details

-   **Client:** The `telemetry.Client` struct manages the enabled state and installation ID [telemetry/experience.go:24-27]().
-   **Initialization:** The `telemetry.Init()` function initializes the client, typically called during application startup [telemetry/experience.go:60-66]().
-   **Asynchronous Sending:** Events are sent asynchronously via goroutines to avoid blocking the main application flow [telemetry/experience.go:111-113]().
-   **Endpoint:** Data is sent to Google Analytics 4 (GA4) using the Measurement Protocol [telemetry/experience.go:13]().
-   **Privacy:** All data is anonymized. `user_id` and `trader_id` are hashed or anonymized before transmission to prevent identification of individuals or specific traders. The `installation_id` is a unique identifier for each NOFX instance [telemetry/experience.go:133-134]().

**Sources:** [telemetry/experience.go:13](), [telemetry/experience.go:24-27](), [telemetry/experience.go:60-66](), [telemetry/experience.go:111-113](), [telemetry/experience.go:128-135](), [telemetry/experience.go:179-181](), [telemetry/experience.go:216-225]()

---

# Page: Troubleshooting Common Issues

# 8.3 Troubleshooting Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)
- [LICENSE](LICENSE)
- [docs/MIGRATION_GUIDE.md](docs/MIGRATION_GUIDE.md)
- [docs/getting-started/README.md](docs/getting-started/README.md)
- [docs/getting-started/README.zh-CN.md](docs/getting-started/README.zh-CN.md)
- [docs/guides/TROUBLESHOOTING.md](docs/guides/TROUBLESHOOTING.md)
- [docs/guides/TROUBLESHOOTING.zh-CN.md](docs/guides/TROUBLESHOOTING.zh-CN.md)
- [docs/guides/faq.en.md](docs/guides/faq.en.md)
- [docs/guides/faq.zh-CN.md](docs/guides/faq.zh-CN.md)

</details>



This page provides technical solutions to common problems encountered when deploying and operating the NOFX AI Trading System. It covers installation errors, exchange-specific API issues, AI decision anomalies, and configuration mistakes.

---

## 📋 Quick Diagnostic Checklist

Before deep-diving into specific errors, perform these basic checks to verify the system's operational status:

1.  **Backend Status**: Run `docker compose ps` or `ps aux | grep nofx` to ensure the Go process is active [docs/guides/TROUBLESHOOTING.md:11-11]().
2.  **API Health**: Run `curl http://localhost:8080/api/health`. It should return `{"status":"ok"}` [docs/guides/TROUBLESHOOTING.md:13-13]().
3.  **Frontend Accessibility**: Open `http://localhost:3000` and check the browser console (F12) for network errors [docs/guides/TROUBLESHOOTING.md:12-12]().
4.  **Time Synchronization**: Ensure your system time is synchronized with an NTP server. Exchanges like Binance reject requests if the timestamp is outside the `recvWindow` [docs/guides/TROUBLESHOOTING.md:279-302]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:7-16](), [docs/guides/faq.en.md:100-111]()

---

## 🐛 Common Trading Issues

### ❌ Binance: Position Side Mismatch (code=-4061)
**Symptom**: Orders fail with the error `Order's position side does not match user's setting` [docs/guides/TROUBLESHOOTING.md:46-48]().
**Root Cause**: The Binance account is in **One-way Mode**, but NOFX requires **Hedge Mode** (Dual-side) to manage `LONG` and `SHORT` positions independently [docs/guides/TROUBLESHOOTING.md:22-38]().

**Solution**:
1.  Close all open positions on Binance Futures [docs/guides/TROUBLESHOOTING.md:33-33]().
2.  Go to **Preferences** -> **Position Mode** in the Binance UI [docs/guides/TROUBLESHOOTING.md:31-31]().
3.  Switch to **Hedge Mode** [docs/guides/TROUBLESHOOTING.md:32-32]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:20-42](), [docs/guides/faq.en.md:71-84]()

### ❌ Leverage Restrictions
**Symptom**: Orders fail when attempting to use high leverage (e.g., >5x) [docs/guides/TROUBLESHOOTING.md:54-57]().
**Root Cause**: Many Binance subaccounts are restricted to a maximum of 5x leverage [docs/guides/faq.en.md:41-41]().

**Solution**:
1.  Open the Web UI -> Trader Settings [docs/guides/TROUBLESHOOTING.md:59-59]().
2.  Set `btc_eth_leverage` and `altcoin_leverage` to 5 or lower [docs/guides/TROUBLESHOOTING.md:60-66]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:53-68](), [docs/guides/faq.en.md:40-42]()

### ❌ Positions Not Executing
**Symptom**: Trader is active but no positions are opened.
**Checks**:
1.  **API Permissions**: Verify "Enable Futures" is checked in Binance API Management and IP whitelist is correctly configured [docs/guides/TROUBLESHOOTING.md:74-77]().
2.  **Account Balance**: Ensure sufficient USDT in the Futures wallet and margin usage is not at 100% [docs/guides/TROUBLESHOOTING.md:79-81]().
3.  **Symbol Status**: Check if the trading pair is active and not in maintenance mode on the exchange [docs/guides/TROUBLESHOOTING.md:83-85]().
4.  **Decision Logs**: Examine `decision_logs/your_trader_id/latest_file.json` to see if the AI decided to "wait", "hold", or if `position_size_usd` is within limits [docs/guides/TROUBLESHOOTING.md:87-95]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:70-96]()

---

## 🤖 AI Decision Issues

### ❌ AI Always Says "Wait" or "Hold"
**Symptom**: The trader is active but never executes trades.
**Possible Causes**:
1.  **Market Conditions**: AI may genuinely see no good opportunities [docs/guides/TROUBLESHOOTING.md:103-103]().
2.  **Risk Limits**: Account equity too low, margin usage too high [docs/guides/TROUBLESHOOTING.md:104-104]().
3.  **Historical Performance**: AI being cautious after losses [docs/guides/TROUBLESHOOTING.md:105-105]().

**Diagnostic Flow**:
```mermaid
graph TD
    A["Check decision_logs/"] --> B{"Decision Type?"}
    B -- "wait/hold" --> C["Check Chain-of-Thought reasoning"]
    C --> D{"Reason?"}
    D -- "Low Balance" --> E["Add USDT to Futures Wallet"]
    D -- "Max Positions" --> F["Check active positions (default 3)"]
    D -- "Bad Market" --> G["Wait for better conditions / Check coin liquidity"]
    B -- "Error" --> H["Check AI Model Credits / API Keys"]

    subgraph "Code Entities"
    LogPath["path: decision_logs/{trader_id}/"]
    Engine["file: kernel/engine.go"]
    end
```
**Sources**: [docs/guides/TROUBLESHOOTING.md:99-119](), [docs/guides/faq.en.md:47-52]()

### ❌ AI Making Bad Decisions
**Symptom**: AI decisions lead to consistent losses or unexpected trading behavior.
**Considerations**:
1.  **Experimental Nature**: AI trading is experimental and not guaranteed to be profitable [docs/guides/TROUBLESHOOTING.md:124-124]().
2.  **Decision Interval**: If too short, it can lead to over-trading. Recommended: 3-5 minutes [docs/guides/TROUBLESHOOTING.md:127-127]().
3.  **Leverage Settings**: Overly aggressive leverage can amplify losses [docs/guides/TROUBLESHOOTING.md:128-128]().
4.  **Market Volatility**: High volatility increases risk [docs/guides/TROUBLESHOOTING.md:130-130]().

**Adjustments**:
*   Reduce leverage for more conservative trading [docs/guides/TROUBLESHOOTING.md:133-133]().
*   Increase decision interval to reduce over-trading [docs/guides/TROUBLESHOOTING.md:134-134]().
*   Use a smaller initial balance for testing [docs/guides/TROUBLESHOOTING.md:135-135]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:122-136]()

---

## 🌐 Connection & Infrastructure

### ❌ Docker Image Pull Failed (China Mainland)
**Symptom**: `docker compose build` or `docker compose up` hangs, or timeout errors like `connection refused` when pulling images from Docker Hub [docs/guides/TROUBLESHOOTING.md:141-148]().
**Root Cause**: Access to Docker Hub is restricted or extremely slow in mainland China [docs/guides/TROUBLESHOOTING.md:150-151]().

**Solution 1: Configure Docker Registry Mirror (Recommended)**
1.  Edit Docker configuration file (`/etc/docker/daemon.json` on Linux, Docker Desktop settings on macOS) [docs/guides/TROUBLESHOOTING.md:156-162]().
2.  Add China registry mirrors:
    ```json
    {
      "registry-mirrors": [
        "https://docker.m.daocloud.io",
        "https://docker.1panel.live",
        "https://hub.rat.dev",
        "https://dockerpull.com",
        "https://dockerhub.icu"
      ]
    }
    ```
3.  Restart Docker service [docs/guides/TROUBLESHOOTING.md:178-184]().
4.  Rebuild: `docker compose build --no-cache && docker compose up -d` [docs/guides/TROUBLESHOOTING.md:187-188]().

**Solution 2: Use VPN**
Connect to a VPN (Taiwan nodes recommended) in global mode, then re-run `docker compose build` [docs/guides/TROUBLESHOOTING.md:192-197]().

**Solution 3: Offline Image Download**
If other methods fail, manually download images from proxy websites (e.g., `https://proxy.vvvv.ee/images.html`) and import them using `docker load -i <image>.tar` [docs/guides/TROUBLESHOOTING.md:201-212]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:139-229]()

### ❌ Backend Won't Start / Port Conflicts
**Symptom**: Backend fails to start with `port 8080 already in use` [docs/guides/TROUBLESHOOTING.md:233-235]().
**Solution**:
1.  Find what's using the port: `lsof -i :8080` or `netstat -tulpn | grep 8080` [docs/guides/TROUBLESHOOTING.md:239-242]().
2.  Kill the process or change the backend port in your `.env` file (e.g., `NOFX_BACKEND_PORT=8081`) [docs/guides/TROUBLESHOOTING.md:244-246]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:233-246](), [docs/getting-started/README.md:112-112]()

### ❌ Frontend Can't Connect to Backend
**Symptom**: UI shows "Loading..." indefinitely, or browser console displays 404/network errors [docs/guides/TROUBLESHOOTING.md:252-254]().
**Solution**:
1.  **Check Backend Status**: Ensure the backend Docker container is "Up" (`docker compose ps`) or `curl http://localhost:8080/api/health` returns `{"status":"ok"}` [docs/guides/TROUBLESHOOTING.md:258-262]().
2.  **Port Configuration**: Verify backend (default 8080) and frontend (default 3000) ports match `.env` settings [docs/guides/TROUBLESHOOTING.md:264-267]().
3.  **CORS Issues**: If frontend and backend are on different ports/domains, check browser console for CORS errors. The backend must allow the frontend origin [docs/guides/TROUBLESHOOTING.md:269-273]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:250-274](), [docs/getting-started/README.md:114-114]()

### ❌ Exchange API Errors (Timestamp, Signature)
**Symptom**: Errors like `code=-1021, msg=Timestamp for this request is outside of the recvWindow` or `invalid signature` [docs/guides/TROUBLESHOOTING.md:278-280]().
**Root Cause**: Inaccurate system time, differing from the exchange server time by more than the allowed window (usually 5 seconds) [docs/guides/TROUBLESHOOTING.md:282-283]().

**Solution 1: Synchronize System Time (Recommended)**
Use `ntpdate` or `timedatectl` to sync your system time [docs/guides/TROUBLESHOOTING.md:288-302]().
For Docker environments, ensure the container's time is also synchronized. Restarting Docker or adding `TZ` environment variable to `docker-compose.yml` can help [docs/guides/TROUBLESHOOTING.md:306-318]().

**Solution 2: Verify API Keys**
If time sync doesn't resolve it, check if API keys are expired, have correct permissions (futures enabled), and if IP whitelisting is correctly configured [docs/guides/TROUBLESHOOTING.md:321-328](). Regenerate keys if necessary [docs/guides/TROUBLESHOOTING.md:330-333]().

**Solution 3: Check Rate Limits**
Exchanges have strict API rate limits. Reduce the number of traders or increase the decision interval (e.g., from 1 minute to 3-5 minutes) to avoid hitting limits [docs/guides/TROUBLESHOOTING.md:337-342]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:276-343]()

---

## 🗄️ Database Issues

### ❌ "Database is locked" (SQLite)
**Symptom**: Write operations fail in the backend logs with a "database is locked" error.
**Root Cause**: This typically occurs with SQLite when multiple processes try to write to the database simultaneously. This can happen if you have multiple instances of NOFX running (e.g., a manual build and a Docker container) or if a previous process didn't shut down cleanly [docs/guides/TROUBLESHOOTING.md:384-386]().
**Solution**:
1.  Stop all NOFX processes: `docker compose down` (for Docker) or `pkill nofx` (for manual installations) [docs/guides/TROUBLESHOOTING.md:390-392]().
2.  Restart only one instance of NOFX [docs/guides/TROUBLESHOOTING.md:395-396]().

**Sources**: [docs/guides/TROUBLESHOOTING.md:382-396](), [docs/guides/faq.en.md:114-127]()

---

## 🗺️ Troubleshooting Architecture Mapping

The following diagram maps common operational errors to the specific code entities or documentation sections responsible for their resolution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        E1["'Order's position side does not match'"]
        E2["'Timestamp outside of recvWindow'"]
        E3["'Database is locked'"]
        E4["'AI keeps waiting/holding'"]
        E5["'Docker pull failed (China)'"]
        E6["'Port 8080 already in use'"]
    end

    subgraph "Code Entity Space"
        BinanceTrader["trader/binance_futures.go"]
        TimeSyncDoc["docs/guides/TROUBLESHOOTING.md (NTP Section)"]
        SQLiteDB["store/sqlite.go"]
        DecisionEngine["kernel/engine.go"]
        DockerConfig["/etc/docker/daemon.json"]
        EnvConfig[".env (NOFX_BACKEND_PORT)"]
    end

    E1 -->|"Requires Hedge Mode"| BinanceTrader
    E2 -->|"Sync via ntpdate"| TimeSyncDoc
    E3 -->|"Stop conflicting processes"| SQLiteDB
    E4 -->|"Check prompt logic / risk limits"| DecisionEngine
    E5 -->|"Configure registry mirrors"| DockerConfig
    E6 -->|"Change port or kill process"| EnvConfig

    subgraph "Source References"
        F1["[docs/guides/faq.en.md:71-84]"]
        F2["[docs/guides/TROUBLESHOOTING.md:286-302]"]
        F3["[docs/guides/faq.en.md:114-127]"]
        F4["[docs/guides/faq.en.md:65-65]"]
        F5["[docs/guides/TROUBLESHOOTING.md:153-175]"]
        F6["[docs/guides/TROUBLESHOOTING.md:237-246]"]
    end

    BinanceTrader --- F1
    TimeSyncDoc --- F2
    SQLiteDB --- F3
    DecisionEngine --- F4
    DockerConfig --- F5
    EnvConfig --- F6
```
**Diagram: Mapping Common Issues to Code Entities and Solutions**
This diagram illustrates the relationship between user-facing issues, the underlying code components or configuration files involved, and the relevant documentation sections for resolution.
**Sources**: [docs/guides/faq.en.md:71-84](), [docs/guides/TROUBLESHOOTING.md:286-302](), [docs/guides/faq.en.md:114-127](), [docs/guides/faq.en.md:65-65](), [docs/guides/TROUBLESHOOTING.md:153-175](), [docs/guides/TROUBLESHOOTING.md:237-246]()

---

## 🛠️ How to Capture Logs for Debugging

When reporting an issue, providing relevant logs is crucial for diagnosis.

| Log Type | Location / Command | Purpose |
| :--- | :--- | :--- |
| **Backend Logs** | `docker compose logs backend --tail=100` (Docker) <br> `pm2 logs nofx --lines 100` (PM2) | Captures system crashes, API errors, database issues, and general application flow [docs/guides/TROUBLESHOOTING.md:59-71]() |
| **Decision Logs** | `decision_logs/{trader_id}/{timestamp}.json` | Contains the AI's detailed reasoning, including its Chain-of-Thought, for why a trade was or was not made [docs/guides/TROUBLESHOOTING.md:78-82]() |
| **Frontend Error Logs** | Browser Developer Tools (F12) -> Console tab | Displays JavaScript errors, network request failures (4xx/5xx status codes), and UI-related issues [docs/guides/TROUBLESHOOTING.md:40-52]() |
| **Network Tab (Frontend)** | Browser Developer Tools (F12) -> Network tab | Shows all API requests, their status codes, and responses, useful for diagnosing connectivity or data parsing issues [docs/guides/TROUBLESHOOTING.md:53-53]() |

**Sources**: [docs/guides/TROUBLESHOOTING.md:39-95](), [.github/ISSUE_TEMPLATE/bug_report.md:40-89]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hook/README.md](hook/README.md)
- [hook/hooks.go](hook/hooks.go)
- [hook/http_client_hook.go](hook/http_client_hook.go)
- [hook/ip_hook.go](hook/ip_hook.go)
- [hook/trader_hook.go](hook/trader_hook.go)
- [market/api_client.go](market/api_client.go)

</details>



This section covers advanced usage scenarios and system customization for experienced users who want to extend or optimize the NOFX trading system. Topics include custom strategy development, adding new exchange integrations, custom and self-hosted AI models, and multi-account and performance tuning.

For basic system setup and configuration, see [Getting Started](#2). For detailed component documentation, see [Backend Components](#4) and [Frontend Components](#5). For trading system internals, see [Trading System Deep Dive](#6).

---

## 9.1 Custom Strategy Development

Strategies define coin selection, indicators, risk controls, and AI prompt customization. The `StrategyConfig` structure supports both AI trading and grid trading modes. This section covers authoring custom strategies and prompts, understanding the `StrategyConfig` schema, and parameter optimization.

For details, see [Custom Strategy Development](#9.1).

---

## 9.2 Adding New Exchange Integrations & Hooks

NOFX uses the `Trader` interface to abstract exchange-specific implementations. Adding a new exchange requires implementing this interface to handle balance, positions, and order execution. Additionally, the system provides a flexible hook mechanism for injecting custom logic, such as proxy/IP routing or modifying HTTP clients.

### The Hook System

The `hook` package provides a generic extension point mechanism, allowing custom logic to be injected without modifying core code [hook/hooks.go:1-3]() . It supports type-safe generic APIs and automatically falls back if a hook is not registered [hook/README.md:7-9]().

```mermaid
graph TD
    subgraph "Core NOFX Logic"
        A[("Core Function A")] --> B{{"hook.HookExec[T](key, args...)"}}
        C[("Core Function C")] --> D{{"hook.HookExec[T](key, args...)"}}
    end

    subgraph "Extension Module"
        E[("hook.RegisterHook(key, HookFunc)")]
        F[("Custom Logic (HookFunc)")]
    end

    B --> F
    D --> F

    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [hook/hooks.go:1-3](), [hook/README.md:7-9]()

### Available Hooks

The `hook` package defines several constants for specific extension points:
- `GETIP`: Used to retrieve a user-specific IP address, potentially for proxy routing [hook/hooks.go:36]().
- `NEW_BINANCE_TRADER`: Allows modification of the Binance `futures.Client` instance before it's used [hook/hooks.go:37]().
- `NEW_ASTER_TRADER`: Provides a way to modify the `http.Client` used for Aster exchange interactions [hook/hooks.go:38]().
- `SET_HTTP_CLIENT`: A general hook to set or modify an `http.Client` instance, for example, in the market data API client [hook/hooks.go:39](), [market/api_client.go:27-31]().

Each hook returns a specific result type (e.g., `IpResult`, `NewBinanceTraderResult`, `SetHttpClientResult`) which includes an `Err` field and a `GetResult()` method to safely retrieve the modified object [hook/ip_hook.go:5-8](), [hook/trader_hook.go:10-13](), [hook/http_client_hook.go:8-11]().

For details, see [Adding New Exchange Integrations & Hooks](#9.2).

---

## 9.3 Custom & Self-Hosted AI Models

NOFX supports multiple AI models through the `mcp.AIClient` abstraction. This section covers registering custom providers, configuring custom base URLs and model names, and understanding streaming behavior and retries.

For details, see [Custom & Self-Hosted AI Models](#9.3).

---

## 9.4 Multi-Account & Performance Tuning

NOFX supports running multiple traders simultaneously, each with its own exchange account, AI model, and strategy configuration. This enables A/B testing, risk diversification, and competition scenarios. This section also covers performance tuning aspects like scan interval optimization, caching, concurrency, and database tuning for multi-trader deployments.

For details, see [Multi-Account & Performance Tuning](#9.4).

---

# Page: Custom Strategy Development

# Custom Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_user.go](api/handler_user.go)
- [api/handler_user_default_strategy_test.go](api/handler_user_default_strategy_test.go)
- [docs/prompt-guide.md](docs/prompt-guide.md)
- [docs/prompt-guide.zh-CN.md](docs/prompt-guide.zh-CN.md)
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



This document explains how to create and configure custom trading strategies in the NOFX system. A strategy defines the complete decision-making framework for an AI trader, including coin selection, indicator configuration, risk parameters, and AI prompt customization.

**Scope**: This page covers strategy configuration structure, coin sources, indicators, risk controls, prompt customization, and integration with traders.

---

## Strategy Configuration Overview

### Strategy Entity Structure

A strategy in NOFX is a database-backed configuration entity. It consists of metadata and a comprehensive JSON configuration defined by the `StrategyConfig` struct. The system has transitioned to a "Claw402" centric model where default strategies utilize advanced signal labs and heatmap data.

```mermaid
graph TB
    subgraph "Strategy Entity [store.Strategy]"
        StrategyRecord[Strategy Record] --> Metadata{Metadata: ID, UserID, Name}
        StrategyRecord --> IsActiveIsPublic{IsActive, IsPublic}
        StrategyRecord --> ConfigJSONField[Config (JSON Field)]
    end
    
    subgraph "StrategyConfig Structure [store.StrategyConfig]"
        ConfigJSONField -.-> StrategyConfigStruct[StrategyConfig Struct]
        StrategyConfigStruct --> CoinSourceConfig[CoinSourceConfig]
        StrategyConfigStruct --> IndicatorConfig[IndicatorConfig]
        StrategyConfigStruct --> RiskControlConfig[RiskControlConfig]
        StrategyConfigStruct --> PromptSectionsConfig[PromptSectionsConfig]
        StrategyConfigStruct --> CustomPromptString[CustomPrompt (string)]
        StrategyConfigStruct --> AIConfigField[AIStrategyConfig]
        StrategyConfigStruct --> GridConfigField[GridStrategyConfig]
    end
    
    subgraph "Logic Processing"
        AutoTraderInstance[AutoTrader Instance] --> StrategyEngineEntity[StrategyEngine]
        StrategyEngineEntity --> DecisionEngineCycle[Decision Engine Cycle]
    end
    
    StrategyRecord -->|"loaded into"| AutoTraderInstance
    StrategyEngineEntity -->|"provides context to"| DecisionEngineCycle
```
**Sources**: [store/strategy.go:1-11](), [web/src/types/strategy.ts:2-13](), [web/src/types/strategy.ts:41-58]()

### Hard Limits & Token Management

To prevent "token explosion" in AI requests which could exceed model context limits, the system enforces hard constraints on configuration values via `ClampLimits()` [store/strategy.go:77-184]().

| Constraint | Limit | Purpose |
|------------|-------|---------|
| `MaxCandidateCoins` | 10 | Prevents too many symbols in one prompt |
| `MaxPositions` | 8 | Limits total simultaneous trades |
| `MaxTimeframes` | 4 | Limits multi-timeframe data overhead |
| `Min/Max KlineCount`| 10 - 30 | Ensures enough data for analysis without overflow |
| `MaxBTCETHLeverage` | 20 | Safety cap for BTC/ETH leverage |
| `MaxAltLeverage` | 20 | Safety cap for altcoin leverage |
| `MinPositionRatio` | 0.5 | Minimum position value ratio |
| `MaxPositionRatio` | 10.0 | Maximum position value ratio |
| `MinRiskReward` | 1.0 | Minimum risk-reward ratio |
| `MaxRiskReward` | 10.0 | Maximum risk-reward ratio |
| `MinMarginUsage` | 0.1 | Minimum margin usage |
| `MaxMarginUsage` | 1.0 | Maximum margin usage |
| `MinPositionSize` | 10.0 | Minimum position size in USD |
| `MaxPositionSize` | 1000.0 | Maximum position size in USD |
| `MinConfidence` | 50 | Minimum confidence for AI decisions |
| `MaxConfidence` | 100 | Maximum confidence for AI decisions |

**Sources**: [store/strategy.go:14-33](), [store/strategy.go:77-184]()

---

## Coin Source Configuration

The `CoinSourceConfig` determines which trading pairs the AI considers during a cycle. Modern NOFX strategies prioritize `vergex_signal` for high-probability setups.

### Coin Source Types

```mermaid
graph LR
    subgraph "Coin Source Types [web/src/types/strategy.ts:107]"
        StaticSource["static (static_coins)"]
        AI500Source["ai500 (use_ai500)"]
        OITopSource["oi_top (use_oi_top)"]
        OILowSource["oi_low (use_oi_low)"]
        HyperAllSource["hyper_all (use_hyper_all)"]
        HyperMainSource["hyper_main (use_hyper_main)"]
        HyperRankSource["hyper_rank (hyper_rank_category)"]
        VergexSignalSource["vergex_signal (vergex_limit)"]
    end
    
    subgraph "Logic Entity [kernel.StrategyEngine]"
        GetCandidateCoinsFunc[GetCandidateCoins()]
        GetCoinPoolCoinsFunc[getCoinPoolCoins()]
        GetOITopCoinsFunc[getOITopCoins()]
        GetVergexSignalCoinsFunc[getVergexSignalCoins()]
    end
    
    StaticSource --> GetCandidateCoinsFunc
    AI500Source --> GetCoinPoolCoinsFunc
    OITopSource --> GetOITopCoinsFunc
    OILowSource --> GetOITopCoinsFunc
    HyperAllSource --> GetCoinPoolCoinsFunc
    HyperMainSource --> GetCoinPoolCoinsFunc
    HyperRankSource --> GetCoinPoolCoinsFunc
    VergexSignalSource --> GetVergexSignalCoinsFunc
```
**Sources**: [web/src/types/strategy.ts:107-128](), [store/strategy.go:189-200]()

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `source_type` | string | Defines the primary source: `static`, `ai500`, `oi_top`, `oi_low`, `hyper_all`, `hyper_main`, `hyper_rank`, `vergex_signal`. |
| `vergex_limit` | number | Limits candidate coins from the Vergex signal lab (Max 10). |
| `vergex_market_type`| string | Scope of signals: `all`, `crypto`, `stock`, `commodity`, etc. |
| `static_coins` | string[] | Manual list of symbols to trade. |
| `excluded_coins` | string[] | Global blacklist filtered from all sources. |
| `ai500_limit` | number | Limit for AI500 coin source. |
| `oi_top_limit` | number | Limit for top Open Interest coin source. |
| `oi_low_limit` | number | Limit for low Open Interest coin source. |
| `hyper_rank_category` | string | Category for Hyperliquid ranking: `stock`, `crypto`, `all`, etc. |

**Sources**: [web/src/types/strategy.ts:107-128](), [store/strategy.go:81-93]()

---

## Indicator Configuration

The `IndicatorConfig` defines the technical data provided to the AI.

### NofxOS Data Integration
Advanced market data requires a `nofxos_api_key`. Enabling these features provides the AI with institutional-grade insights like the "Claw402" board direction.

| Feature | Field | Description |
|---------|-------|-------------|
| **Quant Data** | `enable_quant_data` | Capital flow and netflow metrics. |
| **OI Ranking** | `enable_oi_ranking` | Market-wide Open Interest trends. |
| **NetFlow** | `enable_netflow_ranking` | Institution vs Retail fund flow. |
| **Price Ranking** | `enable_price_ranking` | Gainers/losers ranking. |
| **Klines** | `klines` | Configures primary and longer timeframes (e.g., 15m, 1h) and selected timeframes. |
| **Technical Indicators** | `enable_ema`, `enable_macd`, `enable_rsi`, `enable_atr`, `enable_boll`, `enable_volume`, `enable_oi`, `enable_funding_rate` | Boolean flags to enable various technical indicators. |

**Sources**: [web/src/types/strategy.ts:130-172](), [store/strategy.go:208-228]()

---

## Risk Control Configuration

NOFX distinguishes between **CODE ENFORCED** (hard system blocks) and **AI GUIDED** (suggested constraints) parameters.

### Enforcement Logic

| Parameter | Type | System Behavior |
|-----------|------|-----------------|
| `max_positions` | **Enforced** | Clamped between 1 and 8; system blocks new trades if full. |
| `max_margin_usage`| **Enforced** | Clamped between 0.1 and 1.0 (10% to 100%). |
| `min_position_size`| **Enforced** | Rejects orders below strategy minimum (Default min $10). |
| `btc_eth_max_leverage` | **Enforced** | Max leverage for BTC/ETH, clamped between 1 and 20. |
| `altcoin_max_leverage` | **Enforced** | Max leverage for altcoins, clamped between 1 and 20. |
| `btc_eth_max_position_value_ratio` | **Enforced** | Max position value ratio for BTC/ETH, clamped between 0.5 and 10.0. |
| `altcoin_max_position_value_ratio` | **Enforced** | Max position value ratio for altcoins, clamped between 0.5 and 10.0. |
| `min_risk_reward_ratio` | Guided | AI is instructed to target specific ratios (e.g., 1:3). |
| `min_confidence` | Guided | AI is instructed to ignore signals below this (e.g., 75%). |

**Sources**: [store/strategy.go:116-184](), [web/src/types/strategy.ts:194-200]()

### Autopilot Risk Defaults Migration

The system includes a migration function `MigrateLegacyAutopilotRiskDefaults` [store/strategy.go:41-70]() to upgrade older Autopilot configurations. This ensures that strategies saved by older releases, particularly those with 2 or 4 position books and specific position ratio values, are updated to the current `AutopilotDefaultMaxPositions` (8) and `AutopilotMaxPositionValueRatio` (5.0) [store/strategy.go:36-37](). This prevents newly created traders from binding to stale strategies.

**Sources**: [store/strategy.go:41-70](), [store/strategy_autopilot_migration_test.go:10-30]()

### Trade Throttling

The `AutoTrader` implements trade throttling to prevent overtrading and ensure positions are held for a reasonable duration. This logic is primarily found in `trader/auto_trader_throttle.go`.

```mermaid
graph TD
    Start[Trade Decision Cycle] --> IsOpenAction{Is Open Action?}
    IsOpenAction -- Yes --> OpenThrottle[Open Throttle Reason]
    IsOpenAction -- No --> IsCloseAction{Is Close Action?}
    IsCloseAction -- Yes --> CloseThrottle[Close Throttle Reason]
    IsCloseAction -- No --> NoThrottle[No Throttling Applied]

    OpenThrottle --> CheckExistingPosition{Position for Symbol Exists?}
    CheckExistingPosition -- Yes --> BlockOpen[Block: Already has open position]
    CheckExistingPosition -- No --> CheckReentryCooldown{Recent Close Order for Symbol?}
    CheckReentryCooldown -- Yes --> BlockReentry[Block: Re-entry Cooldown (4h)]
    CheckReentryCooldown -- No --> AllowOpen[Allow Open]

    CloseThrottle --> IsVergexSignalPolicy{Uses Vergex Signal Policy?}
    IsVergexSignalPolicy -- Yes --> AllowCloseVergex[Allow Close: Vergex signals override hold]
    IsVergexSignalPolicy -- No --> GetPositionInfo[Get Position Info: PnL%, Entry Time]
    GetPositionInfo --> CheckMinHoldDuration{Held For >= 90 min?}
    CheckMinHoldDuration -- Yes --> CheckNoiseBand{Inside Noise Band (-2% to +3%) AND Held For < 3h?}
    CheckNoiseBand -- Yes --> BlockNoiseClose[Block: Inside Noise Band]
    CheckNoiseBand -- No --> AllowClose[Allow Close]
    CheckMinHoldDuration -- No --> CheckEarlyExitBypass{PnL% <= -3% (SL) OR PnL% >= 8% (TP)?}
    CheckEarlyExitBypass -- Yes --> AllowEarlyExit[Allow Close: SL/TP Bypass]
    CheckEarlyExitBypass -- No --> BlockMinHold[Block: Min AI-managed Hold (90 min)]

    BlockOpen --> Throttled
    BlockReentry --> Throttled
    BlockNoiseClose --> Throttled
    BlockMinHold --> Throttled
    AllowOpen --> NotThrottled
    AllowCloseVergex --> NotThrottled
    AllowEarlyExit --> NotThrottled
    AllowClose --> NotThrottled
    NoThrottle --> NotThrottled

    Throttled[Decision Throttled]
    NotThrottled[Decision Not Throttled]
```
The `tradeThrottleReason` function [trader/auto_trader_throttle.go:84-96]() is the entry point for this logic.

Key throttling parameters and their effects:
*   **`autopilotMinHoldDuration`**: Positions must be held for at least 90 minutes unless a significant profit or loss bypass is met [trader/auto_trader_throttle.go:174-189]().
*   **`autopilotNoiseCloseHoldDuration`**: Positions held for less than 3 hours with price PnL within a noise band (`noiseCloseLossFloorPct` to `noiseCloseProfitCeilingPct`) are blocked from closing [trader/auto_trader_throttle.go:155-172]().
*   **`autopilotReentryCooldown`**: Prevents re-entering a symbol within 4 hours of its last close [trader/auto_trader_throttle.go:109-117]().
*   **`earlyCloseStopLossBypassPct`**: Allows early closes if price PnL is below -3.0% [trader/auto_trader_throttle.go:175]().
*   **`earlyCloseTakeProfitBypassPct`**: Allows early closes if price PnL is above 8.0% [trader/auto_trader_throttle.go:175]().
*   **Price-basis PnL**: All PnL percentages for throttling are calculated on a price-basis, not margin-basis, making them leverage-independent [trader/auto_trader_throttle.go:30-38](), [trader/auto_trader_throttle_test.go:49-65]().

**Sources**: [trader/auto_trader_throttle.go:13-26](), [trader/auto_trader_throttle.go:84-96](), [trader/auto_trader_throttle.go:99-121](), [trader/auto_trader_throttle.go:123-190](), [trader/auto_trader_throttle_test.go:28-35](), [trader/auto_trader_throttle_test.go:49-65]()

### Drawdown Monitoring

The `AutoTrader` also includes a drawdown monitor to automatically close positions that give back a significant portion of their peak profit. This is handled by `startDrawdownMonitor()` [trader/auto_trader_risk.go:34-54]() and `checkPositionDrawdown()` [trader/auto_trader_risk.go:56-141]().

*   **`drawdownClosePriceGainPct`**: The monitor arms only once the underlying price has moved +5% in the position's favor [trader/auto_trader_risk.go:18]().
*   **`drawdownCloseGivebackPct`**: If the position gives back 40% of its peak profit after arming, it is closed [trader/auto_trader_risk.go:19]().
*   **Price-basis PnL**: Similar to throttling, drawdown calculations are based on price PnL to ensure leverage independence [trader/auto_trader_risk.go:89-96]().

**Sources**: [trader/auto_trader_risk.go:17-19](), [trader/auto_trader_risk.go:34-54](), [trader/auto_trader_risk.go:56-141](), [trader/auto_trader_risk.go:89-96](), [trader/auto_trader_risk_test.go:10-20]()

---

## Strategy Development Lifecycle

### 1. Creation and Configuration
Users create strategies via the `StrategyStudioPage` [web/src/pages/StrategyStudioPage.tsx:1-2159](). The system offers presets like **Careful**, **Balanced**, and **Active** which pre-configure leverage, position counts, and timeframes [web/src/pages/StrategyStudioPage.tsx:75-147]().

**Sources**: [web/src/pages/StrategyStudioPage.tsx:75-147](), [web/src/pages/StrategyStudioPage.tsx:1-2159]()

### 2. Prompt Engineering
The AI trading decision is driven by a `System Prompt` (instructions) and a `User Prompt` (market data).
*   **Official Templates**: Recommended for beginners to ensure risk control and JSON format.
*   **Custom Prompt**: Allows adding unique trading ideas while keeping system safety rules (`override_base_prompt = false`).
*   **Complete Override**: Advanced mode where the user handles all formatting and safety (`override_base_prompt = true`).

The `BuildSystemPrompt` function [kernel/engine_prompt.go:18-150]() constructs the system prompt based on the strategy configuration. For `vergex_signal` strategies, a specialized prompt `buildVergexSystemPrompt` is used, which emphasizes following the Claw402 direction board and enforces specific leverage and position sizing rules [kernel/engine_prompt.go:37-38](), [kernel/engine_prompt_test.go:10-46](). This prompt also explicitly allows short entries and defines strict signal hold/exit state machine rules [kernel/engine_prompt_test.go:26-33]().

**Sources**: [kernel/engine_prompt.go:18-150](), [kernel/engine_prompt.go:37-38](), [kernel/engine_prompt_test.go:10-46]()

### 3. Data Flow & Decision Cycle
Every cycle (typically 3 minutes), the system performs the following:
1.  **Coin Selection**: Filters symbols based on `CoinSourceConfig`.
2.  **Data Assembly**: Fetches account equity, positions, K-lines, and technical indicators.
3.  **AI Request**: Sends the constructed context to the selected AI model.
4.  **Parsing**: Extracts `<reasoning>` and `<decision>` JSON.
5.  **Execution**: Validates risk parameters and submits orders to the exchange.

### 4. Testing & Presets
The system initializes a default "NOFX Claw402 Auto Strategy" for new users. This uses `vergex_signal` with `AutopilotDefaultMaxPositions` (8) and `AutopilotMaxPositionValueRatio` (5.0) [api/handler_user_default_strategy_test.go:46-67](). It also enforces 10x leverage for all Claw402 opens and a 5x equity hard cap per position [api/handler_user_default_strategy_test.go:57-67]().

**Sources**: [api/handler_user_default_strategy_test.go:46-67](), [api/handler_user.go:119-122]()

---

## Grid Trading Strategy
While most strategies are AI-driven, NOFX also supports `grid_trading` via the `GridStrategyConfig` [web/src/types/strategy.ts:73-105](). This bypasses AI analysis in favor of a mathematical grid.

Key parameters include:
*   `symbol`: The trading pair (e.g., "BTCUSDT").
*   `grid_count`: Number of grid levels (5-50).
*   `total_investment`: Total investment in USDT.
*   `leverage`: Leverage for grid orders (1-20).
*   `upper_price`, `lower_price`: Upper and lower price boundaries (0 for auto-calculate).
*   `use_atr_bounds`: Automatically sets grid range based on ATR volatility.
*   `atr_multiplier`: ATR multiplier for bound calculation (default 2.0).
*   `distribution`: `uniform`, `gaussian`, or `pyramid`.
*   `max_drawdown_pct`: Maximum drawdown percentage before emergency exit.
*   `stop_loss_pct`: Stop loss percentage per position.
*   `daily_loss_limit_pct`: Daily loss limit percentage.
*   `use_maker_only`: Use maker-only orders for lower fees.
*   `enable_direction_adjust`: Enable automatic grid direction adjustment based on box breakouts.
*   `direction_bias_ratio`: Direction bias ratio for `long_bias`/`short_bias` modes (default 0.7).

**Sources**: [web/src/types/strategy.ts:73-105]()

---

## Parameter Optimization

The `scripts/optimize` directory contains tools for replaying recorded AI decisions under alternative risk and throttle parameters. This allows for backtesting and optimizing strategy configurations without live trading.

The `simulate.py` script [scripts/optimize/simulate.py:1-339]() mirrors the live semantics of `trader/auto_trader_throttle.go` [trader/auto_trader_throttle.go:1-272](), including:
*   Throttle thresholds comparing price-basis PnL% (leverage-independent).
*   Stop-loss / take-profit as exchange trigger orders with intra-candle fills.
*   Opens gated by confidence, per-cycle/per-hour caps, re-entry cooldown, max positions, and available margin.

The `Params` dataclass [scripts/optimize/simulate.py:31-49]() defines the configurable parameters for simulation:
*   `min_confidence`: Minimum confidence for opening trades.
*   `min_hold_h`: Minimum hold duration in hours.
*   `noise_hold_extra_h`: Additional hold duration for noise window.
*   `reentry_h`: Re-entry cooldown in hours.
*   `max_opens_per_hour`, `max_opens_per_cycle`: Limits on trade frequency.
*   `max_positions`: Maximum concurrent positions.
*   `leverage`: Leverage to apply.
*   `ratio`: Per-position notional as a multiple of equity.
*   `sl_bypass`, `tp_bypass`: Price PnL% for early stop-loss/take-profit bypass.
*   `noise_floor`, `noise_ceiling`: Price PnL% band blocking flat closes.
*   `sl_mult`, `tp_mult`: Multipliers for AI stop/take distances.
*   `margin_cap`: Margin usage cap.

The `load_dataset()` function [scripts/optimize/simulate.py:84-123]() loads historical `cycles.csv`, `decisions.csv`, `prices.csv`, and `candles.csv` data for simulation. The `Simulator` class [scripts/optimize/simulate.py:126-187]() then runs the simulation, applying the defined parameters to the historical data.

**Sources**: [scripts/optimize/simulate.py:1-339](), [scripts/optimize/simulate.py:31-49](), [scripts/optimize/simulate.py:84-123](), [scripts/optimize/simulate.py:126-187](), [trader/auto_trader_throttle.go:1-272]()

---

# Page: Adding New Exchange Integrations & Hooks

# Adding New Exchange Integrations & Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hook/README.md](hook/README.md)
- [hook/hooks.go](hook/hooks.go)
- [hook/http_client_hook.go](hook/http_client_hook.go)
- [hook/ip_hook.go](hook/ip_hook.go)
- [hook/trader_hook.go](hook/trader_hook.go)
- [market/api_client.go](market/api_client.go)
- [trader/aster/trader_account.go](trader/aster/trader_account.go)
- [trader/binance/futures.go](trader/binance/futures.go)
- [trader/binance/futures_account.go](trader/binance/futures_account.go)
- [trader/bitget/trader_account.go](trader/bitget/trader_account.go)
- [trader/bybit/trader.go](trader/bybit/trader.go)
- [trader/bybit/trader_account.go](trader/bybit/trader_account.go)
- [trader/gate/trader.go](trader/gate/trader.go)
- [trader/interface.go](trader/interface.go)
- [trader/lighter/account.go](trader/lighter/account.go)

</details>



## Purpose and Scope

This guide provides a comprehensive walkthrough for developers implementing support for new cryptocurrency exchanges in NOFX. It covers the core `Trader` interface requirements, order synchronization patterns, position tracking mechanisms, and testing strategies. It also details the **Hook Extension System**, which allows developers to inject custom logic (such as proxy routing or client modification) without altering core trading logic.

---

## Integration Architecture Overview

NOFX uses a **dual-layer abstraction** for exchange integrations: the `Trader` interface for basic trading operations and the optional `GridTrader` interface for advanced features like limit orders and order book access.

### System Integration Flow

```mermaid
graph TB
    AutoTrader["AutoTrader<br/>(autotrader/autotrader.go)"]
    TraderInterface["Trader Interface<br/>(trader/interface.go)"]
    
    subgraph "Exchange Implementations"
        BinanceTrader["BinanceTrader<br/>(trader/binance/)"]
        HyperliquidTrader["HyperliquidTrader<br/>(trader/hyperliquid/)"]
        IndodaxTrader["IndodaxTrader<br/>(trader/indodax/trader.go)"]
        GateTrader["GateTrader<br/>(trader/gate/trader.go)"]
        LighterTrader["LighterTraderV2<br/>(trader/lighter/account.go)"]
        BybitTrader["BybitTrader<br/>(trader/bybit/trader.go)"]
        AsterTrader["AsterTrader<br/>(trader/aster/trader_account.go)"]
        BitgetTrader["BitgetTrader<br/>(trader/bitget/trader_account.go)"]
        CustomTrader["YourExchange<br/>(trader/yourexchange/)"]
    end
    
    subgraph "Supporting Components"
        PositionBuilder["PositionBuilder<br/>(store/position_builder.go)"]
        OrderStore["OrderStore<br/>(store/order.go)"]
        PositionStore["PositionStore<br/>(store/position.go)"]
    end
    
    subgraph "Order Synchronization"
        GetTrades["GetTrades()"]
        SyncOrders["SyncOrdersFromExchange()"]
        ProcessTrade["ProcessTrade()"]
    end
    
    AutoTrader -->|"uses"| TraderInterface
    TraderInterface -->|"implemented by"| BinanceTrader
    TraderInterface -->|"implemented by"| HyperliquidTrader
    TraderInterface -->|"implemented by"| IndodaxTrader
    TraderInterface -->|"implemented by"| GateTrader
    TraderInterface -->|"implemented by"| LighterTrader
    TraderInterface -->|"implemented by"| BybitTrader
    TraderInterface -->|"implemented by"| AsterTrader
    TraderInterface -->|"implemented by"| BitgetTrader
    TraderInterface -->|"implemented by"| CustomTrader
    
    CustomTrader -->|"calls"| GetTrades
    GetTrades -->|"feeds"| SyncOrders
    SyncOrders -->|"creates"| OrderStore
    SyncOrders -->|"uses"| PositionBuilder
    PositionBuilder -->|"updates"| PositionStore
```

**Sources:** [trader/interface.go:1-88](), [trader/indodax/trader.go:26-50](), [store/position_builder.go:1-181](), [trader/gate/trader.go:1-118](), [trader/lighter/account.go:1-205](), [trader/bybit/trader.go:1-201](), [trader/aster/trader_account.go:1-222](), [trader/bitget/trader_account.go:1-206]()

---

## Core Trader Interface Requirements

### Required Interface Methods

The `Trader` interface (defined in `trader/types`) establishes the contract for all integrations. For spot-only exchanges like **Indodax**, futures-specific methods are gracefully stubbed to return errors or act as no-ops.

```mermaid
classDiagram
    class Trader {
        <<interface>>
        +GetBalance() map[string]interface{}
        +GetPositions() []map[string]interface{}
        +PlaceOrder(symbol, side, positionSide, orderType, quantity, price) error
        +SetLeverage(symbol, leverage) error
        +SetStopLoss(symbol, positionSide, quantity, stopPrice) error
        +SetTakeProfit(symbol, positionSide, quantity, takeProfitPrice) error
        +CancelAllOrders(symbol) error
        +GetClosedPnL(startTime, endTime) []ClosedPnLRecord
        +SyncPositions(traderID, exchangeID, exchangeType, store) error
        +SyncOrders(traderID, exchangeID, exchangeType, store) error
        +StartOrderSync(traderID, exchangeID, exchangeType, store, interval)
    }
    
    class GateTrader {
        -apiKey string
        -secretKey string
        -client *gateapi.APIClient
        +GetBalance()
        +PlaceOrder()
        +SetLeverage()
        +SetStopLoss()
        +SetTakeProfit()
        +CancelAllOrders()
        +GetClosedPnL()
        +SyncPositions()
        +SyncOrders()
        +StartOrderSync()
    }

    class LighterTraderV2 {
        -baseURL string
        -walletAddr string
        -client *http.Client
        +GetBalance()
        +GetPositions()
        +PlaceOrder()
        +SetLeverage()
        +SetStopLoss()
        +SetTakeProfit()
        +CancelAllOrders()
        +GetClosedPnL()
        +SyncPositions()
        +SyncOrders()
        +StartOrderSync()
    }

    class BybitTrader {
        -client *bybit.Client
        -apiKey string
        -secretKey string
        +GetBalance()
        +GetPositions()
        +PlaceOrder()
        +SetLeverage()
        +SetStopLoss()
        +SetTakeProfit()
        +CancelAllOrders()
        +GetClosedPnL()
        +SyncPositions()
        +SyncOrders()
        +StartOrderSync()
    }

    class AsterTrader {
        -apiKey string
        -secretKey string
        -baseURL string
        -client *http.Client
        +GetBalance()
        +GetPositions()
        +PlaceOrder()
        +SetLeverage()
        +SetStopLoss()
        +SetTakeProfit()
        +CancelAllOrders()
        +GetClosedPnL()
        +SyncPositions()
        +SyncOrders()
        +StartOrderSync()
    }

    class BitgetTrader {
        -apiKey string
        -secretKey string
        -passphrase string
        -baseURL string
        -client *http.Client
        +GetBalance()
        +GetPositions()
        +PlaceOrder()
        +SetLeverage()
        +SetStopLoss()
        +SetTakeProfit()
        +CancelAllOrders()
        +GetClosedPnL()
        +SyncPositions()
        +SyncOrders()
        +StartOrderSync()
    }
    
    Trader <|.. GateTrader
    Trader <|.. LighterTraderV2
    Trader <|.. BybitTrader
    Trader <|.. AsterTrader
    Trader <|.. BitgetTrader
```

The `GateTrader` [trader/gate/trader.go:118]() implements the `types.Trader` interface. It includes methods for symbol conversion [trader/gate/trader.go:61-78]() and caching of contract information [trader/gate/trader.go:80-104]() and account data [trader/gate/trader.go:107-115]().

The `LighterTraderV2` [trader/lighter/account.go:1-205]() provides methods like `getFullAccountInfo` [trader/lighter/account.go:14-83](), `GetBalance` [trader/lighter/account.go:86-106](), and `GetPositions` [trader/lighter/account.go:175-199]() to interact with the Lighter API. It handles parsing string values to float64 for balance and position data [trader/lighter/account.go:117-147]().

The `BybitTrader` [trader/bybit/trader.go:1-201]() includes caching for balance, positions, and quantity step [trader/bybit/trader.go:25-37](). It also has a `headerRoundTripper` [trader/bybit/trader.go:80-89]() for custom HTTP headers and `getQtyStep` [trader/bybit/trader.go:91-147]() for precision handling. The `GetBalance` method [trader/bybit/trader_account.go:18-99]() retrieves account balance, and `GetClosedPnL` [trader/bybit/trader_account.go:101-105]() uses a direct HTTP call for closed PnL records.

The `AsterTrader` [trader/aster/trader_account.go:1-222]() implements `GetBalance` [trader/aster/trader_account.go:15-107]() and `GetClosedPnL` [trader/aster/trader_account.go:137-192](). It specifically notes that Aster's `crossUnPnl` field is inaccurate and recalculates unrealized PnL from position data [trader/aster/trader_account.go:77-101]().

The `BitgetTrader` [trader/bitget/trader_account.go:1-206]() provides `GetBalance` [trader/bitget/trader_account.go:14-75](), `SetMarginMode` [trader/bitget/trader_account.go:78-107](), `SetLeverage` [trader/bitget/trader_account.go:110-131](), and `GetMarketPrice` [trader/bitget/trader_account.go:134-165](). It also includes `GetOrderBook` [trader/bitget/trader_account.go:167-206]() for grid trading.

**Sources:** [trader/interface.go:9-18](), [trader/indodax/trader.go:26-50](), [trader/indodax/trader_test.go:29-32](), [trader/gate/trader.go:1-118](), [trader/lighter/account.go:1-205](), [trader/bybit/trader.go:1-201](), [trader/bybit/trader_account.go:18-105](), [trader/aster/trader_account.go:15-192](), [trader/bitget/trader_account.go:14-206]()

---

## Order Synchronization Implementation

Order synchronization ensures that local position records accurately reflect exchange state. NOFX provides a standard `syncloop` package to handle background execution with exponential backoff for rate-limited exchanges.

### Synchronization Architecture

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant YT as YourExchangeTrader
    participant SL as syncloop.Run
    participant EX as Exchange API
    participant SO as SyncOrders()
    participant PB as PositionBuilder
    
    AT->>YT: StartOrderSync(interval=5m)
    YT->>SL: Run(stopChan, interval, name, syncFn)
    activate SL
    
    loop Every interval (with exponential backoff)
        SL->>YT: syncFn()
        YT->>EX: Fetch Fills/Trades
        EX-->>YT: Raw trade records
        YT->>SO: SyncOrdersFromExchange()
        activate SO
        
        loop For each trade
            SO->>PB: ProcessTrade(symbol, side, action, qty, price)
            activate PB
            PB->>PB: FIFO Match / Update Entry Price
            PB-->>SO: Updated Position State
            deactivate PB
        end
        deactivate SO
        SL-->>SL: Reset wait on success / Double on failure
    end
    deactivate SL
```

For Binance Futures, `GetClosedPnL` [trader/binance/futures_account.go:63-116]() retrieves recent closing trades by filtering trades with non-zero `RealizedPnL`. It determines the side of the trade and calculates the entry price based on the realized PnL. `GetTrades` [trader/binance/futures_account.go:119-159]() uses the Income API for `REALIZED_PNL` records, while `GetTradesForSymbol` [trader/binance/futures_account.go:161-202]() provides more reliable trade history for a specific symbol.

**Sources:** [trader/syncloop/syncloop.go:1-48](), [trader/indodax/trader.go:146-191](), [store/position_builder.go:1-181](), [trader/binance/futures_account.go:63-202]()

---

## Hook Extension System

The Hook system provides extension points to inject custom logic without modifying the core codebase. This is primarily used for routing traffic through specific IPs or configuring proxies for exchange clients.

### Hook Mechanism Data Flow

```mermaid
graph LR
    subgraph "Core System (Code Entity Space)"
        APIClient["market.APIClient<br/>(market/api_client.go)"]
        BinanceFuturesTrader["binance.FuturesTrader<br/>(trader/binance/futures.go)"]
        HookExec["hook.HookExec<br/>(hook/hooks.go)"]
    end
    
    subgraph "Extension Point"
        SET_HTTP_CLIENT["SET_HTTP_CLIENT<br/>Hook Constant"]
        NEW_BINANCE_TRADER["NEW_BINANCE_TRADER<br/>Hook Constant"]
    end
    
    subgraph "Custom Logic (User Implementation)"
        RegisterHook["hook.RegisterHook"]
        ProxyLogic["Custom Proxy/IP Logic"]
    end

    APIClient -->|"1. Calls"| HookExec
    HookExec -->|"2. Checks"| SET_HTTP_CLIENT
    RegisterHook -->|"3. Injects"| ProxyLogic
    ProxyLogic -.->|"4. Returns custom *http.Client"| HookExec
    HookExec -.->|"5. Returns Result to"| APIClient

    BinanceFuturesTrader -->|"1. Calls"| HookExec
    HookExec -->|"2. Checks"| NEW_BINANCE_TRADER
    RegisterHook -->|"3. Injects"| ProxyLogic
    ProxyLogic -.->|"4. Returns custom *futures.Client"| HookExec
    HookExec -.->|"5. Returns Result to"| BinanceFuturesTrader
```

The `hook.HookExec` function [hook/hooks.go:14-28]() is used to execute registered hooks. If `EnableHooks` is false, or if no hook is registered for a given key, it silently skips execution.

For `market.APIClient`, the `NewAPIClient` function [market/api_client.go:22-36]() checks for the `SET_HTTP_CLIENT` hook to potentially replace the default HTTP client.

For `binance.FuturesTrader`, the `NewFuturesTrader` function [trader/binance/futures.go:65-74]() checks for the `NEW_BINANCE_TRADER` hook to modify the Binance client, for example, to add a custom `Transport` for proxy routing.

### Available Hook Extension Points

| Hook Constant | Call Site | Purpose |
|---------------|-----------|---------|
| `SET_HTTP_CLIENT` | `market/api_client.go:27` | Injects a custom `*http.Client` for market data fetching. [market/api_client.go:27-31]() |
| `GETIP` | `hook/hooks.go:36` | Retrieves a specific IP/Proxy for a given User ID. [hook/hooks.go:36]() |
| `NEW_BINANCE_TRADER` | `trader/binance/futures.go:71` | Modifies the Binance client (e.g., adding `Transport` for proxies). [hook/hooks.go:37]() |
| `NEW_ASTER_TRADER` | `hook/hooks.go:38` | Modifies the Aster DEX client. [hook/hooks.go:38]() |

**Sources:** [hook/hooks.go:1-40](), [hook/http_client_hook.go:1-23](), [market/api_client.go:22-36](), [trader/binance/futures.go:65-74]()

---

## GridTrader Extension (Optional)

For exchanges supporting advanced order types, implement the `GridTrader` interface. If an exchange lacks native support, use the `GridTraderAdapter` to wrap the basic `Trader`.

### Adapter Pattern for Basic Exchanges

The `GridTraderAdapter` [trader/interface.go:20-24]() provides fallback behavior by using stop-loss/take-profit methods to simulate limit orders. The `PlaceLimitOrder` method [trader/interface.go:33-64]() sets leverage and then uses `SetStopLoss` for BUY orders and `SetTakeProfit` for SELL orders. The `CancelOrder` method [trader/interface.go:66-82]() attempts to use the underlying trader's `CancelOrder` if available, otherwise logs a warning.

```mermaid
graph LR
    subgraph Adapter["GridTraderAdapter (trader/interface.go)"]
        PL["PlaceLimitOrder()"] --> SL["Trader.SetStopLoss() (for BUYS)"]
        PL --> TP["Trader.SetTakeProfit() (for SELLS)"]
        CO["CancelOrder()"] --> COI["Trader.CancelOrder() (if supported)"]
        CO --> COF["Fallback: Log Warning"]
    end
```

**Sources:** [trader/interface.go:20-88]()

---

## Testing Your Integration

Integrations must include unit tests verifying interface compliance, symbol conversion, and security logic.

### Implementation Checklist

1.  **Interface Compliance**: Ensure the struct implements `types.Trader`. [trader/indodax/trader_test.go:29-32]()
2.  **Symbol Logic**: Test conversion to/from exchange formats. [trader/indodax/trader_test.go:55-103]()
3.  **Nonce/Signing**: Verify deterministic signature generation. [trader/indodax/trader_test.go:129-170]()
4.  **Restriction Enforcement**: Verify that unsupported features (e.g., Shorting on Spot) return errors. [trader/indodax/trader_test.go:173-211]()
5.  **Hook Verification**: If using hooks, ensure `HookExec` correctly handles `nil` results when no hook is registered. [hook/hooks.go:14-28]()

---

## Reference Implementations

-   **Indodax (Spot CEX)**: [trader/indodax/trader.go]()
-   **Hyperliquid (Perp DEX)**: [trader/hyperliquid/trader.go]()
-   **Binance Futures (CEX)**: [trader/binance/futures.go]()
-   **Gate.io Futures (CEX)**: [trader/gate/trader.go]()
-   **Lighter (DEX)**: [trader/lighter/account.go]()
-   **Bybit (CEX)**: [trader/bybit/trader.go]()
-   **Aster (DEX)**: [trader/aster/trader_account.go]()
-   **Bitget (CEX)**: [trader/bitget/trader_account.go]()
-   **Interface Definitions**: [trader/interface.go]()
-   **Hook Examples**: [hook/README.md]()

**Sources:** [trader/indodax/trader.go:1-240](), [trader/hyperliquid/trader.go:1-189](), [trader/interface.go:1-88](), [hook/README.md:1-270](), [trader/binance/futures.go:1-184](), [trader/gate/trader.go:1-118](), [trader/lighter/account.go:1-205](), [trader/bybit/trader.go:1-201](), [trader/aster/trader_account.go:1-222](), [trader/bitget/trader_account.go:1-206]()

---

# Page: Custom & Self-Hosted AI Models

# Custom & Self-Hosted AI Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp/config.go](mcp/config.go)
- [mcp/context_guard.go](mcp/context_guard.go)
- [mcp/context_guard_test.go](mcp/context_guard_test.go)
- [mcp/logger.go](mcp/logger.go)
- [mcp/options.go](mcp/options.go)
- [mcp/provider/minimax.go](mcp/provider/minimax.go)
- [mcp/providers.go](mcp/providers.go)
- [mcp/request.go](mcp/request.go)

</details>



This document explains how to integrate custom or self-hosted AI models with NOFX. While the system provides native support for providers like DeepSeek and Qwen, the **Model Context Protocol (MCP)** client architecture allows for any OpenAI-compatible API to be used. This includes self-hosted LLMs (via vLLM or llama.cpp), alternative cloud providers, and the specialized **Claw402** USDC-based payment gateway.

**Scope**: This page covers the `mcp.Client` implementation, the `X402` payment flow, model configuration via the API, and request/response formatting.

---

## MCP Client Architecture

The NOFX backend uses a unified `mcp.Client` to handle all AI communications. It supports a functional options pattern for configuration and uses a "Hooks" system to allow provider-specific overrides (polymorphism) while maintaining a consistent retry and call logic.

### Key Components

| Entity | Role | Location |
| :--- | :--- | :--- |
| `mcp.AIClient` | Interface defining `CallWithMessages` and configuration methods. | [mcp/client.go:90-145]() |
| `mcp.Client` | Base implementation of the AI client with retry logic and request building. | [mcp/client.go:69-85]() |
| `mcp.Config` | Centralized configuration for timeouts, retries, and model parameters. | [mcp/config.go:14-38]() |
| `mcp.TokenUsage` | Structure for tracking token consumption and payment channels. | [mcp/client.go:49-55]() |

### Data Flow: AI Request Execution

The following diagram illustrates how a trading decision request flows from the core engine through the MCP client to an external API.

```mermaid
graph TD
    subgraph "Decision Space"
        ENGINE["AutoTrader.GetFullDecisionWithStrategy"]
    end

    subgraph "MCP Client Space"
        CLIENT["mcp/client.go<br/>Client.CallWithMessages"]
        HOOKS["mcp/client.go<br/>ClientHooks.Call"]
        GUARD["mcp/client.go<br/>truncateMessages"]
        BUILD["mcp/client.go<br/>BuildMCPRequestBody"]
    end

    subgraph "External Space"
        API["Custom / Provider API<br/>/chat/completions"]
    end

    ENGINE -->|"systemPrompt, userPrompt"| CLIENT
    CLIENT -->|"Retry Loop [mcp/client.go:179]"| HOOKS
    HOOKS --> GUARD
    GUARD -->|"Truncated Messages"| BUILD
    BUILD -->|"JSON POST [mcp/client.go:244]"| API
    API -->|"Response String"| HOOKS
    HOOKS -->|"Result"| CLIENT
    CLIENT -->|"aiResponse"| ENGINE
```
**Sources**: [mcp/client.go:170-210](), [mcp/client.go:216-251](), [mcp/client.go:234-241]()

---

## Claw402 and X402 Payment Integration

NOFX supports **Claw402**, a specialized provider that uses the **x402 v2 protocol** for per-call USDC payments. This allows users to pay for high-end models directly from an EVM wallet without traditional API keys.

### X402 Payment Flow

When a request is made to a Claw402 endpoint, the server responds with an `HTTP 402 Payment Required` status and a challenge header. The client signs this challenge using an EIP-712 signature (USDC TransferWithAuthorization) and retries the request with the payment header.

```mermaid
sequenceDiagram
    participant C as payment/claw402.go<br/>Claw402Client
    participant P as payment/x402.go<br/>DoX402Request
    participant API as Claw402 API<br/>https://claw402.ai
    participant W as wallet/balance.go<br/>EVM Wallet

    C->>P: Call(system, user)
    P->>API: POST (Initial Request)
    API-->>P: HTTP 402 + Payment-Required Header
    P->>W: SignX402Payment (EIP-712)
    W-->>P: Base64 Signature
    P->>API: POST (with X-Payment header)
    API-->>P: HTTP 200 + LLM Stream
    P-->>C: Response Text
```
**Sources**: [mcp/payment/x402.go:205-230](), [mcp/payment/claw402.go:169-174](), [mcp/payment/x402.go:182-202]()

### Insufficient Funds Protection
Before making a call, the `Claw402Client` performs a `preflightBalance` check. It estimates the cost of the call based on the model and a safety multiplier.

*   **Standard Multiplier**: 1.5x [mcp/payment/claw402.go:21]()
*   **Reasoner Multiplier**: 4.0x (to account for Chain-of-Thought tokens) [mcp/payment/claw402.go:22]()

If the cached USDC balance is below `store.GetModelPrice(model) * multiplier`, an `ErrInsufficientFunds` error is returned to prevent wasted RPC calls. [mcp/payment/claw402.go:195-215]()

---

## Configuration and Custom Endpoints

### API Model Configuration

AI models are managed through the `AIModel` store and the `handleUpdateModelConfigs` API handler.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `Provider` | Set to `"custom"` for generic OpenAI APIs or `"claw402"`. | [mcp/client.go:150]() |
| `CustomAPIURL` | The base URL. If it ends in `#`, the client uses the full URL without appending `/chat/completions`. | [mcp/client.go:153-160]() |
| `APIKey` | The Bearer token (or EVM Private Key for Claw402). | [api/handler_ai_model.go:102-111]() |
| `CustomModelName`| The model identifier string passed to the API. | [api/handler_ai_model.go:99]()

### Registering Custom Providers

The `mcp` package allows for dynamic registration of AI providers using `mcp.RegisterProvider`. This enables custom implementations to be plugged into the MCP client architecture. For example, the `MiniMaxClient` is registered as follows:

```go
func init() {
	mcp.RegisterProvider(mcp.ProviderMiniMax, func(opts ...mcp.ClientOption) mcp.AIClient {
		return NewMiniMaxClientWithOptions(opts...)
	})
}
```
This `init` function ensures that when `mcp.ProviderMiniMax` is requested, `NewMiniMaxClientWithOptions` is called to create a client instance, allowing for provider-specific logic and default configurations.
**Sources**: [mcp/provider/minimax.go:14-17]()

### Custom Base URLs and Model Names

The `mcp.Client` can be configured with custom base URLs and model names using `ClientOption` functions. These options allow overriding the default settings for a provider.

*   `WithBaseURL(baseURL string)`: Sets the base URL for the AI API endpoint. [mcp/options.go:123-127]()
*   `WithModel(model string)`: Sets the specific model name to be used for requests. [mcp/options.go:130-134]()
*   `WithUseFullURL(useFullURL bool)`: If `true`, the client will use the `BaseURL` as the full endpoint URL without appending `/chat/completions`. [mcp/options.go:145-149]()

For example, a custom MiniMax client can be configured with specific options:
```go
func (c *MiniMaxClient) SetAPIKey(apiKey string, customURL string, customModel string) {
	c.APIKey = apiKey
	// ... logging ...
	if customURL != "" {
		c.BaseURL = customURL
		c.Log.Infof("🔧 [MCP] MiniMax using custom BaseURL: %s", customURL)
	} else {
		c.Log.Infof("🔧 [MCP] MiniMax using default BaseURL: %s", c.BaseURL)
	}
	if customModel != "" {
		c.Model = customModel
		c.Log.Infof("🔧 [MCP] MiniMax using custom Model: %s", customModel)
	} else {
		c.Log.Infof("🔧 [MCP] MiniMax using default Model: %s", c.Model)
	}
}
```
This `SetAPIKey` method demonstrates how a provider can dynamically update its `BaseURL` and `Model` based on user-provided custom settings.
**Sources**: [mcp/provider/minimax.go:50-68]()

### Streaming Behavior

The `mcp.Request` struct includes a `Stream` field (`bool`) which, when set to `true`, indicates that the client expects a streaming response from the AI model. [mcp/request.go:56]() This is crucial for real-time interaction and processing of AI outputs.

### Retries and Timeouts

The `mcp.Client` is configured with robust retry and timeout mechanisms to handle transient network issues or API rate limits. These are configurable via `ClientOption` functions:

*   `WithMaxRetries(maxRetries int)`: Sets the maximum number of retries for a request. [mcp/options.go:59-63]()
*   `WithRetryWaitBase(waitTime time.Duration)`: Sets the base duration for exponential backoff between retries. [mcp/options.go:69-73]()
*   `WithTimeout(timeout time.Duration)`: Sets the overall request timeout duration. This also updates the underlying `http.Client`'s timeout. [mcp/options.go:43-53]()

The default configuration for these parameters is defined in `mcp.DefaultConfig()`:
*   `MaxRetries`: `MaxRetryTimes` (constant, typically 3). [mcp/config.go:46]()
*   `RetryWaitBase`: 2 seconds. [mcp/config.go:47]()
*   `Timeout`: `DefaultTimeout` (constant, typically 30 seconds). [mcp/config.go:48]()

The `mcp.Config` also includes `RetryableErrors` which is a list of error strings that trigger a retry. [mcp/config.go:30]()

### Context Guarding
To prevent API errors due to excessive prompt length, the client uses a `MaxContext` guard. When `MaxContext > 0`, the client automatically truncates the oldest messages in the conversation to fit within the token limit before sending the request. [mcp/client.go:234-241]()

The `truncateMessages` function (and its `Any` variant) is responsible for this logic. It estimates token counts based on character length and removes non-system messages from the beginning of the conversation history until the estimated token count is within the `MaxContext` budget, accounting for `MaxTokens` for the expected response. System messages are always preserved.
**Sources**: [mcp/context_guard.go:42-94](), [mcp/context_guard.go:97-147](), [mcp/context_guard.go:8-19]()

```mermaid
graph TD
    A[Incoming Messages] --> B{MaxContext > 0?}
    B -- No --> C[Send All Messages]
    B -- Yes --> D[Estimate Total Tokens]
    D --> E{Estimated Tokens <= MaxContext - MaxTokens?}
    E -- Yes --> C
    E -- No --> F[Separate System & Other Messages]
    F --> G[Estimate System Tokens]
    G --> H{Remaining Budget > 0?}
    H -- No --> I[Send Original Messages (No Truncation)]
    H -- Yes --> J[Iteratively Remove Oldest Other Messages]
    J --> K{Tokens <= Remaining Budget?}
    K -- No --> J
    K -- Yes --> L[Combine System & Truncated Other Messages]
    L --> C
```
**Sources**: [mcp/context_guard.go:42-94](), [mcp/context_guard.go:97-147]()

---

## Supported Models and Pricing (Claw402)

The frontend defines available models and their pricing for the Claw402 provider.

| Model ID | Display Name | Estimated Price | Icon |
| :--- | :--- | :--- | :--- |
| `deepseek-v4-flash` | DeepSeek V4 Flash | $0.003/call | ⚡ |
| `deepseek-reasoner` | DeepSeek R1 | $0.005/call | 🤔 |
| `gpt-5.4-pro` | GPT-5.4 Pro | $0.50/call | 🧠 |
| `claude-opus` | Claude Opus | $0.12/call | 🎯 |

**Sources**: [web/src/components/trader/model-constants.ts:48-65]()

---

## Technical Reference: Request/Response Flow

### Request Construction
The `BuildMCPRequestBody` function constructs the standard chat completion object:

1.  **System Prompt**: Added as the first message with `role: "system"`. [mcp/client.go:221-226]()
2.  **User Prompt**: Added as the second message with `role: "user"`. [mcp/client.go:228-231]()
3.  **Parameters**: `model`, `messages`, and `temperature` are included. [mcp/client.go:244-248]()
4.  **OpenAI Compatibility**: OpenAI models use `max_completion_tokens`, while others use `max_tokens`. [mcp/client.go:250-254]()

The `mcp.Request` struct defines the full range of parameters that can be sent to an AI model, including `Temperature`, `MaxTokens`, `TopP`, `FrequencyPenalty`, `PresencePenalty`, `Stop` sequences, and `Tools` for function calling.
**Sources**: [mcp/request.go:51-72]()

### Onboarding Flow
For new users, the `handleBeginnerOnboarding` handler automatically generates a Claw402 wallet and saves it to the environment and database. [api/handler_onboarding.go:56-109]()

**Sources**: [api/handler_onboarding.go:83-85](), [mcp/client.go:216-251]()

---

# Page: Multi-Account & Performance Tuning

# Multi-Account & Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [provider/nofxos/ai500_cache.go](provider/nofxos/ai500_cache.go)
- [provider/nofxos/ai500_cache_test.go](provider/nofxos/ai500_cache_test.go)
- [provider/nofxos/client_resolve.go](provider/nofxos/client_resolve.go)
- [store/decision.go](store/decision.go)
- [store/store.go](store/store.go)
- [trader/auto_trader.go](trader/auto_trader.go)

</details>



This document covers performance optimization strategies for the NOFX trading system, including API response times, database query optimization, trading loop efficiency, and resource management. It specifically addresses running many traders per user, isolation, scan interval tuning, caching, concurrency, and database tuning.

For frontend-specific caching strategies using SWR hooks, see [State Management & Data Fetching](). For deployment and scaling across multiple instances, see [Multi-Instance Deployment]().

---

## Overview

NOFX performance tuning focuses on four critical paths:

1.  **API Layer**: Response time optimization for real-time data endpoints.
2.  **Database Layer**: Query optimization, indexing, and connection management.
3.  **Trading Loop**: Efficient execution cycle timing and resource usage.
4.  **Market Data Caching**: Reducing external API calls for indicators and funding rates.

The system is designed to support multiple concurrent traders, each with independent trading loops, while serving real-time competition data to multiple frontend clients.

Sources: [api/server.go:1-56](), [manager/trader_manager.go:28-45](), [trader/auto_trader.go:167-193]()

---

## API Response Optimization

### Competition Data Caching

The most frequently accessed endpoint `/api/competition` implements a 30-second cache to prevent redundant calculations across multiple concurrent requests. This is critical as calculating competition data involves fetching real-time account info and P&L from every trader on the platform.

**Competition Endpoint Flow Diagram**
```mermaid
graph TB
    subgraph "Competition Endpoint Flow"
        Request["HTTP GET /api/competition"]
        CheckCache["Check CompetitionCache timestamp"]
        CacheValid{"Cache age < 30s?"}
        ReturnCache["Return cached data (instant)"]
        FetchData["Fetch data from all traders"]
        Concurrent["getConcurrentTraderData()"]
        UpdateCache["Update cache + timestamp"]
        ReturnFresh["Return fresh data"]
    end
    
    Request --> CheckCache
    CheckCache --> CacheValid
    CacheValid -->|"Yes"| ReturnCache
    CacheValid -->|"No"| FetchData
    FetchData --> Concurrent
    Concurrent --> UpdateCache
    UpdateCache --> ReturnFresh
```

**Implementation Details**:
The `CompetitionCache` struct in `TraderManager` stores both data and timestamp:
[manager/trader_manager.go:22-26]()

Cache validation logic in `GetCompetitionData` checks the age before fetching fresh data:
[manager/trader_manager.go:199-211]()

Sources: [manager/trader_manager.go:22-26](), [manager/trader_manager.go:199-211]()

---

### Concurrent Data Fetching

When the competition cache expires, the system fetches data from all traders concurrently using goroutines with individual timeouts. This prevents a single slow exchange API (common with DEX integrations) from blocking the entire response.

**Trader Data Concurrency Diagram**
```mermaid
graph LR
    subgraph "TraderManager Code Entities"
        TM["TraderManager"]
        GCTD["getConcurrentTraderData()"]
        AT["AutoTrader.GetAccountInfo()"]
    end

    TM -- "Calls" --> GCTD
    GCTD -- "Goroutine per Trader" --> AT
    AT -- "Exchange API Call" --> Exchange["Exchange Interface"]
```

**Concurrent Fetcher Implementation**:
[manager/trader_manager.go:231]() calls the internal helper `getConcurrentTraderData`.

Each trader fetch runs in a goroutine with:
-   **10-second timeout** per trader to accommodate slow DEX responses.
-   **Context cancellation** for timeout enforcement.
-   **Channel-based result collection** to handle failures gracefully.

Sources: [manager/trader_manager.go:231]()

---

## Database Query Optimization

### Batch Loading Pattern

The system uses batch loading to minimize database round trips when initializing multiple traders. Instead of querying related entities (AI Models, Exchanges, Strategies) for each trader individually, it performs bulk queries.

[manager/trader_manager.go:120-123]() shows `AutoStartRunningTraders` fetching all trader configurations in a single query: `st.Trader().ListAll()`.

### Index Strategy

The database schema includes strategic indexes on high-frequency query columns to ensure fast lookups as the trade history grows.

| Table | Column | Query Pattern | Source |
|-------|--------|---------------|--------|
| `traders` | `user_id` | User trader lists | [store/trader.go:23]() |
| `traders` | `created_at` | Order of list display | [store/trader.go:33]() |
| `decision_records` | `trader_id`, `timestamp` | Efficient retrieval of trader-specific decision history | [store/decision.go:19](), [store/decision.go:20]() |

Sources: [store/trader.go:22-34](), [store/trader.go:81-91](), [store/decision.go:19-20]()

---

## Trading Loop Performance

### Scan Interval Tuning

Each `AutoTrader` runs an independent loop with a configurable `ScanInterval`. The system defaults to a **15-minute** interval, which is the recommended balance between responsiveness and AI cost.

[trader/auto_trader.go:145]()
```go
	// Scan configuration
	ScanInterval time.Duration // Scan interval (recommended 15 minutes)
```

The `ScanIntervalMinutes` field in the `Trader` model is stored in the database with a default of 15 minutes:
[store/trader.go:29]()
```go
ScanIntervalMinutes int `gorm:"column:scan_interval_minutes;default:15" json:"scan_interval_minutes"`
```

**Tuning Recommendations**:
-   **Standard AI Trading**: 15 minutes (Default).
-   **Active Scaling**: 5-10 minutes.
-   **Conservative Mode**: 30-60 minutes.

### Market Data Strategy

To optimize market data retrieval, NOFX shifted from a WebSocket-based cache to direct API calls via `CoinAnk`. This reduces the background memory footprint and network overhead of maintaining hundreds of WebSocket streams for unused symbols.

[main.go:104]()
```go
	logger.Info("📊 Using CoinAnk API for all market data (WebSocket cache disabled)")
```

Sources: [store/trader.go:29](), [main.go:104](), [trader/auto_trader.go:145]()

### AI500 List Caching

The AI500 coin list, provided by `nofxos`, is frequently accessed for strategy evaluation and display. To reduce redundant external API calls and potential costs (especially when routed through Claw402), a TTL cache is implemented.

**AI500 Cache Flow Diagram**
```mermaid
graph TD
    A[GetAI500ListCached(client)] --> B{Cache Valid? (age < 5min)}
    B -- Yes --> C[Return Cached Data]
    B -- No --> D[Call fetchAI500ListFn(client)]
    D -- Success --> E[Update Cache]
    E --> C
    D -- Failure --> F{Stale Data Exists?}
    F -- Yes --> G[Log Warning, Return Stale Data]
    F -- No --> H[Return Error]
```

**Implementation Details**:
-   The `ai500Cache` is a global singleton protected by a `sync.Mutex`. [provider/nofxos/ai500_cache.go:21]()
-   `ai500CacheTTL` is set to 5 minutes. [provider/nofxos/ai500_cache.go:13]()
-   `GetAI500ListCached` checks the cache timestamp before making an upstream call. [provider/nofxos/ai500_cache.go:34-37]()
-   If the upstream call fails but stale data is available, the stale data is returned to maintain functionality. [provider/nofxos/ai500_cache.go:41-46]()
-   The `fetchAI500ListFn` is swappable for testing. [provider/nofxos/ai500_cache.go:24-26]()

Sources: [provider/nofxos/ai500_cache.go:1-59](), [provider/nofxos/ai500_cache_test.go:1-86]()

---

## Concurrency & Resource Management

### Goroutine Management

Each `AutoTrader` manages its lifecycle using a `sync.WaitGroup` and a stop channel to ensure clean shutdowns without goroutine leaks.

**AutoTrader Lifecycle Diagram**
```mermaid
graph TB
    subgraph "AutoTrader Lifecycle"
        AT["AutoTrader.Run()"]
        Loop["Trading Loop (Goroutine)"]
        Mon["Monitor Goroutine"]
        Stop["Stop()"]
        WG["monitorWg.Wait()"]
    end

    AT -- "Spawns" --> Loop
    AT -- "Spawns" --> Mon
    Stop -- "Closes" --> stopMonitorCh["stopMonitorCh"]
    Mon -- "Detects Close" --> Exit["Exit Goroutine"]
    Exit -- "Done" --> WG
```

**Implementation Details**:
-   **WaitGroup**: `monitorWg` ensures all sub-tasks finish before the trader fully stops. [trader/auto_trader.go:192]().
-   **Mutex Protection**: `isRunningMutex` prevents race conditions during status changes. [trader/auto_trader.go:187]().

### Memory Management

To prevent memory bloat, `AutoTrader` maintains small, targeted caches that are cleared or managed per-instance:
-   `peakPnLCache`: Tracks peak profit per symbol for trailing stops. [trader/auto_trader.go:193]().
-   `positionFirstSeenTime`: Tracks how long a position has been open. [trader/auto_trader.go:190]().

Sources: [trader/auto_trader.go:186-193](), [manager/trader_manager.go:92-116]()

---

## Multi-Account Isolation

NOFX is designed to support multiple traders per user, each operating independently. This is achieved through:

-   **Unique Trader IDs**: Each `AutoTrader` instance has a unique `ID` and `ExchangeID` to distinguish it. [trader/auto_trader.go:75](), [trader/auto_trader.go:82]().
-   **Separate Configuration**: Each trader has its own `AutoTraderConfig` including API keys, AI model, and strategy settings. [trader/auto_trader.go:73-164]().
-   **Independent Goroutines**: As described above, each `AutoTrader` runs its own trading loop in a dedicated goroutine, ensuring isolation of execution. [manager/trader_manager.go:98-104]().
-   **Database Scoping**: Trader-specific data (decisions, positions, orders, equity) is stored with `trader_id` as a foreign key, allowing efficient retrieval and isolation of data per trader. For example, `DecisionRecordDB` uses `TraderID` as part of its index. [store/decision.go:19]().

This architecture allows users to run diverse strategies across different exchanges or accounts without interference, while the `TraderManager` orchestrates their collective lifecycle.

Sources: [trader/auto_trader.go:73-164](), [trader/auto_trader.go:75](), [trader/auto_trader.go:82](), [manager/trader_manager.go:98-104](), [store/decision.go:19]()

---

## Database Tuning

### PostgreSQL vs. SQLite

NOFX supports both SQLite and PostgreSQL as database backends.

-   **SQLite**: Default for ease of setup and local development. Suitable for smaller deployments or single-user instances.
-   **PostgreSQL**: Recommended for production environments, multi-user deployments, and scenarios requiring high concurrency, scalability, and robust data integrity.

The choice of database is configured via environment variables `DB_TYPE`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `DB_SSLMODE`. [config/config.go:32-39]().

The `store.NewWithConfig` function initializes the appropriate GORM dialect based on the configuration. [store/store.go:68-71]().

### Connection Pooling

GORM, used by NOFX for database interactions, automatically manages connection pooling. For PostgreSQL, tuning connection pool parameters (e.g., `MaxOpenConns`, `MaxIdleConns`, `ConnMaxLifetime`) can further optimize performance under heavy load. These are typically configured at the GORM dialect level or directly on the underlying `sql.DB` object.

Sources: [config/config.go:32-39](), [store/store.go:68-71]()

---

## Performance Tuning Summary Table

| Optimization Area | Code Entity | Technique | Impact |
|-------------------|-------------|-----------|--------|
| **API Latency** | `TraderManager` | `CompetitionCache` | 95% reduction in competition load time. |
| **Concurrency** | `manager.getConcurrentTraderData` | `sync.WaitGroup` + `context.Timeout` | Prevents slow exchanges from hanging the UI. |
| **Market Data** | `main.go` | API-driven (CoinAnk) | Lower background RAM/Network overhead vs WebSockets. |
| **Market Data Caching** | `provider/nofxos/ai500_cache.go` | TTL Cache for AI500 list | Reduces external API calls and costs, improves UI responsiveness. |
| **DB Performance** | `store.TraderStore` | GORM Indexing on `user_id` | Constant time lookup for multi-user environments. |
| **DB Performance** | `store.DecisionStore` | GORM Indexing on `trader_id`, `timestamp` | Efficient retrieval of historical decision data. |
| **Memory** | `AutoTrader` | Targeted map usage | Prevents long-running instances from leaking memory. |
| **Multi-Account Isolation** | `AutoTrader`, `TraderManager` | Unique IDs, independent goroutines, DB scoping | Enables running many traders per user without interference. |

Sources: [manager/trader_manager.go:199-211](), [manager/trader_manager.go:231](), [main.go:104](), [store/trader.go:23](), [store/decision.go:19-20](), [trader/auto_trader.go:186-193](), [provider/nofxos/ai500_cache.go:1-59]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PR_TITLE_GUIDE.md](.github/PR_TITLE_GUIDE.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/pr-checks-run.yml](.github/workflows/pr-checks-run.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers contributing to NOFX. It covers the development environment setup, testing infrastructure, CI/CD pipelines, and development workflow. For details on environment variables and database setup, see [Authentication & User Management](#2.3). For production deployment options, see [Installation & Deployment](#2.1).

## Testing Architecture Overview

NOFX employs a comprehensive testing strategy spanning both backend and frontend components, with automated CI/CD pipelines ensuring code quality.

```mermaid
graph TB
    subgraph "Development Workflow"
        Dev["Developer"]
        LocalTest["Local Testing"]
        Commit["Git Commit/Push"]
    end
    
    subgraph "Backend Testing"
        GoTest["go test"]
        BackendTests["Backend Test Suites"]
        CoverageGen["Coverage Generation"]
    end
    
    subgraph "Frontend Testing"
        Vitest["Vitest Runner"]
        FrontendTests["Frontend Test Suites"]
        JSDOM["jsdom Environment"]
        RTL["@testing-library/react"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions"]
        BackendJob["backend-checks job"]
        FrontendJob["frontend-checks job"]
        PRChecks["pr-checks.yml"]
    end
    
    subgraph "Test Utilities"
        Makefile["Makefile Commands"]
        PackageJSON["web/package.json Scripts"]
        SetupFiles["web/src/test/setup.ts"]
    end
    
    Dev --> LocalTest
    LocalTest --> Makefile
    LocalTest --> PackageJSON
    
    Makefile --> GoTest
    Makefile --> Vitest
    
    GoTest --> BackendTests
    GoTest --> CoverageGen
    
    Vitest --> FrontendTests
    Vitest --> JSDOM
    FrontendTests --> RTL
    FrontendTests --> SetupFiles
    
    Commit --> GHA
    GHA --> BackendJob
    GHA --> FrontendJob
    GHA --> PRChecks
    
    BackendJob --> GoTest
    FrontendJob --> Vitest
```

**Sources:** [Makefile:1-153](), [.github/workflows/test.yml:1-55](), [web/vitest.config.ts:1-12](), [web/package.json:1-73]()

### Testing Stack

| Component | Backend | Frontend |
|-----------|---------|----------|
| **Test Runner** | `go test` | `vitest` [web/package.json:62]() |
| **Assertions** | Standard `testing` package | `@testing-library/jest-dom` [web/package.json:40]() |
| **Environment** | Native Go | `jsdom` [web/vitest.config.ts:8]() |
| **Testing Library** | Standard library | `@testing-library/react` [web/package.json:41]() |
| **CI/CD** | GitHub Actions | GitHub Actions |

**Sources:** [web/package.json:38-63](), [.github/workflows/test.yml:1-55](), [web/vitest.config.ts:1-12]()

## Development Environment Setup

For a detailed step-by-step guide on setting up your local environment, IDE configuration, and toolchains, see [Development Environment & Contribution Workflow](#10.1).

### Prerequisites

The following tools are required for NOFX development:

| Tool | Version | Purpose |
|------|---------|---------|
| **Go** | 1.21+ | Backend runtime [.github/workflows/pr-checks.yml:182]() |
| **Node.js** | 18+ | Frontend build tooling [.github/workflows/pr-checks-run.yml:110]() |
| **npm** | Latest | Package management |
| **Git** | Latest | Version control |

**Sources:** [.github/workflows/test.yml:22,46](), [.github/workflows/pr-checks.yml:182](), [.github/workflows/pr-checks-run.yml:110]()

### Initial Setup

1.  **Clone Repository:**
    ```bash
    git clone https://github.com/NoFxAiOS/nofx.git
    cd nofx
    ```

2.  **Install Backend Dependencies:**
    ```bash
    make deps
    # or
    go mod download
    ```

3.  **Install Frontend Dependencies:**
    ```bash
    make deps-frontend
    # or
    cd web && npm install
    ```

**Sources:** [Makefile:137-153]()

## Backend Testing

For details on writing backend tests, using mocks, and analyzing coverage, see [Backend Testing](#10.2).

### Running Backend Tests

**Run All Backend Tests:**
```bash
make test-backend
# or
go test -v ./...
```

**Generate Coverage Report:**
```bash
make test-coverage
# or
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out -o coverage.html
```

**Sources:** [Makefile:36-50](), [.github/workflows/test.yml:27-32]()

## Frontend Testing

For details on Vitest configuration, component testing patterns, and API mocking, see [Frontend Testing](#10.3).

### Vitest Configuration

The frontend uses Vitest configured with `jsdom` for a browser-like testing environment [web/vitest.config.ts:1-12](). Global setup, including a `localStorageMock` utility, is handled in [web/src/test/setup.ts:1-32]().

### Running Frontend Tests

**Run All Frontend Tests:**
```bash
make test-frontend
# or
cd web && npm run test
```

**Sources:** [Makefile:41-43](), [web/package.json:14]()

## CI/CD Pipelines

For details on automated workflows, branch protection, and deployment automation, see [CI/CD Pipelines](#10.4).

### GitHub Actions Workflows

NOFX utilizes a multi-layered workflow strategy to ensure code quality while safely handling contributions from forks [ .github/workflows/README.md:24-110 ]():

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `test.yml` | Core functional testing | Push/PR to `main`, `dev` [.github/workflows/test.yml:3-7]() |
| `pr-checks.yml` | Strict format & size validation | Pull Requests [.github/workflows/pr-checks.yml:3-8]() |
| `pr-checks-run.yml` | Advisory checks (read-only) for forks | Pull Requests [.github/workflows/pr-checks-run.yml:11-14]() |
| `pr-checks-comment.yml` | Results reporting for forks | `workflow_run` completion [.github/workflows/pr-checks-comment.yml:11-13]() |

**Sources:** [.github/workflows/test.yml:1-55](), [.github/workflows/pr-checks.yml:1-210](), [.github/workflows/README.md:24-110]()

### PR Quality Enforcement

The system checks for **Conventional Commits** format in PR titles (e.g., `feat(trader): description`) [ .github/workflows/pr-checks.yml:32-61 ](). Automated checks also label PRs by size:
*   **Small**: < 300 lines [ .github/workflows/pr-checks.yml:131-133 ]()
*   **Medium**: < 1000 lines [ .github/workflows/pr-checks.yml:134-136 ]()
*   **Large**: > 1000 lines [ .github/workflows/pr-checks.yml:137-140 ]()

**Sources:** [.github/workflows/pr-checks.yml:115-167]()

### PR Title Guide

The project follows a recommended Conventional Commits format for PR titles to maintain consistency and enable automated changelog generation. While not mandatory, adhering to this format is encouraged. The `pr-checks.yml` workflow uses `amannn/action-semantic-pull-request@v5` to validate PR titles against defined types and scopes [ .github/workflows/pr-checks.yml:28-61 ](). If a PR title doesn't follow the format, an automated comment is posted with suggestions, but it does not block the PR from being merged [ .github/workflows/pr-checks.yml:64-113 ]().

#### PR Title Format Diagram
```mermaid
graph TD
    A[PR Title] --> B{Matches "type(scope): description"?};
    B -- Yes --> C[✅ Valid Title];
    B -- No --> D[⚠️ Invalid Title];
    D --> E[Automated Comment Posted];
    E --> F[PR Not Blocked];
    F --> G[Review & Merge Possible];

    subgraph "Conventional Commits"
        type[Type: feat, fix, docs, style, refactor, perf, test, chore, ci, security, build]
        scope[Scope: exchange, trader, ai, api, ui, frontend, backend, security, deps, workflow, github, actions, config, docker, build, release]
        description[Description: present tense, lowercase, no period]
    end

    B -- No --> type;
    B -- No --> scope;
    B -- No --> description;
```
**Sources:** [.github/PR_TITLE_GUIDE.md:1-252](), [.github/workflows/pr-checks.yml:28-61]()

## Makefile Command Reference

The [Makefile:1-153]() provides a unified interface for development tasks.

| Command | Action |
|---------|--------|
| `make test` | Run all tests (Backend + Frontend) [ Makefile:27-33 ]() |
| `make build` | Compile backend binary [ Makefile:57-60 ]() |
| `make run` | Start backend development server [ Makefile:73-75 ]() |
| `make fmt` | Format Go code [ Makefile:83-86 ]() |
| `make docker-up` | Launch system via Docker Compose [ Makefile:117-120 ]() |

**Sources:** [Makefile:1-153]()

---

# Page: Development Environment & Contribution Workflow

# Development Environment & Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bounty_claim.md](.github/ISSUE_TEMPLATE/bounty_claim.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE/README.md](.github/PULL_REQUEST_TEMPLATE/README.md)
- [.github/PULL_REQUEST_TEMPLATE/backend.md](.github/PULL_REQUEST_TEMPLATE/backend.md)
- [.github/PULL_REQUEST_TEMPLATE/docs.md](.github/PULL_REQUEST_TEMPLATE/docs.md)
- [.github/PULL_REQUEST_TEMPLATE/frontend.md](.github/PULL_REQUEST_TEMPLATE/frontend.md)
- [.github/PULL_REQUEST_TEMPLATE/general.md](.github/PULL_REQUEST_TEMPLATE/general.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/pr-template-suggester.yml](.github/workflows/pr-template-suggester.yml)
- [.husky/_/husky.sh](.husky/_/husky.sh)
- [.husky/pre-commit](.husky/pre-commit)
- [SECURITY.md](SECURITY.md)
- [api/route_registry.go](api/route_registry.go)
- [docs/community/bounty-guide.md](docs/community/bounty-guide.md)
- [web/.husky/pre-commit](web/.husky/pre-commit)
- [web/.prettierignore](web/.prettierignore)
- [web/.prettierrc.json](web/.prettierrc.json)
- [web/eslint.config.js](web/eslint.config.js)

</details>



## Purpose and Scope

This document covers the complete setup of a local development environment for NOFX, including prerequisite software installation, dependency management, configuration, and initial system verification. It targets developers who want to contribute to NOFX or run it from source for development and testing purposes. It also details the contribution workflow, including `Makefile` commands, `husky`/`lint-staged` hooks, Pull Request templates, `CODEOWNERS` file, and information about the bounty program and code of conduct.

For production deployment options, see [Installation & Deployment](#2.1). For testing guidelines, see [Backend Testing](#10.2) and [Frontend Testing](#10.3).

---

## Prerequisites

### Required Software

The NOFX development environment requires the following software installed on your system:

| Software | Minimum Version | Purpose | Verification Command |
|----------|----------------|---------|---------------------|
| **Go** | 1.25.11 | Backend compilation and execution | `go version` |
| **Node.js** | 20.x | Frontend build tooling | `node --version` |
| **npm** | 10.x+ | JavaScript package management | `npm --version` |
| **Git** | 2.x+ | Source control | `git --version` |
| **Make** (optional) | Any | Development commands | `make --version` |

### Optional Tools

| Tool | Purpose |
|------|---------|
| **golangci-lint** | Go code linting (`make lint`) |
| **Docker** & **Docker Compose** | Containerized development |
| **PostgreSQL** | Alternative database (SQLite included by default) |
| **sqlite3** | CLI tool for manual database inspection |

**Sources:** [go.mod:3](), [web/package.json:38-63](), [.github/workflows/test.yml:19-22,43-48](), [Makefile:89-92]()

---

## Development Environment Architecture

### Bridging Natural Language to Code Entities

The following diagram maps the high-level system components to their specific implementation files and entry points.

```mermaid
graph TB
    subgraph "Developer Workstation"
        DevTools["Development Tools<br/>IDE, Git, Make"]
        GoSDK["Go 1.25.11<br/>GOPATH, GOROOT"]
        NodeEnv["Node.js 20.x<br/>npm, npx"]
    end
    
    subgraph "Backend Development (Go)"
        MainGo["main.go<br/>func main()"]
        ConfigGo["config/config.go<br/>type Config"]
        StoreGo["store/store.go<br/>NewWithConfig()"]
        EnvFile[".env<br/>Environment Vars"]
        LocalDB["SQLite DB<br/>data/data.db"]
    end
    
    subgraph "Frontend Development (React)"
        WebDir["web/ Directory"]
        PackageJSON["package.json<br/>npm Scripts"]
        ViteConfig["web/vite.config.ts<br/>Vite Plugin React"]
        VitestConfig["web/vitest.config.ts<br/>Testing Config"]
    end
    
    subgraph "Automation & Flow"
        Makefile["Makefile<br/>Task Runner"]
        GHActions[".github/workflows/test.yml<br/>CI Pipeline"]
        Husky["husky<br/>Git Hooks"]
        LintStaged["lint-staged<br/>Pre-commit Linting"]
    end
    
    GoSDK --> MainGo
    MainGo --> ConfigGo
    ConfigGo --> EnvFile
    MainGo --> StoreGo
    StoreGo --> LocalDB
    
    NodeEnv --> PackageJSON
    PackageJSON --> ViteConfig
    PackageJSON --> VitestConfig
    
    DevTools --> Makefile
    Makefile --> MainGo
    Makefile --> WebDir
    GHActions --> MainGo
    GHActions --> WebDir
    Husky --> LintStaged
    LintStaged --> PackageJSON
```

**Sources:** [main.go:23-44](), [config/config.go:26-56](), [web/package.json:1-15](), [Makefile:1-153](), [go.mod:1-31](), [.husky/pre-commit](), [web/.husky/pre-commit]()

---

## Backend Development Setup

### Go Installation and Configuration

1. **Install Go 1.25.11 or later** from [golang.org](https://golang.org/dl/)
2. **Verify installation:**
   ```bash
   go version
   # Should output: go version go1.25.11 or higher
   ```

### Cloning the Repository

```bash
git clone https://github.com/NoFxAiOS/nofx.git
cd nofx
```

### Dependency Management

NOFX uses Go modules for backend dependency management.

**Download Go dependencies:**
```bash
go mod download
# Or using Makefile:
make deps
```

**Key Backend Dependencies:**
* **Web Framework:** `github.com/gin-gonic/gin` [go.mod:13]()
* **Database (ORM):** `gorm.io/gorm` [go.mod:29]()
* **Exchange SDKs:** `go-binance`, `go-hyperliquid`, `bybit.go.api` [go.mod:6,9,21]()
* **Authentication:** `github.com/golang-jwt/jwt/v5` [go.mod:15]()

**Sources:** [go.mod:5-31](), [Makefile:136-140]()

---

## Frontend Development Setup

### Node.js and npm Installation

1. **Install Node.js 20.x or later** from [nodejs.org](https://nodejs.org/)
2. **Verify installation:**
   ```bash
   node --version  # Should be v20.x or higher
   npm --version   # Should be 10.x or higher
   ```

### Frontend Dependencies

Navigate to the frontend directory and install dependencies:

```bash
cd web
npm install
# Or using Makefile from project root:
make deps-frontend
```

**Key Frontend Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | ^18.3.1 | UI framework [web/package.json:28]() |
| `react-router-dom` | ^7.9.5 | Client-side routing [web/package.json:31]() |
| `vite` | ^6.0.7 | Build tool and dev server [web/package.json:61]() |
| `typescript` | ^5.8.3 | Type checking [web/package.json:60]() |
| `swr` | ^2.2.5 | Data fetching and caching [web/package.json:34]() |
| `lightweight-charts` | ^5.1.0 | TradingView charts [web/package.json:25]() |
| `zustand` | ^5.0.2 | State management [web/package.json:36]() |

**Sources:** [web/package.json:16-63](), [web/package-lock.json:1-57]()

---

## Environment Configuration

### Core Configuration Variables

The system initializes via `config.MustInit()`, which parses environment variables into the `Config` struct [config/config.go:60-64]().

| Variable | Description | Default / Requirement |
|----------|-------------|-----------------------|
| `JWT_SECRET` | 32+ byte string for JWT signing | **Required** (Min 32 bytes) [config/config.go:94,99]() |
| `API_SERVER_PORT` | Backend HTTP port | 8080 [config/config.go:77]() |
| `DB_TYPE` | Database engine (`sqlite` or `postgres`) | `sqlite` [config/config.go:80]() |
| `DB_PATH` | Path for SQLite file | `data/data.db` [config/config.go:81]() |
| `TRANSPORT_ENCRYPTION`| Enables browser-side RSA encryption | `false` [config/config.go:111-113]() |

### Security Constraints

The backend will **panic and refuse to start** if the `JWT_SECRET` is:
1. Missing [config/config.go:93-95]()
2. Matches the insecure default value (`default-jwt-secret-change-in-production`) [config/config.go:96-98]()
3. Is shorter than 32 bytes [config/config.go:99-101]()

**Sources:** [config/config.go:15-101](), [main.go:44]()

---

## Development Commands Reference

### Makefile Automation

The [Makefile:1-153]() provides automation for common development tasks:

| Command | Action |
|---------|--------|
| `make run` | Starts backend via `go run main.go` [Makefile:73-75]() |
| `make run-frontend` | Starts frontend dev server via `npm run dev` [Makefile:78-80]() |
| `make test` | Runs both backend and frontend tests [Makefile:27-33]() |
| `make test-coverage` | Generates Go coverage report [Makefile:46-50]() |
| `make build` | Compiles the backend binary `nofx` [Makefile:57-60]() |
| `make clean` | Removes build artifacts and test cache [Makefile:98-104]() |

**Sources:** [Makefile:1-153]()

---

## Testing Setup

### Backend Testing

Backend tests are executed using the standard Go toolchain. The CI pipeline runs these on every push to `main` or `dev` [.github/workflows/test.yml:10-28]().
```bash
go test -v ./...
# Or
make test-backend
```

### Frontend Testing

The frontend uses **Vitest** with a **JSDOM** environment.

**Configuration:**
- **Config:** [web/vitest.config.ts:1-12]()
- **Setup:** [web/src/test/setup.ts:1-32]() (includes `localStorage` mocks)

```bash
cd web && npm run test
# Or from root
make test-frontend
```

**Sources:** [web/package.json:15](), [web/vitest.config.ts:1-12](), [web/src/test/setup.ts:1-32](), [Makefile:41-43]()

---

## System Initialization Flow

This diagram illustrates the sequence of events when a developer starts the system from source.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant BE as Backend (main.go)
    participant Crypto as CryptoService
    participant DB as Store (SQLite/Postgres)
    participant TM as TraderManager
    
    Dev->>BE: go run main.go
    BE->>BE: godotenv.Load()
    BE->>BE: config.MustInit()
    Note over BE: Validates JWT_SECRET length
    BE->>Crypto: NewCryptoService()
    Note over Crypto: Loads AES keys from ENV
    BE->>DB: store.NewWithConfig()
    Note over DB: Automigrates GORM schemas
    BE->>TM: NewTraderManager()
    BE->>TM: LoadTradersFromStore(st)
    Note over TM: Resumes traders where IsRunning=true
    BE->>BE: api.NewServer(...)
    BE->>BE: server.Start()
    Note right of BE: Listening on APIServerPort
```

**Sources:** [main.go:23-145](), [config/config.go:60-170](), [crypto/crypto.go:50-55](), [store/store.go:76-85](), [manager/manager.go:107-112]()

---

## Contribution Workflow

This section outlines the process for contributing code to the NOFX project, from local development setup to Pull Request submission and review.

### Git Hooks with `husky` and `lint-staged`

NOFX uses `husky` to manage Git hooks and `lint-staged` to run linters on staged Git files. This ensures code quality and consistency before commits are made.

#### `husky` Configuration

`husky` hooks are defined in the `.husky/` directory. The primary hook for contributions is `pre-commit`.
The `pre-commit` hook executes `npm test` in the `web/` directory and `lint-staged` in the root.

```bash
#!/usr/bin/env sh
. "$(dirname -- "$0")/_/husky.sh"

# Run web tests
cd web && npm test
cd ..

# Run lint-staged
npx lint-staged
```
This script first navigates into the `web/` directory to run frontend tests, then returns to the root to execute `lint-staged`.

**Sources:** [.husky/pre-commit](), [web/.husky/pre-commit]()

#### `lint-staged` Configuration

`lint-staged` is configured in `package.json` (or a dedicated config file) to run specific commands on staged files matching certain patterns. For the frontend, it typically runs `eslint` and `prettier`.

```json
// web/package.json (excerpt)
{
  "lint-staged": {
    "*.{js,jsx,ts,tsx}": "eslint --fix",
    "*.{js,jsx,ts,tsx,json,css,scss,md}": "prettier --write"
  }
}
```
This configuration ensures that JavaScript/TypeScript files are linted and fixed with ESLint, and various file types are formatted with Prettier before being committed.

**Sources:** [web/package.json:10-13]()

#### Frontend Linting and Formatting

The frontend uses ESLint and Prettier for code quality.
- **ESLint Configuration:** [web/eslint.config.js]() defines rules for TypeScript, React, and React Hooks. It also integrates Prettier.
- **Prettier Configuration:** [web/.prettierrc.json]() specifies formatting rules like `semi: false`, `singleQuote: true`, and `printWidth: 80`.

**Sources:** [web/eslint.config.js:1-89](), [web/.prettierrc.json:1-13]()

### Pull Request (PR) Templates

NOFX utilizes specialized PR templates to guide contributors and ensure all necessary information is provided for efficient reviews. These templates are located in the `.github/PULL_REQUEST_TEMPLATE/` directory.

#### Available Templates

1.  **Backend Template:** `backend.md` [github/PULL_REQUEST_TEMPLATE/backend.md]()
    *   **Use for:** Go code changes, API development, trading logic, backend performance, database changes.
    *   **Includes:** Go test environment, security considerations, performance impact, `go fmt` and `go build` checks.
2.  **Frontend Template:** `frontend.md` [github/PULL_REQUEST_TEMPLATE/frontend.md]()
    *   **Use for:** UI/UX changes, React components, styling, browser compatibility, frontend performance.
    *   **Includes:** Screenshots/demo requirements, browser testing, internationalization checks, `npm run lint` and `npm run build` checks.
3.  **Documentation Template:** `docs.md` [github/PULL_REQUEST_TEMPLATE/docs.md]()
    *   **Use for:** README updates, API documentation, tutorials, code comments, translations.
    *   **Includes:** Documentation type classification, content quality checks, bilingual requirements (EN/CN), link validity.
4.  **General Template:** `general.md` [github/PULL_REQUEST_TEMPLATE/general.md]()
    *   **Use for:** Mixed-type changes, cross-domain PRs, build/config changes, dependency updates, or when unsure.

#### Automatic Template Suggestion

A GitHub Action, `pr-template-suggester.yml` [.github/workflows/pr-template-suggester.yml](), automatically analyzes PRs and suggests the most suitable template based on changed file types.
*   If >50% are `.go` files, it suggests the **Backend template**.
*   If >50% are `.js/.ts/.tsx/.vue` files, it suggests the **Frontend template**.
*   If >70% are `.md` files, it suggests the **Documentation template**.
*   It also applies labels like `backend`, `frontend`, `documentation`, and `size: XS/S/M/L/XL` based on the changes.

**Sources:** [.github/PULL_REQUEST_TEMPLATE/README.md:1-177](), [.github/workflows/pr-template-suggester.yml:1-92]()

### CODEOWNERS

The `.github/CODEOWNERS` file defines individuals or teams responsible for specific parts of the codebase. When a Pull Request modifies files matching these patterns, the listed owners are automatically requested for review.

#### Structure of `CODEOWNERS`

The file follows a `pattern @username @org/team-name` syntax. More specific patterns override less specific ones.

```
# Global Owners
* @NoFxAiOS @hzb1115 @tangmengqiu @mykelio1001 @Icyoung @SkywalkerJi

# Backend / Go Code
*.go @SkywalkerJi @hzb1115 @Icyoung @tangmengqiu

# Frontend / Web
/web/ @0xEmberZz @hzb1115 @tangmengqiu
*.tsx @0xEmberZz @hzb1115 @tangmengqiu

# Documentation
*.md @hzb1115 @tangmengqiu

# GitHub Workflows & Actions
/.github/ @hzb1115
```

This ensures that changes to critical areas like Go code, frontend, or documentation are reviewed by the relevant experts. All PRs are also assigned to the global owners.

**Sources:** [.github/CODEOWNERS:1-135]()

### Bounty Program

NOFX encourages community contributions through a bounty program. The `docs/community/bounty-guide.md` provides detailed instructions on how to post and manage bounties.

#### How to Post a Bounty

Bounties can be posted by creating a GitHub Issue with a specific title format (e.g., `[BOUNTY] Integrate Hyperliquid Exchange Support 🚀`) and including details from predefined templates like `INTEGRATION_BOUNTY_HYPERLIQUID.md`. Relevant labels such as `enhancement`, `bounty`, and `help wanted` should be added.

#### Setting Bounty Amounts

Bounty amounts can be specified directly in the GitHub Issue description or managed through external bounty platforms like Gitcoin Bounties, Bountysource, or IssueHunt.

#### Promotion and Management

The guide also covers how to promote bounties on social media and developer communities, and best practices for managing issues, including timely responses, progress updates, and milestone setting.

**Sources:** [docs/community/bounty-guide.md:1-224]()

### Code of Conduct

The NOFX project adheres to a Code of Conduct to foster an open and welcoming environment. All contributors are expected to abide by its principles. While not explicitly provided in the given file contents, the PR templates (e.g., `backend.md` [github/PULL_REQUEST_TEMPLATE/backend.md:110]()) include a confirmation checkbox: `- [ ] I agree to the [Code of Conduct](../../CODE_OF_CONDUCT.md)`. This indicates the presence and importance of a `CODE_OF_CONDUCT.md` file in the repository root.

**Sources:** [.github/PULL_REQUEST_TEMPLATE/backend.md:110](), [.github/PULL_REQUEST_TEMPLATE/frontend.md:108](), [.github/PULL_REQUEST_TEMPLATE/general.md:88](), [.github/PULL_REQUEST_TEMPLATE/docs.md:86]()

### Security Policy

The project has a `SECURITY.md` file outlining its security policy, supported versions, and procedures for reporting vulnerabilities. It emphasizes private disclosure for vulnerabilities and details the expected response timeline. It also provides security best practices for API keys, private keys, system security, and database security.

**Sources:** [.github/SECURITY.md:1-188]()

---

## Contribution Workflow Diagram

This diagram illustrates the typical contribution workflow, integrating the tools and processes described above.

```mermaid
graph TD
    A[Developer Clones Repo] --> B{Make Changes};
    B --> C[Stage Files: git add .];
    C --> D[Pre-commit Hook Triggered];
    D -- "Run web tests" --> D1[web/npm test];
    D -- "Run lint-staged" --> D2[npx lint-staged];
    D1 -- "Tests Pass" --> E{Lint-staged Checks};
    D2 -- "Lint/Format Pass" --> E;
    E -- "All Checks Pass" --> F[Commit Changes: git commit -m "feat(scope): message"];
    F --> G[Push to Branch: git push];
    G --> H[Create Pull Request (PR)];
    H -- "GitHub Action: pr-template-suggester.yml" --> I[Auto-suggest Template & Labels];
    H --> J[Fill PR Template (e.g., backend.md)];
    J --> K[CODEOWNERS Auto-assign Reviewers];
    K --> L{Review & Feedback};
    L -- "Approved" --> M[Merge PR];
    L -- "Changes Requested" --> B;
    M --> N[Code Integrated];

    subgraph "Pre-commit Details"
        D1 -- "web/package.json" --> D1a[ESLint];
        D1 -- "web/.prettierrc.json" --> D1b[Prettier];
        D2 -- "web/eslint.config.js" --> D1a;
    end

    subgraph "PR Template Details"
        J -- ".github/PULL_REQUEST_TEMPLATE/backend.md" --> J1[Backend Template];
        J -- ".github/PULL_REQUEST_TEMPLATE/frontend.md" --> J2[Frontend Template];
        J -- ".github/PULL_REQUEST_TEMPLATE/docs.md" --> J3[Docs Template];
        J -- ".github/PULL_REQUEST_TEMPLATE/general.md" --> J4[General Template];
    end

    subgraph "Reviewer Assignment"
        K -- ".github/CODEOWNERS" --> K1[Global Owners];
        K -- ".github/CODEOWNERS" --> K2[Component-Specific Owners];
    end
```

**Sources:** [.husky/pre-commit](), [web/.husky/pre-commit](), [web/package.json:10-13](), [web/eslint.config.js:1-89](), [web/.prettierrc.json:1-13](), [.github/PULL_REQUEST_TEMPLATE/README.md:1-177](), [.github/workflows/pr-template-suggester.yml:1-92](), [.github/CODEOWNERS:1-135]()

---

# Page: Backend Testing

# Backend Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-go-test-coverage.yml](.github/workflows/pr-go-test-coverage.yml)
- [.github/workflows/scripts/calculate_coverage.py](.github/workflows/scripts/calculate_coverage.py)
- [.github/workflows/scripts/comment_pr.py](.github/workflows/scripts/comment_pr.py)
- [.github/workflows/scripts/requirements.txt](.github/workflows/scripts/requirements.txt)
- [api/crypto_handler.go](api/crypto_handler.go)
- [api/ratelimit.go](api/ratelimit.go)
- [api/ratelimit_test.go](api/ratelimit_test.go)
- [api/server_test.go](api/server_test.go)
- [api/utils.go](api/utils.go)
- [api/utils_test.go](api/utils_test.go)
- [crypto/crypto.go](crypto/crypto.go)
- [docs/pnl.md](docs/pnl.md)
- [manager/trader_manager_test.go](manager/trader_manager_test.go)
- [market/timeframe_test.go](market/timeframe_test.go)
- [trader/aster/trader_orders.go](trader/aster/trader_orders.go)
- [trader/position_rebuild.go](trader/position_rebuild.go)
- [trader/position_rebuild_test.go](trader/position_rebuild_test.go)
- [web/src/lib/crypto.ts](web/src/lib/crypto.ts)

</details>





**Purpose and Scope**: This page documents the backend testing infrastructure for NOFX, including the Go testing framework, writing backend tests, test coverage reporting, and GitHub Actions CI integration.

---

## Testing Framework and Tools

NOFX's backend testing infrastructure is built on Go's native testing framework, utilizing standard library features for unit and integration testing. The project also provides a `Makefile` to unify testing commands across backend and frontend environments.

### Core Testing Stack

| Component | Purpose | Package / Tool |
|-----------|---------|---------|
| **Go Testing** | Built-in test runner and framework | `testing` (stdlib) |
| **JSON Support** | Parsing request/response bodies in API tests | `encoding/json` (stdlib) |
| **Coverage Tool** | Analyzing code execution paths | `go tool cover` |
| **Task Runner** | Unified interface for local testing | `Makefile` |
| **CI Automation** | Automated test execution and reporting | GitHub Actions |

### Code to Entity Mapping: Test Infrastructure

```mermaid
graph TB
    subgraph "Natural Language Space"
        Runner["Test Runner"]
        Coverage["Coverage Analyzer"]
        CI["CI Pipeline"]
        Reporter["PR Reporter"]
    end

    subgraph "Code Entity Space"
        Makefile["Makefile: test-backend"]
        GoTool["go tool cover"]
        Workflow["pr-go-test-coverage.yml"]
        CalcPy["calculate_coverage.py"]
        CommentPy["comment_pr.py"]
    end

    Runner -- "invokes" --> Makefile
    Coverage -- "uses" --> GoTool
    CI -- "executes" --> Workflow
    Reporter -- "implements" --> CalcPy
    Reporter -- "implements" --> CommentPy

    Workflow -- "calls" --> CalcPy
    Workflow -- "calls" --> CommentPy
```

Sources: [Makefile:36-39](), [.github/workflows/pr-go-test-coverage.yml:55-69](), [.github/workflows/scripts/calculate_coverage.py:1-7]()

---

## Writing Backend Tests

### API Request/Response Testing
Tests for the API layer verify that JSON structures correctly map to backend models. This is crucial for maintaining compatibility between the frontend and backend.

**Key Functionality Tested**:
- **Field Existence**: Ensuring optional fields like `system_prompt_template` are correctly handled during updates [api/server_test.go:37-97]().
- **Response Mapping**: Verifying that backend store entities (e.g., `store.Trader`) are correctly serialized into API response maps [api/server_test.go:126-195]().
- **Completeness**: Checking that `UpdateTraderRequest` structs include all necessary fields for the trading engine [api/server_test.go:103-122]().
- **Security Regression**: Explicitly testing that sensitive routes, such as a public decryption oracle, are not registered [api/server_test.go:17-35]().

Sources: [api/server_test.go:17-35](), [api/server_test.go:37-97](), [api/server_test.go:103-122](), [api/server_test.go:126-195]()

### Utility and Security Testing
Critical utility functions, especially those handling sensitive data, are covered by unit tests in `api/utils_test.go`.

**Key Functions**:
- `MaskSensitiveString`: Validates that API keys and private keys are truncated and masked to prevent accidental log exposure [api/utils.go:7-16](), [api/utils_test.go:9-49]().
- `SanitizeModelConfigForLog`: Ensures model configurations are safe for logging by masking the `APIKey` field [api/utils.go:19-32](), [api/utils_test.go:51-85]().
- `SanitizeExchangeConfigForLog`: Iterates through exchange configurations to mask sensitive fields like `SecretKey` and `AsterPrivateKey` while keeping public addresses visible [api/utils.go:34-84](), [api/utils_test.go:87-181](). A dedicated test ensures no plaintext secrets survive into log lines [api/utils_test.go:183-216]().
- `MaskEmail`: Verifies email masking logic for user privacy [api/utils.go:87-101](), [api/utils_test.go:218-254]().

Sources: [api/utils.go:7-16](), [api/utils.go:19-32](), [api/utils.go:34-84](), [api/utils.go:87-101](), [api/utils_test.go:9-49](), [api/utils_test.go:51-85](), [api/utils_test.go:87-181](), [api/utils_test.go:183-216](), [api/utils_test.go:218-254]()

### Trader Logic Testing
The `trader` package contains core trading logic, including position management and PnL calculation. Tests in `trader/position_rebuild_test.go` ensure the correctness of the `RebuildPositionsFromTrades` algorithm.

**Key Functionality Tested**:
- **Empty Input**: Handles cases with no trade records gracefully [trader/position_rebuild_test.go:18-25]().
- **Simple Open/Close**: Verifies correct PnL, entry/exit prices, and fees for a single long position [trader/position_rebuild_test.go:27-90]().
- **Partial Close**: Ensures FIFO matching and proportional fee attribution across multiple closing trades for a single opening position [trader/position_rebuild_test.go:92-167]().
- **Multiple Opens, Weighted Entry**: Confirms correct weighted average entry price calculation when a position is built from multiple opening trades [trader/position_rebuild_test.go:169-222]().
- **Hedge Mode**: Validates that `PositionSide` is correctly used to determine position direction in hedge mode [trader/position_rebuild_test.go:224-242]().

Sources: [trader/position_rebuild.go:33-89](), [trader/position_rebuild_test.go:18-25](), [trader/position_rebuild_test.go:27-90](), [trader/position_rebuild_test.go:92-167](), [trader/position_rebuild_test.go:169-222](), [trader/position_rebuild_test.go:224-242]()

### Trader Manager Testing
The `manager` package, specifically `trader_manager_test.go`, focuses on the lifecycle and state management of `AutoTrader` instances.

**Key Functionality Tested**:
- **Initialization**: Ensures `TraderManager` and its internal maps (`traders`, `loadErrors`, `competitionCache`) are correctly initialized [manager/trader_manager_test.go:32-57]().
- **Trader Retrieval**: Tests `GetTrader` for both existing and non-existent traders, verifying error handling and instance identity [manager/trader_manager_test.go:60-88]().
- **Load Error Handling**: Confirms that `GetLoadError` returns stored errors for failed trader loads [manager/trader_manager_test.go:90-108]().
- **Collection Safety**: Verifies that `GetAllTraders` returns a copy, preventing external modifications from affecting internal state [manager/trader_manager_test.go:110-140]().
- **Trader Removal**: Tests `RemoveTrader` functionality and ensures it's a no-op for missing IDs [manager/trader_manager_test.go:174-198]().
- **Bulk Operations**: Checks `StartAll` and `StopAll` for graceful handling of empty or idle trader lists [manager/trader_manager_test.go:201-213]().

Sources: [manager/trader_manager_test.go:32-57](), [manager/trader_manager_test.go:60-88](), [manager/trader_manager_test.go:90-108](), [manager/trader_manager_test.go:110-140](), [manager/trader_manager_test.go:174-198](), [manager/trader_manager_test.go:201-213]()

### Market Data Timeframe Testing
The `market` package includes utilities for handling market data timeframes. `market/timeframe_test.go` ensures these utilities function correctly.

**Key Functionality Tested**:
- **Normalization**: `NormalizeTimeframe` is tested for various inputs, including valid, invalid, and whitespace-padded strings, ensuring consistent output and error handling [market/timeframe_test.go:9-48]().
- **Duration Conversion**: `TFDuration` converts normalized timeframes into `time.Duration` values, with tests covering all supported timeframes and error cases for unsupported inputs [market/timeframe_test.go:51-90]().
- **Supported Timeframes**: `SupportedTimeframes` is checked to ensure it returns a sorted, non-empty list of valid timeframes that round-trip correctly through normalization and duration conversion [market/timeframe_test.go:93-123]().

Sources: [market/timeframe_test.go:9-48](), [market/timeframe_test.go:51-90](), [market/timeframe_test.go:93-123]()

### Crypto Service Testing
The `crypto` package handles encryption and decryption operations. While `web/src/lib/crypto.ts` contains client-side encryption logic, the server-side `crypto/crypto.go` is responsible for decryption and key management.

**Key Functionality Tested**:
- **No Public Decrypt Route**: A critical security test in `api/server_test.go` explicitly asserts that no public `/api/crypto/decrypt` route is registered, preventing the server from becoming a decryption oracle [api/server_test.go:17-35](). This aligns with the design principle that client-side encryption is one-directional [web/src/lib/crypto.ts:182-187]().
- **Key Loading**: `NewCryptoService` and its helpers (`loadRSAPrivateKeyFromEnv`, `loadDataKeyFromEnv`) are responsible for securely loading RSA private keys and AES data encryption keys from environment variables [crypto/crypto.go:50-72]().
- **PEM Parsing**: `ParseRSAPrivateKeyFromPEM` handles different PEM formats for RSA private keys [crypto/crypto.go:108-131]().
- **Key Normalization**: `decodePossibleKey` and `normalizeAESKey` ensure that the AES data encryption key is correctly decoded and normalized to a valid length (16, 24, or 32 bytes) [crypto/crypto.go:133-165]().
- **Encryption/Decryption for Storage**: `EncryptForStorage` and `DecryptFromStorage` use AES-GCM with a nonce and optional AAD to encrypt and decrypt sensitive data for persistent storage [crypto/crypto.go:185-217](), [crypto/crypto.go:219-252]().

Sources: [api/server_test.go:17-35](), [crypto/crypto.go:50-72](), [crypto/crypto.go:108-131](), [crypto/crypto.go:133-165](), [crypto/crypto.go:185-217](), [crypto/crypto.go:219-252](), [web/src/lib/crypto.ts:182-187]()

---

## Test Coverage and CI Integration

NOFX employs a sophisticated CI pipeline that not only runs tests but also provides detailed feedback directly in Pull Requests.

### CI Workflow: Go Test Coverage
The workflow `pr-go-test-coverage.yml` automates the testing lifecycle on every PR to `main` or `dev` [.github/workflows/pr-go-test-coverage.yml:3-12]().

**Workflow Steps**:
1. **Environment Setup**: Configures Go 1.25 and Python 3.11 [.github/workflows/pr-go-test-coverage.yml:29-37]().
2. **Test Execution**: Runs `go test` with the `-race` detector and generates a `-coverprofile=coverage.out` [.github/workflows/pr-go-test-coverage.yml:62-63]().
3. **Coverage Calculation**: The Python script `calculate_coverage.py` parses the output of `go tool cover -func` to extract total and per-package percentages [.github/workflows/scripts/calculate_coverage.py:33-87]().
4. **PR Commenting**: The `comment_pr.py` script posts a formatted markdown report to the GitHub PR [.github/workflows/scripts/comment_pr.py:46-68]().

### Coverage Metrics and Status
Coverage is categorized into four tiers to guide developers on code quality [.github/workflows/scripts/calculate_coverage.py:100-107]():

| Status | Threshold | Emoji | Badge Color |
| :--- | :--- | :--- | :--- |
| **Excellent** | >= 80% | 🟢 | brightgreen |
| **Good** | >= 60% | 🟡 | yellow |
| **Fair** | >= 40% | 🟠 | orange |
| **Needs Improvement** | < 40% | 🔴 | red |

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Go as "Go Test Runner"
    participant Calc as "calculate_coverage.py"
    participant Comm as "comment_pr.py"
    participant GitHub as "GitHub PR"

    GHA->>Go: go test -v -race -coverprofile=coverage.out
    Go-->>GHA: coverage.out
    GHA->>Calc: python calculate_coverage.py coverage.out
    Note over Calc: Parses go tool cover -func output
    Calc-->>GHA: coverage_report.md + Outputs
    GHA->>Comm: python comment_pr.py (metrics)
    Comm->>GitHub: Post/Update Coverage Comment
```

Sources: [.github/workflows/pr-go-test-coverage.yml:65-84](), [.github/workflows/scripts/calculate_coverage.py:15-87](), [.github/workflows/scripts/comment_pr.py:71-136]()

---

## Running Tests Locally

### Makefile Commands
The project uses a `Makefile` to simplify testing operations for developers.

```bash
# Run all backend tests
make test-backend

# Run all tests (backend + frontend)
make test

# Generate backend coverage report and open HTML
make test-coverage

# Clean test cache and coverage files
make clean
```

Sources: [Makefile:27-51](), [Makefile:98-104]()

### Manual Go Commands
Developers can also use standard Go tools directly for more granular control.

```bash
# Run all tests in the project
go test ./...

# Run tests with race detection (recommended for trading logic)
go test -race ./...

# Run specific API tests
go test -v ./api -run TestUpdateTraderRequest
```

Sources: [.github/workflows/pr-go-test-coverage.yml:56-63](), [api/server_test.go:11-190]()

---

## Testing Best Practices

1.  **Table-Driven Tests**: Use anonymous structs to define multiple test cases for a single function, as seen in `TestMaskSensitiveString` [api/utils_test.go:8-38]().
2.  **Sensitive Data Masking**: Always use `MaskSensitiveString` or the `Sanitize` helpers when logging configuration objects to prevent leaking credentials in test logs or production [api/utils.go:7-49]().
3.  **JSON Validation**: When testing API endpoints, unmarshal the response into the expected struct to ensure type safety and field presence [api/server_test.go:76-80]().
4.  **CI Secrets**: Ensure that the `DATA_ENCRYPTION_KEY` is provided in the test environment if testing components that utilize the encryption layer [.github/workflows/pr-go-test-coverage.yml:60-61]().
5.  **Race Detection**: Always run tests with the `-race` flag during development to catch concurrency issues in the `AutoTrader` loops [.github/workflows/pr-go-test-coverage.yml:63]().

Sources: [api/utils_test.go:7-48](), [api/server_test.go:76-95](), [.github/workflows/pr-go-test-coverage.yml:60-63]()

---

# Page: Frontend Testing

# Frontend Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader.go](api/handler_trader.go)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/components/auth/BeginnerOnlyExperience.test.tsx](web/src/components/auth/BeginnerOnlyExperience.test.tsx)
- [web/src/components/common/Header.tsx](web/src/components/common/Header.tsx)
- [web/src/components/common/HeaderBar.tsx](web/src/components/common/HeaderBar.tsx)
- [web/src/components/modals/SetupPage.tsx](web/src/components/modals/SetupPage.tsx)
- [web/src/contexts/LanguageContext.test.tsx](web/src/contexts/LanguageContext.test.tsx)
- [web/src/contexts/LanguageContext.tsx](web/src/contexts/LanguageContext.tsx)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)
- [web/src/test/setup.ts](web/src/test/setup.ts)
- [web/vitest.config.ts](web/vitest.config.ts)

</details>



## Purpose and Scope

This document covers the frontend testing infrastructure and practices for NOFX's React application. It explains the testing framework configuration, test patterns used across components, and CI/CD integration. For backend testing practices, see [Backend Testing](10.2). For development environment setup, see [Development Environment Setup](10.1).

---

## Testing Stack Overview

NOFX's frontend uses **Vitest** as its test runner with **React Testing Library** for component testing. The testing infrastructure is configured to provide fast, isolated unit tests with DOM simulation via `jsdom`.

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `vitest` | ^4.1.0 | Test runner and assertion library |
| `@testing-library/react` | ^16.3.0 | React component testing utilities |
| `@testing-library/jest-dom` | ^6.9.1 | Custom DOM element matchers |
| `jsdom` | ^25.0.1 | DOM implementation for Node.js |

**Sources:** [web/package.json:38-63](), [web/package-lock.json:32-57]()

---

## Test Configuration Architecture

The frontend testing environment is orchestrated through Vitest, leveraging a global setup file to ensure a consistent browser-like environment for every test suite.

```mermaid
graph TB
    subgraph "Test Configuration"
        VitestConfig["web/vitest.config.ts<br/>defineConfig()"]
        SetupFile["web/src/test/setup.ts<br/>Global Test Setup"]
        PackageJSON["web/package.json<br/>test script"]
    end

    subgraph "Test Environment"
        JSdom["jsdom<br/>DOM Simulation"]
        ReactPlugin["@vitejs/plugin-react<br/>JSX Transform"]
        Globals["globals: true<br/>API Availability"]
    end

    subgraph "Test Utilities"
        JestDOM["@testing-library/jest-dom<br/>Custom Matchers"]
        LocalStorageMock["localStorage Mock"]
    end

    subgraph "Test Files"
        LaunchAutopilotTest["web/src/lib/launch/launchAutopilot.test.ts"]
        BeginnerExperienceTest["web/src/components/auth/BeginnerOnlyExperience.test.tsx"]
        LanguageContextTest["web/src/contexts/LanguageContext.test.tsx"]
    end

    VitestConfig --> JSdom
    VitestConfig --> ReactPlugin
    VitestConfig --> Globals
    VitestConfig --> SetupFile

    SetupFile --> JestDOM
    SetupFile --> LocalStorageMock

    PackageJSON --> VitestConfig

    LaunchAutopilotTest --> SetupFile
    BeginnerExperienceTest --> SetupFile
    LanguageContextTest --> SetupFile
```
**Title: Frontend Test Configuration Flow**

### Vitest Configuration

The [web/vitest.config.ts:1-12]() file defines the test environment:

```typescript
export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,           // Makes expect, describe, it available globally
    environment: 'jsdom',    // DOM simulation for React components
    setupFiles: './src/test/setup.ts',  // Global test setup
    css: true,              // Enable CSS imports in tests
  },
})
```

**Key Configuration Options:**
- `globals: true`: Exposes Vitest APIs globally without imports.
- `environment: 'jsdom'`: Provides browser-like DOM for React components.
- `setupFiles`: Runs before each test file to initialize mocks [web/vitest.config.ts:9]().

**Sources:** [web/vitest.config.ts:1-12]()

---

## Test Setup and Mocks

The [web/src/test/setup.ts:1-32]() file provides global test initialization, specifically mocking browser APIs that are unavailable in a Node environment.

### LocalStorage Mocking
A manual mock is implemented to simulate persistence across component interactions within a single test [web/src/test/setup.ts:5-19](). It is defined on the `window` object before all tests [web/src/test/setup.ts:22-27]() and cleared after each test to ensure isolation [web/src/test/setup.ts:30-32]().

**Sources:** [web/src/test/setup.ts:1-32]()

---

## Testing Patterns and Implementation

### Autopilot Launch Logic Testing

A primary testing pattern in NOFX involves validating the complex "Autopilot" launch sequence. This sequence coordinates model resolution, exchange validation, preflight checks, and trader lifecycle management.

```mermaid
graph TD
    subgraph "Natural Language Requirements"
        Req1["If preflight fails, do not create strategy"]
        Req2["If trader exists, update instead of create"]
        Req3["If start fails with 'already running', treat as success"]
        Req4["Route missing exchange setup to Hyperliquid anchor"]
    end

    subgraph "Code Entity Space (web/src/lib/launch/launchAutopilot.test.ts)"
        MockAPI_createTrader["mocks.api.createTrader"]
        MockAPI_updateTrader["mocks.api.updateTrader"]
        MockAPI_startTrader["mocks.api.startTrader"]
        MockPreflight["mocks.runLaunchPreflight"]
        MockResolveExchange["mocks.resolveLaunchExchange"]
        LaunchAutopilotFn["launchAutopilot()"]
        ApiErrAlreadyRunning["ApiError('trader.start.already_running')"]
        ApiErrPreflightFailed["ApiError('trader.start.preflight_failed')"]
    end

    Req1 --> MockPreflight
    MockPreflight --> LaunchAutopilotFn
    LaunchAutopilotFn --> MockAPI_createTrader
    LaunchAutopilotFn --> MockAPI_updateTrader
    Req2 --> MockAPI_updateTrader
    LaunchAutopilotFn --> MockAPI_startTrader
    Req3 --> ApiErrAlreadyRunning
    ApiErrAlreadyRunning --> MockAPI_startTrader
    LaunchAutopilotFn --> ApiErrPreflightFailed
    ApiErrPreflightFailed --> MockAPI_startTrader
    Req4 --> MockResolveExchange
    MockResolveExchange --> LaunchAutopilotFn
```
**Title: Autopilot Launch Test Flow**

The [web/src/lib/launch/launchAutopilot.test.ts:1-199]() suite demonstrates these patterns:

- **Preflight Gating**: Ensuring `ensureStrategy` is never called if preflight checks fail [web/src/lib/launch/launchAutopilot.test.ts:70-84]().
- **Idempotency**: Verifying that the system updates an existing trader rather than creating a duplicate when the `AUTOPILOT_TRADER_NAME` matches [web/src/lib/launch/launchAutopilot.test.ts:110-130]().
- **Error Resilience**: Handling `ApiError` with specific `errorKey` values, such as treating a racing `trader.start.already_running` as a successful outcome [web/src/lib/launch/launchAutopilot.test.ts:132-157]().
- **Setup Routing**: Directing users to the correct setup page (e.g., Hyperliquid configuration) if `resolveLaunchExchange` fails [web/src/lib/launch/launchAutopilot.test.ts:183-199]().

### Beginner-Only Experience Testing

The `BeginnerOnlyExperience.test.tsx` file [web/src/components/auth/BeginnerOnlyExperience.test.tsx:1-111]() verifies that the initial user setup and subsequent UI interactions adhere to the "beginner-only" mode:

- **No Advanced Mode Option**: During first-time setup via `SetupPage`, the UI does not present options for "Advanced Mode" [web/src/components/auth/BeginnerOnlyExperience.test.tsx:30-41]().
- **Guided Flow Registration**: The first user registration always defaults to the 'beginner' flow [web/src/components/auth/BeginnerOnlyExperience.test.tsx:43-66]().
- **No Mode Switch After Login**: After a user logs in, there is no option to switch between "Beginner" and "Advanced" modes in the `HeaderBar` [web/src/components/auth/BeginnerOnlyExperience.test.tsx:68-83]().
- **Desktop Header Layout**: Ensures desktop navigation labels remain on a single line and the full navigation is visible [web/src/components/auth/BeginnerOnlyExperience.test.tsx:85-110]().

### Language Context Testing

The `LanguageContext.test.tsx` file [web/src/contexts/LanguageContext.test.tsx:1-38]() ensures that the application enforces an English-only language policy:

- **Normalization to English**: Stale `localStorage` entries for other languages (e.g., 'zh') are ignored, and the `language` state is normalized to 'en' [web/src/contexts/LanguageContext.test.tsx:14-25]().
- **No Language Switcher**: The `Header` component does not render any language switching UI elements [web/src/contexts/LanguageContext.test.tsx:27-37](). This aligns with the `LanguageProvider` explicitly setting `localStorage.setItem('language', 'en')` and returning 'en' [web/src/contexts/LanguageContext.tsx:17-20]().

**Sources:** [web/src/lib/launch/launchAutopilot.test.ts:1-199](), [web/src/lib/launch/launch.test.ts:1-146](), [web/src/lib/launch/preflight.ts:65-79](), [web/src/components/auth/BeginnerOnlyExperience.test.tsx:1-111](), [web/src/contexts/LanguageContext.test.tsx:1-38](), [web/src/contexts/LanguageContext.tsx:17-20]()

---

## API and Client Testing

### HTTP Client Interceptors
The `HttpClient` class is tested to ensure it correctly handles system-wide errors:
- **401 Unauthorized**: Automatically clears `auth_token` and redirects to `/login` [web/src/lib/httpClient.ts:146-175]().
- **403 Forbidden**: Triggers a "Permission Denied" toast [web/src/lib/httpClient.ts:178-186]().
- **Business Errors**: 4xx errors (excluding 401/403/404) are passed back to the caller as rejected promises for specific handling [web/src/lib/httpClient.ts:213-215]().

### API Lifecycle Timeouts
Specific tests ensure that long-running operations like trader creation or starting (which involves exchange probing) use the `TRADER_LIFECYCLE_TIMEOUT_MS` (120 seconds) rather than the default 30-second timeout [web/src/lib/api/traders.ts:9-13]().

**Sources:** [web/src/lib/httpClient.ts:54-216](), [web/src/lib/api/traders.ts:9-56]()

---

## Running Tests

### Local Execution
Tests can be executed via `npm` scripts or the project `Makefile`.

| Command | Action | Source |
|---------|--------|--------|
| `npm run test` | Executes `vitest run` | [web/package.json:14]() |
| `make test-frontend` | Changes to web directory and runs npm test | [Makefile:41-43]() |
| `make test` | Runs both backend and frontend tests | [Makefile:27-33]() |

### CI/CD Integration
The GitHub Actions workflow automates frontend testing on every push or pull request to `main` or `dev` branches.

**Sources:** [.github/workflows/test.yml:34-55](), [Makefile:41-43](), [web/package.json:14]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PR_TITLE_GUIDE.md](.github/PR_TITLE_GUIDE.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/pr-checks-comment.yml](.github/workflows/pr-checks-comment.yml)
- [.github/workflows/pr-checks-run.yml](.github/workflows/pr-checks-run.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/pr-docker-check.yml](.github/workflows/pr-docker-check.yml)
- [.github/workflows/pr-docker-compose-healthcheck.yml](.github/workflows/pr-docker-compose-healthcheck.yml)
- [.github/workflows/pr-go-test-coverage.yml](.github/workflows/pr-go-test-coverage.yml)
- [.github/workflows/scripts/calculate_coverage.py](.github/workflows/scripts/calculate_coverage.py)
- [.github/workflows/scripts/comment_pr.py](.github/workflows/scripts/comment_pr.py)
- [.github/workflows/scripts/requirements.txt](.github/workflows/scripts/requirements.txt)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [docker-compose.stable.yml](docker-compose.stable.yml)
- [install-stable.sh](install-stable.sh)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for NOFX. It covers the GitHub Actions workflows for automated testing, the multi-architecture Docker build processes, PR validation rules, and deployment automation. The system prioritizes consistency across environments by using standardized Docker images and automated quality gates.

---

## CI/CD Architecture Overview

NOFX utilizes a sophisticated GitHub Actions suite to manage the lifecycle of the code from Pull Request to Docker image distribution.

### Pipeline Flow

```mermaid
graph TB
    subgraph "Contribution Phase"
        PR["Pull Request"]
        PRChecks["PR Checks Workflow<br/>.github/workflows/pr-checks.yml"]
        PRRun["PR Checks - Run<br/>.github/workflows/pr-checks-run.yml"]
        PRComment["PR Checks - Comment<br/>.github/workflows/pr-checks-comment.yml"]
    end
    
    subgraph "Validation & Quality"
        Semantic["Semantic PR Title"]
        Size["PR Size Labeling"]
        BackendQC["Go Fmt/Vet/Test"]
        FrontendQC["Vite Build/TypeCheck"]
        GoCoverage["Go Test Coverage"]
    end
    
    subgraph "Distribution Phase"
        Merge["Merge to main/dev"]
        DockerWorkflow["Docker Build Workflow<br/>.github/workflows/docker-build.yml"]
        MultiArch["Build amd64/arm64"]
        Manifest["Create Multi-arch Manifest"]
    end
    
    subgraph "Registries"
        GHCR["ghcr.io (GitHub)"]
        DH["Docker Hub"]
    end

    PR --> PRChecks
    PR --> PRRun
    PRRun --> PRComment
    PR --> GoCoverage
    
    PRChecks --> Semantic
    PRChecks --> Size
    PRRun --> BackendQC
    PRRun --> FrontendQC
    
    Merge --> DockerWorkflow
    DockerWorkflow --> MultiArch
    MultiArch --> Manifest
    Manifest --> GHCR
    Manifest --> DH
```

**Sources:** [.github/workflows/pr-checks.yml:1-10](), [.github/workflows/docker-build.yml:1-15](), [.github/workflows/pr-checks-run.yml:1-14](), [.github/workflows/pr-go-test-coverage.yml:1-13]()

---

## Pull Request Validation

NOFX enforces code quality and organizational standards through a three-tier PR check system.

### 1. PR Format and Sizing
The `PR Checks` workflow validates that contributions follow the **Conventional Commits** format and monitors PR size to ensure maintainability.

*   **Semantic Titles:** Validates types such as `feat`, `fix`, `docs`, `refactor`, etc. [.github/workflows/pr-checks.yml:32-43]()
*   **Size Labeling:** Automatically labels PRs based on lines changed:
    *   **Small:** < 300 lines [.github/workflows/pr-checks.yml:131-133]()
    *   **Medium:** < 1000 lines [.github/workflows/pr-checks.yml:134-136]()
    *   **Large:** > 1000 lines (triggers a warning comment) [.github/workflows/pr-checks.yml:137-140]()
*   **Labeler:** The `PR Labeler` workflow further categorizes PRs by scope (e.g., `backend`, `frontend`, `fullstack`) and granular size (`XS` to `XL`) based on file extensions and change volume.

### 2. Advisory Checks (Fork-Safe)
The `PR Checks - Run` workflow performs deep code analysis. Because it runs with read-only permissions, it is safe for PRs originating from forks [.github/workflows/pr-checks-run.yml:3-5]().

| Check | Tool | Description |
|-------|------|-------------|
| **Go Formatting** | `gofmt` | Checks for standard Go code style [.github/workflows/pr-checks-run.yml:40-51]() |
| **Go Vet** | `go vet` | Analyzes code for suspicious constructs [.github/workflows/pr-checks-run.yml:53-62]() |
| **Go Tests** | `go test` | Executes backend unit tests [.github/workflows/pr-checks-run.yml:64-73]() |
| **Frontend Build** | `npm run build` | Validates TypeScript types and Vite bundling [.github/workflows/pr-checks-run.yml:127-139]() |

### 3. Automated Feedback
The `PR Checks - Comment` workflow acts as a "reporter." It downloads artifacts from the run job and posts a comprehensive summary as a PR comment, providing developers with immediate feedback without blocking the merge [.github/workflows/pr-checks-comment.yml:7-13]().

**Sources:** [.github/workflows/pr-checks.yml:19-167](), [.github/workflows/pr-checks-run.yml:21-160](), [.github/workflows/pr-checks-comment.yml:154-180]()

---

## Docker Build and Distribution

The `Build and Push Docker Images` workflow automates the creation of production-ready containers for both `backend` and `frontend` components across multiple CPU architectures.

### Multi-Architecture Strategy
NOFX supports both `amd64` (standard servers) and `arm64` (Apple Silicon, Raspberry Pi, Graviton) [.github/workflows/docker-build.yml:44-68]().

```mermaid
graph LR
    subgraph "Build Matrix"
        B_AMD["Backend (amd64)"]
        B_ARM["Backend (arm64)"]
        F_AMD["Frontend (amd64)"]
        F_ARM["Frontend (arm64)"]
    end
    
    subgraph "Manifest Creation"
        B_Manifest["nofx-backend:latest"]
        F_Manifest["nofx-frontend:latest"]
    end

    B_AMD --> B_Manifest
    B_ARM --> B_Manifest
    F_AMD --> F_Manifest
    F_ARM --> F_Manifest
```

### Manifest and Tagging Logic
The pipeline uses `docker buildx imagetools` to create multi-arch manifests, allowing users to pull a single tag (e.g., `latest`) and receive the correct architecture for their machine [.github/workflows/docker-build.yml:165-167]().

| Branch | Tag Applied | Registry |
|--------|-------------|----------|
| `main` | `latest` | GHCR & Docker Hub [.github/workflows/docker-build.yml:170-175]() |
| `release/stable` | `stable` | GHCR & Docker Hub [.github/workflows/docker-build.yml:178-183]() |
| Tags (`v*`) | `vX.Y.Z` | GHCR & Docker Hub [.github/workflows/docker-build.yml:9-10]() |

### Healthcheck Validation
The `PR Docker Compose Healthcheck` workflow ensures that the `docker-compose.yml` healthcheck configuration remains compatible with Alpine Linux by verifying the presence of `wget` and testing container health status during the PR phase [.github/workflows/pr-docker-compose-healthcheck.yml:100-117]().

**Sources:** [.github/workflows/docker-build.yml:34-194](), [.github/workflows/pr-docker-compose-healthcheck.yml:1-152]()

---

## Test Workflows and Coverage Scripts

Beyond the advisory checks, dedicated workflows handle comprehensive testing and coverage reporting.

### `test.yml` Workflow
The `test.yml` workflow runs on `push` and `pull_request` events for `main` and `dev` branches, executing both backend and frontend tests.
*   **Backend Tests**: Uses `go test -v ./...` to run all Go tests. [.github/workflows/test.yml:31-33]()
*   **Frontend Tests**: Navigates to the `web` directory and runs `npm run test`. [.github/workflows/test.yml:54-56]()
*   **Coverage Generation**: Generates a `coverage.out` file for Go code using `go test -coverprofile=coverage.out ./...`. [.github/workflows/test.yml:34-36]()

### `pr-go-test-coverage.yml` Workflow
This workflow specifically focuses on Go test coverage and provides detailed feedback on Pull Requests.
*   **Go Version**: Uses Go `1.25` for testing. [.github/workflows/pr-go-test-coverage.yml:30-32]()
*   **Python Setup**: Sets up Python `3.11` to run custom coverage scripts. [.github/workflows/pr-go-test-coverage.yml:34-38]()
*   **Coverage Calculation**: Runs `go test -v -race -coverprofile=coverage.out -covermode=atomic ./...` to generate a coverage profile. [.github/workflows/pr-go-test-coverage.yml:60-63]()
*   **Coverage Scripts**:
    *   `calculate_coverage.py`: A Python script that processes `coverage.out` to calculate overall coverage and generate a markdown report (`coverage_report.md`). [.github/workflows/pr-go-test-coverage.yml:66-69]()
    *   `comment_pr.py`: Another Python script that uses the calculated coverage data to post a comment on the Pull Request, including an emoji, status, and badge color. [.github/workflows/pr-go-test-coverage.yml:75-84]()

### Local Testing with `Makefile`
Developers can run tests and generate coverage reports locally using `Makefile` targets:
*   `make test`: Runs both backend and frontend tests. [.Makefile:27-33]()
*   `make test-backend`: Runs only backend tests. [.Makefile:36-39]()
*   `make test-frontend`: Runs only frontend tests. [.Makefile:40-43]()
*   `make test-coverage`: Generates `coverage.out` and an HTML report `coverage.html`. [.Makefile:46-51]()

**Sources:** [.github/workflows/test.yml:1-36](), [.github/workflows/pr-go-test-coverage.yml:1-84](), [.github/workflows/scripts/calculate_coverage.py](), [.github/workflows/scripts/comment_pr.py](), [.Makefile:27-51]()

---

## Deployment Automation

### One-Click Setup and Scripts
The project provides automated scripts to streamline deployment on Linux/macOS.

*   **`install-stable.sh`**: A specialized script for users to deploy the stable release of NOFX. This script checks for Docker, sets up the installation directory, downloads `docker-compose.stable.yml`, generates necessary environment variables (`JWT_SECRET`, `DATA_ENCRYPTION_KEY`, `RSA_PRIVATE_KEY`), and starts the services. [.install-stable.sh:1-107]()
*   **`docker-compose.stable.yml`**: A pre-configured compose file optimized for stable production environments, pulling `ghcr.io/nofxaios/nofx/nofx-backend:stable` and `ghcr.io/nofxaios/nofx/nofx-frontend:stable` images. It includes healthchecks for both services. [.docker-compose.stable.yml:1-49]()

### Deployment Quality Gates
Before any deployment-related changes are merged, the `PR Docker Check` workflow validates the `Dockerfile.backend`, `Dockerfile.frontend`, and `docker-compose.yml` files for syntax errors and configuration validity. This workflow performs:
*   **AMD64 Build Check**: Builds both backend and frontend images for `linux/amd64` and performs a smoke test to ensure they start. [.github/workflows/pr-docker-check.yml:22-99]()
*   **ARM64 Native Build Check**: Builds the backend image for `linux/arm64` on a native ARM64 runner for faster validation and performs a smoke test. [.github/workflows/pr-docker-check.yml:105-167]()
*   **Image Size Check**: Reports the size of the built images and warns if they exceed certain thresholds (e.g., backend > 500MB, frontend > 200MB). [.github/workflows/pr-docker-check.yml:89-103]()

**Sources:** [install-stable.sh:1-106](), [docker-compose.stable.yml:1-48](), [.github/workflows/pr-docker-check.yml:1-202]()

---

## Technical Reference: CI Entities

### Workflow Files
*   **`docker-build.yml`**: Production image creation and registry pushing.
*   **`pr-checks.yml`**: Primary gatekeeper for PR metadata and size.
*   **`pr-checks-run.yml`**: Execution of advisory tests and linters.
*   **`pr-checks-comment.yml`**: Reporting logic for PR feedback.
*   **`pr-docker-compose-healthcheck.yml`**: Validates container health logic.
*   **`test.yml`**: Runs comprehensive backend and frontend tests.
*   **`pr-go-test-coverage.yml`**: Calculates and reports Go test coverage on PRs.

### PR Templates
The repository uses specialized PR templates to ensure contributors provide necessary context:
*   **`general.md`**: Standard change description.
*   **`backend.md`**: Focuses on Go versions and exchange testing.
*   **`frontend.md`**: Includes sections for UI screenshots and browser testing.
*   **`docs.md`**: Tailored for documentation and internationalization updates.

**Sources:** [.github/workflows/README.md](), [.github/PR_TITLE_GUIDE.md:1-260]()

---

# Page: Technical Reference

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

# Page: API Endpoint Reference

# API Endpoint Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE/README.md](.github/PULL_REQUEST_TEMPLATE/README.md)
- [.github/PULL_REQUEST_TEMPLATE/backend.md](.github/PULL_REQUEST_TEMPLATE/backend.md)
- [.github/PULL_REQUEST_TEMPLATE/docs.md](.github/PULL_REQUEST_TEMPLATE/docs.md)
- [.github/PULL_REQUEST_TEMPLATE/frontend.md](.github/PULL_REQUEST_TEMPLATE/frontend.md)
- [.github/PULL_REQUEST_TEMPLATE/general.md](.github/PULL_REQUEST_TEMPLATE/general.md)
- [.github/workflows/pr-template-suggester.yml](.github/workflows/pr-template-suggester.yml)
- [api/handler_order.go](api/handler_order.go)
- [api/handler_stats_full.go](api/handler_stats_full.go)
- [api/handler_trader.go](api/handler_trader.go)
- [api/route_registry.go](api/route_registry.go)
- [api/server.go](api/server.go)
- [config/config.go](config/config.go)
- [main.go](main.go)
- [manager/trader_manager.go](manager/trader_manager.go)
- [store/position_history.go](store/position_history.go)
- [store/position_query.go](store/position_query.go)
- [store/position_test.go](store/position_test.go)
- [trader/auto_trader.go](trader/auto_trader.go)
- [web/src/components/terminal/RiskRadar.tsx](web/src/components/terminal/RiskRadar.tsx)
- [web/src/lib/demo/useDemoEngine.ts](web/src/lib/demo/useDemoEngine.ts)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)

</details>





This page provides a complete reference for the NOFX AI Trading System REST API. All endpoints are implemented in the Go-based backend server and follow RESTful conventions.

## API Architecture Overview

The API server is built using the Gin web framework [api/server.go:17-22]() and exposes endpoints on port 8080 by default [config/config.go:28](). All endpoints are prefixed with `/api` [api/server.go:134]() and use JSON for request/response payloads.

**Authentication Strategy:**
- **Public endpoints:** No authentication required (health checks, competition data, market data).
- **Protected endpoints:** Require JWT Bearer token in `Authorization` header. The server uses a middleware chain to verify these tokens.
- **Sensitive data:** Encryption layers (RSA+AES) are used for API keys and private keys during transport and at rest [api/server.go:156-165]().

**Base URL:** `http://localhost:8080/api`

Sources: [api/server.go:1-176](), [config/config.go:28]()

---

## Route Structure and Middleware

The system uses a middleware chain for CORS and Authentication. The `corsMiddleware` [api/server.go:69-123]() handles origin validation based on the `CORS_ALLOWED_ORIGINS` environment variable.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Gin Router [api/server.go]"
        Router["gin.Engine"]
        CORS["corsMiddleware()"]
        
        subgraph "Public Routes (/api)"
            Health["/health"]
            Config["/config"]
            Auth["/login<br/>/register"]
            PublicData["/competition<br/>/traders<br/>/top-traders<br/>/equity-history<br/>/equity-history-batch<br/>/traders/:id/public-config"]
            Crypto["/crypto/public-key<br/>/crypto/config"]
            Wallet["/wallet/validate<br/>/wallet/generate"]
            Hyperliquid["/hyperliquid/connect-config<br/>/hyperliquid/account<br/>/hyperliquid/agent<br/>/hyperliquid/submit-exchange"]
            MarketData["/klines"]
            Supported["/supported-models<br/>/supported-exchanges"]
        end
        
        subgraph "Protected Routes (/api + JWT)"
            AuthMiddleware["authMiddleware()"]
            
            TraderMgmt["/my-traders<br/>/traders/:id"]
            TraderOps["/traders/:id/start<br/>/traders/:id/stop"]
            Exchanges["/exchange-configs"]
            Strategies["/strategies"]
            TraderStatus["/traders/:id/status"]
            TraderAccount["/traders/:id/account"]
            TraderPositions["/traders/:id/positions"]
            TraderPositionHistory["/traders/:id/position-history"]
        end
    end
    
    Router --> CORS
    CORS --> Health
    CORS --> Config
    CORS --> Auth
    CORS --> PublicData
    CORS --> Crypto
    CORS --> Wallet
    CORS --> Hyperliquid
    CORS --> MarketData
    CORS --> Supported
    CORS --> AuthMiddleware
    AuthMiddleware --> TraderMgmt
    AuthMiddleware --> TraderOps
    AuthMiddleware --> Exchanges
    AuthMiddleware --> Strategies
    AuthMiddleware --> TraderStatus
    AuthMiddleware --> TraderAccount
    AuthMiddleware --> TraderPositions
    AuthMiddleware --> TraderPositionHistory
```

Sources: [api/server.go:33-176](), [api/server.go:69-123]()

---

## Core Endpoints Reference

### 1. Authentication & Registration

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/register` | POST | Register new user account. |
| `/api/login` | POST | Authenticate and receive a JWT token. |
| `/api/logout` | POST | Invalidate the current session token. |
| `/api/config` | GET | Returns system configuration (admin mode, registration status) [api/server.go:146](). |

Sources: [api/server.go:134-155]()

### 2. AI Trader Management (Protected)

These endpoints manage the lifecycle of `AutoTrader` [trader/auto_trader.go:167-193]() instances and their persistence via `TraderStore`.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/my-traders` | GET | List all traders belonging to the authenticated user [api/handler_order.go:14-58](). |
| `/api/traders` | POST | Create a new trader using `CreateTraderRequest` [api/handler_trader.go:23-41](). |
| `/api/traders/:id` | PUT | Update trader configuration using `UpdateTraderRequest` [api/handler_trader.go:44-60](). |
| `/api/traders/:id` | DELETE | Remove a trader and its history from the database. |
| `/api/traders/:id/start` | POST | Activates the `AutoTrader.Run()` loop. |
| `/api/traders/:id/stop` | POST | Signals the trader loop to terminate. |
| `/api/traders/:id/status` | GET | Get real-time status of a specific trader [api/handler_order.go:111-127](). |
| `/api/traders/:id/account` | GET | Get account information for a specific trader [api/handler_order.go:129-157](). |
| `/api/traders/:id/positions` | GET | Get open positions for a specific trader [api/handler_order.go:159-180](). |
| `/api/traders/:id/position-history` | GET | Get historical closed positions for a specific trader [api/handler_order.go:182-226](). |
| `/api/traders/:id/public-config` | GET | Get public configuration for a specific trader (no authentication required) [api/server.go:173](). |

Sources: [api/server.go:126-174](), [api/handler_trader.go:23-60](), [api/handler_order.go:14-226](), [trader/auto_trader.go:167-193]()

### 3. Exchange Configuration (Protected)

Manages credentials for various CEX/DEX platforms. Sensitive fields like `APIKey` and `SecretKey` are stored as `crypto.EncryptedString`.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/exchange-configs` | GET | Returns `SafeExchangeConfig` list (sensitive fields omitted). |
| `/api/exchange-configs` | POST | Create a new exchange account. |
| `/api/exchange-account-states` | GET | Probes exchanges for real-time balance/status. |
| `/api/hyperliquid/connect-config` | GET | Get Hyperliquid builder authorization config (no authentication required) [api/server.go:152](). |
| `/api/hyperliquid/account` | GET | Get Hyperliquid account balance summary (no authentication required) [api/server.go:153](). |
| `/api/hyperliquid/agent` | GET | Get Hyperliquid approved agent wallets and authorization expiry (no authentication required) [api/server.go:154](). |
| `/api/hyperliquid/submit-exchange` | POST | Submit a user-signed Hyperliquid approval action (no authentication required) [api/server.go:155](). |

Sources: [api/server.go:152-155]()

### 4. Public Data & Competition

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/competition` | GET | Leaderboard data cached by `TraderManager` [manager/trader_manager.go:199-212](). |
| `/api/top-traders` | GET | Returns top 5 traders by PnL percentage [api/server.go:170](). |
| `/api/equity-history` | GET | Historical equity snapshots for charting [api/server.go:171](). |
| `/api/equity-history-batch` | POST | Batch equity history for multiple traders [api/server.go:172](). |
| `/api/klines` | GET | Candlestick data for technical analysis [api/server.go:176](). |
| `/api/traders` | GET | Public trader list (no authentication required) [api/server.go:168](). |

Sources: [api/server.go:168-176](), [manager/trader_manager.go:199-212]()

---

## Entity Mapping: Code to API

This diagram illustrates how internal Go structures are transformed into API responses.

```mermaid
classDiagram
    class TraderStore_Entity {
        +ID string
        +Name string
        +IsRunning bool
        +StrategyID string
        +AIModelID string
        +ExchangeID string
        +InitialBalance float64
        +ScanIntervalMinutes int
        +IsCrossMargin bool
        +ShowInCompetition bool
    }
    class AutoTrader_Runtime {
        +id string
        +name string
        +aiModel string
        +exchange string
        +exchangeID string
        +showInCompetition bool
        +config AutoTraderConfig
        +isRunning bool
        +cycleNumber int
        +initialBalance float64
        +dailyPnL float64
    }
    class CreateTraderRequest {
        +Name string
        +AIModelID string
        +ExchangeID string
        +StrategyID string
        +InitialBalance float64
        +ScanIntervalMinutes int
        +IsCrossMargin *bool
        +ShowInCompetition *bool
    }
    class UpdateTraderRequest {
        +Name string
        +AIModelID string
        +ExchangeID string
        +StrategyID string
        +InitialBalance float64
        +ScanIntervalMinutes int
        +IsCrossMargin *bool
        +ShowInCompetition *bool
    }
    
    TraderStore_Entity --|> AutoTrader_Runtime : "Initialized By"
    CreateTraderRequest ..> TraderStore_Entity : "Maps To"
    UpdateTraderRequest ..> TraderStore_Entity : "Maps To"
    
    note for TraderStore_Entity "store/trader.go:21-45"
    note for AutoTrader_Runtime "trader/auto_trader.go:167-193"
    note for CreateTraderRequest "api/handler_trader.go:23-41"
    note for UpdateTraderRequest "api/handler_trader.go:44-60"
```

Sources: [store/trader.go:21-45](), [trader/auto_trader.go:167-193](), [api/handler_trader.go:23-41](), [api/handler_trader.go:44-60]()

---

## Error Handling & Security

The API uses a centralized error handling strategy defined in `api/errors.go`. 

- **Internal Error Masking:** `SafeInternalError` logs the detailed error (including stack traces or DB errors) but returns a generic `500 Internal Server Error` to the client.
- **Sensitive Pattern Detection:** `IsSensitiveError` scans error messages for patterns like "postgres", "password", or IP addresses to prevent accidental leakage.
- **Decryption Oracle Protection:** The API intentionally does not expose a decryption endpoint. Client-side encryption uses the public key from `/api/crypto/public-key`, and decryption only occurs within authenticated handlers on the server [api/server.go:156-165]().

**Standard Error Schema:**
```json
{
  "error": "Human readable message",
  "error_key": "trader.create.invalid_leverage",
  "error_params": {
    "max": "20"
  }
}
```

Sources: [api/server.go:156-165]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [store/decision.go](store/decision.go)
- [store/order.go](store/order.go)
- [store/position.go](store/position.go)
- [store/position_builder.go](store/position_builder.go)
- [store/position_reconcile.go](store/position_reconcile.go)
- [store/position_reconcile_test.go](store/position_reconcile_test.go)
- [store/store.go](store/store.go)
- [store/trader.go](store/trader.go)
- [trader/hyperliquid/order_sync.go](trader/hyperliquid/order_sync.go)
- [trader/kucoin/order_sync_test.go](trader/kucoin/order_sync_test.go)
- [web/src/pages/TraderDashboardPage.tsx](web/src/pages/TraderDashboardPage.tsx)
- [web/src/utils/format.ts](web/src/utils/format.ts)

</details>



This page provides a complete technical reference for the NOFX database schema, including all tables, field definitions, relationships, constraints, and encryption patterns. The schema supports both SQLite (development) and PostgreSQL (production) databases via GORM ORM.

## Database Systems and Store Pattern

The NOFX system uses GORM as its ORM layer and supports two database backends. The `Store` struct acts as a unified data storage interface, managing sub-stores for specific domains [store/store.go:15-35]().

| Database | Use Case | Configuration |
|----------|----------|---------------|
| SQLite | Development, single-file deployment | Default or `DB_TYPE=sqlite` [store/store.go:38-66]() |
| PostgreSQL | Production, cloud deployment | `DB_TYPE=postgres` [store/store.go:69-101]() |

The Store pattern provides a unified data access layer through specialized store structs. These stores handle table initialization, data migration (especially for PostgreSQL), and CRUD operations.

**Sources:** [store/store.go:15-35](), [store/store.go:38-101](), [store/exchange.go:13-16](), [store/position.go:128-131](), [store/order.go:77-80]()

## Core Entity Tables

### Users Table
The `users` table manages authentication and user accounts. It includes fields for Bcrypt hashed passwords and encrypted 2FA secrets.

### Traders Table
The `traders` table stores trader instance configurations. Each trader represents an AI trading bot with specific model, exchange, and strategy settings. It tracks the operational state (`is_running`) and competition visibility (`show_in_competition`) [store/trader.go:21-34]().

**Sources:** [store/store.go:220-228](), [store/trader.go:21-34]()

### Exchanges Table
The `exchanges` table stores exchange account credentials. Sensitive fields like `api_key` and `secret_key` are protected using encrypted string types. It supports multiple exchange types including Binance, Hyperliquid, Aster, and KuCoin [trader/kucoin/order_sync_test.go:23-28]().

| Field | Type | Description |
|-------|------|-------------|
| id | string | PRIMARY KEY (UUID) |
| user_id | string | Owner user ID (Index) |
| exchange_type | string | e.g., "binance", "hyperliquid", "kucoin", "aster" |
| api_key | EncryptedString | API Key (CEX) |
| secret_key | EncryptedString | API Secret (CEX) |
| hyperliquid_wallet_addr | string | Wallet address for Hyperliquid |
| aster_signer | string | Signer address for Aster DEX |

**Sources:** [store/exchange.go:19-42](), [trader/kucoin/order_sync_test.go:23-28]()

## Trading Data Tables

### TraderPositions Table
The `trader_positions` table tracks open and closed positions. It uses `int64` Unix millisecond timestamps for all time fields to ensure cross-database and cross-timezone consistency [store/position.go:97-121]().

| Field | Type | Description |
|-------|------|-------------|
| id | int64 | PRIMARY KEY AutoIncrement |
| trader_id | string | Associated trader (Index) |
| symbol | string | Trading pair (e.g., "BTCUSDT") |
| side | string | "LONG" or "SHORT" |
| quantity | float64 | Current remaining quantity |
| entry_price | float64 | Weighted average entry price |
| status | string | "OPEN" or "CLOSED" (Index) |
| entry_time | int64 | Unix ms UTC (Index) |

**Sources:** [store/position.go:97-121]()

### TraderOrders Table
Tracks all orders placed on exchanges. It records the specific `order_action` (e.g., `open_long`) to distinguish intent [store/order.go:13-43]().

**Sources:** [store/order.go:13-43]()

### TraderFills Table
Records individual trade executions (fills) that make up an order. This includes `realized_pnl` and `is_maker` flags for precise accounting [store/order.go:52-70]().

**Sources:** [store/order.go:52-70]()

### DecisionRecords Table
Stores the complete lifecycle of an AI decision, including the system prompt, raw AI response, and execution logs [store/decision.go:17-34]().

| Field | Type | Description |
|-------|------|-------------|
| trader_id | string | Associated trader (Index) |
| cycle_number | int | Decision cycle sequence |
| system_prompt | string | The context provided to the AI |
| raw_response | string | Raw JSON/Text from AI |
| decisions | string | JSON array of parsed actions |

**Sources:** [store/decision.go:17-34](), [store/decision.go:148-175]()

## Relationships and Data Flow

### Entity Relationship Diagram

```mermaid
erDiagram
    "users" ||--o{ "traders" : "has"
    "traders" ||--o{ "ai_models" : "uses"
    "traders" ||--o{ "exchanges" : "connects_to"
    "traders" ||--o{ "strategies" : "applies"
    "traders" ||--o{ "trader_positions" : "manages"
    "traders" ||--o{ "trader_orders" : "places"
    "traders" ||--o{ "decision_records" : "logs_decisions_in"
    "trader_orders" ||--o{ "trader_fills" : "composed_of"
    "trader_positions" ||--o{ "trader_orders" : "related_to"

    "users" {
        string id PK
        string email
        string password_hash
        string two_fa_secret
    }
    "traders" {
        string id PK
        string user_id FK
        string name
        string ai_model_id FK
        string exchange_id FK
        string strategy_id FK
        bool is_running
        bool show_in_competition
    }
    "ai_models" {
        string id PK
        string name
        string provider
    }
    "exchanges" {
        string id PK
        string user_id FK
        string exchange_type
        EncryptedString api_key
        EncryptedString secret_key
        string hyperliquid_wallet_addr
        string aster_signer
    }
    "strategies" {
        string id PK
        string user_id FK
        string name
        string config_json
    }
    "trader_positions" {
        int64 id PK
        string trader_id FK
        string exchange_id
        string symbol
        string side
        float64 quantity
        float64 entry_price
        string status
        int64 entry_time
        int64 exit_time
        float64 realized_pnl
    }
    "trader_orders" {
        int64 id PK
        string trader_id FK
        string exchange_id
        string exchange_order_id UNIQUE
        string symbol
        string side
        string type
        float64 quantity
        float64 price
        string status
        int64 created_at
        int64 filled_at
    }
    "trader_fills" {
        int64 id PK
        string trader_id FK
        string exchange_id
        int64 order_id FK
        string exchange_trade_id UNIQUE
        string symbol
        string side
        float64 price
        float64 quantity
        float64 realized_pnl
        int64 created_at
    }
    "decision_records" {
        int64 id PK
        string trader_id FK
        int cycle_number
        int64 timestamp
        string system_prompt
        string raw_response
        string decisions
        bool success
    }
```

**Sources:** [store/store.go:20-32](), [store/position.go:97-121](), [store/order.go:13-43](), [store/decision.go:17-34](), [store/trader.go:21-34](), [store/exchange.go:19-42]()

### Position Building Logic
The `PositionBuilder` service bridges raw trade executions to the high-level `TraderPosition` entities. It handles weighted averaging for entries and FIFO/partial reductions for closes [store/position_builder.go:11-16]().

```mermaid
graph TD
    A[Exchange API] --> B{Sync Loop};
    B --> C[HyperliquidTrader.SyncOrdersFromHyperliquid];
    C --> D[PositionBuilder.ProcessTrade];
    D -- "action=open_*" --> E[handleOpen];
    D -- "action=close_*" --> F[handleClose];
    
    E -- "No Existing Position" --> G[CreateOpenPosition];
    E -- "Existing Position" --> H[UpdatePositionQuantityAndPrice];
    
    F -- "Partial Close" --> I[ReducePositionQuantity];
    F -- "Full Close" --> J[ClosePositionFully];

    G --> K[trader_positions table];
    H --> K;
    I --> K;
    J --> K;

    C --> L[OrderStore.CreateOrder];
    C --> M[OrderStore.CreateFill];
    L --> N[trader_orders table];
    M --> O[trader_fills table];

    C --> P[reconcilePositions];
    P --> Q[PositionStore.ReconcileOpenPositionsWithLive];
    Q --> K;
```

**Sources:** [store/position_builder.go:27-41](), [store/position_builder.go:45-55](), [store/position_builder.go:97-107](), [store/position_builder.go:129-133](), [trader/hyperliquid/order_sync.go:46-48](), [trader/hyperliquid/order_sync.go:141-148]()

## Performance & Constraints

### Indexing Strategy
1.  **Deduplication**: `idx_positions_exchange_pos_unique` on `trader_positions` uses a partial unique index `WHERE exchange_position_id != ''` to prevent duplicate position records during exchange synchronization [store/position.go:173-178]().
2.  **Order Tracking**: `idx_orders_exchange_unique` ensures each exchange order is only recorded once per account [store/order.go:128-129]().
3.  **Decision History**: `idx_decision_records_trader_time` is a composite index for fast retrieval of a trader's most recent AI logic [store/decision.go:19-21]().

### Precision Handling
For "meme coins" or low-priced assets, standard rounding fails. The schema supports high-precision storage, and the `adaptivePriceRound` function determines decimal places based on price magnitude, supporting up to 15 decimal places for assets priced below 0.000001 [store/position.go:16-48](). The frontend also uses a similar adaptive precision formatting for display [web/src/utils/format.ts:28-49]().

**Sources:** [store/position.go:16-48](), [web/src/utils/format.ts:28-49]()

## Data Migrations

The system handles schema evolution automatically via `initTables()` methods in each sub-store [store/store.go:119-168]().

- **PostgreSQL Compatibility**: On PostgreSQL, the system automatically detects `timestamp` columns and migrates them to `BIGINT` (Unix milliseconds) to ensure consistency across drivers [store/position.go:146-160]().
- **Boolean Normalization**: For PostgreSQL, integer-based boolean columns from early versions are migrated to native `BOOLEAN` types [store/order.go:96-108]().

**Sources:** [store/store.go:119-168](), [store/position.go:144-165](), [store/order.go:89-108]()

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [cli.go](cli.go)
- [docker-compose.yml](docker-compose.yml)
- [start.sh](start.sh)
- [telegram/agent/apicall.go](telegram/agent/apicall.go)
- [web/src/components/auth/LoginPage.tsx](web/src/components/auth/LoginPage.tsx)
- [web/src/components/auth/ResetPasswordPage.tsx](web/src/components/auth/ResetPasswordPage.tsx)
- [web/src/components/charts/ChartTabs.tsx](web/src/components/charts/ChartTabs.tsx)
- [web/src/constants/branding.ts](web/src/constants/branding.ts)
- [web/src/hooks/useSystemConfig.ts](web/src/hooks/useSystemConfig.ts)
- [web/src/lib/config.ts](web/src/lib/config.ts)
- [web/src/pages/DataPage.tsx](web/src/pages/DataPage.tsx)
- [web/src/pages/SettingsPage.tsx](web/src/pages/SettingsPage.tsx)
- [web/src/pages/StrategyMarketPage.tsx](web/src/pages/StrategyMarketPage.tsx)
- [web/src/types/config.ts](web/src/types/config.ts)

</details>



## Purpose and Scope

This document provides a complete reference for all configuration options in the NOFX system. It covers environment variables in `.env`, strategy configuration structures stored in the database, and how configuration is loaded and validated at runtime.

For deployment-specific configuration procedures, see [Installation & Deployment](). For strategy creation and editing in the UI, see [Strategy Configuration](). For security key management, see [Key Management]().

---

## Configuration Architecture

The NOFX configuration system follows a hierarchical structure where global service settings are defined in environment variables, while specific trading behaviors are persisted in the database as structured JSON objects.

Title: NOFX Configuration Initialization and Data Flow
```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env File"]
        DB["Database (traders table)"]
        DefaultsInCode["Hardcoded Defaults"]
    end

    subgraph "Initialization Sequence"
        LoadEnv["godotenv.Load()"]
        ConfigInit["config.MustInit()"]
        CryptoInit["crypto.NewCryptoService()"]
        DBInit["store.NewWithConfig()"]
        LoadTraders["manager.LoadTradersFromStore()"]
    end

    subgraph "Runtime Configuration Entities"
        GlobalConfig["config.Config"]
        StrategyConfig["store.StrategyConfig"]
        AIModelConfig["store.AIModel"]
        ExchangeConfig["store.Exchange"]
        TraderEntity["store.Trader"]
    end

    subgraph "Configuration Consumers"
        APIServer["api.Server"]
        TraderManager["manager.TraderManager"]
        AutoTrader["autotrader.AutoTrader"]
    end

    EnvFile --> LoadEnv
    LoadEnv --> ConfigInit
    ConfigInit --> GlobalConfig
    ConfigInit --> CryptoInit
    CryptoInit --> DBInit

    DB --> LoadTraders
    LoadTraders --> StrategyConfig
    LoadTraders --> TraderEntity

    DefaultsInCode --> GlobalConfig

    GlobalConfig --> APIServer
    GlobalConfig --> DBInit

    StrategyConfig --> AutoTrader
    AIModelConfig --> AutoTrader
    ExchangeConfig --> AutoTrader
    TraderEntity --> TraderManager

    TraderManager --> AutoTrader
```

**Sources:** [main.go:33-112](), [config/config.go:60-154](), [manager/manager.go:1-50]()

---

## Environment Variables (.env)

All environment variables are loaded via `godotenv.Load()` [main.go:33-33]() and parsed in `config.initConfig()` [config/config.go:75-170](). The `start.sh` script also handles the creation and validation of the `.env` file, including generating missing secrets [start.sh:70-77](), [start.sh:129-171]().

### Core Service Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NOFX_BACKEND_PORT` | int | `8080` | Backend API server port. Used by `docker-compose.yml` [docker-compose.yml:11-11](), [start.sh:179-188](). |
| `NOFX_FRONTEND_PORT` | int | `3000` | Frontend web interface port. Used by `docker-compose.yml` [docker-compose.yml:45-45](), [start.sh:178-188](). |
| `NOFX_TIMEZONE` | string | `Asia/Shanghai` | Timezone for the backend server. Used by `docker-compose.yml` [docker-compose.yml:27-27](). |
| `AI_MAX_TOKENS` | int | `8000` | Maximum tokens for AI model responses. Used by `docker-compose.yml` [docker-compose.yml:27-27](). |
| `EXPERIENCE_IMPROVEMENT`| bool | `true` | Enables anonymous usage statistics [config/config.go:117-119](). |

**Sources:** [config/config.go:26-56](), [config/config.go:75-170](), [start.sh:129-171](), [docker-compose.yml:1-59]()

### Authentication Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `JWT_SECRET` | string | (Required) | JWT signing secret. Must be at least 32 bytes. Generated by `start.sh` if missing [start.sh:134-140](). |

**Sources:** [config/config.go:90-101](), [start.sh:134-140]()

### Encryption Keys

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DATA_ENCRYPTION_KEY` | string | (Required) | AES-256 key for encrypting sensitive data (e.g., API keys) at rest in the database. Generated by `start.sh` if missing [start.sh:142-148](). |
| `RSA_PRIVATE_KEY` | string | (Required) | RSA private key for client-server encryption. Used for end-to-end encryption of sensitive data from the browser. Generated by `start.sh` if missing [start.sh:150-156](). |
| `TRANSPORT_ENCRYPTION` | bool | `false` | When `true`, the browser uses Web Crypto API to encrypt API keys before sending them to the backend. Requires HTTPS or localhost. |

**Sources:** [config/config.go:111-113](), [start.sh:142-156]()

### Database Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DB_TYPE` | string | `"sqlite"` | Database type: `sqlite` or `postgres` [config/config.go:127-129](). |
| `DB_PATH` | string | `"data/data.db"` | SQLite database file path [config/config.go:130-132](). |
| `DB_HOST` | string | `"localhost"` | PostgreSQL host [config/config.go:133-135](). |
| `DB_PORT` | int | `5432` | PostgreSQL port [config/config.go:136-140](). |
| `DB_USER` | string | `"postgres"` | PostgreSQL username [config/config.go:141-143](). |
| `DB_PASSWORD` | string | `""` | PostgreSQL password [config/config.go:144-146](). |
| `DB_NAME` | string | `"nofx"` | PostgreSQL database name [config/config.go:147-149](). |
| `DB_SSLMODE` | string | `"disable"` | PostgreSQL SSL mode [config/config.go:150-152](). |

**Sources:** [config/config.go:127-152]()

### External Market Data Keys

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ALPACA_API_KEY` | string | `""` | Alpaca API key for US stocks [config/config.go:122-122](). |
| `ALPACA_SECRET_KEY` | string | `""` | Alpaca secret key [config/config.go:123-123](). |
| `TWELVEDATA_API_KEY` | string | `""` | TwelveData API key for forex/metals [config/config.go:124-124](). |

**Sources:** [config/config.go:122-124]()

---

## Configuration Loading Flow

The system initialization sequence in `main.go` ensures that encryption services and database connections are ready before traders are loaded from the store.

Title: System Initialization Sequence
```mermaid
sequenceDiagram
    participant main as main.go
    participant dotenv as godotenv
    participant configPkg as config package
    participant cryptoPkg as crypto package
    participant storePkg as store package
    participant manager as manager.TraderManager

    main->>dotenv: Load()
    Note over dotenv: Set OS environment variables

    main->>configPkg: MustInit()
    configPkg->>configPkg: initConfig()
    Note over configPkg: Validate JWT_SECRET length

    main->>cryptoPkg: NewCryptoService()
    Note over cryptoPkg: Load RSA/AES keys for EncryptedString

    main->>storePkg: NewWithConfig(DBConfig)
    Note over storePkg: Initialize GORM (SQLite/Postgres)

    main->>manager: NewTraderManager()
    main->>manager: LoadTradersFromStore(st)
    manager->>storePkg: st.Trader().List("default")
    Note over manager: Start AutoTraders where IsRunning=true
```

**Sources:** [main.go:23-112](), [config/config.go:60-101](), [crypto/crypto.go]()

---

## Frontend Configuration Types

The frontend application uses several TypeScript interfaces to define the structure of configuration data, particularly for AI models, exchanges, and trader creation. These types are crucial for UI forms, API requests, and displaying system status.

### `SystemConfig`

The `SystemConfig` interface [web/src/lib/config.ts:1-4]() defines global system settings fetched from the `/api/config` endpoint.

| Field | Type | Description |
|-------|------|-------------|
| `initialized` | boolean | Indicates if the system has completed its initial setup. |
| `beta_mode` | boolean | Optional flag for beta features. |

The `getSystemConfig()` function [web/src/lib/config.ts:9-23]() fetches this configuration from the backend, caching the result for subsequent calls. `invalidateSystemConfig()` [web/src/lib/config.ts:26-30]() can be called to clear the cache, forcing a fresh fetch.

**Sources:** [web/src/lib/config.ts:1-30](), [web/src/hooks/useSystemConfig.ts]()

### `AIModel`

The `AIModel` interface [web/src/types/config.ts:1-12]() represents the configuration for an AI model, including its provider, API keys, and custom endpoints. This is used in the `ModelConfigModal` [web/src/components/trader/ModelConfigModal]() and `SettingsPage` [web/src/pages/SettingsPage.tsx:49-50]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier for the model. |
| `name` | string | Display name of the model. |
| `provider` | string | The AI service provider (e.g., "openai", "deepseek"). |
| `enabled` | boolean | Whether the model is active. |
| `has_api_key` | boolean | Indicates if an API key is required. |
| `apiKey` | string | The API key for the model. |
| `customApiUrl` | string | Custom API endpoint URL for self-hosted or proxy models. |
| `customModelName` | string | Custom model name for providers supporting multiple models. |
| `walletAddress` | string | Wallet address for x402 metered payments (e.g., Claw402). |
| `balanceUsdc` | string | USDC balance for metered payment models. |

**Sources:** [web/src/types/config.ts:1-12](), [web/src/pages/SettingsPage.tsx:49-50](), [web/src/components/trader/ModelConfigModal]()

### `Exchange`

The `Exchange` interface [web/src/types/config.ts:21-53]() defines the configuration for an exchange connection, including credentials and exchange-specific settings. This is used in the `ExchangeConfigModal` [web/src/components/trader/ExchangeConfigModal]() and `SettingsPage` [web/src/pages/SettingsPage.tsx:55-56]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID for the exchange instance. |
| `exchange_type` | string | Type of exchange (e.g., "binance", "hyperliquid"). |
| `account_name` | string | User-defined name for the account. |
| `name` | string | Display name. |
| `type` | 'cex' \| 'dex' | Centralized or Decentralized exchange. |
| `enabled` | boolean | Whether the exchange connection is active. |
| `has_api_key` | boolean | Indicates if an API key is required. |
| `has_secret_key` | boolean | Indicates if a secret key is required. |
| `has_passphrase` | boolean | Indicates if a passphrase is required (e.g., OKX). |
| `apiKey` | string | The API key. |
| `secretKey` | string | The secret key. |
| `passphrase` | string | The passphrase. |
| `testnet` | boolean | Whether it's a testnet connection. |
| `hyperliquidWalletAddr` | string | Hyperliquid wallet address. |
| `hyperliquidUnifiedAccount` | boolean | Hyperliquid unified account status. |
| `hyperliquidBuilderApproved` | boolean | Hyperliquid builder approval status. |
| `hyperliquidAgentAddress` | string | Hyperliquid agent address. |
| `has_hyperliquid_secret` | boolean | Indicates if Hyperliquid secret is present. |
| `asterUser` | string | Aster user ID. |
| `asterSigner` | string | Aster signer address. |
| `has_aster_private_key` | boolean | Indicates if Aster private key is present. |
| `asterPrivateKey` | string | Aster private key. |
| `lighterWalletAddr` | string | Lighter wallet address. |
| `has_lighter_private_key` | boolean | Indicates if Lighter private key is present. |
| `has_lighter_api_key_private_key` | boolean | Indicates if Lighter API key private key is present. |
| `lighterPrivateKey` | string | Lighter private key. |
| `lighterApiKeyPrivateKey` | string | Lighter API key private key. |
| `lighterApiKeyIndex` | number | Lighter API key index. |

**Sources:** [web/src/types/config.ts:21-53](), [web/src/pages/SettingsPage.tsx:55-56](), [web/src/components/trader/ExchangeConfigModal]()

### `CreateTraderRequest`

The `CreateTraderRequest` interface [web/src/types/config.ts:99-116]() defines the payload for creating a new AI trader.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Name of the trader. |
| `ai_model_id` | string | ID of the AI model to use. |
| `exchange_id` | string | ID of the exchange to trade on. |
| `strategy_id` | string | Optional ID of a saved strategy configuration. |
| `scan_interval_minutes` | number | How often the trader scans for opportunities. |
| `is_cross_margin` | boolean | Whether to use cross margin. |
| `show_in_competition` | boolean | Whether to display the trader in the competition leaderboard. |
| `btc_eth_leverage` | number | (Deprecated) Leverage for BTC/ETH. |
| `altcoin_leverage` | number | (Deprecated) Leverage for altcoins. |
| `trading_symbols` | string | (Deprecated) Symbols to trade. |
| `custom_prompt` | string | (Deprecated) Custom prompt for the AI. |
| `override_base_prompt` | boolean | (Deprecated) Whether to override the base prompt. |
| `system_prompt_template` | string | (Deprecated) System prompt template. |
| `use_ai500` | boolean | (Deprecated) Whether to use AI500. |
| `use_oi_top` | boolean | (Deprecated) Whether to use OI Top. |

**Sources:** [web/src/types/config.ts:99-116]()

---

## System Configuration Endpoint (`/api/config`)

The `/api/config` endpoint provides the frontend with essential system-wide configuration details. This endpoint is publicly accessible and does not require authentication.

Title: Frontend System Config Flow
```mermaid
graph TD
    Frontend["Frontend Application"]
    API_Config_Endpoint["GET /api/config"]
    Backend["Backend Server"]
    SystemConfig_Struct["config.SystemConfig (Go)"]
    SystemConfig_Interface["web/src/lib/config.ts:SystemConfig (TS)"]

    Frontend -- Calls --> API_Config_Endpoint
    API_Config_Endpoint -- Responds with JSON --> Frontend
    Backend -- Serves --> API_Config_Endpoint
    Backend -- Populates --> SystemConfig_Struct
    Frontend -- Maps JSON to --> SystemConfig_Interface
    SystemConfig_Interface -- Used by --> useSystemConfig_Hook["useSystemConfig() Hook"]
    useSystemConfig_Hook -- Provides config to --> UI_Components["UI Components"]
```

The `SystemConfig` struct in the backend (Go) is populated with values like `Initialized` and `BetaMode` from the global `config.Config` instance. The frontend then fetches this via `getSystemConfig()` [web/src/lib/config.ts:9-23]() and uses the `useSystemConfig` hook [web/src/hooks/useSystemConfig.ts]() to access it.

**Sources:** [web/src/lib/config.ts:1-30](), [web/src/hooks/useSystemConfig.ts](), [telegram/agent/apicall.go:58-58]()

---

## Strategy Configuration Schema

Strategy configurations are stored as JSON in the database within the `traders` table. The `StrategyConfig` struct governs the behavior of the AI during the decision cycle.

### StrategyConfig Entity Relationship

Title: Strategy Configuration Entity Relationship
```mermaid
classDiagram
    class StrategyConfig {
        +string StrategyType
        +string Language
        +CoinSourceConfig CoinSource
        +IndicatorConfig Indicators
        +RiskControlConfig RiskControl
        +PromptSectionsConfig PromptSections
    }

    class CoinSourceConfig {
        +string SourceType
        +[]string StaticCoins
        +[]string ExcludedCoins
        +bool UseAI500
        +int AI500Limit
    }

    class IndicatorConfig {
        +KlineConfig Klines
        +bool EnableRawKlines
        +bool EnableVolume
        +bool EnableOI
        +string NofxOSAPIKey
    }

    class RiskControlConfig {
        +int MaxPositions
        +int BTCETHMaxLeverage
        +int AltcoinMaxLeverage
        +float64 MaxMarginUsage
    }

    StrategyConfig --> CoinSourceConfig
    StrategyConfig --> IndicatorConfig
    StrategyConfig --> RiskControlConfig
```

**Sources:** [store/strategy.go:33-224](), [web/src/types.ts:466-607]()

---

## Configuration Categories

### Coin Source Configuration
Defines where the system looks for trading opportunities.

| Field | Type | Description |
|-------|------|-------------|
| `source_type` | string | `static`, `ai500`, `oi_top`, `oi_low`, or `mixed` [store/strategy.go:99-105]() |
| `static_coins` | []string | Fixed list of symbols (e.g., `["BTCUSDT"]`) [store/strategy.go:107-108]() |
| `excluded_coins` | []string | Symbols never to be traded (Code Enforced) [store/strategy.go:110-111]() |
| `ai500_limit` | int | Max coins to pull from AI500 ranking [store/strategy.go:118-119]() |

**Sources:** [store/strategy.go:99-119]()

### Indicator Configuration
Controls the technical data provided to the AI model.

| Field | Type | Description |
|-------|------|-------------|
| `klines.primary_timeframe` | string | Main interval (e.g., `5m`, `1h`) [store/strategy.go:124-124]() |
| `enable_raw_klines` | bool | Send OHLCV data to AI [store/strategy.go:153-154]() |
| `enable_oi` | bool | Send Open Interest data [store/strategy.go:160-161]() |
| `nofxos_api_key` | string | API key for NofxOS data services [store/strategy.go:170-171]() |

**Sources:** [store/strategy.go:124-171]()

### Risk Control Configuration
Hard limits and soft guidelines for trade execution.

| Field | Type | Description | Enforcement |
|-------|------|-------------|-------------|
| `max_positions` | int | Max simultaneous trades | **CODE ENFORCED** |
| `btc_eth_max_leverage`| int | Max leverage for BTC/ETH | AI GUIDED |
| `max_margin_usage` | float64| Max equity utilization (0.0-1.0)| **CODE ENFORCED** |
| `min_confidence` | int | Min AI confidence (0-100) | AI GUIDED |

**Sources:** [store/strategy.go:199-223]()

---

## Default Values

The system initializes with safe defaults to ensure immediate operation.

| Component | Default Value | Source |
|-----------|---------------|--------|
| `APIServerPort` | `8080` | [config/config.go:77-77]() |
| `DBType` | `sqlite` | [config/config.go:80-80]() |
| `DBPath` | `data/data.db` | [config/config.go:81-81]() |
| `ExperienceImprovement` | `true` | [config/config.go:78-78]() |
| `DBSSLMode` | `disable` | [config/config.go:86-86]() |

**Sources:** [config/config.go:75-87]()

---

# Page: Exchange-Specific Requirements

# Exchange-Specific Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/exchange_account_state.go](api/exchange_account_state.go)
- [api/handler_exchange.go](api/handler_exchange.go)
- [cmd/e2e_builder_fee/main.go](cmd/e2e_builder_fee/main.go)
- [docs/getting-started/aster-api-wallet.md](docs/getting-started/aster-api-wallet.md)
- [docs/getting-started/binance-api.md](docs/getting-started/binance-api.md)
- [docs/getting-started/bybit-api.md](docs/getting-started/bybit-api.md)
- [docs/getting-started/hyperliquid-agent-wallet.md](docs/getting-started/hyperliquid-agent-wallet.md)
- [docs/getting-started/lighter-agent-wallet.md](docs/getting-started/lighter-agent-wallet.md)
- [docs/getting-started/okx-api.md](docs/getting-started/okx-api.md)
- [store/exchange.go](store/exchange.go)

</details>



## Purpose and Scope

This document provides detailed technical requirements for integrating with each supported exchange in the NOFX trading system. It covers credential formats, precision handling, position modes, order execution methods, and exchange-specific features. This page is essential for:

- Configuring exchange API credentials correctly.
- Understanding precision and rounding requirements.
- Implementing new exchange integrations.
- Troubleshooting exchange-specific errors.

For the unified trader interface specification, see [Exchange Interface & Abstraction](). For individual exchange implementation guides, see subsections under [Exchange Integrations]().

---

## Supported Exchanges Overview

The system supports **10 exchanges** across CEX and DEX platforms. The `Exchange` model in the database handles multiple account configurations per exchange type using UUIDs [store/exchange.go:19-42]().

| Exchange | Type | Credential Format | Position Mode | Special Features |
|----------|------|-------------------|---------------|------------------|
| **Binance** | CEX | API Key + Secret | Dual-side (hedge) | Algo orders, 32-char order ID limit |
| **Bybit** | CEX | API Key + Secret | Dual-side (hedge) | Unified account, referer tracking |
| **OKX** | CEX | API Key + Secret + Passphrase | Dual-side (hedge) | Proxy required in China |
| **Bitget** | CEX | API Key + Secret + Passphrase | One-way (net) | Channel code for orders |
| **Indodax** | CEX | API Key + Secret | Spot Only | IDR pairs, HMAC-SHA512 |
| **Hyperliquid** | DEX | Private Key + Wallet Address | Cross/Isolated | Agent Wallet, xyz dex (stocks/forex/metals) |
| **Aster DEX** | DEX | User + Signer + Private Key | Cross/Isolated | API Pro wallet, ABI signing |
| **Lighter** | DEX | API Key Index + Private Key | Cross/Isolated | TxClient, orderbook caching |
| **Gate.io** | CEX | API Key + Secret | Dual-side (hedge) | V4 API implementation |
| **KuCoin** | CEX | API Key + Secret + Passphrase | Dual-side (hedge) | Futures V2 API |

### Trader Implementation Classes

```mermaid
graph TB
    subgraph "trader_package"[trader package]
        TraderInterface["Trader interface<br/>trader/types/interface.go"]
        
        subgraph "CEX_Implementations"[CEX Implementations]
            BinanceFuturesTrader["BinanceFuturesTrader<br/>trader/binance/trader.go"]
            BybitTrader["BybitTrader<br/>trader/bybit/trader.go"]
            OKXTrader["OKXTrader<br/>trader/okx/trader.go"]
            BitgetTrader["BitgetTrader<br/>trader/bitget/trader.go"]
            IndodaxTrader["IndodaxTrader<br/>trader/indodax/trader.go"]
            GateTrader["GateTrader<br/>trader/gate/trader.go"]
            KuCoinTrader["KuCoinTrader<br/>trader/kucoin/trader.go"]
        end
        
        subgraph "DEX_Implementations"[DEX Implementations]
            HyperliquidTrader["HyperliquidTrader<br/>trader/hyperliquid/trader.go"]
            AsterTrader["AsterTrader<br/>trader/aster/trader.go"]
            LighterTrader["LighterTrader<br/>trader/lighter/trader.go"]
        end
    end
    
    TraderInterface --> BinanceFuturesTrader
    TraderInterface --> BybitTrader
    TraderInterface --> OKXTrader
    TraderInterface --> BitgetTrader
    TraderInterface --> IndodaxTrader
    TraderInterface --> HyperliquidTrader
    TraderInterface --> AsterTrader
    TraderInterface --> LighterTrader
    TraderInterface --> GateTrader
    TraderInterface --> KuCoinTrader
```
Sources: [store/exchange.go:161-182](), [api/exchange_account_state.go:227-229]()

---

## CEX (Centralized Exchange) Requirements

### Binance

Binance is a major centralized exchange supporting various trading pairs and futures.

**Credential Format:**
- `api_key`: Binance API Key.
- `secret_key`: Binance Secret Key.

**Critical Requirements:**
1.  **API Key Permissions**: Requires "Enable Reading" and "Enable Futures" permissions. "Enable Withdrawals" should be disabled for security. [docs/getting-started/binance-api.md:16-20]()
2.  **IP Whitelisting**: Recommended for enhanced security. [docs/getting-started/binance-api.md:23-29]()
3.  **Order ID Limit**: Binance has a 32-character limit for `clientOrderId`.
4.  **Futures Trading**: The `binance.NewFuturesTrader` function is used to create a Binance futures trader instance. [api/exchange_account_state.go:227-228]()

Sources: [docs/getting-started/binance-api.md:1-64](), [api/exchange_account_state.go:227-228]()

### Bybit

Bybit is a popular centralized exchange for derivatives trading.

**Credential Format:**
- `api_key`: Bybit API Key.
- `secret_key`: Bybit Secret Key.

**Critical Requirements:**
1.  **API Key Permissions**: Requires "Read-Write" and "Contract" permissions. "Withdrawals" should be disabled. [docs/getting-started/bybit-api.md:16-20]()
2.  **IP Whitelisting**: Recommended for enhanced security. [docs/getting-started/bybit-api.md:23-29]()
3.  **Unified Account**: Supports Bybit's Unified Account mode.
4.  **Referer Tracking**: The integration may include referer tracking for specific campaigns.

Sources: [docs/getting-started/bybit-api.md:1-63]()

### OKX

OKX is a global cryptocurrency exchange offering various trading products, including perpetual swaps.

**Credential Format:**
- `api_key`: OKX API Key.
- `secret_key`: OKX Secret Key.
- `passphrase`: OKX Passphrase.

**Critical Requirements:**
1.  **API Key Permissions**: Requires "Read" and "Trade" permissions. "Withdraw" should be disabled. [docs/getting-started/okx-api.md:15-19]()
2.  **Passphrase**: OKX uniquely requires a passphrase in addition to the API Key and Secret. [docs/getting-started/okx-api.md:22-27]()
3.  **IP Whitelisting**: Recommended for enhanced security. [docs/getting-started/okx-api.md:30-36]()
4.  **Proxy Requirement**: Users in certain regions (e.g., China) might require a proxy to access OKX APIs.

Sources: [docs/getting-started/okx-api.md:1-75]()

### Bitget

Bitget is a cryptocurrency derivatives exchange.

**Credential Format:**
- `api_key`: Bitget API Key.
- `secret_key`: Bitget Secret Key.
- `passphrase`: Bitget Passphrase.

**Critical Requirements:**
1.  **Passphrase**: Similar to OKX, Bitget requires a passphrase.
2.  **Channel Code**: Orders placed via API may include a `channelCode` parameter.
3.  **One-Way (Net) Position Mode**: Bitget typically operates in a one-way position mode where long and short positions for the same symbol net out.

Sources: [api/exchange_account_state.go:229]()

### Indodax (Spot)

Indodax is Indonesia's largest crypto exchange, primarily supporting IDR (Indonesian Rupiah) pairs. It is a **spot-only** integration within NOFX.

**Credential Format:**
- `api_key`: Indodax API Key.
- `secret_key`: Indodax Secret Key.

**Critical Requirements:**
1.  **Spot-Only Restrictions**: Futures-specific methods like `OpenShort`, `SetStopLoss`, and `SetTakeProfit` are stubbed and return errors. [trader/indodax/trader.go:20-50]()
2.  **Signature**: Uses HMAC-SHA512 for private API requests. [trader/indodax/trader.go:113-117]()
3.  **Nonce Management**: Requires a unique incrementing nonce for every signed request. [trader/indodax/trader.go:105-110]()
4.  **Symbol Format**: Converts standard symbols (e.g., `BTCIDR`) to Indodax format (`btc_idr`). [trader/indodax/trader.go:195-214]()

Sources: [trader/indodax/trader.go:20-50](), [trader/indodax/trader_test.go:129-154]()

### Gate.io

Gate.io is a global cryptocurrency exchange offering spot, margin, and futures trading.

**Credential Format:**
- `api_key`: Gate.io API Key.
- `secret_key`: Gate.io Secret Key.

**Critical Requirements:**
1.  **V4 API**: The integration uses Gate.io's V4 API.
2.  **Dual-side (Hedge) Position Mode**: Supports hedging mode for futures.

Sources: [api/exchange_account_state.go:229]()

### KuCoin

KuCoin is a global cryptocurrency exchange known for its wide range of altcoins and futures products.

**Credential Format:**
- `api_key`: KuCoin API Key.
- `secret_key`: KuCoin Secret Key.
- `passphrase`: KuCoin Passphrase.

**Critical Requirements:**
1.  **Futures V2 API**: The integration targets KuCoin's Futures V2 API.
2.  **Passphrase**: KuCoin requires a passphrase for API access.
3.  **Dual-side (Hedge) Position Mode**: Supports hedging mode for futures.

Sources: [api/exchange_account_state.go:229]()

---

## DEX (Decentralized Exchange) Requirements

### Hyperliquid

Hyperliquid is a high-performance DEX that supports crypto perpetuals and non-crypto assets via `xyz dex`.

**Credential Format:**
- `hyperliquidWalletAddr`: Main wallet address (holds funds). [store/exchange.go:32-32]()
- `APIKey`: ECDSA private key (for signing, stored as `APIKey` in `store.Exchange`). [store/exchange.go:28-28]()

**Critical Requirements:**

1.  **Agent Wallet Security Pattern**:
    -   The system validates that the **Agent Wallet** (derived from the private key) does not hold significant funds to prevent exposure risks. [trader/hyperliquid/trader.go:142-160]()
    -   Balance check: If Agent balance > 100 USDC, initialization fails. [trader/hyperliquid/trader.go:194-200]()
    -   Users are guided to create an agent wallet on Hyperliquid's platform. [docs/getting-started/hyperliquid-agent-wallet.md:24-31]()

2.  **xyz dex Support**:
    -   Supports non-crypto assets like `TSLA`, `NVDA`, `GOLD`, `EUR`. [trader/hyperliquid/trader.go:46-59]()
    -   Assets are prefixed with `xyz:`. [trader/hyperliquid/trader.go:105-107]()
    -   Requires separate metadata fetching for these assets. [trader/hyperliquid/trader.go:303]()
    -   The `cmd/e2e_builder_fee/main.go` utility demonstrates trading `xyz:HOOD`. [cmd/e2e_builder_fee/main.go:93-96]()

3.  **Unified Account Mode**:
    -   If `hyperliquid_unified_account` is true, Spot USDC balance is used as collateral for Perp trading. [store/exchange.go:33-33]()
    -   Balance calculation logic avoids double-counting shared collateral between spot and perps. [trader/hyperliquid/trader_account_test.go:5-27]()

4.  **Precision Handling**:
    -   **Price**: Rounded to 5 significant figures using `roundPriceToSigfigs()`. [trader/hyperliquid/trader.go:303]()
    -   **Quantity**: Uses per-symbol `szDecimals` from the exchange metadata using `roundToSzDecimals()`. [trader/hyperliquid/trader.go:303]()

5.  **Builder Approval**: The `HyperliquidBuilderApproved` flag indicates if the agent wallet is approved for builder fees. [store/exchange.go:34-34]()

Sources: [trader/hyperliquid/trader.go:17-186](), [trader/hyperliquid/trader_account_test.go:5-48](), [docs/getting-started/hyperliquid-agent-wallet.md:1-91](), [cmd/e2e_builder_fee/main.go:73-76]()

### Aster DEX

Aster DEX provides a Binance-compatible API for decentralized trading.

**Credential Format:**
- `asterUser`: Main wallet address. [store/exchange.go:35-35]()
- `asterSigner`: API wallet address (Signer). [store/exchange.go:36-36]()
- `asterPrivateKey`: API wallet private key (no `0x` prefix). [store/exchange.go:37-37]()

**Critical Requirements:**
1.  **API Pro Wallet**: Users must create an API wallet on the Aster website and authorize it with their main wallet. [docs/getting-started/aster-api-wallet.md:24-29]()
2.  **Configuration**: Managed via `ExchangeConfigModal` which handles specific fields for decentralized signers. [api/handler_exchange.go:103-105]()
3.  **Security**: The private key is only shown once during creation and must be saved securely. [docs/getting-started/aster-api-wallet.md:39-39]()

Sources: [docs/getting-started/aster-api-wallet.md:1-108](), [store/exchange.go:35-37](), [api/handler_exchange.go:103-105]()

### Lighter DEX

Lighter is a decentralized exchange built on Ethereum.

**Credential Format:**
- `lighterWalletAddr`: Main wallet address. [store/exchange.go:38-38]()
- `lighterPrivateKey`: Wallet private key. [store/exchange.go:39-39]()
- `lighterAPIKeyPrivateKey`: Private key for the API key. [store/exchange.go:40-40]()
- `lighterAPIKeyIndex`: The index of the generated API key. [store/exchange.go:41-41]()

**Critical Requirements:**
1.  **Agent Wallet**: Users are guided to create an agent wallet on Lighter's platform. [docs/getting-started/lighter-agent-wallet.md:24-29]()
2.  **API Key Index**: Lighter requires an integer index for the API key. [store/exchange.go:41-41]()
3.  **Wallet Fields**: `ExchangeConfigModal` captures `lighterWalletAddr`, `lighterPrivateKey`, `lighterAPIKeyPrivateKey`, and `lighterAPIKeyIndex`. [api/handler_exchange.go:106-109]()
4.  **Security**: The private key is only shown once during creation and must be saved securely. [docs/getting-started/lighter-agent-wallet.md:39-39]()

Sources: [store/exchange.go:38-41](), [api/handler_exchange.go:106-109](), [docs/getting-started/lighter-agent-wallet.md:1-83]()

---

## Common Patterns Across Exchanges

### Exchange Configuration Data Model

The `store.Exchange` struct defines the database schema for storing exchange configurations, including sensitive credentials encrypted using `crypto.EncryptedString`. [store/exchange.go:19-42]()

```mermaid
classDiagram
    class Exchange {
        +string ID
        +string ExchangeType
        +string AccountName
        +string UserID
        +string Name
        +string Type "cex" or "dex"
        +bool Enabled
        +EncryptedString APIKey
        +EncryptedString SecretKey
        +EncryptedString Passphrase
        +bool Testnet
        +string HyperliquidWalletAddr
        +bool HyperliquidUnifiedAcct
        +bool HyperliquidBuilderApproved
        +string AsterUser
        +string AsterSigner
        +EncryptedString AsterPrivateKey
        +string LighterWalletAddr
        +EncryptedString LighterPrivateKey
        +EncryptedString LighterAPIKeyPrivateKey
        +int LighterAPIKeyIndex
        +time.Time CreatedAt
        +time.Time UpdatedAt
    }
    class EncryptedString {
        <<Go type>>
    }
    Exchange --* EncryptedString : contains
```
Sources: [store/exchange.go:19-42]()

### Precision Handling Methods

```mermaid
graph TB
    subgraph "Precision_Logic"[Precision Logic]
        HL_Price["Hyperliquid: 5 Sig Figs<br/>roundPriceToSigfigs()"]
        HL_Qty["Hyperliquid: szDecimals<br/>roundToSzDecimals()"]
        Indodax_Float["Indodax: parseFloat()<br/>Helper for dynamic types"]
    end
    
    subgraph "Entity_Mapping"[Entity Mapping]
        ExchangeStore["ExchangeStore<br/>store/exchange.go"]
        IndodaxTrader["IndodaxTrader<br/>trader/indodax/trader.go"]
        HLTrader["HyperliquidTrader<br/>trader/hyperliquid/trader.go"]
    end

    ExchangeStore -->|Provides Credentials| IndodaxTrader
    ExchangeStore -->|Provides Credentials| HLTrader
    IndodaxTrader --> Indodax_Float
    HLTrader --> HL_Price
    HLTrader --> HL_Qty
```

Sources: [trader/hyperliquid/trader.go:303](), [trader/indodax/trader.go:195-214]()

### Credential Field Mapping in Database

The `exchanges` table stores various encrypted fields tailored to specific exchange needs [store/exchange.go:19-42]():

| Field in `Exchange` Struct | Purpose | Used By |
|----------------------------|---------|---------|
| `APIKey` | Standard API Key | Binance, Bybit, OKX, Bitget, Indodax, Gate, KuCoin, Hyperliquid (as private key) |
| `SecretKey` | Standard Secret Key | Binance, Bybit, OKX, Bitget, Indodax, Gate, KuCoin |
| `Passphrase` | API Passphrase | OKX, Bitget, KuCoin |
| `HyperliquidWalletAddr` | Main Wallet Address | Hyperliquid |
| `AsterUser` | Main Wallet Address | Aster |
| `AsterSigner` | API Wallet Address | Aster |
| `AsterPrivateKey` | API Wallet Private Key | Aster |
| `LighterWalletAddr` | Main Wallet Address | Lighter |
| `LighterPrivateKey` | Wallet Private Key | Lighter |
| `LighterAPIKeyPrivateKey` | API Key Private Key | Lighter |
| `LighterAPIKeyIndex` | API Key Index | Lighter |

Sources: [store/exchange.go:19-42]()

### Account State Monitoring

The frontend monitors exchange connectivity and balance status via the `ConfigStatusGrid` component. The backend API endpoint `/api/v1/exchange_account_states` provides this information, leveraging `probeExchangeAccountState` to check each exchange. [api/exchange_account_state.go:100-109](), [api/exchange_account_state.go:148-223]()

| Status | Meaning | UI Indicator |
|--------|---------|--------------|
| `ok` | Credentials valid, balance fetched | Success green (Balance) |
| `missing_credentials` | Required fields empty | Gold warning (INCOMPLETE) |
| `invalid_credentials` | API rejected authentication | Danger red (INVALID KEYS) |
| `permission_denied` | Key lacks trading permissions | Gold warning (NO PERMISSION) |
| `disabled` | Exchange account is disabled by user | Greyed out (DISABLED) |
| `unavailable` | Connected but no balance fields were returned | Red (UNAVAILABLE) |

Sources: [api/exchange_account_state.go:30-37](), [api/exchange_account_state.go:148-223]()

---

## Troubleshooting Checklist

When configuring an exchange, verify the following based on the specific requirements:

-   **Binance/Bybit**: Ensure "Futures" or "Contract" permissions are enabled on the API key. [docs/getting-started/binance-api.md:16-20](), [docs/getting-started/bybit-api.md:16-20]()
-   **OKX/KuCoin/Bitget**: Verify the `Passphrase` matches what was set during key creation. [docs/getting-started/okx-api.md:22-27]()
-   **Hyperliquid/Aster/Lighter**: Ensure the private key is entered correctly and without the `0x` prefix if specified. NOFX supports secure input via `TwoStageKeyModal`. [docs/getting-started/hyperliquid-agent-wallet.md:49-50](), [docs/getting-started/aster-api-wallet.md:52-52](), [docs/getting-started/lighter-agent-wallet.md:50-50]()
-   **Indodax**: Note that shorting and leverage operations will fail as it is a spot-only exchange. [trader/indodax/trader.go:20-50]()
-   **IP Whitelisting**: If enabled on the exchange, ensure your server's public IP is added to the whitelist. The `ExchangeConfigModal` provides a way to view and copy the server's public IP for exchange whitelisting. [docs/getting-started/binance-api.md:23-29](), [docs/getting-started/bybit-api.md:23-29](), [docs/getting-started/okx-api.md:30-36]()

Sources: [docs/getting-started/binance-api.md:1-64](), [docs/getting-started/bybit-api.md:1-63](), [docs/getting-started/okx-api.md:1-75](), [docs/getting-started/hyperliquid-agent-wallet.md:1-91](), [docs/getting-started/aster-api-wallet.md:1-108](), [docs/getting-started/lighter-agent-wallet.md:1-83](), [trader/indodax/trader.go:20-50]()

---

# Page: Trading Data Schema Reference

# Trading Data Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/formatter.go](kernel/formatter.go)
- [kernel/prompt_builder.go](kernel/prompt_builder.go)
- [kernel/prompt_builder_test.go](kernel/prompt_builder_test.go)
- [kernel/schema.go](kernel/schema.go)
- [market/data.go](market/data.go)
- [market/data_test.go](market/data_test.go)
- [market/types.go](market/types.go)
- [web/src/types/index.ts](web/src/types/index.ts)

</details>



This page documents the **Trading Data Schema** (`kernel/schema.go`), a comprehensive data dictionary that defines all field names, formulas, units, and interpretations for trading metrics. This schema ensures that AI models consistently and accurately understand market data, account states, and position metrics regardless of the language used.

**Scope**: This page covers the static schema definitions and field semantics. For how this data is assembled into prompts, see [6.3.2 Prompt Engineering & Context Building](). For strategy configuration, see [6.2 Strategy Configuration System]().

---

## Purpose and Architecture

The Trading Data Schema serves as the **single source of truth** for all trading metric definitions in NOFX. It addresses a critical challenge in AI trading: ensuring the AI model correctly interprets numerical data without ambiguity.

### Key Objectives

1. **Eliminate Ambiguity**: Define exact formulas and units for every metric.
2. **Bilingual Support**: Provide parallel Chinese/English definitions for global users [kernel/schema.go:23-57]().
3. **AI Comprehension**: Embed schema directly into prompts so AI knows what each number means [kernel/schema.go:407-470]().
4. **Consistency**: Ensure all parts of the system (backend, frontend, AI) use identical definitions.

### Schema Version

Current version: `1.0.0` [kernel/schema.go:11]().

```go
const SchemaVersion = "1.0.0"
```

**Sources**: [kernel/schema.go:1-21]()

---

## Schema Architecture Overview

The following diagram shows how the schema flows from code definitions to AI prompts:

**Diagram: Schema Definition to AI Prompt Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        DataDictionary["DataDictionary (kernel/schema.go)"]
        BilingualFieldDef["BilingualFieldDef Struct"]
        StrategyConfig["StrategyConfig (store/strategy.go)"]
        FormatContextForAI["FormatContextForAI (kernel/formatter.go)"]
        BuildSystemPrompt["BuildSystemPrompt (kernel/prompt_builder.go)"]
        BuildUserPrompt["BuildUserPrompt (kernel/prompt_builder.go)"]
    end
    
    subgraph "Metric Categories"
        AccountMetrics["Account Metrics"]
        TradeMetrics["Trade Metrics"]
        PositionMetrics["Position Metrics"]
        PriceMetrics["Price Metrics"]
        TradingSignals["Trading Signals"]
        RiskMetrics["Risk Metrics"]
        OIMetrics["Open Interest Metrics"]
    end
    
    subgraph "Natural Language Space"
        GetSchemaPrompt["GetSchemaPrompt (kernel/schema.go)"]
        FormattedContextData["Formatted Context Data"]
        SystemPromptOutput["AI System Prompt"]
        UserPromptOutput["AI User Prompt"]
        AIModel["AI Model (DeepSeek/Qwen/Claude)"]
    end
    
    DataDictionary --> BilingualFieldDef
    BilingualFieldDef --> AccountMetrics
    BilingualFieldDef --> TradeMetrics
    BilingualFieldDef --> PositionMetrics
    BilingualFieldDef --> PriceMetrics
    BilingualFieldDef --> TradingSignals
    BilingualFieldDef --> RiskMetrics
    BilingualFieldDef --> OIMetrics
    
    AccountMetrics & TradeMetrics & PositionMetrics & PriceMetrics & TradingSignals & RiskMetrics & OIMetrics --> GetSchemaPrompt
    StrategyConfig -->|Language Setting| GetSchemaPrompt
    GetSchemaPrompt --> FormatContextForAI
    FormatContextForAI --> FormattedContextData
    BuildSystemPrompt --> SystemPromptOutput
    BuildUserPrompt --> FormattedContextData
    FormattedContextData --> UserPromptOutput
    SystemPromptOutput & UserPromptOutput --> AIModel
```

**Sources**: [kernel/schema.go:62-405](), [store/strategy.go:86-106](), [kernel/formatter.go:19-25](), [kernel/prompt_builder.go:25-42]()

---

## BilingualFieldDef Structure

Every metric field is defined using the `BilingualFieldDef` struct, which contains parallel Chinese and English definitions [kernel/schema.go:23-31]().

**Diagram: BilingualFieldDef Components**

```mermaid
graph LR
    subgraph "BilingualFieldDef Struct"
        NameZH["NameZH (Chinese name)"]
        NameEN["NameEN (English name)"]
        Unit["Unit (%, USDT, x, etc.)"]
        FormulaZH["FormulaZH (Chinese formula)"]
        FormulaEN["FormulaEN (English formula)"]
        DescZH["DescZH (Chinese description)"]
        DescEN["DescEN (English description)"]
    end
```

### Language Selection Methods

The struct provides getter methods that return the appropriate language version based on a `Language` parameter [kernel/schema.go:33-57]():

- `GetName(lang Language) string`
- `GetFormula(lang Language) string`
- `GetDesc(lang Language) string`

**Sources**: [kernel/schema.go:23-57]()

---

## Metric Categories

The `DataDictionary` is organized into seven top-level categories [kernel/schema.go:62-405]():

| Category | Key | Field Count | Purpose |
|----------|-----|-------------|---------|
| Account Metrics | `"AccountMetrics"` | 4 | Overall account state (equity, balance, P&L) |
| Trade Metrics | `"TradeMetrics"` | 5 | Completed trade statistics |
| Position Metrics | `"PositionMetrics"` | 6 | Open position status and risk |
| Price Metrics | `"PriceMetrics"` | 4 | Current market prices and funding |
| Trading Signals | `"TradingSignals"` | 7 | Technical indicators (EMA, MACD, RSI, etc.) |
| Risk Metrics | `"RiskMetrics"` | 5 | Risk management indicators |
| Open Interest Metrics | `"OpenInterestMetrics"` | 9 | Market sentiment and flow data |

**Sources**: [kernel/schema.go:62-405]()

---

## Trading Data Fields and Interpretation

This section details the specific fields within each category, including their definitions, formulas, and interpretation guidelines.

### Account Metrics

These metrics provide an overview of the trader's financial health.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Total Equity | USDT | `Available Balance + Unrealized PnL` | Actual account value including all unrealized P&L from positions [kernel/schema.go:66-72](). |
| Available Balance | USDT | `Initial Capital + Realized PnL` | Available funds for opening new positions, excluding used margin [kernel/schema.go:73-79](). |
| Total PnL Percentage | % | `(Total Equity - Initial Capital) / Initial Capital × 100` | Total return since inception, e.g., +15.87% means 15.87% profit [kernel/schema.go:80-86](). |
| Margin Usage Rate | % | `Total Used Margin / Total Equity × 100` | Higher value = higher risk. Safe <30%, Dangerous >70% [kernel/schema.go:87-98](). |

**Interpretation Guidelines**:
- High `Margin Usage Rate` (e.g., >70%) indicates significant risk of liquidation. The AI is instructed to prioritize risk reduction in such scenarios [kernel/formatter.go:125-129]().
- `Total PnL Percentage` reflects overall strategy performance.

**Sources**: [kernel/schema.go:63-99](), [kernel/formatter.go:117-131]()

### Trade Metrics

These metrics describe the performance of closed trades.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Entry Price | USDT | N/A | Average price when opening position [kernel/schema.go:103-108](). |
| Exit Price | USDT | N/A | Average price when closing position [kernel/schema.go:109-114](). |
| Realized PnL | USDT | `(Exit Price - Entry Price) / Entry Price × Leverage × Position Value` | Actual profit/loss of closed trades including fees. Positive=profit, Negative=loss [kernel/schema.go:115-125](). |
| PnL Percentage | % | `(Exit - Entry) / Entry × Leverage × 100` | Return on closed trade, e.g., +6.71% means 6.71% profit [kernel/schema.go:126-132](). |
| Holding Duration | minutes | N/A | Time from open to close. <15min=scalping, 15min-4h=intraday, >4h=swing [kernel/schema.go:133-141](). |

**Interpretation Guidelines**:
- `Holding Duration` helps categorize trade styles (scalping, intraday, swing).
- `Realized PnL` and `PnL Percentage` are key for evaluating individual trade profitability.

**Sources**: [kernel/schema.go:102-142]()

### Position Metrics

These metrics describe the status and risk of currently open positions.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Unrealized PnL Percentage | % | `(Current Price - Entry Price) / Entry Price × Leverage × 100` | Floating P&L of current position, not realized until closed [kernel/schema.go:146-152](). |
| Peak PnL Percentage | % | N/A | Historical max unrealized PnL for this position. Used for take-profit decisions [kernel/schema.go:153-159](). |
| Drawdown from Peak | % | `Current PnL% - Peak PnL%` | Negative = pulling back. E.g., Peak +5%, Current +3%, Drawdown = -2% [kernel/schema.go:160-168](). |
| Leverage | x | N/A | 3x means 1% price move = 3% position PnL. Higher leverage = higher risk [kernel/schema.go:169-175](). |
| Margin Used | USDT | `Position Value / Leverage` | Collateral locked for this position [kernel/schema.go:176-185](). |
| Liquidation Price | USDT | N/A | Price at which the position will be automatically closed due to insufficient margin [kernel/schema.go:186-192](). |

**Interpretation Guidelines**:
- `Unrealized PnL Percentage` and `Drawdown from Peak` are crucial for trailing take-profit decisions [kernel/prompt_builder.go:63-66]().
- `Liquidation Price` is a critical risk indicator.

**Sources**: [kernel/schema.go:145-193](), [kernel/prompt_builder.go:63-66]()

### Price Metrics

These metrics provide current market price information.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Current Price | USDT | N/A | Latest market price of the symbol [kernel/schema.go:197-202](). |
| 1-hour Price Change | % | `((Current Price - Price 1 hour ago) / Price 1 hour ago) × 100` | Percentage change in price over the last hour [kernel/schema.go:203-209](). |
| 4-hour Price Change | % | `((Current Price - Price 4 hours ago) / Price 4 hours ago) × 100` | Percentage change in price over the last 4 hours [kernel/schema.go:210-216](). |
| Funding Rate | % | N/A | Periodic payment to long or short traders based on the difference between perpetual contract prices and spot prices [kernel/schema.go:217-223](). |

**Interpretation Guidelines**:
- Price changes indicate short-term momentum.
- `Funding Rate` can influence carry trade strategies or indicate market sentiment.

**Sources**: [kernel/schema.go:196-224]()

### Trading Signals

These metrics are derived from technical analysis indicators.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| EMA20 | USDT | `Exponential Moving Average over 20 periods` | Short-term trend indicator, reacts quickly to price changes [kernel/schema.go:228-234](). |
| EMA50 | USDT | `Exponential Moving Average over 50 periods` | Medium-term trend indicator, smoother than EMA20 [kernel/schema.go:235-241](). |
| MACD | N/A | `(12-period EMA - 26-period EMA) - 9-period EMA of MACD line` | Momentum indicator showing the relationship between two moving averages of a security’s price [kernel/schema.go:242-248](). |
| RSI7 | N/A | `Relative Strength Index over 7 periods` | Momentum oscillator measuring the speed and change of price movements. 0-100, >70 overbought, <30 oversold [kernel/schema.go:249-256](). |
| RSI14 | N/A | `Relative Strength Index over 14 periods` | Standard RSI period. 0-100, >70 overbought, <30 oversold [kernel/schema.go:257-263](). |
| ATR14 | USDT | `Average True Range over 14 periods` | Volatility indicator, measures market volatility by decomposing the entire range of an asset price for that period [kernel/schema.go:264-270](). |
| Bollinger Bands | USDT | `Middle Band = 20-period SMA; Upper Band = Middle Band + 2 * StdDev; Lower Band = Middle Band - 2 * StdDev` | Volatility channels, price tends to stay within the bands [kernel/schema.go:271-280](). |

**Interpretation Guidelines**:
- EMAs indicate trend direction and strength. Crossovers can signal changes.
- MACD provides momentum and potential trend reversals.
- RSIs identify overbought/oversold conditions.
- ATR measures volatility, useful for stop-loss placement.
- Bollinger Bands indicate price extremes and potential reversals.

**Sources**: [kernel/schema.go:227-281]()

### Risk Metrics

These metrics are used for risk assessment and management.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Profit Factor | N/A | `Total Profit ÷ Total Loss` | >1 means profitable, >1.5 good, >2 excellent [kernel/schema.go:285-291](). |
| Sharpe Ratio | N/A | `(Avg Return - Risk-free Return) ÷ Std Dev of Returns` | >1 good, >2 excellent [kernel/schema.go:292-298](). |
| Win/Loss Ratio | N/A | `Avg Win ÷ Avg Loss` | >1.5 good, >2 excellent [kernel/schema.go:299-305](). |
| Max Drawdown | % | N/A | Largest decline of the equity curve from peak to trough (<20% is low risk) [kernel/schema.go:306-312](). |
| Volatility | % | `Standard Deviation of Price Returns` | Measures the degree of variation of a trading price series over time [kernel/schema.go:313-319](). |

**Interpretation Guidelines**:
- `Profit Factor` and `Sharpe Ratio` are key performance indicators for strategy profitability and risk-adjusted returns.
- `Max Drawdown` is critical for assessing capital preservation. The AI is advised to reduce position size if drawdown is too high [kernel/formatter.go:185-186]().

**Sources**: [kernel/schema.go:284-320](), [kernel/formatter.go:146-162](), [kernel/formatter.go:173-189]()

### Open Interest Metrics

These metrics provide insights into market sentiment and capital flow, particularly for perpetual futures.

| Field Name (EN) | Unit | Formula | Description |
|-----------------|------|---------|-------------|
| Latest OI | USDT | N/A | Current total value of all open positions for a symbol [kernel/schema.go:324-330](). |
| 1-hour OI Change | % | `((Latest OI - OI 1 hour ago) / OI 1 hour ago) × 100` | Percentage change in Open Interest over the last hour [kernel/schema.go:331-337](). |
| 4-hour OI Change | % | `((Latest OI - OI 4 hours ago) / OI 4 hours ago) × 100` | Percentage change in Open Interest over the last 4 hours [kernel/schema.go:338-344](). |
| OI Ranking | N/A | N/A | Ranking of the symbol's Open Interest among all symbols [kernel/schema.go:345-351](). |
| OI Ranking Change | N/A | N/A | Change in OI ranking over a period [kernel/schema.go:352-358](). |
| OI Price Correlation | N/A | N/A | Correlation between Open Interest and Price changes [kernel/schema.go:359-365](). |
| OI Volume Ratio | N/A | N/A | Ratio of Open Interest to Trading Volume [kernel/schema.go:366-372](). |
| OI Funding Rate | % | N/A | Funding rate associated with Open Interest [kernel/schema.go:373-379](). |
| OI Liquidation Heatmap | N/A | N/A | Visual representation of potential liquidation clusters [kernel/schema.go:380-386](). |

**Interpretation Guidelines**:
- `OI Change` combined with price action is a key indicator for trend authenticity [kernel/prompt_builder.go:67-71]().
    - OI up + price up = strong bullish trend.
    - OI down + price up = short covering (possible reversal).
- `OI Ranking` and `OI Ranking Change` can highlight symbols gaining or losing institutional interest.

**Sources**: [kernel/schema.go:323-387](), [kernel/prompt_builder.go:67-71]()

---

## Strategy Data Limits & Token Control

To prevent "token explosion" in AI requests, the system enforces hard limits on the amount of trading data sent to the AI [store/strategy.go:13-20]().

```go
const (
	MaxCandidateCoins = 10
	MaxPositions      = 3
	MaxTimeframes     = 4
	MinKlineCount     = 10
	MaxKlineCount     = 30
)
```

### ClampLimits Logic
The `StrategyConfig.ClampLimits()` function ensures that user-defined strategies do not exceed these safety boundaries before being sent to the AI engine [store/strategy.go:23-61]().

**Sources**: [store/strategy.go:13-61](), [docs/token-estimation.zh-CN.md:111-137]()

---

## Position & Trade Data Logic

The backend uses `PositionBuilder` to handle the lifecycle of trading data, including FIFO matching and partial closes [store/position_builder.go:11-18]().

### Precision Handling
For small-cap assets (e.g., meme coins), the system uses `adaptivePriceRound` to preserve meaningful precision based on magnitude, ranging from 6 to 15 decimal places [store/position.go:16-48]().

**Diagram: Position Data Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        TradeSync["ProcessTrade (store/position_builder.go)"]
        PB["PositionBuilder"]
        PStore["PositionStore (store/position.go)"]
        T_Pos["TraderPosition Struct"]
    end

    subgraph "Logic Operations"
        FIFO["FIFO Matching"]
        AvgPrice["Weighted Average Price"]
        AdaptiveRound["adaptivePriceRound"]
    end

    TradeSync --> PB
    PB --> FIFO
    PB --> AvgPrice
    AvgPrice --> AdaptiveRound
    AdaptiveRound --> PStore
    PStore --> T_Pos
```

### Key Position Fields [store/position.go:97-121]()
- `EntryPrice`: Weighted average of all opening fills.
- `ExitPrice`: Weighted average of all closing fills.
- `RealizedPnL`: Calculated as `(price - entry) * quantity` for Longs [store/position_builder.go:118-127]().
- `EntryTime` / `ExitTime`: Unix milliseconds UTC [store/position.go:109-112]().

**Sources**: [store/position.go:16-121](), [store/position_builder.go:11-175]()

---

## Strategy Configuration Schema

The `StrategyConfig` struct defines how the trading data collection is configured [store/strategy.go:86-106]().

### Coin Source Selection [store/strategy.go:155-181]()
- `source_type`: "static", "ai500", "oi_top", "oi_low", "mixed", or "vergex_signal" [trader/auto_trader_force.go:37]().
- `static_coins`: User-defined list (clamped to 10).
- `excluded_coins`: Global filter to avoid specific assets.

### Indicator Configuration [store/strategy.go:184-230]()
- `klines`: Defines primary and secondary timeframes (e.g., 15m, 1h, 4h).
- `enable_quant_data`: Toggles advanced NofxOS data (Netflow, OI ranking).

**Sources**: [store/strategy.go:86-230](), [trader/auto_trader_force.go:33-47]()

---

## AI Interpretation Guidelines

The system enforces specific AI interpretation logic to ensure stability:

### Trade Throttling & Noise Band
The `AutoTrader` implements a noise band to prevent high-frequency churn caused by small price fluctuations.
- **Noise Band**: -4.0% to +6.0% PnL [trader/auto_trader_throttle.go:30-31]().
- **Min Hold Duration**: 4 hours [trader/auto_trader_throttle.go:18]().
- **Re-entry Cooldown**: 3 hours after a close [trader/auto_trader_throttle.go:20]().

### Forced Coverage (Autopilot)
For strategies using `vergex_signal`, the system deterministicly tops up the book to maintain a balanced long/short exposure if the signal score exceeds `0.4` [trader/auto_trader_force.go:17-33]().

**Sources**: [trader/auto_trader_throttle.go:12-32](), [trader/auto_trader_force.go:10-33]()

---

## AI Prompt Integration

### GetDataDictionaryString Function
This function generates the formatted text block used to "teach" the AI model the definitions of the data it is about to analyze [kernel/schema.go:407-470]().

**Example Schema Output**:
```text
--- Account Metrics ---
Total Equity (USDT): Available Balance + Unrealized PnL
  → Actual account value including all unrealized P&L from positions
...
```

### Token Estimation Formula
The system provides a token estimation utility to predict the cost of a data snapshot.
`Total = (staticTokens + N × perCoinTokens) × 1.15` [docs/token-estimation.zh-CN.md:18-28]().

**Sources**: [kernel/schema.go:407-470](), [docs/token-estimation.zh-CN.md:18-60]()

---

## Frontend Data Representation

The frontend components map these schema fields to visual components.

- **TraderDashboardPage**: Displays real-time `TraderPosition` and `DecisionRecord` data [web/src/pages/TraderDashboardPage.tsx:139-176]().
- **PositionHistory**: Visualizes `HistoricalPosition` and `TraderStats` including win rates and profit factors [web/src/components/trader/PositionHistory.tsx:9-13]().
- **StatCard**: Displays specific metrics like Win Rate and Sharpe Ratio with tooltips for their formulas [web/src/components/trader/PositionHistory.tsx:52-70]().

**Sources**: [web/src/pages/TraderDashboardPage.tsx:139-176](), [web/src/components/trader/PositionHistory.tsx:1-108]()

---

# Page: Glossary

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