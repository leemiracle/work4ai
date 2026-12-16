<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.pylint.rc](.pylint.rc)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [frontend/app/auto-imports.d.ts](frontend/app/auto-imports.d.ts)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/app/src/i18n.ts](frontend/app/src/i18n.ts)
- [frontend/app/src/main.css](frontend/app/src/main.css)
- [frontend/app/vite.config.ts](frontend/app/vite.config.ts)
- [frontend/common/package.json](frontend/common/package.json)
- [frontend/dev-proxy/package.json](frontend/dev-proxy/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/pnpm-workspace.yaml](frontend/pnpm-workspace.yaml)
- [package.py](package.py)
- [pyproject.toml](pyproject.toml)
- [rotkehlchen.spec](rotkehlchen.spec)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/chain/ethereum/modules/aave/common.py](rotkehlchen/chain/ethereum/modules/aave/common.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/conftest.py](rotkehlchen/tests/conftest.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/fixtures/pylint.py](rotkehlchen/tests/fixtures/pylint.py)
- [rotkehlchen/tests/pylint/test_lognokwargs.py](rotkehlchen/tests/pylint/test_lognokwargs.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/profiling/__init__.py](tools/profiling/__init__.py)
- [tools/profiling/graph.py](tools/profiling/graph.py)
- [tools/profiling/sampler.py](tools/profiling/sampler.py)
- [tools/profiling/timer.py](tools/profiling/timer.py)
- [tools/profiling/trace.py](tools/profiling/trace.py)
- [tools/pylint/__init__.py](tools/pylint/__init__.py)
- [tools/pylint/log_checker.py](tools/pylint/log_checker.py)
- [tools/pylint/not_checker.py](tools/pylint/not_checker.py)
- [uv.lock](uv.lock)

</details>



Rotki is a privacy-focused cryptocurrency portfolio tracker and accounting application. It enables users to track assets across exchanges and blockchains, decode transaction history, calculate profit/loss (PnL), and generate tax reports. The application runs locally on the user's machine with all sensitive data encrypted using SQLCipher.

The codebase consists of a Python backend (`Rotkehlchen` class in [rotkehlchen/rotkehlchen.py:145-700](), `RestAPI` in [rotkehlchen/api/rest.py:434-700]()) and a Vue.js 3 frontend ([frontend/app/src/App.vue]()). Communication occurs via a Flask-based REST API ([rotkehlchen/api/server.py:1-300]()) and WebSocket connections via `RotkiNotifier` ([rotkehlchen/rotkehlchen.py:15-16]()).

**Core capabilities:**
- Track balances across 20+ exchanges (via `ExchangeManager` [rotkehlchen/exchanges/manager.py]()) and multiple blockchains (via `ChainsAggregator` [rotkehlchen/chain/aggregator.py]()).
- Query and decode EVM transactions using `EVMTransactionDecoder`.
- Calculate PnL via `Accountant` [rotkehlchen/accounting/accountant.py:13-13]() with multiple cost basis methods (FIFO, LIFO, HIFO, ACB).
- Generate tax reports with event categorization in `DBAccountingReports` [rotkehlchen/db/reports.py]().
- Resolve assets via `AssetResolver` [rotkehlchen/assets/resolver.py:62-62]() and prices via `Inquirer` [rotkehlchen/inquirer.py:106-106]().
- Premium cloud sync via `PremiumSyncManager` [rotkehlchen/premium/sync.py:115-115]().
- Model Context Protocol (MCP) support for AI assistant integration [rotkehlchen/api/session_token.py:47-48]().

## System Architecture

Rotki follows a layered architecture with clear separation between frontend presentation, API gateway, core application logic, data acquisition, processing, and persistence layers.

### High-Level Architecture: Layered System

```mermaid
graph TB
    subgraph "Frontend_Layer"
        VueApp["App.vue<br/>frontend/app/src/App.vue"]
        PiniaStores["Pinia Stores<br/>frontend/app/src/stores/"]
    end
    
    subgraph "API_Gateway_Layer"
        RestAPI["RestAPI class<br/>rotkehlchen/api/rest.py"]
        FlaskServer["Flask Server<br/>rotkehlchen/api/server.py"]
        Uvicorn["Uvicorn (ASGI)<br/>rotkehlchen/api/asgi.py"]
    end
    
    subgraph "Core_Application_Layer"
        Rotkehlchen["Rotkehlchen class<br/>rotkehlchen/rotkehlchen.py"]
        TaskManager["TaskManager<br/>rotkehlchen/tasks/manager.py"]
        PremiumSync["PremiumSyncManager<br/>rotkehlchen/premium/sync.py"]
        DataHandler["DataHandler<br/>rotkehlchen/data_handler.py"]
    end
    
    subgraph "Data_Acquisition_Layer"
        ExchangeManager["ExchangeManager<br/>rotkehlchen/exchanges/manager.py"]
        ChainsAggregator["ChainsAggregator<br/>rotkehlchen/chain/aggregator.py"]
        Inquirer["Inquirer singleton<br/>rotkehlchen/inquirer.py"]
    end
    
    subgraph "Data_Management_Layer"
        DBHandler["DBHandler<br/>rotkehlchen/db/dbhandler.py"]
        GlobalDBHandler["GlobalDBHandler<br/>rotkehlchen/globaldb/handler.py"]
        AssetResolver["AssetResolver singleton<br/>rotkehlchen/assets/resolver.py"]
    end
    
    VueApp -->|"HTTP/WS"| RestAPI
    RestAPI -->|"instantiates"| Rotkehlchen
    FlaskServer -->|"routes to"| RestAPI
    Uvicorn -->|"serves"| FlaskServer
    
    Rotkehlchen -->|"owns"| TaskManager
    Rotkehlchen -->|"owns"| DataHandler
    DataHandler -->|"owns"| DBHandler
    
    TaskManager -->|"schedules"| ExchangeManager
    TaskManager -->|"schedules"| ChainsAggregator
    
    DBHandler -->|"manages"| UserDB[("rotkehlchen.db<br/>SQLCipher")]
    GlobalDBHandler -->|"manages"| GlobalDB[("global.db<br/>SQLite")]
    AssetResolver -->|"queries"| GlobalDBHandler
```

**Architecture Overview:**
- **Frontend Layer**: Vue.js 3 SPA with Pinia state management [frontend/app/package.json:73-83]().
- **API Gateway**: `RestAPI` class [rotkehlchen/api/rest.py:434-526]() handles HTTP endpoints, request validation, and task spawning.
- **Core Application**: `Rotkehlchen` class [rotkehlchen/rotkehlchen.py:145-450]() is the main orchestrator, managing user sessions and coordinating subsystems.
- **Data Acquisition**: Parallel fetching via `ExchangeManager` [rotkehlchen/rotkehlchen.py:83-83]() and `ChainsAggregator` [rotkehlchen/rotkehlchen.py:23-23]().
- **Data Management**: Dual-database architecture with `DBHandler` [rotkehlchen/db/dbhandler.py:36-36]() for encrypted user data and `GlobalDBHandler` [rotkehlchen/globaldb/handler.py:152-152]() for shared asset metadata.

Sources:
- [rotkehlchen/rotkehlchen.py:145-450]()
- [rotkehlchen/api/rest.py:434-526]()
- [rotkehlchen/api/server.py:1-300]()
- [rotkehlchen/db/dbhandler.py:36-178]()
- [rotkehlchen/globaldb/handler.py:152-160]()

## Core Systems Overview

Rotki's functionality is organized into several major subsystems:

| System | Primary Classes/Modules | Purpose |
|--------|------------------------|---------|
| **Asset Management** | `Asset`, `AssetResolver`, `EvmToken` | Canonical asset identification across chains [rotkehlchen/assets/asset.py:54-62]() |
| **Price Infrastructure** | `Inquirer`, `PriceHistorian` | Multi-oracle price discovery and caching [rotkehlchen/inquirer.py:106-106]() |
| **Exchange Integration** | `ExchangeManager`, `ExchangeInterface` | CEX API connections and history fetching [rotkehlchen/exchanges/manager.py:83-83]() |
| **Blockchain Querying** | `ChainsAggregator`, `ChainManager` | Multi-chain balance and transaction fetching [rotkehlchen/chain/aggregator.py:23-23]() |
| **Accounting/PnL** | `Accountant`, `AccountingPot` | Realized PnL and cost basis tracking [rotkehlchen/accounting/accountant.py:13-13]() |
| **Database Layer** | `DBHandler`, `GlobalDBHandler` | Encrypted storage and asset metadata [rotkehlchen/db/dbhandler.py:36-36]() |
| **Task Scheduling** | `TaskManager`, `Task` | Background jobs and async processing [rotkehlchen/tasks/manager.py:116-116]() |
| **MCP Server** | `mcp` package integration | AI assistant tool exposure [pyproject.toml:74-74]() |

Sources:
- [rotkehlchen/rotkehlchen.py:13-142]()
- [rotkehlchen/api/rest.py:31-62]()
- [rotkehlchen/db/dbhandler.py:15-168]()

## Technology Stack

**Backend (Python 3.14):**
- **Web Framework**: Flask [pyproject.toml:47-47]() and Uvicorn [pyproject.toml:52-52]().
- **Database**: SQLCipher (via `rotki-pysqlcipher3` [pyproject.toml:25-25]()) and SQLite.
- **Blockchain**: `web3` [pyproject.toml:22-22](), `eth-account` [pyproject.toml:75-75](), and `substrate-interface` [pyproject.toml:32-32]().
- **Concurrency**: Greenlet-based async via `gevent` and `TaskManager` [rotkehlchen/rotkehlchen.py:61-61]().
- **Dependency Management**: `uv` [pyproject.toml:164-164]().

**Frontend (Vue.js 3):**
- **Framework**: Vue 3.5 [frontend/app/package.json:80-80]().
- **State**: Pinia [frontend/app/package.json:73-73]().
- **Build**: Vite [frontend/app/package.json:126-126]() and pnpm [frontend/pnpm-lock.yaml:1-1]().
- **Communication**: `ofetch` [frontend/app/package.json:72-72]() and `ws` [frontend/app/package.json:84-84]().

Sources:
- [pyproject.toml:21-76]()
- [frontend/app/package.json:50-86]()

## Request Flow and Async Patterns

Rotki uses asynchronous task execution for long-running operations to prevent HTTP timeouts.

### Asynchronous Request Flow

```mermaid
sequenceDiagram
    participant Frontend as Vue 3 Client
    participant RestAPI as rest.py:RestAPI
    participant TaskMgr as manager.py:TaskManager
    participant Worker as Greenlet Task
    participant Notifier as notifier.py:RotkiNotifier

    Frontend->>RestAPI: POST /api/1/history/process (async_query=true)
    RestAPI->>TaskMgr: spawn_task(task_name, func)
    TaskMgr->>Worker: gevent.spawn(func)
    RestAPI-->>Frontend: 200 OK {result: {task_id: 42}}
    
    loop Progress Updates
        Worker->>Notifier: broadcast_message(WSMessageType.PROGRESS)
        Notifier-->>Frontend: WebSocket: ProgressUpdate
    end
    
    Worker->>RestAPI: Store result in task_results[42]
    Frontend->>RestAPI: GET /api/1/tasks/outcome?task_id=42
    RestAPI-->>Frontend: 200 OK {result: outcome_data}
```

**Key async patterns:**
- **Async Queries**: Endpoints accepting `async_query: true` return a `task_id` immediately [docs/api.rst:42-52]().
- **Task Management**: `TaskManager` handles concurrent greenlets [rotkehlchen/tasks/manager.py:116-116]().
- **Result Caching**: `RestAPI` maintains a `task_results` dictionary for retrieval [rotkehlchen/api/rest.py:447-447]().

Sources:
- [rotkehlchen/api/rest.py:434-526]()
- [docs/api.rst:42-52]()

## Database Architecture: Dual-Database System

Rotki uses a dual-database architecture separating user-specific encrypted data from shared global asset metadata.

### Database Structure and Mappings

```mermaid
graph TB
    subgraph "User_Database_Encrypted"
        UserDB[("rotkehlchen.db<br/>SQLCipher")]
        DBH["DBHandler<br/>rotkehlchen/db/dbhandler.py"]
        DBH --> UserDB
        UserDB --- T1["blockchain_accounts"]
        UserDB --- T2["history_events"]
        UserDB --- T3["settings"]
    end
    
    subgraph "Global_Database_Shared"
        GlobalDB[("global.db<br/>SQLite")]
        GDBH["GlobalDBHandler<br/>rotkehlchen/globaldb/handler.py"]
        GDBH --> GlobalDB
        GlobalDB --- G1["assets"]
        GlobalDB --- G2["price_history"]
        GlobalDB --- G3["location_asset_mappings"]
    end
    
    DBH -->|"syncs assets"| GDBH
    AssetResolver["AssetResolver<br/>rotkehlchen/assets/resolver.py"] --> GDBH
```

**User Database (`DBHandler`):**
- **Encryption**: Uses SQLCipher with AES-256. Unlocked via `unlock_database` [rotkehlchen/db/utils.py:105-105]().
- **Tables**: Includes `blockchain_accounts`, `history_events`, `settings`, and `manually_tracked_balances` [rotkehlchen/tests/db/test_db.py:146-224]().
- **Migrations**: Managed by `DBUpgradeManager` using `UPGRADES_LIST` [rotkehlchen/db/upgrade_manager.py:40-44]().

**Global Database (`GlobalDBHandler`):**
- **Purpose**: Stores non-sensitive asset metadata, price history, and exchange symbol mappings [rotkehlchen/db/dbhandler.py:152-152]().
- **Updates**: `AssetsUpdater` fetches new asset data from remote sources [rotkehlchen/rotkehlchen.py:98-98]().

Sources:
- [rotkehlchen/db/dbhandler.py:36-182]()
- [rotkehlchen/globaldb/handler.py:152-160]()
- [rotkehlchen/tests/db/test_db.py:146-224]()
- [rotkehlchen/db/upgrade_manager.py:40-44]()

---

