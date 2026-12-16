<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 3 Core Systems · fetched 2026-11-12 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.rst](docs/api.rst)
- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
- [rotkehlchen/db/constants.py](rotkehlchen/db/constants.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/updates.py](rotkehlchen/db/updates.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
- [rotkehlchen/externalapis/coingecko.py](rotkehlchen/externalapis/coingecko.py)
- [rotkehlchen/externalapis/cryptocompare.py](rotkehlchen/externalapis/cryptocompare.py)
- [rotkehlchen/externalapis/defillama.py](rotkehlchen/externalapis/defillama.py)
- [rotkehlchen/globaldb/asset_updates/__init__.py](rotkehlchen/globaldb/asset_updates/__init__.py)
- [rotkehlchen/globaldb/asset_updates/manager.py](rotkehlchen/globaldb/asset_updates/manager.py)
- [rotkehlchen/globaldb/asset_updates/parsers.py](rotkehlchen/globaldb/asset_updates/parsers.py)
- [rotkehlchen/globaldb/asset_updates/types.py](rotkehlchen/globaldb/asset_updates/types.py)
- [rotkehlchen/globaldb/handler.py](rotkehlchen/globaldb/handler.py)
- [rotkehlchen/globaldb/manual_price_oracles.py](rotkehlchen/globaldb/manual_price_oracles.py)
- [rotkehlchen/globaldb/minimized_schema.py](rotkehlchen/globaldb/minimized_schema.py)
- [rotkehlchen/globaldb/schema.py](rotkehlchen/globaldb/schema.py)
- [rotkehlchen/globaldb/upgrades/manager.py](rotkehlchen/globaldb/upgrades/manager.py)
- [rotkehlchen/globaldb/upgrades/v16_v17.py](rotkehlchen/globaldb/upgrades/v16_v17.py)
- [rotkehlchen/globaldb/upgrades/v2_v3.py](rotkehlchen/globaldb/upgrades/v2_v3.py)
- [rotkehlchen/globaldb/utils.py](rotkehlchen/globaldb/utils.py)
- [rotkehlchen/icons.py](rotkehlchen/icons.py)
- [rotkehlchen/inquirer.py](rotkehlchen/inquirer.py)
- [rotkehlchen/interfaces.py](rotkehlchen/interfaces.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)

</details>



Rotki's core systems provide the fundamental functionality that powers the application. This page explores the key infrastructure components that enable Rotki to track, analyze, and manage cryptocurrency assets and financial data. For information about specific integrations with exchanges or blockchains, see [Data Acquisition](#4).

## Overview

Rotki's core systems are implemented as singleton classes and global handlers that provide foundational functionality for asset tracking, price queries, data persistence, and background task orchestration. The system architecture prioritizes asset pricing infrastructure and backend database operations as critical components.

**Core Components:**

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Asset Management | `AssetResolver` singleton | Resolves and caches asset identifiers, maintains asset type hierarchy |
| Price System | `Inquirer` singleton | Queries prices from multiple oracles with fallback logic |
| Database Management | `DBHandler` + `GlobalDBHandler` | Manages encrypted user data (SQLCipher) and shared asset metadata |
| Task Management | `TaskManager` | Schedules and executes background operations using gevent greenlets |
| MCP Server | `Model Context Protocol` | Exposes portfolio data to AI assistants |

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph "Singleton Core Systems"
        AssetResolver["AssetResolver\n(singleton cache)"]
        Inquirer["Inquirer\n(price queries)"]
        GlobalDBHandler["GlobalDBHandler\n(shared asset DB)"]
    end
    
    subgraph "Per-User Systems"
        DBHandler["DBHandler\n(encrypted user DB)"]
        TaskManager["TaskManager\n(background jobs)"]
    end
    
    subgraph "Data Storage"
        GlobalDB[("global.db\n(assets, prices)")]
        UserDB[("rotkehlchen.db\n(encrypted)")]
    end
    
    AssetResolver --> GlobalDBHandler
    GlobalDBHandler --> GlobalDB
    Inquirer --> AssetResolver
    Inquirer --> GlobalDBHandler
    
    DBHandler --> UserDB
    TaskManager --> DBHandler
    TaskManager --> Inquirer
    TaskManager --> AssetResolver
    
    RestAPI["RestAPI"] --> Inquirer
    RestAPI --> DBHandler
    RestAPI --> TaskManager
    
    Rotkehlchen["Rotkehlchen\n(main class)"] --> TaskManager
    Rotkehlchen --> DBHandler
```

Sources: [rotkehlchen/assets/resolver.py:1-62](), [rotkehlchen/inquirer.py:106-150](), [rotkehlchen/globaldb/handler.py:150-180](), [rotkehlchen/db/dbhandler.py:178-220](), [rotkehlchen/tasks/manager.py:116-140](), [rotkehlchen/rotkehlchen.py:143-200]().

## Asset Management System

The Asset Management System handles asset identification, resolution, and type representation. The system uses frozen dataclasses for immutability and maintains a hierarchical type structure. For details, see [Asset Management System](#3.1).

### Asset Class Hierarchy

The asset type hierarchy is implemented using specialized classes for different blockchain environments:

**Asset Type Hierarchy Diagram**

```mermaid
classDiagram
    class Asset {
        +identifier: str
        +to_dict() dict
        +serialize() str
        +is_nft() bool
        +is_fiat() bool
    }
    
    class AssetWithOracles {
        +cryptocompare: str|None
        +coingecko: str|None
    }
    
    class CryptoAsset {
        +started: Timestamp|None
        +swapped_for: CryptoAsset|None
    }
    
    class EvmToken {
        +address: ChecksumEvmAddress
        +chain_id: ChainID
        +decimals: int|None
        +protocol: str|None
    }
    
    class CustomAsset {
        +notes: str|None
        +custom_asset_type: str
    }
    
    class Nft {
        +chain_id: ChainID
        +address: ChecksumEvmAddress|None
    }
    
    class SolanaToken {
        +address: SolanaAddress
        +decimals: int|None
    }
    
    Asset <|-- AssetWithNameAndType
    AssetWithNameAndType <|-- AssetWithSymbol
    AssetWithNameAndType <|-- CustomAsset
    AssetWithSymbol <|-- AssetWithOracles
    AssetWithOracles <|-- FiatAsset
    AssetWithOracles <|-- CryptoAsset
    CryptoAsset <|-- EvmToken
    CryptoAsset <|-- SolanaToken
    Asset <|-- Nft
```

Sources: [rotkehlchen/assets/asset.py:54-150](), [rotkehlchen/assets/types.py:18-29]().

## Price and Oracle System

The Price System provides current and historical price queries using multiple oracles with fallback logic. It is managed by the `Inquirer` singleton. For details, see [Price and Oracle System](#3.2).

### Inquirer Singleton

The `Inquirer` class provides a unified interface for price queries, maintaining an LRU cache and implementing oracle penalty logic for unreliable sources.

**Price Query Waterfall Diagram**

```mermaid
flowchart TD
    Client["Client Code"] --> find_usd_price["Inquirer.find_usd_price(asset)"]
    find_usd_price --> CheckSpecialAsset{"Special\nAsset Type?"}
    
    CheckSpecialAsset -->|"Standard"| CheckCache{"In _cached_current_price?"}
    CheckCache -->|"No"| ManualCurrentOracle["ManualCurrentOracle\n(manual_current_prices table)"]
    
    ManualCurrentOracle -->|"Not Found"| ForLoopOracles["for oracle in _oracle_instances"]
    
    ForLoopOracles --> QueryOracle["oracle.query_current_price()"]
    
    QueryOracle -->|"Success"| CacheAndReturn["Cache + Return price"]
    QueryOracle -->|"RemoteError"| PenalizeOracle["Increment penalty counter"]
```

Sources: [rotkehlchen/inquirer.py:71-150](), [rotkehlchen/history/price.py:102-159]().

## Database Architecture

Rotki uses a dual-database architecture: `global.db` for shared asset metadata and price history, and per-user SQLCipher-encrypted databases for private data. For details, see [Database Architecture](#3.3).

**Dual Database System Diagram**

```mermaid
flowchart TD
    subgraph "GlobalDB (global.db)"
        GlobalDBHandler["GlobalDBHandler"]
        AssetsTable["assets"]
        PriceHistoryTable["price_history"]
        LocationAssetMappings["location_asset_mappings"]
    end
    
    subgraph "User Database (rotkehlchen.db)"
        DBHandler["DBHandler"]
        SettingsTable["settings"]
        BlockchainAccountsTable["blockchain_accounts"]
        HistoryEventsTable["history_events"]
        UserNotesTable["user_notes"]
    end
    
    DBHandler -.->|"Queries assets"| GlobalDBHandler
```

Sources: [rotkehlchen/db/dbhandler.py:180-220](), [rotkehlchen/globaldb/handler.py:89-106](), [rotkehlchen/db/schema.py:146-224]().

## Task Management and Scheduling

The Task Management system schedules and executes background operations using gevent greenlets. The `TaskManager` orchestrates periodic queries for blockchain transactions, exchange history, and price updates. For details, see [Task Management and Scheduling](#3.4).

**Key Periodic Tasks:**
- `_maybe_query_evm_transactions`: Updates history for tracked EVM addresses.
- `_maybe_schedule_xpub_derivation`: Periodic check for new Bitcoin addresses.
- `_maybe_detect_new_spam_tokens`: Weekly scan for spam EVM tokens.

Sources: [rotkehlchen/tasks/manager.py:116-180](), [rotkehlchen/rotkehlchen.py:636-680]().

## MCP Server

Rotki includes a Model Context Protocol (MCP) server that allows AI assistants to perform read-only analysis of history events and balances. For details, see [MCP Server](#3.5).

**Key Features:**
- **Tool Discovery**: Exposes Rotki's internal tools to AI agents.
- **Privacy Mode**: Supports data scrambling for secure AI interactions.
- **Premium Gating**: Certain analytical tools require a Rotki Premium subscription.

Sources: [docs/changelog.rst:17-17](), [rotkehlchen/api/session_token.py:47-47]().

---

