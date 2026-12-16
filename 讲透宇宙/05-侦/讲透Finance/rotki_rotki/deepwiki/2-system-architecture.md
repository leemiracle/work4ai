<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.dockerignore](.dockerignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [_typos.toml](_typos.toml)
- [colibri/Cargo.toml](colibri/Cargo.toml)
- [colibri/src/api.rs](colibri/src/api.rs)
- [colibri/src/api/assets.rs](colibri/src/api/assets.rs)
- [colibri/src/api/database.rs](colibri/src/api/database.rs)
- [colibri/src/api/globaldb_endpoints/assets_collections.rs](colibri/src/api/globaldb_endpoints/assets_collections.rs)
- [colibri/src/api/globaldb_endpoints/mod.rs](colibri/src/api/globaldb_endpoints/mod.rs)
- [colibri/src/api/icons.rs](colibri/src/api/icons.rs)
- [colibri/src/api/prices.rs](colibri/src/api/prices.rs)
- [colibri/src/api/schemas/assets.rs](colibri/src/api/schemas/assets.rs)
- [colibri/src/api/schemas/mod.rs](colibri/src/api/schemas/mod.rs)
- [colibri/src/api/schemas/prices.rs](colibri/src/api/schemas/prices.rs)
- [colibri/src/args.rs](colibri/src/args.rs)
- [colibri/src/blockchain/mod.rs](colibri/src/blockchain/mod.rs)
- [colibri/src/blockchain/node_inquirer.rs](colibri/src/blockchain/node_inquirer.rs)
- [colibri/src/blockchain/types.rs](colibri/src/blockchain/types.rs)
- [colibri/src/blockchain/utils.rs](colibri/src/blockchain/utils.rs)
- [colibri/src/coingecko.rs](colibri/src/coingecko.rs)
- [colibri/src/database/mod.rs](colibri/src/database/mod.rs)
- [colibri/src/database/sql_utils.rs](colibri/src/database/sql_utils.rs)
- [colibri/src/database/user_db.rs](colibri/src/database/user_db.rs)
- [colibri/src/globaldb/assets.rs](colibri/src/globaldb/assets.rs)
- [colibri/src/globaldb/handler.rs](colibri/src/globaldb/handler.rs)
- [colibri/src/globaldb/mod.rs](colibri/src/globaldb/mod.rs)
- [colibri/src/icons.rs](colibri/src/icons.rs)
- [colibri/src/main.rs](colibri/src/main.rs)
- [colibri/src/session.rs](colibri/src/session.rs)
- [colibri/src/types.rs](colibri/src/types.rs)
- [crates/starling-core/src/config.rs](crates/starling-core/src/config.rs)
- [crates/starling-core/src/control/controller.rs](crates/starling-core/src/control/controller.rs)
- [crates/starling-core/src/control/mod.rs](crates/starling-core/src/control/mod.rs)
- [crates/starling-core/src/control/protocol.rs](crates/starling-core/src/control/protocol.rs)
- [crates/starling-core/src/error.rs](crates/starling-core/src/error.rs)
- [crates/starling-core/src/lib.rs](crates/starling-core/src/lib.rs)
- [crates/starling-core/src/lifecycle.rs](crates/starling-core/src/lifecycle.rs)
- [crates/starling-core/src/process.rs](crates/starling-core/src/process.rs)
- [crates/starling-core/tests/posix_lifecycle.rs](crates/starling-core/tests/posix_lifecycle.rs)
- [crates/starling-proxy/src/control.rs](crates/starling-proxy/src/control.rs)
- [crates/starling-proxy/src/lib.rs](crates/starling-proxy/src/lib.rs)
- [crates/starling/src/app_config.rs](crates/starling/src/app_config.rs)
- [crates/starling/src/control/jsonrpc.rs](crates/starling/src/control/jsonrpc.rs)
- [crates/starling/src/control/uds.rs](crates/starling/src/control/uds.rs)
- [crates/starling/src/main.rs](crates/starling/src/main.rs)
- [crates/starling/src/privsep.rs](crates/starling/src/privsep.rs)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [frontend/app/auto-imports.d.ts](frontend/app/auto-imports.d.ts)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/app/scripts/get-protocols.ts](frontend/app/scripts/get-protocols.ts)
- [frontend/app/src/i18n.ts](frontend/app/src/i18n.ts)
- [frontend/app/src/main.css](frontend/app/src/main.css)
- [frontend/app/vite.config.ts](frontend/app/vite.config.ts)
- [frontend/common/package.json](frontend/common/package.json)
- [frontend/dev-proxy/package.json](frontend/dev-proxy/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/pnpm-workspace.yaml](frontend/pnpm-workspace.yaml)
- [package.py](package.py)
- [packaging/docker/README.md](packaging/docker/README.md)
- [pyproject.toml](pyproject.toml)
- [rotkehlchen.spec](rotkehlchen.spec)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/session_store.py](rotkehlchen/api/session_store.py)
- [rotkehlchen/api/session_token.py](rotkehlchen/api/session_token.py)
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
- [rotkehlchen/mcp/auth.py](rotkehlchen/mcp/auth.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/api/test_user_authenticate.py](rotkehlchen/tests/api/test_user_authenticate.py)
- [rotkehlchen/tests/conftest.py](rotkehlchen/tests/conftest.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/mcp/test_auth.py](rotkehlchen/tests/mcp/test_auth.py)
- [rotkehlchen/tests/unit/test_session_store.py](rotkehlchen/tests/unit/test_session_store.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of Rotki's system architecture, explaining the main components and their interactions. It covers the high-level design of Rotki, its core systems, and how different parts of the application communicate with each other. For specific details about the backend and frontend architecture, see [Backend Architecture](#2.1) and [Frontend Architecture](#2.2), respectively.

## Overview

Rotki implements a client-server architecture with three primary layers:

1.  **Frontend Layer**: Vue.js 3 SPA with Electron desktop app ([frontend/app/package.json:1-133]()) or web browser client, communicating via HTTP REST API and WebSocket.
2.  **API & Backend Services Layer**: Flask REST API ([rotkehlchen/api/rest.py:434-448]()) routing to `Rotkehlchen` core orchestrator, with `TaskManager` for background operations and `Colibri` Rust service for high-performance price and asset queries.
3.  **Data Management Layer**: Three SQLite databases managed by `DBHandler` and `GlobalDBHandler` - encrypted user database (`rotkehlchen.db`), shared global database (`global.db`), and transient cache database (`rotkehlchen_transient.db`).

The architecture emphasizes privacy through encrypted local storage and modularity through clear manager interfaces. External integrations (exchanges, blockchains, price oracles) are abstracted through specialized managers (`ExchangeManager`, `ChainsAggregator`, `Inquirer`), keeping the core logic independent of specific implementations.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        ElectronApp["Electron Desktop App<br/>Vue 3 + Vite + Pinia"]
        WebBrowser["Web Browser Client<br/>Vue 3 SPA"]
    end
    
    subgraph APIBackend["API & Backend Services Layer"]
        RestAPI["Flask REST API<br/>rotkehlchen/api/rest.py<br/>RestAPI class"]
        Rotkehlchen["Rotkehlchen Core<br/>rotkehlchen/rotkehlchen.py<br/>Main orchestrator"]
        TaskManager["Task Manager<br/>rotkehlchen/tasks/manager.py<br/>Background operations"]
        Colibri["Colibri Service<br/>Rust - Asset & Price API<br/>colibri/src/main.rs"]
        Starling["Starling Supervisor<br/>Rust - Process lifecycle<br/>crates/starling/src/main.rs"]
    end
    
    subgraph DataManagement["Data Management Layer"]
        UserDB[("User Database<br/>rotkehlchen.db<br/>SQLCipher encrypted")]
        GlobalDB[("Global Database<br/>global.db<br/>Asset definitions")]
        TransientDB[("Transient Database<br/>rotkehlchen_transient.db<br/>Cache layer")]
        DBHandler["DBHandler<br/>rotkehlchen/db/dbhandler.py"]
        GlobalDBHandler["GlobalDBHandler<br/>rotkehlchen/globaldb/handler.py"]
    end
    
    subgraph IntegrationLayer["Integration Layer"]
        ExchangeManager["ExchangeManager<br/>rotkehlchen/exchanges/manager.py<br/>20+ exchanges"]
        ChainAggregator["ChainsAggregator<br/>rotkehlchen/chain/aggregator.py<br/>Multi-chain support"]
        PriceOracles["Inquirer<br/>rotkehlchen/inquirer.py<br/>Price oracle system"]
    end
    
    subgraph ExternalServices["External Services"]
        Exchanges["Exchange APIs<br/>Kraken, Binance, etc."]
        Blockchains["Blockchain Nodes<br/>Etherscan, RPCs"]
        PriceAPIs["Price APIs<br/>Cryptocompare, Coingecko"]
        PremiumServer["Rotki Premium Server<br/>Sync & Auth"]
    end
    
    ElectronApp --> RestAPI
    WebBrowser --> RestAPI
    
    RestAPI --> Rotkehlchen
    Rotkehlchen --> Colibri
    Rotkehlchen --> TaskManager
    Starling --> Rotkehlchen
    Starling --> Colibri
    
    Rotkehlchen --> DBHandler
    DBHandler --> UserDB
    DBHandler --> TransientDB
    Rotkehlchen --> GlobalDBHandler
    GlobalDBHandler --> GlobalDB
    Colibri --> GlobalDB
    
    Rotkehlchen --> ExchangeManager
    Rotkehlchen --> ChainAggregator
    Rotkehlchen --> PriceOracles
    
    ExchangeManager --> Exchanges
    ChainAggregator --> Blockchains
    PriceOracles --> PriceAPIs
    TaskManager --> PremiumServer
```

Sources: [rotkehlchen/rotkehlchen.py:145-222](), [rotkehlchen/api/rest.py:434-448](), [rotkehlchen/api/server.py:1-203](), [rotkehlchen/db/dbhandler.py:181-230](), [rotkehlchen/globaldb/handler.py:28-186](), [frontend/app/package.json:1-133](), [colibri/src/main.rs:1-50](), [crates/starling/src/main.rs:1-30]()

## Main Components

### Backend Core (Rotkehlchen Class)

The `Rotkehlchen` class ([rotkehlchen/rotkehlchen.py:144-221]()) is the main application orchestrator. It initializes singletons (`Inquirer`, `GlobalDBHandler`), manages user sessions via `unlock_user`, and coordinates between data acquisition, processing, and storage layers.

### Rotkehlchen Core Class Structure

```mermaid
classDiagram
    class Rotkehlchen {
        +data_dir: Path
        +premium: Premium | None
        +user_is_logged_in: bool
        +data: DataHandler
        +chains_aggregator: ChainsAggregator
        +exchange_manager: ExchangeManager
        +task_manager: TaskManager
        +accountant: Accountant
        +rotki_notifier: RotkiNotifier
        +unlock_user(user, password, create_new, sync_approval, premium_credentials)
        +start() gevent.Greenlet
        +query_balances(requested_save_data, save_despite_errors, ignore_cache)
        +shutdown()
    }
    
    class DataHandler {
        +db: DBHandler
        +unlock(username, password, create_new, initial_settings, resume_from_backup)
        +logout()
    }
    
    class DBHandler {
        +conn: DBConnection
        +conn_transient: DBConnection
        +user_write() Iterator[DBCursor]
        +get_blockchain_accounts(cursor) BlockchainAccounts
        +change_password(new_password) bool
    }
    
    class MessagesAggregator {
        +add_error(msg)
        +add_warning(msg)
    }
    
    Rotkehlchen --> DataHandler
    Rotkehlchen --> MessagesAggregator
    Rotkehlchen --> ExchangeManager
    Rotkehlchen --> ChainsAggregator
    DataHandler --> DBHandler
```

Sources: [rotkehlchen/rotkehlchen.py:144-221](), [rotkehlchen/data_handler.py:19-205](), [rotkehlchen/db/dbhandler.py:180-228](), [rotkehlchen/user_messages.py:1-50]()

### REST API Layer

The REST API ([rotkehlchen/api/rest.py:432-524]()) implements Flask-based endpoints with async task support via greenlets. The `RestAPI` class handles request routing, task tracking, and response formatting, while `APIServer` manages the lifecycle of the `uvicorn` server serving the ASGI application ([rotkehlchen/api/server.py:9-203]()).

### REST API Implementation Structure

```mermaid
classDiagram
    class RestAPI {
        +rotkehlchen: Rotkehlchen
        +task_results: dict[int, Any]
        +_query_async(command, **kwargs) Response
        +query_all_balances(save_data, ignore_errors, ignore_cache)
    }
    
    class APIServer {
        +rest_api: RestAPI
        +flask_app: Flask
        +ws_notifier: RotkiNotifier
        +start(host, port)
    }
    
    class BaseMethodView {
        <<MethodView>>
        +rest_api: RestAPI
    }
    
    class AllBalancesResource {
        +get(save_data, async_query, ignore_errors, ignore_cache) Response
    }
    
    APIServer --> RestAPI
    APIServer --> Flask
    BaseMethodView --> RestAPI
    AllBalancesResource --|> BaseMethodView
```

**Decorator Pattern for Async Endpoints**: The `@async_api_call()` decorator ([rotkehlchen/api/rest.py:380-406]()) enables endpoints to return immediately with a `task_id` when `async_query=True`, spawning a greenlet to execute the work. The `@require_loggedin_user()` decorator ensures endpoints check `rotkehlchen.user_is_logged_in` before execution ([rotkehlchen/api/v1/resources.py:420-435]()).

Sources: [rotkehlchen/api/rest.py:432-524](), [rotkehlchen/api/server.py:22-203](), [rotkehlchen/api/v1/resources.py:420-511]()

### Database Architecture

Rotki maintains three SQLite databases with distinct purposes:

| Database | Handler Class | File Location | Encryption | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **User DB** | `DBHandler` | `<user_dir>/rotkehlchen.db` | SQLCipher (AES-256) | User settings, accounts, balances, transactions, history events |
| **Global DB** | `GlobalDBHandler` | `global_data/global.db` | None (shared) | Asset definitions, price cache, location mappings |
| **Transient DB** | `DBHandler` | `<user_dir>/rotkehlchen_transient.db` | SQLCipher | Temporary transaction mappings, session cache |

The dual-database pattern separates mutable user data (encrypted) from immutable global asset definitions (shared).

### Database Layer Architecture

```mermaid
graph TB
    subgraph DBHandlers["Database Handler Classes"]
        DBHandler["DBHandler<br/>db/dbhandler.py"]
        GlobalDBHandler["GlobalDBHandler<br/>globaldb/handler.py"]
        DBConnection["DBConnection<br/>db/drivers/sqlite.py"]
    end
    
    subgraph UserDBTables["User DB Tables (rotkehlchen.db)"]
        SettingsTable["settings"]
        BlockchainAccountsTable["blockchain_accounts"]
        HistoryEventsTable["history_events"]
        TimedBalancesTable["timed_balances"]
    end
    
    subgraph GlobalDBTables["Global DB Tables (global.db)"]
        AssetsTable["assets"]
        EvmTokensTable["evm_tokens"]
        PriceHistoryTable["price_history"]
    end
    
    DBHandler -->|conn| UserDBTables
    GlobalDBHandler -->|conn| GlobalDBTables
    DBHandler --> DBConnection
    GlobalDBHandler --> DBConnection
```

Sources: [rotkehlchen/db/dbhandler.py:181-230](), [rotkehlchen/globaldb/handler.py:28-186](), [rotkehlchen/db/schema.py:1-1015]()

### Task Management and Concurrency

Rotki uses gevent greenlets for lightweight cooperative concurrency. The `TaskManager` ([rotkehlchen/tasks/manager.py:67-244]()) schedules periodic background tasks like EVM transaction queries and balance snapshots.

**Periodic Tasks**:
- `_maybe_query_evm_transactions()`: Fetches new EVM transactions every hour.
- `_maybe_update_snapshot_balances()`: Saves balance snapshots based on user settings.
- `query_missing_prices()`: Fetches missing historical prices from oracles.

Sources: [rotkehlchen/api/rest.py:495-511](), [rotkehlchen/tasks/manager.py:67-244]()

## Data Flow Patterns

### Authentication and Session Management

The login flow demonstrates database unlocking and premium synchronization:

```mermaid
sequenceDiagram
    participant Frontend as "Vue.js Frontend"
    participant RestAPI as "RestAPI"
    participant Rotkehlchen as "Rotkehlchen"
    participant DBHandler as "DBHandler"
    participant PremiumSync as "PremiumSyncManager"
    
    Frontend->>RestAPI: POST /api/1/users/{username}
    RestAPI->>Rotkehlchen: unlock_user(user, password)
    Rotkehlchen->>DBHandler: Unlock SQLCipher DB
    Rotkehlchen->>PremiumSync: sync_database() if premium
    Rotkehlchen->>Rotkehlchen: Initialize Managers
    Rotkehlchen-->>RestAPI: Success
    RestAPI-->>Frontend: {result: {settings}}
```

Sources: [rotkehlchen/api/v1/resources.py:1827-1911](), [rotkehlchen/rotkehlchen.py:279-376](), [rotkehlchen/premium/sync.py:67-137]()

### Balance Query Flow

Balance queries aggregate data from blockchains, exchanges, and manual entries:

```mermaid
sequenceDiagram
    participant RestAPI as "RestAPI"
    participant Rotkehlchen as "Rotkehlchen"
    participant ChainsAggregator as "ChainsAggregator"
    participant ExchangeManager as "ExchangeManager"
    participant Inquirer as "Inquirer"
    
    RestAPI->>Rotkehlchen: query_balances()
    par Blockchain
        Rotkehlchen->>ChainsAggregator: query_balances()
    and Exchanges
        Rotkehlchen->>ExchangeManager: query_balances()
    end
    Rotkehlchen->>Inquirer: find_usd_price(asset)
    Rotkehlchen-->>RestAPI: Combined balances
```

Sources: [rotkehlchen/api/rest.py:637-649](), [rotkehlchen/rotkehlchen.py:1002-1065](), [rotkehlchen/chain/aggregator.py:1-100]()

## Component Details

### Chains Aggregator

The `ChainsAggregator` coordinates all supported blockchains. Each chain has a manager implementing the `ChainManager` interface.

**Managers**:
- `EthereumManager`, `OptimismManager`, `PolygonPOSManager`, etc.
- `BitcoinManager`, `SolanaManager`, `SubstrateManager`.

Sources: [rotkehlchen/chain/aggregator.py:1-150](), [rotkehlchen/chain/manager.py:13-55]()

### Exchange Manager

The `ExchangeManager` maintains active connections to 20+ cryptocurrency exchanges, providing unified APIs for balance and history queries.

Sources: [rotkehlchen/exchanges/manager.py:1-200](), [rotkehlchen/exchanges/constants.py:1-33]()

## Premium Integration

Premium features are managed by the `Premium` class ([rotkehlchen/premium/premium.py:39-430]()) and synced via `PremiumSyncManager`. This enables cloud database backups and advanced UI capabilities.

Sources: [rotkehlchen/premium/premium.py:39-430](), [rotkehlchen/premium/sync.py:21-264]()

## Conclusion

Rotki's architecture is designed around a clear separation of concerns, with a Python backend handling core logic and a Vue.js frontend providing the UI. The use of local, encrypted databases ensures user data sovereignty while integrating with global blockchain and exchange data.

---

